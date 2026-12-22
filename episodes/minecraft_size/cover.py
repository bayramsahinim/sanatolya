"""Shorts cover: sky-to-grass gradient + faint grid, ONE huge red word ("7x"),
a huge tilted grass block next to a tiny Earth, and Just Needy holding a diamond pickaxe, shocked.

usage: python -m episodes.minecraft_size.cover   -> output/Just_Needy_Minecraft_7x_Earth_Short_cover.jpg
"""
import os

import cairo
from PIL import Image

from episodes.ancestry_en.people import Expr
from episodes.first_emoji import art as F
from episodes.jeans_pocket import art as A
from episodes.minecraft_size import art as M

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W, H = 1080, 1920
MC = os.path.join(ROOT, "assets", "img", "minecraft")


def main():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, W * 0.3, H)
    g.add_color_stop_rgb(0, 0.36, 0.68, 1.0)
    g.add_color_stop_rgb(1, 0.42, 0.78, 0.36)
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
    # reference cover grammar (ONE huge word, one huge object, the host big), but everything that matters sits
    # inside the centre square y 420-1500: YouTube crops Shorts thumbnails to 4:5 / 1:1 on some surfaces, and
    # the shelf puts the title + views over the bottom ~22%.
    block = F.photo_color("mc_block_cover_xl", os.path.join(MC, "grass_block.png"), 900)
    A.place(c, block, 400, 1150, 0.74, -0.08)
    earth = F.photo_color("mc_earth_cover", os.path.join(MC, "earth.png"), 260, border=10)
    A.place(c, earth, 890, 1150, 0.62, 0.1)
    lbl = A.text_sticker("EARTH", 90, "#FFFFFF", "#111111", 0.06)
    A.place(c, lbl, 890, 1270, 0.6)
    jn = M.mc_sticker("hold", A.Look(Expr(look=(-0.6, 0.6), mouth="o"), eyes="shock", sweat=True, tilt=0.12), "mc_pick")
    A.place(c, jn, 780, 760, 0.85, 0.06)
    word = A.text_sticker("7x", 520, "#FF0000", "#111111", -0.06)
    A.place(c, word, 360, 640, 0.78)
    out = os.path.join(ROOT, "output", "Just_Needy_Minecraft_7x_Earth_Short_cover.jpg")
    Image.frombuffer("RGBA", (W, H), bytes(s.get_data()), "raw", "BGRA", 0, 1).convert("RGB").save(out, quality=92)
    print(out)


if __name__ == "__main__":
    main()
