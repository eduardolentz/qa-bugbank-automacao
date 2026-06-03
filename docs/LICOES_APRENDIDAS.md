# 🧠 Lições Aprendidas

Registro dos problemas reais enfrentados durante o desenvolvimento
deste projeto e como foram resolvidos. Útil para quem está aprendendo
automação de testes com Playwright.

---

## Lição 1 — Dois formulários no mesmo HTML causam "strict mode violation"

**Problema encontrado:**
```
playwright._impl._errors.Error: Locator.fill: Error: strict mode violation:
locator("input[name=\"email\"]") resolved to 2 elements
```

**O que aconteceu:**
O BugBank renderiza os formulários de login e cadastro simultaneamente no DOM.
O seletor `input[name="email"]` encontrava dois elementos e o Playwright
recusava prosseguir — por padrão ele exige que o seletor seja único.

**Como foi resolvido:**
Identificar um elemento exclusivo de cada formulário e usar como âncora:

```python
# O link "Voltar ao login" existe SOMENTE no formulário de cadastro
self.formulario = page.locator('#btnBackButton').locator('../..')

# Todos os campos agora buscam dentro desse container específico
self.campo_email = self.formulario.locator('input[name="email"]')
```

**Lição:** Em aplicações React de página única (SPA), é comum múltiplos
formulários coexistirem no DOM. Sempre verifique se o seletor é único
antes de usar — `page.locator(seletor).count()` ajuda no diagnóstico.

---

## Lição 2 — O `id` do componente React não fica no `<button>`

**Problema encontrado:**
```
playwright._impl._errors.TimeoutError: Locator.click: Timeout 30000ms exceeded.
Call log: waiting for locator("#btnRegister")
```

**O que aconteceu:**
O código-fonte do BugBank define `id="btnRegister"` no componente `<Button>`.
Mas após a compilação React, esse `id` fica em um `<span>` interno —
não no elemento `<button>` em si. O Playwright não encontrava o botão.

**Como foi diagnosticado:**
Script de inspeção direta no DOM:

```python
seletores = ["#btnRegister", "button#btnRegister", "button:has-text('Cadastrar')"]
for s in seletores:
    print(page.locator(s).count(), s)
# Resultado:
# 0  #btnRegister
# 0  button#btnRegister
# 1  button:has-text('Cadastrar')   ← este funciona!
```

**Como foi resolvido:**
```python
# Antes (não funcionava)
self.btn_cadastrar = page.locator('#btnRegister')

# Depois (funciona)
self.btn_cadastrar = page.locator("button:has-text('Cadastrar')")
```

**Lição:** Nunca assuma que o `id` definido no código-fonte estará
no elemento HTML que você espera — especialmente em frameworks como React,
Vue ou Angular que usam componentes encapsulados. Sempre inspecione o DOM real.

---

## Lição 3 — `form:has()` não funciona com styled-components

**Problema encontrado:**
```
playwright._impl._errors.TimeoutError: Locator.wait_for: Timeout 5000ms exceeded.
Call log: waiting for locator("form:has(#btnRegister)")
```

**O que aconteceu:**
O BugBank usa `styled-components` para estilização. O elemento que envolve
o formulário de cadastro não é uma tag `<form>` padrão, mas um componente
estilizado que compila para uma `<div>` com classe gerada dinamicamente.
O seletor `form:has(#btnRegister)` não encontrava nada porque não há `<form>`.

**Como foi resolvido:**
Abandonar a busca pela tag `<form>` e usar navegação DOM relativa
a partir de um elemento conhecido:

```python
# Sobe dois níveis a partir do link "Voltar ao login"
self.formulario = page.locator('#btnBackButton').locator('../..')
```

**Lição:** styled-components e CSS-in-JS geram classes dinâmicas e
podem alterar a estrutura HTML esperada. Prefira seletores por
`id`, `name`, texto visível ou atributos semânticos.

---

## Lição 4 — Arquivo desatualizado em cache quebra o teste

**Problema encontrado:**
```
AttributeError: 'LoginPage' object has no attribute 'fazer_login'
```

**O que aconteceu:**
Um arquivo `login_page.py` antigo (da fase inicial do projeto) ainda
estava na pasta `pages/`. Ao importar `LoginPage`, o Python carregou
a versão antiga sem o método `fazer_login`.

**Como foi resolvido:**
Substituir o arquivo manualmente e confirmar o conteúdo com:
```powershell
type pages\login_page.py
```

**Lição:** Sempre confirme que o arquivo correto foi salvo antes
de rodar os testes novamente. Em projetos maiores, use controle
de versão (Git) para rastrear alterações.

---

## Lição 5 — Python 3.14 é muito recente para algumas libs

**Contexto:**
O projeto foi desenvolvido com Python 3.14.4 — versão lançada em 2025,
muito recente no momento da criação deste projeto.

**Atenção:**
Algumas bibliotecas do ecossistema Python ainda não publicaram
versões compatíveis com Python 3.14. Se encontrar erros de instalação
relacionados à versão do Python, considere usar Python 3.11 ou 3.12
(versões LTS com maior compatibilidade).

**Lição:** Para projetos de automação em ambientes profissionais,
prefira versões LTS do Python para maior estabilidade e compatibilidade.

---

## Resumo das boas práticas identificadas

| Situação | Abordagem recomendada |
|----------|----------------------|
| Múltiplos formulários no DOM | Usar elemento único como âncora |
| Seletor não encontrado | Rodar script de diagnóstico com `.count()` |
| `id` não encontrado | Inspecionar o HTML compilado real |
| Componentes React/Vue | Evitar seletores por tag, preferir texto ou atributos |
| Arquivo pode estar desatualizado | Confirmar conteúdo com `type` antes de rodar |