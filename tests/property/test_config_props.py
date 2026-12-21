import copy
import subprocess
import sys
from pathlib import Path

from hypothesis import HealthCheck, given, settings, strategies as st

SETTINGS = settings(
    max_examples=50,
    deadline=None,
    database=None,
    suppress_health_check=[HealthCheck.function_scoped_fixture],
)

PROFILE_NAME = st.text(
    alphabet=st.characters(min_codepoint=97, max_codepoint=122),
    min_size=1,
    max_size=6,
).map(lambda s: s + "-p")

PKEY = st.one_of(
    st.just(""),
    st.just("dash-key"),
    st.just("键-é"),
    st.text(
        alphabet=st.characters(min_codepoint=97, max_codepoint=122),
        min_size=1,
        max_size=6,
    ),
)
_SCALAR = st.one_of(
    st.none(),
    st.booleans(),
    st.integers(min_value=-100, max_value=100),
    st.text(
        alphabet=st.characters(categories=["Ll", "Lu", "Nd", "Pd"]),
        min_size=0,
        max_size=6,
    ),
)
PVAL = st.one_of(_SCALAR, st.lists(_SCALAR, max_size=3))
PROFILE_VALUES = st.dictionaries(PKEY, PVAL, min_size=0, max_size=3)


@st.composite
def _profile_scenarios(draw):
    generated = draw(st.dictionaries(PROFILE_NAME, PROFILE_VALUES, min_size=0, max_size=3))
    scenario = dict(generated)
    scenario["default"] = draw(PROFILE_VALUES)
    if not any(name != "default" for name in scenario):
        scenario["alt-p"] = draw(PROFILE_VALUES)
    target = draw(st.sampled_from([name for name in scenario if name != "default"]))
    return scenario, target


def _merge_dicts(base, overlay):
    out = copy.deepcopy(base)
    for key, value in overlay.items():
        if isinstance(value, dict) and isinstance(out.get(key), dict):
            out[key] = _merge_dicts(out[key], value)
        else:
            out[key] = copy.deepcopy(value)
    return out


def test_public_api_exports():
    import simpleconf

    assert hasattr(simpleconf, "__all__")
    assert sorted(simpleconf.__all__) == ["Config", "ProfileConfig"]
    for name in simpleconf.__all__:
        assert getattr(simpleconf, name) is not None
    namespace = {}
    exec("from simpleconf import *", namespace)
    exported = {name for name in namespace if not name.startswith("__")}
    assert exported == set(simpleconf.__all__)


def test_submodule_first_import_has_no_cycle():
    root = Path(__file__).resolve().parents[2]
    modules = [
        "simpleconf.caster",
        "simpleconf.utils",
        "simpleconf.loaders.toml",
        "simpleconf.loaders.env",
        "simpleconf.config",
        "simpleconf",
    ]
    for module in modules:
        proc = subprocess.run(
            [sys.executable, "-c", f"import {module}"],
            cwd=str(root),
            capture_output=True,
            text=True,
            timeout=30,
        )
        assert proc.returncode == 0, f"{module}: {proc.stderr}"


@SETTINGS
@given(scenario=_profile_scenarios())
def test_profile_load_switch_and_restore_roundtrip(scenario):
    from simpleconf import ProfileConfig

    pools, target = scenario
    conf = ProfileConfig.load(pools)
    assert ProfileConfig.current_profile(conf) == "default"
    assert ProfileConfig.base_profile(conf) == "default"
    assert set(ProfileConfig.profiles(conf)) == set(pools)
    assert ProfileConfig.has_profile(conf, "default")
    assert ProfileConfig.detach(conf) == pools["default"]

    one = ProfileConfig.load_one(pools)
    assert ProfileConfig.current_profile(one) == "default"
    assert ProfileConfig.base_profile(one) == "default"
    assert set(ProfileConfig.profiles(one)) == set(pools)
    assert ProfileConfig.detach(one) == pools["default"]
    assert ProfileConfig.pool(conf) == ProfileConfig.pool(one)

    expected_target = _merge_dicts(pools["default"], pools[target])
    copy_conf = ProfileConfig.use_profile(conf, target, base="default", copy=True)
    assert copy_conf is not conf
    assert ProfileConfig.current_profile(conf) == "default"
    assert ProfileConfig.base_profile(conf) == "default"
    assert ProfileConfig.detach(conf) == pools["default"]
    assert ProfileConfig.current_profile(copy_conf) == target
    assert ProfileConfig.base_profile(copy_conf) == "default"
    assert ProfileConfig.detach(copy_conf) == expected_target

    ret = ProfileConfig.use_profile(conf, target, base="default")
    assert ret is conf
    assert ProfileConfig.current_profile(conf) == target
    assert ProfileConfig.base_profile(conf) == "default"
    assert ProfileConfig.detach(conf) == expected_target

    ProfileConfig.use_profile(conf, "default", base="default")
    assert ProfileConfig.detach(conf) == pools["default"]

    snapshot = copy.deepcopy(ProfileConfig.detach(conf))
    with ProfileConfig.with_profile(conf, target, base="default") as ctx_conf:
        assert ctx_conf is conf
        assert ProfileConfig.current_profile(ctx_conf) == target
        assert ProfileConfig.detach(ctx_conf) == expected_target
    assert ProfileConfig.current_profile(conf) == "default"
    assert ProfileConfig.base_profile(conf) == "default"
    assert ProfileConfig.detach(conf) == snapshot
