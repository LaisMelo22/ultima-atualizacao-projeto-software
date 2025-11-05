from __future__ import annotations
from ..domain.models import AtivoBase
from .factory import AtivoFactory

class AtivoBuilder:
    def __init__(self):
        self._nome = None
        self._quantidade = 0
        self._preco = 0.0
        self._tipo = "outro"

    def set_nome(self, nome: str): self._nome = nome; return self
    def set_quantidade(self, qtd: int): self._quantidade = int(qtd); return self
    def set_preco(self, preco: float): self._preco = float(preco); return self
    def set_tipo(self, tipo: str): self._tipo = tipo; return self

    def build(self) -> AtivoBase:
        if not self._nome: raise ValueError("Nome vazio")
        if self._quantidade <= 0: raise ValueError("Qtd > 0")
        if self._preco <= 0: raise ValueError("Preço > 0")
        return AtivoFactory.criar(self._tipo, self._nome, self._quantidade, self._preco)
