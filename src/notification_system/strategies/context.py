from .strategy import Strategy


class Context:
    def __init__(self, strategy):
        self._strategy = strategy

    @property
    def strategy(self) -> Strategy:
        return self._strategy

    @strategy.setter
    def strategy(self, strategy: Strategy) -> Strategy:
        self._strategy = strategy
        return self._strategy

    def execute(self) -> None:
        print("Context: running notification...")
        self.strategy.notify()
