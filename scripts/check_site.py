"""Check published pages and assets using Python's standard library only."""

from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import json
import re
import sys
import hashlib
from html import unescape

sys.dont_write_bytecode = True
from update_site import ROOT, SITE_URL, CLUB, REDIRECTS, site_pages


class Page(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.ids = []
        self.refs = []
        self.images = []
        self.h1 = 0
        self.headers = 0
        self.footers = 0
        self.sponsors = 0
        self.meta = []
        self.canonicals = []
        self.anchors = []
        self.empty_links = []
        self.main = False
        self.content = []
        self.visible = []
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "meta":
            self.meta.append(attrs)
        if tag == "link" and attrs.get("rel") == "canonical":
            self.canonicals.append(attrs.get("href", ""))
        if tag == "main":
            self.main = True
        if tag == "h1":
            self.h1 += 1
        if tag == "header" and attrs.get("class") == "site-header":
            self.headers += 1
        if tag == "footer" and attrs.get("class") == "site-footer":
            self.footers += 1
        if tag == "aside" and "sponsor-rail" in attrs.get("class", "").split():
            self.sponsors += 1
        if attrs.get("id"):
            self.ids.append(attrs["id"])
        if tag == "a" and "href" in attrs:
            self.anchors.append([attrs["href"], attrs.get("aria-label", "")])
        if tag == "img":
            self.images.append(attrs)
            if self.anchors:
                self.anchors[-1][1] += attrs.get("alt", "")
        if tag != "base":
            self.refs.extend(attrs[key] for key in ("href", "src", "action", "data-source") if attrs.get(key))
        if attrs.get("srcset"):
            self.refs.extend(item.strip().split()[0] for item in attrs["srcset"].split(","))

    def handle_data(self, data):
        self.visible.append(data)
        if self.anchors:
            self.anchors[-1][1] += data
        if self.main:
            self.content.append(data)

    def handle_endtag(self, tag):
        if tag == "main":
            self.main = False
        if tag == "a" and self.anchors:
            url, text = self.anchors.pop()
            if not text.strip():
                self.empty_links.append(url)


def main():
    problems = []
    pages = {path: Page(path.read_text(encoding="utf-8")) for path in site_pages()}
    # Explicit case checking catches paths which work on Windows but fail on Pages.
    files = {path.relative_to(ROOT).as_posix() for path in ROOT.rglob("*")
             if path.is_file() and not any(part.startswith(".") or part == "output"
                                         for part in path.relative_to(ROOT).parts)}
    for path, page in pages.items():
        name = path.relative_to(ROOT).as_posix()
        if page.h1 != 1:
            problems.append(f"{name}: expected one h1, found {page.h1}")
        if page.headers != 1 or page.footers != 1:
            problems.append(f"{name}: shared header or footer is missing or duplicated")
        if name not in {"index.html", "search.html", "404.html"} and page.sponsors != 1:
            problems.append(f"{name}: sponsor acknowledgement is missing or duplicated")
        if len(page.canonicals) != 1 or not page.canonicals[0].startswith(SITE_URL):
            problems.append(f"{name}: expected one canonical URL under the published site")
        for key in ("og:title", "og:description", "og:url", "og:image", "twitter:card"):
            if len([meta for meta in page.meta if meta.get("name", meta.get("property")) == key and meta.get("content")]) != 1:
                problems.append(f"{name}: missing or duplicated sharing metadata: {key}")
        sponsor_files = {item["logo"].rsplit("/", 1)[-1] for item in CLUB["sponsors"]}
        logo_count = sum(attrs.get("src", "").rsplit("/", 1)[-1] in sponsor_files for attrs in page.images)
        if logo_count != len(CLUB["sponsors"]):
            problems.append(f"{name}: sponsor logo is missing or repeated")
        problems.extend(f"{name}: duplicate id {key}" for key, count in Counter(page.ids).items() if count > 1)
        problems.extend(f"{name}: empty link to {url}" for url in page.empty_links)
        if re.search(r"\bplaceholder\b|ignore the form below", " ".join(page.visible), re.I):
            problems.append(f"{name}: unfinished content is visible")
        for attrs in page.images:
            if "alt" not in attrs or not attrs.get("width") or not attrs.get("height"):
                problems.append(f"{name}: image needs alt text and intrinsic dimensions: {attrs.get('src')}")
        for url in page.refs:
            parsed = urlsplit(url)
            if parsed.scheme or parsed.netloc:
                continue
            target = (path.parent / unquote(parsed.path)).resolve() if parsed.path else path
            if target.is_dir():
                target /= "index.html"
            try:
                relative = target.relative_to(ROOT).as_posix()
            except ValueError:
                problems.append(f"{name}: local path leaves the site: {url}")
                continue
            if relative not in files:
                problems.append(f"{name}: missing or incorrectly capitalised local target: {url}")
            elif parsed.fragment and target in pages and unquote(parsed.fragment) not in pages[target].ids:
                problems.append(f"{name}: missing anchor: {url}")

    photos = pages[ROOT / "varsity/photos.html"]
    originals = {"varsity/" + attrs["data-source"] for attrs in photos.images if attrs.get("data-source")}
    for path in (ROOT / "varsity/pictures").iterdir():
        if path.is_file() and path.suffix.lower() in {".jpg", ".png"}:
            if path.relative_to(ROOT).as_posix() not in originals:
                problems.append(f"Varsity photograph is missing from the archive: {path.name}")
    for key, item in json.loads((ROOT / "data/images.json").read_text(encoding="utf-8")).items():
        source = ROOT / key
        if not source.exists() or hashlib.sha256(source.read_bytes()).hexdigest() != item["sha256"]:
            problems.append(f"Image variants need regenerating: {key}")
        for variant in item["variants"]:
            if not (ROOT / variant["url"]).exists():
                problems.append(f"Missing responsive image for {key}: {variant['url']}")
    for name, record in json.loads((ROOT / "data/archive-integrity.json").read_text(encoding="utf-8")).items():
        source = (ROOT / name).read_text(encoding="utf-8")
        table = re.search(r'<table class="' + re.escape(record["table_class"]) + r'">.*?</table>', source, re.S)
        if not table:
            problems.append(f"{name}: protected archive table is missing")
            continue
        cells = [" ".join(unescape(re.sub(r"<[^>]+>", " ", cell)).split())
                 for cell in re.findall(r"<t[dh]\b[^>]*>(.*?)</t[dh]>", table[0], re.S)]
        digest = hashlib.sha256("\n".join(cells).encode()).hexdigest()
        if len(re.findall(r"<tr\b", table[0])) != record["rows"] or digest != record["cell_text_sha256"]:
            problems.append(f"{name}: archived draw rows or cell text changed; verify against the recorded source")
    records = json.loads((ROOT / "data/varsity.json").read_text(encoding="utf-8"))
    if len({row["year"] for row in records}) != len(records):
        problems.append("Duplicate year in Varsity records")
    for row in records:
        year = str(row["year"])
        for name in ["varsity/varsity_results.html"] + (["varsity/oxfordteam.html"] if row["players"] else []):
            if "year" + year not in pages[ROOT / name].ids:
                problems.append(f"{name}: missing year record {year}")
        if row["photographs"] and "year" + year not in photos.ids:
            problems.append(f"Varsity records: photograph anchor is missing for {year}")
        report = row["report"] or ""
        match = re.search(r"varsity_(\d{2})\.html", report)
        if match and int(year) % 100 != int(match[1]):
            problems.append(f"Varsity records: report year disagrees for {year}")
    for name, expected in {
        "fixtures/reports/student-championships.html": [2017, 2018, 2021, 2023, 2024, 2025],
        "college/reports/previous-finals.html": [2018, 2021, 2022, 2023, 2024],
        "varsity/reports/homepage-records.html": [2017, 2018, 2021, 2022, 2023, 2024, 2025],
    }.items():
        page = pages.get(ROOT / name)
        if not page or any("year" + str(year) not in page.ids for year in expected):
            problems.append(f"{name}: a restored historical account is missing")
    index = json.loads((ROOT / "search-index.json").read_text(encoding="utf-8"))
    if any(item["url"] in REDIRECTS for item in index):
        problems.append("A redirect page appears in search results")
    home = (ROOT / "index.html").read_text(encoding="utf-8")
    structured = re.findall(r'<script type="application/ld\+json">(.*?)</script>', home, re.S)
    try:
        club = json.loads(structured[0]) if len(structured) == 1 else {}
        if club.get("@type") != "SportsClub" or club.get("email") != CLUB["email"] or club.get("url") != SITE_URL:
            problems.append("Homepage Club structured data is missing or inconsistent")
    except (ValueError, IndexError):
        problems.append("Homepage structured data is invalid JSON")
    if len({item["url"] for item in index}) != len(index):
        problems.append("Duplicate search index URLs")
    if problems:
        print("\n".join(problems))
        raise SystemExit(1)
    print(f"Checked {len(pages)} pages: local links, anchors, image dimensions, archive coverage and content checks passed.")


if __name__ == "__main__":
    main()
