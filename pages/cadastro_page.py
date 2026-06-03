# pages/cadastro_page.py
#
# Page Object do formulário de cadastro do BugBank.
#
# SOLUÇÃO para formulários duplicados no HTML:
# O BugBank renderiza login e cadastro ao mesmo tempo.
# O formulário de cadastro é identificado pelo texto "Voltar ao login"
# que só aparece nele — usamos isso como âncora para restringir todos
# os seletores ao formulário correto.


class CadastroPage:
    def __init__(self, page):
        self.page = page

        # Âncora: o formulário de cadastro é o único que contém
        # o link "Voltar ao login" (id=btnBackButton).
        # Subindo dois níveis no DOM chegamos ao container do formulário.
        self.formulario = page.locator('#btnBackButton').locator('../..')

        # ── Campos do formulário ─────────────────────────────────────
        self.campo_email    = self.formulario.locator('input[name="email"]')
        self.campo_nome     = self.formulario.locator('input[name="name"]')
        self.campo_senha    = self.formulario.locator('input[name="password"]')
        self.campo_confirmacao = self.formulario.locator('input[name="passwordConfirmation"]')

        # ── Botões ───────────────────────────────────────────────────
        self.btn_cadastrar  = page.locator("button:has-text('Cadastrar')")
        self.toggle_saldo   = page.locator('#toggleAddBalance')
        self.btn_voltar     = page.locator('#btnBackButton')

        # Botões do olho (toggle visibilidade senha)
        self.btn_olho_senha       = self.formulario.locator('button.login__eye').nth(0)
        self.btn_olho_confirmacao = self.formulario.locator('button.login__eye').nth(1)

        # ── Modal de resultado ───────────────────────────────────────
        self.modal_texto    = page.locator('#modalText')
        self.btn_fechar_modal = page.locator('#btnCloseModal')

        # ── Mensagens de erro inline ─────────────────────────────────
        # Ordem no DOM: email(0), nome(1), senha(2), confirmacao(3)
        self.erro_email      = self.formulario.locator('p.input__warging').nth(0)
        self.erro_nome       = self.formulario.locator('p.input__warging').nth(1)
        self.erro_senha      = self.formulario.locator('p.input__warging').nth(2)
        self.erro_confirmacao = self.formulario.locator('p.input__warging').nth(3)

    # ── Navegação ────────────────────────────────────────────────────

    def abrir_formulario(self):
        """Acessa o BugBank e clica em 'Registrar' para abrir o formulário de cadastro."""
        self.page.goto("/")
        self.page.get_by_text("Registrar").click()
        # Aguarda o link "Voltar ao login" aparecer — sinal que o form de cadastro está visível
        self.page.locator('#btnBackButton').wait_for(state="visible", timeout=5000)

    # ── Ações ────────────────────────────────────────────────────────

    def preencher_email(self, email: str):
        self.campo_email.fill(email)

    def preencher_nome(self, nome: str):
        self.campo_nome.fill(nome)

    def preencher_senha(self, senha: str):
        self.campo_senha.fill(senha)

    def preencher_confirmacao(self, confirmacao: str):
        self.campo_confirmacao.fill(confirmacao)

    def ativar_toggle_saldo(self):
        self.toggle_saldo.click()

    def clicar_cadastrar(self):
        self.btn_cadastrar.click()

    def fechar_modal(self):
        self.btn_fechar_modal.click()

    def clicar_olho_senha(self):
        self.btn_olho_senha.click()

    def clicar_olho_confirmacao(self):
        self.btn_olho_confirmacao.click()

    # ── Ação composta ────────────────────────────────────────────────

    def cadastrar(self, email: str, nome: str, senha: str, confirmacao: str = None, com_saldo: bool = False):
        if confirmacao is None:
            confirmacao = senha

        self.preencher_email(email)
        self.preencher_nome(nome)
        self.preencher_senha(senha)
        self.preencher_confirmacao(confirmacao)

        if com_saldo:
            self.ativar_toggle_saldo()

        self.clicar_cadastrar()

    # ── Leituras ─────────────────────────────────────────────────────

    def texto_modal(self) -> str:
        self.modal_texto.wait_for(state="visible", timeout=5000)
        return self.modal_texto.inner_text()

    def modal_visivel(self) -> bool:
        return self.modal_texto.is_visible()

    def tipo_campo_senha(self) -> str:
        return self.campo_senha.get_attribute("type")

    def tipo_campo_confirmacao(self) -> str:
        return self.campo_confirmacao.get_attribute("type")