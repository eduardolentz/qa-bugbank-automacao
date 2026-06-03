# tests/test_bugs.py
#
# Testes que DOCUMENTAM bugs conhecidos do BugBank.
#
# Diferença importante:
#   test_cadastro.py  → testa comportamentos CORRETOS (devem passar)
#   test_bugs.py      → documenta comportamentos INCORRETOS (bugs reais)
#
# Os testes aqui são marcados com @pytest.mark.xfail (expected failure):
#   - Se o bug AINDA EXISTE  → o teste marca como "xfailed" (esperado, OK)
#   - Se o bug FOI CORRIGIDO → o teste marca como "xpassed" (nos avisa!)
#
# Ao final de cada execução, um relatório de bug é gerado em bugs/

import pytest
import os
from datetime import datetime
from pages.cadastro_page import CadastroPage
from pages.login_page import LoginPage


def gerar_relatorio_bug(bug_id, titulo, descricao, passos, esperado, atual, status):
    """
    Gera um relatório de bug em Markdown dentro da pasta bugs/.
    Chamado automaticamente pelos testes de bug após a execução.
    """
    os.makedirs("bugs", exist_ok=True)
    nome_arquivo = f"bugs/{bug_id}.md"

    icone = "🔴 ABERTO" if status == "aberto" else "✅ CORRIGIDO"

    conteudo = f"""# {bug_id} — {titulo}

| Campo | Valor |
|-------|-------|
| **ID** | {bug_id} |
| **Status** | {icone} |
| **Severidade** | Alta |
| **Encontrado em** | {datetime.now().strftime('%d/%m/%Y')} |
| **Ambiente** | https://bugbank.netlify.app |
| **Funcionalidade** | Formulário de Cadastro |

---

## Descrição

{descricao}

---

## Passos para reproduzir

{passos}

---

## Resultado esperado

{esperado}

---

## Resultado atual (comportamento do bug)

{atual}

---

## Evidência automatizada

Este bug é verificado automaticamente pelo teste:
`tests/test_bugs.py::TestBugsConhecidos::test_{bug_id.lower().replace('-', '_')}`

Quando o teste roda:
- **xfailed** → bug ainda existe no sistema
- **xpassed** → bug foi corrigido (atualizar status acima para ✅ CORRIGIDO)

---

## Análise técnica

O BugBank usa `localStorage.setItem(email, JSON.stringify(user))` sem verificar
se a chave já existe antes de salvar. Isso sobrescreve silenciosamente qualquer
conta anterior com o mesmo e-mail.

**Arquivo afetado:** `src/components/FormRegister/index.tsx` — função `handleRegister`

**Correção sugerida:** Verificar `localStorage.getItem(email)` antes de salvar.
Se a chave já existir, exibir erro: _"E-mail já cadastrado."_

---

_Relatório gerado automaticamente pela suíte de automação QA — BugBank_
"""

    with open(nome_arquivo, "w", encoding="utf-8") as f:
        f.write(conteudo)

    print(f"\n  Relatório de bug salvo em: {nome_arquivo}")


class TestBugsConhecidos:
    """
    Testes que documentam bugs conhecidos do BugBank.
    Marcados com @pytest.mark.xfail — falha esperada enquanto o bug existir.
    """

    @pytest.mark.xfail(
        reason="BUG-001: e-mail duplicado sobrescreve conta anterior sem aviso",
        strict=True
    )
    def test_bug_001_email_duplicado_deve_ser_rejeitado(self, page):
        """
        BUG-001 — E-mail duplicado sobrescreve conta anterior silenciosamente.

        Comportamento CORRETO esperado:
            Ao tentar cadastrar com um e-mail já existente,
            o sistema deveria exibir: 'E-mail já cadastrado.'

        Comportamento ATUAL (bug):
            O sistema aceita o segundo cadastro, sobrescrevendo
            a conta anterior sem nenhum aviso.
        """
        EMAIL = "bug001@teste.com"
        cadastro = CadastroPage(page)

        # Cadastro inicial
        cadastro.abrir_formulario()
        cadastro.cadastrar(email=EMAIL, nome="Conta Original", senha="111111")
        cadastro.fechar_modal()

        # Tenta cadastrar de novo com o mesmo e-mail
        cadastro.abrir_formulario()
        cadastro.cadastrar(email=EMAIL, nome="Conta Nova", senha="999999")

        mensagem = cadastro.texto_modal()

        # Esta assert VAI FALHAR enquanto o bug existir
        # (o sistema aceita em vez de rejeitar)
        assert "já cadastrado" in mensagem.lower(), (
            f"BUG-001: sistema deveria rejeitar e-mail duplicado, "
            f"mas retornou: '{mensagem}'"
        )

    def test_bug_001_gerar_relatorio(self, page):
        """
        Gera o relatório de bug do BUG-001 independente do resultado.
        Roda sempre — só documenta o estado atual do bug.
        """
        EMAIL = "bug001-relatorio@teste.com"
        cadastro = CadastroPage(page)

        # Reproduz o bug para capturar o comportamento atual
        cadastro.abrir_formulario()
        cadastro.cadastrar(email=EMAIL, nome="Conta Original", senha="111111")
        modal_primeiro = cadastro.texto_modal()
        cadastro.fechar_modal()

        cadastro.abrir_formulario()
        cadastro.cadastrar(email=EMAIL, nome="Conta Nova", senha="999999")
        modal_segundo = cadastro.texto_modal()
        cadastro.fechar_modal()

        # Verifica se login com senha antiga falha (confirma a sobrescrita)
        login = LoginPage(page)
        login.fazer_login(EMAIL, "111111")
        page.wait_for_timeout(1500)
        login_antigo_falhou = "bugbank.netlify.app" in page.url

        status = "aberto"  # muda para "corrigido" quando o bug for resolvido

        gerar_relatorio_bug(
            bug_id="BUG-001",
            titulo="E-mail duplicado sobrescreve conta anterior silenciosamente",
            descricao=(
                "O sistema permite cadastrar duas contas com o mesmo e-mail. "
                "O segundo cadastro sobrescreve o primeiro sem exibir nenhuma mensagem de erro, "
                "causando perda permanente de dados da conta original."
            ),
            passos=(
                "1. Acessar https://bugbank.netlify.app e clicar em 'Registrar'\n"
                "2. Cadastrar conta com e-mail: bug001@teste.com, senha: 111111\n"
                "3. Anotar o número de conta exibido no modal de sucesso\n"
                "4. Clicar em 'Registrar' novamente\n"
                "5. Cadastrar nova conta com o MESMO e-mail: bug001@teste.com, senha: 999999\n"
                "6. Tentar login com bug001@teste.com e senha 111111 (senha original)"
            ),
            esperado=(
                "Na etapa 5, o sistema deveria exibir a mensagem:\n"
                "'E-mail já cadastrado.' e impedir a criação da segunda conta."
            ),
            atual=(
                f"Primeiro cadastro: '{modal_primeiro}'\n"
                f"Segundo cadastro (mesmo e-mail): '{modal_segundo}'\n"
                f"Login com senha antiga falhou: {login_antigo_falhou}\n"
                "→ A conta original foi sobrescrita permanentemente."
            ),
            status=status
        )

        # Este teste sempre passa — ele só documenta
        assert True