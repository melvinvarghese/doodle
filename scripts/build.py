"""
Static site generator for Doodle (https://doodle.melvinvarghese.in).
Reads data/catalog.json and generates:
- /index.html
- /404.html
- /about/index.html
- /contact/index.html
- /privacy/index.html
- /activities/index.html
- /coloring-pages/index.html
- /coloring-pages/<collection>/index.html (6 collections)
- /coloring-pages/<collection>/<slug>/index.html (30 individual landing pages)
- /sitemap.xml
"""
from __future__ import annotations
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "data" / "catalog.json").read_text(encoding="utf-8"))
SITE = DATA["site"]
COLLECTIONS = {c["slug"]: c for c in DATA["collections"]}
PAGES = DATA["pages"]
PAGES_BY_SLUG = {p["slug"]: p for p in PAGES}
DOMAIN = SITE["domain"].rstrip("/")


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def render_head(title: str, description: str, canonical_path: str, og_image: str, json_ld: list[dict] | None = None) -> str:
    canonical = f"{DOMAIN}{canonical_path}"
    og_img_url = f"{DOMAIN}{og_image}"
    ld_blocks = ""
    if json_ld:
        for block in json_ld:
            ld_blocks += f'\n  <script type="application/ld+json">{json.dumps(block, ensure_ascii=False)}</script>'
    ga4_block = ""
    if SITE.get("ga4_id"):
        gid = esc(SITE["ga4_id"])
        ga4_block = f"""
  <script async src="https://www.googletagmanager.com/gtag/js?id={gid}"></script>
  <script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','{gid}',{{anonymize_ip:true}});</script>"""

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}">
  <link rel="canonical" href="{esc(canonical)}">
  <meta name="theme-color" content="#FAF7F2">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Doodle">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(description)}">
  <meta property="og:url" content="{esc(canonical)}">
  <meta property="og:image" content="{esc(og_img_url)}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(title)}">
  <meta name="twitter:description" content="{esc(description)}">
  <meta name="twitter:image" content="{esc(og_img_url)}">
  <link rel="icon" href="/assets/icons/favicon.svg" type="image/svg+xml">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,500;0,6..72,600;1,6..72,400&family=Nunito+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="/assets/css/style.css">{ld_blocks}{ga4_block}
</head>"""


def render_header(active: str = "") -> str:
    def current(key: str) -> str:
        return ' aria-current="page"' if active == key else ""

    return f"""<body>
  <a class="skip-link" href="#main">Skip to main content</a>
  <header class="site-header">
    <div class="wrap header-inner">
      <a class="brand" href="/" aria-label="Doodle home">
        <svg width="30" height="30" viewBox="0 0 32 32" fill="none" aria-hidden="true">
          <rect x="2" y="2" width="28" height="28" rx="8" fill="#D7EFE3" stroke="#1B332B" stroke-width="2"/>
          <path d="M9.5 21.5C10.5 14 16.5 9.5 22.5 10.5C21.5 16.5 17 21.5 9.5 21.5Z" fill="#F2D3D8" stroke="#1B332B" stroke-width="1.8" stroke-linejoin="round"/>
          <path d="M9.5 21.5L17.5 13.5" stroke="#1B332B" stroke-width="1.8" stroke-linecap="round"/>
        </svg>
        doodle
      </a>
      <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="primary-nav" data-nav-toggle>Menu</button>
      <nav id="primary-nav" aria-label="Primary">
        <ul class="nav-links" data-nav-list>
          <li><a href="/coloring-pages/"{current('all')}>Coloring Pages</a></li>
          <li><a href="/coloring-pages/animals/"{current('animals')}>Animals</a></li>
          <li><a href="/coloring-pages/cozy-world/"{current('cozy-world')}>Cozy Worlds</a></li>
          <li><a href="/activities/"{current('activities')}>Activities</a></li>
          <li><a href="/about/"{current('about')}>About</a></li>
          <li><a href="/coloring-pages/" class="nav-cta">Browse All 30</a></li>
        </ul>
      </nav>
    </div>
  </header>"""


def render_footer() -> str:
    col_links = "\n          ".join(
        f'<li><a href="/coloring-pages/{c["slug"]}/">{esc(c["name"])}</a></li>'
        for c in DATA["collections"]
    )
    return f"""  <footer class="site-footer">
    <div class="wrap">
      <div class="footer-grid">
        <div>
          <strong style="font-family:var(--font-display);font-size:1.35rem;color:var(--ink);">doodle</strong>
          <p style="max-width:36ch;margin-top:0.5rem;">Free printable coloring pages in 300 DPI A4 and US Letter PDF formats. {esc(SITE['tagline'])}</p>
        </div>
        <div>
          <strong style="color:var(--ink);">Collections</strong>
          <ul class="footer-links">
            {col_links}
          </ul>
        </div>
        <div>
          <strong style="color:var(--ink);">Explore &amp; Info</strong>
          <ul class="footer-links">
            <li><a href="/coloring-pages/">All Coloring Pages</a></li>
            <li><a href="/activities/">Creative Activities</a></li>
            <li><a href="/about/">About Doodle</a></li>
            <li><a href="/contact/">Contact</a></li>
            <li><a href="/privacy/">Privacy Policy</a></li>
          </ul>
        </div>
      </div>
      <div class="footer-bottom">
        <span>&copy; 2026 Doodle. Free for personal, family, and classroom printing.</span>
        <span>doodle.melvinvarghese.in</span>
      </div>
    </div>
  </footer>
  <script src="/assets/js/app.js" defer></script>
</body>
</html>"""


def sheet_card(page: dict, include_filter_attrs: bool = False, heading_tag: str = "h3") -> str:
    col = COLLECTIONS[page["collection"]]
    url = f"/coloring-pages/{page['collection']}/{page['slug']}/"
    prev = f"/assets/images/previews/{page['slug']}-coloring-page.webp"
    a4 = f"/assets/downloads/{page['slug']}-coloring-page-a4.pdf"
    attrs = ""
    if include_filter_attrs:
        search_blob = f"{page['title']} {col['name']} {page['difficulty']} {' '.join(page.get('tags', []))}"
        attrs = f' data-sheet-card data-collection="{esc(page["collection"])}" data-difficulty="{esc(page["difficulty"])}" data-search="{esc(search_blob)}"'
    return f"""<article class="sheet-card"{attrs}>
  <a class="sheet-thumb" href="{url}" aria-label="View {esc(page['title'])} coloring page">
    <img src="{prev}" alt="{esc(page['alt'])}" width="720" height="960" loading="lazy" decoding="async">
  </a>
  <p class="sheet-meta">{esc(col['name'])} &middot; {esc(page['difficulty'].title())}</p>
  <{heading_tag} class="sheet-title"><a href="{url}">{esc(page['title'])}</a></{heading_tag}>
  <div class="sheet-actions">
    <a class="btn-dl-sm" href="{a4}" download data-track-download data-track-file="{esc(page['slug'])}-a4.pdf" data-track-size="A4" data-track-collection="{esc(col['name'])}">Download PDF</a>
    <a class="btn-view-sm" href="{url}">A4 / Letter</a>
  </div>
</article>"""


def write_page(rel_path: str, content: str):
    target = ROOT / rel_path.lstrip("/")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")


def build_home():
    hero_page = PAGES_BY_SLUG["cute-fox"]
    spotlight = PAGES_BY_SLUG["cozy-reading-corner"]
    side_pages = [PAGES_BY_SLUG["cute-fox"], PAGES_BY_SLUG["wildflower-garden"]]
    recent_pages = [p for p in PAGES if p.get("recent")][:4]
    popular_pages = [p for p in PAGES if p.get("popular")][:4]

    col_cards = "\n".join(
        f"""<a href="/coloring-pages/{c['slug']}/" class="collection-item tint-{c['tint']}">
  <span class="collection-name">{esc(c['name'])}</span>
  <span class="collection-count">{sum(1 for p in PAGES if p['collection'] == c['slug'])} pages</span>
</a>"""
        for c in DATA["collections"]
    )

    side_html = "\n".join(
        f"""<a href="/coloring-pages/{p['collection']}/{p['slug']}/" class="mini-row">
  <img src="/assets/images/previews/{p['slug']}-coloring-page.webp" alt="{esc(p['alt'])}" width="720" height="960" loading="lazy" decoding="async">
  <div>
    <div style="font-size:0.82rem;color:var(--ink-muted);">{esc(COLLECTIONS[p['collection']]['name'])}</div>
    <div style="font-family:var(--font-display);font-size:1.2rem;font-weight:600;">{esc(p['title'])}</div>
    <div style="font-size:0.88rem;color:var(--sea-green);font-weight:600;">A4 &amp; US Letter PDF</div>
  </div>
</a>"""
        for p in side_pages
    )

    schema = [{
        "@context": "https://schema.org",
        "@type": "WebSite",
        "name": "Doodle",
        "url": DOMAIN + "/",
        "description": "Free printable coloring pages in A4 and US Letter PDF formats."
    }]

    body = f"""{render_head("Doodle — Free Printable Coloring Pages (A4 & US Letter PDF)", "Download 30 original, free printable coloring pages in 300 DPI A4 and US Letter PDF formats. Animals, nature, cozy worlds, mandalas, fantasy, and seasonal sheets.", "/", "/assets/images/previews/cute-fox-coloring-page.webp", schema)}
{render_header("home")}
  <main id="main">
    <section class="wrap hero" aria-labelledby="hero-title">
      <div>
        <h1 id="hero-title">{esc(SITE['tagline'])}</h1>
        <p class="hero-lead">Free, thoughtfully drawn black-and-white coloring pages for kids, parents, classrooms, and quiet evenings. Preview any sheet and download crisp A4 or US Letter PDFs with zero sign-up.</p>
        <div class="hero-actions">
          <a href="/coloring-pages/" class="btn-primary">Browse All 30 Coloring Pages</a>
          <a href="#collections" class="btn-secondary">Explore 6 Collections</a>
        </div>
        <div class="hero-facts">
          <span>30 original illustrations</span>
          <span>300 DPI A4 &amp; US Letter PDFs</span>
          <span>100% free, no login</span>
        </div>
      </div>
      <div class="hero-stage">
        <div class="hero-backdrop" aria-hidden="true"></div>
        <a href="/coloring-pages/{hero_page['collection']}/{hero_page['slug']}/" class="print-sheet" aria-label="View Cute Fox coloring page">
          <img src="/assets/images/previews/{hero_page['slug']}-coloring-page.webp" alt="{esc(hero_page['alt'])}" width="720" height="960">
          <div class="print-caption">
            <span>{esc(hero_page['title'])}</span>
            <span>A4 &middot; Letter</span>
          </div>
        </a>
      </div>
    </section>

    <section id="collections" class="wrap section" aria-labelledby="collections-title">
      <div class="section-head">
        <h2 id="collections-title">Explore Collections</h2>
        <a href="/coloring-pages/" class="section-link">View all 30 pages</a>
      </div>
      <div class="collections-list">
        {col_cards}
      </div>
    </section>

    <section class="wrap section" aria-labelledby="featured-title">
      <div class="section-head">
        <h2 id="featured-title">Featured Coloring Pages</h2>
        <a href="/coloring-pages/cozy-world/" class="section-link">Explore Cozy Worlds</a>
      </div>
      <div class="featured-grid">
        <article class="featured-spotlight">
          <img src="/assets/images/previews/{spotlight['slug']}-coloring-page.webp" alt="{esc(spotlight['alt'])}" width="720" height="960" loading="lazy" decoding="async">
          <div>
            <p style="font-size:0.86rem;color:var(--sea-green);font-weight:600;margin:0 0 0.4rem;">{esc(COLLECTIONS[spotlight['collection']]['name'])}</p>
            <h3 style="font-size:1.65rem;margin-bottom:0.6rem;">{esc(spotlight['title'])}</h3>
            <p style="color:var(--ink-muted);margin:0 0 1.25rem;">{esc(spotlight['description'])}</p>
            <a href="/coloring-pages/{spotlight['collection']}/{spotlight['slug']}/" class="btn-primary">Get Free PDF</a>
          </div>
        </article>
        <div class="featured-side">
          {side_html}
        </div>
      </div>
    </section>

    <section class="wrap section" aria-labelledby="recent-title">
      <div class="section-head">
        <h2 id="recent-title">Recently Added Printables</h2>
        <a href="/coloring-pages/" class="section-link">See full archive</a>
      </div>
      <div class="sheet-grid">
        {"".join(sheet_card(p) for p in recent_pages)}
      </div>
    </section>

    <section class="wrap section" aria-labelledby="popular-title">
      <div class="section-head">
        <h2 id="popular-title">Popular Coloring Pages</h2>
        <a href="/activities/" class="section-link">Coloring tips &amp; activities</a>
      </div>
      <div class="sheet-grid">
        {"".join(sheet_card(p) for p in popular_pages)}
      </div>
    </section>

    <section class="wrap section" style="border-top:0;padding-top:0;" aria-labelledby="about-home-title">
      <div class="about-band">
        <div>
          <h2 id="about-home-title">Made for paper, pencils, and unhurried afternoons.</h2>
          <p style="margin:0;color:var(--ink-muted);">Doodle is an independent printable coloring studio. Every illustration is formatted for both A4 and US Letter printers at 300 DPI so families, teachers, and solo colorists anywhere in the world can print cleanly at home.</p>
        </div>
        <div style="justify-self:start;">
          <a href="/about/" class="btn-secondary">About Doodle</a>
        </div>
      </div>
    </section>
  </main>
{render_footer()}"""
    write_page("index.html", body)


def build_all_pages_index():
    col_options = "\n            ".join(
        f'<option value="{c["slug"]}">{esc(c["name"])}</option>' for c in DATA["collections"]
    )
    cards = "\n        ".join(sheet_card(p, include_filter_attrs=True, heading_tag="h2") for p in PAGES)
    schema = [{
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{DOMAIN}/"},
            {"@type": "ListItem", "position": 2, "name": "Coloring Pages", "item": f"{DOMAIN}/coloring-pages/"}
        ]
    }]
    body = f"""{render_head("All Free Printable Coloring Pages (30 PDFs) | Doodle", "Browse all 30 free printable coloring pages across animals, nature, cozy worlds, mandalas, fantasy, and seasonal themes. Instant A4 and US Letter PDF downloads.", "/coloring-pages/", "/assets/images/previews/wildflower-garden-coloring-page.webp", schema)}
{render_header("all")}
  <main id="main" class="wrap">
    <nav class="breadcrumb" aria-label="Breadcrumb">
      <ol>
        <li><a href="/">Home</a></li>
        <li aria-current="page">Coloring Pages</li>
      </ol>
    </nav>
    <div class="collection-header">
      <h1>All Free Coloring Pages</h1>
      <p>Search by subject, filter by collection or detail level, and download any sheet in A4 or US Letter PDF.</p>
    </div>
    <div class="filters-bar">
      <label class="filter-field">Search pages
        <input id="filter-search" type="search" placeholder="Try fox, flower, tea, or mandala" autocomplete="off">
      </label>
      <label class="filter-field">Collection
        <select id="filter-collection">
          <option value="">All 6 collections</option>
          {col_options}
        </select>
      </label>
      <label class="filter-field">Detail level
        <select id="filter-difficulty">
          <option value="">All levels</option>
          <option value="simple">Simple</option>
          <option value="classic">Classic</option>
          <option value="detailed">Detailed</option>
        </select>
      </label>
    </div>
    <p id="filter-status" class="filter-status" role="status">Showing {len(PAGES)} of {len(PAGES)} free printable coloring pages.</p>
    <div class="sheet-grid" data-filter-grid style="margin-bottom:3.5rem;">
      {cards}
    </div>
  </main>
{render_footer()}"""
    write_page("coloring-pages/index.html", body)


def build_collections():
    for col in DATA["collections"]:
        col_pages = [p for p in PAGES if p["collection"] == col["slug"]]
        cards = "\n      ".join(sheet_card(p, heading_tag="h2") for p in col_pages)
        first_prev = f"/assets/images/previews/{col_pages[0]['slug']}-coloring-page.webp"
        path = f"/coloring-pages/{col['slug']}/"
        schema = [{
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{DOMAIN}/"},
                {"@type": "ListItem", "position": 2, "name": "Coloring Pages", "item": f"{DOMAIN}/coloring-pages/"},
                {"@type": "ListItem", "position": 3, "name": col["name"], "item": f"{DOMAIN}{path}"}
            ]
        }]
        other_cols = "\n        ".join(
            f'<a href="/coloring-pages/{c["slug"]}/" class="collection-item tint-{c["tint"]}"><span class="collection-name">{esc(c["name"])}</span><span class="collection-count">{sum(1 for p in PAGES if p["collection"] == c["slug"])} pages</span></a>'
            for c in DATA["collections"] if c["slug"] != col["slug"]
        )
        body = f"""{render_head(col["seo_title"], col["seo_description"], path, first_prev, schema)}
{render_header(col["slug"])}
  <main id="main" class="wrap">
    <nav class="breadcrumb" aria-label="Breadcrumb">
      <ol>
        <li><a href="/">Home</a></li>
        <li><a href="/coloring-pages/">Coloring Pages</a></li>
        <li aria-current="page">{esc(col['name'])}</li>
      </ol>
    </nav>
    <div class="collection-header">
      <h1>{esc(col['name'])} Coloring Pages</h1>
      <p>{esc(col['description'])}</p>
    </div>
    <div class="sheet-grid" style="margin-bottom:3.5rem;">
      {cards}
    </div>
    <section class="section" aria-labelledby="more-col-title">
      <div class="section-head">
        <h2 id="more-col-title">More Collections</h2>
        <a href="/coloring-pages/" class="section-link">View all 30</a>
      </div>
      <div class="collections-list" style="grid-template-columns:repeat(auto-fit,minmax(160px,1fr));">
        {other_cols}
      </div>
    </section>
  </main>
{render_footer()}"""
        write_page(f"coloring-pages/{col['slug']}/index.html", body)


def build_individual_pages():
    for page in PAGES:
        col = COLLECTIONS[page["collection"]]
        path = f"/coloring-pages/{page['collection']}/{page['slug']}/"
        prev = f"/assets/images/previews/{page['slug']}-coloring-page.webp"
        a4 = f"/assets/downloads/{page['slug']}-coloring-page-a4.pdf"
        letter = f"/assets/downloads/{page['slug']}-coloring-page-us-letter.pdf"

        related_objs = [PAGES_BY_SLUG[r] for r in page.get("related", []) if r in PAGES_BY_SLUG]
        related_html = "\n        ".join(sheet_card(r) for r in related_objs)

        schema = [
            {
                "@context": "https://schema.org",
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{DOMAIN}/"},
                    {"@type": "ListItem", "position": 2, "name": "Coloring Pages", "item": f"{DOMAIN}/coloring-pages/"},
                    {"@type": "ListItem", "position": 3, "name": col["name"], "item": f"{DOMAIN}/coloring-pages/{col['slug']}/"},
                    {"@type": "ListItem", "position": 4, "name": page["title"], "item": f"{DOMAIN}{path}"}
                ]
            },
            {
                "@context": "https://schema.org",
                "@type": "CreativeWork",
                "name": f"{page['title']} Coloring Page",
                "description": page["seo_description"],
                "url": f"{DOMAIN}{path}",
                "image": f"{DOMAIN}{prev}",
                "isAccessibleForFree": True,
                "datePublished": page["date"],
                "inLanguage": "en",
                "publisher": {"@type": "Organization", "name": "Doodle", "url": f"{DOMAIN}/"}
            }
        ]

        body = f"""{render_head(page["seo_title"], page["seo_description"], path, prev, schema)}
{render_header(col["slug"])}
  <main id="main" class="wrap">
    <nav class="breadcrumb" aria-label="Breadcrumb">
      <ol>
        <li><a href="/">Home</a></li>
        <li><a href="/coloring-pages/">Coloring Pages</a></li>
        <li><a href="/coloring-pages/{col['slug']}/">{esc(col['name'])}</a></li>
        <li aria-current="page">{esc(page['title'])}</li>
      </ol>
    </nav>

    <article class="page-hero">
      <div class="preview-frame">
        <img src="{prev}" alt="{esc(page['alt'])}" width="720" height="960">
      </div>
      <div class="detail-info">
        <div class="detail-meta">
          <span class="meta-chip">{esc(col['name'])}</span>
          <span class="meta-chip" style="background:var(--blush);">{esc(page['difficulty'].title())} detail</span>
          <span class="meta-chip" style="background:var(--aquamarine);">300 DPI PDF</span>
        </div>
        <h1>{esc(page['title'])} Coloring Page</h1>
        <p>{esc(page['description'])}</p>

        <div class="download-box">
          <h2>Download Free Printable PDF</h2>
          <div class="download-buttons">
            <a class="btn-primary" href="{a4}" download data-track-download data-track-file="{esc(page['slug'])}-a4.pdf" data-track-size="A4" data-track-collection="{esc(col['name'])}">Download A4 PDF</a>
            <a class="btn-secondary" href="{letter}" download data-track-download data-track-file="{esc(page['slug'])}-us-letter.pdf" data-track-size="US Letter" data-track-collection="{esc(col['name'])}">Download US Letter PDF</a>
          </div>
          <p style="font-size:0.85rem;color:var(--ink-muted);margin:0.85rem 0 0;">Free for personal, family, and classroom printing. No sign-up required.</p>
        </div>

        <div class="print-tips">
          <h3>Printing Tips</h3>
          <ul>
            <li>Choose <strong>A4</strong> (210 &times; 297 mm) in Europe, Asia, or Australia, or <strong>US Letter</strong> (8.5 &times; 11 in) in North America.</li>
            <li>Set your printer scale to <strong>Fit to Page</strong> or <strong>100%</strong> on plain 80&ndash;120 gsm paper.</li>
            <li>For markers or watercolor pencils, try thicker 160 gsm cardstock to prevent bleed-through.</li>
          </ul>
        </div>

        <p style="margin-top:1.5rem;">
          <a href="/coloring-pages/{col['slug']}/" class="section-link">&larr; Back to {esc(col['name'])} collection</a>
        </p>
      </div>
    </article>

    <section class="section" aria-labelledby="related-title">
      <div class="section-head">
        <h2 id="related-title">Related Coloring Pages</h2>
        <a href="/coloring-pages/{col['slug']}/" class="section-link">More in {esc(col['name'])}</a>
      </div>
      <div class="sheet-grid">
        {related_html}
      </div>
    </section>
  </main>
{render_footer()}"""
        write_page(f"coloring-pages/{page['collection']}/{page['slug']}/index.html", body)


def build_static_pages():
    # Activities
    activities_body = f"""{render_head("Creative Coloring Activities & Print Guides | Doodle", "Ideas for using free printable coloring pages at home, in classrooms, and for mindful evening breaks.", "/activities/", "/assets/images/previews/cozy-reading-corner-coloring-page.webp")}
{render_header("activities")}
  <main id="main" class="wrap prose-page">
    <h1>Creative Coloring Activities</h1>
    <p>Printable coloring sheets can do much more than fill a rainy afternoon. Here are simple ways families, teachers, and adults use Doodle sheets.</p>
    <h2>1. Classroom Story Starters</h2>
    <p>Pair an animal sheet like <a href="/coloring-pages/animals/cute-fox/">Cute Fox</a> or <a href="/coloring-pages/fantasy/fairy-cottage/">Fairy Cottage</a> with a short writing prompt: ask students to color the scene first, then write three sentences about what happens next.</p>
    <h2>2. DIY Greeting Cards &amp; Bookmarks</h2>
    <p>Print <a href="/coloring-pages/nature/flower-bouquet/">Flower Bouquet</a> or <a href="/coloring-pages/seasonal/spring-garden/">Spring Garden</a> at 50% scale (two pages per sheet) on sturdy cardstock, fold in half, and color a handmade card.</p>
    <h2>3. Screen-Free Evening Wind-Down</h2>
    <p>Keep a small stack of <a href="/coloring-pages/mandala/floral-mandala/">Floral Mandala</a> and <a href="/coloring-pages/cozy-world/rainy-day-window/">Rainy Day Window</a> sheets near the sofa with a tin of colored pencils for 15 quiet minutes before bed.</p>
  </main>
{render_footer()}"""
    write_page("activities/index.html", activities_body)

    # About
    about_body = f"""{render_head("About Doodle — Free Printable Coloring Studio", "Learn about Doodle, our 300 DPI A4 and US Letter printable coloring pages, and our free creative library.", "/about/", "/assets/images/previews/cute-fox-coloring-page.webp")}
{render_header("about")}
  <main id="main" class="wrap prose-page">
    <h1>About Doodle</h1>
    <p>Doodle is an independent digital coloring studio built around a simple idea: creative paper moments should be easy to find, pleasant to browse, and free to print.</p>
    <h2>Why Both A4 and US Letter?</h2>
    <p>Most printable websites only size their PDFs for one region, causing awkward cropping when printed elsewhere. Every Doodle coloring page ships in both <strong>A4</strong> (210 &times; 297 mm) and <strong>US Letter</strong> (8.5 &times; 11 in) at 300 DPI so your printer gets crisp black lines and balanced margins.</p>
    <h2>How You Can Use Our Pages</h2>
    <p>All 30 coloring pages are free for personal, family, homeschool, and classroom use. You are welcome to print as many copies as you need for your home or students. Please do not resell or redistribute the digital PDFs on other websites.</p>
  </main>
{render_footer()}"""
    write_page("about/index.html", about_body)

    # Contact
    contact_body = f"""{render_head("Contact Doodle", "Get in touch with Doodle for printable coloring page requests, classroom feedback, or permission questions.", "/contact/", "/assets/images/previews/cute-fox-coloring-page.webp")}
{render_header("contact")}
  <main id="main" class="wrap prose-page">
    <h1>Contact Doodle</h1>
    <p>Have a suggestion for a new coloring collection, spotted a printing issue, or want to ask about classroom use?</p>
    <p>You can reach the Doodle studio team at <a href="mailto:hello@doodle.melvinvarghese.in">hello@doodle.melvinvarghese.in</a>.</p>
    <h2>Requesting a New Theme</h2>
    <p>We regularly review reader requests when planning upcoming collections. Tell us the subject, who will be coloring it (kids, classrooms, or adults), and whether you prefer bold simple outlines or detailed scenes.</p>
  </main>
{render_footer()}"""
    write_page("contact/index.html", contact_body)

    # Privacy
    privacy_body = f"""{render_head("Privacy Policy | Doodle", "Read Doodle's straightforward privacy policy covering analytics, cookies, and free PDF downloads.", "/privacy/", "/assets/images/previews/cute-fox-coloring-page.webp")}
{render_header("privacy")}
  <main id="main" class="wrap prose-page">
    <h1>Privacy Policy</h1>
    <p>Last updated: December 2026.</p>
    <p>Doodle does not require user accounts, logins, or email addresses to preview or download any coloring page.</p>
    <h2>Information We Collect</h2>
    <p>When analytics are enabled, Doodle uses privacy-focused aggregate measurement (such as page views and anonymous PDF download counts by paper size) to understand which collections visitors enjoy most. We do not sell personal data or run third-party advertising trackers.</p>
    <h2>External Links</h2>
    <p>Links to external platforms such as Pinterest are governed by those platforms' respective privacy policies.</p>
  </main>
{render_footer()}"""
    write_page("privacy/index.html", privacy_body)

    # 404
    not_found_body = f"""{render_head("Page Not Found | Doodle", "The coloring page you were looking for could not be found. Browse all 30 free printable coloring pages on Doodle.", "/404.html", "/assets/images/previews/cute-fox-coloring-page.webp")}
{render_header("")}
  <main id="main" class="wrap prose-page">
    <h1>This page wandered off the sketchbook.</h1>
    <p>We couldn't find the URL you requested. You can browse all 30 free printable coloring pages or jump into one of our six collections.</p>
    <p><a class="btn-primary" href="/coloring-pages/">Browse All Coloring Pages</a></p>
  </main>
{render_footer()}"""
    write_page("404.html", not_found_body)


def build_sitemap():
    urls = [
        ("/", "2026-12-09", "weekly", "1.0"),
        ("/coloring-pages/", "2026-12-09", "weekly", "0.9"),
        ("/activities/", "2026-12-09", "monthly", "0.7"),
        ("/about/", "2026-12-09", "monthly", "0.6"),
        ("/contact/", "2026-12-09", "monthly", "0.5"),
        ("/privacy/", "2026-12-09", "yearly", "0.4"),
    ]
    for col in DATA["collections"]:
        urls.append((f"/coloring-pages/{col['slug']}/", "2026-12-09", "weekly", "0.85"))
    for p in PAGES:
        urls.append((f"/coloring-pages/{p['collection']}/{p['slug']}/", p["date"], "monthly", "0.8"))

    items = "\n".join(
        f"""  <url>
    <loc>{DOMAIN}{path}</loc>
    <lastmod>{lastmod}</lastmod>
    <changefreq>{freq}</changefreq>
    <priority>{prio}</priority>
  </url>"""
        for path, lastmod, freq, prio in urls
    )
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{items}
</urlset>
"""
    write_page("sitemap.xml", xml)


def main():
    build_home()
    build_all_pages_index()
    build_collections()
    build_individual_pages()
    build_static_pages()
    build_sitemap()
    print(f"Built site: 1 home + 1 all-pages + {len(DATA['collections'])} collections + {len(PAGES)} coloring pages + 5 static pages + sitemap.xml")


if __name__ == "__main__":
    main()
