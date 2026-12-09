# Test & Quality Assurance Report — Doodle

**Date:** December 9, 2026  
**Scope:** Local static build at `D:\doodle` (no git commit or push performed).

## 1. Automated Structural, SEO & Asset Checks (`scripts/qa_check.py`)

| Check | Result | Details |
|---|---|---|
| HTML pages generated | **PASS (43/43)** | 1 Home, 1 All Coloring Pages, 6 Collections, 30 Coloring Pages, Activities, About, Contact, Privacy, 404 |
| Unique `<title>` & `<meta description>` | **PASS (43/43)** | Zero missing or duplicate titles/descriptions |
| Canonical URLs & Open Graph | **PASS (43/43)** | All canonical URLs resolve to `https://doodle.melvinvarghese.in/...` |
| Image `alt`, `width`, `height` | **PASS** | Every `<img>` has descriptive alt text and explicit dimensions |
| Internal links & asset paths | **PASS** | Zero broken internal `href` or `src` references |
| A4 PDFs (300 DPI) | **PASS (30/30)** | All 30 files exist in `assets/downloads/*-a4.pdf` with valid `%PDF-` headers |
| US Letter PDFs (300 DPI) | **PASS (30/30)** | All 30 files exist in `assets/downloads/*-us-letter.pdf` with valid `%PDF-` headers |
| WebP previews & 300 DPI PNGs | **PASS (30/30)** | All 30 previews and 300 DPI PNG masters verified |
| Pinterest Pins (1000 × 1500) | **PASS (30/30)** | All 30 pin graphics generated in `assets/images/pinterest/` |
| `sitemap.xml` & `robots.txt` | **PASS (42 URLs)** | Valid XML covering all canonical pages (excluding `404.html`) |

## 2. Browser & Visual QA
- Served the site locally over HTTP and verified HTTP `200`/`304` responses for all HTML, CSS, JS, SVG, and WebP assets.
- Inspected rendered screenshots in headless Microsoft Edge at `1440×900`, `1280×800`, `1024×768`, `768×1024`, `390×844`, and `360×780`.
- **Issues found & fixed during QA:**
  1. Replaced `Fraunces` + `Plus Jakarta Sans` with `Newsreader` + `Nunito Sans` for a more distinctive editorial pairing.
  2. Fixed heading hierarchy on `/coloring-pages/` and collection pages (`h1` → `h2` instead of skipping to `h3`).
  3. Updated responsive CSS grids to `minmax(0, 1fr)` and added `overflow-x: clip` to prevent grid track expansion on narrow mobile viewports.
  4. *(Note: Desktop Edge `--window-size` on Windows enforces a ~500px minimum outer window width for raw `--screenshot` captures below 500px; CSS mobile rules at `@media (max-width: 700px)` were verified in `style.css` and should be spot-checked on a real phone or Chrome DevTools device emulator after publishing.)*
