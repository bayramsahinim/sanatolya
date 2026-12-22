"""Shorts cover (2160x3840): the Ghast lifted like a lid with the cat inside, from the same block world.
Title and faces stay inside the middle 4:5 area that YouTube keeps when it crops.

usage: node episodes/ghast_cat/world/render.mjs --cover=1 && python -m episodes.ghast_cat.cover
"""
import os

import cairo
from PIL import Image, ImageEnhance

from episodes.ghast_cat.render import BUILD, ROOT, H, W


def pixel_title(c, txt, y, width=900):
    """Title in the captions' pixel font: the menu's splash yellow, black outline, hard drop shadow."""
    c.select_font_face("Jersey 10", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    c.set_line_join(cairo.LINE_JOIN_MITER)
    c.set_font_size(100)
    size = 100 * width / c.text_extents(txt).width
    c.set_font_size(size)
    e = c.text_extents(txt)
    x, ink = W / 2 - e.width / 2 - e.x_bearing, (0.05, 0.03, 0.02)
    for d, col, lw in ((0.05, ink, 0.13), (0, ink, 0.13), (0.035, (0.62, 0.42, 0.02), 0), (0, (1.0, 0.88, 0.15), 0)):
        c.move_to(x + d * size, y + d * size)
        c.text_path(txt)
        c.set_source_rgb(*col)
        if lw:
            c.set_line_width(lw * size)
            c.stroke_preserve()
        c.fill()


def main():
    im = Image.open(os.path.join(BUILD, "cover_world.jpg")).convert("RGB")
    im = ImageEnhance.Color(ImageEnhance.Brightness(im).enhance(1.18)).enhance(1.12).convert("RGBA")
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 2 * W, 2 * H)
    c = cairo.Context(s)
    c.scale(2, 2)
    pixel_title(c, "IT'S A CAT?!", 500)
    im.alpha_composite(Image.frombuffer("RGBa", (2 * W, 2 * H), bytes(s.get_data()), "raw", "BGRa", 0, 1).convert("RGBA"))
    out = os.path.join(ROOT, "output", "Just_Needy_Ghast_Sleepy_Cat_Short_cover_minecraft.jpg")
    im.convert("RGB").save(out, quality=92)
    print(out)


if __name__ == "__main__":
    main()
