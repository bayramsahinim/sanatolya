"""Backgrounds, inserts (hands, tea, bracelet, glass) and cards for Kimse Bilmeyecek ep. 1.

Backgrounds return blurred PIL RGBA images (cached). Inserts are drawn per frame: insert_*(u) -> PIL RGBA, u = 0..1.
"""
import functools
import math
import random

import cairo
import numpy as np
from PIL import Image, ImageFilter

from episodes.kimse_bilmeyecek.style_test import (H, W, bg_corridor_cold, bosphorus_window, ellipse, fill, font,
                                                  hexc, mix, new, pil, radial, src, stroke)


# ------------------------------------------------------------------ backgrounds
def _blur(im, r=16):
    return im.filter(ImageFilter.GaussianBlur(r))


def _bokeh(c, rnd, n, x0, x1, y0, y1, col="#FFC878", rmin=30, rmax=56, a=0.28):
    for _ in range(n):
        bx, by, r = x0 + rnd.random() * (x1 - x0), y0 + rnd.random() * (y1 - y0), rmin + rnd.random() * (rmax - rmin)
        c.arc(bx, by, r, 0, 2 * math.pi)
        src(c, hexc(col, a))
        c.fill()
        c.arc(bx, by, r, 0, 2 * math.pi)
        stroke(c, hexc(col, a + 0.08), 3)


def _wall(c, top, bot):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *hexc(top)[:3])
    g.add_color_stop_rgb(1, *hexc(bot)[:3])
    c.set_source(g)
    c.paint()


@functools.lru_cache(None)
def bg(key):
    rnd = random.Random(hash(key) % 1000)
    if key == "corridor":
        return bg_corridor_cold()
    s, c = new()
    if key in ("salon_L", "salon_R"):
        _wall(c, "#3A2418", "#1E120C")
        for x in range(-40, W + 80, 180):
            c.rectangle(x, 980, 160, 900)
            stroke(c, hexc("#5A3A26", 0.6), 6)
        if key == "salon_L":
            bosphorus_window(c, -120, 160, 560, 1100, warm=True)
        else:
            bosphorus_window(c, 640, 120, 560, 1150, warm=True)
            # a vase of white lilies on the sideboard, left
            c.rectangle(-20, 1150, 420, 60)
            fill(c, hexc("#2A160C"))
            for k in range(7):
                ellipse(c, 120 + k * 28, 1000 - (k % 3) * 40, 30, 22)
                fill(c, hexc("#F2EEE4", 0.9))
        im = _blur(pil(s))
        s, c = new()
        _bokeh(c, rnd, 9, 640 if key == "salon_L" else 0, 1060 if key == "salon_L" else 420, 60, 480)
        return Image.alpha_composite(im, pil(s).filter(ImageFilter.GaussianBlur(3)))
    if key == "salon_N":  # Nermin at the head of the table: dark wood, chandelier, oil portrait
        _wall(c, "#2E1A12", "#140A06")
        for x in range(-60, W + 80, 220):
            c.rectangle(x, 200, 200, 1700)
            stroke(c, hexc("#4A2C1A", 0.7), 8)
        c.rectangle(620, 260, 420, 560)
        fill(c, hexc("#6A4A1E"))
        c.rectangle(650, 290, 360, 500)
        fill(c, hexc("#3A3428"))
        ellipse(c, 830, 500, 90, 120)
        fill(c, hexc("#5A4A38"))
        im = _blur(pil(s), 18)
        s, c = new()
        _bokeh(c, rnd, 12, 60, 560, 40, 420, "#FFD08A", 26, 46, 0.32)
        return Image.alpha_composite(im, pil(s).filter(ImageFilter.GaussianBlur(3)))
    if key == "salon_S":  # Selin: bright conservatory corner, pastel light, plants
        _wall(c, "#C9B8A6", "#6E5E50")
        bosphorus_window(c, 520, 100, 620, 1250, warm=True)
        for k in range(9):
            ellipse(c, 60 + k * 50, 1250 - (k % 4) * 90, 70, 36)
            fill(c, hexc("#4A6A3A", 0.9))
        im = _blur(pil(s), 18)
        s, c = new()
        _bokeh(c, rnd, 8, 560, 1060, 120, 900, "#FFF2D0", 30, 60, 0.25)
        return Image.alpha_composite(im, pil(s).filter(ImageFilter.GaussianBlur(3)))
    if key == "kitchen":
        _wall(c, "#5A6050", "#2A2C24")
        for y in range(700, 1900, 90):  # tiles
            for x in range(-20, W + 40, 90):
                c.rectangle(x + 3, y + 3, 84, 84)
                fill(c, hexc("#DCD8C8" if (x // 90 + y // 90) % 2 else "#C8D4D0"))
                ellipse(c, x + 45, y + 45, 18, 18)
                fill(c, hexc("#3E6A8A", 0.55))
        for k, x in enumerate((120, 300, 470)):  # copper pots hanging
            ellipse(c, x, 420 + k * 30, 80, 70)
            fill(c, hexc("#B06A3A"))
            ellipse(c, x - 20, 400 + k * 30, 20, 30)
            fill(c, hexc("#E8A070", 0.7))
        c.rectangle(680, 160, 340, 460)  # small window
        fill(c, hexc("#E8F0D8"))
        im = _blur(pil(s), 16)
        s, c = new()
        _bokeh(c, rnd, 6, 660, 1040, 140, 620, "#F2F8E0", 30, 50, 0.3)
        return Image.alpha_composite(im, pil(s).filter(ImageFilter.GaussianBlur(3)))
    if key == "sepia_room":  # 22 years ago: rainy window
        _wall(c, "#8A7C66", "#4A4236")
        c.rectangle(560, 200, 480, 900)
        fill(c, hexc("#C8C0B0"))
        for x in (560, 800, 1040):
            c.move_to(x, 200)
            c.line_to(x, 1100)
            stroke(c, hexc("#3A3026"), 16)
        for y in (200, 650, 1100):
            c.move_to(560, y)
            c.line_to(1040, y)
            stroke(c, hexc("#3A3026"), 16)
        for _ in range(60):  # drops on the glass
            x, y = 570 + rnd.random() * 460, 210 + rnd.random() * 880
            ellipse(c, x, y, 4, 6)
            fill(c, hexc("#F2EEE4", 0.6))
        return _blur(pil(s), 10)
    raise KeyError(key)


# ------------------------------------------------------------------ hands
def hand(c, skin, shade, nails=None, curl=0.0, ring=False, spread=1.0):
    """Back of a right hand, wrist at (0,0), fingers pointing +x. curl 0..1 bends the fingers down (grip)."""
    sk, sh = hexc(skin), hexc(shade)
    # palm
    c.move_to(0, -40)
    c.curve_to(40, -50, 90, -50, 112, -40)
    c.curve_to(124, -10, 124, 20, 112, 44)
    c.curve_to(80, 54, 40, 52, 0, 40)
    c.close_path()
    fill(c, sk)
    fingers = [(-30, 92, 20), (-10, 104, 21), (12, 98, 20), (32, 78, 18)]
    for k, (y, L, w) in enumerate(fingers):
        y *= spread
        L2 = L * (1 - 0.45 * curl)
        c.save()
        c.translate(106, y)
        c.rotate(0.06 * (k - 1.5) * spread + curl * 0.5)
        c.move_to(0, -w / 2)
        c.line_to(L2 - w / 2, -w / 2)
        c.arc(L2 - w / 2, 0, w / 2, -math.pi / 2, math.pi / 2)
        c.line_to(0, w / 2)
        c.close_path()
        fill(c, sk)
        for jx in (L2 * 0.38, L2 * 0.7):  # knuckle creases
            c.move_to(jx, -w / 3)
            c.curve_to(jx + 2, -2, jx + 2, 2, jx, w / 3)
            stroke(c, hexc(shade, 0.5), 1.6)
        if nails:
            c.move_to(L2 - w * 0.9, -w * 0.32)
            c.line_to(L2 - w * 0.45, -w * 0.32)
            c.arc(L2 - w * 0.45, 0, w * 0.32, -math.pi / 2, math.pi / 2)
            c.line_to(L2 - w * 0.9, w * 0.32)
            c.close_path()
            fill(c, hexc(nails))
            ellipse(c, L2 - w * 0.55, -w * 0.12, 3, 2)
            fill(c, hexc("#FFFFFF", 0.6))
        if ring and k == 2:
            c.rectangle(L2 * 0.2, -w / 2 - 2, 9, w + 4)
            fill(c, hexc("#E8C25A"))
            ellipse(c, L2 * 0.2 + 4, -w / 2 - 4, 7, 7)
            fill(c, hexc("#C83040"))
        c.restore()
    # thumb
    c.save()
    c.translate(40, -40)
    c.rotate(-0.9 + curl * 0.4)
    c.move_to(0, -14)
    c.line_to(62, -12)
    c.arc(62, 0, 12, -math.pi / 2, math.pi / 2)
    c.line_to(0, 14)
    c.close_path()
    fill(c, sk)
    c.restore()
    # tendons + shade toward the little finger
    for y in (-22, 0, 22):
        c.move_to(16, y * 0.8)
        c.line_to(96, y)
        stroke(c, hexc(shade, 0.25), 2)
    c.move_to(0, 40)
    c.curve_to(40, 52, 80, 54, 112, 44)
    stroke(c, sh, 3)


def forearm(c, skin, sleeve, cuff=None, length=520):
    c.rectangle(-length, -46, length, 92)
    fill(c, hexc(skin))
    c.rectangle(-length - 400, -62, 400 + length - 120, 124)
    fill(c, hexc(sleeve))
    if cuff:
        c.rectangle(-150, -62, 34, 124)
        fill(c, hexc(cuff))


def bracelet(c, x, y, rx=58, ry=72, glint=0.0, tilt=0.0):
    """Gold bangle seen around a wrist: front half drawn here (call after the arm)."""
    c.save()
    c.translate(x, y)
    c.rotate(tilt)
    g = cairo.LinearGradient(-rx, -ry, rx, ry)
    for t, col in ((0, "#8A5A14"), (0.3, "#F6D77A"), (0.45, "#FFF3C0"), (0.6, "#D9A63A"), (1, "#7A4E12")):
        g.add_color_stop_rgb(t, *hexc(col)[:3])
    c.save()
    c.scale(0.32, 1)
    c.arc(0, 0, ry, -math.pi / 2, math.pi / 2)
    c.restore()
    c.set_line_width(22)
    c.set_source(g)
    c.stroke()
    c.save()
    c.scale(0.32, 1)
    c.arc(0, 0, ry, -math.pi / 2, math.pi / 2)
    c.restore()
    stroke(c, hexc("#5A3A0A", 0.5), 2)
    if glint > 0:
        r = 26 * glint
        c.translate(14, -ry * 0.55)
        for ang in (0, math.pi / 2):
            c.save()
            c.rotate(ang + 0.3)
            c.move_to(-r, 0)
            c.curve_to(-3, -3, -3, -3, 0, -r * 0.18)
            c.curve_to(3, -3, 3, -3, r, 0)
            c.curve_to(3, 3, 3, 3, 0, r * 0.18)
            c.curve_to(-3, 3, -3, 3, -r, 0)
            fill(c, hexc("#FFFFFF", 0.95))
            c.restore()
    c.restore()


Z_SKIN, Z_SHADE, Z_SLEEVE = "#E7B28C", "#B9785A", "#4E6378"
N_SKIN, N_SHADE, N_SLEEVE = "#EDC3A4", "#A86E5A", "#6E1626"
K_SKIN, K_SHADE = "#D9A27C", "#A06848"


def _table_bg(c, cloth="#EFE9DE"):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *hexc(cloth)[:3])
    g.add_color_stop_rgb(1, *mix(cloth, "#8A7A66", 0.5)[:3])
    c.set_source(g)
    c.paint()
    for y in range(0, H, 140):  # faint damask stripes
        c.rectangle(0, y, W, 4)
        fill(c, hexc("#D8CCB8", 0.5))


def _grade_warm(im, k=1.0):
    a = np.asarray(im.convert("RGB")).astype(np.float32) / 255
    a = a * np.array([1.05, 0.98, 0.9], np.float32) + np.array([0.03, 0.015, 0], np.float32) * k
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert("RGBA")


# ------------------------------------------------------------------ inserts
def insert_tea(u):
    """Tea poured into a tulip glass on a saucer; level rises, steam."""
    s, c = new()
    _table_bg(c)
    im = _blur(pil(s), 6)
    s, c = new()
    cx, base = W / 2, 1400
    ellipse(c, cx, base + 40, 300, 60)  # saucer
    fill(c, hexc("#F6F2EA"))
    ellipse(c, cx, base + 34, 300, 54)
    stroke(c, hexc("#C9A64A"), 6)
    ellipse(c, cx, base + 40, 150, 26)
    fill(c, hexc("#E2DCCF"))

    def glass_path(k):
        k.move_to(cx - 120, base - 520)
        k.curve_to(cx - 150, base - 330, cx - 60, base - 260, cx - 70, base - 170)
        k.curve_to(cx - 80, base - 80, cx - 110, base - 20, cx - 100, base + 20)
        k.line_to(cx + 100, base + 20)
        k.curve_to(cx + 110, base - 20, cx + 80, base - 80, cx + 70, base - 170)
        k.curve_to(cx + 60, base - 260, cx + 150, base - 330, cx + 120, base - 520)
        k.close_path()

    level = base + 20 - (60 + 440 * min(1, u * 1.15))
    c.save()
    glass_path(c)
    c.clip()
    c.rectangle(0, level, W, H)
    g = cairo.LinearGradient(cx - 150, 0, cx + 150, 0)
    g.add_color_stop_rgb(0, *hexc("#6A1A0A")[:3])
    g.add_color_stop_rgb(0.5, *hexc("#B8401A")[:3])
    g.add_color_stop_rgb(1, *hexc("#5A1408")[:3])
    c.set_source(g)
    c.fill()
    ellipse(c, cx, level, 150, 14)
    fill(c, hexc("#D86A30", 0.8))
    c.restore()
    glass_path(c)
    fill(c, hexc("#FFFFFF", 0.10), keep=True)
    stroke(c, hexc("#FFFFFF", 0.65), 4)
    c.move_to(cx - 96, base - 470)
    c.curve_to(cx - 120, base - 330, cx - 50, base - 270, cx - 56, base - 190)
    stroke(c, hexc("#FFFFFF", 0.55), 8)
    ellipse(c, cx, base - 520, 120, 18)
    stroke(c, hexc("#FFFFFF", 0.7), 4)
    if u < 0.9:  # the stream from the teapot spout (top right)
        sx, sy = cx + 260, 120
        c.move_to(sx, sy)
        c.curve_to(sx - 40, sy + 200, cx + 20, 400, cx + 10, level)
        stroke(c, hexc("#B8401A", 0.95), 14 * (1 - u * 0.6))
        c.save()
        c.translate(sx + 60, 60)
        c.rotate(0.5)
        c.rectangle(-60, -40, 260, 80)
        fill(c, hexc("#E8E2D6"))
        c.restore()
    for k in range(3):  # steam
        ph = u * 3 + k * 0.33
        y0 = base - 560 - (ph % 1) * 320
        a = 0.25 * math.sin(math.pi * (ph % 1))
        c.move_to(cx - 30 + k * 30, y0 + 120)
        c.curve_to(cx - 80 + k * 30, y0 + 60, cx + 20 + k * 30, y0 + 20, cx - 20 + k * 30, y0 - 60)
        stroke(c, hexc("#FFFFFF", a), 16)
    lay = pil(s).filter(ImageFilter.GaussianBlur(0.6))
    return _grade_warm(Image.alpha_composite(im, lay))


def insert_wrist(u, pull=0.0, nermin_hand=0.0):
    """Zehra's wrist with the bracelet (sleeve from the left). pull 0..1 slides the bracelet off toward the hand,
    nermin_hand 0..1 brings Nermin's red-nailed hand in from the top right."""
    s, c = new()
    _table_bg(c)
    im = _blur(pil(s), 10)
    s, c = new()
    c.save()
    c.translate(330 + 30 * u, 1000)
    c.rotate(-0.12)
    c.scale(2.7, 2.7)
    forearm(c, Z_SKIN, Z_SLEEVE, cuff="#F2EEE8", length=300)
    c.save()
    c.translate(-10, 0)
    hand(c, Z_SKIN, Z_SHADE, curl=0.15)
    c.restore()
    bx = -40 + pull * 170
    bracelet(c, bx, 0, ry=66 + pull * 6, glint=max(0, math.sin(math.pi * min(1, u * 1.4))), tilt=0.0)
    c.restore()
    if nermin_hand > 0:
        c.save()
        k = nermin_hand
        c.translate(1500 - 760 * k + pull * 160, 560 + 300 * k)
        c.rotate(2.35)
        c.scale(2.5, 2.5)
        forearm(c, N_SKIN, N_SLEEVE, length=200)
        hand(c, N_SKIN, N_SHADE, nails="#A01828", curl=0.55, ring=True)
        c.restore()
    return _grade_warm(Image.alpha_composite(im, pil(s)))


def insert_glass(u, hit=0.45):
    """A tea glass falls and shatters on the parquet; tea splashes."""
    s, c = new()
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *hexc("#5A3A22")[:3])
    g.add_color_stop_rgb(1, *hexc("#2A180E")[:3])
    c.set_source(g)
    c.paint()
    for x in range(-200, W + 200, 120):  # parquet
        c.move_to(x, 0)
        c.line_to(x + 300, H)
        stroke(c, hexc("#3A2414", 0.8), 5)
    im = _blur(pil(s), 4)
    s, c = new()
    cx, fy = W / 2, 1300
    rnd = random.Random(4)
    if u < hit:
        f = u / hit
        y = 200 + (fy - 260) * f * f
        c.save()
        c.translate(cx, y)
        c.rotate(f * 2.2)
        c.scale(1.6, 1.6)
        c.move_to(-60, -140)
        c.curve_to(-74, -60, -30, -30, -36, 20)
        c.curve_to(-40, 60, -54, 100, -50, 120)
        c.line_to(50, 120)
        c.curve_to(54, 100, 40, 60, 36, 20)
        c.curve_to(30, -30, 74, -60, 60, -140)
        c.close_path()
        fill(c, hexc("#FFFFFF", 0.18), keep=True)
        stroke(c, hexc("#FFFFFF", 0.8), 4)
        c.rectangle(-48, -20, 96, 140)
        fill(c, hexc("#B8401A", 0.85))
        c.restore()
        for k in range(int(10 * f)):  # drops trailing
            ellipse(c, cx + rnd.uniform(-30, 30), y - 160 - k * 40, 6, 9)
            fill(c, hexc("#B8401A", 0.7))
    else:
        f = min(1, (u - hit) / (1 - hit))
        e = 1 - (1 - f) ** 3
        ellipse(c, cx, fy, 120 + 260 * e, 30 + 60 * e)  # tea puddle
        fill(c, hexc("#8A2A10", 0.85))
        ellipse(c, cx - 40, fy - 10, 60 + 120 * e, 10 + 20 * e)
        fill(c, hexc("#D86A30", 0.5))
        for k in range(26):  # shards
            a = rnd.uniform(0, 2 * math.pi)
            d = rnd.uniform(80, 520) * e
            x, y = cx + math.cos(a) * d, fy + math.sin(a) * d * 0.35 - (1 - f) * 120 * math.sin(math.pi * e)
            c.save()
            c.translate(x, y)
            c.rotate(a + f * 3)
            sz = rnd.uniform(14, 40)
            c.move_to(-sz, 0)
            c.line_to(0, -sz * 0.6)
            c.line_to(sz * 0.8, sz * 0.3)
            c.close_path()
            fill(c, hexc("#FFFFFF", 0.35), keep=True)
            stroke(c, hexc("#FFFFFF", 0.9), 2.5)
            c.restore()
        for k in range(18):  # splash droplets
            a = rnd.uniform(math.pi, 2 * math.pi)
            d = rnd.uniform(100, 380) * e
            ellipse(c, cx + math.cos(a) * d, fy + math.sin(a) * d * (1 - f) * 1.2, 7, 7)
            fill(c, hexc("#C8501E", 0.9 * (1 - f)))
    return _grade_warm(Image.alpha_composite(im, pil(s)))


def insert_hands(u):
    """Among the shards, Kaan's hand (left, white cuff) and Zehra's (right, blue sleeve) reach and touch."""
    base = insert_glass(1.0)
    s, c = new()
    k = 1 - (1 - min(1, u * 1.6)) ** 2
    c.save()
    c.translate(-380 + 420 * k, 1150)
    c.rotate(-0.15)
    c.scale(2.3, 2.3)
    forearm(c, K_SKIN, "#F1EEE8", cuff="#FFFFFF", length=260)
    hand(c, K_SKIN, K_SHADE, curl=0.1)
    c.restore()
    c.save()
    c.translate(W + 380 - 420 * k, 1270)
    c.rotate(math.pi + 0.12)
    c.scale(2.1, -2.1)
    forearm(c, Z_SKIN, Z_SLEEVE, cuff="#F2EEE8", length=260)
    hand(c, Z_SKIN, Z_SHADE, curl=0.1)
    c.restore()
    if u > 0.6:  # a warm glow where they touch
        a = min(1, (u - 0.6) / 0.25)
        c.set_source(radial(c, W / 2, 1220, 260, "#FFD8A0", 0.35 * a, 0))
        c.arc(W / 2, 1220, 260, 0, 2 * math.pi)
        c.fill()
    return Image.alpha_composite(base, pil(s))


def insert_bracelet_drop(u, hit=0.35):
    """The bangle is tossed onto the breakfast table and spins to rest between the tea glasses."""
    s, c = new()
    _table_bg(c)
    for x, y in ((240, 700), (860, 820), (300, 1500)):  # tea glasses, plates
        ellipse(c, x, y, 150, 40)
        fill(c, hexc("#F6F2EA"))
        ellipse(c, x, y - 100, 60, 110)
        fill(c, hexc("#B8401A", 0.75))
    im = _blur(pil(s), 12)
    s, c = new()
    cx, cy = W / 2 + 40, 1120
    if u < hit:
        f = u / hit
        y = 200 + (cy - 200) * f * f
        sc = 0.7 + 0.3 * f
    else:
        f = (u - hit) / (1 - hit)
        y = cy - 60 * abs(math.sin(f * 3 * math.pi)) * (1 - f)
        sc = 1.0
    ellipse(c, cx, cy + 40, 220 * sc, 60 * sc)
    src(c, (0, 0, 0, 0.25))
    c.fill()
    for k in range(18, 0, -1):
        t = k / 18
        ellipse(c, cx, y + k, 220 * sc, 82 * sc)
        ellipse(c, cx, y + k, 180 * sc, 58 * sc)
        c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
        src(c, mix("#8A5A14", "#D9A63A", 1 - t))
        c.fill()
    ellipse(c, cx, y, 220 * sc, 82 * sc)
    ellipse(c, cx, y, 180 * sc, 58 * sc)
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    g = cairo.LinearGradient(cx - 220, 0, cx + 220, 0)
    for t, col in ((0, "#9A6A1C"), (0.3, "#F6D77A"), (0.45, "#FFF3C0"), (0.6, "#D9A63A"), (1, "#7A4E12")):
        g.add_color_stop_rgb(t, *hexc(col)[:3])
    c.set_source(g)
    c.fill()
    c.set_fill_rule(cairo.FILL_RULE_WINDING)
    return _grade_warm(Image.alpha_composite(im, pil(s)))


def insert_belly(u):
    """Sepia: young Nazlı's hand resting on her belly (maid's dress)."""
    s, c = new()
    _wall(c, "#8A7C66", "#4A4236")
    c.move_to(-100, 300)
    c.curve_to(200, 260, 880, 260, 1180, 300)
    c.line_to(1180, H)
    c.line_to(-100, H)
    c.close_path()
    fill(c, hexc("#4E6378"))
    ellipse(c, W / 2 + 60, 1150, 520, 560)  # the belly's soft roundness
    fill(c, hexc("#5A7088"))
    c.save()
    c.translate(140, 1160 - 30 * math.sin(u * math.pi))
    c.rotate(-0.12)
    c.scale(2.6, 2.6)
    forearm(c, Z_SKIN, Z_SLEEVE, cuff="#F2EEE8", length=180)
    hand(c, Z_SKIN, Z_SHADE, curl=0.05, spread=1.1)
    c.restore()
    return sepia(pil(s), seed=int(u * 50))


def insert_door(u, closing=False, figure=True):
    """Sepia: the yalı's big door at dawn in the rain. closing: the two leaves shut on a sliver of light."""
    if not closing:
        im = _door_base(figure)
        return sepia(im.transform(im.size, Image.AFFINE, _zoom(1.0 + 0.06 * u, W / 2, 900)), seed=int(u * 50))
    s, c = new()
    _wall(c, "#2A2018", "#120C08")
    gap = max(0, 220 * (1 - min(1, u * 1.25)))
    c.rectangle(W / 2 - gap / 2, 300, gap, 1500)
    c.set_source(radial(c, W / 2, 1000, 700, "#FFF2D0", 1.0, 0.6))
    c.fill()
    if gap > 20:  # a woman's silhouette inside, pushing the door
        c.rectangle(W / 2 - gap / 2, 300, gap, 1500)
        c.clip()
        ellipse(c, W / 2 + 30, 820, 70, 86)
        fill(c, hexc("#1A120C"))
        ellipse(c, W / 2 + 40, 720, 64, 50)
        fill(c, hexc("#1A120C"))
        c.rectangle(W / 2 - 80, 900, 230, 900)
        fill(c, hexc("#1A120C"))
        c.reset_clip()
    for x in (W / 2 - gap / 2, W / 2 + gap / 2):  # leaf edges
        c.move_to(x, 300)
        c.line_to(x, 1800)
        stroke(c, hexc("#0A0604"), 10)
    return sepia(pil(s), seed=int(u * 50))


@functools.lru_cache(None)
def _door_base(figure):
    s, c = new()
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *hexc("#BFB4A0")[:3])
    g.add_color_stop_rgb(1, *hexc("#6E6656")[:3])
    c.set_source(g)
    c.paint()
    c.rectangle(80, 200, 920, 1500)
    fill(c, hexc("#8A7C66"))
    for y in range(240, 1700, 46):
        c.move_to(80, y)
        c.line_to(1000, y)
        stroke(c, hexc("#6E624E", 0.6), 3)
    c.rectangle(290, 560, 500, 1140)
    fill(c, hexc("#3A2E22"))
    c.move_to(290, 560)
    c.arc(540, 560, 250, math.pi, 2 * math.pi)
    fill(c, hexc("#3A2E22"))
    c.move_to(540, 330)
    c.line_to(540, 1700)
    stroke(c, hexc("#1E160E"), 8)
    for x in (360, 470, 610, 720):
        for y in (700, 1000, 1300):
            ellipse(c, x, y, 10, 10)
            fill(c, hexc("#1E160E"))
    ellipse(c, 505, 1120, 14, 14)
    ellipse(c, 575, 1120, 14, 14)
    fill(c, hexc("#B8A070"))
    for k in range(3):
        c.rectangle(200 - k * 50, 1700 + k * 40, 680 + k * 100, 40)
        fill(c, hexc("#9A8E78" if k % 2 == 0 else "#8A7E68"))
    if figure:
        ST_draw_mother(c)
    return pil(s)


def ST_draw_mother(c):
    """The young mother from behind with her suitcase (same as the style test)."""
    coat, coat_d, hair = "#B6A68A", "#8E7E64", "#2A2018"
    c.save()
    c.translate(520, 1150)
    c.scale(1.45, 1.45)
    for x in (-38, 38):
        c.move_to(x, 290)
        c.line_to(x * 1.1, 400)
        stroke(c, hexc("#3A3026"), 24)
        ellipse(c, x * 1.12, 406, 20, 10)
        fill(c, hexc("#1E1810"))
    c.move_to(-60, -92)
    c.curve_to(-96, -90, -112, -70, -114, -36)
    c.curve_to(-118, 60, -122, 200, -132, 310)
    c.line_to(132, 310)
    c.curve_to(122, 200, 118, 60, 114, -36)
    c.curve_to(112, -70, 96, -90, 60, -92)
    c.close_path()
    fill(c, hexc(coat))
    c.move_to(0, -20)
    c.line_to(0, 310)
    stroke(c, hexc(coat_d), 3)
    c.rectangle(-100, 96, 200, 18)
    fill(c, hexc(coat_d))
    c.move_to(-106, -40)
    c.curve_to(-122, 60, -124, 140, -118, 210)
    stroke(c, hexc(coat_d), 30)
    c.move_to(106, -40)
    c.curve_to(128, 60, 140, 150, 150, 214)
    stroke(c, hexc(coat_d), 30)
    ellipse(c, 152, 226, 15, 17)
    fill(c, hexc("#C9B08A"))
    c.rectangle(80, 236, 170, 128)
    fill(c, hexc("#6A4E34"))
    c.rectangle(80, 236, 170, 128)
    stroke(c, hexc("#2A2018"), 4)
    for x in (110, 220):
        c.move_to(x, 236)
        c.line_to(x, 364)
        stroke(c, hexc("#4A3422"), 6)
    c.rectangle(140, 222, 50, 16)
    stroke(c, hexc("#2A2018"), 5)
    ellipse(c, 0, -150, 46, 56)
    fill(c, hexc(hair))
    c.move_to(-46, -160)
    c.curve_to(-52, -110, -60, -80, -66, -52)
    c.curve_to(-40, -40, -20, -58, 0, -46)
    c.curve_to(20, -58, 40, -40, 66, -52)
    c.curve_to(60, -80, 52, -110, 46, -160)
    c.close_path()
    fill(c, hexc(hair))
    c.restore()


def _zoom(z, cx, cy):
    """PIL affine data for a zoom by z around (cx, cy)."""
    return (1 / z, 0, cx - cx / z, 0, 1 / z, cy - cy / z)


def sepia(im, seed=0, label=True, rain=True):
    a = np.asarray(im.convert("L")).astype(np.float32) / 255
    sep = np.stack([a * 1.0 + 0.06, a * 0.86 + 0.04, a * 0.66], -1)
    rng = np.random.default_rng(seed)
    sep += rng.normal(0, 16 / 255, (H, W, 1)).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.46) / (H * 0.62)) ** 2)
    sep *= (1 - 0.85 * np.clip(d - 0.35, 0, 1) ** 1.6)[..., None]
    out = Image.fromarray((np.clip(sep, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    s, c = new()
    rnd = random.Random(seed)
    if rain:
        for _ in range(200):
            x, y = rnd.random() * W, rnd.random() * H
            c.move_to(x, y)
            c.line_to(x - 10, y + 50)
            stroke(c, (1, 1, 1, 0.16), 2)
    for _ in range(5):
        x = rnd.random() * W
        c.move_to(x, 0)
        c.line_to(x + rnd.uniform(-6, 6), H)
        stroke(c, (1, 1, 0.95, 0.1 + rnd.random() * 0.12), 1.5)
    if label:
        c.save()
        c.translate(W / 2, 200)
        c.rotate(-0.025)
        c.rectangle(-230, -56, 460, 100)
        fill(c, hexc("#EDE4CC", 0.94))
        font(c, "Special Elite", 58)
        e = c.text_extents("22 YIL ÖNCE")
        c.move_to(-e.x_advance / 2, 18)
        c.text_path("22 YIL ÖNCE")
        fill(c, hexc("#2A2018"))
        c.restore()
    return Image.alpha_composite(out, pil(s))


# ------------------------------------------------------------------ cards
def title_card(u, ep="1 .  B Ö L Ü M", sub=None):
    from episodes.kimse_bilmeyecek.style_test import frame_title
    im = _title_base()
    if sub:
        s, c = new()
        font(c, "Special Elite", 54)
        e = c.text_extents(sub)
        c.move_to(W / 2 - e.x_advance / 2, 1080)
        c.text_path(sub)
        fill(c, hexc("#E8D8A8"))
        im = Image.alpha_composite(im, pil(s))
    return im


@functools.lru_cache(None)
def _title_base():
    from episodes.kimse_bilmeyecek.style_test import frame_title
    return frame_title().convert("RGBA")


@functools.lru_cache(None)
def end_card():
    s, c = new()
    c.set_source_rgb(*hexc("#06070B")[:3])
    c.paint()
    font(c, "Playfair Display", 96, True)
    for k, line in enumerate(("KİMSE", "BİLMEYECEK")):
        e = c.text_extents(line)
        y = 780 + k * 110
        g = cairo.LinearGradient(0, y - 96, 0, y)
        g.add_color_stop_rgb(0, *hexc("#F6E2A8")[:3])
        g.add_color_stop_rgb(1, *hexc("#8A6420")[:3])
        c.move_to(W / 2 - e.x_advance / 2, y)
        c.text_path(line)
        c.set_source(g)
        c.fill()
    c.move_to(W / 2 - 120, 960)
    c.line_to(W / 2 + 120, 960)
    stroke(c, hexc("#C9A45A", 0.7), 2)
    font(c, "Special Elite", 58)
    t = "2. BÖLÜM YARIN"
    e = c.text_extents(t)
    c.move_to(W / 2 - e.x_advance / 2, 1060)
    c.text_path(t)
    fill(c, hexc("#E8D8A8"))
    font(c, "Inter SemiBold", 40)
    t = "Takip et, kaçırma."
    e = c.text_extents(t)
    c.move_to(W / 2 - e.x_advance / 2, 1160)
    c.text_path(t)
    fill(c, hexc("#9A9AA8"))
    return pil(s)
