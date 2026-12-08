"""Build the 'old baby' sticker photo: the pouting baby with a cartoon white beard, moustache and bushy brows
(our own drawing on a public-domain photo). -> assets/img/cut/baby_old.png

usage: python -m episodes.gta_age.old_baby
"""
import math
import os

import cairo
import numpy as np
from PIL import Image

from cinecode.core import fs, hexc, line
from episodes.jeans_pocket.art import INK2

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, "assets", "img", "cut", "baby_pout.png")
OUT = os.path.join(ROOT, "assets", "img", "cut", "baby_old.png")
WHITE, GREY = hexc("#F6F6F4"), (0.72, 0.74, 0.78, 1)


def _scallop(c, pts, bump=18):
    """Closed fluffy outline through pts (bumps outward)."""
    n = len(pts)
    c.move_to(*pts[0])
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy) or 1
        nx, ny = dy / L, -dx / L  # outward for clockwise points
        c.curve_to(x0 + nx * bump, y0 + ny * bump, mx + nx * bump * 1.4, my + ny * bump * 1.4, x1, y1)
    c.close_path()


def main():
    im = Image.open(SRC).convert("RGBA")
    W, H = im.width, 980
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    a = np.asarray(im, np.float32)
    al = a[..., 3:4] / 255
    pm = (a[..., :3] * al + 0.5).astype(np.uint8)
    arr = np.ndarray((H, s.get_stride() // 4, 4), np.uint8, s.get_data())[:, :W]
    arr[:im.height, :, 0], arr[:im.height, :, 1], arr[:im.height, :, 2] = pm[..., 2], pm[..., 1], pm[..., 0]
    arr[:im.height, :, 3] = a[..., 3].astype(np.uint8)
    s.mark_dirty()
    c = cairo.Context(s)
    cx = 335
    # beard: from the cheeks, over the chin, down to a point (clockwise points)
    pts = [(170, 300), (200, 250), (cx - 60, 330), (cx + 60, 330), (470, 250), (505, 300), (520, 420),
           (500, 560), (460, 700), (410, 820), (cx, 950), (260, 820), (210, 700), (170, 560), (150, 420)]
    _scallop(c, pts, 22)
    fs(c, WHITE, INK2, 6)
    for k in range(-4, 5):  # hair strands
        line(c, [(cx + k * 30, 470 + abs(k) * 10), (cx + k * 22, 860 - abs(k) * 55)], GREY, 5)
    # moustache under the nose
    for sgn in (-1, 1):
        c.move_to(cx, 300)
        c.curve_to(cx + sgn * 40, 270, cx + sgn * 120, 285, cx + sgn * 150, 345)
        c.curve_to(cx + sgn * 100, 330, cx + sgn * 50, 335, cx, 330)
        c.close_path()
        fs(c, WHITE, INK2, 5)
    # bushy brows above the squeezed eyes
    for ex in (255, 415):
        c.move_to(ex - 75, 225)
        c.curve_to(ex - 60, 170, ex + 50, 160, ex + 80, 210)
        c.curve_to(ex + 40, 200, ex - 20, 205, ex - 75, 225)
        c.close_path()
        fs(c, WHITE, INK2, 5)
        for k in range(-2, 3):
            line(c, [(ex + k * 22, 205), (ex + k * 26 + 8, 185)], GREY, 3)
    out = Image.frombuffer("RGBA", (W, H), bytes(s.get_data()), "raw", "BGRA", 0, 1)
    px = np.asarray(out).copy()  # un-premultiply
    alf = px[..., 3:4].astype(np.float32) / 255
    px[..., :3] = np.where(alf > 0, np.clip(px[..., :3] / np.maximum(alf, 1e-3), 0, 255), 0).astype(np.uint8)
    out = Image.fromarray(px, "RGBA")
    out.crop(out.split()[3].getbbox()).save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
