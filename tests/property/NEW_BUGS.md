# New bug found while property testing

## `ProfileConfig.use_profile(..., copy=True)` mutates the source config for shared nested mappings

When the base profile and target profile both contain a nested mapping under the
same key, `use_profile(conf, target, base=..., copy=True)` merges the target's
nested mapping into a dict object shared with the original `conf`, so the
"copy" operation mutates the original configuration as well.

Minimal reproducer:

```python
from copy import deepcopy
from simpleconf import ProfileConfig

pools = {
    "default": {"db": {"host": "localhost"}},
    "alt": {"db": {"port": 5432}},
}
conf = ProfileConfig.load(pools, base="default")
before = deepcopy(dict(ProfileConfig.detach(conf)))
copied = ProfileConfig.use_profile(conf, "alt", base="default", copy=True)
after = dict(ProfileConfig.detach(conf))

print("before:", before)
print("copy:", dict(ProfileConfig.detach(copied)))
print("after:", after)
```

Expected: `after == before` (and still `{"db": {"host": "localhost"}}`), because
`copy=True` should not mutate `conf`.

Actual: `after` is `{"db": {"host": "localhost", "port": 5432}}` — the copied
result's target profile data leaked into the original `conf`'s nested `db`
mapping (`ProfileConfig.use_profile` at `simpleconf/config.py` shares nested
objects between `conf`, `pool`, and the copy during `update_recursively`).
