from playwright.sync_api import sync_playwright
from scan3 import scan_page
from cli import read_urls
from db import save_run, compare_last_two_runs

if __name__ == "__main__":
    urls = read_urls("urls.txt")
    results = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        for url in urls:
            try:
                results.append({"url": url, "violations": scan_page(page, url)})
                print("Scanned:", url)
            except Exception as e:
                print("FAILED:", url, e)
        browser.close()

    run_id = save_run(results)
    print(f"\nRun #{run_id} saved to history.db\n")

    diff = compare_last_two_runs()
    if diff is None:
        print("Ye pehla scan hai. Compare karne ke liye dobara chalao.")
    else:
        print(f"New issues: {len(diff['new'])}")
        for url, rule in sorted(diff["new"]):
            print(f"   + {rule}  ({url})")
        print(f"Fixed issues: {len(diff['fixed'])}")
        for url, rule in sorted(diff["fixed"]):
            print(f"   - {rule}  ({url})")
        print(f"Unchanged: {len(diff['unchanged'])}")