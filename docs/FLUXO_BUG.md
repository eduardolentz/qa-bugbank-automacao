# 🔴 Fluxo Completo de Bug — BUG-001

Documentação do ciclo completo de identificação, automação, reporte e correção
do BUG-001 encontrado no BugBank. Este documento demonstra o fluxo de trabalho
de QA do início ao fim.

---

## Visão geral do ciclo

```
1. IDENTIFICAÇÃO   → bug encontrado durante testes manuais (CT-09)
      ↓
2. AUTOMAÇÃO       → bug documentado com xfail em test_bugs.py
      ↓
3. RELATÓRIO       → BUG-001.md gerado automaticamente pelo teste
      ↓
4. REPORTE         → Issue #61 aberta no repositório original
      ↓
5. CORREÇÃO        → Fork + PR #62 com fix no código-fonte
```

---

## 1. Identificação — Testes manuais

O bug foi identificado durante a execução do **CT-09** do plano de testes manual.

**Repositório dos casos de teste manuais:**
🔗 https://github.com/eduardolentz/qa-bugbank-casos-de-teste

**O que foi observado:**
Ao cadastrar duas contas com o mesmo e-mail, o sistema não exibia nenhum erro.
A segunda conta sobrescrevia silenciosamente a primeira, e o login com a senha
original passava a falhar — a conta anterior estava perdida permanentemente.

---

## 2. Automação — Documentando o bug com xfail

O bug foi automatizado em `tests/test_bugs.py` usando `@pytest.mark.xfail`:

```python
@pytest.mark.xfail(
    reason="BUG-001: e-mail duplicado sobrescreve conta anterior sem aviso",
    strict=True
)
def test_bug_001_email_duplicado_deve_ser_rejeitado(self, page):
    # Reproduz o bug
    # A assert falha enquanto o bug existir → aparece como "xfailed" no relatório
    assert "já cadastrado" in mensagem
```

**Por que `xfail` e não um teste normal que falha?**

Um teste que falha normalmente quebraria o pipeline de CI/CD — ninguém conseguiria
rodar a suíte. O `xfail` marca a falha como **esperada e documentada**, mantendo
a suíte verde enquanto o bug existe. Quando o bug for corrigido, o teste passa
a aparecer como `xpassed` — avisando que a documentação precisa ser atualizada.

**Resultado no terminal:**
```
tests/test_bugs.py::TestBugsConhecidos::test_bug_001 XFAIL  ← bug existe, esperado
tests/test_bugs.py::TestBugsConhecidos::test_bug_001 XPASS  ← bug corrigido, nos avisa
```

---

## 3. Relatório — Gerado automaticamente

O teste `test_bug_001_gerar_relatorio` reproduz o bug, captura o comportamento
atual e grava automaticamente o arquivo `bugs/BUG-001.md`:

```
bugs/
└── BUG-001.md    ← gerado pelo próprio teste, não escrito manualmente
```

O relatório inclui: descrição, passos para reproduzir, resultado esperado,
resultado atual capturado em tempo real e análise técnica da causa raiz.

---

## 4. Reporte — Issue no repositório original

Com o bug documentado e automatizado, foi aberta uma Issue formal
no repositório original do BugBank:

🔗 **Issue #61:** https://github.com/jhonatasmatos/bugbank-ui/issues/61

**Conteúdo da Issue:**
- Descrição clara do comportamento incorreto
- Passos para reproduzir
- Resultado esperado vs resultado atual
- Análise técnica com identificação do arquivo e linha do problema
- Correção sugerida em código
- Link para o repositório de automação como evidência

---

## 5. Correção — Fork + Pull Request

A correção foi implementada via Fork do repositório original e Pull Request:

🔗 **PR #62:** https://github.com/jhonatasmatos/bugbank-ui/pull/62

**Branch:** `fix/bug-001-email-duplicado`

**Arquivo alterado:**
`src/components/FormRegister/index.tsx` — função `handleRegister`

**A correção — 4 linhas adicionadas:**

```typescript
// Antes: localStorage.setItem chamado diretamente, sem verificação
// Depois: verifica se o e-mail já existe antes de salvar

if (localStorage.getItem(email)) {
  onCallModal('error', 'E-mail já cadastrado.\n');
  return;
}
```

**Por que funciona:**
O BugBank usa o e-mail como chave no `localStorage`. Se `getItem(email)`
retornar algo diferente de `null`, significa que já existe uma conta com
esse e-mail — e o cadastro é bloqueado com uma mensagem clara ao usuário.

---

## Lições do ciclo completo

| Etapa | Habilidade demonstrada |
|-------|----------------------|
| Identificação manual | Análise crítica, documentação de casos de teste |
| Automação com xfail | Playwright, pytest, estratégia de testes |
| Relatório automático | Plugin pytest, geração programática de documentos |
| Issue no GitHub | Comunicação técnica, análise de causa raiz |
| Fork + PR | Git, leitura de código-fonte, proposta de correção |

---

## Links de referência

| Item | Link |
|------|------|
| Casos de teste manuais | https://github.com/eduardolentz/qa-bugbank-casos-de-teste |
| Testes automatizados | https://github.com/eduardolentz/qa-bugbank-automacao |
| Issue #61 (bug report) | https://github.com/jhonatasmatos/bugbank-ui/issues/61 |
| PR #62 (bug fix) | https://github.com/jhonatasmatos/bugbank-ui/pull/62 |
| BugBank UI (original) | https://github.com/jhonatasmatos/bugbank-ui |

---

_Fluxo executado em 02/06/2026 — Dia 01 da jornada de QA Automation_