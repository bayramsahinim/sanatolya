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
    # reference cover grammar: ONE huge word, one huge object, the host big and tilted, cut by the frame edge
    block = F.photo_color("mc_block_cover_xl", os.path.join(MC, "grass_block.png"), 900)
    A.place(c, block, 500, 960, 1.0, -0.09)
    earth = F.photo_color("mc_earth_cover", os.path.join(MC, "earth.png"), 260, border=10)
    A.place(c, earth, 900, 720, 0.85, 0.1)
    lbl = A.text_sticker("EARTH", 90, "#FFFFFF", "#111111", 0.06)
    A.place(c, lbl, 900, 890, 0.72)
    jn = M.mc_sticker("hold", A.Look(Expr(look=(0.5, -0.7), mouth="o"), eyes="shock", sweat=True, tilt=-0.1), "mc_pick")
    A.place(c, jn, 360, 1640, 1.75, -0.12)
    word = A.text_sticker("7x", 560, "#FF0000", "#111111", -0.06)
    A.place(c, word, 560, 290, 1.0)
    out = os.path.join(ROOT, "output", "Just_Needy_Minecraft_7x_Earth_Short_cover.jpg")
    Image.frombuffer("RGBA", (W, H), bytes(s.get_data()), "raw", "BGRA", 0, 1).convert("RGB").save(out, quality=92)
    print(out)


if __name__ == "__main__":
    main()
