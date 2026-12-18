"""Generate the application icon: cyan-to-indigo gradient with a white traffic light glyph; writes a PNG and a multi-size ICO."""

import os

import numpy as np
from PIL import Image, ImageDraw

BASE = 2048                 # Supersampled canvas, downscaled to 512 at the end so edges stay clean
RADIUS = 460                # Corner radius
OUT_DIR = os.path.dirname(os.path.abspath(__file__))

C_TOP = (34, 211, 238)      # #22D3EE cyan
C_BOTTOM = (124, 58, 237)   # #7C3AED violet


def gradient_canvas(size):
    """Draw the diagonal gradient background: cyan top-left, indigo bottom-right."""
    axis = np.arange(size, dtype=np.float32)
    t = (axis[:, None] + axis[None, :]) / (2 * (size - 1))
    channels = []
    for top, bottom in zip(C_TOP, C_BOTTOM):
        channels.append((top + (bottom - top) * t).astype(np.uint8))
    return Image.fromarray(np.stack(channels, axis=-1))


def rounded_mask(size, radius):
    """Rounded-rectangle mask that trims the square canvas to an app-icon shape."""
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size - 1, size - 1), radius=radius, fill=255)
    return mask


def build():
    grad = gradient_canvas(BASE)
    icon = Image.new("RGBA", (BASE, BASE), (0, 0, 0, 0))
    icon.paste(grad, (0, 0), rounded_mask(BASE, RADIUS))

    draw = ImageDraw.Draw(icon)

    # Housing: white rounded vertical bar
    housing = (int(BASE * 0.375), int(BASE * 0.215), int(BASE * 0.625), int(BASE * 0.785))
    draw.rounded_rectangle(housing, radius=int(BASE * 0.075), fill=(255, 255, 255, 255))

    # Three lamp holes: paste the gradient back so they read as cut-outs
    cx = BASE * 0.5
    lamp_r = BASE * 0.068
    for cy in (BASE * 0.335, BASE * 0.5, BASE * 0.665):
        box = (int(cx - lamp_r), int(cy - lamp_r), int(cx + lamp_r), int(cy + lamp_r))
        circle_mask = Image.new("L", (box[2] - box[0], box[3] - box[1]), 0)
        ImageDraw.Draw(circle_mask).ellipse(
            (0, 0, box[2] - box[0] - 1, box[3] - box[1] - 1), fill=255)
        icon.paste(grad.crop(box), (box[0], box[1]), circle_mask)

    small = icon.resize((512, 512), Image.LANCZOS)
    png_path = os.path.join(OUT_DIR, "icon.png")
    small.save(png_path)

    ico_path = os.path.join(OUT_DIR, "icon.ico")
    small.save(ico_path, format="ICO",
               sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])

    print("PNG:", png_path, small.size)
    print("ICO:", ico_path)


if __name__ == "__main__":
    build()
