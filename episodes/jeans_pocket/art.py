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


STYLE = "paper"  # "paper": scissor-cut graph-paper stickers (reference look); "smooth": old rounded offset


def _paper_layers(a, b, res, key):
    """Reference-style die cut: a polygon cut 'by scissors' around the art (straight edges, uneven
    margin, gaps bridged), filled with graph paper, with a wide soft shadow under it."""
    import cv2
    import zlib
    tol = b * 1.5
    dist = distance_transform_edt(a < 0.5)
    m = (dist <= b + tol).astype(np.uint8)
    cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    paper = np.zeros(a.shape, np.uint8)
    polys = [cv2.approxPolyDP(c, tol, True) for c in cnts if cv2.contourArea(c) > 4]
    cv2.fillPoly(paper, polys, 255, lineType=cv2.LINE_AA)
    paper = np.maximum(paper.astype(np.float32) / 255.0, np.clip(b * 0.6 + 0.5 - dist, 0, 1))
    # graph-paper texture, rotated per sticker
    rng = np.random.default_rng(zlib.crc32(repr(key).encode()))
    ang = rng.uniform(-0.5, 0.5)
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(np.float32)
    u = (xx * math.cos(ang) + yy * math.sin(ang)) / res
    v = (-xx * math.sin(ang) + yy * math.cos(ang)) / res
    cell = 24.0
    du = np.abs(((u + rng.uniform(0, cell)) % cell) - cell / 2)
    dv = np.abs(((v + rng.uniform(0, cell)) % cell) - cell / 2)
    line = np.clip(1.0 - (np.minimum(cell / 2 - du, cell / 2 - dv) - 0.4) / 1.0, 0, 1)
    shadow = gaussian_filter(paper, 11 * res)
    sy, sx = int(7 * res), int(3 * res)
    sh_a = np.zeros_like(shadow)
    sh_a[sy:, sx:] = shadow[:-sy or None, :-sx or None]
    # faint grey rim so the cut reads on white backgrounds too
    rim = np.clip(paper - np.clip(distance_transform_edt(paper > 0.5) - 1.2 * res, 0, 1), 0, 1) * 0.55
    return [(sh_a * 0.42, (0.16, 0.19, 0.27)), (paper, (0.975, 0.98, 0.985)),
            (paper * line * 0.55, (0.74, 0.81, 0.89)), (rim, (0.80, 0.83, 0.87))]


def sticker(key, w, h, draw, border=13, res=1.0):
    """Rasterise `draw(cx)` (centred, design size w x h) with die-cut border + shadow.
    Returns (surface, half_w, half_h, res)."""
    if key in _CACHE:
        return _CACHE[key]
    pad = int(border * 4.2 + 44) if STYLE == "paper" else int(border * 2.6 + 18)
    sw, sh = int((w + 2 * pad) * res), int((h + 2 * pad) * res)
    art = cairo.ImageSurface(cairo.FORMAT_ARGB32, sw, sh)
    c = cairo.Context(art)
    c.translate(sw / 2, sh / 2)
    c.scale(res, res)
    draw(c)
    art.flush()
    a = _arr(art)[..., 3].astype(np.float32) / 255.0
    b = border * res
    if STYLE == "paper":
        layers = _paper_layers(a, b, res, key)
    else:
        dist = distance_transform_edt(a < 0.5)
        outline = np.clip(b + 0.5 - dist, 0, 1)
        inner = np.clip(b - 2.0 * res + 0.5 - dist, 0, 1)
        shadow = gaussian_filter(outline, 7 * res)
        # shadow (offset down-right), then edge ring, then white, then the art
        sy, sx = int(9 * res), int(4 * res)
        sh_a = np.zeros_like(shadow)
        sh_a[sy:, sx:] = shadow[:-sy or None, :-sx or None]
        layers = [(sh_a * 0.30, (0.20, 0.25, 0.33)), (outline, EDGE[:3]), (inner, (1, 1, 1))]
    out = cairo.ImageSurface(cairo.FORMAT_ARGB32, sw, sh)
    o = _arr(out)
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
            if STYLE == "paper":
                # reference title look: flat pure colour, thin near-black outline, no gloss
                path()
                src(c, inkc)
                c.set_line_width(size * 0.075)
                c.stroke()
                path()
                g = cairo.LinearGradient(0, base - size * 0.8, 0, base)
                g.add_color_stop_rgba(0, *col[:3], 1)
                g.add_color_stop_rgba(0.7, *col[:3], 1)
                g.add_color_stop_rgba(1, *shade(col, -0.12)[:3], 1)
                c.set_source(g)
                c.fill()
                continue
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
# Chibi proportions: feet at y=0, big head (radius 110, centre y=-330), short hoodie body, short legs.
HEAD_Y, HEAD_R = -330, 110
FIG_MID = 215            # the figure spans y = -440..0; the sticker is centred on y = -FIG_MID
SHOULDER = (66, -196)
INK2 = hexc("#1B1E2B")
HOOD_SHADE = hexc("#2448B8")

POSES = {
    # (elbow, hand) for viewer-left arm (s=-1) and viewer-right arm (s=+1)
    "think": (((-118, -128), (-62, -206)), ((112, -140), (78, -104))),
    "shrug": (((-122, -150), (-160, -214)), ((122, -150), (160, -214))),
    "angry": (((-150, -230), (-168, -318)), ((150, -230), (168, -318))),
    "point": (((-112, -140), (-78, -104)), ((124, -236), (178, -300))),
    "hold":  (((-112, -140), (-78, -104)), ((126, -150), (176, -196))),
    "slump": (((-92, -132), (-98, -78)), ((92, -132), (98, -78))),
    "wave":  (((-112, -140), (-78, -104)), ((134, -210), (150, -300))),
}


class Look:
    def __init__(self, expr=None, head="#FFFFFF", angry=False, sunglasses=False, sweat=False, tilt=0.0,
                 eyes="normal", mouth_open=0):
        self.expr = expr or Expr()
        self.head = head
        self.angry = angry
        self.sunglasses = sunglasses
        self.sweat = sweat
        self.tilt = tilt
        self.eyes = eyes              # normal | shock | squint | tears
        self.mouth_open = mouth_open  # 0 closed (expr mouth), 1 small, 2 wide (talking / shouting)

    def key(self):
        return (self.expr.key(), self.head, self.angry, self.sunglasses, self.sweat, round(self.tilt, 2),
                self.eyes, self.mouth_open)

    def talking(self, level):
        import copy
        o = copy.copy(self)
        o.mouth_open = level
        return o


def _arm(c, sh, el, hd, fist=False, point=False):
    c.new_path()
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(*sh)
    c.curve_to(*el, *el, *hd)  # soft, bendy cartoon arm
    src(c, INK2)
    c.set_line_width(38)
    c.stroke_preserve()
    src(c, JN_BLUE)
    c.set_line_width(27)
    c.stroke()
    dx, dy = hd[0] - el[0], hd[1] - el[1]
    L = math.hypot(dx, dy) or 1
    ux, uy = dx / L, dy / L
    # cuff band
    cxp, cyp = hd[0] - ux * 13, hd[1] - uy * 13
    c.new_path()
    c.move_to(cxp - uy * 15, cyp + ux * 15)
    c.line_to(cxp + uy * 15, cyp - ux * 15)
    src(c, INK2)
    c.set_line_width(13)
    c.stroke()
    c.move_to(cxp - uy * 13, cyp + ux * 13)
    c.line_to(cxp + uy * 13, cyp - ux * 13)
    src(c, JN_BLUE_DK)
    c.set_line_width(8)
    c.stroke()
    # round mitten hand with a tiny thumb
    hx, hy = hd[0] + ux * 8, hd[1] + uy * 8
    r = 21 if fist else 19
    circle(c, hx - uy * 13, hy + ux * 13, r * 0.45)
    fs(c, WHITE, INK2, 4.5)
    circle(c, hx, hy, r)
    fs(c, WHITE, INK2, 5)
    if point:
        line(c, [(hx + ux * 10, hy + uy * 10), (hx + ux * 36, hy + uy * 36)], INK2, 16)
        line(c, [(hx + ux * 10, hy + uy * 10), (hx + ux * 36, hy + uy * 36)], WHITE, 8)


def _body(c):
    """Rounded pear-shaped hoodie."""
    c.move_to(-50, -214)
    c.curve_to(-78, -210, -92, -180, -94, -150)
    c.curve_to(-98, -120, -100, -100, -92, -84)
    c.curve_to(-86, -74, -70, -70, -52, -70)
    c.line_to(52, -70)
    c.curve_to(70, -70, 86, -74, 92, -84)
    c.curve_to(100, -100, 98, -120, 94, -150)
    c.curve_to(92, -180, 78, -210, 50, -214)
    c.close_path()


def draw_jn(c, pose="think", look=None):
    """Just Needy, chibi: white round head, black oval eyes, blue hoodie (hood down), white strings,
    black stick legs."""
    look = look or Look()
    c.save()
    c.translate(0, FIG_MID)
    spread = 8 if pose in ("angry", "shrug") else 0
    # legs + shoes
    for s in (-1, 1):
        line(c, [(s * 26, -80), (s * (28 + spread), -16)], INK2, 15)
        c.save()
        c.translate(s * (36 + spread), -12)
        ellipse(c, 0, 0, 27, 15)
        fs(c, hexc("#2A2D3A"), INK2, 4)
        ellipse(c, -s * 6, -5, 10, 4)
        src(c, (1, 1, 1, 0.35))
        c.fill()
        c.restore()
    # hoodie body with soft shading
    _body(c)
    g = cairo.LinearGradient(-95, 0, 95, 0)
    g.add_color_stop_rgba(0, *shade(JN_BLUE, 0.12)[:3], 1)
    g.add_color_stop_rgba(0.6, *JN_BLUE[:3], 1)
    g.add_color_stop_rgba(1, *HOOD_SHADE[:3], 1)
    c.set_source(g)
    c.fill_preserve()
    src(c, INK2)
    c.set_line_width(6)
    c.stroke()
    c.save()
    _body(c)
    c.clip()
    c.rectangle(-110, -94, 220, 30)          # ribbed hem
    src(c, JN_BLUE_DK)
    c.fill()
    for k in range(-90, 100, 14):
        line(c, [(k, -92), (k, -72)], shade(JN_BLUE_DK, -0.15), 2)
    ellipse(c, -48, -170, 22, 40, 0.3)       # sheen
    src(c, (1, 1, 1, 0.13))
    c.fill()
    c.restore()
    line(c, [(-96, -94), (96, -94)], INK2, 3.5)
    # kangaroo pocket
    c.move_to(-58, -100)
    c.curve_to(-56, -118, -46, -146, -36, -150)
    c.line_to(36, -150)
    c.curve_to(46, -146, 56, -118, 58, -100)
    c.close_path()
    fs(c, shade(JN_BLUE, -0.06), INK2, 4)
    line(c, [(-36, -150), (-50, -104)], shade(JN_BLUE_DK, -0.2), 3)
    line(c, [(36, -150), (50, -104)], shade(JN_BLUE_DK, -0.2), 3)
    def arms():
        _arms(c, pose)
    if pose != "think":
        arms()
    # hood bunched around the neck (hood down) + drawstrings
    c.move_to(-70, -206)
    c.curve_to(-68, -238, 68, -238, 70, -206)
    c.curve_to(48, -188, -48, -188, -70, -206)
    c.close_path()
    fs(c, HOOD_SHADE, INK2, 5)
    c.move_to(-46, -210)
    c.curve_to(-30, -196, 30, -196, 46, -210)
    fs(c, None, shade(HOOD_SHADE, -0.3), 3)
    for s in (-1, 1):
        c.move_to(s * 16, -200)
        c.curve_to(s * 20, -180, s * 14, -168, s * 20, -150)
        src(c, INK2)
        c.set_line_width(8)
        c.stroke_preserve()
        src(c, hexc("#FFFFFF"))
        c.set_line_width(4.5)
        c.stroke()
        rrect(c, s * 20 - 5, -154, 10, 14, 4)
        fs(c, hexc("#DDE3EC"), INK2, 2.5)
    # head
    c.save()
    c.translate(0, -215)
    c.rotate(look.tilt)
    c.translate(0, 215)
    if look.angry:
        circle(c, 0, HEAD_Y, HEAD_R * 1.45)
        g = cairo.RadialGradient(0, HEAD_Y, HEAD_R * 0.8, 0, HEAD_Y, HEAD_R * 1.45)
        g.add_color_stop_rgba(0, 1, 0.15, 0.1, 0.55)
        g.add_color_stop_rgba(1, 1, 0.15, 0.1, 0)
        c.set_source(g)
        c.fill()
    circle(c, 0, HEAD_Y, HEAD_R)
    if look.angry:
        g = cairo.RadialGradient(-30, HEAD_Y - 30, 10, 0, HEAD_Y, HEAD_R)
        g.add_color_stop_rgba(0, 1.0, 0.5, 0.45, 1)
        g.add_color_stop_rgba(1, 0.86, 0.1, 0.1, 1)
    else:
        g = cairo.RadialGradient(-34, HEAD_Y - 40, 10, 0, HEAD_Y, HEAD_R)
        g.add_color_stop_rgba(0, 1, 1, 1, 1)
        g.add_color_stop_rgba(0.72, 0.985, 0.99, 1.0, 1)
        g.add_color_stop_rgba(1, 0.86, 0.89, 0.95, 1)
    c.set_source(g)
    c.fill_preserve()
    src(c, INK2)
    c.set_line_width(7)
    c.stroke()
    # little gloss on the head
    ellipse(c, -52, HEAD_Y - 62, 20, 10, -0.6)
    src(c, (1, 1, 1, 0.9 if not look.angry else 0.5))
    c.fill()
    face(c, 0, HEAD_Y, HEAD_R, look)
    if look.angry:
        for s in (-1, 1):
            line(c, [(s * 58, HEAD_Y - 38), (s * 14, HEAD_Y - 18)], INK2, 11)
    if look.sweat:
        c.move_to(88, HEAD_Y - 50)
        c.curve_to(72, HEAD_Y - 20, 82, HEAD_Y - 4, 94, HEAD_Y - 6)
        c.curve_to(108, HEAD_Y - 8, 108, HEAD_Y - 28, 88, HEAD_Y - 50)
        fs(c, hexc("#7FD3FF"), INK2, 3.5)
    if look.sunglasses:
        c.save()
        c.translate(0, HEAD_Y - 4)
        c.scale(0.74, 0.74)
        draw_sunglasses(c)
        c.restore()
    c.restore()
    if pose == "think":
        arms()
    c.restore()


def _arms(c, pose):
    if pose == "cross":
        for s in (1, -1):
            _arm(c, (s * SHOULDER[0], SHOULDER[1]), (s * 52, -140), (-s * 34, -150))
    else:
        for s, (el, hd) in zip((-1, 1), POSES[pose]):
            _arm(c, (s * SHOULDER[0], SHOULDER[1]), el, hd, fist=(pose == "angry"), point=(pose == "point" and s == 1))


def face(c, x, y, hr, look):
    """Just Needy face with eye variants and talking mouths (geometry follows people.jn_face)."""
    e = look.expr
    lx, ly = e.look
    ex0, ey0 = x + lx * hr * 0.14, y - hr * 0.02 + ly * hr * 0.1
    for s_ in (-1, 1):
        ex = ex0 + s_ * hr * 0.3
        if look.eyes == "shock":
            circle(c, ex, ey0 - hr * 0.02, hr * 0.2)
            fs(c, WHITE, INK, hr * 0.05)
            circle(c, ex + lx * hr * 0.06, ey0 - hr * 0.02 + ly * hr * 0.05, hr * 0.065)
            fs(c, INK, None, 0)
        elif look.eyes == "squint":
            c.new_path()
            c.arc(ex, ey0 + hr * 0.08, hr * 0.12, math.pi * 1.15, math.pi * 1.85)
            src(c, INK)
            c.set_line_width(hr * 0.065)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.stroke()
        else:
            ry = hr * (0.17 + 0.03 * e.brows)
            ellipse(c, ex, ey0, hr * 0.1, ry)
            fs(c, INK, None, 0)
            circle(c, ex - hr * 0.03, ey0 - ry * 0.45, hr * 0.038)
            fs(c, WHITE, None, 0)
            circle(c, ex + hr * 0.035, ey0 + ry * 0.4, hr * 0.018)
            fs(c, WHITE, None, 0)
        if look.eyes == "tears":
            c.move_to(ex - hr * 0.06, ey0 + hr * 0.12)
            c.curve_to(ex - hr * 0.12, ey0 + hr * 0.5, ex + hr * 0.12, ey0 + hr * 0.55, ex + hr * 0.06, ey0 + hr * 0.12)
            fs(c, hexc("#6CC8FF"), hexc("#2A7FC0"), hr * 0.03)
        if e.brows > 0.02 and not look.angry:
            by = ey0 - hr * (0.27 + 0.1 * e.brows) - (hr * 0.08 if look.eyes == "shock" else 0)
            c.new_path()
            c.arc(ex, by + hr * 0.12, hr * 0.13, math.pi * 1.2, math.pi * 1.8)
            src(c, INK, min(1.0, e.brows * 1.5))
            c.set_line_width(hr * 0.055)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.stroke()
    if not look.angry and not look.sunglasses:  # rosy cheeks
        for s_ in (-1, 1):
            ellipse(c, x + s_ * hr * 0.55 + lx * hr * 0.08, y + hr * 0.25, hr * 0.14, hr * 0.08)
            src(c, (1.0, 0.52, 0.6, 0.45))
            c.fill()
    mx, my = x + lx * hr * 0.1, y + hr * 0.1 + ly * hr * 0.05
    c.new_path()
    if look.mouth_open:
        big = look.mouth_open == 2
        w_, h_ = hr * (0.2 if big else 0.13), hr * (0.2 if big else 0.1)
        cy_ = my + hr * 0.22
        c.move_to(mx - w_, cy_ - h_ * 0.35)
        c.curve_to(mx - w_ * 0.9, cy_ + h_ * 1.1, mx + w_ * 0.9, cy_ + h_ * 1.1, mx + w_, cy_ - h_ * 0.35)
        c.curve_to(mx + w_ * 0.4, cy_ - h_ * 0.6, mx - w_ * 0.4, cy_ - h_ * 0.6, mx - w_, cy_ - h_ * 0.35)
        c.close_path()
        fs(c, hexc("#3A0E12"), INK, hr * 0.05)
        if big:
            ellipse(c, mx, cy_ + h_ * 0.55, w_ * 0.5, h_ * 0.32)
            fs(c, hexc("#FF6F7D"), None, 0)
        return
    jn_face_mouth(c, mx, my, hr, e.mouth)


def jn_face_mouth(c, mx, my, hr, mouth):
    if mouth == "o":
        ellipse(c, mx, my + hr * 0.22, hr * 0.07, hr * 0.09)
        fs(c, INK, None, 0)
    elif mouth == "flat":
        line(c, [(mx - hr * 0.12, my + hr * 0.22), (mx + hr * 0.12, my + hr * 0.22)], INK, hr * 0.06)
    elif mouth == "frown":
        c.new_path()
        c.arc(mx, my + hr * 0.42, hr * 0.18, math.pi * 1.2, math.pi * 1.8)
        src(c, INK)
        c.set_line_width(hr * 0.07)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.stroke()
    elif mouth == "grin":
        c.arc(mx, my, hr * 0.26, math.pi * 0.12, math.pi * 0.88)
        c.close_path()
        fs(c, hexc("#3A0E12"), INK, hr * 0.04)
        ellipse(c, mx, my + hr * 0.19, hr * 0.1, hr * 0.045)
        fs(c, hexc("#FF6F7D"), None, 0)
    else:
        c.arc(mx, my, hr * 0.24, math.pi * 0.25, math.pi * 0.75)
        src(c, INK)
        c.set_line_width(hr * 0.07)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.stroke()


def draw_subscribe(c):
    """Red SUBSCRIBE button, 300 x 96."""
    rrect(c, -150, -48, 300, 96, 22)
    g = cairo.LinearGradient(0, -48, 0, 48)
    g.add_color_stop_rgba(0, 1.0, 0.25, 0.22, 1)
    g.add_color_stop_rgba(1, 0.78, 0.04, 0.04, 1)
    c.set_source(g)
    c.fill_preserve()
    src(c, INK)
    c.set_line_width(6)
    c.stroke()
    _font(c, 50)
    ext = c.text_extents("SUBSCRIBE")
    c.move_to(-ext.x_advance / 2, 20)
    c.text_path("SUBSCRIBE")
    src(c, WHITE)
    c.fill()


def jn_sticker(pose, look=None):
    look = look or Look()
    return sticker(("jn", pose, look.key()), 470, 500, lambda c: draw_jn(c, pose, look), border=12)


def jn_head_offset(s=1.0):
    """Head centre relative to the sticker origin, for props that land on the head."""
    return 0, (HEAD_Y + FIG_MID) * s
