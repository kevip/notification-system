import importlib
import pkgutil


def set_strategies() -> None:
    for module in pkgutil.iter_modules(__path__):
        if module.name not in ("context", "registry", "strategy"):
            importlib.import_module(f"{__name__}.{module.name}")
