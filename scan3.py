import json
from pathlib import Path
from playwright.sync_api import sync_playwright
from axe_playwright_python.sync_playwright import Axe

urls = [
    "https://www.w3.org/WAI/demos/bad/",
    "https://example.com",
    "https://www.wikipedia.org",
]


def scan_page(page, url):
    """Ek URL scan karke violations ki list wapas deta hai."""
    page.goto(url)
    results = Axe().run(page)
    return results.response["violations"]


def save_json(data, filename):
    Path("output").mkdir(exist_ok=True)
    with open(f"output/{filename}", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


if __name__ == "__main__":
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        for i, url in enumerate(urls, start=1):
            try:
                violations = scan_page(page, url)
                save_json(violations, f"site{i}.json")
                print(f"{i}. {url} -> {len(violations)} issues")
            except Exception as e:
                print(f"{i}. {url} -> FAILED: {e}")

        browser.close()