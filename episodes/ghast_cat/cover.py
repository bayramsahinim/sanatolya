"""Shorts cover (2160x3840): the Ghast lifted like a lid with the cat inside, from the same block world.
Title and faces stay inside the middle 4:5 area that YouTube keeps when it crops.

usage: node episodes/ghast_cat/world/render.mjs --cover=1 && python -m episodes.ghast_cat.cover
"""
import os

import cairo
from PIL import Image, ImageEnhance

from episodes.ghast_cat.render import BUILD, ROOT, H, W
from episodes.jeans_pocket import art as A


def main():
    im = Image.open(os.path.join(BUILD, "cover_world.jpg")).convert("RGB")
    im = ImageEnhance.Color(ImageEnhance.Brightness(im).enhance(1.18)).enhance(1.12).convert("RGBA")
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 2 * W, 2 * H)
    c = cairo.Context(s)
    c.scale(2, 2)
    word = A.text_sticker("IT'S A CAT?!", 330, "#FFD21F", "#1B0E05", -0.04)
    A.place(c, word, 540, 455, min(1.0, 980 / (2 * word[1])))
    im.alpha_composite(Image.frombuffer("RGBa", (2 * W, 2 * H), bytes(s.get_data()), "raw", "BGRa", 0, 1).convert("RGBA"))
    out = os.path.join(ROOT, "output", "Just_Needy_Ghast_Sleepy_Cat_Short_cover.jpg")
    im.convert("RGB").save(out, quality=92)
    print(out)


if __name__ == "__main__":
    main()
