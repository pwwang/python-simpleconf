import asyncio
import copy
import json

import yaml
from hypothesis import HealthCheck, given, settings, strategies as st
from panpath import PanPath

SETTINGS = settings(
    max_examples=50,
    deadline=None,
    database=None,
    suppress_health_check=[HealthCheck.function_scoped_fixture],
)

KEY_STRAT = st.one_of(
    st.just(""),
    st.just("dash-key"),
    st.just("键-é"),
    st.text(
        alphabet=st.characters(min_codepoint=97, max_codepoint=122),
        min_size=1,
        max_size=8,
    ),
)

_SCALAR = st.one_of(
    st.none(),
    st.booleans(),
    st.integers(min_value=-1000, max_value=1000),
    st.integers(min_value=-100, max_value=100).map(lambda n: n / 2),
    st.text(
        alphabet=st.characters(categories=["Ll", "Lu", "Nd", "Pd"]),
        min_size=0,
        max_size=8,
    ),
)
JSON_VALUE = st.recursive(
    _SCALAR,
    lambda children: st.lists(children, max_size=3)
    | st.dictionaries(KEY_STRAT, children, max_size=3),
    max_leaves=12,
)
JSON_DICT = st.dictionaries(KEY_STRAT, JSON_VALUE, min_size=0, max_size=4)

WORD = st.text(
    alphabet=st.characters(categories=["Ll", "Lu", "Nd", "Pd"]),
    min_size=0,
    max_size=6,
).filter(lambda s: s != "null")
INI_KEY = st.one_of(
    st.just("dash-key"),
    st.text(
        alphabet=st.characters(min_codepoint=97, max_codepoint=122),
        min_size=1,
        max_size=5,
    ).map(lambda s: "k-" + s),
)
INI_VAL = st.text(
    alphabet=st.characters(categories=["Ll", "Lu", "Nd"]),
    min_size=0,
    max_size=10,
).filter(lambda s: s != "null")


class _PathShim:
    """A duck-typed PanPath reader without filesystem/open methods."""

    def __init__(self, path):
        self._path = path

    def exists(self):
        return True

    async def a_exists(self):
        return True

    def read_text(self, encoding=None):
        return self._path.read_text(encoding=encoding)

    def read_bytes(self):
        return self._path.read_bytes()

    async def a_read_text(self, encoding="utf-8"):
        return self._path.read_text(encoding=encoding)

    async def a_read_bytes(self):
        return self._path.read_bytes()


@SETTINGS
@given(name=st.text(alphabet=st.characters(categories=["Ll"]), min_size=300, max_size=340))
def test_directive_detection_on_unreadable_sources(name):
    from simpleconf.utils import (
        _read_first_lines,
        detect_loader_directive,
        detect_loadenv_directive,
    )

    assert _read_first_lines(name) == []
    assert detect_loader_directive(name, "toml") == "toml"
    assert detect_loadenv_directive(name) is None
    assert detect_loader_directive({"a": 1}, "dict") == "dict"
    assert detect_loadenv_directive({"a": 1}) is None


@SETTINGS
@given(data=JSON_DICT)
def test_loader_path_interface_and_sync_async_equivalence(tmp_path, data):
    from simpleconf.utils import get_loader

    json_path = tmp_path / "config.json"
    json_path.write_text(json.dumps(data), encoding="utf-8")
    loader = get_loader("json")
    assert loader.load(str(json_path)) == data
    assert loader.load(json_path) == data
    assert loader.load(PanPath(json_path)) == data
    assert loader.load(_PathShim(json_path)) == data
    assert asyncio.run(loader.a_load(json_path)) == data
    assert asyncio.run(loader.a_load(_PathShim(json_path))) == data

    yaml_path = tmp_path / "config.yaml"
    yaml_path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    yloader = get_loader("yaml")
    assert yloader.load(str(yaml_path)) == data
    assert yloader.load(yaml_path) == data
    assert yloader.load(_PathShim(yaml_path)) == data
    assert asyncio.run(yloader.a_load(yaml_path)) == data
    assert asyncio.run(yloader.a_load(_PathShim(yaml_path))) == data


@SETTINGS
@given(
    n=st.integers(min_value=-100, max_value=100),
    word=WORD,
)
def test_toml_sync_async_modifier_equivalence(tmp_path, n, word):
    from simpleconf.utils import get_loader

    expected = {"a": n, "name": word}
    plain_path = tmp_path / "config.toml"
    plain_path.write_text(
        f"a = {n}\nname = {json.dumps(word, ensure_ascii=False)}\n",
        encoding="utf-8",
    )
    raw_loader = get_loader("toml")
    assert raw_loader.load(plain_path) == expected
    assert asyncio.run(raw_loader.a_load(plain_path)) == expected

    template_content = (
        f"a = {{{{ {n} + 1 }}}}\n"
        f"name = \"{{{{ '{word}' }}}}\"\n"
    )
    tmpl_path = tmp_path / "config.toml.j2"
    tmpl_path.write_text(template_content, encoding="utf-8")
    j2_loader = get_loader("toml.j2")
    expected_tmpl = {"a": n + 1, "name": word}
    assert j2_loader.load(tmpl_path) == expected_tmpl
    assert asyncio.run(j2_loader.a_load(tmpl_path)) == expected_tmpl


@SETTINGS
@given(data=JSON_DICT)
def test_loaders_preserve_nested_containers(tmp_path, data):
    from simpleconf import Config

    raw = dict(data)
    raw["nested-list"] = [1, {"deep": [2, 3]}, [4, [5]]]
    expected = copy.deepcopy(raw)

    path = tmp_path / "config.json"
    path.write_text(json.dumps(raw), encoding="utf-8")
    loaded = Config.load(path)
    assert loaded == expected
    assert isinstance(loaded["nested-list"], list)
    assert loaded["nested-list"][1]["deep"] == [2, 3]

    source = copy.deepcopy(raw)
    from_dict = Config.load(source)
    assert from_dict == raw
    assert source == raw

    merged = Config.load(
        {"keep": {"x": 1}, "arr": [1, 2]},
        {"keep": {"y": 2}, "arr": [3]},
    )
    assert merged == {"keep": {"x": 1, "y": 2}, "arr": [3]}
    assert isinstance(merged["arr"], list)


@SETTINGS
@given(entries=st.dictionaries(INI_KEY, INI_VAL, min_size=1, max_size=5))
def test_ini_extension_alias_equivalence(tmp_path, entries):
    from simpleconf import Config
    from simpleconf.utils import config_to_ext

    for alias in ("ini", "cfg", "conf", "config", "rc", "CONFIG", "Ini"):
        assert config_to_ext(f"cfg.{alias}") == "ini"
        assert config_to_ext(PanPath(f"cfg.{alias}")) == "ini"

    content = "[default]\n" + "".join(
        f"{key} = {value}\n" for key, value in entries.items()
    )
    config_path = tmp_path / "config.config"
    ini_path = tmp_path / "config.ini"
    config_path.write_text(content, encoding="utf-8")
    ini_path.write_text(content, encoding="utf-8")

    loaded_config = Config.load(config_path)
    loaded_ini = Config.load(ini_path)
    assert loaded_config == entries
    assert loaded_config == loaded_ini


@SETTINGS
@given(
    first=st.dictionaries(INI_KEY, INI_VAL, min_size=0, max_size=4),
    second=st.dictionaries(INI_KEY, INI_VAL, min_size=0, max_size=4),
)
def test_late_config_overrides_and_ini_defaults(tmp_path, first, second):
    from simpleconf import Config

    p1 = tmp_path / "first.ini"
    p2 = tmp_path / "second.ini"
    p1.write_text(
        "[DEFAULT]\n"
        + "".join(f"{key} = {value}\n" for key, value in first.items()),
        encoding="utf-8",
    )
    p2.write_text(
        "[default]\n"
        + "".join(f"{key} = {value}\n" for key, value in second.items()),
        encoding="utf-8",
    )
    assert Config.load(p1) == first
    assert Config.load(p2) == second

    expected = dict(first)
    expected.update(second)
    assert Config.load(p1, p2) == expected

    expected_late = dict(expected)
    expected_late.update(first)
    assert Config.load(p1, p2, p1) == expected_late
