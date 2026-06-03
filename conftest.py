# conftest.py
# Configurações compartilhadas + geração automática de relatório de execução.
#
# O pytest carrega este arquivo automaticamente antes de qualquer teste.
# O relatório é salvo em reports/relatorio_YYYY-MM-DD_HH-MM.txt

import pytest
import os
from datetime import datetime
from playwright.sync_api import sync_playwright

BASE_URL = "https://bugbank.netlify.app"


# =============================================================================
# FIXTURES — configuração de browser e página
# =============================================================================

@pytest.fixture(scope="session")
def browser_context():
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=False,
            slow_mo=300
        )
        context = browser.new_context(
            base_url=BASE_URL,
            viewport={"width": 1280, "height": 720}
        )
        yield context
        browser.close()


@pytest.fixture()
def page(browser_context):
    page = browser_context.new_page()
    yield page
    page.close()


# =============================================================================
# PLUGIN DE RELATÓRIO — gera um .txt com os resultados de cada execução
# =============================================================================

class RelatorioPlugin:
    """
    Plugin do pytest que intercepta os resultados e gera um relatório em texto.
    Funciona como um "gancho" — o pytest chama esses métodos automaticamente.
    """

    def __init__(self):
        self.resultados = []
        self.inicio = datetime.now()

    def pytest_runtest_logreport(self, report):
        """Chamado pelo pytest após cada fase de cada teste (setup/call/teardown)."""
        # Só nos interessa a fase de execução real ("call")
        if report.when != "call":
            return

        if report.passed:
            status = "PASSOU ✓"
        elif report.failed:
            status = "FALHOU ✗"
        else:
            status = "PULADO -"

        # Extrai só o nome do teste, sem o caminho completo
        nome = report.nodeid.split("::")[-1]

        self.resultados.append({
            "nome": nome,
            "status": status,
            "duracao": f"{report.duration:.2f}s",
            "erro": str(report.longrepr).strip() if report.failed else None
        })

    def pytest_sessionfinish(self, session, exitstatus):
        """Chamado pelo pytest quando todos os testes terminam."""
        fim = datetime.now()
        duracao_total = (fim - self.inicio).seconds

        total     = len(self.resultados)
        passaram  = sum(1 for r in self.resultados if "PASSOU" in r["status"])
        falharam  = sum(1 for r in self.resultados if "FALHOU" in r["status"])
        pulados   = total - passaram - falharam

        # Garante que a pasta reports existe
        os.makedirs("reports", exist_ok=True)

        nome_arquivo = f"reports/relatorio_{self.inicio.strftime('%Y-%m-%d_%H-%M')}.txt"

        linhas = []
        linhas.append("=" * 65)
        linhas.append("  RELATÓRIO DE EXECUÇÃO — BugBank QA Automation")
        linhas.append("=" * 65)
        linhas.append(f"  Data/hora início : {self.inicio.strftime('%d/%m/%Y %H:%M:%S')}")
        linhas.append(f"  Data/hora fim    : {fim.strftime('%d/%m/%Y %H:%M:%S')}")
        linhas.append(f"  Duração total    : {duracao_total}s")
        linhas.append(f"  Ambiente         : {BASE_URL}")
        linhas.append("-" * 65)
        linhas.append(f"  Total de testes  : {total}")
        linhas.append(f"  Passaram         : {passaram}")
        linhas.append(f"  Falharam         : {falharam}")
        linhas.append(f"  Pulados          : {pulados}")
        linhas.append("=" * 65)
        linhas.append("")
        linhas.append("RESULTADO POR CASO DE TESTE")
        linhas.append("-" * 65)

        for r in self.resultados:
            linhas.append(f"  {r['status']}  |  {r['nome']}  ({r['duracao']})")
            if r["erro"]:
                # Mostra só a primeira linha do erro para não poluir
                primeira_linha_erro = r["erro"].split("\n")[-1][:80]
                linhas.append(f"           └─ {primeira_linha_erro}")

        linhas.append("")
        linhas.append("=" * 65)

        if falharam == 0:
            linhas.append("  RESULTADO FINAL: TODOS OS TESTES PASSARAM")
        else:
            linhas.append(f"  RESULTADO FINAL: {falharam} TESTE(S) FALHARAM — verificar acima")

        linhas.append("=" * 65)

        conteudo = "\n".join(linhas)

        with open(nome_arquivo, "w", encoding="utf-8") as f:
            f.write(conteudo)

        # Exibe no terminal também
        print(f"\n\n{conteudo}")
        print(f"\n  Relatório salvo em: {nome_arquivo}\n")


def pytest_configure(config):
    """Registra o plugin de relatório no pytest."""
    config.pluginmanager.register(RelatorioPlugin(), "relatorio_plugin")