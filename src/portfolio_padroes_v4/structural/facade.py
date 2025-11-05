from __future__ import annotations
from ..data.observable_portfolio import ObservablePortfolio
from ..creation.builder import AtivoBuilder
from ..creation.factory import AtivoFactory
from ..creation.abstract_factory import AcaoFactory, CriptoFactory, OutroFactory

class PortfolioFacade:
    def __init__(self):
        self.portfolio = ObservablePortfolio()

    def criar_ativo(self, modo: str, tipo: str, nome: str, qtd: int, preco: float):
        modo = (modo or "builder").lower()
        if modo == "builder":
            return (AtivoBuilder()
                    .set_nome(nome)
                    .set_quantidade(qtd)
                    .set_preco(preco)
                    .set_tipo(tipo)
                    .build())
        elif modo == "factory method":
            return AtivoFactory.criar(tipo, nome, qtd, preco)
        else:
            fabrica = {"acao": AcaoFactory(), "cripto": CriptoFactory(), "outro": OutroFactory()}.get(tipo, OutroFactory())
            return fabrica.criar_ativo(nome, qtd, preco)

    def adicionar_ativo(self, user_id: int, ativo):
        return self.portfolio.adicionar_ativo(user_id, ativo)

    def listar(self, user_id: int):
        return self.portfolio.listar_carteira(user_id)

    def listar_todos(self):
        return self.portfolio.listar_todos()

    def get_observable(self):
        return self.portfolio
