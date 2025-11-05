from abc import ABC, abstractmethod

class Observer(ABC):
    @abstractmethod
    def update(self, event: str, data=None):
        ...

class Subject:
    def __init__(self):
        self._observers: list[Observer] = []

    def attach(self, obs: Observer):
        self._observers.append(obs)

    def detach(self, obs: Observer):
        self._observers.remove(obs)

    def notify(self, event: str, data=None):
        for obs in self._observers:
            obs.update(event, data)
