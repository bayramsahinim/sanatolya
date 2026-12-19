"""Reel / Shorts cover for Kimse Bilmeyecek ep1: Nermin's cold stare on top, Zehra below, the gold series title
between them and the hook line. Everything that matters sits inside the centre 3:4 band (y 240-1680), which is
what the Instagram profile grid shows.

usage: python -m episodes.kimse_bilmeyecek.cover   -> output/Kimse_Bilmeyecek_1_Bolum_kapak.jpg
"""
import os

import cairo
import numpy as np
from PIL import Image, ImageEnhance

from episodes.kimse_bilmeyecek.render import BUILD, ROOT, _gold_text
from episodes.kimse_bilmeyecek.style_test import H, W, fill, font, hexc, pil, stroke

OUT = os.path.join(ROOT, "output", "Kimse_Bilmeyecek_1_Bolum_kapak.jpg")


def panel(key, cx, cy, zoom):
    """Crop a W x H window of a panel: centre (cx, cy) as fractions, zoom 1 = panel width fills the frame."""
    im = Image.open(os.path.join(BUILD, "panels", f"{key}.png")).convert("RGB")
    s = W * zoom / im.width
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = min(max(0, round(cx * im.width - W / 2)), im.width - W)
    y = min(max(0, round(cy * im.height - H / 2)), im.height - H)
    return np.asarray(im.crop((x, y, x + W, y + H)), dtype=np.float32)


def grade(a, r, g, b, k):
    """Pull an image toward a tint (cold blue for menace)."""
    return a * (1 - k) + np.array([r, g, b], np.float32) * (a.mean(axis=2, keepdims=True) / 255) * k


def main():
    top = grade(panel("7d", 0.5, 0.5, 1.0), 120, 150, 210, 0.35) * 0.92      # Nermin, cold
    bot = panel("12d", 0.5, 0.5, 1.0)                                        # Zehra
    # Nermin occupies the upper half, Zehra the lower; soft seam around y 770-960
    y = np.arange(H, dtype=np.float32)[:, None, None]
    m = np.clip((y - 770) / 190, 0, 1)
    top_shift = np.roll(top, -400, axis=0)                                      # Nermin's eyes up near y 420
    bot_shift = np.roll(bot, 345, axis=0)                                       # Zehra's face down near y 1250
    img = top_shift * (1 - m) + bot_shift * m
    base = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    base = ImageEnhance.Contrast(base).enhance(1.06)

    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    # vignette + dark bands behind text
    g = cairo.RadialGradient(W / 2, H / 2, 300, W / 2, H / 2, 1150)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0, 0, 0, 0.55)
    c.rectangle(0, 0, W, H)
    c.set_source(g)
    c.fill()
    for y0, y1, a in ((690, 1050, 0.62), (1300, 1700, 0.75)):
        g = cairo.LinearGradient(0, y0, 0, y1)
        g.add_color_stop_rgba(0, 0, 0, 0, 0)
        g.add_color_stop_rgba(0.5, 0, 0, 0, a)
        g.add_color_stop_rgba(1, 0, 0, 0, 0)
        c.rectangle(0, y0, W, y1 - y0)
        c.set_source(g)
        c.fill()

    # hook in the seam between the two faces
    font(c, "Playfair Display", 66, True)
    for t, yy, col in (("“Babam beni tanımıyor.", 842, "#FFFFFF"), ("Ona her sabah çay taşıyorum.”", 930, "#F1E3BE")):
        e = c.text_extents(t)
        c.move_to(W / 2 - e.x_advance / 2, yy)
        c.text_path(t)
        stroke(c, (0, 0, 0, 0.7), 9, keep=True)
        fill(c, hexc(col))

    # series title
    font(c, "Special Elite", 44)
    t = "1 .  B Ö L Ü M"
    e = c.text_extents(t)
    c.move_to(W / 2 - e.x_advance / 2, 1392)
    c.text_path(t)
    stroke(c, (0, 0, 0, 0.6), 6, keep=True)
    fill(c, hexc("#E8D49A"))
    _gold_text(c, "KİMSE", W / 2, 1497, 118)
    _gold_text(c, "BİLMEYECEK", W / 2, 1617, 118)

    over = pil(s)
    out = Image.alpha_composite(base.convert("RGBA"), over).convert("RGB")
    out.save(OUT, quality=93)
    print(OUT)


if __name__ == "__main__":
    main()
