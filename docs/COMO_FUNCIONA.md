# 📖 Como funciona este projeto

Guia didático da arquitetura e decisões técnicas do projeto de automação.

---

## Visão geral

Este projeto automatiza testes end-to-end do [BugBank](https://bugbank.netlify.app)
usando **Playwright + Python**. O Playwright controla um browser real (Chromium),
reproduzindo exatamente as ações que um usuário faria manualmente.

```
pytest (orquestrador)
  └── conftest.py (configura browser + gera relatório)
       └── tests/test_cadastro.py (casos de teste)
            └── pages/cadastro_page.py (como interagir com a página)
                 └── Playwright → Chromium → bugbank.netlify.app
```

---

## Page Object Model (POM)

O padrão mais importante do projeto. Separa duas responsabilidades:

| Arquivo | Responsabilidade |
|---------|-----------------|
| `pages/cadastro_page.py` | **Como** interagir com a página (seletores, ações) |
| `tests/test_cadastro.py` | **O que** verificar (cenários, assertions) |

### Por que isso importa?

Imagine que o BugBank muda o botão "Cadastrar" de `id="btnRegister"` para
`id="btn-register"`. Sem POM, você precisaria corrigir em cada teste.
Com POM, corrige em **um único lugar** — na `CadastroPage`.

```python
# SEM POM — seletor espalhado em todo teste
def test_cadastro(page):
    page.locator('#btnRegister').click()   # aqui
    # ... 50 linhas depois
    page.locator('#btnRegister').click()   # e aqui também

# COM POM — seletor centralizado
class CadastroPage:
    def __init__(self, page):
        self.btn_cadastrar = page.locator("button:has-text('Cadastrar')")

def test_cadastro(page):
    cadastro = CadastroPage(page)
    cadastro.clicar_cadastrar()            # um lugar só
```

---

## Fixtures (conftest.py)

Fixtures são funções que **preparam o ambiente** antes do teste e **limpam depois**.

```python
# Hierarquia de fixtures deste projeto:

browser_context (scope="session")   ← abre o browser UMA VEZ por execução
    └── page (scope="function")     ← cria uma aba nova para CADA teste
```

O `scope="session"` no `browser_context` é uma decisão de performance:
abrir e fechar o browser a cada teste levaria 3-4x mais tempo.

---

## Como o BugBank dificulta os seletores

O BugBank renderiza login e cadastro **ao mesmo tempo** no HTML.
Isso significa que `input[name="email"]` encontra **dois elementos**,
e o Playwright não sabe qual usar — travando com "strict mode violation".

**Solução adotada:** âncora por elemento único de cada formulário.

```python
# Formulário de cadastro — único que tem o link "Voltar ao login"
self.formulario = page.locator('#btnBackButton').locator('../..')

# Todos os campos buscados DENTRO desse container
self.campo_email = self.formulario.locator('input[name="email"]')
```

---

## Tipos de teste no projeto

| Arquivo | Tipo | Comportamento esperado |
|---------|------|----------------------|
| `test_cadastro.py` | Funcionais | Todos devem **passar** |
| `test_bugs.py` | Documentação de bugs | Marcados como `xfail` |

### O que é `xfail`?

```python
@pytest.mark.xfail(reason="BUG-001: bug ainda não corrigido", strict=True)
def test_bug_001(page):
    # Este teste vai FALHAR enquanto o bug existir
    # O pytest marca como "xfailed" (falha esperada) — não quebra o pipeline
    assert "já cadastrado" in mensagem   # sempre falha no BugBank
```

| Resultado | Significado |
|-----------|-------------|
| `xfailed` | Bug ainda existe — esperado, não quebra o pipeline |
| `xpassed` | Bug foi corrigido — nos avisa para atualizar a documentação |

---

## Relatório automático

O `conftest.py` tem um plugin que intercepta os resultados e gera um `.txt`
em `reports/` após cada execução:

```
reports/
└── relatorio_2026-06-02_14-30.txt   ← gerado automaticamente
```

O plugin usa dois "ganchos" do pytest:
- `pytest_runtest_logreport` → captura o resultado de cada teste
- `pytest_sessionfinish` → escreve o arquivo quando tudo termina

---

## Estrutura de arquivos

```
qa-bugbank-automacao/
│
├── pages/                      # Page Objects
│   ├── cadastro_page.py        # Formulário de cadastro
│   └── login_page.py           # Formulário de login
│
├── tests/                      # Casos de teste
│   ├── test_cadastro.py        # CT-01 a CT-10 (funcionais)
│   └── test_bugs.py            # Bugs documentados
│
├── docs/                       # Documentação
│   ├── COMO_FUNCIONA.md        # Este arquivo
│   ├── LICOES_APRENDIDAS.md    # Erros reais e como foram resolvidos
│   └── GUIA_CONTRIBUICAO.md    # Como adicionar novos testes
│
├── reports/                    # Relatórios de execução (gerado automaticamente)
├── bugs/                       # Relatórios de bugs (gerado automaticamente)
│
├── conftest.py                 # Fixtures + plugin de relatório
├── requirements.txt            # Dependências
└── README.md                   # Visão geral do projeto
```