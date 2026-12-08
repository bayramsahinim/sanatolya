"""Sticker art for the first-emoji short: reuses the jeans-pocket sticker kit and chibi Just Needy,
adds costumes, a real public-domain scan as photo stickers, and the episode's props.
"""
import math

import cairo
import numpy as np
from PIL import Image, ImageFilter

from cinecode.core import circle, ellipse, fs, hexc, line, rrect, shade, src
from episodes.ancestry_en.people import INK
from episodes.jeans_pocket.art import (FIG_MID, HEAD_R, HEAD_Y, INK2, WHITE, _CACHE, _font, draw_jn, draw_phone,
                                       place, sticker, text_sticker)

__all__ = ["place", "sticker", "text_sticker", "HEAD_R", "HEAD_Y", "FIG_MID"]

GOLD = hexc("#F2C14E")
GOLD_DK = hexc("#B07D1C")
PAPER = (0.96, 0.92, 0.82)


# ------------------------------------------------------------------ photo stickers (real scans)
def photo_sticker(key, path, box=None, width=600, blur=0.0, sepia=True, border=14, pad=18):
    """Crop `box` from an image file, fit to `width`, optionally blur, on an aged-paper card."""
    k = ("photo", key, width, blur)
    if k in _CACHE:
        return _CACHE[k]
    im = Image.open(path).convert("L")
    if box:
        im = im.crop(box)
    h = int(im.height * width / im.width)
    im = im.resize((width, h), Image.LANCZOS)
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    g = np.asarray(im, np.float32) / 255.0
    ink = np.array([0.13, 0.10, 0.08]) if sepia else np.zeros(3)
    rgb = ink[None, None, :] + (np.array(PAPER)[None, None, :] - ink[None, None, :]) * g[..., None]
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, h)
    st = surf.get_stride()
    arr = np.ndarray((h, st // 4, 4), np.uint8, surf.get_data())[:, :width]
    arr[..., 0] = (rgb[..., 2] * 255).astype(np.uint8)
    arr[..., 1] = (rgb[..., 1] * 255).astype(np.uint8)
    arr[..., 2] = (rgb[..., 0] * 255).astype(np.uint8)
    arr[..., 3] = 255
    surf.mark_dirty()

    def draw(c):
        c.rectangle(-width / 2 - pad, -h / 2 - pad, width + 2 * pad, h + 2 * pad)
        src(c, PAPER)
        c.fill()
        c.set_source_surface(surf, -width / 2, -h / 2)
        c.paint()
    out = sticker(k, width + 2 * pad, h + 2 * pad, draw, border=border)
    _CACHE[k] = out
    return out


# ------------------------------------------------------------------ red serif quote text
def quote_sticker(txt, size=110, color="#E2231A", ink="#3A0505", tilt=0.0):
    """Red serif quote (the reference channel's '"Rip-Off"' style)."""
    key = ("quote", txt, size, color, tilt)
    if key in _CACHE:
        return _CACHE[key]
    tmp = cairo.Context(cairo.ImageSurface(cairo.FORMAT_ARGB32, 4, 4))
    tmp.select_font_face("Liberation Serif", cairo.FONT_SLANT_ITALIC, cairo.FONT_WEIGHT_BOLD)
    tmp.set_font_size(size)
    tw = tmp.text_extents(txt).x_advance
    w, h = tw + size * 0.4, size * 1.3

    def draw(c):
        c.rotate(tilt)
        c.select_font_face("Liberation Serif", cairo.FONT_SLANT_ITALIC, cairo.FONT_WEIGHT_BOLD)
        c.set_font_size(size)
        c.move_to(-tw / 2, size * 0.33)
        c.text_path(txt)
        src(c, hexc(ink))
        c.set_line_width(size * 0.07)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.stroke_preserve()
        src(c, hexc(color))
        c.fill()
    out = sticker(key, w + abs(tilt) * h, h + abs(tilt) * w, draw, border=12)
    _CACHE[key] = out
    return out


# ------------------------------------------------------------------ costumes for Just Needy
def _top_hat(c):
    y0 = HEAD_Y - HEAD_R * 0.78
    c.save()
    c.translate(10, y0)
    c.rotate(0.12)
    ellipse(c, 0, 0, 118, 22)
    fs(c, hexc("#1D1D24"), INK2, 6)
    rrect(c, -70, -150, 140, 150, 14)
    g = cairo.LinearGradient(-70, 0, 70, 0)
    g.add_color_stop_rgba(0, 0.22, 0.22, 0.27, 1)
    g.add_color_stop_rgba(0.35, 0.33, 0.33, 0.4, 1)
    g.add_color_stop_rgba(1, 0.1, 0.1, 0.13, 1)
    c.set_source(g)
    c.fill_preserve()
    src(c, INK2)
    c.set_line_width(6)
    c.stroke()
    c.rectangle(-70, -40, 140, 26)
    fs(c, hexc("#C8312B"), INK2, 4)
    ellipse(c, 0, -150, 70, 12)
    fs(c, hexc("#2E2E36"), INK2, 5)
    c.restore()


def _monocle(c):
    ex, ey = HEAD_R * 0.3, HEAD_Y - 4
    circle(c, ex, ey, 34)
    src(c, (0.85, 0.95, 1.0, 0.28))
    c.fill()
    circle(c, ex, ey, 34)
    fs(c, None, INK2, 11)
    circle(c, ex, ey, 34)
    fs(c, None, GOLD, 6)
    pts = [(ex + 30, ey + 18)]
    for k in range(1, 9):
        pts.append((ex + 34 + 10 * k, ey + 18 + 16 * k + 6 * math.sin(k)))
    c.save()
    c.set_dash([6, 4])
    line(c, pts, GOLD_DK, 4)
    c.restore()


def _mustache(c):
    y = HEAD_Y + HEAD_R * 0.07
    c.new_path()
    for s in (-1, 1):
        c.move_to(0, y - 6)
        c.curve_to(s * 20, y - 22, s * 52, y - 16, s * 60, y)
        c.curve_to(s * 66, y + 10, s * 82, y + 8, s * 84, y - 8)   # curl
        c.curve_to(s * 88, y + 18, s * 60, y + 22, s * 46, y + 10)
        c.curve_to(s * 30, y + 2, s * 12, y + 6, 0, y + 6)
        c.close_path()
    fs(c, hexc("#4A2E1E"), INK2, 4)


def _nerd_glasses(c):
    ey = HEAD_Y - 4
    for s in (-1, 1):
        rrect(c, s * HEAD_R * 0.3 - 34, ey - 28, 68, 56, 14)
        src(c, (0.85, 0.95, 1.0, 0.22))
        c.fill()
        rrect(c, s * HEAD_R * 0.3 - 34, ey - 28, 68, 56, 14)
        fs(c, None, hexc("#111111"), 10)
    line(c, [(-HEAD_R * 0.3 + 34, ey - 6), (HEAD_R * 0.3 - 34, ey - 6)], hexc("#111111"), 9)
    rrect(c, -9, ey - 16, 18, 20, 3)                     # tape
    fs(c, hexc("#F4F4F4"), INK2, 2.5)


COSTUMES = {"victorian": (_top_hat, _monocle, _mustache), "nerd": (_nerd_glasses,), "none": ()}


def draw_jn_costume(c, pose, look, costume):
    draw_jn(c, pose, look)
    parts = COSTUMES[costume]
    if not parts:
        return
    c.save()
    c.translate(0, FIG_MID)
    c.translate(0, -215)
    c.rotate(look.tilt)
    c.translate(0, 215)
    for p in parts:
        p(c)
    c.restore()


def jn_sticker(pose, look, costume="none"):
    h = 560 if costume == "victorian" else 600 if costume == "beard" else 500
    return sticker(("jnc", pose, look.key(), costume), 470, h,
                   lambda c: (c.translate(0, (h - 500) / 2), draw_jn_costume(c, pose, look, costume)), border=12)


# ------------------------------------------------------------------ props
def draw_smiley(c, r=150, mood="joy"):
    """Generic glossy yellow emoji face (own design)."""
    circle(c, 0, 0, r)
    g = cairo.RadialGradient(-r * 0.35, -r * 0.4, r * 0.1, 0, 0, r)
    g.add_color_stop_rgba(0, 1.0, 0.93, 0.45, 1)
    g.add_color_stop_rgba(0.75, 1.0, 0.8, 0.12, 1)
    g.add_color_stop_rgba(1, 0.93, 0.62, 0.05, 1)
    c.set_source(g)
    c.fill_preserve()
    src(c, INK)
    c.set_line_width(r * 0.05)
    c.stroke()
    for s in (-1, 1):
        ellipse(c, s * r * 0.33, -r * 0.2, r * 0.11, r * 0.2)
        fs(c, hexc("#5A3A0A"), None, 0)
    c.new_path()
    if mood == "joy":
        c.arc(0, r * 0.05, r * 0.55, math.pi * 0.15, math.pi * 0.85)
        c.close_path()
        fs(c, hexc("#5A3A0A"), None, 0)
        ellipse(c, 0, r * 0.47, r * 0.22, r * 0.09)
        fs(c, hexc("#FF6F7D"), None, 0)
    ellipse(c, -r * 0.42, -r * 0.55, r * 0.22, r * 0.1, -0.6)
    src(c, (1, 1, 1, 0.55))
    c.fill()


def draw_bread(c):
    """Sliced loaf with three slices fanned out, ~460 wide."""
    crust, crumb = hexc("#C97B34"), hexc("#F7E2B5")
    c.move_to(-60, 110)
    c.line_to(-60, -40)
    c.curve_to(-60, -120, 210, -120, 210, -40)
    c.line_to(210, 110)
    c.close_path()
    fs(c, crust, INK, 6)
    ellipse(c, 80, -70, 70, 14, -0.1)
    src(c, (1, 1, 1, 0.25))
    c.fill()
    for k in range(3):
        x = -80 - k * 62
        c.save()
        c.translate(x, 10)
        c.rotate(-0.18 * (k + 1))
        c.move_to(-48, 100)
        c.line_to(-48, -40)
        c.curve_to(-62, -120, 62, -120, 48, -40)
        c.line_to(48, 100)
        c.close_path()
        fs(c, crust, INK, 6)
        c.move_to(-36, 90)
        c.line_to(-36, -36)
        c.curve_to(-46, -100, 46, -100, 36, -36)
        c.line_to(36, 90)
        c.close_path()
        fs(c, crumb, None, 0)
        for (px, py) in ((-12, -30), (14, 10), (-6, 50), (18, -60)):
            circle(c, px, py, 3.5)
            src(c, (0.8, 0.62, 0.35, 0.7))
            c.fill()
        c.restore()


def draw_magazine(c):
    """Aged humour-weekly cover, 1881 (generic design)."""
    c.save()
    c.rotate(-0.04)
    rrect(c, -170, -230, 340, 460, 6)
    fs(c, hexc("#EFE2C2"), INK, 6)
    c.rectangle(-150, -210, 300, 90)
    fs(c, hexc("#2F5D8C"), INK, 4)
    c.select_font_face("Liberation Serif", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(80)
    e = c.text_extents("PUCK")
    c.move_to(-e.x_advance / 2, -137)
    c.text_path("PUCK")
    src(c, hexc("#FFF6DC"))
    c.fill()
    c.set_font_size(26)
    e = c.text_extents("MARCH 30, 1881")
    c.move_to(-e.x_advance / 2, -88)
    src(c, INK)
    c.show_text("MARCH 30, 1881")
    # columns of 'text'
    for col in (-1, 1):
        for k in range(11):
            wdt = 110 - (k * 17) % 40
            line(c, [(col * 75 - 60, -50 + k * 22), (col * 75 - 60 + wdt, -50 + k * 22)], (0.35, 0.3, 0.25, 0.8), 5)
    c.restore()


def draw_computer(c, txt=":-)"):
    """Beige early-80s terminal with a green-text screen."""
    beige = hexc("#E3D9BF")
    rrect(c, -190, -170, 380, 300, 26)
    fs(c, beige, INK, 6)
    rrect(c, -150, -135, 300, 215, 18)
    fs(c, hexc("#0E1A12"), INK, 5)
    c.select_font_face("DejaVu Sans Mono", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(90)
    e = c.text_extents(txt)
    c.move_to(-e.x_advance / 2, -2)
    src(c, hexc("#5CFF7A"))
    c.show_text(txt)
    for k in range(-130, 80, 8):  # scanlines
        line(c, [(-148, k), (148, k)], (0, 0, 0, 0.18), 2)
    rrect(c, -230, 150, 460, 70, 14)
    fs(c, shade(beige, -0.05), INK, 6)
    for r in range(2):
        for k in range(12):
            rrect(c, -210 + k * 35, 162 + r * 26, 28, 20, 4)
            fs(c, shade(beige, -0.15), INK, 2)


def draw_flip_phone(c):
    """Late-90s flip phone, open, with a pixel heart + pixel smile on the screen (own pixel art)."""
    body = hexc("#9AA7B8")
    rrect(c, -95, -260, 190, 230, 30)
    fs(c, body, INK, 6)
    rrect(c, -70, -235, 140, 175, 10)
    fs(c, hexc("#B9D88A"), INK, 4)
    heart = ["01100110", "11111111", "11111111", "01111110", "00111100", "00011000"]
    smile = ["00111100", "01000010", "10100101", "10000001", "10100101", "10011001", "01000010", "00111100"]
    for grid, (ox, oy, p) in ((heart, (-58, -215, 7)), (smile, (4, -222, 7))):
        for j, row in enumerate(grid):
            for i, ch in enumerate(row):
                if ch == "1":
                    c.rectangle(ox + i * p, oy + j * p, p - 1, p - 1)
        src(c, hexc("#1F2A12"))
        c.fill()
    c.select_font_face("DejaVu Sans Mono", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(30)
    c.move_to(-58, -100)
    src(c, hexc("#1F2A12"))
    c.show_text("i-mode")
    rrect(c, -100, -30, 200, 20, 8)          # hinge
    fs(c, shade(body, -0.2), INK, 4)
    rrect(c, -95, -10, 190, 270, 30)
    fs(c, body, INK, 6)
    for r in range(4):
        for k in range(3):
            rrect(c, -62 + k * 45, 40 + r * 48, 34, 32, 8)
            fs(c, hexc("#E6ECF3"), INK, 2.5)
    line(c, [(-55, -270), (-55, -330)], INK, 10)   # antenna
    circle(c, -55, -334, 10)
    fs(c, hexc("#E8302A"), INK, 3)


def draw_pencil(c):
    c.save()
    c.rotate(-0.7)
    rrect(c, -170, -26, 290, 52, 6)
    fs(c, hexc("#FFC93C"), INK, 6)
    c.rectangle(-170, -26, 40, 52)
    fs(c, hexc("#C9C9C9"), INK, 5)
    rrect(c, -200, -24, 34, 48, 10)
    fs(c, hexc("#FF8FA3"), INK, 5)
    c.move_to(120, -26)
    c.line_to(190, 0)
    c.line_to(120, 26)
    c.close_path()
    fs(c, hexc("#F4D6A8"), INK, 5)
    c.move_to(168, -8)
    c.line_to(190, 0)
    c.line_to(168, 8)
    c.close_path()
    fs(c, INK, None, 0)
    c.restore()


def draw_type_block(c, ch=":"):
    """A piece of metal movable type (a 'sort')."""
    c.move_to(-80, -110)
    c.line_to(60, -110)
    c.line_to(100, -70)
    c.line_to(100, 140)
    c.line_to(-40, 140)
    c.line_to(-80, 100)
    c.close_path()
    fs(c, hexc("#8D96A3"), INK, 6)
    rrect(c, -80, -110, 140, 210, 8)
    g = cairo.LinearGradient(-80, -110, 60, 100)
    g.add_color_stop_rgba(0, 0.85, 0.87, 0.9, 1)
    g.add_color_stop_rgba(1, 0.58, 0.62, 0.68, 1)
    c.set_source(g)
    c.fill_preserve()
    src(c, INK)
    c.set_line_width(6)
    c.stroke()
    line(c, [(-80, 60), (60, 60)], (0.3, 0.33, 0.38, 0.7), 5)   # nick
    _font(c, 150)
    e = c.text_extents(ch)
    c.move_to(-10 - e.x_advance / 2, 35)
    c.text_path(ch)
    src(c, hexc("#2B2F36"))
    c.fill()


def draw_thumbs_up(c):
    """White cartoon glove, thumb up."""
    c.move_to(-90, -10)
    c.curve_to(-90, -40, -40, -40, -30, -30)
    c.line_to(-10, -120)
    c.curve_to(0, -160, 60, -150, 50, -100)
    c.line_to(40, -40)
    c.line_to(110, -40)
    c.curve_to(150, -40, 150, 0, 120, 4)
    c.curve_to(150, 10, 150, 46, 118, 48)
    c.curve_to(146, 56, 140, 92, 110, 92)
    c.curve_to(132, 102, 124, 134, 96, 134)
    c.line_to(-30, 134)
    c.curve_to(-60, 134, -90, 120, -90, 90)
    c.close_path()
    fs(c, WHITE, INK, 7)
    for y in (4, 48, 92):
        line(c, [(60, y), (120, y)], INK, 5)
    c.rectangle(-150, -20, 70, 160)
    fs(c, hexc("#3E6BFF"), INK, 6)


def draw_flag_jp(c):
    rrect(c, -150, -100, 300, 200, 6)
    fs(c, WHITE, INK, 6)
    circle(c, 0, 0, 60)
    fs(c, hexc("#C8102E"), None, 0)


def draw_calendar(c, txt="MONDAY"):
    rrect(c, -150, -150, 300, 300, 18)
    fs(c, WHITE, INK, 6)
    c.rectangle(-150, -150, 300, 80)
    fs(c, hexc("#E8302A"), INK, 6)
    for x in (-80, 80):
        rrect(c, x - 10, -175, 20, 50, 8)
        fs(c, hexc("#9AA3AE"), INK, 4)
    _font(c, 52)
    e = c.text_extents(txt)
    c.move_to(-e.x_advance / 2, -90)
    src(c, WHITE)
    c.show_text(txt)
    _font(c, 150)
    e = c.text_extents("UGH")
    c.move_to(-e.x_advance / 2, 95)
    src(c, INK)
    c.show_text("UGH")


def draw_question(c, r=150):
    _font(c, r * 2)
    e = c.text_extents("?")
    c.move_to(-e.x_advance / 2, r * 0.7)
    c.text_path("?")
    g = cairo.LinearGradient(0, -r, 0, r)
    g.add_color_stop_rgba(0, 0.95, 0.2, 0.35, 1)
    g.add_color_stop_rgba(1, 0.3, 0.35, 0.9, 1)
    src(c, INK)
    c.set_line_width(14)
    c.stroke_preserve()
    c.set_source(g)
    c.fill()


def draw_neq(c):
    """Big red not-equal sign."""
    for y in (-38, 38):
        rrect(c, -110, y - 20, 220, 40, 12)
        fs(c, hexc("#E8302A"), INK, 6)
    c.save()
    c.rotate(-0.5)
    rrect(c, -18, -130, 36, 260, 12)
    fs(c, hexc("#E8302A"), INK, 6)
    c.restore()


__all__ += ["photo_sticker", "quote_sticker", "jn_sticker", "draw_smiley", "draw_bread", "draw_magazine",
            "draw_computer", "draw_flip_phone", "draw_pencil", "draw_type_block", "draw_thumbs_up", "draw_flag_jp",
            "draw_calendar", "draw_question", "draw_neq", "draw_phone"]


def photo_color(key, path, width=760, box=None, border=16):
    """Colour photo as a die-cut sticker (thick white border), like the reference channel's photo cards."""
    k = ("photoc", key, width)
    if k in _CACHE:
        return _CACHE[k]
    im = Image.open(path).convert("RGBA")  # a cut-out PNG (cinecode.cutout) keeps its silhouette
    if box:
        im = im.crop(box)
    h = int(im.height * width / im.width)
    im = im.resize((width, h), Image.LANCZOS)
    rgba = np.asarray(im, np.float32)
    al = rgba[..., 3:4] / 255.0
    pm = (rgba[..., :3] * al + 0.5).astype(np.uint8)  # cairo wants premultiplied BGRA
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, h)
    arr = np.ndarray((h, surf.get_stride() // 4, 4), np.uint8, surf.get_data())[:, :width]
    arr[..., 0], arr[..., 1], arr[..., 2] = pm[..., 2], pm[..., 1], pm[..., 0]
    arr[..., 3] = rgba[..., 3].astype(np.uint8)
    surf.mark_dirty()

    def draw(c):
        c.set_source_surface(surf, -width / 2, -h / 2)
        c.paint()
    out = sticker(k, width, h, draw, border=border)
    _CACHE[k] = out
    return out


def draw_old_smiley(c, r=150):
    """The emoji, but ancient: bushy white brows and a long beard (the 'older than' gag)."""
    draw_smiley(c, r, mood="flat")
    c.new_path()
    c.arc(0, r * 0.5, r * 0.18, math.pi * 1.15, math.pi * 1.85)   # little 'o' mouth under the beard
    for s in (-1, 1):  # brows
        c.move_to(s * r * 0.12, -r * 0.42)
        c.curve_to(s * r * 0.3, -r * 0.62, s * r * 0.55, -r * 0.55, s * r * 0.62, -r * 0.36)
        c.curve_to(s * r * 0.45, -r * 0.45, s * r * 0.3, -r * 0.4, s * r * 0.12, -r * 0.42)
        c.close_path()
        fs(c, hexc("#F4F4F4"), INK, 4)
    c.move_to(-r * 0.62, r * 0.05)  # beard
    c.curve_to(-r * 0.7, r * 0.7, -r * 0.35, r * 1.35, 0, r * 1.55)
    c.curve_to(r * 0.35, r * 1.35, r * 0.7, r * 0.7, r * 0.62, r * 0.05)
    c.curve_to(r * 0.3, r * 0.35, -r * 0.3, r * 0.35, -r * 0.62, r * 0.05)
    c.close_path()
    fs(c, hexc("#F4F4F4"), INK, 5)
    for k in range(-2, 3):
        line(c, [(k * r * 0.15, r * 0.45), (k * r * 0.12, r * 1.1)], (0.75, 0.78, 0.82, 1), 4)
    for s in (-1, 1):  # mustache
        c.move_to(0, r * 0.18)
        c.curve_to(s * r * 0.2, r * 0.05, s * r * 0.45, r * 0.15, s * r * 0.5, r * 0.32)
        c.curve_to(s * r * 0.3, r * 0.26, s * r * 0.15, r * 0.3, 0, r * 0.28)
        c.close_path()
        fs(c, hexc("#FFFFFF"), INK, 4)


__all__ += ["photo_color", "draw_old_smiley"]
