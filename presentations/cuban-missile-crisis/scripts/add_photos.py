"""Crop archival photos to the dossier print frames (greyscale, slight sepia), then rebuild.

usage: python3 add_photos.py <photo_dir>
Expected names in <photo_dir> (any of .jpg/.jpeg/.png):
  jfk         Kennedy portrait            (slides 1 and 4)
  khrushchev  Khrushchev portrait         (slide 4)
  u2          U-2 reconnaissance photo    (slide 2)
  excomm      ExComm meeting photo        (slide 6)
Missing ones keep their "PHOTO PENDING" placeholder.
"""
import sys
from pathlib import Path

from PIL import Image, ImageOps

FRAMES = {"jfk": (300, 340), "khrushchev": (250, 300), "u2": (330, 220), "excomm": (440, 280)}
SRC = Path(sys.argv[1])
OUT = Path(__file__).resolve().parent.parent / "assets"
for key, (w, h) in FRAMES.items():
    found = [p for p in SRC.glob(f"{key}.*") if p.suffix.lower() in (".jpg", ".jpeg", ".png")]
    if not found:
        print(f"{key}: not found, placeholder kept")
        continue
    im = ImageOps.exif_transpose(Image.open(found[0])).convert("L")
    im = ImageOps.fit(im, (w * 3, h * 3), Image.LANCZOS, centering=(0.5, 0.35))
    im = ImageOps.colorize(ImageOps.autocontrast(im, cutoff=1), black="#1C1B19", white="#EFE8DA")
    im.save(OUT / f"photo_{key}.jpg", quality=90)
    print(f"{key}: {found[0].name} -> assets/photo_{key}.jpg")
