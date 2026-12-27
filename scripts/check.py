#!/usr/bin/env python3
"""Local checks for AI Tool Explorer (stdlib only)."""

from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote
import json
import sys

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
ERRORS = []
PAGES = 0


class Checker(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.path = path
        self.title = 0
        self.h1 = 0
        self.description = False
        self.canonical = False
        self.ids = set()
        self.refs = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.add(a["id"])
        if tag == "title":
            self.title += 1
        elif tag == "h1":
            self.h1 += 1
        elif tag == "meta" and a.get("name") == "description":
            self.description = True
        elif tag == "link" and a.get("rel") == "canonical":
            self.canonical = True
        if tag in ("a", "link", "script", "img"):
            attr = "href" if tag in ("a", "link") else "src"
            if a.get(attr):
                self.refs.append((tag, a[attr]))

    def handle_endtag(self, tag):
        if tag == "title":
            self.title -= 1


for html_file in sorted(ROOT.rglob("*.html")):
    if ".git" in html_file.parts:
        continue
    PAGES += 1
    rel = html_file.relative_to(ROOT)
    checker = Checker(rel)
    checker.feed(html_file.read_text(encoding="utf-8"))
    if checker.title != 0:
        ERRORS.append(f"{rel}: title tag problem")
    if checker.h1 != 1:
        ERRORS.append(f"{rel}: expected 1 h1, found {checker.h1}")
    if not checker.description:
        ERRORS.append(f"{rel}: missing meta description")
    if not checker.canonical:
        ERRORS.append(f"{rel}: missing canonical link")
    for tag, ref in checker.refs:
        if ref.startswith(("http://", "https://", "mailto:", "data:", "//")):
            continue
        if ref.startswith("#"):
            if ref[1:] and ref[1:] not in checker.ids:
                ERRORS.append(f"{rel}: broken anchor {ref}")
            continue
        clean = unquote(ref.split("#")[0].split("?")[0])
        if not clean:
            continue
        target = (html_file.parent / clean).resolve()
        if not target.is_file():
            ERRORS.append(f"{rel}: broken {tag} reference '{ref}'")

products = json.loads((DATA / "products.json").read_text(encoding="utf-8"))
for p in products:
    if p.get("affiliate_url"):
        ERRORS.append(f"products.json: affiliate_url set for {p['slug']} (not approved)")
    if not p["official_url"].startswith("https://"):
        ERRORS.append(f"products.json: invalid official_url for {p['slug']}")
    if p["pricing_verified"] and not p["pricing_source"].startswith("https://"):
        ERRORS.append(f"products.json: missing pricing source for {p['slug']}")

sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
for html_file in sorted(ROOT.rglob("*.html")):
    rel = html_file.relative_to(ROOT).as_posix()
    if f"/{rel}<" not in sitemap:
        ERRORS.append(f"sitemap.xml: missing {rel}")

print(f"Checked {PAGES} HTML pages, {len(products)} products, sitemap.xml.")
if ERRORS:
    print("FAIL:")
    for err in ERRORS:
        print(" -", err)
    sys.exit(1)
print("PASS: no broken links, structure issues or unapproved affiliate links.")
