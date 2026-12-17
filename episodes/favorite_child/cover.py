"""Cover in the Punch (monkey) video's style: warm sunset gradient + tilted grid, one big die-cut picture card
(here our drawn scene: the kid with the glowing glasses on the hook's electric blue), a white title over the
card's top edge, two small stickers on its top corners and one small sticker on its bottom-right corner.
Key parts sit in y 420-1500 (safe under YouTube's crops, checked with covsim).

usage: python -m episodes.favorite_child.cover   -> output/Just_Needy_Favorite_Child_Short_cover.jpg
"""
import os

import cairo
from PIL import Image

from episodes.first_emoji import art as F
from episodes.jeans_pocket import art as A
from episodes.favorite_child import render as R

W, H = 1080, 1920
CW, CH = 900, 860


def _scene(path):
    """The card's picture: royal gold + grid, the crowned favorite (proud) and Josh glaring from the side."""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, CW, CH)
    c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, CH)
    g.add_color_stop_rgb(0, 1.0, 0.85, 0.36)
    g.add_color_stop_rgb(1, 0.96, 0.56, 0.16)
    c.set_source(g)
    c.paint()
    for k in range(0, max(CW, CH), 60):
        c.move_to(k, 0)
        c.line_to(k, CH)
        c.move_to(0, k)
        c.line_to(CW, k)
    c.set_source_rgba(1, 1, 1, 0.14)
    c.set_line_width(2)
    c.stroke()
    A.place(c, R.SIB("annoyed", look=(-0.7, 0.0)), 730, CH / 2 + 200, 0.95, 0.0)
    A.place(c, R.KID("proud", "idle", crown=True), CW / 2 - 90, CH / 2 + 70, 1.15, 0.0)
    s.write_to_png(path)


def main():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, W * 0.2, H)  # the Punch cover's sunset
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
    os.makedirs(R.BUILD, exist_ok=True)
    scene = os.path.join(R.BUILD, "cover_scene.png")
    _scene(scene)
    card = F.photo_color("favorite_cover_scene", scene, 900, border=20)
    A.place(c, card, 540, 1100, 0.95, -0.04)
    A.place(c, R.HEART, 125, 850, 0.5, -0.25)
    A.place(c, R.HEART, 960, 840, 0.5, 0.25)
    A.place(c, R.PHONE("baby"), 205, 1400, 0.36, -0.1)
    word = A.text_sticker("THE FAVORITE|CHILD?", 220, "#FFFFFF", "#7A2E05", -0.04)
    A.place(c, word, 540, 625, min(1.0, 940 / (2 * word[1])))
    out = os.path.join(R.ROOT, "output", "Just_Needy_Favorite_Child_Short_cover.jpg")
    Image.frombuffer("RGBA", (W, H), bytes(s.get_data()), "raw", "BGRA", 0, 1).convert("RGB").save(out, quality=92)
    print(out)


if __name__ == "__main__":
    main()
