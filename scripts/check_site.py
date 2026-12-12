"""Check published pages and assets using Python's standard library only."""

from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import json
import re
import sys
import hashlib

sys.dont_write_bytecode = True
from update_site import ROOT, site_pages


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
        self.anchors = []
        self.empty_links = []
        self.main = False
        self.content = []
        self.visible = []
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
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
    index = json.loads((ROOT / "search-index.json").read_text(encoding="utf-8"))
    if len({item["url"] for item in index}) != len(index):
        problems.append("Duplicate search index URLs")
    if problems:
        print("\n".join(problems))
        raise SystemExit(1)
    print(f"Checked {len(pages)} pages: local links, anchors, image dimensions, archive coverage and content checks passed.")


if __name__ == "__main__":
    main()
