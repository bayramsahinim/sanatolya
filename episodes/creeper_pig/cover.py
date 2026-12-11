"""Shorts cover: Minecraft-night gradient + grid, ONE huge red word ("FRAUD", like the Oreo reference cover),
Creeper = Pig, and Just Needy in the creeper hoodie, shocked. Everything that matters sits inside the centre
square (y 420-1500): YouTube/Instagram crop Shorts covers to 4:5 / 1:1 and lay the title over the bottom ~22%.

usage: python -m episodes.creeper_pig.cover   -> output/Just_Needy_Creeper_Broken_Pig_Short_cover.jpg
"""
import os

import cairo
from PIL import Image

from episodes.ancestry_en.people import Expr
from episodes.first_emoji import art as F
from episodes.jeans_pocket import art as A
from episodes.creeper_pig import art as C

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W, H = 1080, 1920
CRI = os.path.join(ROOT, "assets", "img", "creeper")
MCI = os.path.join(ROOT, "assets", "img", "minecraft")


def main():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, W * 0.3, H)
    g.add_color_stop_rgb(0, 0.20, 0.27, 0.62)
    g.add_color_stop_rgb(1, 0.05, 0.07, 0.22)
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
    creeper = F.photo_color("cr_creeper_cover", os.path.join(MCI, "creeper.png"), 300)
    A.place(c, creeper, 255, 1110, 1.18, -0.06)
    pig = F.photo_color("cr_pig_cover", os.path.join(CRI, "pig.png"), 620)
    A.place(c, pig, 820, 1050, 0.62, 0.06)
    eq = A.text_sticker("=", 260, "#FFFFFF", "#111111", 0.0)
    A.place(c, eq, 520, 1060, 0.85)
    jn = C.jn_sticker("shrug", A.Look(Expr(look=(-0.5, -0.5), mouth="o"), eyes="shock", sweat=True, tilt=-0.08),
                      "creeper")
    A.place(c, jn, 790, 1390, 0.75, 0.05)
    word = A.text_sticker("FRAUD", 330, "#FF0000", "#111111", -0.05)
    A.place(c, word, 540, 620, min(1.0, 1000 / (2 * word[1])))
    out = os.path.join(ROOT, "output", "Just_Needy_Creeper_Broken_Pig_Short_cover.jpg")
    Image.frombuffer("RGBA", (W, H), bytes(s.get_data()), "raw", "BGRA", 0, 1).convert("RGB").save(out, quality=92)
    print(out)


if __name__ == "__main__":
    main()
