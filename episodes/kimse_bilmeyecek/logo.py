"""Channel logo for "Çizgi Dizi": the cover's look (deep navy, tracked Cinzel gold) with a tapered pen stroke
between the two words, the "çizgi" itself. Two files:
  output/cizgi_dizi_logo_profil.png   1080x1080 profile picture, everything inside the circle crop
  output/cizgi_dizi_logo_yazi.png     transparent wordmark for watermarks / end cards

usage: python -m episodes.kimse_bilmeyecek.logo
"""
import math
import os

import cairo
import numpy as np
from PIL import Image

from episodes.kimse_bilmeyecek.render import ROOT

OUT_DIR = os.path.join(ROOT, "output")


def gold(c, y0, y1):
    g = cairo.LinearGradient(0, y0, 0, y1)
    for k, col in ((0, (0.99, 0.93, 0.74)), (0.45, (0.90, 0.74, 0.42)), (0.56, (0.76, 0.56, 0.27)),
                   (1, (0.96, 0.84, 0.55))):
        g.add_color_stop_rgb(k, *col)
    return g


def tracked(c, t, size, cx, y, track):
    c.select_font_face("Cinzel", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size)
    ws = [c.text_extents(ch).x_advance for ch in t]
    total = sum(ws) + track * (len(t) - 1)
    x = cx - total / 2
    for ch, w in zip(t, ws):
        c.move_to(x, y)
        c.text_path(ch)
        x += w + track
    c.set_source(gold(c, y - size * 0.72, y))
    c.fill()
    return total


def pen_stroke(c, x0, x1, y, amp, width):
    """A tapered ink line: thin at both ends, full in the middle, one gentle wave, a nib dot at the end."""
    n = 160
    top, bot = [], []
    for i in range(n + 1):
        u = i / n
        x = x0 + (x1 - x0) * u
        yy = y + amp * math.sin(u * math.pi * 2 - 0.4) * (0.6 + 0.4 * u)
        w = width * (math.sin(u * math.pi) ** 0.7) * (0.55 + 0.45 * u)
        top.append((x, yy - w / 2))
        bot.append((x, yy + w / 2))
    c.move_to(*top[0])
    for p in top[1:]:
        c.line_to(*p)
    for p in reversed(bot):
        c.line_to(*p)
    c.close_path()
    c.set_source(gold(c, y - amp - width, y + amp + width))
    c.fill()
    c.arc(x1 + width * 0.9, y + amp * math.sin(math.pi * 2 - 0.4), width * 0.42, 0, 2 * math.pi)
    c.fill()


def width_of(c, t, size, track):
    c.select_font_face("Cinzel", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size)
    return sum(c.text_extents(ch).x_advance for ch in t) + track * (len(t) - 1)


def wordmark(c, cx, cy, scale=1.0):
    """ÇİZGİ over DİZİ, both set to the same width, the pen stroke between them as wide as the words."""
    size, track = 205 * scale, 12 * scale
    w = width_of(c, "ÇİZGİ", size, track)
    w4 = width_of(c, "DİZİ", size, 0)
    tracked(c, "ÇİZGİ", size, cx, cy - 55 * scale, track)
    pen_stroke(c, cx - w / 2, cx + w / 2 - 22 * scale, cy + 28 * scale, 10 * scale, 24 * scale)
    tracked(c, "DİZİ", size, cx, cy + 262 * scale, (w - w4) / 3)


def profile():
    S = 1080
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S)
    c = cairo.Context(s)
    g = cairo.RadialGradient(S / 2, S * 0.42, 40, S / 2, S / 2, S * 0.72)
    g.add_color_stop_rgb(0, 0.10, 0.15, 0.25)
    g.add_color_stop_rgb(1, 0.03, 0.05, 0.10)
    c.set_source(g)
    c.paint()
    # thin gold ring, inside the circle crop
    for r, w, a in ((S * 0.47, 4, 0.85),):
        c.arc(S / 2, S / 2, r, 0, 2 * math.pi)
        c.set_source_rgba(0.85, 0.70, 0.40, a)
        c.set_line_width(w)
        c.stroke()
    wordmark(c, S / 2, S / 2 - 55)
    p = os.path.join(OUT_DIR, "cizgi_dizi_logo_profil.png")
    a = np.ndarray((S, S, 4), np.uint8, s.get_data())
    Image.fromarray(a[..., [2, 1, 0]].copy()).save(p)
    return p


def text_only():
    Wd, Hd = 1000, 700
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, Wd, Hd)
    c = cairo.Context(s)
    wordmark(c, Wd / 2, Hd / 2 - 60)
    a = np.ndarray((Hd, Wd, 4), np.uint8, s.get_data()).astype(np.float32)
    al = a[..., 3:] / 255
    rgb = np.where(al > 0, a[..., :3] / np.maximum(al, 1e-6), 0)            # un-premultiply
    out = np.concatenate([rgb[..., [2, 1, 0]], a[..., 3:]], axis=2)
    p = os.path.join(OUT_DIR, "cizgi_dizi_logo_yazi.png")
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA").save(p)
    return p


if __name__ == "__main__":
    print(profile())
    print(text_only())
