"""Shorts / Reels cover of Taken (2160x3840), from the same block world. Title and faces stay inside the middle 4:5
(y 285-1635 of 1920) that YouTube and the Instagram grid keep.

usage: node episodes/taken/world/render.mjs --cover=b && python -m episodes.taken.cover b   (a = the old one: sword and wolf at the gate)
"""
import os
import sys

import cairo
from PIL import Image, ImageEnhance, ImageFilter

from episodes.taken.render import BUILD, ROOT, H, W

LINES = [("TAKEN", 1.0, (1, 1, 1)), ("PART 1", 0.42, (0.93, 0.62, 1.0))]
TOP = {"a": 432, "b": 462}   # baseline of the first line


def title(c, y, width=600):
    """Two clean pixel lines: flat colour with the game's own one-pixel drop shadow, no outline."""
    c.select_font_face("Jersey 10", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(100)
    big = 100 * width / c.text_extents(LINES[0][0]).width
    for txt, k, col in LINES:
        c.set_font_size(big * k)
        e = c.text_extents(txt)
        x, d = W / 2 - e.width / 2 - e.x_bearing, big * k * 0.05
        for o, rgb in ((d, tuple(v * 0.22 for v in col)), (0, col)):
            c.move_to(x + o, y + o)
            c.set_source_rgb(*rgb)
            c.show_text(txt)
        y += big * 0.36


def main(ks):
    for k in ks:
        im = Image.open(os.path.join(BUILD, f"cover_{k}.jpg")).convert("RGBA").resize((2 * W, 2 * H), Image.LANCZOS)
        im = ImageEnhance.Brightness(im).enhance(1.05)
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 2 * W, 2 * H)
        c = cairo.Context(s)
        c.scale(2, 2)
        title(c, TOP[k], 560 if k == "b" else 600)
        t = Image.frombuffer("RGBa", (2 * W, 2 * H), bytes(s.get_data()), "raw", "BGRa", 0, 1).convert("RGBA")
        soft = t.getchannel("A").resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(9)).resize((2 * W, 2 * H)).point(lambda v: min(150, int(v * 0.9)))
        im.paste((8, 6, 16, 255), (0, 0), soft)
        im.alpha_composite(t)
        out = os.path.join(ROOT, "output", f"Just_Needy_Taken_Part_1_cover.jpg")
        im.convert("RGB").save(out, quality=90)
        print(out, os.path.getsize(out) // 1024, "KB")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "b")
