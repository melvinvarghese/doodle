"""
Process raw coloring page illustrations into:
1. Crisp pure black-and-white 300 DPI PNG source (assets/images/source/<slug>-coloring-page.png)
2. Web-optimised WebP preview (assets/images/previews/<slug>-coloring-page.webp)
3. Print-ready A4 PDF @ 300 DPI (assets/downloads/<slug>-coloring-page-a4.pdf)
4. Print-ready US Letter PDF @ 300 DPI (assets/downloads/<slug>-coloring-page-us-letter.pdf)
5. Pinterest 1000x1500 Pin PNG (assets/images/pinterest/<slug>-pin.png)
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT / "assets" / "images" / "source"
PREV_DIR = ROOT / "assets" / "images" / "previews"
DL_DIR = ROOT / "assets" / "downloads"
PIN_DIR = ROOT / "assets" / "images" / "pinterest"

for d in (SRC_DIR, PREV_DIR, DL_DIR, PIN_DIR):
    d.mkdir(parents=True, exist_ok=True)

# 300 DPI dimensions
A4_SIZE = (2480, 3508)       # 210mm x 297mm @ 300 DPI
LETTER_SIZE = (2550, 3300)   # 8.5in x 11in @ 300 DPI
PIN_SIZE = (1000, 1500)


def load_font(size: int, bold: bool = False):
    candidates = [
        r"C:\Windows\Fonts\georgia.ttf" if not bold else r"C:\Windows\Fonts\georgiab.ttf",
        r"C:\Windows\Fonts\segoeui.ttf" if not bold else r"C:\Windows\Fonts\segoeuib.ttf",
    ]
    for c in candidates:
        if Path(c).exists():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def clean_bw(raw_path: Path, threshold: int = 165) -> Image.Image:
    im = Image.open(raw_path).convert("L")
    # Convert to pure 1-bit black & white, then back to L for smooth resizing
    bw = im.point(lambda x: 0 if x < threshold else 255, "1").convert("L")
    return bw


def make_pdf_page(bw_img: Image.Image, page_size: tuple[int, int], title: str) -> Image.Image:
    canvas = Image.new("RGB", page_size, (255, 255, 255))
    margin_x = int(page_size[0] * 0.08)
    margin_top = int(page_size[1] * 0.07)
    margin_bottom = int(page_size[1] * 0.09)
    avail_w = page_size[0] - 2 * margin_x
    avail_h = page_size[1] - margin_top - margin_bottom

    fitted = ImageOps.contain(bw_img.convert("RGB"), (avail_w, avail_h), Image.Resampling.LANCZOS)
    x = (page_size[0] - fitted.width) // 2
    y = margin_top + (avail_h - fitted.height) // 2
    canvas.paste(fitted, (x, y))

    draw = ImageDraw.Draw(canvas)
    font = load_font(34, bold=False)
    footer = f"{title}  •  doodle.melvinvarghese.in  •  Free for personal & classroom use"
    bbox = draw.textbbox((0, 0), footer, font=font)
    tw = bbox[2] - bbox[0]
    draw.text(((page_size[0] - tw) // 2, page_size[1] - int(page_size[1] * 0.055)), footer, fill=(115, 128, 122), font=font)
    return canvas


def make_pin(bw_img: Image.Image, title: str, collection: str, out_path: Path):
    pin = Image.new("RGB", PIN_SIZE, (250, 247, 242))  # #FAF7F2 warm off-white
    draw = ImageDraw.Draw(pin)

    # Top pastel banner
    draw.rectangle([0, 0, PIN_SIZE[0], 250], fill=(215, 239, 227))  # #D7EFE3 soft mint
    draw.line([(0, 250), (PIN_SIZE[0], 250)], fill=(27, 51, 43), width=3)

    tag_font = load_font(28, bold=True)
    title_font = load_font(54, bold=True)
    sub_font = load_font(28, bold=False)

    tag = f"FREE {collection.upper()} COLORING PAGE"
    tb = draw.textbbox((0, 0), tag, font=tag_font)
    draw.text(((PIN_SIZE[0] - (tb[2] - tb[0])) // 2, 46), tag, fill=(31, 91, 73), font=tag_font)

    tt = title.upper()
    tb2 = draw.textbbox((0, 0), tt, font=title_font)
    draw.text(((PIN_SIZE[0] - (tb2[2] - tb2[0])) // 2, 102), tt, fill=(27, 51, 43), font=title_font)

    sub = "Printable PDF  •  A4 & US Letter"
    sb = draw.textbbox((0, 0), sub, font=sub_font)
    draw.text(((PIN_SIZE[0] - (sb[2] - sb[0])) // 2, 182), sub, fill=(73, 95, 87), font=sub_font)

    # Framed illustration sheet
    sheet_box = [90, 300, 910, 1340]
    draw.rectangle([106, 316, 926, 1356], fill=(242, 211, 216))  # blush shadow
    draw.rectangle(sheet_box, fill=(255, 255, 255), outline=(27, 51, 43), width=3)

    fitted = ImageOps.contain(bw_img.convert("RGB"), (760, 970), Image.Resampling.LANCZOS)
    px = (PIN_SIZE[0] - fitted.width) // 2
    py = 335 + (970 - fitted.height) // 2
    pin.paste(fitted, (px, py))

    # Bottom CTA pill
    draw.rounded_rectangle([240, 1385, 760, 1460], radius=38, fill=(31, 91, 73))
    cta = "doodle.melvinvarghese.in"
    cb = draw.textbbox((0, 0), cta, font=tag_font)
    draw.text(((PIN_SIZE[0] - (cb[2] - cb[0])) // 2, 1406), cta, fill=(255, 255, 255), font=tag_font)

    pin.save(out_path, "PNG", optimize=True)


def process_one(raw_path: Path, slug: str, title: str, collection: str):
    bw = clean_bw(raw_path)

    # 1. High-res PNG source (upscale cleanly to print-ready width 2100px if smaller)
    src_out = SRC_DIR / f"{slug}-coloring-page.png"
    hi_res = ImageOps.contain(bw, (2100, 2800), Image.Resampling.LANCZOS)
    hi_res.save(src_out, "PNG", dpi=(300, 300), optimize=True)

    # 2. WebP preview (720px wide)
    prev_out = PREV_DIR / f"{slug}-coloring-page.webp"
    prev = ImageOps.contain(bw.convert("RGB"), (720, 960), Image.Resampling.LANCZOS)
    prev.save(prev_out, "WEBP", quality=86, method=6)

    # 3. A4 PDF @ 300 DPI
    a4_out = DL_DIR / f"{slug}-coloring-page-a4.pdf"
    make_pdf_page(hi_res, A4_SIZE, title).save(a4_out, "PDF", resolution=300.0)

    # 4. US Letter PDF @ 300 DPI
    letter_out = DL_DIR / f"{slug}-coloring-page-us-letter.pdf"
    make_pdf_page(hi_res, LETTER_SIZE, title).save(letter_out, "PDF", resolution=300.0)

    # 5. Pinterest Pin (1000x1500)
    pin_out = PIN_DIR / f"{slug}-pin.png"
    make_pin(bw, title, collection, pin_out)
    print(f"Processed {slug}: PNG, WebP, A4 PDF, Letter PDF, Pin")
