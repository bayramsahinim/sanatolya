"""Atmosphere effects shared by the LEVELs: big fire, smoke, steam, starfields and nebulae, light shafts, lava glow.

All are drawn procedurally per frame (T = video time), so they keep moving.
"""
import math

import cairo
import numpy as np

from cinecode.chibi import glow, _ell, _src, _sparkle, _smooth
from cinecode.core import W, H, hexc, clamp


def _noise(T, seed, f=1.0):
    return (math.sin(T * 3.1 * f + seed * 1.7) * 0.5 + math.sin(T * 7.3 * f + seed * 4.1) * 0.3
            + math.sin(T * 13.7 * f + seed * 2.3) * 0.2)


def flame(cr, x, y, h, T, seed=0, a=1.0, wide=1.0):
    """A big living fire: several licking tongues in three heat layers (red, orange, yellow-white)."""
    if h <= 1 or a <= 0:
        return
    glow(cr, x, y - h * 0.35, h * 1.5, hexc("#ff7a1f"), 0.45 * a)
    rng = np.random.default_rng(seed)
    tongues = [(rng.uniform(-0.45, 0.45), rng.uniform(0.55, 1.0), rng.random() * 10) for _ in range(5)]
    for col, sc in (("#d8321a", 1.0), ("#ff8a1f", 0.74), ("#ffd25a", 0.48), ("#fff6d0", 0.25)):
        for (dx, hh, ph) in tongues:
            fl = 0.8 + 0.25 * _noise(T, ph, 1.3)
            ht = h * hh * sc * fl
            wd = h * 0.22 * wide * (0.6 + 0.4 * sc)
            bx = x + dx * h * 0.5 * wide
            sway = h * 0.12 * _noise(T * 1.2, ph + 3)
            cr.move_to(bx - wd, y)
            cr.curve_to(bx - wd, y - ht * 0.45, bx + sway - wd * 0.25, y - ht * 0.75, bx + sway * 1.4, y - ht)
            cr.curve_to(bx + sway + wd * 0.25, y - ht * 0.75, bx + wd, y - ht * 0.45, bx + wd, y)
            cr.close_path()
        _src(cr, (*hexc(col)[:3], a))
        cr.fill()
    # loose licks breaking off the top
    for k in range(3):
        q = (T * 1.8 + k / 3 + seed * 0.37) % 1
        r = h * 0.08 * (1 - q)
        _ell(cr, x + h * 0.2 * _noise(T, seed + k), y - h * (0.7 + 0.6 * q), r, r * 1.6)
        _src(cr, (1, 0.6 + 0.3 * (1 - q), 0.2, a * (1 - q)))
        cr.fill()


def puff(cr, x, y, rx, ry, col, a):
    """A soft-edged round puff (radial falloff), the building block of smoke, steam and clouds."""
    if a <= 0.003 or rx <= 0:
        return
    c = hexc(col) if isinstance(col, str) else col
    g = cairo.RadialGradient(x, y, 0, x, y, rx)
    g.add_color_stop_rgba(0, *c[:3], a)
    g.add_color_stop_rgba(0.55, *c[:3], a * 0.8)
    g.add_color_stop_rgba(1, *c[:3], 0)
    cr.save()
    cr.translate(x, y)
    cr.scale(1, ry / rx)
    cr.translate(-x, -y)
    cr.arc(x, y, rx, 0, 2 * math.pi)
    cr.set_source(g)
    cr.fill()
    cr.restore()


def smoke(cr, x, y, T, seed=0, h=600, w=1.0, a=0.7, lit="#ff7a3a", dark="#1a1014", n=9, speed=0.18, drift=60):
    """A billowing column of smoke rising from (x, y); the underside lit by the fire (lit=None: not lit)."""
    for j in range(n):
        q = (T * speed + j / n + seed * 0.131) % 1
        px = x + drift * q * q * 3 + 30 * w * math.sin(T * 0.7 + j * 1.3 + seed)
        py = y - h * q
        r = (60 + 190 * q) * w
        al = a * math.sin(math.pi * min(1.0, q * 1.3)) ** 0.8
        puff(cr, px, py, r, r * 0.85, dark, al)
        if lit:
            puff(cr, px, py + r * 0.3, r * 0.75, r * 0.45, lit, al * 0.45 * (1 - q))


def steam(cr, x, y, T, seed=0, h=400, w=1.0, a=0.6, n=8):
    smoke(cr, x, y, T, seed, h, w, a, lit=None, dark="#e8eef5", n=n, speed=0.35, drift=20)


def sparks_up(cr, T, box, n=50, seed=1, col="#ffb347", speed=180, swirl=40):
    """Embers rising and swirling in the heat."""
    x0, y0, bw, bh = box
    rng = np.random.default_rng(seed)
    c = hexc(col)
    for k in range(n):
        ph, sp, xs = rng.random(), speed * (0.6 + 0.8 * rng.random()), x0 + rng.random() * bw
        q = (T * sp / bh + ph) % 1
        px = xs + swirl * math.sin(T * 2 + k) * q
        py = y0 + bh * (1 - q)
        r = 2 + 3 * rng.random()
        glow(cr, px, py, r * 4, c, 0.25 * (1 - q))
        _ell(cr, px, py, r, r)
        _src(cr, (*c[:3], 0.95 * (1 - q)))
        cr.fill()


def starfield(cr, T, seed=1, n=220, box=(0, 0, W, H), drift=0.0):
    x0, y0, bw, bh = box
    rng = np.random.default_rng(seed)
    for k in range(n):
        x = x0 + (rng.random() * bw + drift * T) % bw
        y = y0 + rng.random() * bh
        r = 0.8 + 1.8 * rng.random() ** 3
        tw = 0.55 + 0.45 * math.sin(T * (1 + 3 * rng.random()) + k)
        _ell(cr, x, y, r, r)
        _src(cr, (1, 1, 1, 0.35 + 0.6 * tw * rng.random()))
        cr.fill()
        if r > 2.2:
            _sparkle(cr, x, y, r * 3.5 * tw, (1, 1, 0.95, 0.7 * tw))


def nebula(cr, x, y, r, col, a=0.35, seed=0, T=0.0):
    """Soft cloudy colour (stacked glows), slowly breathing."""
    rng = np.random.default_rng(seed)
    for k in range(7):
        dx, dy = rng.normal(0, r * 0.4), rng.normal(0, r * 0.25)
        rr = r * (0.4 + 0.5 * rng.random()) * (1 + 0.05 * math.sin(T * 0.6 + k))
        glow(cr, x + dx, y + dy, rr, hexc(col) if isinstance(col, str) else col, a * (0.5 + 0.5 * rng.random()))


def shafts(cr, x, y, ang, spread, length, T, col="#fff3c4", a=0.2, n=7, seed=0):
    """Light shafts fanning from (x, y) that slowly breathe."""
    rng = np.random.default_rng(seed)
    c = hexc(col)
    for k in range(n):
        u = (k + 0.5) / n
        a0 = ang - spread / 2 + spread * u + 0.02 * math.sin(T * 0.5 + k)
        wd = spread / n * (0.3 + 0.5 * rng.random())
        al = a * (0.5 + 0.5 * math.sin(T * 0.8 + k * 2.1)) * (0.6 + 0.4 * rng.random())
        g = cairo.RadialGradient(x, y, 0, x, y, length)
        g.add_color_stop_rgba(0, *c[:3], al)
        g.add_color_stop_rgba(1, *c[:3], 0)
        cr.move_to(x, y)
        cr.line_to(x + math.cos(a0 - wd) * length, y + math.sin(a0 - wd) * length)
        cr.line_to(x + math.cos(a0 + wd) * length, y + math.sin(a0 + wd) * length)
        cr.close_path()
        cr.set_source(g)
        cr.fill()


def fog(cr, T, y, h, col="#c8c0d8", a=0.35, seed=0, speed=20, n=8):
    """Low drifting fog banks."""
    rng = np.random.default_rng(seed)
    c = hexc(col)
    for k in range(n):
        x = (rng.random() * (W + 800) + T * speed * (0.6 + 0.8 * rng.random())) % (W + 800) - 400
        yy = y + rng.random() * h
        rw, rh = 260 + 260 * rng.random(), 40 + 50 * rng.random()
        g = cairo.RadialGradient(x, yy, 0, x, yy, rw)
        g.add_color_stop_rgba(0, *c[:3], a)
        g.add_color_stop_rgba(1, *c[:3], 0)
        cr.save()
        cr.translate(x, yy)
        cr.scale(1, rh / rw)
        cr.translate(-x, -yy)
        cr.arc(x, yy, rw, 0, 2 * math.pi)
        cr.set_source(g)
        cr.fill()
        cr.restore()


def heat_tint(cr, a, col="#ff5a1a", y0=None):
    """Warm light washing up from below (fire, lava)."""
    if a <= 0:
        return
    y0 = H * 0.3 if y0 is None else y0
    g = cairo.LinearGradient(0, y0, 0, H)
    c = hexc(col)
    g.add_color_stop_rgba(0, *c[:3], 0)
    g.add_color_stop_rgba(1, *c[:3], a)
    cr.rectangle(0, 0, W, H)
    cr.set_source(g)
    cr.set_operator(cairo.OPERATOR_ADD)
    cr.fill()
    cr.set_operator(cairo.OPERATOR_OVER)


def lightning_flicker(T, seed=0, rate=0.6):
    """0..1 cloud flash level: random double-flickers."""
    rng = np.random.default_rng(seed)
    ts = np.cumsum(rng.uniform(0.8, 2.4, 60) / rate)
    v = 0.0
    for t0 in ts:
        d = T - t0
        if 0 <= d < 0.35:
            v = max(v, (1 - d / 0.35) * (0.6 + 0.4 * (d > 0.12)))
    return v


def silhouette_pine(cr, x, y, h, col):
    """A dark conifer silhouette (layered tiers)."""
    c = hexc(col) if isinstance(col, str) else col
    for k in range(4):
        tw = h * (0.42 - k * 0.08)
        ty = y - h * (0.15 + k * 0.2)
        cr.move_to(x - tw, ty + h * 0.12)
        cr.line_to(x, ty - h * 0.28)
        cr.line_to(x + tw, ty + h * 0.12)
        cr.close_path()
    cr.rectangle(x - h * 0.04, y - h * 0.15, h * 0.08, h * 0.15)
    _src(cr, c)
    cr.fill()


def clouds_band(cr, T, y, h, col="#2a2440", lit="#5a4a7a", a=0.9, seed=0, speed=10, n=12, scale=1.0):
    """A layer of puffy clouds (for skies, or seen from above)."""
    rng = np.random.default_rng(seed)
    for k in range(n):
        x = (rng.random() * (W + 600) + T * speed) % (W + 600) - 300
        yy = y + rng.random() * h
        r = (90 + 120 * rng.random()) * scale
        for j in range(4):
            cx_ = x + (j - 1.5) * r * 0.6
            cy_ = yy - r * 0.25 * math.sin(j / 3 * math.pi)
            puff(cr, cx_, cy_, r * 0.95, r * 0.6, col, a)
        for j in range(3):
            cx_ = x + (j - 1) * r * 0.6
            puff(cr, cx_, yy + r * 0.2, r * 0.7, r * 0.3, lit, a * 0.45)
