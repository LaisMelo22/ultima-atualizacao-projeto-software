from __future__ import annotations
from ..creation.factory import AtivoFactory

class ExternalAtivoAdapter:
    def __init__(self, external: dict):
        self.external = external

    def to_ativo(self):
        nome = self.external.get("ticker") or self.external.get("nome") or "DESCONHECIDO"
        qtd = int(self.external.get("amount") or self.external.get("quantidade") or 0)
        preco = float(self.external.get("price") or self.external.get("preco") or 0)
        tipo = (self.external.get("kind") or self.external.get("tipo") or "outro").lower()
        return AtivoFactory.criar(tipo, nome, qtd, preco)
