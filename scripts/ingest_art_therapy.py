import json
import sys
from pathlib import Path
from PIL import Image, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent))
from process_art import clean_bw, make_pin, SRC_DIR, PREV_DIR, DL_DIR, PIN_DIR, A4_SIZE, LETTER_SIZE
from ingest_top100_mandalas import make_1bit_pdf

ART = Path(r"C:\Users\Melvin\.gemini\antigravity\brain\5634e353-10af-4005-a754-38e53c998638")
ITEMS = [
    {
        "file": "art_therapy_terrarium_1796808588805.jpg",
        "slug": "zen-botanical-terrarium",
        "title": "Zen Botanical Terrarium",
        "collection": "nature",
        "col_name": "Nature & Flowers",
        "difficulty": "detailed",
        "desc": "A geometric hanging glass terrarium filled with rosette succulents, arching fern fronds, trailing ivy, and smooth river pebbles. Fine botanical line work designed for calm, focused adult coloring.",
        "seo_title": "Free Zen Botanical Terrarium Coloring Page – Art Therapy PDF | Doodle",
        "seo_desc": "Download a free adult art-therapy botanical terrarium coloring page with succulents and ferns in 300 DPI A4 and US Letter PDF.",
        "alt": "Black-and-white art-therapy coloring page of a hanging glass terrarium filled with succulents, ferns, ivy, and river pebbles",
        "tags": ["art therapy", "terrarium", "succulents", "botanical", "adult", "mindful"],
        "related": ["botanical-leaves", "mindful-floral-wreath", "wildflower-garden"],
    },
    {
        "file": "art_therapy_lighthouse_1796808594641.jpg",
        "slug": "coastal-lighthouse",
        "title": "Coastal Lighthouse",
        "collection": "seasonal",
        "col_name": "Seasonal Coloring",
        "difficulty": "detailed",
        "desc": "A serene coastal lighthouse and keeper cottage perched above rhythmic ocean waves, wild cliffside grasses, stepping stones, and distant seagulls.",
        "seo_title": "Free Coastal Lighthouse Coloring Page – Art Therapy PDF | Doodle",
        "seo_desc": "Print a free adult art-therapy coastal lighthouse coloring page with ocean waves and cliffside wildflowers in A4 and US Letter PDF.",
        "alt": "Black-and-white art-therapy coloring page of a coastal lighthouse on a cliff overlooking ocean waves and wildflowers",
        "tags": ["art therapy", "lighthouse", "ocean", "waves", "coastal", "adult"],
        "related": ["summer-vacation", "wave-mosaic", "garden-cottage"],
    },
    {
        "file": "art_therapy_wreath_1796808593621.jpg",
        "slug": "mindful-floral-wreath",
        "title": "Mindful Floral Wreath",
        "collection": "nature",
        "col_name": "Nature & Flowers",
        "difficulty": "detailed",
        "desc": "An intricate circular wreath of layered peonies, roses, chamomile daisies, and eucalyptus stems framing a quiet open center for unhurried shading.",
        "seo_title": "Free Mindful Floral Wreath Coloring Page – Art Therapy PDF | Doodle",
        "seo_desc": "Download a free adult art-therapy floral wreath coloring page with peonies, roses, and eucalyptus in A4 and US Letter PDF.",
        "alt": "Black-and-white art-therapy coloring page of a circular botanical wreath with peonies, roses, daisies, and eucalyptus",
        "tags": ["art therapy", "wreath", "peonies", "floral", "mindful", "adult"],
        "related": ["flower-bouquet", "zen-botanical-terrarium", "zentangle-butterfly"],
    },
    {
        "file": "art_therapy_koi_v2_1796808627942.jpg",
        "slug": "zen-koi-pond",
        "title": "Zen Koi Pond",
        "collection": "animals",
        "col_name": "Cute Animals",
        "difficulty": "detailed",
        "desc": "Two graceful koi fish swimming head-to-tail in a calm circular pond surrounded by concentric water ripples, blooming lotus flowers, and lily pads.",
        "seo_title": "Free Zen Koi Pond Coloring Page – Art Therapy PDF | Doodle",
        "seo_desc": "Print a free adult art-therapy koi fish pond coloring page with lotus blossoms and ripples in 300 DPI A4 and US Letter PDF.",
        "alt": "Black-and-white art-therapy coloring page of two koi fish swimming among lotus flowers, lily pads, and water ripples",
        "tags": ["art therapy", "koi", "fish", "lotus", "zen", "adult"],
        "related": ["fox-in-wildflower-meadow", "rabbit-in-flower-garden", "mindful-floral-wreath"],
    },
    {
        "file": "art_therapy_butterfly_1796808605983.jpg",
        "slug": "zentangle-butterfly",
        "title": "Zentangle Butterfly",
        "collection": "nature",
        "col_name": "Nature & Flowers",
        "difficulty": "detailed",
        "desc": "A symmetrical swallowtail butterfly filled with meditative floral and paisley wing patterns, framed by delicate wildflower sprigs.",
        "seo_title": "Free Zentangle Butterfly Coloring Page – Art Therapy PDF | Doodle",
        "seo_desc": "Download a free adult art-therapy zentangle butterfly coloring page in printable 300 DPI A4 and US Letter PDF formats.",
        "alt": "Black-and-white art-therapy coloring page of a symmetrical butterfly with floral paisley wing patterns and wildflowers",
        "tags": ["art therapy", "butterfly", "zentangle", "paisley", "mindful", "adult"],
        "related": ["butterfly-garden", "mindful-floral-wreath", "wildflower-garden"],
    },
    {
        "file": "art_therapy_mosaic_1796808624653.jpg",
        "slug": "wave-mosaic",
        "title": "Stained-Glass Wave Mosaic",
        "collection": "mandala",
        "col_name": "Mandala & Patterns",
        "difficulty": "detailed",
        "desc": "A full-page stained-glass style mosaic of curling ocean waves, layered rolling hills, and a rising sun with radiating rays for meditative color-blocking.",
        "seo_title": "Free Stained-Glass Wave Mosaic Coloring Page – Art Therapy PDF | Doodle",
        "seo_desc": "Print a free adult art-therapy stained-glass wave and sun mosaic coloring page in A4 and US Letter PDF formats.",
        "alt": "Black-and-white art-therapy stained-glass mosaic coloring page with ocean waves, rolling hills, and rising sun",
        "tags": ["art therapy", "mosaic", "stained glass", "waves", "sun", "adult"],
        "related": ["coastal-lighthouse", "abstract-symmetry", "geometric-mandala"],
    },
]


def main():
    cat_path = Path(r"D:\doodle\data\catalog.json")
    cat = json.loads(cat_path.read_text(encoding="utf-8"))
    existing = {p["slug"] for p in cat["pages"]}

    for it in ITEMS:
        bw = clean_bw(ART / it["file"])
        hi = ImageOps.contain(bw, (2100, 2800), Image.Resampling.LANCZOS)
        hi.save(SRC_DIR / f"{it['slug']}-coloring-page.png", "PNG", dpi=(300, 300), optimize=True)
        prev = ImageOps.contain(bw.convert("RGB"), (720, 960), Image.Resampling.LANCZOS)
        prev.save(PREV_DIR / f"{it['slug']}-coloring-page.webp", "WEBP", quality=86, method=6)
        make_1bit_pdf(bw, A4_SIZE, it["title"], DL_DIR / f"{it['slug']}-coloring-page-a4.pdf")
        make_1bit_pdf(bw, LETTER_SIZE, it["title"], DL_DIR / f"{it['slug']}-coloring-page-us-letter.pdf")
        make_pin(bw, it["title"], it["col_name"], PIN_DIR / f"{it['slug']}-pin.png")

        if it["slug"] not in existing:
            cat["pages"].append({
                "slug": it["slug"],
                "title": it["title"],
                "collection": it["collection"],
                "difficulty": it["difficulty"],
                "featured": True,
                "recent": True,
                "popular": True,
                "date": "2026-12-09",
                "description": it["desc"],
                "seo_title": it["seo_title"],
                "seo_description": it["seo_desc"],
                "alt": it["alt"],
                "tags": it["tags"],
                "related": it["related"],
            })
            existing.add(it["slug"])
        print("Processed", it["slug"])

    cat_path.write_text(json.dumps(cat, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
