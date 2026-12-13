from .strategy import Strategy

REGISTRY_STRATEGIES: dict[str, type[Strategy]] = {}


def register_strategy(channel: str):
    def decorator(strategy: type[Strategy]) -> type[Strategy]:
        if channel in REGISTRY_STRATEGIES:
            raise ValueError(f"Strategy for channel '{channel}' is already registered.")
        REGISTRY_STRATEGIES[channel] = strategy
        return strategy

    return decorator
