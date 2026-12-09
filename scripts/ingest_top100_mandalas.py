"""
Selects the Top 100 deduplicated, clean mandalas from D:\\doodle\\.dump,
renders them at 300 DPI, saves 1-bit compressed A4 & US Letter PDFs (~35-70 KB)
and WebP previews, adds them to data/catalog.json under 'mandala', rebuilds the
site, and runs QA.
"""
from __future__ import annotations
import json
import re
from datetime import date
from pathlib import Path
import pypdfium2 as pdfium
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
import build

ROOT = Path(__file__).resolve().parent.parent
DUMP_DIR = ROOT / ".dump"
PREV_DIR = ROOT / "assets" / "images" / "previews"
DL_DIR = ROOT / "assets" / "downloads"

A4_SIZE = (2480, 3508)
LETTER_SIZE = (2550, 3300)

EXCLUDE_NAMES = {
    "intricate-lace-40.pdf",
    "folk-pattern-05.pdf",
    "floral-bloom-23.pdf",
    "geometric-star-16.pdf",
    "intricate-lace-23.pdf",
    "intricate-lace-24.pdf",
    "intricate-lace-53.pdf",
}


def dhash(im: Image.Image) -> int:
    small = im.convert("L").resize((9, 8), Image.Resampling.LANCZOS)
    px = list(small.getdata())
    h = 0
    for row in range(8):
        for col in range(8):
            if px[row * 9 + col] > px[row * 9 + col + 1]:
                h |= 1 << (row * 8 + col)
    return h


def load_font(size: int):
    for c in (r"C:\Windows\Fonts\georgia.ttf", r"C:\Windows\Fonts\segoeui.ttf"):
        if Path(c).exists():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def make_1bit_pdf(bw_1bit: Image.Image, page_size: tuple[int, int], title: str, out_path: Path):
    canvas = Image.new("L", page_size, 255)
    margin_x = int(page_size[0] * 0.08)
    margin_top = int(page_size[1] * 0.07)
    margin_bottom = int(page_size[1] * 0.09)
    avail_w = page_size[0] - 2 * margin_x
    avail_h = page_size[1] - margin_top - margin_bottom

    fitted = ImageOps.contain(bw_1bit.convert("L"), (avail_w, avail_h), Image.Resampling.LANCZOS)
    x = (page_size[0] - fitted.width) // 2
    y = margin_top + (avail_h - fitted.height) // 2
    canvas.paste(fitted, (x, y))

    draw = ImageDraw.Draw(canvas)
    font = load_font(32)
    footer = f"{title}  •  doodle.melvinvarghese.in  •  Free for personal & classroom use"
    bbox = draw.textbbox((0, 0), footer, font=font)
    tw = bbox[2] - bbox[0]
    draw.text(((page_size[0] - tw) // 2, page_size[1] - int(page_size[1] * 0.055)), footer, fill=90, font=font)

    # Save as 1-bit B&W PDF for crisp 300 DPI lines + tiny ~40 KB file size
    canvas.point(lambda v: 0 if v < 170 else 255, "1").save(out_path, "PDF", resolution=300.0)


def clean_title(stem: str, folder: str) -> str:
    t = re.sub(r"[-_]+", " ", stem).strip().title()
    t = re.sub(r"\b0+(\d+)\b", r"\1", t)
    if "mandala" not in t.lower():
        t = f"{t} Mandala"
    return t


def main():
    pdfs = sorted(DUMP_DIR.rglob("*.pdf"))
    scored = []
    for p in pdfs:
        if p.name in EXCLUDE_NAMES or p.parent.name.startswith("_"):
            continue
        try:
            doc = pdfium.PdfDocument(str(p))
            im = doc[0].render(scale=0.6).to_pil().convert("L")
            doc.close()
            total = im.width * im.height
            hist = im.histogram()
            ink_ratio = sum(hist[:180]) / total
            if ink_ratio < 0.05 or ink_ratio > 0.30:
                continue
            edges = im.filter(ImageFilter.FIND_EDGES).histogram()
            edge_px = sum(edges[80:]) / total
            size_kb = min(p.stat().st_size / 1024.0, 450.0)
            score = edge_px * 1000.0 + size_kb * 0.06
            if p.parent.name in ("simple", "kids"):
                score *= 0.65
            scored.append((score, dhash(im), p))
        except Exception:
            pass

    scored.sort(key=lambda x: x[0], reverse=True)

    # Deduplicate by perceptual hash
    selected: list[Path] = []
    seen_hashes: list[int] = []
    for score, h, p in scored:
        if any(bin(h ^ sh).count("1") <= 4 for sh in seen_hashes):
            continue
        seen_hashes.append(h)
        selected.append(p)
        if len(selected) == 100:
            break

    print(f"Selected {len(selected)} unique top mandalas.")

    catalog_path = ROOT / "data" / "catalog.json"
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    existing_slugs = {p["slug"] for p in catalog["pages"]}

    for idx, p in enumerate(selected, start=1):
        folder = p.parent.name
        title = clean_title(p.stem, folder)
        slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
        while slug in existing_slugs:
            slug = f"{slug}-2"
        existing_slugs.add(slug)

        doc = pdfium.PdfDocument(str(p))
        hi = doc[0].render(scale=300 / 72).to_pil().convert("L")
        doc.close()
        bw = hi.point(lambda x: 0 if x < 165 else 255, "1")

        # WebP preview
        prev = ImageOps.contain(bw.convert("RGB"), (720, 960), Image.Resampling.LANCZOS)
        prev.save(PREV_DIR / f"{slug}-coloring-page.webp", "WEBP", quality=85, method=6)

        # Compact 1-bit A4 & US Letter PDFs
        make_1bit_pdf(bw, A4_SIZE, title, DL_DIR / f"{slug}-coloring-page-a4.pdf")
        make_1bit_pdf(bw, LETTER_SIZE, title, DL_DIR / f"{slug}-coloring-page-us-letter.pdf")

        theme = folder.replace("-", " ")
        difficulty = "classic" if folder in ("kids", "simple", "seasonal", "love-hearts") else "detailed"

        catalog["pages"].append({
            "slug": slug,
            "title": title,
            "collection": "mandala",
            "difficulty": difficulty,
            "featured": False,
            "recent": idx <= 8,
            "popular": idx <= 4,
            "date": date.today().isoformat(),
            "description": f"An intricate {theme} mandala coloring sheet featuring balanced circular symmetry and crisp black outlines for relaxing, mindful coloring.",
            "seo_title": f"Free {title} Coloring Page – Printable PDF | Doodle",
            "seo_description": f"Download a free {title.lower()} coloring page in 300 DPI A4 and US Letter PDF formats from Doodle.",
            "alt": f"Black-and-white printable coloring page of a {title.lower()} with symmetrical {theme} patterns",
            "tags": ["mandala", theme, "symmetry", "mindful", "printable"],
            "related": ["floral-mandala", "geometric-mandala", "nature-pattern"],
        })

        p.unlink()
        if idx % 20 == 0:
            print(f"Processed {idx}/100...")

    catalog_path.write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    build.main()
    print("Finished ingesting Top 100 mandalas! Total catalog pages:", len(catalog["pages"]))


if __name__ == "__main__":
    main()
