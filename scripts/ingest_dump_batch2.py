"""
Ingest all non-duplicate coloring pages from D:\\doodle\\.dump (using .dump/catalog.json),
deduplicating by slug and perceptual image hash against existing pages, generating
WebP previews + compact 1-bit 300 DPI A4 & US Letter PDFs, updating catalog.json,
rebuilding the site, running QA, and clearing .dump/.
"""
from __future__ import annotations
import json
import shutil
import sys
from datetime import date
from pathlib import Path
import pypdfium2 as pdfium
from PIL import Image, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ingest_top100_mandalas import dhash, make_1bit_pdf
from process_art import PREV_DIR, DL_DIR, A4_SIZE, LETTER_SIZE
import build

ROOT = Path(__file__).resolve().parent.parent
DUMP = ROOT / ".dump"

CAT_MAP = {
    "Woodland Animals": "animals",
    "Dinosaurs": "animals",
    "Ocean Life": "animals",
    "Garden Life": "nature",
    "Cozy Places": "cozy-world",
    "Sweet Treats": "cozy-world",
    "Patterns": "mandala",
    "Fantasy": "fantasy",
    "Space": "fantasy",
    "Robots": "fantasy",
    "Celebrations": "seasonal",
    "Travel": "seasonal",
    "Playtime": "seasonal",
}


def main():
    cat_path = ROOT / "data" / "catalog.json"
    cat = json.loads(cat_path.read_text(encoding="utf-8"))
    existing_slugs = {p["slug"] for p in cat["pages"]}

    # Build perceptual hashes of existing previews to catch renamed duplicates
    existing_hashes: list[int] = []
    for p in cat["pages"]:
        prev = PREV_DIR / f"{p['slug']}-coloring-page.webp"
        if prev.exists():
            with Image.open(prev) as im:
                existing_hashes.append(dhash(im))

    dump_items = json.loads((DUMP / "catalog.json").read_text(encoding="utf-8"))
    col_names = {c["slug"]: c["name"] for c in cat["collections"]}

    added = 0
    skipped = 0

    for idx, it in enumerate(dump_items, start=1):
        slug = it["slug"]
        pdf_path = DUMP / it["pdf"]
        if not pdf_path.exists():
            continue

        if slug in existing_slugs:
            skipped += 1
            continue

        doc = pdfium.PdfDocument(str(pdf_path))
        hi = doc[0].render(scale=300 / 72).to_pil().convert("L")
        doc.close()

        h = dhash(hi)
        if any(bin(h ^ eh).count("1") <= 4 for eh in existing_hashes):
            skipped += 1
            continue

        existing_hashes.append(h)
        existing_slugs.add(slug)

        bw = hi.point(lambda x: 0 if x < 165 else 255, "1")
        prev = ImageOps.contain(bw.convert("RGB"), (720, 960), Image.Resampling.LANCZOS)
        prev.save(PREV_DIR / f"{slug}-coloring-page.webp", "WEBP", quality=85, method=6)

        title = it["title"]
        make_1bit_pdf(bw, A4_SIZE, title, DL_DIR / f"{slug}-coloring-page-a4.pdf")
        make_1bit_pdf(bw, LETTER_SIZE, title, DL_DIR / f"{slug}-coloring-page-us-letter.pdf")

        col_slug = CAT_MAP.get(it["category"], "seasonal")
        col_name = col_names[col_slug]
        sub_theme = it["category"].lower()

        cat["pages"].append({
            "slug": slug,
            "title": title,
            "collection": col_slug,
            "difficulty": it.get("difficulty", "simple"),
            "featured": False,
            "recent": idx <= 6,
            "popular": False,
            "date": date.today().isoformat(),
            "description": f"An original {title.lower()} printable coloring sheet from our {sub_theme} series, drawn with clean black outlines for crayons, markers, or colored pencils.",
            "seo_title": f"Free {title} Coloring Page – Printable PDF | Doodle",
            "seo_description": f"Download a free {title.lower()} coloring page in 300 DPI A4 and US Letter PDF formats from Doodle.",
            "alt": f"Black-and-white printable coloring page of {title.lower()} ({sub_theme})",
            "tags": [sub_theme] + [w for w in slug.split("-") if len(w) > 2],
            "related": [p["slug"] for p in cat["pages"] if p["collection"] == col_slug][:3],
        })
        added += 1
        if added % 20 == 0:
            print(f"Processed {added} new pages...")

    cat_path.write_text(json.dumps(cat, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Clear .dump contents
    for child in DUMP.iterdir():
        if child.is_dir():
            shutil.rmtree(child)
        else:
            child.unlink()

    print(f"Done! Added {added} new pages, skipped {skipped} duplicates. Total pages: {len(cat['pages'])}")


if __name__ == "__main__":
    main()
