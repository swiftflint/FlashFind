"""Draws the logo: python tools/logo.py writes docs/img/logo.svg, logo.png, download.svg and app/assets/flashfind.ico."""
import os
from PIL import Image, ImageDraw
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
YELLOW, INK = "#FFD43B", "#171B26"
BOLT = [(122, 66), (80, 122), (107, 122), (98, 160), (143, 102), (115, 102)]

def big(points, cx, cy, k): return [((x - 111) * k + cx, (y - 113) * k + cy) for x, y in points]

def draw(size):
    n = 8 if size < 128 else 4
    s = size * n / 256
    im = Image.new("RGBA", (size * n, size * n)); d = ImageDraw.Draw(im)
    at = lambda *v: tuple(x * s for x in v)
    d.rounded_rectangle(at(0, 0, 256, 256), 60 * s, YELLOW)
    if size <= 32:
        # A lens is mud at this size; the bolt alone still reads.
        d.polygon([at(*p) for p in big(BOLT, 128, 128, 1.85)], INK)
    else:
        d.ellipse(at(36, 38, 186, 188), INK); d.ellipse(at(55, 57, 167, 169), YELLOW)
        d.line(at(166, 168, 208, 210), INK, round(28 * s))
        for x, y in ((166, 168), (208, 210)): d.ellipse(at(x - 14, y - 14, x + 14, y + 14), INK)
        d.polygon([at(*p) for p in BOLT], INK)
    return im.resize((size, size), Image.LANCZOS)

img = os.path.join(ROOT, "docs", "img"); os.makedirs(img, exist_ok=True)
pts = " ".join(f"{x},{y}" for x, y in BOLT)
open(os.path.join(img, "logo.svg"), "w", newline="\n").write(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" role="img" aria-label="FlashFind">
<rect width="256" height="256" rx="60" fill="{YELLOW}"/>
<circle cx="111" cy="113" r="65.500" fill="none" stroke="{INK}" stroke-width="19"/>
<path d="M166 168 208 210" stroke="{INK}" stroke-width="28" stroke-linecap="round"/>
<polygon points="{pts}" fill="{INK}"/>
</svg>
''')
open(os.path.join(img, "download.svg"), "w", newline="\n").write(f'''<svg xmlns="http://www.w3.org/2000/svg" width="300" height="60" viewBox="0 0 300 60" role="img" aria-label="Download for Windows">
<rect width="300" height="60" rx="16" fill="{YELLOW}"/>
<path d="M36 17v18m-8-7 8 8 8-8M26 43h20" fill="none" stroke="{INK}" stroke-width="3.500" stroke-linecap="round" stroke-linejoin="round"/>
<text x="64" y="38" fill="{INK}" font-family="Segoe UI,Helvetica,Arial,sans-serif" font-size="21" font-weight="600">Download for Windows</text>
</svg>
''')
draw(512).save(os.path.join(img, "logo.png"))
sizes = (16, 20, 24, 32, 48, 64, 256)
pics = [draw(n) for n in sizes]
pics[-1].save(os.path.join(ROOT, "app", "assets", "flashfind.ico"), sizes=[(n, n) for n in sizes], append_images=pics[:-1])
