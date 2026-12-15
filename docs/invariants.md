# Implicit invariants — `python-simpleconf`

Scope: `simpleconf` configuration loading, casting, profiles and env directives. Profile switching and cast idempotence are flagged for caching/optimization.

Status legend: **proven** = step-by-step argument from cited lines (plus tests where noted); **argued-only** = argued from cited lines and/or a bounded hypothesis search, not a proof; **counterexample found** = minimized failing case saved as an `xfail` test in `tests/test_invariants.py`; **unverified** = not established.

| ID | Invariant | Location | Status | Opt-relevant | Evidence |
|----|-----------|----------|--------|--------------|----------|
| INV-1 | `ProfileConfig.with_profile` restores the previous profile even if the body raises | `simpleconf/config.py:549-570` | counterexample found | YES — state leak across operations if the context manager is used around cached work | Argument: the generator body calls `use_profile(conf, profile, base)` (568) then `yield conf` (569) with no `try/finally`; on exception line 570 never executes. Minimized `xfail` test `test_with_profile_restores_on_exception` shows `current_profile` left at `dev`. |
| INV-2 | Profile names are case-insensitive on lookup (load lowercases profile keys) | `simpleconf/config.py:238-241, 310-313, 436-488; simpleconf/loaders/env.py:97-99` | counterexample found | No | Argument: `load` stores `profile.lower()` (239) and EnvLoader lowercases too (env.py:98), but `use_profile` tests/indexes `pool[profile]` without lowercasing (464, 473), as does `has_profile` (547). Minimized `xfail` test `test_profile_lookup_case_insensitive`: load `{'Default': {'a': 1}}` stores `'default'`; `use_profile(conf, 'Default', copy=True)` raises `KeyError('Default')`. |
| INV-3 | `cast()` is idempotent: casting an already-cast config changes nothing | `simpleconf/caster.py:67-86` | counterexample found | YES — any memoization keyed on pre/post-cast values or reuse of loaders must not assume one-pass stability | Argument: `cast_value` tries casters in order (71-75); a cast can produce a string that begins with another caster's prefix. Minimized reproducer `{'a': "@py:'@int:5'"}` with `[py_caster, int_caster]` gives `{'a': '@int:5'}` then `{'a': 5}`; `xfail` test `test_cast_is_idempotent`. Sequential load only casts once, so this is latent rather than a loading bug. |
| INV-4 | `Config.load` merges configs left-to-right with later values winning recursively for nested dicts | `simpleconf/config.py:37-71, 103-113; diot/diot.py:361-389` | proven | No | Argument: `out` starts empty Diot (66), each `load_one` result is applied with `update_recursively` (69); `update_recursively` recurses only when both sides are Diot/dict (375-388), otherwise overwrites (381-386). Passing hypothesis test `test_load_last_config_wins` (100 examples over flat dicts). |
| INV-5 | `$env:VAR` resolution checks `loader.env_vars` (from `simpleconf-loadenv`) before `os.environ` | `simpleconf/loaders/__init__.py:65-133, config.py:22-30` | proven | No | Argument: lines 111-116 look in `self.env_vars` first, then `os.environ`; resolution happens after casting (168) and resolved values are re-cast (116). Existing suite `tests/test_config.py` covers env directives; deterministic test `test_env_resolution_prefers_dotenv` added. |
| INV-6 | Loaders obtained by name are fresh instances, so `env_vars` injected from `# simpleconf-loadenv` cannot leak between loads | `simpleconf/utils.py:207-304; config.py:22-30` | argued-only | YES — caching loader instances would share mutable `env_vars` state and change results | Argument: `get_loader` constructs a new loader for every extension branch (207-230); `_inject_env_vars` writes `loader.env_vars` (config.py:28-30) before `loader.load`. If a caller passes a loader *instance* instead of a name, the instance is reused (`get_loader` line 209 returns it) and its `env_vars` is overwritten — documented as an assumption, flagged for any future loader cache. |

## Details
### INV-1
- Invariant: `ProfileConfig.with_profile` restores the previous profile even if the body raises
- Location: `simpleconf/config.py:549-570`
- Status: **counterexample found**
- Optimization relevance: YES — state leak across operations if the context manager is used around cached work
- Evidence: Argument: the generator body calls `use_profile(conf, profile, base)` (568) then `yield conf` (569) with no `try/finally`; on exception line 570 never executes. Minimized `xfail` test `test_with_profile_restores_on_exception` shows `current_profile` left at `dev`.

### INV-2
- Invariant: Profile names are case-insensitive on lookup (load lowercases profile keys)
- Location: `simpleconf/config.py:238-241, 310-313, 436-488; simpleconf/loaders/env.py:97-99`
- Status: **counterexample found**
- Optimization relevance: No
- Evidence: Argument: `load` stores `profile.lower()` (239) and EnvLoader lowercases too (env.py:98), but `use_profile` tests/indexes `pool[profile]` without lowercasing (464, 473), as does `has_profile` (547). Minimized `xfail` test `test_profile_lookup_case_insensitive`: load `{'Default': {'a': 1}}` stores `'default'`; `use_profile(conf, 'Default', copy=True)` raises `KeyError('Default')`.

### INV-3
- Invariant: `cast()` is idempotent: casting an already-cast config changes nothing
- Location: `simpleconf/caster.py:67-86`
- Status: **counterexample found**
- Optimization relevance: YES — any memoization keyed on pre/post-cast values or reuse of loaders must not assume one-pass stability
- Evidence: Argument: `cast_value` tries casters in order (71-75); a cast can produce a string that begins with another caster's prefix. Minimized reproducer `{'a': "@py:'@int:5'"}` with `[py_caster, int_caster]` gives `{'a': '@int:5'}` then `{'a': 5}`; `xfail` test `test_cast_is_idempotent`. Sequential load only casts once, so this is latent rather than a loading bug.

### INV-4
- Invariant: `Config.load` merges configs left-to-right with later values winning recursively for nested dicts
- Location: `simpleconf/config.py:37-71, 103-113; diot/diot.py:361-389`
- Status: **proven**
- Optimization relevance: No
- Evidence: Argument: `out` starts empty Diot (66), each `load_one` result is applied with `update_recursively` (69); `update_recursively` recurses only when both sides are Diot/dict (375-388), otherwise overwrites (381-386). Passing hypothesis test `test_load_last_config_wins` (100 examples over flat dicts).

### INV-5
- Invariant: `$env:VAR` resolution checks `loader.env_vars` (from `simpleconf-loadenv`) before `os.environ`
- Location: `simpleconf/loaders/__init__.py:65-133, config.py:22-30`
- Status: **proven**
- Optimization relevance: No
- Evidence: Argument: lines 111-116 look in `self.env_vars` first, then `os.environ`; resolution happens after casting (168) and resolved values are re-cast (116). Existing suite `tests/test_config.py` covers env directives; deterministic test `test_env_resolution_prefers_dotenv` added.

### INV-6
- Invariant: Loaders obtained by name are fresh instances, so `env_vars` injected from `# simpleconf-loadenv` cannot leak between loads
- Location: `simpleconf/utils.py:207-304; config.py:22-30`
- Status: **argued-only**
- Optimization relevance: YES — caching loader instances would share mutable `env_vars` state and change results
- Evidence: Argument: `get_loader` constructs a new loader for every extension branch (207-230); `_inject_env_vars` writes `loader.env_vars` (config.py:28-30) before `loader.load`. If a caller passes a loader *instance* instead of a name, the instance is reused (`get_loader` line 209 returns it) and its `env_vars` is overwritten — documented as an assumption, flagged for any future loader cache.
