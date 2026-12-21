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
EXCLUDED = {"404.html", "search.html", "coaching/index.html", "college/join.html", "partnerships/benefits.html"}
REDIRECTS = {"partnerships/benefits.html": "partnerships.html#partner-with-ouacc"}
CLUB = json.loads((ROOT / "data/club.json").read_text(encoding="utf-8"))
IMAGES = json.loads((ROOT / "data/images.json").read_text(encoding="utf-8")) if (ROOT / "data/images.json").exists() else {}
VARSITY = json.loads((ROOT / "data/varsity.json").read_text(encoding="utf-8"))


def page_family(url):
    if url == "coaching/demomatch.html":
        return "archive"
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
    if url in {"members.html", "oucc/documents.html", "oucc/byelaws.html", "oucc/codeofconduct.html", "oucc/constitution.html"}:
        return "members"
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
    logos = ''.join('<a class="sponsor-link" href="' + prefix + 'partnerships.html" aria-label="Our partnership with ' + html_escape(sponsor["name"], quote=True) + '"><img src="' + prefix + html_escape(sponsor["logo"], quote=True) + '" alt="' + html_escape(sponsor["name"], quote=True) + '" width="' + str(sponsor["width"]) + '" height="' + str(sponsor["height"]) + '" loading="lazy" data-logo="true"></a>' for sponsor in CLUB["sponsors"])
    rendered = rendered.replace("{{sponsor_logos}}", logos)
    rendered = rendered.replace("{{footer_sponsors}}", logos if url in {"index.html", "search.html", "404.html"} else '<a href="' + prefix + 'partnerships.html">Our sponsor: ' + html_escape(CLUB["sponsors"][0]["name"]) + '</a>')
    resource = '<p class="sponsor-resource">New to the sport? <a href="' + prefix + 'coaching/howtoplay.html">Explore learning resources</a>.</p>' if section in {"members", "varsity", "fixtures"} else ""
    rendered = rendered.replace("{{sponsor_resource}}", resource)
    rendered = rendered.replace("{{social_links}}", " · ".join('<a href="' + html_escape(item["url"], quote=True) + '">' + html_escape(item["name"]) + '</a>' for item in CLUB["social_links"]))
    rows = "".join('<tr><th scope="row">' + escape(fee["category"]) + '</th><td>' +
                   escape(fee["period"]) + '</td><td>£' + str(fee["price"]) + '</td></tr>'
                   for fee in CLUB["membership"]["fees"])
    replacements = {
        "email": CLUB["email"], "booking_url": CLUB["booking_url"],
        "applications_open": CLUB["membership"]["applications_open"],
        "key_deposit": str(CLUB["membership"]["key_deposit"]),
        "season_opens": CLUB["season"]["opens"], "club_night": CLUB["season"]["club_night"],
        "student_fee": str(min(fee["price"] for fee in CLUB["membership"]["fees"] if fee["category"] == "Oxford University student")),
        "mailing_list_url": "mailto:" + CLUB["mailing_list"]["subscribe_email"] + "?subject=subscribe",
        "mailing_list_instructions": CLUB["mailing_list"]["instructions"],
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
    rendered = "\n".join(line.rstrip() for line in rendered.splitlines())
    if "{{" in rendered:
        raise ValueError(f"Unresolved template token for {url}")
    return rendered


def render_varsity(name, url):
    prefix = "../" * (len(Path(url).parts) - 1)
    def link(target, label):
        href = target if urlsplit(target).scheme else prefix + target
        return '<a href="' + html_escape(href, quote=True) + '">' + html_escape(label) + '</a>'
    def related(row):
        links = []
        year = str(row["year"])
        if row["players"] and name != "varsity_teams":
            links.append(link("varsity/oxfordteam.html#year" + year, "Oxford team"))
        if row["photographs"]:
            links.append(link("varsity/photos.html#year" + year, "Photographs"))
        if row["report"] and name != "varsity_reports":
            label = "Report – Anglia Croquet" if "angliacroquet.uk" in row["report"] else "Match report"
            links.append(link(row["report"], label))
        if name != "varsity_results":
            links.append(link("varsity/varsity_results.html#year" + year, "Result"))
        if row.get("source"):
            links.append(link(row["source"], "Contemporary source"))
        return " · ".join(links) or "No further record available"
    if name == "varsity_reports":
        return '<ul class="resource-list">' + ''.join('<li><strong>' + str(row["year"]) + '</strong> – ' +
            link(row["report"], "Anglia Croquet report" if "angliacroquet.uk" in row["report"] else "Club match report") +
            '<p class="archive-related">' + related(row) + '</p></li>' for row in VARSITY if row["report"]) + '</ul>'
    heads = ["Year", "Winning side", "Score", "Related records"] if name == "varsity_results" else ["Year", "Oxford players (recorded handicaps)", "Related records"]
    rows = []
    for row in VARSITY:
        if name == "varsity_teams" and not row["players"]:
            continue
        year = str(row["year"])
        cells = [html_escape(row["winner"] or "Not recorded"), html_escape(row["score"] or "Not recorded")] if name == "varsity_results" else ['<br>'.join(html_escape(p) for p in row["players"])]
        if row.get("note") and name == "varsity_results":
            cells[-1] += '<p class="record-note">' + html_escape(row["note"]) + '</p>'
        rows.append('<tr id="year' + year + '"><th scope="row">' + year + '</th>' + ''.join('<td>' + c + '</td>' for c in cells) + '<td>' + related(row) + '</td></tr>')
    caption = "Recorded Varsity match results" if name == "varsity_results" else "Recorded Oxford Varsity teams"
    table_class = name.replace("_", "-")
    return '<div class="table-scroll" role="region" aria-label="' + caption + ': horizontal scrolling available" tabindex="0"><table class="' + table_class + '"><caption>' + caption + '</caption><thead><tr>' + ''.join('<th scope="col">' + h + '</th>' for h in heads) + '</tr></thead><tbody>' + ''.join(rows) + '</tbody></table></div>'


def render_page(source, url, templates):
    values = {**CLUB["membership"], "season_opens": CLUB["season"]["opens"], "club_night": CLUB["season"]["club_night"],
              "mailing_list_instructions": CLUB["mailing_list"]["instructions"], "cuppers_status": CLUB["cuppers"]["entry_status"]}
    for field in values:
        source = re.sub(r'<!-- CLUB:' + field + r' -->.*?<!-- /CLUB:' + field + r' -->',
                        lambda _, field=field: '<!-- CLUB:' + field + ' -->' +
                        html_escape(str(values[field])) + '<!-- /CLUB:' + field + ' -->', source, flags=re.S)
    for name in ("varsity_results", "varsity_teams", "varsity_reports"):
        start, end = '<!-- BEGIN SHARED ' + name.upper() + ' -->', '<!-- END SHARED ' + name.upper() + ' -->'
        if start in source:
            source = re.sub(re.escape(start) + '.*?' + re.escape(end), lambda _, name=name: start + '\n' + render_varsity(name, url) + '\n' + end, source, flags=re.S)
    if url == "varsity/photos.html":
        by_year = {str(row["year"]): row for row in VARSITY}
        def photo_records(match):
            opening, section = match[1], match[2]
            marker = re.search(r'id="year(\d{4})"', section)
            if not marker:
                return match[0]
            year = marker[1]
            section = re.sub(r'<p class="archive-related"[^>]*>.*?</p>', '', section, flags=re.S)
            row = by_year.get(year)
            if not row:
                return match[0]
            links = ['<a href="varsity_results.html#year' + year + '">Result</a>']
            if row["players"]:
                links.append('<a href="oxfordteam.html#year' + year + '">Oxford team and handicaps</a>')
            if row["report"]:
                target = row["report"] if urlsplit(row["report"]).scheme else '../' + row["report"]
                links.append('<a href="' + html_escape(target, quote=True) + '">' + ('Anglia Croquet report' if 'angliacroquet.uk' in target else 'Match report') + '</a>')
            return opening + section + '<p class="archive-related">' + ' · '.join(links) + '</p></section>'
        source = re.sub(r'(<section class="archive-year"[^>]*>)(.*?)</section>', photo_records, source, flags=re.S)
    source = re.sub(r'<body\b[^>]*>',
                    lambda match: re.sub(r'\sdata-page-type="[^"]*"', '', match[0])[:-1] +
                    f' data-page-type="{page_family(url)}">', source, count=1)
    parents = {"club": ("oucc/about.html", "The Club"), "play": ("coaching/howtoplay.html", "Learn"),
               "cuppers": ("college/cuppersintro.html", "Cuppers"), "varsity": ("varsity/index.html", "Varsity"),
               "fixtures": ("fixtures/index.html", "Fixtures"), "members": ("members.html", "Members")}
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
    source = re.sub(r'<a\b[^>]*data-club-mailing="true"[^>]*>',
                    lambda m: re.sub(r'href="[^"]*"', 'href="mailto:' + html_escape(CLUB["mailing_list"]["subscribe_email"], quote=True) + '?subject=subscribe"', m[0]), source)
    return render_metadata(render_images(source, url), url)


def render_metadata(source, url):
    source = re.sub(r'\s*<!-- BEGIN SHARED METADATA -->.*?<!-- END SHARED METADATA -->', '', source, flags=re.S)
    title = re.search(r'<title>(.*?)</title>', source, re.S)[1]
    description = re.search(r'<meta name="description" content="([^"]*)"', source)[1]
    # Decode once before re-escaping attribute values.
    from html import unescape
    title, description = unescape(title), unescape(description)
    canonical_path = REDIRECTS.get(url, "coaching/howtoplay.html" if url == "coaching/index.html" else url).split("#")[0]
    canonical = SITE_URL + ("" if canonical_path == "index.html" else canonical_path)
    image_url = SITE_URL + "images/editorial/playing_in_the_parks.jpg"
    fields = [("property", "og:type", "website"), ("property", "og:site_name", "OUACC"),
              ("property", "og:locale", "en_GB"), ("property", "og:title", title),
              ("property", "og:description", description), ("property", "og:url", canonical),
              ("property", "og:image", image_url), ("property", "og:image:alt", "Croquet on the OUACC courts in the University Parks"),
              ("name", "twitter:card", "summary_large_image"), ("name", "twitter:title", title),
              ("name", "twitter:description", description), ("name", "twitter:image", image_url),
              ("name", "twitter:image:alt", "Croquet on the OUACC courts in the University Parks")]
    metadata = '<!-- BEGIN SHARED METADATA -->\n<link rel="canonical" href="' + html_escape(canonical, quote=True) + '">\n'
    metadata += "\n".join('<meta ' + kind + '="' + key + '" content="' + html_escape(value, quote=True) + '">' for kind, key, value in fields)
    if url in REDIRECTS:
        prefix = "../" * (len(Path(url).parts) - 1)
        metadata += '\n<meta http-equiv="refresh" content="0; url=' + prefix + html_escape(REDIRECTS[url], quote=True) + '">'
    if url in {"404.html", "search.html"} or url in REDIRECTS:
        metadata += '\n<meta name="robots" content="noindex, follow">'
    if url == "index.html":
        club = {"@context": "https://schema.org", "@type": "SportsClub", "@id": SITE_URL + "#club",
                "name": "Oxford University Association Croquet Club", "alternateName": "OUACC", "url": SITE_URL,
                "email": CLUB["email"], "foundingDate": "1867", "image": image_url,
                "logo": SITE_URL + "images/ouacc-crest.png", "sameAs": [item["url"] for item in CLUB["social_links"]],
                "address": {"@type": "PostalAddress", "addressLocality": "Oxford", "addressCountry": "GB"},
                "geo": {"@type": "GeoCoordinates", "latitude": 51.7601804, "longitude": -1.2530324}}
        metadata += '\n<script type="application/ld+json">' + json.dumps(club, ensure_ascii=False).replace("<", "\\u003c") + '</script>'
    metadata += '\n<!-- END SHARED METADATA -->\n'
    source = re.sub(r'\s*</head>', '</head>', source, count=1)
    return source.replace("</head>", "\n" + metadata + "</head>", 1)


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
                if attrs.get("data-size") == "mosaic":
                    attrs["sizes"] = "(max-width: 600px) 100vw, (max-width: 900px) 50vw, 400px"
                if attrs.get("data-size") == "mosaic-wide":
                    attrs["sizes"] = "(max-width: 900px) 100vw, 800px"
                if attrs.get("data-size") == "half":
                    # Half-width but cropped to a near-square box: the 3:2 image
                    # is drawn at about 80% of the viewport width.
                    attrs["sizes"] = "(max-width: 900px) 100vw, 80vw"
                if attrs.get("fetchpriority") == "high":
                    attrs["sizes"] = "100vw"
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
        self.in_caption = False
        self.heading = []
        self.text = []

    def handle_starttag(self, tag, attrs):
        if tag == "main":
            self.in_main = True
        if tag == "h1":
            self.in_heading = True
        if self.in_main and tag == "nav":
            self.nav_depth += 1
        if tag == "figcaption":
            self.in_caption = True

    def handle_endtag(self, tag):
        if tag == "main":
            self.in_main = False
        if tag == "h1":
            self.in_heading = False
        if self.in_main and tag == "nav":
            self.nav_depth = max(0, self.nav_depth - 1)
        if tag == "figcaption":
            self.in_caption = False

    def handle_data(self, text):
        if self.in_heading:
            self.heading.append(text)
        # Photo captions and credits make poor search snippets.
        if self.in_main and not self.nav_depth and not self.in_caption:
            self.text.append(text)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail if generated files need updating")
    args = parser.parse_args()
    templates = {name: (ROOT / "_includes" / f"{name}.html").read_text(encoding="utf-8")
                 for name in ("header", "footer", "sponsor", "membership", "key-facts")}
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
            # Text nodes are joined with spaces; drop the stray space this leaves before punctuation.
            "text": re.sub(r"\s+([.,;:!?)\]])", r"\1", " ".join(" ".join(page.text).split())),
            "section": {"club": "The Club", "play": "Learn", "cuppers": "Cuppers",
                        "varsity": "Varsity", "fixtures": "Fixtures", "members": "Members", "home": "Home"}.get(section_for(url), "The Club"),
            "archive": page_family(url) == "archive" or "/history/" in url or url in {"oucc/history.html", "college/join.html", "oucc/constitution.html", "oucc/codeofconduct.html"},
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
