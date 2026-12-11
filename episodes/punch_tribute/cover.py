"""Shorts cover for the Punch tribute: warm sunset gradient + grid, a photo of Punch with his plush, a small
star and "REST EASY, PUNCH". Everything that matters sits in the centre square (y 420-1500), which survives
the 4:5 / 1:1 crops and the title overlay at the bottom.

usage: python -m episodes.punch_tribute.cover   -> output/Just_Needy_Punch_Tribute_Short_cover.jpg
"""
import os

import cairo
from PIL import Image

from episodes.creeper_pig import art as C
from episodes.jeans_pocket import art as A
from episodes.punch_tribute import art as P

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W, H = 1080, 1920


def main():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, W * 0.2, H)
    g.add_color_stop_rgb(0, 1.0, 0.70, 0.42)
    g.add_color_stop_rgb(0.55, 0.93, 0.48, 0.45)
    g.add_color_stop_rgb(1, 0.45, 0.22, 0.48)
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
    c.set_source_rgba(1, 1, 1, 0.12)
    c.set_line_width(3)
    c.stroke()
    c.restore()
    from episodes.ancestry_en.people import Expr
    from episodes.first_emoji import art as F   # photos: Daiei Onoguchi, CC BY-SA 4.0 (assets/img/punch)
    photo = F.photo_color("punch_cover_p9", os.path.join(ROOT, "assets", "img", "punch", "p9.jpg"), 900,
                          box=(250, 300, 1280, 1150), border=20)
    A.place(c, photo, 540, 1100, 0.95, -0.04)
    jn = F.jn_sticker("shrug", A.Look(Expr(look=(-0.4, -0.3), mouth="frown"), eyes="tears", tilt=-0.06))
    A.place(c, jn, 885, 1290, 0.52, 0.06)
    heart = A.sticker("heart", 340, 300, C.draw_heart)
    A.place(c, heart, 145, 760, 0.45, -0.25)
    star = A.sticker(("pt", "star"), 300, 300, P.draw_star)
    A.place(c, star, 945, 760, 0.5, 0.15)
    word = A.text_sticker("REST EASY,|PUNCH", 220, "#FFFFFF", "#3B1740", -0.04)
    A.place(c, word, 540, 625, min(1.0, 940 / (2 * word[1])))
    out = os.path.join(ROOT, "output", "Just_Needy_Punch_Tribute_Short_cover.jpg")
    Image.frombuffer("RGBA", (W, H), bytes(s.get_data()), "raw", "BGRA", 0, 1).convert("RGB").save(out, quality=92)
    print(out)


if __name__ == "__main__":
    main()
