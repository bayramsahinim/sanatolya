"""Shorts cover v2 (click-bait the honest way): the moment right before impact.
A huge Frostbite (official render) has just thrown an ice ball; the ball flies with speed lines at Just Needy
(Steve shirt + pickaxe), who is terrified. Icy sunburst background, a red danger glow behind the mob, a yellow
"NEW MOB" tag and two words: "ICE BALLS?!". Everything that matters sits inside the centre square (y 420-1500):
YouTube/Instagram crop Shorts covers to 4:5 / 1:1 and lay the title over the bottom ~22%.

usage: python -m episodes.deep_freeze.cover   -> output/Just_Needy_Minecraft_Deep_Freeze_Short_cover.jpg
"""
import math
import os

import cairo
from PIL import Image

from cinecode.core import rrect
from episodes.ancestry_en.people import Expr
from episodes.jeans_pocket import art as A
from episodes.jeans_pocket.art import _font
from episodes.deep_freeze import costume as K
from episodes.deep_freeze import render as R

ROOT = R.ROOT
W, H = 1080, 1920
CX, CY = 640, 930  # sunburst centre (the impact point)


def _background(c):
    g = cairo.RadialGradient(CX, CY, 60, CX, CY, 1300)
    g.add_color_stop_rgb(0, 0.78, 0.95, 1.0)
    g.add_color_stop_rgb(0.35, 0.30, 0.70, 0.98)
    g.add_color_stop_rgb(1, 0.04, 0.16, 0.48)
    c.set_source(g)
    c.paint()
    n = 22
    for k in range(n):  # sunburst rays
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 0.5) / n
        c.move_to(CX, CY)
        c.line_to(CX + 2400 * math.cos(a0), CY + 2400 * math.sin(a0))
        c.line_to(CX + 2400 * math.cos(a1), CY + 2400 * math.sin(a1))
        c.close_path()
        c.set_source_rgba(1, 1, 1, 0.10)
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
    _glow(c, 290, 1000, 680, (1.0, 0.12, 0.08), 0.85)  # danger glow behind the mob
    A.place(c, R.FROST, 300, 1120, 1.4, -0.05, sx=-1)
    jn = K.jn_mc("shrug", A.Look(Expr(look=(-0.8, -0.3), mouth="o"), eyes="shock", sweat=True, tilt=-0.12))
    A.place(c, jn, 790, 1290, 0.84, -0.05)
    _speed_lines(c, 540, 830, 700, 960, n=5, spread=46)
    A.place(c, R.BALL, 715, 985, 0.85, 0.35)
    word = A.text_sticker("ICE BALLS?!", 300, "#FF1A1A", "#111111", -0.05)
    A.place(c, word, 540, 560, min(1.0, 1010 / (2 * word[1])))
    _tag(c, 240, 1430, "NEW MOB", -0.12)
    out = os.path.join(ROOT, "output", "Just_Needy_Minecraft_Deep_Freeze_Short_cover.jpg")
    Image.frombuffer("RGBA", (W, H), bytes(s.get_data()), "raw", "BGRA", 0, 1).convert("RGB").save(out, quality=92)
    print(out)


if __name__ == "__main__":
    main()
