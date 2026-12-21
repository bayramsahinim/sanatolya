"""Reel cover for Kimse Bilmeyecek ep2, in the same poster system as ep1 so the profile grid reads as one series:
Nermin's face (N32) looms cold in the dark above, Zehra and Kaan (N01, foreheads close) stand in front, the
title in tracked Cinzel gold below. Only the bottom title block, as asked for ep1.

usage: python -m episodes.kimse_bilmeyecek_2r.cover   -> output/kimse_bilmeyecek_2r/Kimse_Bilmeyecek_2_Bolum_kapak.jpg
"""
import os

import cairo
import numpy as np
from PIL import Image, ImageFilter

from episodes.kimse_bilmeyecek.cover import NAVY, arr, place
from episodes.kimse_bilmeyecek.style_test import H, W, pil

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, "assets", "images", "kimse", "N")
BUILD = os.path.join(ROOT, "build", "kimse_bilmeyecek_2r")
OUT = os.path.join(ROOT, "output", "kimse_bilmeyecek_2r", "Kimse_Bilmeyecek_2_Bolum_kapak.jpg")


def cutout(key):
    p = os.path.join(BUILD, f"cut_{key}.png")
    if not os.path.exists(p):
        from rembg import new_session, remove
        im = Image.open(os.path.join(SRC, f"{key}.jpg")).convert("RGB")
        remove(im, session=new_session("isnet-general-use")).save(p)
    return Image.open(p).convert("RGBA")


def background():
    """Nermin's face, cold and half lost in the dark, filling the upper half."""
    nermin = Image.open(os.path.join(SRC, "N32.jpg")).convert("RGB")
    nermin = nermin.crop((300, 380, 1449, 1600)).filter(ImageFilter.GaussianBlur(1.2)).convert("RGBA")
    a = arr(place(nermin, 2975, -832, -667))[..., :3]
    lum = a.mean(axis=2, keepdims=True)
    a = a * 0.45 + lum * np.array([0.72, 0.86, 1.10], np.float32) * 0.55
    a *= 0.70
    y = np.arange(H, dtype=np.float32)[:, None, None]
    x = np.arange(W, dtype=np.float32)[None, :, None]
    fade = np.clip((y - 520) / 340, 0, 1)
    side = np.clip((x - 640) / 420, 0, 1) * 0.8
    top = np.clip((120 - y) / 120, 0, 1) * 0.5
    a = a * (1 - side) + NAVY * side
    a = a * (1 - top) + NAVY * top
    a = a * (1 - fade) + NAVY * fade
    return a


def text_layer(label="2. BÖLÜM"):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)

    def tracked(t, size, y, track, weight=cairo.FONT_WEIGHT_NORMAL, gold=False, rgba=None, shadow=0.0):
        c.select_font_face("Cinzel", cairo.FONT_SLANT_NORMAL, weight)
        c.set_font_size(size)
        ws = [c.text_extents(ch).x_advance for ch in t]
        total = sum(ws) + track * (len(t) - 1)
        x = W / 2 - total / 2
        for ch, w in zip(t, ws):
            c.move_to(x, y)
            c.text_path(ch)
            x += w + track
        path = c.copy_path()
        if shadow:
            c.save()
            c.translate(0, 4)
            c.set_source_rgba(0, 0, 0, shadow)
            c.fill_preserve()
            c.set_line_width(10)
            c.stroke()
            c.restore()
            c.new_path()
            c.append_path(path)
        if gold:
            g = cairo.LinearGradient(0, y - size * 0.8, 0, y + 4)
            for k, col in ((0, (0.99, 0.93, 0.74)), (0.45, (0.90, 0.74, 0.42)), (0.55, (0.78, 0.58, 0.28)),
                           (1, (0.96, 0.84, 0.55))):
                g.add_color_stop_rgb(k, *col)
            c.set_source(g)
        else:
            c.set_source_rgba(*rgba)
        c.fill()
        return total

    w = tracked(label, 34, 1452, 12, rgba=(0.93, 0.83, 0.58, 1), shadow=0.5)
    for x0, x1 in ((W / 2 - w / 2 - 150, W / 2 - w / 2 - 28), (W / 2 + w / 2 + 28, W / 2 + w / 2 + 150)):
        c.move_to(x0, 1440)
        c.line_to(x1, 1440)
        c.set_source_rgba(0.85, 0.70, 0.40, 0.8)
        c.set_line_width(2)
        c.stroke()
    tracked("KİMSE", 128, 1580, 18, cairo.FONT_WEIGHT_BOLD, gold=True, shadow=0.6)
    tracked("BİLMEYECEK", 96, 1672, 10, cairo.FONT_WEIGHT_BOLD, gold=True, shadow=0.6)
    return pil(s)


def main():
    os.makedirs(BUILD, exist_ok=True)
    bg = background()

    pair = cutout("N01").crop((0, 260, 1449, 2576))          # drop the empty kitchen above their heads
    pa = np.asarray(pair, np.float32).copy()
    ramp = np.clip(np.arange(pair.width, dtype=np.float32) / 170, 0, 1)
    pa[..., 3] *= (ramp * ramp[::-1])[None, :]               # both people run off the image edge: feather it
    pa[..., 3] *= np.clip((pair.height - np.arange(pair.height, dtype=np.float32)) / 500, 0, 1)[:, None]
    pair = Image.fromarray(pa.astype(np.uint8), "RGBA")
    fg = place(pair, 900, 90, 430)
    fa = arr(fg)
    alpha = fa[..., 3:] / 255
    matte = fg.split()[3]
    sh = arr(matte.filter(ImageFilter.GaussianBlur(40)))[..., None] / 255
    bg = bg * (1 - sh * 0.75)
    z = fa[..., :3] * np.array([1.04, 1.0, 0.95], np.float32)
    edge = arr(matte.filter(ImageFilter.GaussianBlur(6)))[..., None] / 255
    inner = arr(matte.filter(ImageFilter.MinFilter(9)).filter(ImageFilter.GaussianBlur(6)))[..., None] / 255
    rim = np.clip(edge - inner, 0, 1)
    img = bg * (1 - alpha) + z * alpha
    img += rim * np.array([120, 150, 200], np.float32) * 0.28

    y = np.arange(H, dtype=np.float32)[:, None, None]
    floor = np.clip((y - 1250) / 300, 0, 1) * 0.86
    img = img * (1 - floor) + NAVY * 0.6 * floor

    lum = img.mean(axis=2, keepdims=True) / 255
    img = img + (1 - lum) * np.array([-6, 2, 10], np.float32) + lum * np.array([8, 3, -6], np.float32)
    xx = (np.arange(W, dtype=np.float32)[None, :] - W / 2) / (W / 2)
    yy = (np.arange(H, dtype=np.float32)[:, None] - H / 2) / (H / 2)
    img *= (1 - np.clip((xx ** 2 * 0.7 + yy ** 2 * 0.5) - 0.25, 0, 1) * 0.6)[..., None]

    base = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")
    base.alpha_composite(text_layer())
    out = arr(base)[..., :3]
    out += np.random.default_rng(7).normal(0, 6, (H, W, 1)).astype(np.float32)
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(OUT, quality=94)
    print(OUT)


if __name__ == "__main__":
    main()
