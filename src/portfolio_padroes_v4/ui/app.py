from __future__ import annotations
import customtkinter as ctk
from tkinter import ttk, messagebox, filedialog
from ..structural.facade import PortfolioFacade
from ..behavioral.strategy import BrutoStrategy, PercentualStrategy, CalcTotalStrategy
from ..behavioral.command import CommandManager, AddAtivoCommand, CloneUltimoCommand
from ..behavioral.observer import Observer
from ..implementacao.relatorio import Relatorio, TextoRenderer, JsonRenderer
from ..structural.adapter import ExternalAtivoAdapter

class PortfolioApp(ctk.CTk, Observer):
    def __init__(self):
        super().__init__()
        self.title("Portfólio - Padrões")
        self.geometry("1000x700")

        self.facade = PortfolioFacade()
        self.observable = self.facade.get_observable()
        self.observable.attach(self)

        self.cmd = CommandManager()

        ctk.CTkLabel(self, text="User ID:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.entry_user = ctk.CTkEntry(self, width=80)
        self.entry_user.insert(0, "1")
        self.entry_user.grid(row=0, column=1, padx=5, pady=5, sticky="w")

        ctk.CTkLabel(self, text="Padrão criação:").grid(row=0, column=2, padx=5, pady=5, sticky="w")
        self.var_padrao = ctk.StringVar(value="Builder")
        ctk.CTkOptionMenu(self, values=["Builder","Factory Method","Abstract Factory"], variable=self.var_padrao).grid(row=0, column=3, padx=5, pady=5)

        # dados ativo
        ctk.CTkLabel(self, text="Nome:").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.entry_nome = ctk.CTkEntry(self, width=150); self.entry_nome.grid(row=1, column=1, padx=5, pady=5)

        ctk.CTkLabel(self, text="Qtd:").grid(row=1, column=2, padx=5, pady=5, sticky="w")
        self.entry_qtd = ctk.CTkEntry(self, width=70); self.entry_qtd.grid(row=1, column=3, padx=5, pady=5)

        ctk.CTkLabel(self, text="Preço:").grid(row=1, column=4, padx=5, pady=5, sticky="w")
        self.entry_preco = ctk.CTkEntry(self, width=90); self.entry_preco.grid(row=1, column=5, padx=5, pady=5)

        ctk.CTkLabel(self, text="Tipo:").grid(row=1, column=6, padx=5, pady=5, sticky="w")
        self.tipo_var = ctk.StringVar(value="acao")
        ctk.CTkOptionMenu(self, values=["acao","cripto","outro"], variable=self.tipo_var).grid(row=1, column=7, padx=5, pady=5)

        # strategy
        frame_s = ctk.CTkFrame(self)
        frame_s.grid(row=2, column=0, columnspan=8, padx=5, pady=5, sticky="ew")
        ctk.CTkLabel(frame_s, text="Strategy:").grid(row=0, column=0, padx=5, pady=5)
        self.var_strategy = ctk.StringVar(value="Bruto")
        ctk.CTkOptionMenu(frame_s, values=["Bruto","Percentual"], variable=self.var_strategy, command=lambda _: self._refresh()).grid(row=0, column=1, padx=5, pady=5)
        ctk.CTkLabel(frame_s, text="Taxa %:").grid(row=0, column=2, padx=5, pady=5)
        self.entry_taxa = ctk.CTkEntry(frame_s, width=70); self.entry_taxa.insert(0,"2.0"); self.entry_taxa.grid(row=0, column=3, padx=5, pady=5)

        # botoes
        ctk.CTkButton(self, text="Adicionar", command=self.adicionar_ativo).grid(row=3, column=0, padx=5, pady=5)
        ctk.CTkButton(self, text="Listar", command=self.listar_carteira).grid(row=3, column=1, padx=5, pady=5)
        ctk.CTkButton(self, text="Listar TUDO", command=self.listar_tudo).grid(row=3, column=2, padx=5, pady=5)
        ctk.CTkButton(self, text="Calcular total", command=self.calcular_total).grid(row=3, column=3, padx=5, pady=5)
        ctk.CTkButton(self, text="Clonar", command=self.clonar_ultimo).grid(row=3, column=4, padx=5, pady=5)
        ctk.CTkButton(self, text="Undo", command=self.desfazer).grid(row=3, column=5, padx=5, pady=5)
        ctk.CTkButton(self, text="Redo", command=self.refazer).grid(row=3, column=6, padx=5, pady=5)
        ctk.CTkButton(self, text="Importar (Adapter)", command=self.importar_externo).grid(row=3, column=7, padx=5, pady=5)

        ctk.CTkLabel(self, text="Relatório:").grid(row=3, column=8, padx=5, pady=5)
        self.var_formato = ctk.StringVar(value="txt")
        ctk.CTkOptionMenu(self, values=["txt","json"], variable=self.var_formato).grid(row=3, column=9, padx=5, pady=5)
        ctk.CTkButton(self, text="Exportar", command=self.exportar_relatorio).grid(row=3, column=10, padx=5, pady=5)

        # tree
        self.tree = ttk.Treeview(self, columns=("Nome","Quantidade","Preço","Tipo","Total","ID"), show="headings", height=18)
        for col in ("Nome","Quantidade","Preço","Tipo","Total","ID"):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=130 if col=="Nome" else 80)
        self.tree.grid(row=4, column=0, columnspan=11, padx=5, pady=5, sticky="nsew")

        self.label_total = ctk.CTkLabel(self, text="Valor total: R$0.00", font=("Arial", 14))
        self.label_total.grid(row=5, column=0, columnspan=5, padx=5, pady=5, sticky="w")

        self.columnconfigure(10, weight=1)
        self.rowconfigure(4, weight=1)

    # Observer
    def update(self, event: str, data=None):
        if event in ("ativo_adicionado","ativo_removido"):
            self._refresh()

    def _get_strategy(self) -> CalcTotalStrategy:
        if self.var_strategy.get() == "Percentual":
            try:
                pct = float(self.entry_taxa.get())/100.0
            except ValueError:
                pct = 0.0
            return PercentualStrategy(taxa=pct)
        return BrutoStrategy()

    def _criar_ativo(self, tipo, nome, qtd, preco):
        return self.facade.criar_ativo(self.var_padrao.get(), tipo, nome, qtd, preco)

    def adicionar_ativo(self):
        try:
            user_id = int(self.entry_user.get())
            nome = self.entry_nome.get().strip()
            qtd = int(self.entry_qtd.get())
            preco = float(self.entry_preco.get())
            tipo = self.tipo_var.get()
            ativo = self._criar_ativo(tipo, nome, qtd, preco)
            self.cmd.run(AddAtivoCommand(self.observable, user_id, ativo))
        except ValueError:
            messagebox.showerror("Erro","Preencha os campos.")

    def listar_carteira(self):
        for r in self.tree.get_children(): self.tree.delete(r)
        try:
            user_id = int(self.entry_user.get())
        except ValueError:
            messagebox.showerror("Erro","User ID inválido")
            return
        itens = self.facade.listar(user_id)
        strat = self._get_strategy()
        for (nome, qtd, preco, tipo, _id) in itens:
            tot = strat.total_item(qtd, preco)
            self.tree.insert("", "end", values=(nome, qtd, f"{preco:.2f}", tipo, f"{tot:.2f}", _id))
        self.calcular_total()

    def listar_tudo(self):
        for r in self.tree.get_children(): self.tree.delete(r)
        itens = self.facade.listar_todos()
        strat = self._get_strategy()
        for (user_id, nome, qtd, preco, tipo, _id) in itens:
            tot = strat.total_item(qtd, preco)
            self.tree.insert("", "end", values=(f"[U{user_id}] {nome}", qtd, f"{preco:.2f}", tipo, f"{tot:.2f}", _id))
        pares = [(qtd, preco) for (_u,_n,qtd,preco,_t,_i) in itens]
        self.label_total.configure(text=f"Valor total (todos): R${strat.total_geral(pares):.2f}")

    def calcular_total(self):
        try:
            user_id = int(self.entry_user.get())
            itens = self.facade.listar(user_id)
            strat = self._get_strategy()
            pares = [(qtd, preco) for (_n,qtd,preco,_t,_i) in itens]
            self.label_total.configure(text=f"Valor total: R${strat.total_geral(pares):.2f}")
        except ValueError:
            pass

    def clonar_ultimo(self):
        try:
            user_id = int(self.entry_user.get())
            self.cmd.run(CloneUltimoCommand(self.observable, user_id))
        except ValueError:
            messagebox.showerror("Erro","User ID inválido")

    def desfazer(self):
        self.cmd.undo()
        self._refresh()

    def refazer(self):
        self.cmd.redo()
        self._refresh()

    def exportar_relatorio(self):
        try:
            user_id = int(self.entry_user.get())
        except ValueError:
            messagebox.showerror("Erro","User ID inválido")
            return
        itens = self.facade.listar(user_id)
        fmt = self.var_formato.get()
        renderer = JsonRenderer() if fmt == "json" else TextoRenderer()
        rel = Relatorio(renderer)
        conteudo = rel.gerar(itens)
        path = filedialog.asksaveasfilename(defaultextension=f".{fmt}")
        if not path: return
        with open(path,"w",encoding="utf-8") as f:
            f.write(conteudo)
        messagebox.showinfo("Relatório","Arquivo salvo.")

    def importar_externo(self):
        external = {"ticker":"MGLU3","amount":5,"price":2.9,"kind":"acao"}
        adapter = ExternalAtivoAdapter(external)
        ativo = adapter.to_ativo()
        try:
            user_id = int(self.entry_user.get())
            self.cmd.run(AddAtivoCommand(self.observable, user_id, ativo))
        except ValueError:
            messagebox.showerror("Erro","User ID inválido")

    def _refresh(self):
        try:
            self.listar_carteira()
        except Exception:
            pass
