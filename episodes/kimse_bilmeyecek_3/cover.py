"""Reel cover for Kimse Bilmeyecek ep3, in the poster system of ep1-2 so the profile grid reads as one series:
Kaan's shocked face (P23) looms in the dark above, Zehra crying out the truth (P24) stands in front, the title in
tracked Cinzel gold below (only the bottom title block, as for ep1-2).

usage: python -m episodes.kimse_bilmeyecek_3.cover   -> output/kimse_bilmeyecek_3/Kimse_Bilmeyecek_3_Bolum_kapak.jpg
"""
import os

import numpy as np
from PIL import Image, ImageFilter

from episodes.kimse_bilmeyecek.cover import NAVY, arr, place
from episodes.kimse_bilmeyecek.style_test import H, W
from episodes.kimse_bilmeyecek_2r import cover as C2

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, "assets", "images", "kimse", "P")
BUILD = os.path.join(ROOT, "build", "kimse_bilmeyecek_3")
OUT = os.path.join(ROOT, "output", "kimse_bilmeyecek_3", "Kimse_Bilmeyecek_3_Bolum_kapak.jpg")

KAAN = dict(width=1380, x=-20, y=-250)     # P23 scaled: his face upper right
ZEHRA = dict(crop=(0, 300, 1300, 2576), width=960, x=-330, y=420)   # P24 cut out: her face lower left


def cutout(key):
    p = os.path.join(BUILD, f"cut_{key}.png")
    if not os.path.exists(p):
        from rembg import new_session, remove
        im = Image.open(os.path.join(SRC, f"{key}.jpg")).convert("RGB")
        remove(im, session=new_session("isnet-general-use")).save(p)
    return Image.open(p).convert("RGBA")


def background():
    """Kaan's shocked face, cold and half lost in the dark, filling the upper half."""
    kaan = Image.open(os.path.join(SRC, "P23.jpg")).convert("RGB").filter(ImageFilter.GaussianBlur(1.0))
    a = arr(place(kaan.convert("RGBA"), KAAN["width"], KAAN["x"], KAAN["y"]))[..., :3]
    lum = a.mean(axis=2, keepdims=True)
    a = a * 0.5 + lum * np.array([0.72, 0.86, 1.10], np.float32) * 0.5
    a *= 0.72
    y = np.arange(H, dtype=np.float32)[:, None, None]
    x = np.arange(W, dtype=np.float32)[None, :, None]
    fade = np.clip((y - 760) / 380, 0, 1)
    side = np.clip((360 - x) / 360, 0, 1) * 0.75
    top = np.clip((120 - y) / 120, 0, 1) * 0.5
    for m in (side, top, fade):
        a = a * (1 - m) + NAVY * m
    return a


def main():
    os.makedirs(BUILD, exist_ok=True)
    bg = background()

    z = cutout("P24").crop(ZEHRA["crop"])
    za = np.asarray(z, np.float32).copy()
    ramp = np.clip(np.arange(z.width, dtype=np.float32) / 120, 0, 1)
    za[..., 3] *= (ramp * ramp[::-1])[None, :]               # she runs off both image edges: feather them
    za[..., 3] *= np.clip((z.height - np.arange(z.height, dtype=np.float32)) / 600, 0, 1)[:, None]
    z = Image.fromarray(za.astype(np.uint8), "RGBA")
    fg = place(z, ZEHRA["width"], ZEHRA["x"], ZEHRA["y"])
    fa = arr(fg)
    alpha = fa[..., 3:] / 255
    matte = fg.split()[3]
    sh = arr(matte.filter(ImageFilter.GaussianBlur(40)))[..., None] / 255
    bg = bg * (1 - sh * 0.75)
    zc = fa[..., :3] * np.array([1.04, 1.0, 0.95], np.float32)
    edge = arr(matte.filter(ImageFilter.GaussianBlur(6)))[..., None] / 255
    inner = arr(matte.filter(ImageFilter.MinFilter(9)).filter(ImageFilter.GaussianBlur(6)))[..., None] / 255
    rim = np.clip(edge - inner, 0, 1)
    img = bg * (1 - alpha) + zc * alpha
    img += rim * np.array([120, 150, 200], np.float32) * 0.28

    y = np.arange(H, dtype=np.float32)[:, None, None]
    floor = np.clip((y - 1300) / 280, 0, 1) * 0.86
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
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(OUT, quality=94)
    print(OUT)


def text_layer():
    """The ep2 title block with this episode's number."""
    return C2.text_layer("3. BÖLÜM")


if __name__ == "__main__":
    main()
