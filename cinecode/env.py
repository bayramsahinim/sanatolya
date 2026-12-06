"""Atmosphere kit for backgrounds: depth layers, haze, foliage, rocks, and animated ambience.

Static pieces (mountain ranges, trees, rocks, grass) go into cached sets; the animated ones
(clouds drifting, birds, god rays, dust motes, fireflies, torch flames, sea glitter) are drawn per frame.
Everything is seeded, so a frame always looks the same.
"""
import math

import cairo
import numpy as np

from cinecode.chibi import INK, glow, _fs, _smooth, _ell, _limb, _cloud, _src, _sparkle
from cinecode.core import W, H, hexc, shade, mix, clamp


def vg(y0, y1, c0, c1):
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgba(0, *(hexc(c0) if isinstance(c0, str) else c0))
    g.add_color_stop_rgba(1, *(hexc(c1) if isinstance(c1, str) else c1))
    return g


def sky(cr, stops, y1=H):
    g = cairo.LinearGradient(0, 0, 0, y1)
    for o, c in stops:
        g.add_color_stop_rgba(o, *hexc(c))
    cr.set_source(g)
    cr.paint()


def haze(cr, y0, y1, col, a):
    """A band of air between depth layers (atmospheric perspective)."""
    g = cairo.LinearGradient(0, y0, 0, y1)
    c = hexc(col)
    g.add_color_stop_rgba(0, *c[:3], 0)
    g.add_color_stop_rgba(0.6, *c[:3], a)
    g.add_color_stop_rgba(1, *c[:3], a * 0.6)
    cr.rectangle(0, y0, W, y1 - y0)
    cr.set_source(g)
    cr.fill()


def range_(cr, base, amp, seed, col, top_col=None, rough=0.5, peaks=5, outline=0, snow=None):
    """A mountain range silhouette across the screen."""
    rng = np.random.default_rng(seed)
    xs = np.linspace(-80, W + 80, 60)
    ph = rng.random(4) * 6
    ys = []
    for x in xs:
        u = x / W * peaks
        y = base - amp * (0.55 + 0.3 * math.sin(u * 2.1 + ph[0]) + 0.15 * math.sin(u * 5.3 + ph[1])
                          + rough * 0.1 * math.sin(u * 13 + ph[2]))
        ys.append(y)
    cr.move_to(xs[0], H + 10)
    for x, y in zip(xs, ys):
        cr.line_to(x, y)
    cr.line_to(xs[-1], H + 10)
    cr.close_path()
    cr.set_source(vg(base - amp, base + 120, top_col or col, col))
    if outline:
        cr.fill_preserve()
        _src(cr, INK, 0.6)
        cr.set_line_width(outline)
        cr.stroke()
    else:
        cr.fill()
    if snow:
        for x, y in zip(xs, ys):
            if y < base - amp * 0.86:
                _smooth(cr, [(x - 40, y + 26), (x, y - 2), (x + 40, y + 26), (x + 10, y + 20), (x - 10, y + 30)], k=0.4)
                _src(cr, hexc(snow), 0.9)
                cr.fill()
    return list(zip(xs, ys))


def cloud(cr, x, y, rx, ry, lit="#ffffff", shade_col="#c9d3f2", a=1.0, outline=4):
    _cloud(cr, x, y, rx, ry, n=11, bump=0.16)
    path = cr.copy_path()
    cr.set_source(vg(y - ry, y + ry, (*hexc(lit)[:3], a), (*hexc(shade_col)[:3], a)))
    cr.fill()
    if outline:
        cr.append_path(path)
        _src(cr, INK, 0.35 * a)
        cr.set_line_width(outline)
        cr.stroke()


def drifting_clouds(cr, T, spec, lit="#ffffff", shade_col="#c9d3f2", a=0.95):
    """spec = [(x, y, rx, ry, speed px/s), ...]; wraps around the screen."""
    for (x, y, rx, ry, sp) in spec:
        xx = (x + T * sp) % (W + 2 * rx + 200) - rx - 100
        cloud(cr, xx, y, rx, ry, lit, shade_col, a)


def birds(cr, T, n=5, y=220, seed=1, col=(0.1, 0.08, 0.15, 0.8), speed=70, scale=1.0):
    rng = np.random.default_rng(seed)
    for k in range(n):
        x0, yy, sp = rng.random() * W, y + rng.random() * 120, speed * (0.7 + 0.6 * rng.random())
        x = (x0 + T * sp) % (W + 200) - 100
        flap = math.sin(T * 9 + k * 1.7)
        s = (10 + 6 * rng.random()) * scale
        cr.move_to(x - s, yy - flap * s * 0.5)
        cr.curve_to(x - s * 0.5, yy - s * 0.6, x - s * 0.2, yy - s * 0.2, x, yy)
        cr.curve_to(x + s * 0.2, yy - s * 0.2, x + s * 0.5, yy - s * 0.6, x + s, yy - flap * s * 0.5)
        _src(cr, col)
        cr.set_line_width(3.5 * scale)
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.stroke()


def god_rays(cr, x, y, ang, spread, length, T, col="#fff3c4", a=0.18, n=6):
    """Soft beams fanning out from (x, y), slowly breathing."""
    c = hexc(col)
    for k in range(n):
        th = ang + spread * (k / (n - 1) - 0.5)
        w = 0.05 + 0.03 * math.sin(T * 0.7 + k * 1.3)
        cr.move_to(x, y)
        cr.line_to(x + math.cos(th - w) * length, y + math.sin(th - w) * length)
        cr.line_to(x + math.cos(th + w) * length, y + math.sin(th + w) * length)
        cr.close_path()
        g = cairo.RadialGradient(x, y, 0, x, y, length)
        g.add_color_stop_rgba(0, *c[:3], a * (0.7 + 0.3 * math.sin(T * 0.9 + k)))
        g.add_color_stop_rgba(1, *c[:3], 0)
        cr.set_source(g)
        cr.fill()


def motes(cr, T, n=40, box=(0, 0, W, H), col="#fff3c4", a=0.6, seed=3, size=3.0, rise=12):
    """Dust in the light: tiny specks drifting and twinkling."""
    x0, y0, w, h = box
    rng = np.random.default_rng(seed)
    c = hexc(col)
    for k in range(n):
        px = x0 + (rng.random() * w + 14 * math.sin(T * 0.4 + k)) % w
        py = y0 + (rng.random() * h - T * rise * (0.5 + rng.random())) % h
        tw = 0.4 + 0.6 * abs(math.sin(T * (0.8 + rng.random()) + k))
        cr.arc(px, py, size * (0.5 + rng.random()), 0, 2 * math.pi)
        _src(cr, (*c[:3], a * tw))
        cr.fill()


def fireflies(cr, T, n=16, box=(0, 500, W, 450), seed=4):
    x0, y0, w, h = box
    rng = np.random.default_rng(seed)
    for k in range(n):
        bx, by = x0 + rng.random() * w, y0 + rng.random() * h
        px = bx + 40 * math.sin(T * 0.5 + k * 2.1)
        py = by + 25 * math.sin(T * 0.7 + k)
        on = max(0.0, math.sin(T * 1.3 + k * 0.9))
        glow(cr, px, py, 26, hexc("#e8ff7a"), 0.7 * on)
        cr.arc(px, py, 3, 0, 2 * math.pi)
        _src(cr, (1, 1, 0.7, on))
        cr.fill()


def butterflies(cr, T, n=3, box=(0, 600, W, 300), seed=8):
    x0, y0, w, h = box
    rng = np.random.default_rng(seed)
    for k in range(n):
        col = hexc(["#ffd166", "#f28482", "#90e0ef"][k % 3])
        px = x0 + (rng.random() * w + T * 40 * (1 if k % 2 else -1)) % w
        py = y0 + rng.random() * h + 30 * math.sin(T * 2 + k)
        f = abs(math.sin(T * 14 + k))
        for sx in (-1, 1):
            _ell(cr, px + sx * 9 * f, py, 9 * f + 2, 7, sx * 0.4)
            _fs(cr, col, 2.5)


def torch_flame(cr, x, y, T, s=1.0, seed=0):
    """Animated flame + flickering light pool."""
    fl = 0.85 + 0.15 * math.sin(T * 17 + seed) * math.sin(T * 7.3 + seed * 2)
    glow(cr, x, y - 20 * s, 380 * s * fl, hexc("#ff9a3a"), 0.42 * fl)
    for k, (col, sc) in enumerate((("#ff5a1f", 1.0), ("#ffb347", 0.72), ("#fff3c4", 0.42))):
        w = 26 * s * sc
        h = 70 * s * sc * fl
        sway = 6 * s * math.sin(T * 9 + k + seed)
        cr.move_to(x - w, y)
        cr.curve_to(x - w, y - h * 0.5, x + sway - w * 0.2, y - h * 0.8, x + sway, y - h)
        cr.curve_to(x + sway + w * 0.2, y - h * 0.8, x + w, y - h * 0.5, x + w, y)
        cr.curve_to(x + w * 0.6, y + w * 0.5, x - w * 0.6, y + w * 0.5, x - w, y)
        _src(cr, hexc(col))
        cr.fill()


def rock(cr, x, y, s, col="#8a7a68", seed=0, moss=None):
    rng = np.random.default_rng(seed)
    pts = []
    for i in range(9):
        a = math.pi + i / 8 * math.pi
        r = s * (0.8 + 0.35 * rng.random())
        pts.append((x + math.cos(a) * r * 1.3, y + math.sin(a) * r * 0.9))
    pts.append((x + s * 1.3, y))
    _smooth(cr, pts, k=0.35)
    path = cr.copy_path()
    cr.set_source(vg(y - s, y, shade(hexc(col), 0.18), shade(hexc(col), -0.3)))
    cr.fill()
    cr.save()
    cr.append_path(path)
    cr.clip()
    _ell(cr, x - s * 0.4, y - s * 0.55, s * 0.5, s * 0.2, -0.3)
    _src(cr, (1, 1, 1, 0.18))
    cr.fill()
    _src(cr, INK, 0.25)
    cr.set_line_width(3)
    cr.move_to(x + s * 0.1, y - s * 0.7)
    cr.line_to(x + s * 0.3, y - s * 0.35)
    cr.line_to(x + s * 0.15, y - s * 0.1)
    cr.stroke()
    if moss:
        _ell(cr, x - s * 0.3, y - s * 0.75, s * 0.6, s * 0.18)
        _src(cr, hexc(moss), 0.8)
        cr.fill()
    cr.restore()
    cr.append_path(path)
    _src(cr, INK)
    cr.set_line_width(4)
    cr.stroke()


def grass(cr, y0, y1, n, col="#3f7f3a", seed=5, h=26, a=1.0, T=None, x0=0, x1=W):
    """Tufts of grass (sway when T is given)."""
    rng = np.random.default_rng(seed)
    c = hexc(col)
    for k in range(n):
        x, y = x0 + rng.random() * (x1 - x0), y0 + rng.random() * (y1 - y0)
        hh = h * (0.6 + 0.8 * rng.random()) * (0.6 + 0.4 * (y - y0) / max(1, y1 - y0))
        sway = 0 if T is None else 5 * math.sin(T * 1.6 + x * 0.01)
        for j in (-1, 0, 1):
            cr.move_to(x + j * 5, y)
            cr.curve_to(x + j * 7, y - hh * 0.5, x + j * 10 + sway, y - hh * 0.8, x + j * 12 + sway * 1.3,
                        y - hh * (1 - 0.2 * abs(j)))
        _src(cr, (*shade(c, rng.random() * 0.2 - 0.1)[:3], a))
        cr.set_line_width(3.5)
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.stroke()


def flowers(cr, y0, y1, n, seed=6, cols=("#ffd166", "#f28482", "#ffffff", "#cdb4db"), x0=0, x1=W, s=1.0):
    rng = np.random.default_rng(seed)
    for k in range(n):
        x, y = x0 + rng.random() * (x1 - x0), y0 + rng.random() * (y1 - y0)
        c = hexc(cols[k % len(cols)])
        r = (5 + 3 * rng.random()) * s
        for i in range(5):
            a = i / 5 * 2 * math.pi
            cr.arc(x + math.cos(a) * r, y + math.sin(a) * r, r * 0.7, 0, 2 * math.pi)
            _src(cr, c)
            cr.fill()
        cr.arc(x, y, r * 0.5, 0, 2 * math.pi)
        _src(cr, hexc("#ffb31f"))
        cr.fill()


def cypress(cr, x, y, h, col="#2f5a34"):
    _smooth(cr, [(x, y - h), (x + h * 0.11, y - h * 0.6), (x + h * 0.1, y - h * 0.15), (x, y),
                 (x - h * 0.1, y - h * 0.15), (x - h * 0.11, y - h * 0.6)], k=0.45)
    path = cr.copy_path()
    g = cairo.LinearGradient(x - h * 0.12, 0, x + h * 0.12, 0)
    g.add_color_stop_rgba(0, *shade(hexc(col), 0.2))
    g.add_color_stop_rgba(1, *shade(hexc(col), -0.35))
    cr.set_source(g)
    cr.fill()
    cr.append_path(path)
    _src(cr, INK, 0.7)
    cr.set_line_width(4)
    cr.stroke()


def olive(cr, x, y, s, leaf="#7a9a4a", seed=2):
    """Twisted trunk + clustered silvery foliage with highlights."""
    rng = np.random.default_rng(seed)
    _limb(cr, [(x, y), (x - 18 * s, y - 90 * s), (x + 10 * s, y - 180 * s), (x - 5 * s, y - 250 * s)], 34 * s,
          hexc("#6b4628"), 6)
    _limb(cr, [(x + 4 * s, y - 160 * s), (x + 70 * s, y - 230 * s)], 18 * s, hexc("#6b4628"), 5)
    blobs = [(0, -300, 150, 95), (-110, -250, 100, 70), (110, -260, 105, 72), (-40, -370, 100, 60),
             (70, -350, 90, 55)]
    for (dx, dy, rx, ry) in blobs:
        _cloud(cr, x + dx * s, y + dy * s, rx * s, ry * s, n=10, bump=0.2)
        _fs(cr, vg(y + (dy - ry) * s, y + (dy + ry) * s, shade(hexc(leaf), 0.15), shade(hexc(leaf), -0.25)), 5)
    for _ in range(26):
        dx, dy = rng.uniform(-200, 200) * s, rng.uniform(-400, -200) * s
        _ell(cr, x + dx, y + dy, 9 * s, 4 * s, rng.random() * 3)
        _src(cr, (0.85, 0.92, 0.75, 0.6))
        cr.fill()


def sea_glitter(cr, T, y0, y1, x0, x1, col="#ffe7a8", n=40, seed=7):
    rng = np.random.default_rng(seed)
    c = hexc(col)
    for k in range(n):
        x = x0 + rng.random() * (x1 - x0)
        y = y0 + rng.random() ** 1.5 * (y1 - y0)
        on = max(0.0, math.sin(T * (2 + 2 * rng.random()) + k * 1.9))
        w = 10 + 30 * rng.random() * (y - y0) / (y1 - y0 + 1)
        cr.rectangle(x - w / 2, y, w, 3)
        _src(cr, (*c[:3], 0.8 * on))
        cr.fill()


def drips(cr, T, xs, y0, y1, col="#9fd3ff"):
    """Water drops falling from the cave ceiling, with a splash ring."""
    for k, x in enumerate(xs):
        period = 1.6 + 0.37 * k
        q = ((T + k * 0.53) % period) / period
        if q < 0.7:
            y = y0 + (y1 - y0) * (q / 0.7) ** 2
            _ell(cr, x, y, 4, 7)
            _src(cr, (*hexc(col)[:3], 0.85))
            cr.fill()
        else:
            r = (q - 0.7) / 0.3
            _ell(cr, x, y1, 8 + 30 * r, 3 + 8 * r)
            _src(cr, (*hexc(col)[:3], 0.7 * (1 - r)))
            cr.set_line_width(2.5)
            cr.stroke()


def grade(cr, col, a, op=cairo.OPERATOR_SOFT_LIGHT):
    """Colour grade the whole frame (soft light)."""
    cr.save()
    cr.set_operator(op)
    _src(cr, (*hexc(col)[:3], a))
    cr.paint()
    cr.restore()


def vignette(cr, a=0.45, col=(0, 0, 0)):
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, H * 0.95)
    g.add_color_stop_rgba(0, *col, 0)
    g.add_color_stop_rgba(1, *col, a)
    cr.set_source(g)
    cr.paint()


def twinkle(cr, T, n=40, box=(0, 0, W, H * 0.7), seed=11):
    """Bright stars that pulse and sparkle (on top of a static starfield)."""
    x0, y0, w, h = box
    rng = np.random.default_rng(seed)
    for k in range(n):
        x, y = x0 + rng.random() * w, y0 + rng.random() * h
        on = max(0.0, math.sin(T * (1 + 2 * rng.random()) + k * 2.3))
        if on > 0.2:
            _sparkle(cr, x, y, 4 + 7 * on, (1, 1, 1, 0.85 * on))


def shooting_star(cr, T, period=5.0, seed=0, box=(200, 60, W - 400, 300)):
    rng = np.random.default_rng(seed + int(T // period))
    q = (T % period) / 0.7
    if q > 1:
        return
    x0, y0 = box[0] + rng.random() * box[2], box[1] + rng.random() * box[3]
    dx, dy = -420, 180
    x, y = x0 + dx * q, y0 + dy * q
    g = cairo.LinearGradient(x, y, x - dx * 0.35, y - dy * 0.35)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.9 * (1 - q))
    g.add_color_stop_rgba(1, 1, 1, 1, 0)
    cr.move_to(x, y)
    cr.line_to(x - dx * 0.35, y - dy * 0.35)
    cr.set_source(g)
    cr.set_line_width(4)
    cr.stroke()
    glow(cr, x, y, 18, hexc("#ffffff"), 0.8 * (1 - q))


def embers(cr, T, n=30, box=(0, 300, W, 780), seed=12, col="#ffb347"):
    """Sparks rising from fire or lava."""
    x0, y0, w, h = box
    rng = np.random.default_rng(seed)
    c = hexc(col)
    for k in range(n):
        sp = 60 + 90 * rng.random()
        q = ((T * sp / h) + rng.random()) % 1
        x = x0 + rng.random() * w + 30 * math.sin(T * 2 + k)
        y = y0 + h * (1 - q)
        a = (1 - q) * (0.6 + 0.4 * math.sin(T * 10 + k))
        glow(cr, x, y, 12, c, 0.6 * a)
        cr.arc(x, y, 2.5, 0, 2 * math.pi)
        _src(cr, (1, 0.95, 0.7, a))
        cr.fill()


def brazier(cr, x, y, s=1.0):
    """Bronze fire bowl on a tripod (static part; add torch_flame on top per frame)."""
    for dx in (-40, 0, 40):
        _limb(cr, [(x + dx * s, y + 140 * s), (x + dx * 0.4 * s, y + 10 * s)], 12 * s, hexc("#8a5a2a"), 4)
    _smooth(cr, [(x - 70 * s, y - 10 * s), (x + 70 * s, y - 10 * s), (x + 50 * s, y + 30 * s), (x - 50 * s, y + 30 * s)],
            k=0.3)
    _fs(cr, vg(y - 10 * s, y + 30 * s, "#d9a33a", "#7a4a1a"), 5)
