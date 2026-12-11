"""Channel banner that looks like a frame of our Shorts: the hook's night-blue sheet with its darker grid, ripped
along the bottom to show the drifting grid paper (our tear transition), a huge red title sticker, big die-cut
stickers with a yellow burst, and a SUBSCRIBE button in the same sticker style.

Phone shows only x 507-2053, y 508-931; desktop the band y 508-931; TV everything.
usage: python -m episodes.channel.banner_video  -> output/channel/banner.jpg + banner_preview.jpg
"""
import math
import os

import cairo
from PIL import Image

from cinecode.core import noise1
from episodes.channel.banner import OUT, SAFE, preview
from episodes.creeper_pig import art as C
from episodes.first_emoji import art as F
from episodes.gta_age import art as G
from episodes.jeans_pocket import art as A

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W, H = 2560, 1440
CRI = os.path.join(ROOT, "assets", "img", "creeper")
MCI = os.path.join(ROOT, "assets", "img", "minecraft")
TEAR_Y = 1010          # just under the phone/desktop band: those see only the blue hook sheet
CELL = 128


def grid_paper(c):
    c.save()
    c.set_source_rgb(0.905, 0.925, 0.945)
    c.paint()
    c.translate(W / 2, H / 2)
    c.transform(cairo.Matrix(1.0, 0.0, -0.1, 0.86, 0, 0))
    c.rotate(-0.35)
    for k in range(-2600, 2600, CELL // 4):
        major = k % CELL == 0
        c.set_source_rgba(0.70, 0.76, 0.84, 0.95 if major else 0.28)
        c.set_line_width(3.4 if major else 1.4)
        c.move_to(k, -2600)
        c.line_to(k, 2600)
        c.move_to(-2600, k)
        c.line_to(2600, k)
        c.stroke()
    c.restore()


def edge(n=60):
    return [(-40 + i * (W + 80) / n, TEAR_Y + 30 * noise1(i * 0.9, 3) + 14 * noise1(i * 3.1, 8)) for i in range(n + 1)]


def blue_sheet(c):
    pts = edge()
    c.save()
    c.move_to(-40, -100)
    for p in pts:
        c.line_to(*p)
    c.line_to(W + 40, -100)
    c.close_path()
    c.clip()
    g = cairo.LinearGradient(0, 0, 0, TEAR_Y)
    g.add_color_stop_rgb(0, 0.20, 0.27, 0.62)
    g.add_color_stop_rgb(1, 0.05, 0.07, 0.22)
    c.set_source(g)
    c.paint()
    c.translate(W / 2, H / 2)
    c.rotate(-0.35)
    for k in range(-2600, 2600, CELL):
        c.move_to(k, -2600)
        c.line_to(k, 2600)
        c.move_to(-2600, k)
        c.line_to(2600, k)
    c.set_source_rgba(0.02, 0.05, 0.2, 0.25)
    c.set_line_width(5)
    c.stroke()
    c.restore()
    for off, col, lw in ((12, (0.2, 0.25, 0.33, 0.25), 34), (0, (1, 1, 1, 1), 26), (0, (0.93, 0.94, 0.96, 1), 9)):
        c.new_path()
        for i, (x, y) in enumerate(pts):
            (c.move_to if i == 0 else c.line_to)(x, y + off + 6)
        c.set_source_rgba(*col)
        c.set_line_width(lw)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.stroke()


def photo(key, path, width, border=14):
    return F.photo_color(key, path, width, border=border)


def main():
    os.makedirs(OUT, exist_ok=True)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    grid_paper(c)
    blue_sheet(c)
    P = A.place
    # ---- TV-only stickers on the paper under the tear and above the band
    P(c, photo("bv_tnt", os.path.join(CRI, "tnt.png"), 220, 10), 640, 1250, 0.9, -0.15)
    P(c, photo("bv_diamond", os.path.join(CRI, "diamond.png"), 170, 10), 960, 1270, 0.9, 0.2)
    P(c, photo("bv_grass", os.path.join(CRI, "grass.png"), 220, 10), 1600, 1260, 0.9, 0.1)
    P(c, F.sticker("bv_smiley", 320, 320, lambda cc: F.draw_smiley(cc, 140, "joy")), 1930, 1250, 0.7, -0.12)
    P(c, photo("bv_cat", os.path.join(CRI, "cat.png"), 380), 2290, 1270, 0.8, -0.04)
    P(c, F.sticker("bv_age", 340, 340, lambda cc: G.draw_age_sign(cc, "18+", 150)), 300, 1250, 0.7, 0.12)
    P(c, photo("bv_earth", os.path.join(MCI, "earth.png"), 260), 2120, 300, 0.9, 0.0)
    P(c, F.sticker("bv_q", 320, 320, F.draw_question), 480, 280, 0.6, -0.2)
    # ---- desktop sides: the hook's creeper on a yellow burst (left) and the pig (right)
    P(c, A.sticker("bv_burst", 420, 420, lambda cc: A.draw_burst(cc, 190, "!")), 330, 700, 1.25, 0.1)
    P(c, photo("bv_creeper", os.path.join(MCI, "creeper.png"), 300), 330, 740, 1.05, -0.08)
    P(c, photo("bv_pig", os.path.join(CRI, "pig.png"), 620), 2240, 740, 0.62, 0.08)
    # ---- phone band: title like the videos', slogan + SUBSCRIBE in the same sticker style
    name = A.text_sticker("JUST NEEDY", 300, "#FF0000", "#111111", -0.03)
    P(c, name, 1280, 612, min(1.0, 1400 / (2 * name[1])))
    tag = A.text_sticker("WEIRD FACTS, ANIMATED", 108, "#FFD23F", "#111111", 0.02)
    P(c, tag, 1065, 812, min(1.0, 940 / (2 * tag[1])))
    sub = A.sticker("bv_sub", 300, 96, A.draw_subscribe)
    P(c, sub, 1790, 810, 1.35, -0.05)
    s.flush()
    im = Image.frombuffer("RGBA", (W, H), bytes(s.get_data()), "raw", "BGRA", 0, 1).convert("RGB")
    out = os.path.join(OUT, "banner.jpg")
    im.save(out, quality=92)
    preview(im)
    print(out, os.path.getsize(out) // 1024, "KB")


if __name__ == "__main__":
    main()
