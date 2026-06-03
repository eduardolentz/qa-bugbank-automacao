# 🤝 Guia de Contribuição

Como adicionar novos testes, Page Objects e documentar bugs neste projeto.

---

## Antes de começar

```bash
# Clone o repositório
git clone https://github.com/eduardolentz/qa-bugbank-automacao.git
cd qa-bugbank-automacao

# Crie e ative o ambiente virtual
python -m venv venv
.\venv\Scripts\Activate.ps1        # Windows
source venv/bin/activate           # Mac/Linux

# Instale as dependências
pip install -r requirements.txt
playwright install
```

---

## Como adicionar um novo caso de teste

### 1. Verifique se precisa de um novo Page Object

Se o novo teste interage com uma **página que ainda não tem Page Object**,
crie o arquivo em `pages/nome_da_pagina.py` seguindo o padrão:

```python
# pages/transferencia_page.py
class TransferenciaPage:
    def __init__(self, page):
        self.page = page
        # Defina os seletores aqui
        self.campo_conta_destino = page.locator('input[name="accountNumber"]')
        self.campo_valor = page.locator('input[name="transferValue"]')
        self.btn_transferir = page.locator("button:has-text('Transferir agora')")

    def transferir(self, conta: str, valor: str):
        self.campo_conta_destino.fill(conta)
        self.campo_valor.fill(valor)
        self.btn_transferir.click()
```

### 2. Adicione o teste no arquivo correto

- **Comportamento correto** → `tests/test_cadastro.py` (ou crie `tests/test_nome.py`)
- **Bug documentado** → `tests/test_bugs.py`

```python
# Estrutura padrão de um novo teste
def test_ct11_meu_novo_cenario(self, page):
    """
    Dado que [pré-condição]
    Quando [ação]
    Então [resultado esperado]
    """
    # Arrange — prepara
    cadastro = CadastroPage(page)
    cadastro.abrir_formulario()

    # Act — executa
    cadastro.cadastrar(email="ct11@teste.com", nome="Teste", senha="123456")

    # Assert — verifica
    mensagem = cadastro.texto_modal()
    assert "esperado" in mensagem, f"Recebi: '{mensagem}'"
```

### 3. Convenções de nomenclatura

| Item | Padrão | Exemplo |
|------|--------|---------|
| Arquivo de teste | `test_` + funcionalidade | `test_transferencia.py` |
| Função de teste | `test_` + id + descrição | `test_ct11_transferencia_sucesso` |
| Page Object | NomeDaPagina + Page | `TransferenciaPage` |
| Método de ação | verbo + objeto | `preencher_valor`, `clicar_transferir` |

---

## Como documentar um novo bug

### 1. Adicione o teste em `tests/test_bugs.py`

```python
@pytest.mark.xfail(
    reason="BUG-002: descrição curta do bug",
    strict=True
)
def test_bug_002_descricao(self, page):
    """Documenta o BUG-002."""
    # Reproduz o bug
    # A assert abaixo FALHA enquanto o bug existir (xfail esperado)
    assert "comportamento correto" in resultado
```

### 2. Gere o relatório de bug

Adicione um teste `test_bug_002_gerar_relatorio` que chama `gerar_relatorio_bug()`.
Isso cria automaticamente o arquivo `bugs/BUG-002.md`.

### 3. Atualize quando o bug for corrigido

Se o bug for corrigido:
1. Mude `status="aberto"` para `status="corrigido"` no `gerar_relatorio_bug()`
2. Remova ou comente o `@pytest.mark.xfail` do teste
3. O teste agora deve **passar** normalmente

---

## Como inspecionar seletores

Antes de escrever um Page Object, sempre inspecione o DOM real:

```python
# debug.py — rode com: python debug.py
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False, slow_mo=500)
    page = browser.new_page(base_url="https://bugbank.netlify.app")
    page.goto("/")

    # Navegue até a tela que quer testar, depois:
    seletores = [
        "#meu-seletor",
        "button:has-text('Texto do botão')",
        'input[name="campo"]',
    ]
    for s in seletores:
        print(f"{page.locator(s).count()}x  {s}")

    input("Inspecione o browser e pressione Enter...")
    browser.close()
```

---

## Rodando os testes

```bash
# Todos os testes
pytest tests/ -v

# Só os testes funcionais
pytest tests/test_cadastro.py -v

# Só os testes de bug
pytest tests/test_bugs.py -v

# Com browser visível e lento (ótimo para debug)
pytest tests/ -v --headed --slowmo=800

# Parar no primeiro erro
pytest tests/ -v -x
```

---

## Fluxo de contribuição (Git)

```bash
# Crie uma branch para sua contribuição
git checkout -b feat/test-transferencia

# Faça as alterações e commit
git add .
git commit -m "feat: adiciona testes de transferência CT-11 a CT-15"

# Envie para o GitHub
git push origin feat/test-transferencia
```