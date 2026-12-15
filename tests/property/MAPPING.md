# Property Test Mapping — python-simpleconf

- Repo: `python-simpleconf`
- Branch: `property-tests`
- Base: `origin/master`
- Command: `/home/pwwang/github/python-simpleconf/.venv/bin/python -m pytest tests/property -p no:cacheprovider -o addopts="" -q`
- Test count: 9

## Property tests

### `tests/property/test_loader_props.py::test_directive_detection_on_unreadable_sources`

- **Invariant:** Directive detection is total and returns the supplied extension / None for unreadable or invalid config-path strings (over-long names, embedded NUL) instead of raising.
- **Primary fix:** `ddb9b747ae25215ce6c88ec29f82deabfe424769` — 2026-07-29 — fix: fix error for _read_first_lines when file name is too long
- **Pre-fix commit:** `ffce2d7103fb61bf73b225f14c33959319da4620` (parent of primary fix; verification pending parent run)
- **Pre-fix buggy behaviour the test should expose:** Before ddb9b747, _read_first_lines called Path.exists() outside a try/except, so over-long or invalid path strings raised OSError/ValueError instead of returning no directive lines.
- **Related commits:** none

### `tests/property/test_config_props.py::test_public_api_exports`

- **Invariant:** The package declares exactly Config and ProfileConfig in __all__, both names resolve as module attributes, and star-import exports exactly __all__.
- **Primary fix:** `2f28d0f5e2e9cb07ff2a89ec1bb29c53ca334706` — 2026-03-06 — fix: add __all__ declaration for public API in __init__.py
- **Pre-fix commit:** `a73b94eb771a71e5b8f42d28ead208db7662466f` (parent of primary fix; verification pending parent run)
- **Pre-fix buggy behaviour the test should expose:** Before 2f28d0f5, simpleconf had no __all__ declaration, so the public export contract was absent.
- **Related commits:** none

### `tests/property/test_loader_props.py::test_loader_path_interface_and_sync_async_equivalence`

- **Invariant:** File loaders accept str, pathlib.Path, PanPath, and duck-typed paths exposing exists/read_text/read_bytes (sync and async), returning identical mappings.
- **Primary fix:** `1ca3472802c7dc685180ee8c88d619064d58c744` — 2026-01-06 — fix: update loaders to handle file reading with PanPath
- **Pre-fix commit:** `a74a7afb35c3dc4a62933ef9454c12feb7029e21` (parent of primary fix; verification pending parent run)
- **Pre-fix buggy behaviour the test should expose:** Before 1ca34728 (and the preceding PanPath use in d0af3463), file loaders used filesystem/PanPath.open behavior rather than read_text/read_bytes, so duck-typed path objects lacking open() failed.
- **Related commits:** `d0af3463af10109acc672bb103d2cb0e6f8a803f` (fix: update file loaders to use PanPath for file handling)

### `tests/property/test_loader_props.py::test_toml_sync_async_modifier_equivalence`

- **Invariant:** Sync and async TOML loading agree for raw TOML and Jinja-templated TOML content, including byte-to-text fallback and template modification, independent of TOML backend specifics.
- **Primary fix:** `e861a87517fecb9dfe68839368504e6093a478fa` — 2026-02-24 — fix: ensure content is modified before loading in async TomlLoader
- **Pre-fix commit:** `91f54b87cb72593855dd26b4ce5b11db2eece647` (parent of primary fix; verification pending parent run)
- **Pre-fix buggy behaviour the test should expose:** Before e861a875, async TomlLoader applied _modifier to bytes outside the guard and did not re-modify after decoding, so Jinja-templated TOML raised TypeError asynchronously; 7676fae3 removed backend-specific byte handling.
- **Related commits:** `7676fae3128ea4923c7d354a7437baa6192d9799` (fix: handle TypeError when loading TOML content in TomlLoader (0.8.0))

### `tests/property/test_config_props.py::test_profile_load_switch_and_restore_roundtrip`

- **Invariant:** ProfileConfig.load, load_one, use_profile (copy and in-place), and with_profile agree on profile content and metadata, merge base then target values, and restore the prior profile after switching.
- **Primary fix:** `9a38080fe36c055a636c9e24e8d2e012a3b88ca8` — 2019-12-17 — Fix _with
- **Pre-fix commit:** `155ead004633a6476785b99d3c1ede30ea9bd596` (parent of primary fix; verification pending parent run)
- **Pre-fix buggy behaviour the test should expose:** Before 9a38080 the profile context manager passed its arguments incorrectly, and eb540330/b9c36f3f corrected profile metadata access and load_one/use_profile result handling; the test exercises those profile round-trips.
- **Related commits:** `eb540330d0c4205e15c363352da6a24b2e689abc` (Fix _profile fitted in config), `b9c36f3fbd284d5593875f6e98f9903dea1cf419` (fix: correct assignment in ProfileConfig's load_one and use_profile methods)

### `tests/property/test_config_props.py::test_submodule_first_import_has_no_cycle`

- **Invariant:** Each public submodule and the package itself can be imported first in a fresh interpreter without circular-import failure.
- **Primary fix:** `6a3bd603c93a26f9407788a73ccdb44343b786ce` — 2025-02-19 — fix: fix cyclic import
- **Pre-fix commit:** `a7ec80b8c9d45fcabcf53a07d2bb2ffc92cd6d6b` (parent of primary fix; verification pending parent run)
- **Pre-fix buggy behaviour the test should expose:** Before 6a3bd603, caster.py imported require_package from utils at module import time, creating a circular import when submodules were imported first.
- **Related commits:** none

### `tests/property/test_loader_props.py::test_ini_extension_alias_equivalence`

- **Invariant:** All INI extension aliases (ini, cfg, conf, config, rc and case variants) map to the ini loader and load identical INI content.
- **Primary fix:** `f268c9999bea9caffded1200e03d7312f88ceaa4` — 2020-01-10 — Fix when a config file with extension .config
- **Pre-fix commit:** `3d792586b06e18dcebac3ef517438dda9047552d` (parent of primary fix; verification pending parent run)
- **Pre-fix buggy behaviour the test should expose:** Before f268c999, a file with a .config extension collided with internal Config-object detection instead of loading as an INI file.
- **Related commits:** none

### `tests/property/test_loader_props.py::test_loaders_preserve_nested_containers`

- **Invariant:** Loading JSON/dict configurations and recursively merging configs preserves nested list and dict containers and mixed scalar values without coercing containers or mutating input mappings.
- **Primary fix:** `23727ddfa5e5adf97c957e950e45c9f28cda41ea` — 2019-07-16 — Fix BoxList not imported
- **Pre-fix commit:** `49052ee836d401c13d03c5973d0415536ba81d25` (parent of primary fix; verification pending parent run)
- **Pre-fix buggy behaviour the test should expose:** Before 23727ddf, ConfigBox.update referenced BoxList without importing it, causing NameError while loading/merging list values; f256a3ee fixed intact-type handling during updates.
- **Related commits:** `f256a3ee376e24e0c8fe66a8af1e546bdebd81dc` (Fix box_intact_types not applied on update temporarily. Waiting for python-box update for a permnant fix.)

### `tests/property/test_loader_props.py::test_late_config_overrides_and_ini_defaults`

- **Invariant:** Later configs override earlier ones, reloading an earlier source last moves it to the end so it wins, and INI DEFAULT/default sections load as the default profile.
- **Primary fix:** `8ffcce1a9826ca6d543630a3c61eef4079f94fd2` — 2019-04-17 — Fix: default for ini configuration, populate late loaded configuraion. 0.0.4
- **Pre-fix commit:** `3e971ca651d4edceb2ecf12f2d40b01f24430f9e` (parent of primary fix; verification pending parent run)
- **Pre-fix buggy behaviour the test should expose:** Before 8ffcce1, INI [DEFAULT] defaults were not merged with explicit default-section values, and cached configurations kept their old ordering so late-loaded precedence could be wrong.
- **Related commits:** none

## Per-commit table

| SHA | Date | Module | Subject | Test nodeid / reason |
| --- | --- | --- | --- | --- |
| `9900b29330a3919cab3d35cf7ef4e317158ee02e` | 2026-11-30 | `-` | deps: allow panpath 0.5.x by widening the upper bound (#4) | null — dependency constraint only (pyproject.toml: widen panpath upper bound) - no runtime code change |
| `ddb9b747ae25215ce6c88ec29f82deabfe424769` | 2026-07-29 | `simpleconf/utils.py` | fix: fix error for _read_first_lines when file name is too long | `tests/property/test_loader_props.py::test_directive_detection_on_unreadable_sources` |
| `2f28d0f5e2e9cb07ff2a89ec1bb29c53ca334706` | 2026-03-06 | `simpleconf/__init__.py` | fix: add __all__ declaration for public API in __init__.py | `tests/property/test_config_props.py::test_public_api_exports` |
| `a73b94eb771a71e5b8f42d28ead208db7662466f` | 2026-03-06 | `-` | chore: update diot to 0.3.3 (implement #2) | null — dependency/lockfile update only (diot 0.3.3 in poetry.lock/pyproject.toml) - no runtime code change |
| `e861a87517fecb9dfe68839368504e6093a478fa` | 2026-02-24 | `simpleconf/loaders/toml.py` | fix: ensure content is modified before loading in async TomlLoader | `tests/property/test_loader_props.py::test_toml_sync_async_modifier_equivalence` |
| `1ca3472802c7dc685180ee8c88d619064d58c744` | 2026-01-06 | `simpleconf/loaders/__init__.py` | fix: update loaders to handle file reading with PanPath | `tests/property/test_loader_props.py::test_loader_path_interface_and_sync_async_equivalence` |
| `d0af3463af10109acc672bb103d2cb0e6f8a803f` | 2026-01-06 | `simpleconf/loaders/json.py` | fix: update file loaders to use PanPath for file handling | `tests/property/test_loader_props.py::test_loader_path_interface_and_sync_async_equivalence` |
| `7676fae3128ea4923c7d354a7437baa6192d9799` | 2026-01-04 | `simpleconf/loaders/toml.py` | fix: handle TypeError when loading TOML content in TomlLoader (0.8.0) | `tests/property/test_loader_props.py::test_toml_sync_async_modifier_equivalence` |
| `b9c36f3fbd284d5593875f6e98f9903dea1cf419` | 2025-08-29 | `simpleconf/config.py` | fix: correct assignment in ProfileConfig's load_one and use_profile methods | `tests/property/test_config_props.py::test_profile_load_switch_and_restore_roundtrip` |
| `df43ed3ca535e7823a12f84db9937a792e04416e` | 2025-02-19 | `simpleconf/config.py` | fix: simplify type alias definition for LoaderType to fix issue with python3.9 | null — typing-only Python 3.9 compatibility change (removes TypeAlias syntax/import) - no runtime behaviour difference on current Python |
| `b6a3ac6630d92aaf3f762e98ebe0014417452480` | 2025-02-19 | `-` | fix: update test_require_package to improve platform-specific assertions | null — tests only (platform-specific assertions in tests/test_utils.py) |
| `bd9c3cb7fec8bc49322a2e28a9c342b9e698414b` | 2025-02-19 | `simpleconf/loaders/toml.py` | fix: fix tests for utils.require_package | null — comment/coverage-pragma-only change in simpleconf/loaders/toml.py plus test assertion updates - no runtime behaviour change |
| `6a3bd603c93a26f9407788a73ccdb44343b786ce` | 2025-02-19 | `simpleconf/caster.py` | fix: fix cyclic import | `tests/property/test_config_props.py::test_submodule_first_import_has_no_cycle` |
| `ea04f8a63a9d54026a76417519fd485d58cd8382` | 2023-06-26 | `-` | 💚 Fix CI | null — CI workflow only (.github/workflows/build.yml) |
| `6543d4b5b881f84a1c3d84c8dc0e0ea661e2beba` | 2023-02-06 | `-` | ⬇️ Keep rtoml 0.8 because of samuelcolvin/rtoml#57 | null — dependency pin/lockfile only (keep rtoml 0.8 in poetry.lock/pyproject.toml) |
| `798c2e1eb4bbd19296b620a25badb08807ad064a` | 2022-05-10 | `-` | ✏️ Fix typos in README.md | null — docs only (README.md typos) |
| `b649205e4a9dfcf6e8ebd7f9d85131c52e57356f` | 2020-04-22 | `simpleconf.py` | Update pyproject.toml to fix dephell error | null — packaging metadata and version-string bump only (pyproject.toml/setup.py/simpleconf.py __version__) - no runtime behaviour change |
| `f268c9999bea9caffded1200e03d7312f88ceaa4` | 2020-01-10 | `simpleconf.py` | Fix when a config file with extension .config | `tests/property/test_loader_props.py::test_ini_extension_alias_equivalence` |
| `9a38080fe36c055a636c9e24e8d2e012a3b88ca8` | 2019-12-17 | `simpleconf.py` | Fix _with | `tests/property/test_config_props.py::test_profile_load_switch_and_restore_roundtrip` |
| `23727ddfa5e5adf97c957e950e45c9f28cda41ea` | 2019-07-16 | `simpleconf.py` | Fix BoxList not imported | `tests/property/test_loader_props.py::test_loaders_preserve_nested_containers` |
| `f256a3ee376e24e0c8fe66a8af1e546bdebd81dc` | 2019-07-16 | `simpleconf.py` | Fix box_intact_types not applied on update temporarily. Waiting for python-box update for a permnant fix. | `tests/property/test_loader_props.py::test_loaders_preserve_nested_containers` |
| `7dfdfede3407e0c5f632c2f6ac8069f651872312` | 2019-06-16 | `-` | Fix Path issue with python3.5-6 | null — tests only (tests/fixt_simpleconf.py path handling) |
| `d8846f53075001363977b6c395c7c7e88eac7110` | 2019-06-16 | `setup.py` | Fix pyproject.toml | null — packaging/build configuration only (setup.py removed, pyproject package path corrected) - no runtime code change |
| `eb540330d0c4205e15c363352da6a24b2e689abc` | 2019-04-27 | `simpleconf.py` | Fix _profile fitted in config | `tests/property/test_config_props.py::test_profile_load_switch_and_restore_roundtrip` |
| `8ffcce1a9826ca6d543630a3c61eef4079f94fd2` | 2019-04-17 | `simpleconf.py` | Fix: default for ini configuration, populate late loaded configuraion. 0.0.4 | `tests/property/test_loader_props.py::test_late_config_overrides_and_ini_defaults` |

## New bugs discovered

While writing these tests a bug in the current code was found and is documented with a minimal reproducer in `tests/property/NEW_BUGS.md`; library code was not patched here:

- `ProfileConfig.use_profile(..., copy=True)` mutates the source config for shared nested mappings

## Pre-fix verification (parent run)

Each test's `pre_fix_commit` was checked out in a temporary git worktree, `tests/property/` was copied there, and the test was run with the repository venv (`PYTHONPATH=<worktree>`). "failed" = an assertion failed on pre-fix code; "errored" = collection/import error because a symbol or API used by the test did not exist yet at the pre-fix commit. Raw results: `tests/property/verification.json`.

| test nodeid | pre-fix commit | result at pre-fix | observed |
|---|---|---|---|
| `tests/property/test_loader_props.py::test_directive_detection_on_unreadable_sources` | `ffce2d7103fb61bf73b225f14c33959319da4620` | errored at pre-fix |  |
| `tests/property/test_config_props.py::test_public_api_exports` | `a73b94eb771a71e5b8f42d28ead208db7662466f` | errored at pre-fix |  |
| `tests/property/test_loader_props.py::test_loader_path_interface_and_sync_async_equivalence` | `a74a7afb35c3dc4a62933ef9454c12feb7029e21` | errored at pre-fix |  |
| `tests/property/test_loader_props.py::test_toml_sync_async_modifier_equivalence` | `91f54b87cb72593855dd26b4ce5b11db2eece647` | errored at pre-fix |  |
| `tests/property/test_config_props.py::test_profile_load_switch_and_restore_roundtrip` | `155ead004633a6476785b99d3c1ede30ea9bd596` | failed (assertion) at pre-fix | portError: cannot import name 'ProfileConfig' from 'simpleconf' (/home/pwwang/github/.opt-run/property/prefix/python-simpleconf-155ead0046/simpleconf.py) |
| `tests/property/test_config_props.py::test_submodule_first_import_has_no_cycle` | `a7ec80b8c9d45fcabcf53a07d2bb2ffc92cd6d6b` | errored at pre-fix |  |
| `tests/property/test_loader_props.py::test_ini_extension_alias_equivalence` | `3d792586b06e18dcebac3ef517438dda9047552d` | failed (assertion) at pre-fix | E   ModuleNotFoundError: No module named 'simpleconf.utils'; 'simpleconf' is not a package |
| `tests/property/test_loader_props.py::test_loaders_preserve_nested_containers` | `49052ee836d401c13d03c5973d0415536ba81d25` | failed (assertion) at pre-fix | E   ModuleNotFoundError: No module named 'box' |
| `tests/property/test_loader_props.py::test_late_config_overrides_and_ini_defaults` | `3e971ca651d4edceb2ecf12f2d40b01f24430f9e` | failed (assertion) at pre-fix | E       # The test always failed when commented parts were varied together. |

Summary: 9 mapped tests; errored: 5, failed (assertion): 4.
