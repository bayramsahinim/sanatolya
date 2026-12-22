"""Shorts cover in the reference channel's cover style: vivid gradient + faint grid, ONE big red word
at the top (the emotional key word, not the title), 2-3 big stickers (subject + host reaction).

usage: python -m episodes.first_emoji.cover   -> output/Just_Needy_First_Emoji_1881_Short_cover.jpg
"""
import math
import os

import cairo

from episodes.ancestry_en.people import Expr
from episodes.first_emoji import art as F
from episodes.jeans_pocket import art as A

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W, H = 1080, 1920


def main():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, W * 0.4, H)
    g.add_color_stop_rgb(0, 0.13, 0.42, 0.98)
    g.add_color_stop_rgb(0.55, 0.2, 0.8, 0.75)
    g.add_color_stop_rgb(1, 1.0, 0.86, 0.2)
    c.set_source(g)
    c.paint()
    c.save()  # faint tilted grid on the colour, like the reference covers
    c.translate(W / 2, H / 2)
    c.rotate(-0.12)
    for k in range(-1500, 1500, 66):
        c.move_to(k, -1500)
        c.line_to(k, 1500)
        c.move_to(-1500, k)
        c.line_to(1500, k)
    c.set_source_rgba(1, 1, 1, 0.16)
    c.set_line_width(3)
    c.stroke()
    c.restore()
    word = A.text_sticker("OLDER?!", 300, "#FF0000", "#111111", -0.03)
    A.place(c, word, W / 2, 230, min(1.0, 520 / word[1]))
    old = A.sticker("old_smiley", 360, 420, lambda cc: (cc.translate(0, -50), F.draw_old_smiley(cc)))
    A.place(c, old, 560, 840, 1.95, -0.08)
    bread = F.photo_color("bread_cut", os.path.join(ROOT, "assets", "img", "cut", "bread.png"), 860)
    A.place(c, bread, 720, 1500, 0.78, 0.1)
    jn = F.jn_sticker("shrug", A.Look(Expr(look=(0.5, -0.5), mouth="o"), eyes="shock", sweat=True, tilt=-0.08))
    A.place(c, jn, 250, 1560, 1.35)
    year = A.text_sticker("1881", 150, "#FFFFFF", "#1E2630", 0.08)
    A.place(c, year, 880, 520, 1.0)
    out = os.path.join(ROOT, "output", "Just_Needy_First_Emoji_1881_Short_cover.jpg")
    from PIL import Image
    Image.frombuffer("RGBA", (W, H), bytes(s.get_data()), "raw", "BGRA", 0, 1).convert("RGB").save(out, quality=92)
    print(out)


if __name__ == "__main__":
    main()
