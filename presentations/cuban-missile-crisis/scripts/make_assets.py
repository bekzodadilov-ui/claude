"""Generate the dossier assets with palette colours only.

usage: python3 make_assets.py <assets_dir>
  paper_texture.png   1920x1080 grain + faint fibres, slightly darker toward the edges
  map_ranges.png      1962-style missile-range map (Natural Earth coastlines via basemap)
  map_watermark.png   faint map of the Caribbean for title / closing backgrounds
  paper_clip.png      metal paper clip (faded gray ink)
  stamp_speckle.png   paper-coloured specks laid over stamps so they look inked, not printed
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(1962)

PAPER = (0xEF, 0xE8, 0xDA)
INK = (0x1C, 0x1B, 0x19)
GRAY = (0x6E, 0x6A, 0x62)
RED = (0xB3, 0x26, 0x1E)
CARD = (0xE6, 0xDD, 0xCB)

# ---------------------------------------------------------------- paper texture
W, H = 1920, 1080
base = np.ones((H, W, 3)) * np.array(PAPER, float)
grain = rng.normal(0, 3.2, (H, W))                                     # fine grain
blotch = np.asarray(Image.fromarray((rng.random((H // 24, W // 24)) * 255).astype(np.uint8))
                    .resize((W, H), Image.BICUBIC), float) / 255 - 0.5  # soft mottling
yy, xx = np.mgrid[0:H, 0:W]
d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
vignette = np.clip(d - 0.55, 0, None) ** 1.6 * 16                       # darker toward edges
shade = grain + blotch * 5 - vignette
tex = np.clip(base + shade[..., None] * np.array([1.0, 0.97, 0.9]), 0, 255).astype(np.uint8)
img = Image.fromarray(tex)
# faint fibres
fib = Image.new("L", (W, H), 0)
fd = ImageDraw.Draw(fib)
for _ in range(260):
    x, y = rng.integers(0, W), rng.integers(0, H)
    ang, ln = rng.uniform(0, np.pi), rng.integers(12, 60)
    fd.line([(x, y), (x + ln * np.cos(ang), y + ln * np.sin(ang))], fill=int(rng.integers(8, 20)), width=1)
fib = fib.filter(ImageFilter.GaussianBlur(0.6))
img = Image.composite(Image.new("RGB", (W, H), GRAY), img, fib)
img.save(OUT / "paper_texture.jpg", quality=88)

# ---------------------------------------------------------------- maps
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from mpl_toolkits.basemap import Basemap  # noqa: E402

for f in (Path.home() / ".fonts").rglob("*.ttf"):
    font_manager.fontManager.addfont(str(f))
MONO = "Courier Prime"
hexc = lambda c: "#%02X%02X%02X" % c  # noqa: E731

SAN_CRISTOBAL = (-83.05, 22.72)   # San Cristobal MRBM sites, Pinar del Rio province
MI_PER_DEG = 69.09                # statute miles per degree of great circle


def ring(m, lon, lat, miles, n=361):
    """Great-circle ring of given radius (statute miles) around lon/lat, in map coords."""
    R = np.radians(miles / MI_PER_DEG)
    la1, lo1 = np.radians(lat), np.radians(lon)
    b = np.linspace(0, 2 * np.pi, n)
    la2 = np.arcsin(np.sin(la1) * np.cos(R) + np.cos(la1) * np.sin(R) * np.cos(b))
    lo2 = lo1 + np.arctan2(np.sin(b) * np.sin(R) * np.cos(la1), np.cos(R) - np.sin(la1) * np.sin(la2))
    return m(np.degrees(lo2), np.degrees(la2))


def draw_map(path, size, extent, rings, alpha, labels):
    fig = plt.figure(figsize=size, dpi=200)
    ax = fig.add_axes([0, 0, 1, 1])
    m = Basemap(projection="merc", llcrnrlon=extent[0], urcrnrlon=extent[1],
                llcrnrlat=extent[2], urcrnrlat=extent[3], resolution="l", ax=ax)
    m.drawcoastlines(linewidth=0.7, color=hexc(INK))
    m.drawcountries(linewidth=0.35, color=hexc(GRAY))
    m.drawstates(linewidth=0.2, color=hexc(GRAY))
    m.drawparallels(np.arange(0, 60, 10), linewidth=0.25, color=hexc(GRAY), dashes=[2, 3], labels=[0] * 4)
    m.drawmeridians(np.arange(-140, -50, 10), linewidth=0.25, color=hexc(GRAY), dashes=[2, 3], labels=[0] * 4)
    for miles, ls in rings:
        x, y = ring(m, *SAN_CRISTOBAL, miles)
        ax.plot(x, y, color=hexc(RED), lw=1.6, ls=ls)
    for text, lon, lat, col, fs in labels:
        x, y = m(lon, lat)
        ax.text(x, y, text, color=hexc(col), fontsize=fs, fontfamily=MONO, fontweight="bold",
                ha="left", va="center")
    if rings:
        x, y = m(-77.04, 38.9)
        ax.plot(x, y, "s", ms=3, mfc=hexc(INK), mec=hexc(INK))
        x, y = m(*SAN_CRISTOBAL)
        ax.plot(x, y, "o", ms=6, mfc=hexc(RED), mec=hexc(RED))
    for a in ax.get_children():
        if hasattr(a, "set_alpha"):
            a.set_alpha(alpha)
    ax.axis("off")
    fig.savefig(path, transparent=True)
    plt.close(fig)
    im = Image.open(path)
    im.crop(im.getchannel("A").getbbox()).save(path)   # drop the empty projection margins


draw_map(OUT / "map_ranges.png", (8.0, 4.9), (-128, -58, 6, 52),
         [(1100, "-"), (2500, (0, (5, 3)))], 1.0,
         [("MRBM ~1,100 MI", -119.0, 16.5, RED, 14), ("IRBM ~2,500 MI", -112.5, 43.5, RED, 14),
          ("CUBA", -80.5, 19.6, INK, 12), ("WASHINGTON", -86.5, 41.2, INK, 11)])
draw_map(OUT / "map_watermark.png", (9.6, 5.4), (-100, -60, 8, 34), [], 0.16, [])

# ---------------------------------------------------------------- paper clip
S = 4  # supersample
cw, ch = 90 * S, 300 * S
clip = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
cd = ImageDraw.Draw(clip)
lw = 7 * S
col = GRAY + (255,)


def stadium(d, x0, y0, x1, y1, w, open_side=None):
    r = (x1 - x0) / 2
    d.arc([x0, y0, x1, y0 + 2 * r], 180, 360, fill=col, width=w)
    d.arc([x0, y1 - 2 * r, x1, y1], 0, 180, fill=col, width=w)
    d.line([(x0 + w / 2, y0 + r), (x0 + w / 2, y1 - r)], fill=col, width=w)
    d.line([(x1 - w / 2, y0 + r), (x1 - w / 2, y1 - r)], fill=col, width=w)


stadium(cd, 6 * S, 6 * S, 84 * S, 294 * S, lw)            # outer loop
stadium(cd, 20 * S, 40 * S, 70 * S, 250 * S, lw)           # inner loop
# open the inner loop top-left like a real clip
cd.rectangle([20 * S - lw, 40 * S, 45 * S, 70 * S], fill=(0, 0, 0, 0))
clip = clip.resize((cw // S, ch // S), Image.LANCZOS)
clip.save(OUT / "paper_clip.png")

# ---------------------------------------------------------------- stamp speckle (worn ink)
sw, sh = 1200, 400
sp = np.zeros((sh, sw, 4), np.uint8)
sp[..., :3] = PAPER
noise = rng.random((sh // 3, sw // 3))
mask = np.asarray(Image.fromarray((noise * 255).astype(np.uint8)).resize((sw, sh), Image.BILINEAR), float) / 255
fine = rng.random((sh, sw))
alpha = ((mask > 0.72) * 0.85 + (fine > 0.93) * 0.9).clip(0, 1)
sp[..., 3] = (alpha * 255).astype(np.uint8)
Image.fromarray(sp, "RGBA").filter(ImageFilter.GaussianBlur(0.4)).save(OUT / "stamp_speckle.png")
print("assets written to", OUT)
