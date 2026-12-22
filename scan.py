from playwright.sync_api import sync_playwright
from axe_playwright_python.sync_playwright import Axe

url = "https://www.w3.org/WAI/demos/bad/"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto(url)

    results = Axe().run(page)
    violations = results.response["violations"]
    print(f"Total issues: {len(violations)}\n")

    for v in violations:
        print(f"[{v['impact']}] {v['id']}")
        print(f"   {v['help']}")
        print(f"   Elements affected: {len(v['nodes'])}\n")

    browser.close()