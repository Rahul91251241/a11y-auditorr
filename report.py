import html
from datetime import datetime
from playwright.sync_api import sync_playwright
from scan3 import scan_page
from cli import read_urls

ORDER = ["critical", "serious", "moderate", "minor"]
COLORS = {
    "critical": "#b91c1c",
    "serious": "#ea580c",
    "moderate": "#ca8a04",
    "minor": "#2563eb",
}

STYLE = """
<style>
  body { font-family: Arial, sans-serif; max-width: 900px; margin: 30px auto; padding: 0 16px; color: #222; }
  h1 { margin-bottom: 4px; }
  .site { border: 1px solid #ddd; border-radius: 8px; padding: 16px; margin: 20px 0; }
  .badge { color: white; padding: 2px 8px; border-radius: 10px; font-size: 13px; margin-right: 6px; }
  .issue { border-top: 1px solid #eee; padding: 10px 0; }
  code { display: block; background: #f4f4f4; padding: 6px; margin-top: 6px; overflow-x: auto; font-size: 12px; }
</style>
"""


def count_by_impact(violations):
    counts = {}
    for v in violations:
        impact = v.get("impact") or "minor"
        counts[impact] = counts.get(impact, 0) + 1
    return counts


def badge(impact, text):
    return f'<span class="badge" style="background:{COLORS[impact]}">{text}</span>'


def build_html(results):
    total = sum(len(r["violations"]) for r in results)
    body = f"<h1>Accessibility Report</h1>"
    body += f"<p>Generated: {datetime.now():%d %b %Y, %H:%M} | Sites: {len(results)} | Total issues: {total}</p>"

    for r in results:
        violations = r["violations"]
        counts = count_by_impact(violations)

        body += '<div class="site">'
        body += f"<h2>{html.escape(r['url'])}</h2>"
        for level in ORDER:
            if level in counts:
                body += badge(level, f"{level}: {counts[level]}")

        for level in ORDER:
            for v in violations:
                if (v.get("impact") or "minor") == level:
                    body += '<div class="issue">'
                    body += badge(level, level)
                    body += f"<b>{html.escape(v['id'])}</b>"
                    body += f"<p>{html.escape(v['help'])} ({len(v['nodes'])} elements)</p>"
                    body += f"<code>{html.escape(v['nodes'][0]['html'])}</code>"
                    body += "</div>"
        body += "</div>"

    return f"<html><head><meta charset='utf-8'><title>A11y Report</title>{STYLE}</head><body>{body}</body></html>"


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

    with open("report.html", "w", encoding="utf-8") as f:
        f.write(build_html(results))
    print("Report saved: report.html")