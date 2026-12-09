# Content Guide: How to Add a New Coloring Page

You do not need to edit 40+ HTML files manually to add a new coloring page. Follow these 4 steps:

## Step 1: Prepare Your Illustration
Save a clean black-and-white line drawing (solid black outlines on a pure white background, no grey shading or text) anywhere on your computer, e.g. `my-new-frog.png`.

## Step 2: Generate the Print PDFs, WebP Preview, and Pinterest Pin
Open PowerShell in `D:\doodle` and run Python with `process_art.py`:

```powershell
python -c "from pathlib import Path; from scripts.process_art import process_one; process_one(Path(r'C:\path\to\my-new-frog.png'), 'happy-frog', 'Happy Frog', 'Cute Animals')"
```

This automatically creates:
- `assets/images/source/happy-frog-coloring-page.png`
- `assets/images/previews/happy-frog-coloring-page.webp`
- `assets/downloads/happy-frog-coloring-page-a4.pdf`
- `assets/downloads/happy-frog-coloring-page-us-letter.pdf`
- `assets/images/pinterest/happy-frog-pin.png`

## Step 3: Add the Entry to `data/catalog.json`
Open `data/catalog.json` and add a new object inside `"pages": [ ... ]`:

```json
{
  "slug": "happy-frog",
  "title": "Happy Frog",
  "collection": "animals",
  "difficulty": "simple",
  "featured": false,
  "recent": true,
  "popular": false,
  "date": "2026-12-15",
  "description": "A cheerful frog sitting on a lily pad with two water droplets.",
  "seo_title": "Free Happy Frog Coloring Page – Printable PDF | Doodle",
  "seo_description": "Download a free happy frog coloring page in printable A4 and US Letter PDF formats from Doodle.",
  "alt": "Black-and-white printable coloring page of a happy frog on a lily pad",
  "tags": ["frog", "pond", "animals", "kids"],
  "related": ["baby-rabbit", "cute-fox", "baby-elephant"]
}
```

## Step 4: Rebuild the Static Site
Run:

```powershell
python scripts\build.py
```

This updates the homepage, `/coloring-pages/`, the collection page, creates `/coloring-pages/animals/happy-frog/index.html`, and updates `sitemap.xml`.
