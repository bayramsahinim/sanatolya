"""Cover v2 (Danno-style, Dec 16): one huge red word "MOM?!", the REAL Mzee and the REAL Owen (die-cut), a heart,
on the grid paper. (v1: "HIS NEW MOM?!" - clean, 4 things only (user: no clutter): the title, the real Mzee photo (Haller Park,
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
    R.draw_bg(c, 0.0)
    _glow(c, 540, 1000, 650, (1.0, 1.0, 1.0), 0.5)
    A.place(c, R.MZEE_PH, 610, 920, 0.74, 0.05)          # the real Mzee (top right)
    A.place(c, R.OWEN_REAL, 400, 1270, 0.66, -0.04)      # the real Owen (bottom left, looking at Mzee)
    A.place(c, R.HEART, 870, 1270, 0.7, 0.2)
    A.place(c, R.T("MOM?!", 300, "#E8262B", "#3A0606", -0.04), 540, 600, 1.0, 0.0)
    out = os.path.join(R.ROOT, "output", "Just_Needy_Owen_Mzee_Hippo_Tortoise_Short_cover.jpg")
    Image.frombuffer("RGBA", (W, H), bytes(s.get_data()), "raw", "BGRA", 0, 1).convert("RGB").save(out, quality=92)
    print(out)


if __name__ == "__main__":
    main()
