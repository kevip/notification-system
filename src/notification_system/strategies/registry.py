from .strategy import Strategy

REGISTRY_STRATEGIES: dict[str, Strategy] = {}


def register_strategy(channel: str):
    def decorator(strategy: Strategy):
        if channel in REGISTRY_STRATEGIES:
            raise ValueError(f"Strategy for channel '{channel}' is already registered.")
        REGISTRY_STRATEGIES[channel] = strategy
        print("registering strategy...", REGISTRY_STRATEGIES)
        return strategy

    return decorator
