# 🤖 QA Automation — BugBank

![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=flat&logo=python&logoColor=white)
![Playwright](https://img.shields.io/badge/Playwright-1.51-2EAD33?style=flat&logo=playwright&logoColor=white)
![Pytest](https://img.shields.io/badge/Pytest-8.3-0A9EDC?style=flat&logo=pytest&logoColor=white)
![Status](https://img.shields.io/badge/Status-Em%20desenvolvimento-yellow?style=flat)

Projeto de **testes automatizados end-to-end** para o formulário de cadastro do [BugBank](https://bugbank.netlify.app), desenvolvido com **Playwright + Python** como parte da minha jornada de aprendizado em QA.

---

## 📌 Sobre o projeto

O [BugBank](https://bugbank.netlify.app) é uma aplicação open source criada para prática de testes — um banco digital com bugs intencionais que simulam cenários reais de falha.

Este repositório é a **evolução dos meus casos de teste manuais** ([ver repositório de testes manuais](https://github.com/eduardolentz/qa-bugbank-casos-de-teste)) para testes automatizados, aplicando os conceitos de:

- **Page Object Model (POM)** — separação entre lógica de navegação e casos de teste
- **Fixtures reutilizáveis** — configuração de ambiente via `conftest.py`
- **Relatório automático** — gerado a cada execução em `reports/`
- **Documentação de bugs** — relatórios em Markdown gerados pelos próprios testes
- **Rastreabilidade** — cada teste referencia o CT manual de origem

> ℹ️ Os testes rodam contra o ambiente de produção em `bugbank.netlify.app` — não é necessário clonar o repositório do BugBank.

---

## 🧪 Cobertura de testes

### Testes funcionais (`test_cadastro.py`)

| CT | Descrição | Tipo | Status |
|----|-----------|------|--------|
| CT-01 | Cadastro com sucesso — sem saldo inicial | ✅ Fluxo principal | Passing |
| CT-02 | Cadastro com sucesso — com saldo de R$ 1.000,00 | ✅ Fluxo principal | Passing |
| CT-03 | Campo Nome em branco | ❌ Fluxo de erro | Passing |
| CT-04 | Campo E-mail em branco | ❌ Fluxo de erro | Passing |
| CT-05 | Campo Senha em branco | ❌ Fluxo de erro | Passing |
| CT-06 | Campo Confirmação de Senha em branco | ❌ Fluxo de erro | Passing |
| CT-07 | Senhas diferentes | ❌ Fluxo de erro | Passing |
| CT-08 | E-mail com formato inválido | ❌ Fluxo de erro | Passing |
| CT-09 | E-mail duplicado sobrescreve conta anterior | ⚠️ Bug identificado | Passing |
| CT-10 | Toggle de visibilidade de senha | 🔍 Exploratório | Passing |

### Testes de bugs (`test_bugs.py`)

| Bug | Descrição | Severidade | Status |
|-----|-----------|------------|--------|
| BUG-001 | E-mail duplicado sobrescreve conta sem aviso | Alta | 🔴 Aberto |

---

## 🗂️ Estrutura do projeto

```
qa-bugbank-automacao/
│
├── pages/
│   ├── cadastro_page.py     # Page Object do formulário de cadastro
│   └── login_page.py        # Page Object do formulário de login
│
├── tests/
│   ├── test_cadastro.py     # CT-01 a CT-10 (testes funcionais)
│   └── test_bugs.py         # Bugs documentados com xfail
│
├── docs/
│   ├── COMO_FUNCIONA.md     # Arquitetura e decisões técnicas
│   ├── LICOES_APRENDIDAS.md # Erros reais enfrentados e como foram resolvidos
│   └── GUIA_CONTRIBUICAO.md # Como adicionar novos testes
│
├── reports/                 # Relatórios de execução (gerado automaticamente)
├── bugs/                    # Relatórios de bugs em Markdown (gerado automaticamente)
│
├── conftest.py              # Fixtures + plugin de relatório automático
├── requirements.txt         # Dependências
└── README.md
```

---

## ⚙️ Como rodar localmente

```bash
# 1. Clone o repositório
git clone https://github.com/eduardolentz/qa-bugbank-automacao.git
cd qa-bugbank-automacao

# 2. Crie e ative o ambiente virtual
python -m venv venv
.\venv\Scripts\Activate.ps1      # Windows
source venv/bin/activate         # Mac/Linux

# 3. Instale as dependências
pip install -r requirements.txt
playwright install

# 4. Rode os testes
pytest tests/ -v
```

### Comandos úteis

```bash
# Testes funcionais apenas
pytest tests/test_cadastro.py -v

# Testes de bugs apenas (gera relatórios em bugs/)
pytest tests/test_bugs.py -v

# Com browser visível e pausado para acompanhar
pytest tests/ -v --headed --slowmo=800

# Parar no primeiro erro
pytest tests/ -v -x
```

---

## 📊 Relatório automático

A cada execução, um relatório é gerado automaticamente em `reports/`:

```
reports/relatorio_2026-06-02_14-30.txt
```

```
=================================================================
  RELATÓRIO DE EXECUÇÃO — BugBank QA Automation
=================================================================
  Data/hora início : 02/06/2026 14:30:00
  Duração total    : 37s
  Ambiente         : https://bugbank.netlify.app
-----------------------------------------------------------------
  Total de testes  : 10
  Passaram         : 10
  Falharam         : 0
=================================================================
RESULTADO FINAL: TODOS OS TESTES PASSARAM
=================================================================
```

---

## 📚 Documentação

- [Como funciona o projeto](docs/COMO_FUNCIONA.md) — arquitetura, POM, fixtures
- [Lições aprendidas](docs/LICOES_APRENDIDAS.md) — erros reais e como foram resolvidos
- [Guia de contribuição](docs/GUIA_CONTRIBUICAO.md) — como adicionar novos testes

---

## 🔗 Projetos relacionados

- 📋 [Casos de teste manuais — BugBank](https://github.com/eduardolentz/qa-bugbank-casos-de-teste)
- 🐛 [BugBank UI](https://github.com/jhonatasmatos/bugbank-ui) — repositório da aplicação testada

---

## 👤 Autor

**Eduardo Lentz**
Estudante de QA em formação — transformando casos de teste manuais em automação.

---

> Este projeto faz parte do meu portfólio de QA. Feedbacks são bem-vindos!