"""Style test frames for the Turkish drama series 'Kimse Bilmeyecek' (cinematic flat illustration).

usage: python -m episodes.kimse_bilmeyecek.style_test  -> output/kimse_bilmeyecek/style/*.png + sheet.jpg
"""
import math
import os
import random

import cairo
import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "output", "kimse_bilmeyecek", "style")
W, H = 1080, 1920


# ---------------------------------------------------------------- basics
def hexc(h, a=1.0):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (a,)


def mix(a, b, t):
    a, b = hexc(a), hexc(b)
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(3)) + (1.0,)


def new(w=W, h=H):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    return s, cairo.Context(s)


def pil(s):
    s.flush()
    return Image.frombuffer("RGBA", (s.get_width(), s.get_height()), bytes(s.get_data()), "raw", "BGRa", 0, 1).copy()


def src(c, col):
    c.set_source_rgba(*col)


def fill(c, col, keep=False):
    src(c, col)
    c.fill_preserve() if keep else c.fill()


def stroke(c, col, w, keep=False):
    src(c, col)
    c.set_line_width(w)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.stroke_preserve() if keep else c.stroke()


def ellipse(c, x, y, rx, ry):
    c.save()
    c.translate(x, y)
    c.scale(rx, ry)
    c.arc(0, 0, 1, 0, 2 * math.pi)
    c.restore()


def radial(c, x, y, r, col, a0=1.0, a1=0.0):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    cc = hexc(col)
    g.add_color_stop_rgba(0, cc[0], cc[1], cc[2], a0)
    g.add_color_stop_rgba(1, cc[0], cc[1], cc[2], a1)
    return g


def to_cairo(im):
    a = np.asarray(im.convert("RGBA")).astype(np.float32)
    al = a[..., 3:4] / 255
    pm = np.concatenate([a[..., 2:3] * al, a[..., 1:2] * al, a[..., 0:1] * al, a[..., 3:4]], -1)
    buf = bytearray(np.ascontiguousarray(pm.astype(np.uint8)).tobytes())
    return cairo.ImageSurface.create_for_data(buf, cairo.FORMAT_ARGB32, im.width, im.height, im.width * 4), buf


def _blur_premul(surf, r):
    """Gaussian blur on cairo's premultiplied BGRA data (no dark halos at the edges)."""
    surf.flush()
    w, h = surf.get_width(), surf.get_height()
    a = np.frombuffer(surf.get_data(), np.uint8).reshape(h, surf.get_stride() // 4, 4)[:, :w]
    out = np.stack([np.asarray(Image.fromarray(np.ascontiguousarray(a[..., i])).filter(ImageFilter.GaussianBlur(r)))
                    for i in range(4)], -1)
    buf = bytearray(np.ascontiguousarray(out).tobytes())
    return cairo.ImageSurface.create_for_data(buf, cairo.FORMAT_ARGB32, w, h, w * 4), buf


def soft(c, draw, blur, clip=None):
    """Draw with the current transform on a scratch layer, gaussian-blur it, paint it back (optionally clipped)."""
    tgt = c.get_target()
    s2 = cairo.ImageSurface(cairo.FORMAT_ARGB32, tgt.get_width(), tgt.get_height())
    c2 = cairo.Context(s2)
    c2.set_matrix(c.get_matrix())
    draw(c2)
    surf, buf = _blur_premul(s2, blur)
    c.save()
    if clip:
        clip(c)
        c.clip()
    m = c.get_matrix()
    c.identity_matrix()
    c.set_source_surface(surf, 0, 0)
    c.paint()
    c.set_matrix(m)
    c.restore()


def font(c, family, size, bold=False):
    c.select_font_face(family, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)


# ---------------------------------------------------------------- post
def grade(im, lift=(0, 0, 0), gain=(1, 1, 1), grain=7, vignette=0.55, seed=1):
    a = np.asarray(im.convert("RGB")).astype(np.float32) / 255
    a = a * np.array(gain, np.float32) + np.array(lift, np.float32)
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.sqrt(((xx - w / 2) / (w * 0.62)) ** 2 + ((yy - h * 0.46) / (h * 0.62)) ** 2)
    a *= (1 - vignette * np.clip(d - 0.35, 0, 1) ** 1.6)[..., None]
    rng = np.random.default_rng(seed)
    a += rng.normal(0, grain / 255, (h, w, 1)).astype(np.float32)
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def subtitle(im, text, y=1470, speaker=None, col="#FFFFFF"):
    s, c = new()
    g = cairo.LinearGradient(0, y - 300, 0, H)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(0.45, 0, 0, 0, 0.5)
    g.add_color_stop_rgba(1, 0, 0, 0, 0.6)
    c.rectangle(0, y - 300, W, H)
    c.set_source(g)
    c.fill()
    font(c, "Inter SemiBold", 50)
    e = c.text_extents(text)
    x = W / 2 - e.x_advance / 2
    if speaker:
        font(c, "Inter", 30, True)
        se = c.text_extents(speaker)
        c.move_to(W / 2 - se.x_advance / 2, y - 62)
        c.text_path(speaker)
        stroke(c, (0, 0, 0, 0.55), 6, keep=True)
        fill(c, hexc(col, 1.0))
        font(c, "Inter SemiBold", 50)
    for k in range(6, 0, -1):
        c.move_to(x, y + 3)
        c.text_path(text)
        stroke(c, (0, 0, 0, 0.09), k * 3)
    c.move_to(x, y)
    c.text_path(text)
    fill(c, hexc("#FFFFFF"))
    return Image.alpha_composite(im.convert("RGBA"), pil(s))


# ---------------------------------------------------------------- faces
SKIN = {"zehra": ("#E7B28C", "#B9785A"), "nermin": ("#EDC3A4", "#B98068")}


def head_path(c, jaw=1.0):
    c.move_to(0, -178)
    c.curve_to(96, -178, 136, -112, 136, -22)
    c.curve_to(136, 50, 116 * jaw, 108, 66 * jaw, 150)
    c.curve_to(38, 176, -38, 176, -66 * jaw, 150)
    c.curve_to(-116 * jaw, 108, -136, 50, -136, -22)
    c.curve_to(-136, -112, -96, -178, 0, -178)
    c.close_path()


def eye(c, x, side, mood, iris="#5A3A24", lid_col="#2A1814"):
    """side -1 = left eye (viewer's left), +1 right."""
    open_ = {"fear": 1.25, "cold": 0.62, "sad": 0.9, "calm": 0.85}.get(mood, 1.0)
    w, h = 64, 30 * open_
    y = 0
    c.save()
    c.translate(x, y)
    # socket shadow
    ellipse(c, 0, -6, 52, 30)
    src(c, (0.45, 0.2, 0.18, 0.10))
    c.fill()
    # white
    c.move_to(-w / 2, 2)
    c.curve_to(-w / 4, -h, w / 4, -h, w / 2, -2 * side * 0 - 2)
    c.curve_to(w / 4, h * 0.75, -w / 4, h * 0.75, -w / 2, 2)
    c.close_path()
    c.save()
    c.clip_preserve()
    fill(c, hexc("#F6EEE6"))
    ix, iy = 2 * side * 0, 2 if mood != "cold" else 6
    ellipse(c, ix, iy, 19, 20)
    g = cairo.RadialGradient(ix, iy - 4, 2, ix, iy, 20)
    a, b = hexc(iris), mix(iris, "#000000", 0.45)
    g.add_color_stop_rgb(0, *[min(1, v * 1.35) for v in a[:3]])
    g.add_color_stop_rgb(1, *b[:3])
    c.set_source(g)
    c.fill()
    ellipse(c, ix, iy, 8, 8.5)
    fill(c, hexc("#120A08"))
    ellipse(c, ix - 6, iy - 7, 4.5, 4.5)
    fill(c, hexc("#FFFFFF", 0.95))
    ellipse(c, ix + 6, iy + 6, 2, 2)
    fill(c, hexc("#FFFFFF", 0.6))
    # upper-lid shadow on the eyeball
    c.rectangle(-w, -h - 4, 2 * w, h * 0.55)
    fill(c, (0.3, 0.15, 0.12, 0.18))
    c.restore()
    c.new_path()
    # lash line (thick, tapered wing outward)
    c.move_to(-w / 2 - 2, 3)
    c.curve_to(-w / 4, -h - 1, w / 4, -h - 1, w / 2 + 2, -1)
    stroke(c, hexc(lid_col), 5.5)
    c.move_to(side * (w / 2 - 2), -2)
    c.line_to(side * (w / 2 + 10), -8)
    stroke(c, hexc(lid_col), 4)
    # lid crease
    c.move_to(-w / 2 + 6, -h - 4)
    c.curve_to(-w / 6, -h - 14, w / 6, -h - 14, w / 2 - 4, -h - 2)
    stroke(c, (0.45, 0.22, 0.18, 0.45), 2.5)
    # lower lid
    c.move_to(-w / 2 + 8, 6)
    c.curve_to(-w / 6, h * 0.8, w / 6, h * 0.8, w / 2 - 6, 3)
    stroke(c, (0.45, 0.22, 0.18, 0.5), 2)
    if mood == "fear":  # wet glint on the lower lid
        c.move_to(-w / 4, h * 0.62)
        c.curve_to(-w / 10, h * 0.74, w / 10, h * 0.74, w / 4, h * 0.6)
        stroke(c, hexc("#FFFFFF", 0.75), 2.5)
    c.restore()


def brow(c, x, side, mood, col):
    c.save()
    c.translate(x, -50)
    rot = {"fear": -0.22, "cold": 0.12, "sad": -0.28}.get(mood, 0.0)
    lift = {"fear": -10, "cold": 4}.get(mood, 0)
    c.rotate(rot * side * -1)
    c.translate(0, lift)
    s = side
    c.move_to(-34 * s, 6)
    c.curve_to(-20 * s, -8, 14 * s, -12, 38 * s, -2 if mood != "cold" else -8)
    c.curve_to(16 * s, -4, -16 * s, 2, -34 * s, 14)
    c.close_path()
    fill(c, hexc(col))
    c.restore()


def mouth(c, mood, lip):
    c.save()
    c.translate(0, 104)
    if mood == "fear":
        c.move_to(-30, 0)
        c.curve_to(-12, -10, 12, -10, 30, 0)
        c.curve_to(14, 18, -14, 18, -30, 0)
        fill(c, hexc("#3A1416"))
        c.move_to(-34, -1)
        c.curve_to(-18, -16, -6, -10, 0, -13)
        c.curve_to(6, -10, 18, -16, 34, -1)
        c.curve_to(14, -6, -14, -6, -34, -1)
        fill(c, hexc(lip))
        c.move_to(-28, 4)
        c.curve_to(-12, 26, 12, 26, 28, 4)
        c.curve_to(12, 14, -12, 14, -28, 4)
        fill(c, mix(lip, "#FFFFFF", 0.08))
        ellipse(c, 6, 15, 8, 3)
        fill(c, hexc("#FFFFFF", 0.3))
    else:  # closed, thin, slightly down at the corners (cold)
        c.move_to(-32, 2)
        c.curve_to(-16, -10, -6, -6, 0, -9)
        c.curve_to(6, -6, 16, -10, 32, 2)
        c.curve_to(14, 0, -14, 0, -32, 2)
        fill(c, hexc(lip))
        c.move_to(-30, 3)
        c.curve_to(-14, 18, 14, 18, 30, 3)
        c.curve_to(14, 4, -14, 4, -30, 3)
        fill(c, mix(lip, "#000000", 0.05))
        c.move_to(-32, 2)
        c.curve_to(-12, 6, 12, 6, 32, 2)
        stroke(c, mix(lip, "#000000", 0.45), 2.5)
        ellipse(c, 6, 10, 8, 2.5)
        fill(c, hexc("#FFFFFF", 0.35))
    c.restore()


def nose(c, shade):
    c.move_to(-4, 18)
    c.curve_to(4, 42, 14, 56, 12, 66)
    stroke(c, hexc(shade, 0.55), 3)
    c.move_to(-14, 72)
    c.curve_to(-8, 78, 8, 78, 16, 70)
    stroke(c, hexc(shade, 0.8), 3.5)
    ellipse(c, -2, 64, 7, 4)
    fill(c, hexc("#FFFFFF", 0.22))


def face_light(c, shade, side=1, amount=0.42, rim="#FFD9A0", jaw=1.0):
    """Soft form shadow on the far side (light from -side), under the brows, nose and chin; soft rim on the lit edge."""
    s = side

    def shadow(k):
        k.move_to(58 * s, -220)
        k.curve_to(96 * s, -100, 52 * s, -10, 84 * s, 60)
        k.curve_to(100 * s, 110, 56 * s, 160, 30 * s, 220)
        k.line_to(240 * s, 220)
        k.line_to(240 * s, -220)
        k.close_path()
        src(k, hexc(shade, amount))
        k.fill()
        # hairline + brow ridge + under-nose + under-lip occlusion
        ellipse(k, 0, -150, 130, 34)
        src(k, hexc(shade, amount * 0.7))
        k.fill()
        for x in (-58, 58):
            ellipse(k, x, -14, 50, 24)
            src(k, hexc(shade, amount * 0.45))
            k.fill()
        ellipse(k, 8 * s, 76, 22, 8)
        ellipse(k, 0, 132, 28, 8)
        src(k, hexc(shade, amount * 0.8))
        k.fill()

    soft(c, shadow, 18, clip=lambda k: head_path(k, jaw))

    def rimlight(k):
        k.save()
        head_path(k, jaw)
        k.clip()
        k.rectangle(-240 if s > 0 else 0, -240, 240, 480)
        k.clip()
        head_path(k, jaw)
        stroke(k, hexc(rim, 0.75), 16)
        k.restore()

    soft(c, rimlight, 6, clip=lambda k: head_path(k, jaw))


def cheeks(c, col="#E07A70", a=0.32):
    for x in (-72, 72):
        c.set_source(radial(c, x, 58, 46, col, a, 0))
        c.arc(x, 58, 46, 0, 2 * math.pi)
        c.fill()


def neck(c, skin, shade):
    def path(k):
        k.move_to(-48, 100)
        k.line_to(-50, 186)
        k.curve_to(-54, 226, -84, 246, -120, 258)
        k.line_to(120, 258)
        k.curve_to(84, 246, 54, 226, 50, 186)
        k.line_to(48, 100)
        k.close_path()

    path(c)
    fill(c, hexc(skin))

    def sh(k):
        k.move_to(-70, 90)
        k.curve_to(-40, 196, 40, 196, 70, 90)
        src(k, hexc(shade, 0.7))
        k.fill()
        k.rectangle(18, 90, 120, 200)
        src(k, hexc(shade, 0.35))
        k.fill()
        k.move_to(-30, 236)  # collarbones
        k.curve_to(-60, 246, -90, 246, -110, 252)
        k.move_to(30, 236)
        k.curve_to(60, 246, 90, 246, 110, 252)
        k.set_line_width(5)
        src(k, hexc(shade, 0.5))
        k.stroke()

    soft(c, sh, 10, clip=path)


def torso_path(c):
    c.move_to(-118, 256)
    c.curve_to(-200, 262, -300, 276, -340, 320)
    c.curve_to(-400, 380, -430, 520, -440, 680)
    c.line_to(440, 680)
    c.curve_to(430, 520, 400, 380, 340, 320)
    c.curve_to(300, 276, 200, 262, 118, 256)
    c.close_path()


def zehra(c, mood="fear", body=None):
    skin, shade = SKIN["zehra"]
    hair, hair_hi = "#2E1C17", "#6A4634"
    # bun + hair mass behind the head (pulled back)
    ellipse(c, 0, -196, 74, 44)
    fill(c, hexc(hair))
    c.move_to(-148, 30)
    c.curve_to(-166, -230, 166, -230, 148, 30)
    c.close_path()
    fill(c, hexc(hair))
    neck(c, skin, shade)
    if body:
        body(c)
    for s in (-1, 1):
        ellipse(c, 136 * s, 12, 18, 34)
        fill(c, hexc(skin))
        ellipse(c, 138 * s, 14, 8, 18)
        fill(c, hexc(shade, 0.45))
    ellipse(c, 136, 44, 6, 6)
    fill(c, hexc("#E2B04A"))
    head_path(c)
    fill(c, hexc(skin))
    face_light(c, shade, side=1, amount=0.42, rim="#FFE2B8")
    c.save()
    head_path(c)
    c.clip()
    cheeks(c)
    c.restore()
    for x, s in ((-58, -1), (58, 1)):
        eye(c, x, s, mood)
        brow(c, x, s, mood, "#2A1A14")
    nose(c, shade)
    mouth(c, mood, "#B8615A")

    # front hair: middle part, swept back over the ears
    def side(k, s):
        k.move_to(0, -124)
        k.curve_to(-30 * s, -128, -70 * s, -122, -100 * s, -108)
        k.curve_to(-124 * s, -96, -132 * s, -72, -134 * s, -40)
        k.curve_to(-138 * s, -10, -128 * s, 6, -122 * s, 14)
        k.curve_to(-150 * s, 0, -158 * s, -40, -156 * s, -90)
        k.curve_to(-150 * s, -176, -80 * s, -216, 0, -210)
        k.close_path()

    for s_ in (-1, 1):
        side(c, s_)
        fill(c, hexc(hair))
    # sheen + warm window rim on the lit side
    c.move_to(-30, -196)
    c.curve_to(-80, -186, -124, -160, -140, -110)
    stroke(c, hexc(hair_hi, 0.9), 8)
    c.move_to(50, -194)
    c.curve_to(92, -180, 120, -160, 134, -120)
    stroke(c, hexc(hair_hi, 0.5), 5)

    def hrim(k):
        k.move_to(-20, -232)
        k.curve_to(-110, -230, -160, -160, -156, -60)
        stroke(k, hexc("#FFD08A", 0.8), 8)

    soft(c, hrim, 5)
    # one loose strand on the cheek (tired, worked all night)



def maid_body(c):
    dress, dshade = "#4E6378", "#33445A"
    torso_path(c)
    fill(c, hexc(dress))

    def sh(k):
        k.move_to(60, 240)
        k.curve_to(120, 400, 80, 520, 140, 700)
        k.line_to(480, 700)
        k.line_to(480, 240)
        src(k, hexc(dshade, 0.75))
        k.fill()

    soft(c, sh, 16, clip=torso_path)
    # white collar (peter pan)
    for s in (-1, 1):
        c.move_to(0, 262)
        c.curve_to(-50 * s, 240, -150 * s, 244, -168 * s, 272)
        c.curve_to(-164 * s, 330, -60 * s, 340, 0, 290)
        c.close_path()
        fill(c, hexc("#F2EEE8"))
        c.move_to(0, 262)
        c.curve_to(-50 * s, 240, -150 * s, 244, -168 * s, 272)
        c.curve_to(-164 * s, 330, -60 * s, 340, 0, 290)
        stroke(c, hexc("#B9B2AA"), 2)
    c.move_to(0, 290)
    c.line_to(0, 680)
    stroke(c, hexc(dshade), 3)
    for y in (380, 450, 520):
        ellipse(c, 14, y, 7, 7)
        fill(c, hexc("#D9D3CA"))


def nermin(c, body=None):
    skin, shade = "#EDC3A4", "#A86E5A"
    hair, hair_hi = "#4A2216", "#7A3E28"
    ellipse(c, 10, -214, 72, 50)  # high bun behind
    fill(c, hexc(hair))
    neck(c, skin, shade)
    if body:
        body(c)
    for s in (-1, 1):
        ellipse(c, 134 * s, 12, 18, 34)
        fill(c, hexc(skin))
        ellipse(c, 136 * s, 14, 8, 18)
        fill(c, hexc(shade, 0.45))
        ellipse(c, 134 * s, 52, 10, 10)
        fill(c, hexc("#F4EFE6"))
        ellipse(c, 131 * s, 49, 3, 3)
        fill(c, hexc("#FFFFFF"))
    head_path(c, jaw=0.94)
    fill(c, hexc(skin))
    face_light(c, "#4A5A7A", side=-1, amount=0.45, rim="#C8DCF8", jaw=0.94)  # cold light from the right
    c.save()
    head_path(c, jaw=0.94)
    c.clip()
    cheeks(c, "#D0706A", 0.18)
    # age lines
    for s in (-1, 1):
        c.move_to(32 * s, 72)
        c.curve_to(48 * s, 90, 50 * s, 104, 44 * s, 122)
        stroke(c, hexc(shade, 0.45), 2.5)
    c.restore()
    for x, s in ((-58, -1), (58, 1)):
        eye(c, x, s, "cold", iris="#3C2A1E", lid_col="#1A0E0C")
        brow(c, x, s, "cold", "#3A1A12")
    nose(c, shade)
    mouth(c, "cold", "#8A1E2C")
    # tight hair, side part, sculpted wave + high bun
    c.move_to(-138, -20)
    c.curve_to(-150, -170, -60, -218, 20, -206)
    c.curve_to(110, -196, 150, -120, 138, -20)
    c.curve_to(128, -62, 96, -104, 36, -118)
    c.curve_to(-30, -92, -110, -84, -138, -20)
    c.close_path()
    fill(c, hexc(hair))
    c.move_to(-110, -110)
    c.curve_to(-70, -170, 0, -190, 60, -170)
    stroke(c, hexc(hair_hi, 0.9), 6)
    c.move_to(-40, -246)
    c.curve_to(-10, -268, 40, -266, 66, -240)
    stroke(c, hexc(hair_hi, 0.8), 5)
    # grey streak
    c.move_to(-20, -200)
    c.curve_to(-70, -180, -110, -130, -124, -70)
    stroke(c, hexc("#B8AFA8", 0.8), 5)


def nermin_body(c):
    dress, dshade = "#6E1626", "#45101A"
    torso_path(c)
    fill(c, hexc(dress))

    def sh(k):
        k.move_to(-60, 240)
        k.curve_to(-120, 400, -80, 520, -140, 700)
        k.line_to(-480, 700)
        k.line_to(-480, 240)
        src(k, hexc(dshade, 0.75))
        k.fill()

    soft(c, sh, 16, clip=torso_path)
    # V neckline showing skin
    c.move_to(-122, 250)
    c.line_to(0, 400)
    c.line_to(122, 250)
    c.close_path()
    fill(c, hexc("#E4B596"))
    c.move_to(-122, 254)
    c.line_to(0, 400)
    c.line_to(122, 254)
    stroke(c, hexc(dshade), 4)
    # pearl necklace
    for k in range(-9, 10):
        t = k / 9
        x, y = t * 96, 236 + 70 * (1 - t * t)
        ellipse(c, x, y, 10, 10)
        fill(c, hexc("#F3EEE4"))
        ellipse(c, x - 3, y - 3, 3, 3)
        fill(c, hexc("#FFFFFF"))
        ellipse(c, x + 2, y + 4, 6, 3)
        fill(c, hexc("#B8B0A6", 0.5))


# ---------------------------------------------------------------- backgrounds
def bosphorus_window(c, x, y, w, h, warm=True):
    c.save()
    c.move_to(x, y + h)
    c.line_to(x, y + w / 2)
    c.arc(x + w / 2, y + w / 2, w / 2, math.pi, 2 * math.pi)
    c.line_to(x + w, y + h)
    c.close_path()
    c.clip()
    g = cairo.LinearGradient(0, y, 0, y + h)
    if warm:
        for t, col in ((0, "#F6D7A0"), (0.45, "#F3E3C4"), (0.62, "#BFD3DD"), (1, "#3F6C8C")):
            g.add_color_stop_rgb(t, *hexc(col)[:3])
    else:
        for t, col in ((0, "#22304A"), (0.6, "#3A4C6A"), (1, "#121A2A")):
            g.add_color_stop_rgb(t, *hexc(col)[:3])
    c.set_source(g)
    c.paint()
    hy = y + h * 0.6
    # opposite shore with a mosque silhouette
    c.move_to(x - 10, hy)
    pts = [(0.0, 0), (0.15, -18), (0.3, -10), (0.42, -26), (0.6, -14), (0.8, -22), (1.0, -8)]
    for px, py in pts:
        c.line_to(x + px * w, hy + py)
    c.line_to(x + w + 10, hy + 6)
    c.line_to(x - 10, hy + 6)
    fill(c, hexc("#8A9AA6" if warm else "#0E1420"))
    mx = x + w * 0.55
    ellipse(c, mx, hy - 26, 26, 20)
    fill(c, hexc("#8A9AA6" if warm else "#0E1420"))
    for dx in (-46, 46):
        c.rectangle(mx + dx - 3, hy - 80, 6, 70)
        fill(c, hexc("#8A9AA6" if warm else "#0E1420"))
        c.move_to(mx + dx - 4, hy - 80)
        c.line_to(mx + dx, hy - 96)
        c.line_to(mx + dx + 4, hy - 80)
        fill(c, hexc("#8A9AA6" if warm else "#0E1420"))
    # sun glitter on water
    rnd = random.Random(3)
    for _ in range(40):
        gx, gy = x + rnd.random() * w, hy + 14 + rnd.random() * (h * 0.35)
        c.rectangle(gx, gy, 10 + rnd.random() * 16, 2.5)
        src(c, hexc("#FFF4D6", 0.8 if warm else 0.25))
        c.fill()
    c.restore()
    # frame + muntins
    c.move_to(x, y + h)
    c.line_to(x, y + w / 2)
    c.arc(x + w / 2, y + w / 2, w / 2, math.pi, 2 * math.pi)
    c.line_to(x + w, y + h)
    stroke(c, hexc("#2A1810"), 22)
    c.move_to(x + w / 2, y)
    c.line_to(x + w / 2, y + h)
    stroke(c, hexc("#2A1810"), 12)
    for t in (0.42, 0.72):
        c.move_to(x, y + h * t)
        c.line_to(x + w, y + h * t)
        stroke(c, hexc("#2A1810"), 12)


def bg_interior_warm():
    s, c = new()
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *hexc("#3A2418")[:3])
    g.add_color_stop_rgb(1, *hexc("#1E120C")[:3])
    c.set_source(g)
    c.paint()
    # wood panelling
    for x in range(-40, W + 80, 180):
        c.rectangle(x, 980, 160, 900)
        stroke(c, hexc("#5A3A26", 0.6), 6)
    bosphorus_window(c, -120, 160, 560, 1100, warm=True)
    # chandelier bokeh top right
    rnd = random.Random(7)
    im = pil(s).filter(ImageFilter.GaussianBlur(16))
    s, c = new()
    for _ in range(9):
        bx, by, r = 640 + rnd.random() * 420, 60 + rnd.random() * 420, 34 + rnd.random() * 22
        c.arc(bx, by, r, 0, 2 * math.pi)
        src(c, hexc("#FFC878", 0.28))
        c.fill()
        c.arc(bx, by, r, 0, 2 * math.pi)
        stroke(c, hexc("#FFD9A0", 0.35), 3)
    im = Image.alpha_composite(im, pil(s).filter(ImageFilter.GaussianBlur(3)))
    return im


def bg_corridor_cold():
    s, c = new()
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *hexc("#1A2433")[:3])
    g.add_color_stop_rgb(1, *hexc("#0C1018")[:3])
    c.set_source(g)
    c.paint()
    # doorway behind her, light spilling from a room
    c.rectangle(250, 180, 580, 1500)
    g = cairo.LinearGradient(250, 0, 830, 0)
    g.add_color_stop_rgb(0, *hexc("#2E3E56")[:3])
    g.add_color_stop_rgb(1, *hexc("#5E7294")[:3])
    c.set_source(g)
    c.fill()
    c.rectangle(250, 180, 580, 1500)
    stroke(c, hexc("#0A0E16"), 40)
    # wall sconce, warm, left
    c.set_source(radial(c, 110, 620, 180, "#FFB060", 0.9, 0))
    c.arc(110, 620, 180, 0, 2 * math.pi)
    c.fill()
    # portrait frame on the wall right
    c.rectangle(880, 360, 240, 320)
    fill(c, hexc("#2A2216"))
    c.rectangle(900, 380, 200, 280)
    fill(c, hexc("#3A3A40"))
    return pil(s).filter(ImageFilter.GaussianBlur(14))


# ---------------------------------------------------------------- frames
def frame_closeup():
    bg = bg_interior_warm()
    s, c = new()
    c.translate(W / 2 + 40, 860)
    c.scale(1.62, 1.62)
    zehra(c, "fear", body=maid_body)
    fig = pil(s)
    im = Image.alpha_composite(bg, fig)
    # window light beam across the frame
    s, c = new()
    c.move_to(-200, 200)
    c.line_to(380, 200)
    c.line_to(1180, 1500)
    c.line_to(500, 1700)
    c.close_path()
    g = cairo.LinearGradient(0, 200, 900, 1400)
    g.add_color_stop_rgba(0, 1, 0.85, 0.55, 0.20)
    g.add_color_stop_rgba(1, 1, 0.85, 0.55, 0.0)
    c.set_source(g)
    c.fill()
    beam = pil(s).filter(ImageFilter.GaussianBlur(40))
    im = Image.alpha_composite(im, beam)
    im = grade(im, lift=(0.03, 0.015, 0.0), gain=(1.05, 0.98, 0.9))
    return subtitle(im, "Babamın evinde hizmetçiyim…", speaker="ZEHRA", col="#9FB7D0")


def frame_nermin():
    bg = bg_corridor_cold()
    s, c = new()
    c.translate(W / 2 - 10, 880)
    c.scale(1.55, 1.55)
    c.rotate(-0.02)
    nermin(c, body=nermin_body)
    im = Image.alpha_composite(bg, pil(s))
    im = grade(im, lift=(0.0, 0.01, 0.035), gain=(0.92, 0.98, 1.08))
    return subtitle(im, "Kızım… o bilezik ne?", speaker="NERMİN HANIM", col="#D9667A")


def frame_clue():
    s, c = new()
    c.set_source_rgb(*hexc("#0C0608")[:3])
    c.paint()
    # velvet
    c.set_source(radial(c, W / 2, 900, 820, "#4A1222", 1.0, 0.0))
    c.paint()
    rnd = random.Random(11)
    for _ in range(2200):  # velvet fibres
        x, y = rnd.random() * W, rnd.random() * H
        c.rectangle(x, y, 2, 2)
        src(c, (1, 0.6, 0.7, 0.04))
        c.fill()
    # light cone
    c.move_to(W / 2 - 60, -40)
    c.line_to(W / 2 + 60, -40)
    c.line_to(W / 2 + 470, 1260)
    c.line_to(W / 2 - 470, 1260)
    c.close_path()
    g = cairo.LinearGradient(0, 0, 0, 1260)
    g.add_color_stop_rgba(0, 1, 0.92, 0.75, 0.22)
    g.add_color_stop_rgba(1, 1, 0.92, 0.75, 0.02)
    c.set_source(g)
    c.fill()
    # bracelet: thick gold ring in perspective
    cx, cy = W / 2, 930
    ellipse(c, cx, cy + 40, 330, 120)
    src(c, (0, 0, 0, 0.45))
    c.fill()
    for k in range(26, 0, -1):  # body of the band, extruded
        t = k / 26
        ellipse(c, cx, cy + k, 300, 112)
        ellipse(c, cx, cy + k, 250, 82)
        c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
        src(c, mix("#8A5A14", "#D9A63A", 1 - t))
        c.fill()
    ellipse(c, cx, cy, 300, 112)
    ellipse(c, cx, cy, 250, 82)
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    g = cairo.LinearGradient(cx - 300, 0, cx + 300, 0)
    for t, col in ((0, "#9A6A1C"), (0.3, "#F6D77A"), (0.45, "#FFF3C0"), (0.6, "#D9A63A"), (1, "#7A4E12")):
        g.add_color_stop_rgb(t, *hexc(col)[:3])
    c.set_source(g)
    c.fill()
    c.set_fill_rule(cairo.FILL_RULE_WINDING)
    # engraved pattern along the band
    for k in range(40):
        a = k / 40 * 2 * math.pi
        x1, y1 = cx + 275 * math.cos(a), cy + 97 * math.sin(a)
        c.save()
        c.translate(x1, y1)
        c.rotate(a + math.pi / 2)
        c.move_to(-6, -8)
        c.curve_to(0, -2, 0, 2, -6, 8)
        stroke(c, (0.35, 0.2, 0.04, 0.55), 2)
        c.restore()
    # engraved initial on the front
    font(c, "Playfair Display", 54, True)
    c.save()
    c.translate(cx, cy + 98)
    c.scale(1, 0.62)
    e = c.text_extents("N")
    c.move_to(-e.x_advance / 2, 18)
    c.text_path("N")
    fill(c, (0.32, 0.18, 0.04, 0.85))
    c.restore()
    # glints
    for gx, gy, r in ((cx - 120, cy - 96, 30), (cx + 210, cy + 70, 22)):
        c.save()
        c.translate(gx, gy)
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
    # dust in the beam
    for _ in range(70):
        x = W / 2 + (rnd.random() - 0.5) * 700
        y = rnd.random() * 1200
        r = 1 + rnd.random() * 3
        c.arc(x, y, r, 0, 2 * math.pi)
        src(c, (1, 0.95, 0.8, 0.25 + rnd.random() * 0.4))
        c.fill()
    im = grade(pil(s), grain=8, vignette=0.7)
    return subtitle(im, "Bu bilezik… bunu nereden buldun?", speaker="KENAN BEY", col="#C9B48A")


def frame_flashback():
    s, c = new()
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *hexc("#BFB4A0")[:3])
    g.add_color_stop_rgb(1, *hexc("#6E6656")[:3])
    c.set_source(g)
    c.paint()
    # yalı facade, huge door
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
    # steps
    for k in range(3):
        c.rectangle(200 - k * 50, 1700 + k * 40, 680 + k * 100, 40)
        fill(c, hexc("#9A8E78" if k % 2 == 0 else "#8A7E68"))
    c.set_source(radial(c, 540, 1690, 420, "#FFF2D0", 0.55, 0))
    c.rectangle(0, 1300, W, 620)
    c.fill()
    # the young mother, from behind, suitcase in hand
    mx, my = 520, 1150
    c.save()
    c.translate(mx, my)
    c.scale(1.45, 1.45)
    coat, coat_d, hair = "#B6A68A", "#8E7E64", "#2A2018"
    for x in (-38, 38):  # legs + shoes
        c.move_to(x, 290)
        c.line_to(x * 1.1, 400)
        stroke(c, hexc("#3A3026"), 24)
        ellipse(c, x * 1.12, 406, 20, 10)
        fill(c, hexc("#1E1810"))
    c.move_to(-60, -92)  # A-line coat with shoulders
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
    c.rectangle(-100, 96, 200, 18)  # belt
    fill(c, hexc(coat_d))
    c.move_to(-106, -40)  # left arm hanging
    c.curve_to(-122, 60, -124, 140, -118, 210)
    stroke(c, hexc(coat_d), 30)
    c.move_to(106, -40)  # right arm reaching down to the suitcase
    c.curve_to(128, 60, 140, 150, 150, 214)
    stroke(c, hexc(coat_d), 30)
    ellipse(c, 152, 226, 15, 17)
    fill(c, hexc("#C9B08A"))
    c.rectangle(80, 236, 170, 128)  # suitcase
    fill(c, hexc("#6A4E34"))
    c.rectangle(80, 236, 170, 128)
    stroke(c, hexc("#2A2018"), 4)
    for x in (110, 220):
        c.move_to(x, 236)
        c.line_to(x, 364)
        stroke(c, hexc("#4A3422"), 6)
    c.rectangle(140, 222, 50, 16)
    stroke(c, hexc("#2A2018"), 5)
    ellipse(c, 0, -150, 46, 56)  # head
    fill(c, hexc(hair))
    c.move_to(-46, -160)  # shoulder-length hair with a soft wave
    c.curve_to(-52, -110, -60, -80, -66, -52)
    c.curve_to(-40, -40, -20, -58, 0, -46)
    c.curve_to(20, -58, 40, -40, 66, -52)
    c.curve_to(60, -80, 52, -110, 46, -160)
    c.close_path()
    fill(c, hexc(hair))
    c.move_to(-20, -196)
    c.curve_to(-36, -170, -40, -130, -44, -90)
    stroke(c, hexc("#5A4838", 0.8), 4)
    c.restore()
    # rain
    rnd = random.Random(5)
    for _ in range(260):
        x, y = rnd.random() * W, rnd.random() * H
        c.move_to(x, y)
        c.line_to(x - 10, y + 50)
        stroke(c, (1, 1, 1, 0.18), 2)
    im = pil(s).filter(ImageFilter.GaussianBlur(1.2))
    a = np.asarray(im.convert("L")).astype(np.float32) / 255
    sep = np.stack([a * 1.0 + 0.06, a * 0.86 + 0.04, a * 0.66], -1)
    im = Image.fromarray((np.clip(sep, 0, 1) * 255).astype(np.uint8))
    im = grade(im, grain=16, vignette=0.85, seed=4)
    # film scratches + tape label
    s, c = new()
    for _ in range(9):
        x = rnd.random() * W
        c.move_to(x, 0)
        c.line_to(x + rnd.uniform(-6, 6), H)
        stroke(c, (1, 1, 0.95, 0.12 + rnd.random() * 0.12), 1.5)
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
    im = Image.alpha_composite(im.convert("RGBA"), pil(s))
    return subtitle(im, "Ertesi sabah bavuluyla kapının önündeydi.", speaker="ZEHRA", col="#9FB7D0")


def frame_title():
    s, c = new()
    c.set_source_rgb(*hexc("#06070B")[:3])
    c.paint()
    # moonlit Bosphorus with a yalı silhouette
    c.set_source(radial(c, 760, 1180, 70, "#F4EAD0", 1, 0.9))
    c.arc(760, 1180, 46, 0, 2 * math.pi)
    c.fill()
    c.set_source(radial(c, 760, 1180, 360, "#C9B07A", 0.25, 0))
    c.arc(760, 1180, 360, 0, 2 * math.pi)
    c.fill()
    c.rectangle(0, 1420, W, 500)
    g = cairo.LinearGradient(0, 1420, 0, H)
    g.add_color_stop_rgb(0, *hexc("#141A26")[:3])
    g.add_color_stop_rgb(1, *hexc("#05070A")[:3])
    c.set_source(g)
    c.fill()
    rnd = random.Random(9)
    for k in range(50):  # moon path on the water
        y = 1440 + k * 9 + rnd.random() * 4
        w = 20 + rnd.random() * 90 * (1 - k / 60)
        c.rectangle(760 - w / 2 + rnd.uniform(-20, 20), y, w, 3)
        src(c, hexc("#E8D8A8", 0.5 * (1 - k / 55)))
        c.fill()
    # yalı silhouette with one lit window
    c.move_to(60, 1420)
    c.line_to(60, 1230)
    c.line_to(120, 1180)
    c.line_to(520, 1180)
    c.line_to(580, 1230)
    c.line_to(580, 1420)
    fill(c, hexc("#0B0D12"))
    for k in range(6):
        x = 110 + k * 76
        for y in (1250, 1330):
            c.rectangle(x, y, 34, 50)
            fill(c, hexc("#FFC46A") if (k, y) == (4, 1250) else hexc("#151922"))
    c.set_source(radial(c, 431, 1275, 90, "#FFB050", 0.35, 0))
    c.arc(431, 1275, 90, 0, 2 * math.pi)
    c.fill()
    # reflection of the lit window
    c.rectangle(414, 1440, 34, 120)
    src(c, hexc("#FFC46A", 0.25))
    c.fill()
    # title
    font(c, "Special Elite", 40)
    t = "1 .  B Ö L Ü M"
    e = c.text_extents(t)
    c.move_to(W / 2 - e.x_advance / 2, 560)
    c.text_path(t)
    fill(c, hexc("#C9A45A"))
    font(c, "Playfair Display", 150, True)
    for k, line in enumerate(("KİMSE", "BİLMEYECEK")):
        size = 150 if k == 0 else 118
        c.set_font_size(size)
        e = c.text_extents(line)
        x, y = W / 2 - e.x_advance / 2, 740 + k * 150
        g = cairo.LinearGradient(0, y - size, 0, y)
        g.add_color_stop_rgb(0, *hexc("#F6E2A8")[:3])
        g.add_color_stop_rgb(0.55, *hexc("#D4A64A")[:3])
        g.add_color_stop_rgb(1, *hexc("#8A6420")[:3])
        c.move_to(x, y)
        c.text_path(line)
        c.set_source(g)
        c.fill()
    c.move_to(W / 2 - 140, 960)
    c.line_to(W / 2 + 140, 960)
    stroke(c, hexc("#C9A45A", 0.7), 2)
    return grade(pil(s), grain=6, vignette=0.5)


def main():
    os.makedirs(OUT, exist_ok=True)
    frames = [("1_yakin_plan", frame_closeup), ("2_ipucu", frame_clue), ("3_nermin", frame_nermin),
              ("4_gecmis", frame_flashback), ("5_baslik", frame_title)]
    ims = []
    for name, fn in frames:
        im = fn().convert("RGB")
        p = os.path.join(OUT, name + ".png")
        im.save(p)
        ims.append(im)
        print(p)
    sheet = Image.new("RGB", (5 * 432 + 4 * 12, 768), "#000000")
    for k, im in enumerate(ims):
        sheet.paste(im.resize((432, 768), Image.LANCZOS), (k * 444, 0))
    sheet.save(os.path.join(OUT, "sheet.jpg"), quality=92)


if __name__ == "__main__":
    main()
