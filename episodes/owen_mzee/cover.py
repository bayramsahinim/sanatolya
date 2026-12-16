"""Cover: "HIS NEW MOM?!" - clean, 4 things only (user: no clutter): the title, the real Mzee photo (Haller Park,
B. Dupont, CC BY-SA 2.0), our drawn baby Owen in love with a heart, and a white arrow from Owen to Mzee.
Warm sunset with soft rays. Key parts sit in y 420-1500 (safe under YouTube's crops).

usage: python -m episodes.owen_mzee.cover   -> output/Just_Needy_Owen_Mzee_Hippo_Tortoise_Short_cover.jpg
"""
import math
import os

import cairo
from PIL import Image

from episodes.jeans_pocket import art as A
from episodes.earth_share.cover import _big_text, _glow, W, H
from episodes.astra_game.cover_gta import _arrow
from episodes.owen_mzee import render as R

CX, CY = 540, 980


def _sky(c):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 1.0, 0.55, 0.35)
    g.add_color_stop_rgb(0.55, 1.0, 0.75, 0.45)
    g.add_color_stop_rgb(1, 0.62, 0.3, 0.55)
    c.set_source(g)
    c.paint()
    n = 22
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 0.5) / n
        c.move_to(CX, CY)
        c.line_to(CX + 2400 * math.cos(a0), CY + 2400 * math.sin(a0))
        c.line_to(CX + 2400 * math.cos(a1), CY + 2400 * math.sin(a1))
        c.close_path()
        c.set_source_rgba(1, 1, 1, 0.12)
        c.fill()


def main():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    _sky(c)
    _glow(c, 540, 820, 600, (1.0, 0.95, 0.7), 0.45)
    _big_text(c, 540, 545, "HIS NEW MOM?!", 190, (1.0, 0.0, 0.0), max_w=1000, rot=-0.02)
    A.place(c, R.MZEE_PH, 610, 925, 0.8, 0.04)
    owen = R.OWEN("love", look=(0.6, -0.3))
    A.place(c, owen, 330, 1420, 0.9, -0.05)
    c.save()  # arrow: Owen -> Mzee (pointing up-right)
    c.translate(700, 1390)
    c.rotate(-1.0)
    _arrow(c, 0, 170, 0)
    c.restore()
    out = os.path.join(R.ROOT, "output", "Just_Needy_Owen_Mzee_Hippo_Tortoise_Short_cover.jpg")
    Image.frombuffer("RGBA", (W, H), bytes(s.get_data()), "raw", "BGRA", 0, 1).convert("RGB").save(out, quality=92)
    print(out)


if __name__ == "__main__":
    main()
