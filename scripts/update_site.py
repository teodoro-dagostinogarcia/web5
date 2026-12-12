"""Render shared headers/footers and regenerate search and sitemap metadata.

Run with Python 3 from any directory. Only the standard library is needed.
Use --check to verify generated files without writing anything.
The committed site remains plain HTML and needs no server-side processing.
"""

from html.parser import HTMLParser
from pathlib import Path
from xml.sax.saxutils import escape
import json
import argparse
import re

ROOT = Path(__file__).resolve().parents[1]
SITE_URL = "https://teodoro-dagostinogarcia.github.io/web5/"
EXCLUDED = {"404.html", "search.html", "coaching/index.html", "college/join.html"}


def site_pages():
    for path in sorted(ROOT.rglob("*.html")):
        parts = path.relative_to(ROOT).parts
        if any(part.startswith((".", "_")) or part in {"output", "node_modules"} for part in parts):
            continue
        yield path


def section_for(url):
    if url == "index.html":
        return "home"
    if url == "search.html":
        return "search"
    if url == "404.html":
        return ""
    return {
        "oucc": "club", "coaching": "play", "college": "cuppers",
        "varsity": "varsity", "fixtures": "fixtures",
    }.get(url.split("/")[0], "more")


def render_component(template, url):
    prefix = "../" * (len(Path(url).parts) - 1)
    section = section_for(url)
    rendered = template.replace("{{root}}", prefix).rstrip()
    rendered = re.sub(r"\{\{active:(\w+)\}\}",
                      lambda match: " active" if match[1] == section else "", rendered)
    # Set the current page independently of the highlighted section.
    rendered = re.sub(r'<a\b[^>]*href="([^"]+)"[^>]*>',
                      lambda match: match[0][:-1] + ' aria-current="page">'
                      if match[1] == prefix + url else match[0], rendered)
    if "{{" in rendered:
        raise ValueError(f"Unresolved template token for {url}")
    return rendered


def render_page(source, url, templates):
    for name, template in templates.items():
        start = f"<!-- BEGIN SHARED {name.upper()} -->"
        end = f"<!-- END SHARED {name.upper()} -->"
        pattern = re.escape(start) + r".*?" + re.escape(end)
        component = render_component(template, url)
        source, count = re.subn(pattern, lambda _: start + "\n" + component + "\n" + end,
                                source, flags=re.S)
        if count != 1:
            raise ValueError(f"Expected one shared {name} region in {url}; found {count}")
    return source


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
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail if generated files need updating")
    args = parser.parse_args()
    templates = {name: (ROOT / "_includes" / f"{name}.html").read_text(encoding="utf-8")
                 for name in ("header", "footer")}
    stale = []

    def update(path, content):
        if path.exists() and path.read_text(encoding="utf-8") == content:
            return
        stale.append(path.relative_to(ROOT).as_posix())
        if not args.check:
            path.write_text(content, encoding="utf-8")

    entries = []
    pages = list(site_pages())
    for path in pages:
        relative = path.relative_to(ROOT)
        url = relative.as_posix()
        source = render_page(path.read_text(encoding="utf-8"), url, templates)
        update(path, source)
        if url in EXCLUDED:
            continue
        page = Page()
        page.feed(source)
        entries.append({
            "title": " ".join("".join(page.heading).split()),
            "url": url,
            "text": " ".join(" ".join(page.text).split()),
        })

    update(ROOT / "search-index.json", json.dumps(entries, ensure_ascii=False, indent=2) + "\n")
    urls = [SITE_URL + ("" if item["url"] == "index.html" else item["url"]) for item in entries]
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n'
    sitemap += '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sitemap += "".join("  <url><loc>" + escape(url) + "</loc></url>\n" for url in urls)
    sitemap += "</urlset>\n"
    update(ROOT / "sitemap.xml", sitemap)
    update(ROOT / "robots.txt", "User-agent: *\nAllow: /\nSitemap: " + SITE_URL + "sitemap.xml\n")
    if args.check and stale:
        parser.exit(1, "Generated files need updating. Run scripts/update_site.py:\n" + "\n".join(stale) + "\n")
    print(f"{'Checked' if args.check else 'Rendered'} shared components for {len(pages)} pages; "
          f"search and sitemap contain {len(entries)} pages.")


if __name__ == "__main__":
    main()
