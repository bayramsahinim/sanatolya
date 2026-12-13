"""Shorts cover: icy-blue gradient + grid, ONE huge word ("ICE BALLS?!"), the Frostbite holding an ice ball,
the ice ball flying at Just Needy (shocked). Everything that matters sits inside the centre square (y 420-1500).

usage: python -m episodes.deep_freeze.cover   -> output/Just_Needy_Minecraft_Deep_Freeze_Short_cover.jpg
"""
import os

import cairo
from PIL import Image

from episodes.ancestry_en.people import Expr
from episodes.first_emoji import art as F
from episodes.jeans_pocket import art as A
from episodes.deep_freeze import costume as K
from episodes.deep_freeze import render as R

ROOT = R.ROOT
W, H = 1080, 1920


def main():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, W * 0.3, H)
    g.add_color_stop_rgb(0, 0.42, 0.75, 0.98)
    g.add_color_stop_rgb(1, 0.06, 0.20, 0.55)
    c.set_source(g)
    c.paint()
    c.save()
    c.translate(W / 2, H / 2)
    c.rotate(-0.12)
    for k in range(-1500, 1500, 66):
        c.move_to(k, -1500)
        c.line_to(k, 1500)
        c.move_to(-1500, k)
        c.line_to(1500, k)
    c.set_source_rgba(1, 1, 1, 0.13)
    c.set_line_width(3)
    c.stroke()
    c.restore()
    A.place(c, R.FROST_BALL, 300, 1100, 1.05, -0.05)
    A.place(c, R.BALL, 640, 900, 0.75, 0.2)
    jn = K.jn_mc("shrug", A.Look(Expr(look=(-0.6, -0.4), mouth="o"), eyes="shock", sweat=True, tilt=-0.08))
    A.place(c, jn, 790, 1250, 0.8, 0.06)
    word = A.text_sticker("ICE BALLS?!", 300, "#FF0000", "#111111", -0.05)
    A.place(c, word, 540, 600, min(1.0, 1000 / (2 * word[1])))
    out = os.path.join(ROOT, "output", "Just_Needy_Minecraft_Deep_Freeze_Short_cover.jpg")
    Image.frombuffer("RGBA", (W, H), bytes(s.get_data()), "raw", "BGRA", 0, 1).convert("RGB").save(out, quality=92)
    print(out)


if __name__ == "__main__":
    main()
