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
from urllib.parse import urlsplit, unquote
from html import escape as html_escape

ROOT = Path(__file__).resolve().parents[1]
SITE_URL = "https://teodoro-dagostinogarcia.github.io/web5/"
EXCLUDED = {"404.html", "search.html", "coaching/index.html", "college/join.html"}
CLUB = json.loads((ROOT / "data/club.json").read_text(encoding="utf-8"))
IMAGES = json.loads((ROOT / "data/images.json").read_text(encoding="utf-8")) if (ROOT / "data/images.json").exists() else {}


def page_family(url):
    if url == "index.html":
        return "home"
    if url in {"404.html", "search.html"}:
        return "utility"
    if "/reports/" in url or "/archive/" in url or url in {
        "varsity/photos.html", "varsity/oxfordteam.html", "varsity/varsity_results.html",
        "varsity/halfblue.html", "varsity/archive.html", "varsity/matchreports.html",
        "college/cuppersarchive.html",
    }:
        return "archive"
    if url in {"oucc/join.html", "oucc/directions.html", "members.html", "fixtures/index.html",
               "fixtures/studentchamps.html", "college/cuppersintro.html", "college/cupperssignup.html",
               "college/cuppersresults.html", "college/cupperspaypal.html"}:
        return "practical"
    return "reading"


def site_pages():
    for path in sorted(ROOT.rglob("*.html")):
        parts = path.relative_to(ROOT).parts
        if any(part.startswith((".", "_")) or part in {"output", "node_modules"} for part in parts):
            continue
        yield path


def section_for(url):
    if url == "college/equipment.html":
        return "play"
    if url == "index.html":
        return "home"
    if url == "search.html":
        return "search"
    if url == "404.html":
        return ""
    return {
        "oucc": "club", "coaching": "play", "college": "cuppers",
        "varsity": "varsity", "fixtures": "fixtures",
    }.get(url.split("/")[0], "club")


def render_component(template, url):
    prefix = "../" * (len(Path(url).parts) - 1)
    section = section_for(url)
    rendered = template.replace("{{root}}", prefix).rstrip()
    rows = "".join('<tr><th scope="row">' + escape(fee["category"]) + '</th><td>' +
                   escape(fee["period"]) + '</td><td>£' + str(fee["price"]) + '</td></tr>'
                   for fee in CLUB["membership"]["fees"])
    replacements = {
        "email": CLUB["email"], "booking_url": CLUB["booking_url"],
        "applications_open": CLUB["membership"]["applications_open"],
        "key_deposit": str(CLUB["membership"]["key_deposit"]),
    }
    for key, value in replacements.items():
        rendered = rendered.replace("{{" + key + "}}", escape(value))
    rendered = rendered.replace("{{membership_rows}}", rows)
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
    for field in ("key_deposit", "applications_open"):
        source = re.sub(r'<!-- CLUB:' + field + r' -->.*?<!-- /CLUB:' + field + r' -->',
                        lambda _, field=field: '<!-- CLUB:' + field + ' -->' +
                        html_escape(str(CLUB["membership"][field])) + '<!-- /CLUB:' + field + ' -->', source, flags=re.S)
    source = re.sub(r'<body\b[^>]*>',
                    lambda match: re.sub(r'\sdata-page-type="[^"]*"', '', match[0])[:-1] +
                    f' data-page-type="{page_family(url)}">', source, count=1)
    parents = {"club": ("oucc/about.html", "The Club"), "play": ("coaching/howtoplay.html", "Learn"),
               "cuppers": ("college/cuppersintro.html", "Cuppers"), "varsity": ("varsity/index.html", "Varsity"),
               "fixtures": ("fixtures/index.html", "Fixtures")}
    prefix = "../" * (len(Path(url).parts) - 1)
    trail = '<a href="' + prefix + 'index.html">Home</a>'
    if section_for(url) in parents:
        target, label = parents[section_for(url)]
        trail += ' / ' + (label if target == url else '<a href="' + prefix + target + '">' + label + '</a>')
    source = re.sub(r'<(?:div|nav) class="breadcrumb"[^>]*>.*?</(?:div|nav)>',
                    lambda _: '<nav class="breadcrumb" aria-label="Breadcrumb">' + trail + '</nav>', source, flags=re.S)
    for name, template in templates.items():
        start = f"<!-- BEGIN SHARED {name.upper()} -->"
        end = f"<!-- END SHARED {name.upper()} -->"
        pattern = re.escape(start) + r".*?" + re.escape(end)
        if start not in source and name not in {"header", "footer"}:
            continue
        component = render_component(template, url)
        source, count = re.subn(pattern, lambda _: start + "\n" + component + "\n" + end,
                                source, flags=re.S)
        if count != 1:
            raise ValueError(f"Expected one shared {name} region in {url}; found {count}")
    def contact(match):
        link = match[0]
        old = re.search(r'href="mailto:([^"?]+)', link)
        if not old:
            return link
        link = link.replace('href="mailto:' + old[1], 'href="mailto:' + html_escape(CLUB["email"]))
        if re.search(r'>' + re.escape(old[1]) + r'</a>$', link):
            link = link.replace('>' + old[1] + '</a>', '>' + html_escape(CLUB["email"]) + '</a>')
        return link
    source = re.sub(r'<a\b[^>]*data-club-contact="true"[^>]*>.*?</a>', contact, source, flags=re.S)
    source = re.sub(r'<a\b[^>]*data-club-booking="true"[^>]*>',
                    lambda m: re.sub(r'href="[^"]*"', 'href="' + html_escape(CLUB["booking_url"], quote=True) + '"', m[0]), source)
    return render_images(source, url)


class ImageAttributes(HTMLParser):
    def handle_starttag(self, tag, attrs):
        self.attrs = dict(attrs)


def render_images(source, url):
    def image(match):
        parser = ImageAttributes()
        parser.feed(match[0])
        attrs = parser.attrs
        original = attrs.get("data-source", attrs.get("src", ""))
        if urlsplit(original).scheme:
            return match[0]
        path = (ROOT / Path(url).parent / unquote(original)).resolve()
        try:
            key = path.relative_to(ROOT).as_posix()
        except ValueError:
            return match[0]
        info = IMAGES.get(key)
        if info:
            attrs["width"], attrs["height"] = str(info["width"]), str(info["height"])
            variants = info["variants"]
            if variants:
                prefix = "../" * (len(Path(url).parts) - 1)
                attrs["data-source"] = original
                preferred = next((v for v in variants if v["width"] >= 960), variants[-1])
                attrs["src"] = prefix + preferred["url"]
                attrs["srcset"] = ", ".join(prefix + v["url"] + " " + str(v["width"]) + "w" for v in variants)
                attrs["sizes"] = "(max-width: 900px) calc(100vw - 72px), (max-width: 1200px) calc(100vw - 360px), 960px"
                if attrs.get("data-size") == "card":
                    attrs["sizes"] = "(max-width: 600px) calc(100vw - 32px), 360px"
                if attrs.get("fetchpriority") == "high":
                    attrs["sizes"] = "(max-width: 900px) 100vw, 650px"
        if "images/partners/" in original:
            attrs["data-logo"] = "true"
        attrs.setdefault("loading", "eager" if "brand-mark" in attrs.get("class", "") else "lazy")
        attrs.setdefault("decoding", "async")
        return "<img " + " ".join(key if value is None else key + '="' + html_escape(value, quote=True) + '"'
                                  for key, value in attrs.items()) + ">"
    return re.sub(r'<img\b[^>]*>', image, source, flags=re.S | re.I)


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
                 for name in ("header", "footer", "sponsor", "membership")}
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
            "section": {"club": "The Club", "play": "Learn", "cuppers": "Cuppers",
                        "varsity": "Varsity", "fixtures": "Fixtures", "home": "Home"}.get(section_for(url), "The Club"),
            "archive": page_family(url) == "archive" or url in {"college/join.html", "oucc/constitution.html", "oucc/codeofconduct.html"},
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
