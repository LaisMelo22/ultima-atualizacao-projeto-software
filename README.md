# Projeto: Portfólio com Padrões de Projeto (Python + Tkinter + SQLite)

Este projeto foi feito para demonstrar **padrões de projeto** em um contexto simples: um aplicativo de **gerenciamento de portfólio de investimentos** (ações, cripto, outros).
A ideia é conseguir enxergar claramente **quais padrões foram usados**, **onde** e **por quê**.

---

## Objetivos do projeto

1. Mostrar uso de **padrões criacionais**, **estruturais** e **comportamentais** em um código real.
2. Manter uma interface gráfica simples (CustomTkinter) para **demonstrar ao vivo**.
3. Usar SQLite com **Singleton** e **estado compartilhado** para facilitar o exemplo.
4. Ter exemplos que possam ser “acionados” por botões: adicionar, clonar, desfazer, exportar, mudar estratégia etc.

---

## Tecnologias

- **Python 3.10+**
- **customtkinter** (UI)
- **sqlite3** (banco local)
- Estrutura de pacote: `src/portfolio_padroes_v4/...`

Para rodar:

```bash
pip install -e .
portfolio-padroes-v4
# ou
python -m portfolio_padroes_v4.main
```

---

## Estrutura de Pastas

```text
portfolio-padroes-v4-full/
  pyproject.toml
  README.md
  src/
    portfolio_padroes_v4/
      __init__.py
      main.py
      domain/
        models.py
      data/
        db.py
        observable_portfolio.py
      creation/
        factory.py
        abstract_factory.py
        builder.py
        prototype.py
      behavioral/
        strategy.py
        command.py
        observer.py
      structural/
        facade.py
        adapter.py
      implementacao/
        relatorio.py
      ui/
        app.py
```

---

## Padrões Implementados

### 1. Padrões Criacionais

> Esses padrões aparecem na pasta `creation/` e em `data/`.

1. **Singleton**  
   - **Onde:** `data/db.py` → classe `DatabaseConnection`.  
   - **O que faz:** garante **uma única** conexão com o SQLite para toda a aplicação.  
   - **Por que:** conexão com banco é recurso compartilhado → não queremos várias abertas.

2. **Monostate (Borg)**  
   - **Onde:** `data/db.py` → classe `PortfolioDB`.  
   - **O que faz:** você pode criar várias instâncias de `PortfolioDB`, mas todas compartilham o **mesmo dicionário interno** (`__shared_state`).  
   - **Por que:** assim qualquer parte da aplicação enxerga a mesma carteira, sem precisar passar a instância.

3. **Factory Method**  
   - **Onde:** `creation/factory.py` → `AtivoFactory.criar(...)`.  
   - **O que faz:** recebe uma string (`"acao"`, `"cripto"`, `"outro"`) e devolve o objeto certo (`Acao`, `Cripto`, `OutroAtivo`).  
   - **Por que:** a UI só manda o tipo; quem decide a classe concreta é a fábrica.

4. **Abstract Factory**  
   - **Onde:** `creation/abstract_factory.py` → `AcaoFactory`, `CriptoFactory`, `OutroFactory`.  
   - **O que faz:** todas têm a **mesma interface** (`criar_ativo(...)`), mas cada uma cria uma “família” de objeto.  
   - **Por que:** isso permite trocar a fábrica inteira sem mudar a chamada na UI.

5. **Builder**  
   - **Onde:** `creation/builder.py` → `AtivoBuilder`.  
   - **O que faz:** monta o ativo **passo a passo** (`set_nome(...)`, `set_quantidade(...)`, etc.) e no final chama `build()`, que valida e cria.  
   - **Por que:** no formulário da UI os campos chegam separados, então o builder encaixa bem.

6. **Prototype**  
   - **Onde:** `creation/prototype.py` → `AtivoPrototype`.  
   - **O que faz:** permite **clonar** um ativo já configurado.  
   - **Como é usado:** na UI tem o botão de “Clonar Último”, que pega o último do banco e duplica.



---

### 2. Padrões Estruturais

> Esses padrões aparecem em `structural/` e em `implementacao/`.

1. **Bridge**  
   - **Onde:** `implementacao/relatorio.py` → `Relatorio(renderer)`, `TextoRenderer`, `JsonRenderer`.  
   - **O que faz:** separa **o que** vai ser gerado (relatório da carteira) de **como** vai ser exibido (texto ou JSON).  
   - **Como mostrar:** na UI dá pra escolher o formato e exportar sem mudar o relatório.

2. **Facade**  
   - **Onde:** `structural/facade.py` → `PortfolioFacade`.  
   - **O que faz:** esconde a complexidade de: criar ativo (pode ser Builder, Factory Method ou Abstract Factory) + salvar no banco + listar.  
   - **Por que:** a UI passa a falar com **uma classe** só, em vez de falar com o banco, mais criação, mais observable.

3. **Adapter**  
   - **Onde:** `structural/adapter.py` → `ExternalAtivoAdapter`.  
   - **O que faz:** recebe dados “estranhos” (ex.: `{"ticker": "MGLU3", "amount": 5, "price": 2.90, "kind": "acao"}`) e converte para o modelo do sistema usando a fábrica.  
   - **Como mostrar:** tem um botão “Importar (Adapter)” na UI que simula entrada externa e cadastra como se fosse nativo.

---

### 3. Padrões Comportamentais

> Esses ficam em `behavioral/` e são usados direto na UI.

1. **Strategy**  
   - **Onde:** `behavioral/strategy.py`.  
   - **O que faz:** define **políticas de cálculo** do total:  
     - `BrutoStrategy` → soma normal  
     - `PercentualStrategy` → soma com taxa (%)  
   - **Como mostrar:** na UI tem o combobox “Strategy total”, você troca e a coluna “Total” e o “Valor total” mudam.

2. **Command**  
   - **Onde:** `behavioral/command.py`.  
   - **O que faz:** cada ação (adicionar ativo, clonar último) vira um **comando** com `execute()` e `undo()`.  
   - **Tem também:** `CommandManager` que guarda pilhas de undo/redo.  
   - **Como mostrar:**  
     1. adiciona um ativo;  
     2. clica “Undo” → ele some;  
     3. clica “Redo” → ele volta.

3. **Observer**  
   - **Onde:**  
     - base: `behavioral/observer.py`  
     - uso: `data/observable_portfolio.py` (o “sujeito”)  
     - UI: `ui/app.py` (a tela vira “observadora”)  
   - **O que faz:** sempre que a carteira muda (adiciona, remove, clona), o sujeito chama `notify(...)` e a UI atualiza a listagem.  
   - **Por que:** isso separa o modelo da interface.

---

## Fluxo da Aplicação

1. O usuário abre a janela (`main.py` → `PortfolioApp`).
2. Digita o **User ID**.
3. Escolhe o **padrão de criação** (Builder / Factory / Abstract Factory).
4. Preenche nome, quantidade, preço e tipo.
5. Clica em **Adicionar**:
   - a UI pede para a **Facade** criar o ativo;
   - a Facade usa o padrão de criação selecionado;
   - o ativo é salvo no banco via **ObservablePortfolio**;
   - o Observable notifica a UI (Observer);
   - a UI lista novamente;
   - o Command grava a ação para poder desfazer.
6. Se o usuário quiser **clonar** o último, clica em “Clonar”: usa **Prototype** + **Command**.
7. Se quiser **mudar o cálculo**, troca a Strategy.
8. Se quiser **exportar**, usa o Bridge (txt/json).

---

## Como rodar

```bash
cd portfolio-padroes-v4-full
pip install -e .
portfolio-padroes-v4
# ou
python -m portfolio_padroes_v4.main
```

Se estiver no Windows e o comando não for reconhecido, use o `python -m ...` que funciona.

---

## Conclusão

Este projeto está pronto para ser apresentado como projeto de padrões porque:

- contém mais de um padrão por categoria;
- cada padrão está em arquivo próprio;
- a interface possui botões que disparam os padrões (o professor vê funcionando);
- o código está organizado em pastas temáticas.

Use este README como base para entregar ou enviar pelo Git/GitHub.
