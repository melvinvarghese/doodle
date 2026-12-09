"""
Ingest the 12 Woodland Animals PDFs from D:\doodle\.dump into the Doodle repo:
- Render each PDF page at 300 DPI via pypdfium2
- Run process_one() to create PNG source, WebP preview, A4 PDF, US Letter PDF, and Pinterest Pin
- Add entries to data/catalog.json (avoiding duplicates)
- Remove processed PDFs from .dump/
"""
import json
from pathlib import Path
import pypdfium2 as pdfium
from process_art import process_one

ROOT = Path(__file__).resolve().parent.parent
DUMP_DIR = ROOT / ".dump"
TMP_DIR = ROOT / "assets" / "images" / "_dump_tmp"
TMP_DIR.mkdir(parents=True, exist_ok=True)

ITEMS = [
    {
        "file": "Woodland-Animals-A4-1.pdf",
        "slug": "sleeping-fox",
        "title": "Sleeping Fox",
        "difficulty": "simple",
        "description": "A curled-up baby fox fast asleep beside two fallen woodland leaves. Thick, open outlines make this an easy first coloring sheet for toddlers and younger children.",
        "seo_title": "Free Sleeping Fox Coloring Page – Printable PDF | Doodle",
        "seo_description": "Download a free sleeping fox coloring page with bold simple outlines in printable A4 and US Letter PDF formats from Doodle.",
        "alt": "Black-and-white printable coloring page of a sleeping fox curled up beside two fallen leaves",
        "tags": ["fox", "sleeping", "woodland", "simple", "toddlers", "kids"],
        "related": ["cute-fox", "fox-crossing-a-stream", "little-starry-owl"],
    },
    {
        "file": "Woodland-Animals-A4-2.pdf",
        "slug": "fox-crossing-a-stream",
        "title": "Fox Crossing a Stream",
        "difficulty": "classic",
        "description": "A curious woodland fox stepping across smooth river stones below a forest waterfall, framed by spotted mushrooms, cattails, and pine trees.",
        "seo_title": "Free Fox Crossing a Stream Coloring Page – Printable PDF | Doodle",
        "seo_description": "Print a free fox crossing a woodland stream coloring page in A4 and US Letter PDF formats. Clean line art for kids and families.",
        "alt": "Black-and-white printable coloring page of a fox stepping across river stones near a waterfall and mushrooms",
        "tags": ["fox", "stream", "waterfall", "mushrooms", "woodland"],
        "related": ["cute-fox", "fox-in-wildflower-meadow", "woodland-bear"],
    },
    {
        "file": "Woodland-Animals-A4-3.pdf",
        "slug": "fox-in-wildflower-meadow",
        "title": "Fox in Wildflower Meadow",
        "difficulty": "detailed",
        "description": "A poised woodland fox seated among tall ferns, lily-of-the-valley bells, and layered meadow blossoms. Rich botanical detail suited for colored pencils.",
        "seo_title": "Free Fox in Wildflower Meadow Coloring Page – Printable PDF | Doodle",
        "seo_description": "Download a free detailed fox in a wildflower meadow coloring page in 300 DPI A4 and US Letter PDF formats.",
        "alt": "Black-and-white printable coloring page of a detailed fox surrounded by ferns, lily-of-the-valley, and wildflowers",
        "tags": ["fox", "wildflowers", "ferns", "botanical", "detailed", "adult"],
        "related": ["fox-crossing-a-stream", "rabbit-in-flower-garden", "wildflower-garden"],
    },
    {
        "file": "Woodland-Animals-A4-4.pdf",
        "slug": "bunny-with-carrot",
        "title": "Bunny with Carrot",
        "difficulty": "simple",
        "description": "A cheerful little rabbit hugging a giant carrot beneath a smiling sky of fluffy clouds and sunshine. Bold lines keep coloring fun and frustration-free.",
        "seo_title": "Free Bunny with Carrot Coloring Page – Printable PDF | Doodle",
        "seo_description": "Print a free bunny with a giant carrot coloring page in A4 and US Letter PDF. Easy bold outlines for young kids.",
        "alt": "Black-and-white printable coloring page of a happy bunny holding a big carrot under the sun and clouds",
        "tags": ["bunny", "rabbit", "carrot", "simple", "kids"],
        "related": ["baby-rabbit", "rabbits-berry-market", "sleeping-fox"],
    },
    {
        "file": "Woodland-Animals-A4-5.pdf",
        "slug": "rabbits-berry-market",
        "title": "Rabbit's Berry Market",
        "difficulty": "classic",
        "description": "A friendly rabbit wearing an apron behind a striped woodland market stand overflowing with woven baskets of strawberries, apples, and wild berries.",
        "seo_title": "Free Rabbit's Berry Market Coloring Page – Printable PDF | Doodle",
        "seo_description": "Download a free rabbit berry market stall coloring page in printable A4 and US Letter PDF formats from Doodle.",
        "alt": "Black-and-white printable coloring page of a rabbit at a market stand with baskets of berries and fruit",
        "tags": ["rabbit", "market", "berries", "cozy", "storybook"],
        "related": ["bunny-with-carrot", "rabbit-in-flower-garden", "little-tea-shop"],
    },
    {
        "file": "Woodland-Animals-A4-6.pdf",
        "slug": "rabbit-in-flower-garden",
        "title": "Rabbit in Flower Garden",
        "difficulty": "detailed",
        "description": "A quiet wild rabbit resting inside a lush meadow of daisies, poppies, foxgloves, and clover while a butterfly drifts overhead.",
        "seo_title": "Free Rabbit in Flower Garden Coloring Page – Printable PDF | Doodle",
        "seo_description": "Print a free detailed rabbit in a flower garden coloring page in 300 DPI A4 and US Letter PDF formats.",
        "alt": "Black-and-white printable coloring page of a rabbit among daisies, poppies, clover, and a butterfly",
        "tags": ["rabbit", "flowers", "meadow", "butterfly", "detailed"],
        "related": ["fox-in-wildflower-meadow", "wildflower-garden", "baby-rabbit"],
    },
    {
        "file": "Woodland-Animals-A4-7.pdf",
        "slug": "little-starry-owl",
        "title": "Little Starry Owl",
        "difficulty": "simple",
        "description": "A wide-eyed baby owl perched on a leafy twig beneath a crescent moon and three bright stars. Clean, chunky shapes designed for early colorists.",
        "seo_title": "Free Little Starry Owl Coloring Page – Printable PDF | Doodle",
        "seo_description": "Download a free little starry owl coloring page with bold outlines in printable A4 and US Letter PDF formats.",
        "alt": "Black-and-white printable coloring page of a cute baby owl on a branch under a crescent moon and stars",
        "tags": ["owl", "moon", "stars", "night", "simple", "kids"],
        "related": ["friendly-owl", "owl-reading-in-a-tree-hollow", "sleeping-fox"],
    },
    {
        "file": "Woodland-Animals-A4-8.pdf",
        "slug": "owl-reading-in-a-tree-hollow",
        "title": "Owl Reading in a Tree Hollow",
        "difficulty": "classic",
        "description": "A spectacled owl tucked into a cozy tree hollow reading a book on a stitched cushion, complete with a hanging lantern, bookshelves, and a steaming heart mug.",
        "seo_title": "Free Owl Reading in a Tree Hollow Coloring Page – Printable PDF | Doodle",
        "seo_description": "Print a free cozy owl reading in a tree hollow coloring page in A4 and US Letter PDF formats from Doodle.",
        "alt": "Black-and-white printable coloring page of an owl reading a book on a cushion inside a cozy tree hollow",
        "tags": ["owl", "reading", "books", "tree hollow", "cozy"],
        "related": ["little-starry-owl", "woodland-owl-and-oak-leaves", "cozy-reading-corner"],
    },
    {
        "file": "Woodland-Animals-A4-9.pdf",
        "slug": "woodland-owl-and-oak-leaves",
        "title": "Woodland Owl & Oak Leaves",
        "difficulty": "detailed",
        "description": "A finely feathered woodland owl perched on an ancient oak branch surrounded by clusters of textured oak leaves and acorns.",
        "seo_title": "Free Woodland Owl & Oak Leaves Coloring Page – Printable PDF | Doodle",
        "seo_description": "Download a free detailed woodland owl and oak leaves coloring page in 300 DPI A4 and US Letter PDF formats.",
        "alt": "Black-and-white printable coloring page of a detailed owl perched among oak leaves and acorns",
        "tags": ["owl", "oak", "acorns", "autumn", "detailed", "adult"],
        "related": ["owl-reading-in-a-tree-hollow", "friendly-owl", "autumn-leaves"],
    },
    {
        "file": "Woodland-Animals-A4-10.pdf",
        "slug": "hedgehog-with-apple",
        "title": "Hedgehog with Apple",
        "difficulty": "simple",
        "description": "A happy little hedgehog sitting on the grass holding a round apple under a sunny sky. Simple, friendly lines built for crayons and washable markers.",
        "seo_title": "Free Hedgehog with Apple Coloring Page – Printable PDF | Doodle",
        "seo_description": "Print a free hedgehog with an apple coloring page in A4 and US Letter PDF formats. Bold simple lines for kids.",
        "alt": "Black-and-white printable coloring page of a smiling hedgehog holding an apple under sun and clouds",
        "tags": ["hedgehog", "apple", "simple", "kids", "woodland"],
        "related": ["little-hedgehog", "hedgehog-camping", "bunny-with-carrot"],
    },
    {
        "file": "Woodland-Animals-A4-11.pdf",
        "slug": "hedgehog-camping",
        "title": "Hedgehog Camping",
        "difficulty": "classic",
        "description": "A tiny hedgehog peeking out of a leaf-pitched tent beside a warm campfire, glowing lantern, and giant spotted woodland mushrooms.",
        "seo_title": "Free Hedgehog Camping Coloring Page – Printable PDF | Doodle",
        "seo_description": "Download a free hedgehog camping under mushrooms coloring page in printable A4 and US Letter PDF formats.",
        "alt": "Black-and-white printable coloring page of a hedgehog inside a tiny tent with campfire, lantern, and giant mushrooms",
        "tags": ["hedgehog", "camping", "mushrooms", "campfire", "woodland"],
        "related": ["hedgehog-with-apple", "hedgehog-in-mushroom-forest", "little-hedgehog"],
    },
    {
        "file": "Woodland-Animals-A4-12.pdf",
        "slug": "hedgehog-in-mushroom-forest",
        "title": "Hedgehog in Mushroom Forest",
        "difficulty": "detailed",
        "description": "A curious hedgehog foraging beneath towering bracket fungi, spotted toadstools, curling ferns, and mossy forest foliage.",
        "seo_title": "Free Hedgehog in Mushroom Forest Coloring Page – Printable PDF | Doodle",
        "seo_description": "Print a free detailed hedgehog in a mushroom forest coloring page in 300 DPI A4 and US Letter PDF formats.",
        "alt": "Black-and-white printable coloring page of a detailed hedgehog among mushrooms, bracket fungi, and ferns",
        "tags": ["hedgehog", "mushrooms", "forest", "ferns", "detailed"],
        "related": ["hedgehog-camping", "fox-in-wildflower-meadow", "magical-forest"],
    },
]


def main():
    catalog_path = ROOT / "data" / "catalog.json"
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    existing_slugs = {p["slug"] for p in catalog["pages"]}

    for item in ITEMS:
        pdf_path = DUMP_DIR / item["file"]
        if not pdf_path.exists():
            print(f"Skipping missing {item['file']}")
            continue

        doc = pdfium.PdfDocument(str(pdf_path))
        raw_png = TMP_DIR / f"{item['slug']}.png"
        doc[0].render(scale=300 / 72).to_pil().save(raw_png)
        doc.close()

        process_one(raw_png, item["slug"], item["title"], "Cute Animals")

        if item["slug"] not in existing_slugs:
            catalog["pages"].append({
                "slug": item["slug"],
                "title": item["title"],
                "collection": "animals",
                "difficulty": item["difficulty"],
                "featured": False,
                "recent": True,
                "popular": False,
                "date": "2026-12-09",
                "description": item["description"],
                "seo_title": item["seo_title"],
                "seo_description": item["seo_description"],
                "alt": item["alt"],
                "tags": item["tags"],
                "related": item["related"],
            })
            existing_slugs.add(item["slug"])

        pdf_path.unlink()
        print(f"Ingested and removed {item['file']} -> {item['slug']}")

    catalog_path.write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for f in TMP_DIR.glob("*"):
        f.unlink()
    TMP_DIR.rmdir()
    print(f"Done! Total pages in catalog: {len(catalog['pages'])}")


if __name__ == "__main__":
    main()
