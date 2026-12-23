"""Shorts / Reels covers (2160x3840) from the same block world: a = the throw, b = her sword behind him, c = alone at night.
Title and faces stay inside the middle 4:5 (y 285-1635 of 1920) that YouTube and the Instagram grid keep.

usage: node episodes/make_up/world/render.mjs --cover=abc && python -m episodes.make_up.cover abc
"""
import os
import sys

import cairo
from PIL import Image, ImageEnhance, ImageFilter

from episodes.make_up.render import BUILD, ROOT, H, W

LINES = [("HOW TO", 0.62, (1, 1, 1)), ("SAY SORRY", 1.0, (1.0, 0.86, 0.22))]
TOP = {"a": 335, "b": 382, "c": 335}   # baseline of the first line


def title(c, y, width=800):
    """Two clean pixel lines: flat colour with the game's own one-pixel drop shadow, no outline."""
    c.select_font_face("Jersey 10", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(100)
    big = 100 * width / c.text_extents(LINES[1][0]).width
    for txt, k, col in LINES:
        c.set_font_size(big * k)
        e = c.text_extents(txt)
        x, d = W / 2 - e.width / 2 - e.x_bearing, big * k * 0.05
        for o, rgb in ((d, tuple(v * 0.22 for v in col)), (0, col)):
            c.move_to(x + o, y + o)
            c.set_source_rgb(*rgb)
            c.show_text(txt)
        y += big * 0.62


def main(ks):
    for k in ks:
        im = Image.open(os.path.join(BUILD, f"cover_{k}.jpg")).convert("RGBA").resize((2 * W, 2 * H), Image.LANCZOS)
        im = ImageEnhance.Brightness(im).enhance(1.08 if k == "b" else 1.0)
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 2 * W, 2 * H)
        c = cairo.Context(s)
        c.scale(2, 2)
        title(c, TOP[k])
        t = Image.frombuffer("RGBa", (2 * W, 2 * H), bytes(s.get_data()), "raw", "BGRa", 0, 1).convert("RGBA")
        soft = t.getchannel("A").resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(9)).resize((2 * W, 2 * H)).point(lambda v: min(150, int(v * 0.9)))
        im.paste((8, 6, 16, 255), (0, 0), soft)
        im.alpha_composite(t)
        out = os.path.join(ROOT, "output", f"Just_Needy_How_To_Make_Up_Short_cover_{k}.jpg")
        im.convert("RGB").save(out, quality=90)
        print(out, os.path.getsize(out) // 1024, "KB")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "abc")
