"""
Generate bespoke SVG black-and-white coloring illustrations for the 18 remaining
subjects (Mandala & Patterns, Nature, Cozy Worlds, Fantasy Worlds, Seasonal),
and render them to crisp high-res PNGs via headless Microsoft Edge, then run
process_art.py across all 30 coloring pages.
"""
import math
import glob
import os
import subprocess
from pathlib import Path
from PIL import Image
from process_art import process_one

ROOT = Path(__file__).resolve().parent.parent
ART_DIR = Path(r"C:\Users\Melvin\.gemini\antigravity\brain\5634e353-10af-4005-a754-38e53c998638")
RAW_SVG_DIR = ROOT / "assets" / "images" / "_svg_tmp"
RAW_PNG_DIR = ROOT / "assets" / "images" / "_raw_tmp"
RAW_SVG_DIR.mkdir(parents=True, exist_ok=True)
RAW_PNG_DIR.mkdir(parents=True, exist_ok=True)

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"


def svg_wrap(inner: str) -> str:
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 1200" width="900" height="1200">'
        '<rect width="900" height="1200" fill="#FFFFFF"/>'
        f'<g stroke="#000000" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" fill="#FFFFFF">{inner}</g>'
        '</svg>'
    )


def polar(cx, cy, r, deg):
    rad = math.radians(deg)
    return cx + r * math.cos(rad), cy + r * math.sin(rad)


def make_floral_mandala() -> str:
    cx, cy = 450, 600
    parts = [f'<circle cx="{cx}" cy="{cy}" r="360"/>', f'<circle cx="{cx}" cy="{cy}" r="340"/>']
    # Outer 16-petal lotus ring
    for i in range(16):
        a = i * 22.5
        x1, y1 = polar(cx, cy, 240, a - 10)
        x2, y2 = polar(cx, cy, 335, a)
        x3, y3 = polar(cx, cy, 240, a + 10)
        parts.append(f'<path d="M{x1:.1f},{y1:.1f} Q{x2:.1f},{y2:.1f} {x3:.1f},{y3:.1f} Z"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="245"/>')
    # Mid 12-petal scalloped ring
    for i in range(12):
        a = i * 30
        x1, y1 = polar(cx, cy, 145, a - 14)
        x2, y2 = polar(cx, cy, 240, a)
        x3, y3 = polar(cx, cy, 145, a + 14)
        parts.append(f'<path d="M{x1:.1f},{y1:.1f} C{x2:.1f},{y2:.1f} {x2:.1f},{y2:.1f} {x3:.1f},{y3:.1f} Z"/>')
        dx, dy = polar(cx, cy, 195, a)
        parts.append(f'<circle cx="{dx:.1f}" cy="{dy:.1f}" r="14"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="145"/>')
    # Inner 8-petal flower
    for i in range(8):
        a = i * 45
        x1, y1 = polar(cx, cy, 52, a - 18)
        x2, y2 = polar(cx, cy, 140, a)
        x3, y3 = polar(cx, cy, 52, a + 18)
        parts.append(f'<path d="M{x1:.1f},{y1:.1f} Q{x2:.1f},{y2:.1f} {x3:.1f},{y3:.1f} Z"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="52"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="24"/>')
    return svg_wrap("".join(parts))


def make_geometric_mandala() -> str:
    cx, cy = 450, 600
    parts = [f'<circle cx="{cx}" cy="{cy}" r="365"/>', f'<circle cx="{cx}" cy="{cy}" r="345"/>']
    for r in (320, 250, 175, 105):
        pts1 = [polar(cx, cy, r, i * 45) for i in range(8)]
        pts2 = [polar(cx, cy, r, i * 45 + 22.5) for i in range(8)]
        parts.append('<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts1) + '"/>')
        parts.append('<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts2) + '"/>')
    for i in range(16):
        a = i * 22.5
        x1, y1 = polar(cx, cy, 105, a)
        x2, y2 = polar(cx, cy, 345, a)
        parts.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"/>')
    for i in range(8):
        dx, dy = polar(cx, cy, 285, i * 45 + 22.5)
        parts.append(f'<circle cx="{dx:.1f}" cy="{dy:.1f}" r="18"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="65"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="30"/>')
    return svg_wrap("".join(parts))


def make_nature_pattern() -> str:
    parts = ['<rect x="95" y="130" width="710" height="940" rx="28"/>']
    for row in range(4):
        for col in range(3):
            x = 215 + col * 235
            y = 260 + row * 225
            parts.append(f'<circle cx="{x}" cy="{y}" r="88"/>')
            for i in range(6):
                a = i * 60
                lx, ly = polar(x, y, 56, a)
                parts.append(f'<ellipse cx="{lx:.1f}" cy="{ly:.1f}" rx="28" ry="16" transform="rotate({a} {lx:.1f} {ly:.1f})"/>')
            parts.append(f'<circle cx="{x}" cy="{y}" r="22"/>')
            # Corner berries
            if col < 2 and row < 3:
                bx, by = x + 117, y + 112
                parts.append(f'<circle cx="{bx}" cy="{by}" r="16"/>')
                parts.append(f'<circle cx="{bx-20}" cy="{by+12}" r="11"/>')
                parts.append(f'<circle cx="{bx+20}" cy="{by+12}" r="11"/>')
    return svg_wrap("".join(parts))


def make_abstract_symmetry() -> str:
    cx, cy = 450, 600
    parts = ['<rect x="95" y="130" width="710" height="940" rx="36"/>']
    for k in range(1, 8):
        r = k * 46
        parts.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{r}" ry="{int(r*1.25)}"/>')
    for i in range(12):
        a = i * 30
        x1, y1 = polar(cx, cy, 40, a)
        x2, y2 = polar(cx, cy, 210, a + 28)
        x3, y3 = polar(cx, cy, 340, a)
        parts.append(f'<path d="M{x1:.1f},{y1:.1f} Q{x2:.1f},{y2:.1f} {x3:.1f},{y3:.1f}" fill="none"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="38"/>')
    return svg_wrap("".join(parts))


def make_botanical_leaves() -> str:
    parts = []
    # Monstera leaf (top left)
    parts.append('<path d="M180,430 C130,280 210,160 320,175 C420,190 430,330 350,430 C290,460 220,460 180,430 Z"/>')
    parts.append('<line x1="265" y1="500" x2="295" y2="200"/>')
    # Fern frond (top right)
    parts.append('<path d="M620,520 Q610,320 670,150" fill="none"/>')
    for i in range(7):
        y = 460 - i * 44
        w = 85 - i * 8
        parts.append(f'<ellipse cx="{625 - w/2:.0f}" cy="{y}" rx="{w/2:.0f}" ry="14" transform="rotate(-18 {625 - w/2:.0f} {y})"/>')
        parts.append(f'<ellipse cx="{640 + w/2:.0f}" cy="{y-12}" rx="{w/2:.0f}" ry="14" transform="rotate(18 {640 + w/2:.0f} {y-12})"/>')
    # Ginkgo leaf (bottom left)
    parts.append('<path d="M270,960 L270,830 C150,790 120,640 200,590 C240,565 265,630 270,660 C275,630 300,565 340,590 C420,640 390,790 270,830"/>')
    # Eucalyptus stem (bottom right)
    parts.append('<path d="M620,1010 Q600,820 635,620" fill="none"/>')
    for i in range(6):
        y = 950 - i * 55
        parts.append(f'<circle cx="575" cy="{y}" r="32"/>')
        parts.append(f'<circle cx="665" cy="{y-22}" r="30"/>')
    return svg_wrap("".join(parts))


def make_butterfly_garden() -> str:
    parts = ['<path d="M90,960 Q450,910 810,960" fill="none"/>']
    # 3 Coneflowers
    for fx, fy, h in [(230, 680, 270), (450, 620, 320), (670, 700, 250)]:
        parts.append(f'<path d="M{fx},{fy+30} Q{fx-12},{fy+h/2} {fx},{fy+h}" fill="none"/>')
        parts.append(f'<ellipse cx="{fx-35}" cy="{fy+130}" rx="34" ry="15" transform="rotate(-25 {fx-35} {fy+130})"/>')
        parts.append(f'<ellipse cx="{fx+35}" cy="{fy+160}" rx="34" ry="15" transform="rotate(25 {fx+35} {fy+160})"/>')
        for i in range(10):
            a = i * 36
            px, py = polar(fx, fy, 52, a)
            parts.append(f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="28" ry="13" transform="rotate({a} {px:.1f} {py:.1f})"/>')
        parts.append(f'<circle cx="{fx}" cy="{fy}" r="28"/>')
    # 3 Butterflies
    for bx, by, s in [(260, 320, 1.0), (610, 290, 1.1), (450, 440, 0.85)]:
        parts.append(f'<g transform="translate({bx},{by}) scale({s})">')
        parts.append('<path d="M-8,-15 C-95,-95 -125,5 -12,15 Z"/>')
        parts.append('<path d="M8,-15 C95,-95 125,5 12,15 Z"/>')
        parts.append('<path d="M-8,12 C-85,20 -75,90 -8,45 Z"/>')
        parts.append('<path d="M8,12 C85,20 75,90 8,45 Z"/>')
        parts.append('<circle cx="-55" cy="-22" r="14"/><circle cx="55" cy="-22" r="14"/>')
        parts.append('<ellipse cx="0" cy="12" rx="9" ry="38"/>')
        parts.append('<path d="M-4,-24 Q-20,-52 -32,-48" fill="none"/><path d="M4,-24 Q20,-52 32,-48" fill="none"/>')
        parts.append('</g>')
    return svg_wrap("".join(parts))


def make_rainy_day_window() -> str:
    parts = [
        # Window frame
        '<rect x="130" y="130" width="640" height="620" rx="18"/>',
        '<rect x="165" y="165" width="570" height="550" rx="8"/>',
        '<line x1="450" y1="165" x2="450" y2="715"/>',
        '<line x1="165" y1="440" x2="735" y2="440"/>',
        # Raindrops outside
        *[f'<path d="M{x},{y} Q{x-12},{y+24} {x},{y+32} Q{x+12},{y+24} {x},{y} Z"/>'
          for x, y in [(240, 220), (330, 300), (540, 210), (650, 320), (260, 520), (580, 540), (370, 610)]],
        # Window sill
        '<rect x="95" y="750" width="710" height="45" rx="8"/>',
        # Cushions & seat
        '<rect x="120" y="795" width="660" height="190" rx="22"/>',
        '<rect x="155" y="710" width="130" height="105" rx="22" transform="rotate(-8 220 760)"/>',
        # Teacup on sill
        '<path d="M560,670 L640,670 C640,730 560,730 560,670 Z"/>',
        '<path d="M640,680 C668,680 668,712 640,712" fill="none"/>',
        '<path d="M585,650 Q575,630 590,612" fill="none"/><path d="M615,650 Q625,630 610,612" fill="none"/>',
        # Potted plant on sill
        '<polygon points="290,670 360,670 348,750 302,750"/>',
        '<ellipse cx="300" cy="630" rx="22" ry="42" transform="rotate(-24 300 630)"/>',
        '<ellipse cx="350" cy="630" rx="22" ry="42" transform="rotate(24 350 630)"/>',
        '<ellipse cx="325" cy="610" rx="18" ry="48"/>',
    ]
    return svg_wrap("".join(parts))


def make_little_tea_shop() -> str:
    parts = [
        '<rect x="130" y="210" width="640" height="780" rx="12"/>',
        '<rect x="105" y="170" width="690" height="60" rx="12"/>',
        # Awning scallops
        *[f'<path d="M{130+i*80},330 L{130+i*80},420 Q{170+i*80},455 {210+i*80},420 L{210+i*80},330 Z"/>' for i in range(8)],
        '<rect x="130" y="280" width="640" height="55"/>',
        # Display window & door
        '<rect x="175" y="485" width="335" height="310" rx="12"/>',
        '<rect x="555" y="485" width="165" height="465" rx="12"/>',
        '<rect x="580" y="515" width="115" height="210" rx="8"/>',
        '<circle cx="578" cy="760" r="10"/>',
        # Teapot in window
        '<ellipse cx="340" cy="695" rx="68" ry="52"/>',
        '<path d="M275,695 C235,680 235,645 268,650" fill="none"/>',
        '<path d="M408,675 C445,675 445,720 408,720" fill="none"/>',
        '<circle cx="340" cy="635" r="14"/>',
        # Potted plant beside door
        '<polygon points="730,850 810,850 795,990 745,990"/>',
        '<circle cx="770" cy="805" r="46"/>',
        '<line x1="90" y1="990" x2="810" y2="990"/>',
    ]
    return svg_wrap("".join(parts))


def make_cozy_bedroom() -> str:
    parts = [
        # Window
        '<rect x="500" y="180" width="240" height="280" rx="10"/>',
        '<line x1="620" y1="180" x2="620" y2="460"/>',
        '<line x1="500" y1="320" x2="740" y2="320"/>',
        # Framed botanical picture
        '<rect x="170" y="220" width="190" height="220" rx="6"/>',
        '<ellipse cx="265" cy="330" rx="34" ry="56"/>',
        # Bed headboard & frame
        '<rect x="130" y="500" width="430" height="190" rx="18"/>',
        '<rect x="160" y="545" width="175" height="80" rx="18"/>',
        '<rect x="355" y="545" width="175" height="80" rx="18"/>',
        '<rect x="115" y="640" width="460" height="240" rx="14"/>',
        # Quilt patchwork grid
        '<line x1="115" y1="740" x2="575" y2="740"/>',
        '<line x1="270" y1="640" x2="270" y2="880"/>',
        '<line x1="420" y1="640" x2="420" y2="880"/>',
        # Nightstand & lamp
        '<rect x="610" y="670" width="150" height="210" rx="8"/>',
        '<polygon points="645,530 725,530 745,605 625,605"/>',
        '<rect x="673" y="605" width="24" height="65"/>',
        # Braided rug
        '<ellipse cx="450" cy="980" rx="290" ry="58"/>',
        '<ellipse cx="450" cy="980" rx="220" ry="38"/>',
    ]
    return svg_wrap("".join(parts))


def make_cottage_interior() -> str:
    parts = [
        # Open shelves with jars
        '<rect x="130" y="240" width="640" height="26" rx="4"/>',
        '<rect x="180" y="150" width="75" height="90" rx="10"/>',
        '<rect x="285" y="165" width="70" height="75" rx="10"/>',
        '<rect x="520" y="145" width="85" height="95" rx="10"/>',
        '<circle cx="675" cy="195" r="44"/>',
        # Hanging pots
        '<line x1="150" y1="360" x2="750" y2="360"/>',
        '<path d="M240,360 L240,420"/>',
        '<circle cx="240" cy="465" r="45"/>',
        '<path d="M410,360 L410,430"/>',
        '<circle cx="410" cy="470" r="38"/>',
        # Wooden table & wildflower vase
        '<rect x="115" y="720" width="670" height="42" rx="8"/>',
        '<rect x="175" y="762" width="42" height="240"/>',
        '<rect x="683" y="762" width="42" height="240"/>',
        '<path d="M405,605 L495,605 L515,720 L385,720 Z"/>',
        '<circle cx="420" cy="545" r="32"/>',
        '<circle cx="480" cy="540" r="30"/>',
        '<circle cx="450" cy="500" r="34"/>',
        # Teacup
        '<path d="M240,655 L320,655 C320,715 240,715 240,655 Z"/>',
        '<path d="M320,665 C345,665 345,698 320,698" fill="none"/>',
    ]
    return svg_wrap("".join(parts))


def make_magical_forest() -> str:
    parts = [
        # Twisting trees
        '<path d="M120,1030 C160,720 155,440 120,150 L235,150 C210,440 220,720 275,1030 Z"/>',
        '<path d="M625,1030 C670,720 675,440 650,150 L770,150 C740,440 740,720 790,1030 Z"/>',
        # Canopy arches
        '<path d="M220,250 Q450,360 660,250" fill="none"/>',
        # Hanging lantern
        '<line x1="450" y1="305" x2="450" y2="395"/>',
        '<polygon points="415,395 485,395 500,490 400,490"/>',
        '<circle cx="450" cy="445" r="20"/>',
        # Winding path
        '<path d="M380,1030 C350,860 490,770 430,610 L485,610 C550,770 430,860 510,1030 Z"/>',
        # Giant mushrooms
        '<rect x="275" y="830" width="40" height="120" rx="10"/>',
        '<path d="M210,835 C210,745 380,745 380,835 Z"/>',
        '<circle cx="265" cy="790" r="14"/><circle cx="320" cy="805" r="10"/>',
        '<rect x="595" y="860" width="35" height="95" rx="8"/>',
        '<path d="M540,865 C540,790 685,790 685,865 Z"/>',
        '<circle cx="595" cy="825" r="12"/><circle cx="640" cy="835" r="9"/>',
    ]
    return svg_wrap("".join(parts))


def make_fairy_cottage() -> str:
    parts = [
        '<path d="M110,980 Q450,930 790,980" fill="none"/>',
        # Cottage body
        '<path d="M250,960 L270,560 L630,560 L650,960 Z"/>',
        # Giant mushroom cap roof
        '<path d="M130,570 C130,240 770,240 770,570 Q450,620 130,570 Z"/>',
        '<circle cx="310" cy="400" r="42"/><circle cx="520" cy="360" r="52"/><circle cx="630" cy="470" r="32"/>',
        '<circle cx="240" cy="495" r="24"/>',
        # Round wooden door
        '<circle cx="450" cy="800" r="105"/>',
        '<line x1="415" y1="705" x2="415" y2="895"/>',
        '<line x1="485" y1="705" x2="485" y2="895"/>',
        '<circle cx="515" cy="800" r="12"/>',
        # Chimneys & windows
        '<rect x="560" y="250" width="60" height="110" rx="8"/>',
        '<circle cx="320" cy="680" r="40"/><circle cx="580" cy="680" r="40"/>',
    ]
    return svg_wrap("".join(parts))


def make_enchanted_castle() -> str:
    parts = [
        '<path d="M100,980 Q450,860 800,980" fill="none"/>',
        # Side towers
        '<rect x="170" y="470" width="120" height="440"/>',
        '<polygon points="150,470 230,270 310,470"/>',
        '<rect x="610" y="470" width="120" height="440"/>',
        '<polygon points="590,470 670,270 750,470"/>',
        # Center keep
        '<rect x="290" y="380" width="320" height="530"/>',
        '<rect x="380" y="230" width="140" height="150"/>',
        '<polygon points="360,230 450,110 540,230"/>',
        # Pennant flags
        '<line x1="450" y1="110" x2="450" y2="65"/><polygon points="450,65 510,82 450,98"/>',
        # Arched gate
        '<path d="M385,910 L385,730 C385,660 515,660 515,730 L515,910 Z"/>',
        # Clouds
        '<path d="M120,210 C120,175 170,170 190,185 C215,155 270,165 275,210 Z"/>',
        '<path d="M620,180 C620,145 670,140 690,155 C715,125 770,135 775,180 Z"/>',
    ]
    return svg_wrap("".join(parts))


def make_fantasy_garden() -> str:
    parts = [
        # Archway gate
        '<path d="M240,980 L240,420 C240,210 660,210 660,420 L660,980" fill="none" stroke-width="14"/>',
        '<path d="M295,980 L295,435 C295,275 605,275 605,435 L605,980"/>',
        '<line x1="450" y1="315" x2="450" y2="980"/>',
        # Giant bellflowers
        '<path d="M170,980 Q150,740 205,600" fill="none"/>',
        '<path d="M205,600 C150,620 140,700 205,710 C270,700 260,620 205,600 Z"/>',
        '<path d="M730,980 Q750,740 695,600" fill="none"/>',
        '<path d="M695,600 C640,620 630,700 695,710 C760,700 750,620 695,600 Z"/>',
        # Moon & stars
        '<path d="M470,160 A45,45 0 1,0 515,205 A35,35 0 1,1 470,160 Z"/>',
    ]
    return svg_wrap("".join(parts))


def make_spring_garden() -> str:
    parts = [
        '<path d="M100,980 Q450,940 800,980" fill="none"/>',
        # Watering can
        '<rect x="440" y="690" width="210" height="190" rx="16"/>',
        '<path d="M650,720 C725,720 725,840 650,840" fill="none"/>',
        '<polygon points="440,810 315,690 345,665 440,765"/>',
        '<ellipse cx="320" cy="672" rx="18" ry="34" transform="rotate(-40 320 672)"/>',
        # Tulips
        *[f'<path d="M{x},960 L{x},640" fill="none"/><path d="M{x-42},640 C{x-42},540 {x-10},530 {x},570 C{x+10},530 {x+42},540 {x+42},640 Z"/>'
          for x in (200, 310)],
        # Birdhouse
        '<rect x="530" y="340" width="170" height="190"/>',
        '<polygon points="500,340 615,220 730,340"/>',
        '<circle cx="615" cy="425" r="36"/>',
        '<line x1="615" y1="530" x2="615" y2="690"/>',
    ]
    return svg_wrap("".join(parts))


def make_summer_vacation() -> str:
    parts = [
        # Sun
        '<circle cx="710" cy="215" r="68"/>',
        *[f'<line x1="{710+90*math.cos(math.radians(a)):.1f}" y1="{215+90*math.sin(math.radians(a)):.1f}" x2="{710+125*math.cos(math.radians(a)):.1f}" y2="{215+125*math.sin(math.radians(a)):.1f}"/>'
          for a in range(0, 360, 30)],
        # Beach umbrella
        '<line x1="360" y1="360" x2="310" y2="880" stroke-width="10"/>',
        '<path d="M135,450 C180,260 560,260 585,450 Q470,415 360,450 Q250,415 135,450 Z"/>',
        '<path d="M270,435 Q360,295 360,305" fill="none"/>',
        '<path d="M450,435 Q360,295 360,305" fill="none"/>',
        # Ocean waves
        '<path d="M100,880 Q220,835 340,880 T580,880 T800,880" fill="none"/>',
        '<path d="M100,945 Q220,900 340,945 T580,945 T800,945" fill="none"/>',
        # Scallop seashell
        '<path d="M620,830 C565,730 755,730 700,830 Z"/>',
        '<rect x="640" y="830" width="40" height="22" rx="6"/>',
    ]
    return svg_wrap("".join(parts))


def make_autumn_leaves() -> str:
    parts = [
        # Large Maple leaf (top)
        '<path d="M450,620 L450,510 L350,540 L370,460 L230,430 L280,360 L220,290 L330,290 L350,180 L415,240 L450,140 L485,240 L550,180 L570,290 L680,290 L620,360 L670,430 L530,460 L550,540 L450,510"/>',
        '<line x1="450" y1="510" x2="450" y2="210"/>',
        # Pumpkin (bottom left)
        '<ellipse cx="290" cy="860" rx="140" ry="115"/>',
        '<ellipse cx="290" cy="860" rx="80" ry="115"/>',
        '<ellipse cx="290" cy="860" rx="35" ry="115"/>',
        '<path d="M275,745 Q290,695 320,700 L315,745 Z"/>',
        # Acorn (bottom right)
        '<path d="M565,805 C565,935 715,935 715,805 Z"/>',
        '<path d="M545,805 C545,735 735,735 735,805 Z"/>',
        '<rect x="625" y="705" width="30" height="40" rx="8"/>',
    ]
    return svg_wrap("".join(parts))


def make_winter_wonderland() -> str:
    parts = [
        '<path d="M100,980 Q450,940 800,980" fill="none"/>',
        # Pine trees
        '<polygon points="150,780 240,560 330,780"/>',
        '<polygon points="170,630 240,450 310,630"/>',
        '<rect x="220" y="780" width="40" height="175"/>',
        # Snowman
        '<circle cx="560" cy="840" r="115"/>',
        '<circle cx="560" cy="660" r="82"/>',
        '<circle cx="560" cy="525" r="58"/>',
        # Top hat
        '<rect x="495" y="465" width="130" height="22" rx="6"/>',
        '<rect x="520" y="385" width="80" height="80"/>',
        # Scarf & carrot nose
        '<rect x="505" y="575" width="110" height="28" rx="8"/>',
        '<polygon points="560,522 615,534 560,542"/>',
        '<circle cx="540" cy="508" r="7" fill="#000000"/>',
        '<circle cx="578" cy="508" r="7" fill="#000000"/>',
        # Snowflakes
        *[f'<g transform="translate({sx},{sy})"><line x1="-22" y1="0" x2="22" y2="0"/><line x1="0" y1="-22" x2="0" y2="22"/><line x1="-16" y1="-16" x2="16" y2="16"/><line x1="-16" y1="16" x2="16" y2="-16"/></g>'
          for sx, sy in [(210, 230), (410, 200), (700, 260), (740, 480)]],
    ]
    return svg_wrap("".join(parts))


VECTOR_GENERATORS = {
    "botanical-leaves": ("Botanical Leaves", "Nature & Flowers", make_botanical_leaves),
    "butterfly-garden": ("Butterfly Garden", "Nature & Flowers", make_butterfly_garden),
    "rainy-day-window": ("Rainy Day Window", "Cozy Worlds", make_rainy_day_window),
    "little-tea-shop": ("Little Tea Shop", "Cozy Worlds", make_little_tea_shop),
    "cozy-bedroom": ("Cozy Bedroom", "Cozy Worlds", make_cozy_bedroom),
    "cottage-interior": ("Cottage Interior", "Cozy Worlds", make_cottage_interior),
    "floral-mandala": ("Floral Mandala", "Mandala & Patterns", make_floral_mandala),
    "geometric-mandala": ("Geometric Mandala", "Mandala & Patterns", make_geometric_mandala),
    "nature-pattern": ("Nature Pattern", "Mandala & Patterns", make_nature_pattern),
    "abstract-symmetry": ("Abstract Symmetry", "Mandala & Patterns", make_abstract_symmetry),
    "magical-forest": ("Magical Forest", "Fantasy Worlds", make_magical_forest),
    "fairy-cottage": ("Fairy Cottage", "Fantasy Worlds", make_fairy_cottage),
    "enchanted-castle": ("Enchanted Castle", "Fantasy Worlds", make_enchanted_castle),
    "fantasy-garden": ("Fantasy Garden", "Fantasy Worlds", make_fantasy_garden),
    "spring-garden": ("Spring Garden", "Seasonal Coloring", make_spring_garden),
    "summer-vacation": ("Summer Vacation", "Seasonal Coloring", make_summer_vacation),
    "autumn-leaves": ("Autumn Leaves", "Seasonal Coloring", make_autumn_leaves),
    "winter-wonderland": ("Winter Wonderland", "Seasonal Coloring", make_winter_wonderland),
}

AI_ART_MAP = {
    "cute-fox": ("cute_fox_sample", "Cute Fox", "Cute Animals"),
    "baby-rabbit": ("baby_rabbit", "Baby Rabbit", "Cute Animals"),
    "sleeping-cat": ("sleeping_cat", "Sleeping Cat", "Cute Animals"),
    "happy-puppy": ("happy_puppy", "Happy Puppy", "Cute Animals"),
    "little-hedgehog": ("little_hedgehog", "Little Hedgehog", "Cute Animals"),
    "woodland-bear": ("woodland_bear", "Woodland Bear", "Cute Animals"),
    "baby-elephant": ("baby_elephant", "Baby Elephant", "Cute Animals"),
    "friendly-owl": ("friendly_owl", "Friendly Owl", "Cute Animals"),
    "wildflower-garden": ("wildflower_garden_sample", "Wildflower Garden", "Nature & Flowers"),
    "flower-bouquet": ("flower_bouquet", "Flower Bouquet", "Nature & Flowers"),
    "garden-cottage": ("garden_cottage", "Garden Cottage", "Nature & Flowers"),
    "cozy-reading-corner": ("cozy_reading_corner_sample", "Cozy Reading Corner", "Cozy Worlds"),
}


def render_svg_via_edge(svg_path: Path, png_path: Path):
    html_path = svg_path.with_suffix(".html")
    html_path.write_text(
        f'<!doctype html><html><body style="margin:0;background:#fff;"><img src="{svg_path.name}" style="width:900px;height:1200px;display:block;"></body></html>',
        encoding="utf-8",
    )
    ud = Path(os.environ["TEMP"]) / "edge-svg-render"
    url = "file:///" + str(html_path).replace("\\", "/")
    subprocess.run(
        [
            EDGE,
            "--headless=new",
            "--disable-gpu",
            f"--user-data-dir={ud}",
            "--window-size=900,1200",
            "--force-device-scale-factor=2",
            f"--screenshot={png_path}",
            url,
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def main():
    # 1. Process 12 AI-generated illustrations
    for slug, (prefix, title, col) in AI_ART_MAP.items():
        matches = glob.glob(str(ART_DIR / f"{prefix}*.jpg"))
        if not matches:
            raise FileNotFoundError(f"Missing AI art for {slug} ({prefix})")
        process_one(Path(matches[0]), slug, title, col)

    # 2. Generate and process 18 vector illustrations
    for slug, (title, col, fn) in VECTOR_GENERATORS.items():
        svg_path = RAW_SVG_DIR / f"{slug}.svg"
        png_path = RAW_PNG_DIR / f"{slug}.png"
        svg_path.write_text(fn(), encoding="utf-8")
        render_svg_via_edge(svg_path, png_path)
        process_one(png_path, slug, title, col)

    print("ALL 30 COLORING PAGES PROCESSED!")


if __name__ == "__main__":
    main()
