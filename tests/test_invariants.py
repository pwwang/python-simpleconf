import os
import pytest
from hypothesis import given, settings, strategies as st

from simpleconf import Config, ProfileConfig
from simpleconf.caster import cast, py_caster, int_caster


@given(st.dictionaries(st.text(alphabet="abc", min_size=1, max_size=4), st.integers(), max_size=4),
       st.dictionaries(st.text(alphabet="abc", min_size=1, max_size=4), st.integers(), max_size=4))
@settings(max_examples=100, deadline=None)
def test_load_last_config_wins(a, b):
    out = Config.load(a, b, loader="dict")
    expected = dict(a)
    expected.update(b)
    assert dict(out) == expected


def test_env_resolution_prefers_dotenv(monkeypatch):
    from simpleconf.loaders import Loader

    class Fake(Loader):
        CASTERS = None

        def loading(self, conf, ignore_nonexist):
            return {"a": "$env:SIMPLECONF_INV_VAR"}

        async def a_loading(self, conf, ignore_nonexist):
            return self.loading(conf, ignore_nonexist)

    lder = Fake()
    lder.env_vars = {"SIMPLECONF_INV_VAR": "from_dotenv"}
    monkeypatch.setenv("SIMPLECONF_INV_VAR", "from_environ")
    out = lder.load("ignored", ignore_nonexist=True)
    assert out["a"] == "from_dotenv"


@pytest.mark.xfail(strict=True, reason=(
    "ProfileConfig.with_profile has no try/finally around yield, so an "
    "exception inside the block leaves the configuration switched to the "
    "temporary profile."
))
def test_with_profile_restores_on_exception():
    conf = ProfileConfig.load({"default": {"a": 1}, "dev": {"a": 2}}, loader="dict")
    with pytest.raises(RuntimeError):
        with ProfileConfig.with_profile(conf, "dev"):
            raise RuntimeError("boom")
    assert ProfileConfig.current_profile(conf) == "default"


@pytest.mark.xfail(strict=True, reason=(
    "Profile names are lowercased when loaded (config.py:239, env.py:98), but "
    "use_profile/base/has_profile look up pool[profile] case-sensitively."
))
def test_profile_lookup_case_insensitive():
    conf = ProfileConfig.load({"Default": {"a": 1}}, loader="dict")
    out = ProfileConfig.use_profile(conf, "Default", copy=True)
    assert out["a"] == 1


@pytest.mark.xfail(strict=True, reason=(
    "cast() is not idempotent: '@py:\"@int:5\"' casts first to the string "
    "'@int:5', and a second cast turns it into 5."
))
def test_cast_is_idempotent():
    once = cast({"a": "@py:'@int:5'"}, [py_caster, int_caster])
    assert cast(dict(once), [py_caster, int_caster]) == once


def test_use_profile_copy_true_does_not_mutate_source():
    conf = ProfileConfig.load({"default": {"a": 1}, "dev": {"a": 2}}, loader="dict")
    out = ProfileConfig.use_profile(conf, "dev", copy=True)
    out["b"] = 3
    assert conf.a == 1
    assert "b" not in conf
    assert ProfileConfig.current_profile(conf) == "default"
    assert ProfileConfig.current_profile(out) == "dev"
