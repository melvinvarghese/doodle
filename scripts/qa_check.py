"""
Automated QA check for Doodle static site:
- Validates all HTML files: unique title, unique description, canonical, H1, img alt/width/height
- Verifies every internal href/src resolves to a real file on disk
- Verifies all 60 PDFs (30 A4 + 30 US Letter) start with %PDF-
- Verifies sitemap.xml XML syntax and URL coverage
"""
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "data" / "catalog.json").read_text(encoding="utf-8"))
EXPECTED_PAGES = len(DATA["pages"])
EXPECTED_PDFS = EXPECTED_PAGES * 2
EXPECTED_SITEMAP = 6 + len(DATA["collections"]) + EXPECTED_PAGES
html_files = sorted(ROOT.rglob("*.html"))

titles = {}
descriptions = {}
errors = []

for f in html_files:
    text = f.read_text(encoding="utf-8")
    rel = f.relative_to(ROOT).as_posix()

    t_m = re.search(r"<title>(.*?)</title>", text, re.S)
    d_m = re.search(r'<meta name="description" content="(.*?)"', text)
    c_m = re.search(r'<link rel="canonical" href="(.*?)"', text)
    h1_m = re.search(r"<h1[^>]*>(.*?)</h1>", text, re.S)

    if not t_m or not t_m.group(1).strip():
        errors.append(f"{rel}: missing title")
    else:
        t = t_m.group(1).strip()
        if t in titles:
            errors.append(f"{rel}: duplicate title with {titles[t]}")
        titles[t] = rel

    if not d_m or not d_m.group(1).strip():
        errors.append(f"{rel}: missing meta description")
    else:
        d = d_m.group(1).strip()
        if d in descriptions:
            errors.append(f"{rel}: duplicate description with {descriptions[d]}")
        descriptions[d] = rel

    if not c_m:
        errors.append(f"{rel}: missing canonical")
    if not h1_m:
        errors.append(f"{rel}: missing h1")

    # Check imgs
    for img_tag in re.findall(r"<img\b[^>]*>", text):
        if 'alt="' not in img_tag:
            errors.append(f"{rel}: img missing alt: {img_tag[:60]}")
        if 'width="' not in img_tag or 'height="' not in img_tag:
            errors.append(f"{rel}: img missing width/height: {img_tag[:60]}")

    # Check internal links & assets
    for attr, target in re.findall(r'(href|src)="(/[^"]*)"', text):
        clean = target.split("#")[0].split("?")[0]
        if clean == "/":
            disk = ROOT / "index.html"
        elif clean.endswith("/"):
            disk = ROOT / clean.lstrip("/") / "index.html"
        else:
            disk = ROOT / clean.lstrip("/")
        if not disk.exists():
            errors.append(f"{rel}: broken {attr}={target} -> {disk}")

# Check PDFs
pdfs = sorted((ROOT / "assets" / "downloads").glob("*.pdf"))
if len(pdfs) != EXPECTED_PDFS:
    errors.append(f"Expected {EXPECTED_PDFS} PDFs, found {len(pdfs)}")
for p in pdfs:
    if p.stat().st_size < 1024 or not p.read_bytes().startswith(b"%PDF-"):
        errors.append(f"Invalid PDF: {p.name}")

# Check sitemap.xml
try:
    tree = ET.parse(ROOT / "sitemap.xml")
    locs = [el.text for el in tree.getroot().iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
    if len(locs) != EXPECTED_SITEMAP:
        errors.append(f"Expected {EXPECTED_SITEMAP} sitemap URLs, found {len(locs)}")
except Exception as exc:
    errors.append(f"sitemap.xml parse error: {exc}")

print(f"Checked {len(html_files)} HTML files, {len(pdfs)} PDFs, sitemap.xml.")
if errors:
    print("ERRORS:")
    for e in errors:
        print(" -", e)
    raise SystemExit(1)
print("ALL AUTOMATED SEO, LINK & PDF CHECKS PASSED!")
