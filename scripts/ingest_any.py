"""
General-purpose .dump ingestor for Doodle.
Processes any .pdf (single or multi-page) or image (.png, .jpg, .jpeg, .webp)
in D:\\doodle\\.dump into 300 DPI PNG, WebP preview, A4 PDF, US Letter PDF,
and 1000x1500 Pinterest Pin, adds entries to data/catalog.json, rebuilds
the static site, runs QA checks, and removes processed files from .dump/.
"""
from __future__ import annotations
import json
import re
from datetime import date
from pathlib import Path
import pypdfium2 as pdfium
from process_art import process_one
import build

ROOT = Path(__file__).resolve().parent.parent
DUMP_DIR = ROOT / ".dump"
TMP_DIR = ROOT / "assets" / "images" / "_dump_tmp"

COLLECTION_KEYWORDS = {
    "animals": ["fox", "cat", "dog", "puppy", "owl", "bear", "rabbit", "bunny", "hedgehog", "elephant", "deer", "squirrel", "bird", "animal", "woodland"],
    "nature": ["flower", "garden", "leaf", "leaves", "botanical", "butterfly", "rose", "tulip", "daisy", "plant", "tree"],
    "cozy-world": ["cozy", "reading", "tea", "coffee", "window", "bedroom", "kitchen", "cottage", "room", "cafe", "book"],
    "mandala": ["mandala", "pattern", "symmetry", "geometric", "abstract", "zentangle"],
    "fantasy": ["fairy", "magic", "magical", "castle", "dragon", "unicorn", "enchanted", "wizard", "mermaid"],
    "seasonal": ["spring", "summer", "autumn", "fall", "winter", "christmas", "halloween", "snow", "pumpkin", "beach"],
}


def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s or "coloring-page"


def guess_collection(name: str) -> tuple[str, str]:
    low = name.lower()
    col_names = {c["slug"]: c["name"] for c in build.DATA["collections"]}
    for slug, words in COLLECTION_KEYWORDS.items():
        if any(w in low for w in words):
            return slug, col_names[slug]
    return "animals", col_names["animals"]


def main():
    if not DUMP_DIR.exists():
        print("No .dump folder found.")
        return

    files = sorted(
        p for p in DUMP_DIR.iterdir()
        if p.is_file() and p.suffix.lower() in {".pdf", ".png", ".jpg", ".jpeg", ".webp"}
    )
    if not files:
        print("No new PDFs or images found in .dump/.")
        return

    TMP_DIR.mkdir(parents=True, exist_ok=True)
    catalog_path = ROOT / "data" / "catalog.json"
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    existing = {p["slug"] for p in catalog["pages"]}
    added = 0

    for f in files:
        base_title = re.sub(r"[-_]+", " ", f.stem).strip().title()
        col_slug, col_name = guess_collection(f.stem)

        images_to_process: list[tuple[Path, str]] = []
        if f.suffix.lower() == ".pdf":
            doc = pdfium.PdfDocument(str(f))
            for idx in range(len(doc)):
                suffix = f" {idx + 1}" if len(doc) > 1 else ""
                out_png = TMP_DIR / f"{slugify(f.stem)}{f'-{idx+1}' if len(doc) > 1 else ''}.png"
                doc[idx].render(scale=300 / 72).to_pil().save(out_png)
                images_to_process.append((out_png, f"{base_title}{suffix}"))
            doc.close()
        else:
            images_to_process.append((f, base_title))

        for img_path, title in images_to_process:
            slug = slugify(title)
            while slug in existing:
                slug = f"{slug}-2"
            process_one(img_path, slug, title, col_name)
            catalog["pages"].append({
                "slug": slug,
                "title": title,
                "collection": col_slug,
                "difficulty": "classic",
                "featured": False,
                "recent": True,
                "popular": False,
                "date": date.today().isoformat(),
                "description": f"An original {title.lower()} printable coloring sheet from the {col_name} collection, formatted with crisp black outlines for pencils, crayons, or markers.",
                "seo_title": f"Free {title} Coloring Page – Printable PDF | Doodle",
                "seo_description": f"Download a free {title.lower()} coloring page in printable A4 and US Letter PDF formats from Doodle.",
                "alt": f"Black-and-white printable coloring page of {title.lower()}",
                "tags": [w for w in slug.split("-") if len(w) > 2],
                "related": [p["slug"] for p in catalog["pages"] if p["collection"] == col_slug][:3],
            })
            existing.add(slug)
            added += 1

        f.unlink()
        print(f"Processed & removed from .dump/: {f.name}")

    catalog_path.write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for t in TMP_DIR.glob("*"):
        t.unlink()
    if TMP_DIR.exists():
        TMP_DIR.rmdir()

    if added:
        build.main()
    print(f"Added {added} coloring page(s). Total catalog pages: {len(catalog['pages'])}")


if __name__ == "__main__":
    main()
