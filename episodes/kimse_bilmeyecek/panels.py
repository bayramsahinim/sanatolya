"""Cut the AI-generated 2x2 story grids (assets/images/kimse/{1..8}.jpg) into single panels.
Single images (assets/images/kimse/N/N01.jpg ...) are keyed by their name.

Panel keys: "<grid><a|b|c|d>" (a top-left, b top-right, c bottom-left, d bottom-right).
Each panel is upscaled once (Lanczos + light unsharp) to UP px tall and cached in build/kimse_bilmeyecek/panels.
"""
import functools
import os

import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, "assets", "images", "kimse")
CACHE = os.path.join(ROOT, "build", "kimse_bilmeyecek", "panels")
UP = 2400
INSET = 9  # past the thin outline some grids draw around each panel


def _borders(a, thr=228):
    H, W = a.shape
    col, row = (a > thr).mean(0), (a > thr).mean(1)
    left = next(i for i in range(W) if col[i] < 0.9)
    right = W - 1 - next(i for i in range(W) if col[W - 1 - i] < 0.9)
    top = next(i for i in range(H) if row[i] < 0.9)
    bot = H - 1 - next(i for i in range(H) if row[H - 1 - i] < 0.9)
    vg = [i for i in range(int(W * 0.3), int(W * 0.7)) if col[i] > 0.9]
    hg = [i for i in range(int(H * 0.3), int(H * 0.7)) if row[i] > 0.9]
    return left, right, top, bot, vg[0], vg[-1], hg[0], hg[-1]


def boxes(g):
    im = Image.open(os.path.join(SRC, f"{g}.jpg")).convert("RGB")
    L, R, T, B, v0, v1, h0, h1 = _borders(np.asarray(im.convert("L")).astype(float))
    k = INSET
    return im, {"a": (L + k, T + k, v0 - k, h0 - k), "b": (v1 + k, T + k, R - k, h0 - k),
                "c": (L + k, h1 + k, v0 - k, B - k), "d": (v1 + k, h1 + k, R - k, B - k)}


def single(key):
    """A single 9:16 image (assets/images/kimse/<N|P>/<key>.jpg: ep. 2 "N", ep. 3 "P"), its thin white frame (if
    any) trimmed off."""
    im = Image.open(os.path.join(SRC, key[0], f"{key}.jpg")).convert("RGB")
    a = np.asarray(im.convert("L")).astype(float)
    H, W = a.shape
    col, row = (a > 228).mean(0), (a > 228).mean(1)
    L = next(i for i in range(W // 8) if col[i] < 0.9) if col[0] >= 0.9 else 0
    R = W - next(i for i in range(W // 8) if col[W - 1 - i] < 0.9) if col[-1] >= 0.9 else W
    T = next(i for i in range(H // 8) if row[i] < 0.9) if row[0] >= 0.9 else 0
    B = H - next(i for i in range(H // 8) if row[H - 1 - i] < 0.9) if row[-1] >= 0.9 else H
    k = INSET if (L or T or R < W or B < H) else 0
    return im.crop((L + k, T + k, R - k, B - k))


@functools.lru_cache(maxsize=6)
def panel(key):
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, f"{key}.png")
    if not os.path.exists(p):
        if key[0] in "NP":
            c = single(key)
        else:
            im, bx = boxes(int(key[:-1]))
            c = im.crop(bx[key[-1]])
        s = UP / c.height
        c = c.resize((round(c.width * s), UP), Image.LANCZOS)
        c = c.filter(ImageFilter.UnsharpMask(radius=2.2, percent=55, threshold=2))
        c.save(p)
    return Image.open(p).convert("RGB")


if __name__ == "__main__":
    keys = [f"{g}{p}" for g in range(1, 9) for p in "abcd"]
    ims = [panel(k).resize((180, 330)) for k in keys]
    sheet = Image.new("RGB", (8 * 180, 4 * 330))
    for i, im in enumerate(ims):
        sheet.paste(im, ((i // 4) * 180, (i % 4) * 330))
    out = os.path.join(CACHE, "..", "panels.jpg")
    sheet.save(out, quality=85)
    print(os.path.abspath(out), [panel(k).size for k in keys[:3]])
