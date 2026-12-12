"""Regenerate search-index.json, sitemap.xml and robots.txt.

Run with Python 3 from any directory. Only the standard library is needed.
The site itself remains plain HTML and needs no build step to run.
"""

from html.parser import HTMLParser
from pathlib import Path
from xml.sax.saxutils import escape
import json

ROOT = Path(__file__).resolve().parents[1]
SITE_URL = "https://teodoro-dagostinogarcia.github.io/web5/"
EXCLUDED = {"404.html", "search.html", "coaching/index.html", "college/join.html"}


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.in_main = False
        self.in_heading = False
        self.nav_depth = 0
        self.heading = []
        self.text = []

    def handle_starttag(self, tag, attrs):
        if tag == "main":
            self.in_main = True
        if tag == "h1":
            self.in_heading = True
        if self.in_main and tag == "nav":
            self.nav_depth += 1

    def handle_endtag(self, tag):
        if tag == "main":
            self.in_main = False
        if tag == "h1":
            self.in_heading = False
        if self.in_main and tag == "nav":
            self.nav_depth = max(0, self.nav_depth - 1)

    def handle_data(self, text):
        if self.in_heading:
            self.heading.append(text)
        if self.in_main and not self.nav_depth:
            self.text.append(text)


def main():
    entries = []
    for path in sorted(ROOT.rglob("*.html")):
        relative = path.relative_to(ROOT)
        if any(part.startswith(".") or part == "output" for part in relative.parts):
            continue
        url = relative.as_posix()
        if url in EXCLUDED:
            continue
        page = Page()
        page.feed(path.read_text(encoding="utf-8"))
        entries.append({
            "title": " ".join("".join(page.heading).split()),
            "url": url,
            "text": " ".join(" ".join(page.text).split()),
        })

    (ROOT / "search-index.json").write_text(
        json.dumps(entries, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    urls = [SITE_URL + ("" if item["url"] == "index.html" else item["url"]) for item in entries]
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n'
    sitemap += '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sitemap += "".join("  <url><loc>" + escape(url) + "</loc></url>\n" for url in urls)
    sitemap += "</urlset>\n"
    (ROOT / "sitemap.xml").write_text(sitemap, encoding="utf-8")
    (ROOT / "robots.txt").write_text(
        "User-agent: *\nAllow: /\nSitemap: " + SITE_URL + "sitemap.xml\n", encoding="utf-8"
    )
    print(f"Updated search and sitemap for {len(entries)} pages.")


if __name__ == "__main__":
    main()
