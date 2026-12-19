"""Reel / Shorts cover for Kimse Bilmeyecek ep1, laid out like a series poster: Nermin's face looms huge in the
dark behind, Zehra (cut out of her panel) stands in front, the title in tracked Cinzel gold below, the hook in
small italic above. One colour grade, rim light, grain and vignette tie the layers together. Everything that
matters sits inside the centre 3:4 band (y 240-1680), which is what the Instagram profile grid shows.

usage: python -m episodes.kimse_bilmeyecek.cover   -> output/Kimse_Bilmeyecek_1_Bolum_kapak.jpg
"""
import os

import cairo
import numpy as np
from PIL import Image, ImageFilter

from episodes.kimse_bilmeyecek.render import BUILD, ROOT
from episodes.kimse_bilmeyecek.style_test import H, W, pil

OUT = os.path.join(ROOT, "output", "Kimse_Bilmeyecek_1_Bolum_kapak.jpg")
NAVY = np.array([11, 17, 30], np.float32)


def cutout(key):
    """Panel with its background removed (cached in build/)."""
    p = os.path.join(BUILD, f"cut_{key}.png")
    if not os.path.exists(p):
        from rembg import new_session, remove
        im = Image.open(os.path.join(BUILD, "panels", f"{key}.png")).convert("RGB")
        remove(im, session=new_session("isnet-general-use")).save(p)
    return Image.open(p).convert("RGBA")


def place(im, width, x, y):
    """RGBA layer of canvas size with `im` scaled to `width` and its top-left at (x, y)."""
    s = width / im.width
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sx, sy = max(0, -x), max(0, -y)
    out.alpha_composite(im.crop((sx, sy, min(im.width, sx + W), min(im.height, sy + H))), (max(0, x), max(0, y)))
    return out


def arr(im):
    return np.asarray(im, np.float32)


def background():
    """Nermin's face, cold and half lost in the dark, filling the upper half."""
    nermin = Image.open(os.path.join(BUILD, "panels", "7d.png")).convert("RGBA")
    a = arr(place(nermin, 1300, -110, -450))[..., :3]
    lum = a.mean(axis=2, keepdims=True)
    a = a * 0.45 + lum * np.array([0.72, 0.86, 1.10], np.float32) * 0.55       # desaturate toward cold blue
    a *= 0.74
    y = np.arange(H, dtype=np.float32)[:, None, None]
    x = np.arange(W, dtype=np.float32)[None, :, None]
    fade = np.clip((y - 820) / 360, 0, 1)                                      # sinks into navy below the eyes
    side = np.clip((x - 700) / 500, 0, 1) * 0.55                               # right cheek falls into shadow
    a = a * (1 - side) + NAVY * side
    a = a * (1 - fade) + NAVY * fade
    return a


def text_layer():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)

    def tracked(t, family, size, y, rgba, track, weight=cairo.FONT_WEIGHT_NORMAL, slant=cairo.FONT_SLANT_NORMAL,
                gold=False, shadow=0.0):
        c.select_font_face(family, slant, weight)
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

    # hook, top: quiet italic, like a poster tagline
    tracked("“Babam beni tanımıyor.", "Cormorant Garamond", 60, 318, (1, 1, 1, 0.95), 1.0,
            cairo.FONT_WEIGHT_BOLD, cairo.FONT_SLANT_ITALIC, shadow=0.55)
    tracked("Ona her sabah çay taşıyorum.”", "Cormorant Garamond", 60, 388, (0.95, 0.88, 0.72, 0.95), 1.0,
            cairo.FONT_WEIGHT_BOLD, cairo.FONT_SLANT_ITALIC, shadow=0.55)

    # title block, bottom
    w = tracked("1. BÖLÜM", "Cinzel", 34, 1452, (0.93, 0.83, 0.58, 1), 12)
    for x0, x1 in ((W / 2 - w / 2 - 150, W / 2 - w / 2 - 28), (W / 2 + w / 2 + 28, W / 2 + w / 2 + 150)):
        c.move_to(x0, 1440)
        c.line_to(x1, 1440)
        c.set_source_rgba(0.85, 0.70, 0.40, 0.8)
        c.set_line_width(2)
        c.stroke()
    tracked("KİMSE", "Cinzel", 128, 1580, None, 18, cairo.FONT_WEIGHT_BOLD, gold=True, shadow=0.6)
    tracked("BİLMEYECEK", "Cinzel", 96, 1672, None, 10, cairo.FONT_WEIGHT_BOLD, gold=True, shadow=0.6)
    return pil(s)


def main():
    bg = background()

    zehra = place(cutout("12d"), 960, 60, 400)
    za = arr(zehra)
    alpha = za[..., 3:] / 255
    matte = zehra.split()[3]
    # soft shadow behind her so she separates from Nermin's face
    sh = arr(matte.filter(ImageFilter.GaussianBlur(40)))[..., None] / 255
    bg = bg * (1 - sh * 0.75)
    # warm key on Zehra; cool rim from the edge of her matte
    z = za[..., :3] * np.array([1.04, 1.0, 0.95], np.float32)
    edge = arr(matte.filter(ImageFilter.GaussianBlur(6)))[..., None] / 255
    inner = arr(matte.filter(ImageFilter.MinFilter(9)).filter(ImageFilter.GaussianBlur(6)))[..., None] / 255
    rim = np.clip(edge - inner, 0, 1)
    img = bg * (1 - alpha) + z * alpha
    img += rim * np.array([120, 150, 200], np.float32) * 0.28

    # dark floor for the title, darker top for the hook
    y = np.arange(H, dtype=np.float32)[:, None, None]
    floor = np.clip((y - 1250) / 300, 0, 1) * 0.86
    img = img * (1 - floor) + NAVY * 0.6 * floor
    img = img * (1 - np.clip((470 - y) / 300, 0, 1) * 0.55)

    # grade: teal shadows, warm highlights
    lum = img.mean(axis=2, keepdims=True) / 255
    img = img + (1 - lum) * np.array([-6, 2, 10], np.float32) + lum * np.array([8, 3, -6], np.float32)
    # vignette
    xx = (np.arange(W, dtype=np.float32)[None, :] - W / 2) / (W / 2)
    yy = (np.arange(H, dtype=np.float32)[:, None] - H / 2) / (H / 2)
    img *= (1 - np.clip((xx ** 2 * 0.7 + yy ** 2 * 0.5) - 0.25, 0, 1) * 0.6)[..., None]

    base = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")
    base.alpha_composite(text_layer())
    out = arr(base)[..., :3]
    out += np.random.default_rng(7).normal(0, 6, (H, W, 1)).astype(np.float32)  # film grain
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(OUT, quality=94)
    print(OUT)


if __name__ == "__main__":
    main()
