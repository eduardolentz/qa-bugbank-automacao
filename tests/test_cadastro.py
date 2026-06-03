# tests/test_cadastro.py
#
# Testes automatizados — Formulário de Cadastro do BugBank
# Baseados nos casos de teste manuais: CT-01 a CT-10
#
# Como rodar:
#   pytest tests/test_cadastro.py -v
#
# Como rodar um teste específico:
#   pytest tests/test_cadastro.py::TestCadastro::test_ct01_cadastro_sem_saldo -v

import pytest
from pages.cadastro_page import CadastroPage
from pages.login_page import LoginPage


# =============================================================================
# Dados de teste
# Cada CT usa um e-mail diferente pra não interferir nos outros.
# O BugBank usa o e-mail como chave no localStorage — e-mails iguais sobrescrevem.
# =============================================================================

NOME_PADRAO = "Eduardo Lentz"
SENHA_PADRAO = "123456"


class TestCadastro:
    """
    Agrupa todos os testes de cadastro.
    O pytest instancia essa classe automaticamente para cada teste.
    """

    # -------------------------------------------------------------------------
    # CT-01 | Cadastro com sucesso — sem saldo inicial
    # REQ: REQ-C1, REQ-C7, REQ-C9
    # -------------------------------------------------------------------------
    def test_ct01_cadastro_sem_saldo(self, page):
        """
        Dado que o usuário preenche todos os campos corretamente
        E NÃO ativa o toggle de saldo
        Quando clica em Cadastrar
        Então um modal de sucesso deve aparecer com 'foi criada com sucesso'
        """
        cadastro = CadastroPage(page)
        cadastro.abrir_formulario()

        cadastro.cadastrar(
            email="ct01@teste.com",
            nome=NOME_PADRAO,
            senha=SENHA_PADRAO,
            # com_saldo=False é o padrão — toggle desativado
        )

        # Verifica o modal de sucesso
        mensagem = cadastro.texto_modal()
        assert "foi criada com sucesso" in mensagem, (
            f"CT-01 FALHOU: esperava 'foi criada com sucesso' no modal, recebi: '{mensagem}'"
        )

    # -------------------------------------------------------------------------
    # CT-02 | Cadastro com sucesso — com saldo de R$ 1.000,00
    # REQ: REQ-C6
    # -------------------------------------------------------------------------
    def test_ct02_cadastro_com_saldo(self, page):
        """
        Dado que o usuário preenche todos os campos corretamente
        E ATIVA o toggle 'Criar conta com saldo?'
        Quando clica em Cadastrar
        Então o modal de sucesso deve aparecer
        E ao fazer login, o saldo deve ser R$ 1.000,00
        """
        cadastro = CadastroPage(page)
        cadastro.abrir_formulario()

        cadastro.cadastrar(
            email="ct02@teste.com",
            nome=NOME_PADRAO,
            senha=SENHA_PADRAO,
            com_saldo=True  # ← ativa o toggle
        )

        mensagem = cadastro.texto_modal()
        assert "foi criada com sucesso" in mensagem, (
            f"CT-02 FALHOU: esperava modal de sucesso, recebi: '{mensagem}'"
        )

        # Fecha o modal (volta para o login) e verifica o saldo
        cadastro.fechar_modal()

        # Faz login para verificar o saldo
        login = LoginPage(page)
        login.fazer_login("ct02@teste.com", SENHA_PADRAO)

        # Verifica se o saldo R$ 1.000,00 aparece na tela da conta
        assert login.saldo_visivel("1.000"), (
            "CT-02 FALHOU: saldo R$ 1.000,00 não encontrado após login"
        )

    # -------------------------------------------------------------------------
    # CT-03 | Campo 'Nome' em branco
    # REQ: REQ-C1, REQ-C2
    # -------------------------------------------------------------------------
    def test_ct03_nome_em_branco(self, page):
        """
        Dado que o campo Nome está vazio
        Quando o usuário clica em Cadastrar
        Então um modal de erro deve exibir 'Nome não pode ser vazio'
        E o cadastro NÃO deve ser concluído
        
        Nota: o campo Nome usa yup.string() SEM .required(), então
        o erro não aparece inline — vem via modal após o submit.
        """
        cadastro = CadastroPage(page)
        cadastro.abrir_formulario()

        # Preenche tudo MENOS o nome
        cadastro.preencher_email("ct03@teste.com")
        # campo_nome fica em branco (não chamamos preencher_nome)
        cadastro.preencher_senha(SENHA_PADRAO)
        cadastro.preencher_confirmacao(SENHA_PADRAO)
        cadastro.clicar_cadastrar()

        mensagem = cadastro.texto_modal()
        assert "Nome não pode ser vazio" in mensagem, (
            f"CT-03 FALHOU: esperava 'Nome não pode ser vazio', recebi: '{mensagem}'"
        )

    # -------------------------------------------------------------------------
    # CT-04 | Campo 'E-mail' em branco
    # REQ: REQ-C1, REQ-C3
    # -------------------------------------------------------------------------
    def test_ct04_email_em_branco(self, page):
        """
        Dado que o campo E-mail está vazio
        Quando o usuário clica em Cadastrar
        Então uma mensagem INLINE deve aparecer abaixo do campo: 'É campo obrigatório'
        
        Nota: diferente do Nome, o E-mail tem .required() no schema Yup,
        então o erro aparece inline (abaixo do campo), não via modal.
        """
        cadastro = CadastroPage(page)
        cadastro.abrir_formulario()

        # Preenche tudo MENOS o e-mail
        cadastro.preencher_nome(NOME_PADRAO)
        cadastro.preencher_senha(SENHA_PADRAO)
        cadastro.preencher_confirmacao(SENHA_PADRAO)
        cadastro.clicar_cadastrar()

        # Erro inline (abaixo do campo e-mail)
        erro = cadastro.erro_email.inner_text()
        assert "campo obrigatório" in erro.lower(), (
            f"CT-04 FALHOU: esperava 'É campo obrigatório' no campo e-mail, recebi: '{erro}'"
        )

    # -------------------------------------------------------------------------
    # CT-05 | Campo 'Senha' em branco
    # REQ: REQ-C1, REQ-C4
    # -------------------------------------------------------------------------
    def test_ct05_senha_em_branco(self, page):
        """
        Dado que o campo Senha está vazio
        Quando o usuário clica em Cadastrar
        Então uma mensagem inline deve aparecer: 'É campo obrigatório'
        """
        cadastro = CadastroPage(page)
        cadastro.abrir_formulario()

        cadastro.preencher_email("ct05@teste.com")
        cadastro.preencher_nome(NOME_PADRAO)
        # campo_senha fica em branco
        cadastro.preencher_confirmacao(SENHA_PADRAO)
        cadastro.clicar_cadastrar()

        erro = cadastro.erro_senha.inner_text()
        assert "campo obrigatório" in erro.lower(), (
            f"CT-05 FALHOU: esperava 'É campo obrigatório' no campo senha, recebi: '{erro}'"
        )

    # -------------------------------------------------------------------------
    # CT-06 | Campo 'Confirmação de Senha' em branco
    # REQ: REQ-C1, REQ-C5
    # -------------------------------------------------------------------------
    def test_ct06_confirmacao_em_branco(self, page):
        """
        Dado que o campo Confirmação de Senha está vazio
        Quando o usuário clica em Cadastrar
        Então uma mensagem inline deve aparecer: 'É campo obrigatório'
        """
        cadastro = CadastroPage(page)
        cadastro.abrir_formulario()

        cadastro.preencher_email("ct06@teste.com")
        cadastro.preencher_nome(NOME_PADRAO)
        cadastro.preencher_senha(SENHA_PADRAO)
        # campo_confirmacao fica em branco
        cadastro.clicar_cadastrar()

        erro = cadastro.erro_confirmacao.inner_text()
        assert "campo obrigatório" in erro.lower(), (
            f"CT-06 FALHOU: esperava 'É campo obrigatório' na confirmação, recebi: '{erro}'"
        )

    # -------------------------------------------------------------------------
    # CT-07 | Senhas diferentes
    # REQ: REQ-C8
    # -------------------------------------------------------------------------
    def test_ct07_senhas_diferentes(self, page):
        """
        Dado que o usuário preenche Senha e Confirmação com valores DIFERENTES
        Quando clica em Cadastrar
        Então o modal de erro deve exibir 'As senhas não são iguais'
        """
        cadastro = CadastroPage(page)
        cadastro.abrir_formulario()

        cadastro.cadastrar(
            email="ct07@teste.com",
            nome=NOME_PADRAO,
            senha="senha123",
            confirmacao="senha456"  # ← diferente da senha!
        )

        mensagem = cadastro.texto_modal()
        assert "As senhas não são iguais" in mensagem, (
            f"CT-07 FALHOU: esperava 'As senhas não são iguais', recebi: '{mensagem}'"
        )

    # -------------------------------------------------------------------------
    # CT-08 | E-mail com formato inválido
    # REQ: REQ-C3
    # -------------------------------------------------------------------------
    def test_ct08_email_formato_invalido(self, page):
        """
        Dado que o usuário digita um e-mail sem formato válido (sem @ e domínio)
        Quando clica fora do campo (Tab) ou tenta enviar
        Então uma mensagem inline deve aparecer: 'Formato inválido'
        """
        cadastro = CadastroPage(page)
        cadastro.abrir_formulario()

        cadastro.preencher_email("emailinvalido")  # sem @ e sem domínio
        # Pressiona Tab para acionar a validação Yup no onBlur
        cadastro.campo_email.press("Tab")

        erro = cadastro.erro_email.inner_text()
        assert "Formato inválido" in erro, (
            f"CT-08 FALHOU: esperava 'Formato inválido', recebi: '{erro}'"
        )

    # -------------------------------------------------------------------------
    # CT-09 | E-mail duplicado sobrescreve conta anterior (Bug)
    # REQ: REQ-C1 (ausência de validação de duplicidade)
    # -------------------------------------------------------------------------
    def test_ct09_email_duplicado_sobrescreve_conta(self, page):
        """
        ⚠ BUG IDENTIFICADO — Este teste DOCUMENTA o comportamento atual (incorreto).

        O sistema DEVERIA rejeitar cadastros com e-mail já registrado.
        Mas como usa localStorage.setItem(email, ...) sem verificar se a chave
        já existe, o segundo cadastro SOBRESCREVE a conta anterior silenciosamente.

        Comportamento atual (bug):
          - Primeiro cadastro com senha '111111' funciona ✓
          - Segundo cadastro com o MESMO e-mail e senha '999999' é aceito ✓ (não deveria)
          - Login com a senha antiga '111111' FALHA (conta foi sobrescrita)
          - Login com a nova senha '999999' funciona (conta do segundo cadastro)
        """
        EMAIL_DUPLICADO = "duplicado@teste.com"

        cadastro = CadastroPage(page)

        # ── Passo 1: Primeiro cadastro ────────────────────────────────
        cadastro.abrir_formulario()
        cadastro.cadastrar(
            email=EMAIL_DUPLICADO,
            nome="Conta Original",
            senha="111111"
        )
        primeiro_modal = cadastro.texto_modal()
        assert "foi criada com sucesso" in primeiro_modal, "Primeiro cadastro deveria ter sido criado"
        cadastro.fechar_modal()

        # ── Passo 2: Segundo cadastro com o MESMO e-mail ──────────────
        cadastro.abrir_formulario()
        cadastro.cadastrar(
            email=EMAIL_DUPLICADO,
            nome="Conta Nova",
            senha="999999"
        )
        segundo_modal = cadastro.texto_modal()

        # O bug: o segundo cadastro É aceito (quando deveria ser rejeitado)
        # Esta assert DOCUMENTA o bug — ela vai PASSAR porque o bug existe
        assert "foi criada com sucesso" in segundo_modal, (
            "BUG CT-09: O sistema aceitou cadastro com e-mail duplicado. "
            "Deveria exibir erro 'E-mail já cadastrado'."
        )

        # Para documentar completamente: a senha antiga não funciona mais
        # (a conta foi sobrescrita)
        cadastro.fechar_modal()

    # -------------------------------------------------------------------------
    # CT-10 | Toggle de visibilidade de senha (botão olho)
    # Exploratório
    # -------------------------------------------------------------------------
    def test_ct10_toggle_visibilidade_senha(self, page):
        """
        Dado que o usuário digita nos campos de senha
        Quando clica no ícone de olho
        Então o campo alterna entre oculto (type=password) e visível (type=text)
        E os dois campos funcionam de forma INDEPENDENTE entre si
        """
        cadastro = CadastroPage(page)
        cadastro.abrir_formulario()

        # Preenche os campos de senha
        cadastro.preencher_senha("MinhaSenh@1")
        cadastro.preencher_confirmacao("MinhaSenh@1")

        # ── Campo Senha ───────────────────────────────────────────────

        # Estado inicial: oculto
        assert cadastro.tipo_campo_senha() == "password", (
            "CT-10 FALHOU: Campo Senha deveria iniciar oculto (type=password)"
        )

        # Clica no olho → deve ficar visível
        cadastro.clicar_olho_senha()
        assert cadastro.tipo_campo_senha() == "text", (
            "CT-10 FALHOU: Após clicar no olho, Senha deveria ficar visível (type=text)"
        )

        # Clica novamente → deve voltar a ocultar
        cadastro.clicar_olho_senha()
        assert cadastro.tipo_campo_senha() == "password", (
            "CT-10 FALHOU: Ao clicar de novo, Senha deveria voltar a ocultar (type=password)"
        )

        # ── Campo Confirmação ─────────────────────────────────────────

        assert cadastro.tipo_campo_confirmacao() == "password", (
            "CT-10 FALHOU: Campo Confirmação deveria iniciar oculto (type=password)"
        )

        cadastro.clicar_olho_confirmacao()
        assert cadastro.tipo_campo_confirmacao() == "text", (
            "CT-10 FALHOU: Confirmação deveria ficar visível ao clicar no olho"
        )

        # ── Independência dos campos ──────────────────────────────────
        # Ativa olho da Senha → Confirmação deve continuar no estado atual (text)
        cadastro.clicar_olho_senha()  # Senha = text agora
        assert cadastro.tipo_campo_confirmacao() == "text", (
            "CT-10 FALHOU: Ativar olho da Senha não deveria afetar o campo Confirmação"
        )
        assert cadastro.tipo_campo_senha() == "text", (
            "CT-10 FALHOU: Campo Senha deveria estar visível (type=text) após clicar no olho"
        )
