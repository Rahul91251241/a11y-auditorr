import argparse
from playwright.sync_api import sync_playwright
from scan3 import scan_page, save_json


def read_urls(filename):
    urls = []
    with open(filename, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#"):
                urls.append(line)
    return urls


def main():
    parser = argparse.ArgumentParser(description="Accessibility scanner")
    parser.add_argument("urls_file", help="File with one URL per line")
    parser.add_argument("--impact", help="Show only this impact: critical, serious, moderate, minor")
    args = parser.parse_args()

    urls = read_urls(args.urls_file)
    print(f"Scanning {len(urls)} sites...\n")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        for i, url in enumerate(urls, start=1):
            try:
                violations = scan_page(page, url)
            except Exception as e:
                print(f"{i}. {url} -> FAILED: {e}")
                continue

            save_json(violations, f"site{i}.json")
            print(f"{i}. {url} -> {len(violations)} issues")

            for v in violations:
                if args.impact is None or v["impact"] == args.impact:
                    print(f"   [{v['impact']}] {v['id']}")

        browser.close()


if __name__ == "__main__":
    main()