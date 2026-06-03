from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False, slow_mo=500)
    page = browser.new_page(base_url="https://bugbank.netlify.app")
    page.goto("/")
    page.get_by_text("Registrar").click()
    page.wait_for_timeout(2000)

    seletores = [
        "#btnRegister",
        "button#btnRegister",
        "[id=btnRegister]",
        "button:has-text('Cadastrar')",
    ]
    for s in seletores:
        count = page.locator(s).count()
        print(f"{count}x  {s}")

    btn = page.get_by_text("Cadastrar", exact=True)
    print("Botao Cadastrar count:", btn.count())
    if btn.count() > 0:
        info = btn.first.evaluate("el => el.tagName + ' id=' + el.id + ' class=' + el.className")
        print("Tag:", info)

    input("Pressione Enter para fechar...")
    browser.close()