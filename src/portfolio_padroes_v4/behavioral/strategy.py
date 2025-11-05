from __future__ import annotations
from abc import ABC, abstractmethod

class CalcTotalStrategy(ABC):
    @abstractmethod
    def total_item(self, quantidade: int, preco: float) -> float: ...
    @abstractmethod
    def total_geral(self, itens: list[tuple[int, float]]) -> float: ...

class BrutoStrategy(CalcTotalStrategy):
    def total_item(self, quantidade: int, preco: float) -> float:
        return float(quantidade) * float(preco)
    def total_geral(self, itens: list[tuple[int, float]]) -> float:
        return sum(q*p for q,p in itens)

class PercentualStrategy(CalcTotalStrategy):
    def __init__(self, taxa: float = 0.0):
        self.taxa = float(taxa)
    def total_item(self, quantidade: int, preco: float) -> float:
        bruto = quantidade * preco
        return bruto * (1 + self.taxa)
    def total_geral(self, itens: list[tuple[int, float]]) -> float:
        bruto = sum(q*p for q,p in itens)
        return bruto * (1 + self.taxa)
