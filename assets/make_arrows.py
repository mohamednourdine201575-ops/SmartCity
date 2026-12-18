"""Generate the small drop-down and spin-box arrow icons used by QSS image: url()."""

import os

from PIL import Image, ImageDraw

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
S = 64          # Supersampling size
FINAL = 16
COLOR = (148, 163, 184, 235)    # #94A3B8


def make(direction):
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    pad = 10
    if direction == "down":
        pts = [(pad, S * 0.34), (S - pad, S * 0.34), (S / 2, S * 0.70)]
    else:
        pts = [(pad, S * 0.70), (S - pad, S * 0.70), (S / 2, S * 0.34)]
    draw.polygon(pts, fill=COLOR)
    img = img.resize((FINAL, FINAL), Image.LANCZOS)
    path = os.path.join(OUT_DIR, f"arrow_{direction}.png")
    img.save(path)
    print(path)


if __name__ == "__main__":
    make("down")
    make("up")
