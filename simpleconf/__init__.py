__all__ = ["Config", "ProfileConfig"]

__version__ = "0.9.8"

_SUBMODULES = ("config", "utils", "caster", "exceptions", "loaders")


def __getattr__(name: str):
    # Imported lazily: simpleconf.config pulls in the loaders/caster stack,
    # which is not needed just to import the package.
    from importlib import import_module

    if name in ("Config", "ProfileConfig"):
        config = import_module(f"{__name__}.config")
        globals()["Config"] = config.Config
        globals()["ProfileConfig"] = config.ProfileConfig
        return globals()[name]
    if name in _SUBMODULES:
        module = import_module(f"{__name__}.{name}")
        globals()[name] = module
        return module
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
