# SEO & Indexing Checklist — Doodle

## On-Page & Technical SEO Implemented
- [x] Unique `<title>` and `<meta name="description">` on every HTML page (42 total pages).
- [x] Self-referencing `<link rel="canonical">` pointing to `https://doodle.melvinvarghese.in/...`.
- [x] Open Graph (`og:title`, `og:description`, `og:image`, `og:url`) and Twitter Card tags on all pages.
- [x] `BreadcrumbList` JSON-LD on `/coloring-pages/`, all 6 collection pages, and all 30 coloring page landing pages.
- [x] `CreativeWork` JSON-LD (`isAccessibleForFree: true`) on all 30 coloring page landing pages.
- [x] Descriptive lowercase filenames (`cute-fox-coloring-page-a4.pdf`, `cute-fox-coloring-page.webp`).
- [x] Descriptive `alt` text and explicit `width` / `height` attributes on every `<img>`.
- [x] Valid `sitemap.xml` listing all 42 canonical URLs.
- [x] Valid `robots.txt` referencing `https://doodle.melvinvarghese.in/sitemap.xml`.

## Post-Launch Search Console Steps (Owner Action)

### 1. Google Search Console
1. Visit [search.google.com/search-console](https://search.google.com/search-console).
2. Add property **Domain**: `doodle.melvinvarghese.in` (or URL prefix `https://doodle.melvinvarghese.in/`).
3. Verify ownership via DNS TXT record (recommended) or HTML file upload.
4. Go to **Sitemaps**, enter `sitemap.xml`, and click **Submit**.

### 2. Bing Webmaster Tools
1. Visit [bing.com/webmasters](https://www.bing.com/webmasters).
2. You can import your verified site directly from Google Search Console in one click.
3. Submit `https://doodle.melvinvarghese.in/sitemap.xml`.

> **Note:** Submitting a sitemap tells Google and Bing where your pages live; indexing happens gradually over days or weeks as crawlers visit the site.
