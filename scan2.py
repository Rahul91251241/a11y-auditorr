import json
from pathlib import Path
from playwright.sync_api import  sync_playwright
from axe_playwright_python.sync_playwright import Axe



def scan_page(url):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url)
        results = Axe().run(page)
        browser.close()
        return results.response["violations"]

def save_json(data, filename):
    Path("output").mkdir(exist_ok=True)
    with open(f"output/{filename}", "w", encoding="utf-8") as f:
        json.dump(data, f,indent=2)


if __name__ == "__main__":
    url = "https://www.w3.org/WAI/demos/bad/"
    violations = scan_page(url)
    save_json(violations, "scan1.json")
    print(f"Saved {len(violations)} issues to output/scan1.json")