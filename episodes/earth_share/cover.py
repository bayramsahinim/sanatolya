"""Shorts cover: the payoff of the hook. Just Needy proudly holds his slice of planet Earth (real NASA photo)
while a giant red wood ant (real photo) and a swarm close in on him; deep space sunburst, red danger glow,
"2.5 MILLION ANTS?!" and a yellow "YOUR SHARE" tag. Everything that matters sits inside the centre square
(y 420-1500): YouTube/Instagram crop Shorts covers to 4:5 / 1:1 and lay the title over the bottom ~22%.

usage: python -m episodes.earth_share.cover   -> output/Just_Needy_Earth_Split_Short_cover.jpg
"""
import math
import os
import random

import cairo
from PIL import Image

from cinecode.core import rrect
from episodes.ancestry_en.people import Expr
from episodes.first_emoji import art as F
from episodes.jeans_pocket import art as A
from episodes.jeans_pocket.art import _font
from episodes.earth_share import render as R

ROOT = R.ROOT
W, H = 1080, 1920
CX, CY = 560, 1000


def _background(c):
    g = cairo.RadialGradient(CX, CY, 60, CX, CY, 1300)
    g.add_color_stop_rgb(0, 0.32, 0.36, 0.78)
    g.add_color_stop_rgb(0.4, 0.12, 0.14, 0.45)
    g.add_color_stop_rgb(1, 0.02, 0.02, 0.12)
    c.set_source(g)
    c.paint()
    n = 22
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 0.5) / n
        c.move_to(CX, CY)
        c.line_to(CX + 2400 * math.cos(a0), CY + 2400 * math.sin(a0))
        c.line_to(CX + 2400 * math.cos(a1), CY + 2400 * math.sin(a1))
        c.close_path()
        c.set_source_rgba(1, 1, 1, 0.07)
        c.fill()
    rnd = random.Random(5)
    for _ in range(160):  # stars
        c.arc(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(1, 3.2), 0, 2 * math.pi)
        c.set_source_rgba(1, 1, 1, rnd.uniform(0.3, 0.9))
        c.fill()


def _glow(c, x, y, r, rgb, a=0.75):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *rgb, a)
    g.add_color_stop_rgba(1, *rgb, 0)
    c.set_source(g)
    c.arc(x, y, r, 0, 2 * math.pi)
    c.fill()


def _speed_lines(c, x0, y0, x1, y1, n=7, spread=70):
    ang = math.atan2(y1 - y0, x1 - x0)
    nx, ny = -math.sin(ang), math.cos(ang)
    for k in range(n):
        o = (k - (n - 1) / 2) / ((n - 1) / 2) * spread
        L = 1 - abs(o) / spread * 0.55
        sx, sy = x0 + nx * o, y0 + ny * o
        ex, ey = sx + (x1 - x0) * L, sy + (y1 - y0) * L
        g = cairo.LinearGradient(sx, sy, ex, ey)
        g.add_color_stop_rgba(0, 1, 1, 1, 0)
        g.add_color_stop_rgba(1, 1, 1, 1, 0.95)
        c.set_source(g)
        c.set_line_width(12 - abs(o) / spread * 6)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(sx, sy)
        c.line_to(ex, ey)
        c.stroke()


def _tag(c, x, y, txt, rot=-0.1):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    _font(c, 64)
    e = c.text_extents(txt)
    w, h = e.x_advance + 60, 96
    for pad, col in ((10, (1, 1, 1)), (0, (1.0, 0.83, 0.0))):
        rrect(c, -w / 2 - pad, -h / 2 - pad, w + 2 * pad, h + 2 * pad, 18 + pad)
        c.set_source_rgb(*col)
        c.fill_preserve()
        c.set_source_rgb(0.07, 0.07, 0.07)
        c.set_line_width(6 if pad == 0 else 0.01)
        c.stroke()
    c.move_to(-e.x_advance / 2, 23)
    c.set_source_rgb(0.07, 0.07, 0.07)
    c.show_text(txt)
    c.restore()


def main():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    _background(c)
    _glow(c, 250, 1250, 620, (1.0, 0.12, 0.08), 0.8)  # danger glow behind the giant ant
    jn = F.jn_sticker("hold", A.Look(Expr(look=(-0.8, 0.1), mouth="o"), eyes="shock", sweat=True, tilt=-0.1))
    A.place(c, jn, 620, 1190, 1.05, 0.0)
    A.place(c, R.WEDGE_ONE, 915, 1110, 0.68, -0.12)  # his slice of Earth, tip in his hand
    A.place(c, R.ANT, 260, 1180, 1.05, -0.35)
    rnd = random.Random(3)
    for k in range(22):  # the swarm closing in (kept clear of the faces)
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(330, 470)
        x, y = 600 + r * math.cos(a), 1180 + 0.8 * r * math.sin(a)
        if 380 < y < 980 and x > 560:
            continue
        A.place(c, R.ANT_S, x, y, rnd.uniform(0.38, 0.55), a + math.pi + rnd.uniform(-0.4, 0.4))
    _speed_lines(c, 140, 1330, 430, 1260, n=5, spread=40)
    word = A.text_sticker("2.5 MILLION|ANTS?!", 250, "#FF1A1A", "#111111", -0.04)
    A.place(c, word, 540, 600, min(1.0, 1010 / (2 * word[1])))
    _tag(c, 790, 1440, "YOUR SHARE", 0.08)
    out = os.path.join(ROOT, "output", "Just_Needy_Earth_Split_Short_cover.jpg")
    Image.frombuffer("RGBA", (W, H), bytes(s.get_data()), "raw", "BGRA", 0, 1).convert("RGB").save(out, quality=92)
    print(out)


if __name__ == "__main__":
    main()
