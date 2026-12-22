"""Shorts cover: hook gradient + faint grid, ONE big red word ("TOO YOUNG"), the pouting baby,
the official GTA VI logo with an X, and Just Needy in shock.

usage: python -m episodes.gta_age.cover   -> output/Just_Needy_GTA6_Too_Young_Short_cover.jpg
"""
import os

import cairo
from PIL import Image

from episodes.ancestry_en.people import Expr
from episodes.first_emoji import art as F
from episodes.jeans_pocket import art as A

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W, H = 1080, 1920
IMG = os.path.join(ROOT, "assets", "img")


def main():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, W * 0.4, H)
    g.add_color_stop_rgb(0, 0.45, 0.18, 0.86)
    g.add_color_stop_rgb(1, 1.0, 0.36, 0.58)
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
    c.set_source_rgba(1, 1, 1, 0.16)
    c.set_line_width(3)
    c.stroke()
    c.restore()
    word = A.text_sticker("TOO YOUNG", 300, "#FF0000", "#111111", -0.03)
    A.place(c, word, W / 2, 250, min(1.0, 1000 / (2 * word[1])))
    logo = F.photo_color("logo_gta6", os.path.join(IMG, "gta6", "logo_gta6.png"), 720, border=14)
    A.place(c, logo, 700, 760, 0.8, 0.06)
    x = A.sticker("x", 260, 260, A.draw_x)
    A.place(c, x, 860, 980, 1.2)
    baby = F.photo_color("baby_pout_cut", os.path.join(IMG, "cut", "baby_pout.png"), 860)
    A.place(c, baby, 470, 1300, 0.95, -0.06)
    jn = F.jn_sticker("shrug", A.Look(Expr(look=(0.5, -0.5), mouth="o"), eyes="shock", sweat=True, tilt=-0.08))
    A.place(c, jn, 820, 1650, 1.2)
    out = os.path.join(ROOT, "output", "Just_Needy_GTA6_Too_Young_Short_cover.jpg")
    Image.frombuffer("RGBA", (W, H), bytes(s.get_data()), "raw", "BGRA", 0, 1).convert("RGB").save(out, quality=92)
    print(out)


if __name__ == "__main__":
    main()
