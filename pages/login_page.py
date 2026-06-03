# pages/login_page.py
from pages.cadastro_page import CadastroPage

class LoginPage:
    def __init__(self, page):
        self.page = page
        self.btn_acessar = page.locator("button:has-text('Acessar')")
        self.formulario = self.btn_acessar.locator('../..')
        self.campo_email = self.formulario.locator('input[name="email"]')
        self.campo_senha = self.formulario.locator('input[name="password"]')

    def fazer_login(self, email: str, senha: str):
        self.campo_email.fill(email)
        self.campo_senha.fill(senha)
        self.btn_acessar.click()

    def saldo_visivel(self, valor: str = "1.000") -> bool:
        self.page.wait_for_selector(f"text={valor}", timeout=5000)
        return self.page.get_by_text(valor).is_visible()
