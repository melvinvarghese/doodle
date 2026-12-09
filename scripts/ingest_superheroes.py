import json
import sys
from pathlib import Path
from PIL import Image, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent))
from process_art import clean_bw, make_pin, SRC_DIR, PREV_DIR, DL_DIR, PIN_DIR, A4_SIZE, LETTER_SIZE
from ingest_top100_mandalas import make_1bit_pdf

ART = Path(r"C:\Users\Melvin\.gemini\antigravity\brain\5634e353-10af-4005-a754-38e53c998638")

HERO_COL = {
    "slug": "superheroes",
    "name": "Superheroes",
    "short_name": "Superheroes",
    "tint": "aqua",
    "description": "Original caped kid heroes, cosmic flyers, and fearless guardians drawn with bold, action-packed outlines for imaginative coloring.",
    "seo_title": "Free Superhero Coloring Pages – Printable PDFs | Doodle",
    "seo_description": "Download original free superhero coloring pages for kids and fans in 300 DPI A4 and US Letter PDF formats from Doodle."
}

ITEMS = [
    {
        "file": "hero_sky_flyer_1796816529785.jpg",
        "slug": "sky-flyer-kid-hero",
        "title": "Sky Flyer Kid Hero",
        "difficulty": "simple",
        "desc": "A cheerful young superhero wearing a domino mask, star emblem, and flowing cape soaring high above fluffy clouds and a city skyline.",
        "seo_title": "Free Sky Flyer Superhero Coloring Page – Printable PDF | Doodle",
        "seo_desc": "Print a free sky flyer kid superhero coloring page flying above clouds and city buildings in A4 and US Letter PDF formats.",
        "alt": "Black-and-white printable coloring page of a smiling kid superhero with a star cape flying above clouds and a city skyline",
        "tags": ["superhero", "kid hero", "cape", "flying", "city", "kids"],
        "related": ["thunderbolt-runner", "cosmic-astro-hero", "starlight-guardian"],
    },
    {
        "file": "hero_starlight_1796816533318.jpg",
        "slug": "starlight-guardian",
        "title": "Starlight Guardian",
        "difficulty": "classic",
        "desc": "A brave guardian hero with a flowing cape, starry headband, and star-crested shield standing on a hilltop beneath twinkling stars and clouds.",
        "seo_title": "Free Starlight Guardian Superhero Coloring Page – Printable PDF | Doodle",
        "seo_desc": "Download a free superheroine guardian coloring page with cape and shield in 300 DPI A4 and US Letter PDF formats.",
        "alt": "Black-and-white printable coloring page of a superheroine with a flowing cape and round star shield on a starry hilltop",
        "tags": ["superhero", "guardian", "shield", "cape", "stars", "heroine"],
        "related": ["sky-flyer-kid-hero", "cosmic-astro-hero", "thunderbolt-runner"],
    },
    {
        "file": "hero_thunderbolt_jpg_1796816535174.jpg",
        "slug": "thunderbolt-runner",
        "title": "Thunderbolt Runner",
        "difficulty": "simple",
        "desc": "A fast-moving young hero wearing winged sneakers, a mask, and a lightning-bolt suit sprinting forward with crisp comic speed lines.",
        "seo_title": "Free Thunderbolt Runner Superhero Coloring Page – Printable PDF | Doodle",
        "seo_desc": "Print a free lightning-bolt superhero runner coloring page with winged sneakers in A4 and US Letter PDF formats.",
        "alt": "Black-and-white printable coloring page of a running kid superhero with winged sneakers and a lightning bolt emblem",
        "tags": ["superhero", "runner", "lightning", "sneakers", "kids", "action"],
        "related": ["sky-flyer-kid-hero", "cosmic-astro-hero", "starlight-guardian"],
    },
    {
        "file": "hero_cosmic_1796816527389.jpg",
        "slug": "cosmic-astro-hero",
        "title": "Cosmic Astro Hero",
        "difficulty": "classic",
        "desc": "A friendly space-faring superhero in a rounded helmet and flowing cape waving among a ringed planet, smiling crescent moon, and shooting stars.",
        "seo_title": "Free Cosmic Astro Superhero Coloring Page – Printable PDF | Doodle",
        "seo_desc": "Download a free space superhero coloring page with planets, moon, and shooting stars in A4 and US Letter PDF formats.",
        "alt": "Black-and-white printable coloring page of a cosmic superhero in a space helmet and cape floating near a ringed planet and moon",
        "tags": ["superhero", "space", "astronaut", "planet", "moon", "kids"],
        "related": ["sky-flyer-kid-hero", "starlight-guardian", "thunderbolt-runner"],
    },
    {
        "file": "hero_forest_shield_1796816600019.jpg",
        "slug": "forest-shield-hero",
        "title": "Forest Shield Hero",
        "difficulty": "classic",
        "desc": "A young nature-guardian superhero wearing a leaf-shaped mask and cape, holding a round oak-leaf shield beside woodland trees, ferns, mushrooms, and a friendly squirrel.",
        "seo_title": "Free Forest Shield Superhero Coloring Page – Printable PDF | Doodle",
        "seo_desc": "Download a free woodland forest guardian superhero coloring page with oak-leaf shield in A4 and US Letter PDF formats.",
        "alt": "Black-and-white printable coloring page of a forest superhero with a leaf mask, cape, and oak-leaf shield beside woodland trees and a squirrel",
        "tags": ["superhero", "forest", "shield", "nature", "squirrel", "kids"],
        "related": ["starlight-guardian", "sky-flyer-kid-hero", "cute-fox"],
    },
]


def main():
    cat_path = Path(r"D:\doodle\data\catalog.json")
    cat = json.loads(cat_path.read_text(encoding="utf-8"))

    if not any(c["slug"] == "superheroes" for c in cat["collections"]):
        cat["collections"].append(HERO_COL)

    existing = {p["slug"] for p in cat["pages"]}
    for it in ITEMS:
        bw = clean_bw(ART / it["file"])
        hi = ImageOps.contain(bw, (2100, 2800), Image.Resampling.LANCZOS)
        hi.save(SRC_DIR / f"{it['slug']}-coloring-page.png", "PNG", dpi=(300, 300), optimize=True)
        prev = ImageOps.contain(bw.convert("RGB"), (720, 960), Image.Resampling.LANCZOS)
        prev.save(PREV_DIR / f"{it['slug']}-coloring-page.webp", "WEBP", quality=86, method=6)
        make_1bit_pdf(bw, A4_SIZE, it["title"], DL_DIR / f"{it['slug']}-coloring-page-a4.pdf")
        make_1bit_pdf(bw, LETTER_SIZE, it["title"], DL_DIR / f"{it['slug']}-coloring-page-us-letter.pdf")
        make_pin(bw, it["title"], "Superheroes", PIN_DIR / f"{it['slug']}-pin.png")

        if it["slug"] not in existing:
            cat["pages"].append({
                "slug": it["slug"],
                "title": it["title"],
                "collection": "superheroes",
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
