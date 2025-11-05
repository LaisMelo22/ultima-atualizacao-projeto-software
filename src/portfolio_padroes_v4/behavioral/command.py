from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Optional
from ..data.observable_portfolio import ObservablePortfolio
from ..domain.models import AtivoBase
from ..creation.prototype import AtivoPrototype

class Command(ABC):
    @abstractmethod
    def execute(self) -> None: ...
    @abstractmethod
    def undo(self) -> None: ...

class CommandManager:
    def __init__(self):
        self._undo_stack: list[Command] = []
        self._redo_stack: list[Command] = []

    def run(self, cmd: Command):
        cmd.execute()
        self._undo_stack.append(cmd)
        self._redo_stack.clear()

    def undo(self):
        if not self._undo_stack: return
        cmd = self._undo_stack.pop()
        cmd.undo()
        self._redo_stack.append(cmd)

    def redo(self):
        if not self._redo_stack: return
        cmd = self._redo_stack.pop()
        cmd.execute()
        self._undo_stack.append(cmd)

class AddAtivoCommand(Command):
    def __init__(self, observable: ObservablePortfolio, user_id: int, ativo: AtivoBase):
        self.observable = observable
        self.user_id = user_id
        self.ativo = ativo
        self.row_id: Optional[int] = None

    def execute(self) -> None:
        self.row_id = self.observable.adicionar_ativo(self.user_id, self.ativo)

    def undo(self) -> None:
        if self.row_id is not None:
            self.observable.remover_por_id(self.row_id)

class CloneUltimoCommand(Command):
    def __init__(self, observable: ObservablePortfolio, user_id: int):
        self.observable = observable
        self.user_id = user_id
        self.row_id: Optional[int] = None

    def execute(self) -> None:
        row = self.observable.obter_ultimo(self.user_id)
        if not row: return
        nome, qtd, preco, tipo, _ = row
        proto = AtivoPrototype(nome, qtd, preco)
        clone = proto.clone()
        self.row_id = self.observable.adicionar_ativo(self.user_id, clone)

    def undo(self) -> None:
        if self.row_id is not None:
            self.observable.remover_por_id(self.row_id)
