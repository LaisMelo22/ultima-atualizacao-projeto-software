from __future__ import annotations
from ..behavioral.observer import Subject
from .db import PortfolioDB
from ..domain.models import AtivoBase

class ObservablePortfolio(Subject):
    def __init__(self):
        super().__init__()
        self._db = PortfolioDB()

    def adicionar_ativo(self, user_id: int, ativo: AtivoBase) -> int:
        row_id = self._db.adicionar_ativo(user_id, ativo)
        self.notify("ativo_adicionado", {"user_id": user_id, "id": row_id})
        return row_id

    def remover_por_id(self, row_id: int):
        self._db.remover_por_id(row_id)
        self.notify("ativo_removido", {"id": row_id})

    def listar_carteira(self, user_id: int):
        return self._db.listar_carteira(user_id)

    def listar_todos(self):
        return self._db.listar_todos()

    def obter_ultimo(self, user_id: int):
        return self._db.obter_ultimo(user_id)
