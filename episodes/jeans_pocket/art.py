"""Sticker art for the jeans-pocket short.

Every element is drawn with Cairo in local coordinates centred on (0, 0) and turned into a
"sticker": a thick white die-cut border with a thin grey edge and a soft drop shadow, the
look of a cut-out pasted on graph paper. Stickers are cached rasters, moved per frame.
"""
import math

import cairo
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter

from cinecode.core import circle, ellipse, fs, hexc, line, rrect, shade, src
from episodes.ancestry_en.people import INK, JN_BLUE, JN_BLUE_DK, JN_BLUE_LT, Expr, jn_face

FONT = "Luckiest Guy"
WHITE = hexc("#FFFFFF")
EDGE = hexc("#BCC7D4")

# ------------------------------------------------------------------ sticker raster
_CACHE = {}


def _arr(surf):
    h, w, st = surf.get_height(), surf.get_width(), surf.get_stride()
    return np.ndarray((h, st // 4, 4), np.uint8, surf.get_data())[:, :w]


def sticker(key, w, h, draw, border=13, res=1.0):
    """Rasterise `draw(cx)` (centred, design size w x h) with die-cut border + shadow.
    Returns (surface, half_w, half_h, res)."""
    if key in _CACHE:
        return _CACHE[key]
    pad = int(border * 2.6 + 18)
    sw, sh = int((w + 2 * pad) * res), int((h + 2 * pad) * res)
    art = cairo.ImageSurface(cairo.FORMAT_ARGB32, sw, sh)
    c = cairo.Context(art)
    c.translate(sw / 2, sh / 2)
    c.scale(res, res)
    draw(c)
    art.flush()
    a = _arr(art)[..., 3].astype(np.float32) / 255.0
    dist = distance_transform_edt(a < 0.5)
    b = border * res
    outline = np.clip(b + 0.5 - dist, 0, 1)
    inner = np.clip(b - 2.0 * res + 0.5 - dist, 0, 1)
    shadow = gaussian_filter(outline, 7 * res)
    out = cairo.ImageSurface(cairo.FORMAT_ARGB32, sw, sh)
    o = _arr(out)
    # shadow (offset down-right), then edge ring, then white, then the art
    sy, sx = int(9 * res), int(4 * res)
    sh_a = np.zeros_like(shadow)
    sh_a[sy:, sx:] = shadow[:-sy or None, :-sx or None]
    layers = [(sh_a * 0.30, (0.20, 0.25, 0.33)), (outline, EDGE[:3]), (inner, (1, 1, 1))]
    acc = np.zeros((sh, sw, 4), np.float32)  # premultiplied BGRA
    for al, col in layers:
        al = al[..., None]
        rgb = np.array([col[2], col[1], col[0]], np.float32)[None, None, :]
        acc[..., :3] = rgb * al + acc[..., :3] * (1 - al)
        acc[..., 3:] = al + acc[..., 3:] * (1 - al)
    o[...] = np.clip(acc * 255 + 0.5, 0, 255).astype(np.uint8)
    out.mark_dirty()
    c = cairo.Context(out)
    c.set_source_surface(art, 0, 0)
    c.paint()
    res_t = (out, sw / 2 / res, sh / 2 / res, res)
    _CACHE[key] = res_t
    return res_t


def place(cx, st, x, y, s=1.0, rot=0.0, alpha=1.0, sx=1.0, sy=1.0):
    surf, hw, hh, res = st
    if s <= 0.004 or alpha <= 0.004:
        return
    cx.save()
    cx.translate(x, y)
    cx.rotate(rot)
    cx.scale(s * sx / res, s * sy / res)
    cx.set_source_surface(surf, -hw * res, -hh * res)
    cx.get_source().set_filter(cairo.FILTER_GOOD)
    cx.paint_with_alpha(alpha)
    cx.restore()


# ------------------------------------------------------------------ text stickers
def _font(cx, size):
    cx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    cx.set_font_size(size)


def text_sticker(txt, size=150, color="#FFD23F", ink="#3A1408", tilt=0.0, border=13):
    """Chunky cartoon title: gradient fill, dark rim, white die-cut border. `|` breaks lines."""
    key = ("txt", txt, size, color, ink, tilt, border)
    if key in _CACHE:
        return _CACHE[key]
    lines = txt.split("|")
    tmp = cairo.Context(cairo.ImageSurface(cairo.FORMAT_ARGB32, 4, 4))
    _font(tmp, size)
    widths = [tmp.text_extents(l).x_advance for l in lines]
    lh = size * 0.98
    w, h = max(widths) + size * 0.25, lh * len(lines) + size * 0.2
    col, inkc = hexc(color), hexc(ink)

    def draw(c):
        c.rotate(tilt)
        _font(c, size)
        y0 = -h / 2 + size * 0.1
        for i, l in enumerate(lines):
            tw = widths[i]
            base = y0 + lh * (i + 1) - size * 0.16
            def path():
                c.new_path()
                c.move_to(-tw / 2, base)
                c.text_path(l)
            c.set_line_join(cairo.LINE_JOIN_ROUND)
            path()  # drop shadow rim
            c.save()
            c.translate(size * 0.02, size * 0.06)
            src(c, shade(inkc, -0.2))
            c.set_line_width(size * 0.1)
            c.stroke_preserve()
            c.fill()
            c.restore()
            path()  # rim
            src(c, inkc)
            c.set_line_width(size * 0.085)
            c.stroke()
            path()  # fill
            g = cairo.LinearGradient(0, base - size * 0.8, 0, base)
            g.add_color_stop_rgba(0, *shade(col, 0.45)[:3], 1)
            g.add_color_stop_rgba(0.55, *col[:3], 1)
            g.add_color_stop_rgba(1, *shade(col, -0.18)[:3], 1)
            c.set_source(g)
            c.fill()
    st = sticker(key, w * 1.05 + abs(tilt) * h, h * 1.1 + abs(tilt) * w, draw, border=border, res=1.0)
    _CACHE[key] = st
    return st


# ------------------------------------------------------------------ props
DENIM = hexc("#3F6EB5")
DENIM_DK = hexc("#2B4E87")
DENIM_LT = hexc("#6A93CF")
STITCH = hexc("#E9A23B")
COPPER = hexc("#C77B3B")
GOLD = hexc("#F2C14E")
GOLD_DK = hexc("#B07D1C")


def _stitch(c, pts, lw=3.2):
    c.save()
    c.set_dash([9, 7])
    line(c, pts, STITCH, lw)
    c.restore()


def draw_jeans(c, glow_pocket=0.0):
    """Front of a pair of jeans (waist to mid-thigh), 560 x 640. Tiny watch pocket on the viewer's left."""
    lw = 6
    # body
    c.move_to(-270, -300)
    c.line_to(270, -300)
    c.curve_to(285, -100, 300, 120, 290, 330)
    c.line_to(30, 330)
    c.line_to(8, -20)
    c.line_to(-8, -20)
    c.line_to(-30, 330)
    c.line_to(-290, 330)
    c.curve_to(-300, 120, -285, -100, -270, -300)
    c.close_path()
    g = cairo.LinearGradient(-280, 0, 280, 0)
    g.add_color_stop_rgba(0, *DENIM_DK[:3], 1)
    g.add_color_stop_rgba(0.35, *DENIM[:3], 1)
    g.add_color_stop_rgba(0.6, *DENIM_LT[:3], 1)
    g.add_color_stop_rgba(1, *DENIM_DK[:3], 1)
    c.set_source(g)
    c.fill_preserve()
    src(c, INK)
    c.set_line_width(lw)
    c.stroke()
    # faded wash on the thighs
    for s in (-1, 1):
        ellipse(c, s * 150, 200, 70, 120)
        src(c, (1, 1, 1, 0.06))
        c.fill()
    # waistband
    c.rectangle(-270, -300, 540, 62)
    fs(c, shade(DENIM, -0.08), INK, lw)
    _stitch(c, [(-262, -290), (262, -290)])
    _stitch(c, [(-262, -248), (262, -248)])
    # belt loops
    for x in (-215, -70, 70, 215):
        rrect(c, x - 14, -312, 28, 78, 6)
        fs(c, shade(DENIM, -0.15), INK, 4)
    # button + fly
    circle(c, 0, -269, 17)
    fs(c, hexc("#D9D9D9"), INK, 4)
    circle(c, 0, -269, 7)
    fs(c, hexc("#9A9A9A"), None, 0)
    c.move_to(0, -238)
    c.line_to(0, -60)
    c.curve_to(0, -10, 40, -10, 50, -50)
    c.line_to(50, -238)
    fs(c, None, INK, 4)
    _stitch(c, [(38, -236), (38, -70)])
    # front pockets (scoops: waistband -> side seam)
    for s in (-1, 1):
        c.move_to(s * 118, -238)
        c.curve_to(s * 128, -150, s * 200, -102, s * 281, -98)
        fs(c, None, INK, 5)
        c.move_to(s * 132, -238)
        c.curve_to(s * 142, -164, s * 206, -118, s * 280, -114)
        c.save()
        c.set_dash([9, 7])
        src(c, STITCH)
        c.set_line_width(3)
        c.stroke()
        c.restore()
        # rivets
        for (rx, ry) in ((s * 272, -104), (s * 122, -228)):
            circle(c, rx, ry, 8)
            fs(c, COPPER, INK, 2.5)
    # tiny watch pocket (viewer's left)
    px, py, pw, ph = -232, -230, 84, 80
    if glow_pocket > 0:
        circle(c, px + pw / 2, py + ph / 2, 75)
        src(c, (1.0, 0.92, 0.35, 0.55 * glow_pocket))
        c.fill()
    c.move_to(px, py)
    c.line_to(px + pw, py)
    c.line_to(px + pw - 4, py + ph)
    c.line_to(px + 4, py + ph)
    c.close_path()
    fs(c, shade(DENIM, 0.06), INK, 4.5)
    _stitch(c, [(px + 8, py + 10), (px + pw - 8, py + 10)], 2.6)
    _stitch(c, [(px + 9, py + ph - 9), (px + pw - 9, py + ph - 9)], 2.6)
    circle(c, px + 4, py + 4, 6)
    fs(c, COPPER, INK, 2)
    circle(c, px + pw - 4, py + 4, 6)
    fs(c, COPPER, INK, 2)
    # center seam stitch
    _stitch(c, [(-6, -30), (-26, 320)])
    _stitch(c, [(6, -30), (26, 320)])


JEANS_POCKET = (-232 + 42, -230 + 40)  # tiny-pocket centre in jeans coordinates


def draw_coin(c, r=70):
    circle(c, 0, 0, r)
    fs(c, GOLD, INK, 5)
    circle(c, 0, 0, r * 0.76)
    fs(c, shade(GOLD, 0.15), GOLD_DK, 4)
    c.save()
    _font(c, r * 1.0)
    ext = c.text_extents("¢")
    c.move_to(-ext.x_advance / 2, r * 0.36)
    c.text_path("¢")
    src(c, GOLD_DK)
    c.fill()
    c.restore()
    ellipse(c, -r * 0.4, -r * 0.45, r * 0.22, r * 0.1, -0.6)
    src(c, (1, 1, 1, 0.6))
    c.fill()


def draw_coins(c):
    for (x, y) in ((-70, 40), (70, 40), (0, -45)):
        c.save()
        c.translate(x, y)
        draw_coin(c)
        c.restore()


def draw_pick(c, col="#FF6B2C"):
    k = hexc(col)
    c.move_to(0, 120)
    c.curve_to(-40, 80, -115, -20, -100, -80)
    c.curve_to(-85, -125, 85, -125, 100, -80)
    c.curve_to(115, -20, 40, 80, 0, 120)
    c.close_path()
    g = cairo.LinearGradient(0, -120, 0, 120)
    g.add_color_stop_rgba(0, *shade(k, 0.3)[:3], 1)
    g.add_color_stop_rgba(1, *shade(k, -0.15)[:3], 1)
    c.set_source(g)
    c.fill_preserve()
    src(c, INK)
    c.set_line_width(6)
    c.stroke()
    ellipse(c, -40, -60, 28, 12, -0.4)
    src(c, (1, 1, 1, 0.55))
    c.fill()


def draw_phone(c):
    rrect(c, -95, -185, 190, 370, 34)
    fs(c, hexc("#22242B"), INK, 6)
    rrect(c, -80, -170, 160, 340, 24)
    g = cairo.LinearGradient(-80, -170, 80, 170)
    g.add_color_stop_rgba(0, 0.36, 0.55, 1.0, 1)
    g.add_color_stop_rgba(1, 0.62, 0.32, 0.95, 1)
    c.set_source(g)
    c.fill()
    rrect(c, -30, -160, 60, 16, 8)
    src(c, hexc("#22242B"))
    c.fill()
    for i in range(3):
        for j in range(4):
            rrect(c, -62 + i * 46, -110 + j * 56, 34, 34, 9)
            src(c, (1, 1, 1, 0.55))
            c.fill()
    c.move_to(-60, -170)
    c.line_to(10, -170)
    c.line_to(-80, 0)
    c.line_to(-80, -150)
    c.close_path()
    src(c, (1, 1, 1, 0.12))
    c.fill()


def draw_watch(c, cracked=False, t=0.0, chain=True):
    """Gold pocket watch, case radius 150; chain trailing up-right."""
    if chain:
        for i in range(14):
            a = i / 13
            x = 30 + a * 210 + math.sin(a * 3.0) * 20
            y = -185 - a * 120 + a * a * 70
            ellipse(c, x, y, 15, 9, 0.5 + a)
            fs(c, None, GOLD_DK, 9)
            ellipse(c, x, y, 15, 9, 0.5 + a)
            fs(c, None, GOLD, 5)
    # crown + bow
    c.arc(0, -195, 34, 0, 2 * math.pi)
    fs(c, None, INK, 14)
    c.arc(0, -195, 34, 0, 2 * math.pi)
    fs(c, None, GOLD, 8)
    rrect(c, -22, -178, 44, 34, 8)
    fs(c, GOLD, INK, 5)
    # case
    circle(c, 0, 0, 152)
    g = cairo.RadialGradient(-50, -60, 20, 0, 0, 160)
    g.add_color_stop_rgba(0, *shade(GOLD, 0.45)[:3], 1)
    g.add_color_stop_rgba(1, *GOLD_DK[:3], 1)
    c.set_source(g)
    c.fill_preserve()
    src(c, INK)
    c.set_line_width(7)
    c.stroke()
    circle(c, 0, 0, 120)
    fs(c, hexc("#FFFDF3"), INK, 5)
    for k in range(12):
        a = k / 12 * 2 * math.pi
        r0 = 98 if k % 3 else 88
        line(c, [(math.sin(a) * r0, -math.cos(a) * r0), (math.sin(a) * 110, -math.cos(a) * 110)], INK, 6 if k % 3 == 0 else 3.5)
    ha = t * 0.6 + 1.9
    ma = t * 5.0 + 0.2
    if cracked:
        ha, ma = 2.6, 4.0
    line(c, [(0, 0), (math.sin(ha) * 55, -math.cos(ha) * 55)], INK, 9)
    line(c, [(0, 0), (math.sin(ma) * 88, -math.cos(ma) * 88)], INK, 5.5)
    circle(c, 0, 0, 9)
    fs(c, hexc("#C0392B"), INK, 3)
    if cracked:
        cx0, cy0 = 30, -35
        for (a, l) in ((0.2, 95), (1.3, 80), (2.4, 110), (3.3, 70), (4.3, 100), (5.4, 85)):
            pts = [(cx0, cy0)]
            x, y = cx0, cy0
            for k in range(3):
                aa = a + (0.35 if k % 2 else -0.3)
                x += math.cos(aa) * l / 3
                y += math.sin(aa) * l / 3
                pts.append((x, y))
            line(c, pts, (0.15, 0.15, 0.2, 0.9), 3.2)
        circle(c, cx0, cy0, 10)
        src(c, (0.15, 0.15, 0.2, 0.8))
        c.fill()
        # sproing
        pts = [(110 + 14 * math.sin(k * 1.2), -110 - k * 9) for k in range(12)]
        line(c, pts, hexc("#8E9AA6"), 5)
    else:
        ellipse(c, -55, -60, 40, 18, -0.7)
        src(c, (1, 1, 1, 0.45))
        c.fill()


def draw_clock(c, t):
    draw_watch(c, False, t, chain=False)


def draw_hat(c):
    """Cowboy hat, ~330 wide."""
    brown, dk = hexc("#9A6234"), hexc("#6B3F1D")
    c.move_to(-165, 30)
    c.curve_to(-170, -20, -110, 10, -80, 5)
    c.line_to(80, 5)
    c.curve_to(110, 10, 170, -20, 165, 30)
    c.curve_to(140, 75, -140, 75, -165, 30)
    c.close_path()
    fs(c, brown, INK, 6)
    c.move_to(-88, 10)
    c.curve_to(-100, -70, -70, -110, -30, -100)
    c.curve_to(-10, -85, 10, -85, 30, -100)
    c.curve_to(70, -110, 100, -70, 88, 10)
    c.close_path()
    fs(c, shade(brown, 0.08), INK, 6)
    c.rectangle(-88, -22, 176, 26)
    fs(c, dk, INK, 4)


def draw_pickaxe(c):
    c.save()
    c.rotate(-0.6)
    rrect(c, -14, -150, 28, 300, 10)
    fs(c, hexc("#A8743F"), INK, 6)
    c.move_to(-150, -120)
    c.curve_to(-60, -190, 60, -190, 150, -120)
    c.curve_to(60, -160, -60, -160, -150, -120)
    c.close_path()
    fs(c, hexc("#9AA3AE"), INK, 6)
    rrect(c, -24, -170, 48, 44, 8)
    fs(c, hexc("#6E7782"), INK, 5)
    c.restore()


def draw_x(c, r=120):
    for a in (math.pi / 4, -math.pi / 4):
        c.save()
        c.rotate(a)
        rrect(c, -r, -r * 0.24, 2 * r, r * 0.48, r * 0.12)
        fs(c, hexc("#E8302A"), INK, 7)
        c.restore()
    c.save()
    c.rotate(math.pi / 4)
    rrect(c, -r * 0.24 + 4, -r + 4, r * 0.48 - 8, 2 * r - 8, r * 0.1)
    src(c, hexc("#E8302A"))
    c.fill()
    c.restore()


def draw_check(c):
    c.move_to(-120, 0)
    c.line_to(-40, 80)
    c.line_to(130, -110)
    src(c, INK)
    c.set_line_width(70)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.stroke_preserve()
    src(c, hexc("#2FCB5A"))
    c.set_line_width(52)
    c.stroke()


def draw_ring(c, r=110):
    circle(c, 0, 0, r)
    src(c, INK)
    c.set_line_width(22)
    c.stroke()
    circle(c, 0, 0, r)
    src(c, hexc("#FF2E2E"))
    c.set_line_width(14)
    c.stroke()


def draw_arrow(c):
    """Red arrow pointing left, ~260 long."""
    c.move_to(-130, 0)
    c.line_to(-20, -80)
    c.line_to(-20, -36)
    c.line_to(130, -36)
    c.line_to(130, 36)
    c.line_to(-20, 36)
    c.line_to(-20, 80)
    c.close_path()
    g = cairo.LinearGradient(0, -80, 0, 80)
    g.add_color_stop_rgba(0, 1, 0.35, 0.3, 1)
    g.add_color_stop_rgba(1, 0.78, 0.08, 0.08, 1)
    c.set_source(g)
    c.fill_preserve()
    src(c, INK)
    c.set_line_width(7)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.stroke()


def draw_burst(c, r=170, mark="?"):
    n = 14
    for k, (rr, col) in enumerate(((r, "#FFB300"), (r * 0.82, "#FFE24A"))):
        c.new_path()
        for i in range(2 * n):
            a = i / (2 * n) * 2 * math.pi
            q = rr if i % 2 == 0 else rr * 0.72
            (c.move_to if i == 0 else c.line_to)(math.cos(a) * q, math.sin(a) * q)
        c.close_path()
        fs(c, hexc(col), INK if k == 0 else None, 6)
    _font(c, r * 1.05)
    ext = c.text_extents(mark)
    c.move_to(-ext.x_advance / 2 - 4, r * 0.38)
    c.text_path(mark)
    g = cairo.LinearGradient(0, -r * 0.5, 0, r * 0.4)
    g.add_color_stop_rgba(0, 0.85, 0.15, 0.35, 1)
    g.add_color_stop_rgba(1, 0.2, 0.35, 0.85, 1)
    src(c, INK)
    c.set_line_width(14)
    c.stroke_preserve()
    c.set_source(g)
    c.fill()


def draw_sunglasses(c):
    for s in (-1, 1):
        c.move_to(s * 12, -26)
        c.line_to(s * 108, -30)
        c.curve_to(s * 112, 20, s * 70, 40, s * 40, 30)
        c.curve_to(s * 18, 22, s * 10, 0, s * 12, -26)
        c.close_path()
        fs(c, hexc("#121318"), INK, 5)
        c.move_to(s * 30, -14)
        c.line_to(s * 60, -16)
        src(c, (1, 1, 1, 0.5))
        c.set_line_width(6)
        c.stroke()
    line(c, [(-14, -22), (14, -22)], hexc("#121318"), 9)


# ------------------------------------------------------------------ Just Needy, posable
# Body units follow people.draw_jn_full: feet at y=0, head centre (0, -530), head radius 72.
HEAD_Y, HEAD_R = -530, 72
SHOULDER = (82, -420)

POSES = {
    # (elbow, hand) for viewer-left arm (s=-1) and viewer-right arm (s=+1)
    "think": (((-130, -330), (-40, -452)), ((128, -350), (72, -282))),
    "shrug": (((-150, -360), (-200, -455)), ((150, -360), (200, -455))),
    "angry": (((-160, -470), (-140, -600)), ((160, -470), (140, -600))),
    "point": (((-128, -350), (-72, -282)), ((150, -470), (215, -575))),
    "hold":  (((-128, -350), (-72, -282)), ((150, -330), (205, -400))),
    "slump": (((-108, -330), (-112, -240)), ((108, -330), (112, -240))),
    "wave":  (((-128, -350), (-72, -282)), ((165, -430), (190, -560))),
}


class Look:
    def __init__(self, expr=None, head="#FFFFFF", angry=False, sunglasses=False, sweat=False, tilt=0.0):
        self.expr = expr or Expr()
        self.head = head
        self.angry = angry
        self.sunglasses = sunglasses
        self.sweat = sweat
        self.tilt = tilt

    def key(self):
        return (self.expr.key(), self.head, self.angry, self.sunglasses, self.sweat, round(self.tilt, 2))


def _arm(c, sh, el, hd, fist=False, point=False):
    pts = [sh, el, hd]
    c.new_path()
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    src(c, INK)
    c.set_line_width(40)
    c.stroke_preserve()
    src(c, JN_BLUE)
    c.set_line_width(29)
    c.stroke()
    # cuff
    dx, dy = hd[0] - el[0], hd[1] - el[1]
    L = math.hypot(dx, dy) or 1
    ux, uy = dx / L, dy / L
    cxp, cyp = hd[0] - ux * 16, hd[1] - uy * 16
    line(c, [(cxp - uy * 15, cyp + ux * 15), (cxp + uy * 15, cyp - ux * 15)], JN_BLUE_DK, 9)
    circle(c, hd[0] + ux * 6, hd[1] + uy * 6, 21 if fist else 19)
    fs(c, WHITE, INK, 5)
    if point:
        line(c, [(hd[0] + ux * 14, hd[1] + uy * 14), (hd[0] + ux * 44, hd[1] + uy * 44)], INK, 17)
        line(c, [(hd[0] + ux * 14, hd[1] + uy * 14), (hd[0] + ux * 44, hd[1] + uy * 44)], WHITE, 9)


def _torso(c):
    c.move_to(-70, -246)
    c.curve_to(-74, -320, -86, -390, -84, -418)
    c.curve_to(-82, -444, -60, -452, -36, -452)
    c.line_to(36, -452)
    c.curve_to(60, -452, 82, -444, 84, -418)
    c.curve_to(86, -390, 74, -320, 70, -246)
    c.curve_to(70, -236, 64, -232, 54, -232)
    c.line_to(-54, -232)
    c.curve_to(-64, -232, -70, -236, -70, -246)
    c.close_path()


def draw_jn(c, pose="think", look=None):
    """Full-body Just Needy (character sheet: white round head, blue hoodie, black stick legs)."""
    look = look or Look()
    c.save()
    c.translate(0, 300)  # centre the 600-unit figure on the sticker origin
    lw = 5.0
    spread = 8 if pose in ("angry", "shrug") else 0
    for s in (-1, 1):
        line(c, [(s * 22, -250), (s * (24 + spread), -18)], INK, 13)
        ellipse(c, s * (30 + spread), -10, 22, 10)
        fs(c, INK, None, 0)
    ellipse(c, 0, -432, 62, 26)
    fs(c, JN_BLUE_DK, INK, lw)
    _torso(c)
    fs(c, JN_BLUE, INK, lw)
    c.save()
    _torso(c)
    c.clip()
    c.rectangle(-90, -258, 180, 30)
    src(c, JN_BLUE_DK)
    c.fill()
    c.rectangle(16, -450, 70, 192)
    src(c, JN_BLUE_LT, 0.35)
    c.fill()
    c.restore()
    line(c, [(-71, -258), (71, -258)], INK, 3)
    c.move_to(-56, -272)
    c.line_to(-44, -326)
    c.line_to(44, -326)
    c.line_to(56, -272)
    fs(c, None, shade(JN_BLUE_DK, -0.2), 4)
    c.move_to(-40, -452)
    c.curve_to(-30, -430, 30, -430, 40, -452)
    fs(c, None, INK, 3.5)
    for s in (-1, 1):
        line(c, [(s * 12, -444), (s * 14, -386)], hexc("#F4F4F4"), 5)
    c.rectangle(-8, -470, 16, 26)
    fs(c, WHITE, INK, 4)
    # arms (after torso so gestures read in front)
    if pose == "cross":
        for s in (1, -1):
            _arm(c, (s * 80, -420), (s * 70, -350), (-s * 45, -360))
    else:
        arms = POSES[pose]
        for s, (el, hd) in zip((-1, 1), arms):
            _arm(c, (s * SHOULDER[0], SHOULDER[1]), el, hd, fist=(pose == "angry"),
                 point=(pose == "point" and s == 1))
    # head
    c.save()
    c.translate(0, -466)
    c.rotate(look.tilt)
    c.translate(0, 466)
    hc = hexc(look.head)
    if look.angry:
        circle(c, 0, HEAD_Y, HEAD_R * 1.5)
        g = cairo.RadialGradient(0, HEAD_Y, HEAD_R * 0.8, 0, HEAD_Y, HEAD_R * 1.5)
        g.add_color_stop_rgba(0, 1, 0.15, 0.1, 0.55)
        g.add_color_stop_rgba(1, 1, 0.15, 0.1, 0)
        c.set_source(g)
        c.fill()
    circle(c, 0, HEAD_Y, HEAD_R)
    if look.angry:
        g = cairo.RadialGradient(0, HEAD_Y + 20, 10, 0, HEAD_Y, HEAD_R)
        g.add_color_stop_rgba(0, 1.0, 0.45, 0.4, 1)
        g.add_color_stop_rgba(1, 0.86, 0.1, 0.1, 1)
        c.set_source(g)
        c.fill_preserve()
        src(c, INK)
        c.set_line_width(lw + 0.5)
        c.stroke()
    else:
        fs(c, hc, INK, lw + 0.5)
    jn_face(c, 0, HEAD_Y, HEAD_R, look.expr)
    if look.angry:
        for s in (-1, 1):
            line(c, [(s * 42, HEAD_Y - 42), (s * 10, HEAD_Y - 26)], INK, 9)
    if look.sweat:
        c.move_to(60, HEAD_Y - 40)
        c.curve_to(48, HEAD_Y - 18, 56, HEAD_Y - 6, 66, HEAD_Y - 8)
        c.curve_to(76, HEAD_Y - 10, 76, HEAD_Y - 24, 60, HEAD_Y - 40)
        fs(c, hexc("#7FD3FF"), INK, 3)
    if look.sunglasses:
        c.save()
        c.translate(0, HEAD_Y - 10)
        c.scale(0.62, 0.62)
        draw_sunglasses(c)
        c.restore()
    c.restore()
    c.restore()


def jn_sticker(pose, look=None):
    look = look or Look()
    return sticker(("jn", pose, look.key()), 560, 700, lambda c: draw_jn(c, pose, look), border=12)


def jn_head_offset(s=1.0):
    """Head centre relative to the sticker origin, for props that land on the head."""
    return 0, (HEAD_Y + 300) * s
