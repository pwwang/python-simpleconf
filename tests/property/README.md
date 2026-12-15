# Property tests for python-simpleconf
Purpose: Hypothesis property tests derived from historical bug fixes, covering
general invariants for directive safety, loader path/sync-async equivalence,
TOML modifier handling, INI aliases and merge ordering, profile round-trips,
public API exports, and import-cycle freedom.
Run from the repository root:
```bash
/home/pwwang/github/python-simpleconf/.venv/bin/python -m pytest tests/property -p no:cacheprovider -o addopts="" -q
```
Hypothesis settings: `max_examples=50`, `deadline=None`, `database=None`; tests
using `tmp_path` suppress only `HealthCheck.function_scoped_fixture`.
All tests are offline, deterministic, and write files only under pytest `tmp_path`.
See `mapping.json` and `MAPPING.md` for the commit-to-test mapping.
