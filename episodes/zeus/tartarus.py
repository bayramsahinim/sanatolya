"""Tartarus, done properly: the pit, its dungeon walls, its bronze doors and its living atmosphere.

    set_pit(cr)                        static backdrop (cache it)
    pit_fx(cr, T)                      animated layer: hanging chains, pulsing lava cracks, fog, embers, drips
    set_dungeon(cr)                    a cell deep down: cut-stone walls, iron rings, a barred vent
    bronze_leaf(cr, x0, x1, y0, y1, hinge_side, T)   one leaf of the bronze gate (x0 = hinge edge)
"""
import math

import cairo
import numpy as np

from cinecode import env as E
from cinecode.chibi import INK, glow, _fs, _ell, _poly, _smooth, _src, _limb
from cinecode.core import W, H, hexc, mix, shade

BRONZE_HI, BRONZE, BRONZE_LO = hexc("#e8b25a"), hexc("#a8702a"), hexc("#4a2c10")


def _vg(y0, y1, c0, c1):
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgba(0, *c0)
    g.add_color_stop_rgba(1, *c1)
    return g


def _hg(x0, x1, stops):
    g = cairo.LinearGradient(x0, 0, x1, 0)
    for o, c in stops:
        g.add_color_stop_rgba(o, *c)
    return g


# ------------------------------------------------------------------ the pit
CRACKS = []          # (points, phase) for the glowing lava cracks, filled by set_pit, pulsed by pit_fx


def _wall(cr, side, inset, col_top, col_bot, seed, rough=50, lw=5):
    rng = np.random.default_rng(seed)
    pts = [(W / 2 + side * 1200, -40)]
    for k in range(14):
        y = -40 + k * 90
        pts.append((W / 2 + side * (inset - 200 * (k / 13) + rng.uniform(-rough, rough)), y))
    pts.append((W / 2 + side * 1200, H + 40))
    _smooth(cr, pts, close=True, k=0.3)
    _fs(cr, _vg(0, H, col_top, col_bot), lw)
    return pts


def set_pit(cr):
    """A bottomless shaft: three layers of rock walls, bronze plates bolted into them, lava far below."""
    cr.set_source(_vg(0, H, hexc("#06040a"), hexc("#3a0a06")))
    cr.paint()
    # deep glow at the bottom and the far ring of the bronze wall
    glow(cr, W / 2, H + 60, 900, hexc("#ff3a1a"), 0.55)
    glow(cr, W / 2, H - 40, 380, hexc("#ffb347"), 0.45)
    cr.save()
    cr.translate(W / 2, 700)
    cr.scale(1, 0.28)
    cr.arc(0, 0, 330, 0, 2 * math.pi)
    cr.restore()
    _src(cr, BRONZE_LO, 0.9)
    cr.set_line_width(22)
    cr.stroke()
    for k in range(24):                          # rivets on the far ring
        a = k / 24 * 2 * math.pi
        _ell(cr, W / 2 + 330 * math.cos(a), 700 + 92 * math.sin(a), 5, 4)
        _src(cr, BRONZE_HI, 0.6)
        cr.fill()
    # three wall layers, far (hazy) to near (dark, outlined)
    layers = [(300, "#3a2630", "#2a1018", 11, 30, 3), (430, "#2a1c24", "#160a10", 12, 45, 4),
              (560, "#1a1218", "#0a0608", 13, 60, 6)]
    CRACKS.clear()
    for li, (inset, ct, cb, seed, rough, lw) in enumerate(layers):
        for side in (-1, 1):
            wall_pts = _wall(cr, side, inset, hexc(ct), hexc(cb), seed + side, rough, lw)
            rng = np.random.default_rng(seed * 7 + side)
            # strata lines
            for k in range(10):
                y = rng.uniform(40, H - 40)
                x = W / 2 + side * (inset + 60 - 200 * y / H + rng.uniform(0, 140))
                cr.move_to(x, y)
                cr.curve_to(x + side * 60, y + 8, x + side * 120, y - 6, x + side * rng.uniform(160, 260), y + 10)
                _src(cr, INK, 0.35 + 0.1 * li)
                cr.set_line_width(3)
                cr.stroke()
            if li == 2:
                # rock texture on the near wall: boulders and ledges, lit red from below
                cr.save()
                _smooth(cr, wall_pts, close=True, k=0.3)
                cr.clip()
                for k in range(40):
                    y = rng.uniform(0, H)
                    x = W / 2 + side * (560 - 200 * y / H + rng.uniform(20, 600))
                    rx, ry = rng.uniform(40, 110), rng.uniform(24, 60)
                    _ell(cr, x, y, rx, ry, rng.uniform(-0.4, 0.4))
                    lit = 0.15 + 0.5 * (y / H) ** 2
                    _fs(cr, _vg(y - ry, y + ry, mix(hexc("#2a1e24"), hexc("#6a2a1a"), lit), hexc("#120a0e")), 3)
                cr.restore()
                # lava cracks (pulsed later)
                for k in range(4):
                    y0 = rng.uniform(120, H - 120)
                    x0 = W / 2 + side * (560 - 200 * y0 / H + rng.uniform(40, 200))
                    pts = [(x0, y0)]
                    for j in range(5):
                        pts.append((pts[-1][0] + side * rng.uniform(20, 60), pts[-1][1] + rng.uniform(-40, 50)))
                    CRACKS.append((pts, rng.uniform(0, 6)))
                    cr.move_to(*pts[0])
                    for p in pts[1:]:
                        cr.line_to(*p)
                    _src(cr, hexc("#ff6a2a"), 0.7)
                    cr.set_line_width(5)
                    cr.stroke()
    # stalactites at the top edge
    rng = np.random.default_rng(21)
    for k in range(18):
        x = rng.uniform(0, W)
        h = rng.uniform(40, 150)
        wdt = rng.uniform(18, 40)
        _poly(cr, [(x - wdt, -10), (x + wdt, -10), (x + rng.uniform(-6, 6), h)])
        _fs(cr, hexc("#140c10"), 4)


def pit_fx(cr, T, chains=True, fog=True):
    """The pit breathes: cracks pulse, chains sway, fog rolls, embers rise, water drips."""
    for pts, ph in CRACKS:
        a = 0.35 + 0.35 * math.sin(T * 1.7 + ph)
        cr.move_to(*pts[0])
        for p in pts[1:]:
            cr.line_to(*p)
        _src(cr, hexc("#ffb347"), a)
        cr.set_line_width(3)
        cr.stroke()
        glow(cr, pts[2][0], pts[2][1], 60, hexc("#ff6a2a"), 0.35 * a)
    if chains:                                   # long chains hanging from the dark above
        for k, (x, ln, ph) in enumerate(((340, 420, 0.0), (520, 260, 1.1), (1420, 340, 2.0), (1600, 480, 0.6))):
            sway = 10 * math.sin(T * 0.9 + ph)
            n = int(ln / 26)
            for i in range(n):
                q = i / n
                cx = x + sway * q * q
                cy = -10 + ln * q
                _ell(cr, cx, cy, 8 if i % 2 else 5, 13, 0.0)
                _src(cr, hexc("#4a4a56"))
                cr.set_line_width(5)
                cr.stroke()
            # an open shackle at the end
            ex, ey = x + sway, ln
            cr.arc(ex, ey + 18, 18, 0.3, math.pi - 0.3)
            _src(cr, hexc("#5a5a66"))
            cr.set_line_width(8)
            cr.stroke()
    if fog:
        for j in range(5):
            q = (T * 0.04 + j / 5) % 1
            x = -400 + q * (W + 800)
            _ell(cr, x, 960 + 30 * math.sin(j), 420, 70)
            _src(cr, (0.35, 0.12, 0.1, 0.16))
            cr.fill()
    E.embers(cr, T, n=28, box=(300, 300, 1320, 780), col="#ff8a3a")
    for k, x in enumerate((700, 1250)):          # drips from the stalactites
        q = (T * 0.5 + k * 0.4) % 1
        _ell(cr, x, 120 + 700 * q * q, 3, 6)
        _src(cr, hexc("#ffb08a"), 0.6 * (1 - q))
        cr.fill()


# ------------------------------------------------------------------ the dungeon cell
def set_dungeon(cr):
    """A cell deep in Tartarus: cut-stone blocks, iron rings, a glowing vent, a heavy floor."""
    cr.set_source(_vg(0, H, hexc("#1e171c"), hexc("#0a0608")))
    cr.paint()
    rng = np.random.default_rng(8)
    bh = 92
    for r in range(10):
        y = r * bh
        off = (r % 2) * 90
        for c in range(-1, 12):
            x = c * 180 + off
            wdt = 180 - 8
            shade_k = rng.uniform(-0.25, 0.08)
            cr.rectangle(x + 4, y + 4, wdt, bh - 8)
            base = mix(hexc("#3a3036"), hexc("#2a2228"), rng.uniform(0, 1))
            _fs(cr, _vg(y, y + bh, shade(base, shade_k), shade(base, shade_k - 0.3)), 3)
            if rng.uniform() < 0.25:             # cracks and moss
                cr.move_to(x + rng.uniform(20, 150), y + 8)
                cr.line_to(x + rng.uniform(20, 150), y + bh / 2)
                cr.line_to(x + rng.uniform(20, 150), y + bh - 10)
                _src(cr, INK, 0.5)
                cr.set_line_width(2)
                cr.stroke()
    # a barred vent with red light from the pit below
    vx, vy = 960, 170
    glow(cr, vx, vy + 40, 260, hexc("#ff4a1a"), 0.55)
    cr.rectangle(vx - 140, vy - 50, 280, 150)
    _fs(cr, _vg(vy - 50, vy + 100, hexc("#ff7a3a"), hexc("#7a1a0a")), 6)
    for k in range(6):
        cr.rectangle(vx - 130 + k * 50, vy - 50, 12, 150)
        _fs(cr, hexc("#2a2a32"), 3)
    # iron rings in the wall
    for x in (360, 1560):
        cr.rectangle(x - 30, 300, 60, 40)
        _fs(cr, hexc("#3a3a44"), 4)
        _ell(cr, x, 372, 26, 32)
        _src(cr, hexc("#5a5a66"))
        cr.set_line_width(10)
        cr.stroke()
    # floor
    cr.rectangle(0, 860, W, H)
    cr.set_source(_vg(860, H, hexc("#2a2026"), hexc("#0c080a")))
    cr.fill()
    for k in range(12):
        x = k * 170 + 40
        cr.move_to(x, 864)
        cr.line_to(x - 120 + 40 * (k % 3), H)
        _src(cr, INK, 0.35)
        cr.set_line_width(3)
        cr.stroke()
    cr.rectangle(0, 856, W, 8)
    _src(cr, INK)
    cr.fill()
    E.rock(cr, 140, 960, 1.4, col="#3a3238", seed=2)
    E.rock(cr, 1800, 980, 1.6, col="#3a3238", seed=4)


# ------------------------------------------------------------------ the bronze gate
def bronze_leaf(cr, xh, xe, y0, y1, T=0.0, emblem=True, lw=8):
    """One leaf of the gate between its hinge edge xh and its free edge xe (either order), top y0, bottom y1.
    The leaf narrows as it swings (xe moves toward xh); the far edge dips a little for perspective."""
    side = 1 if xe > xh else -1
    w = abs(xe - xh)
    if w < 4:
        return
    persp = (1 - min(1.0, w / 400)) * 30         # foreshortening as it opens
    top_e, bot_e = y0 - persp, y1 + persp
    leaf = [(xh, y0), (xe, top_e), (xe, bot_e), (xh, y1)]

    def at(fx, fy):                              # a point on the leaf in leaf coordinates (0..1, 0..1)
        x = xh + (xe - xh) * fx
        yt = y0 + (top_e - y0) * fx
        yb = y1 + (bot_e - y1) * fx
        return x, yt + (yb - yt) * fy

    cr.save()
    _poly(cr, leaf)
    cr.set_source(_hg(min(xh, xe), max(xh, xe), [(0, BRONZE_LO), (0.35, BRONZE), (0.7, BRONZE_HI), (1, BRONZE)]
                      if side > 0 else [(0, BRONZE), (0.3, BRONZE_HI), (0.65, BRONZE), (1, BRONZE_LO)]))
    cr.fill_preserve()
    _src(cr, INK)
    cr.set_line_width(lw)
    cr.stroke()
    # frame band and three relief panels
    for (fa, fb) in ((0.06, 0.3), (0.36, 0.64), (0.7, 0.94)):
        p = [at(0.12, fa), at(0.88, fa), at(0.88, fb), at(0.12, fb)]
        _poly(cr, p)
        _src(cr, BRONZE_LO, 0.55)
        cr.fill_preserve()
        _src(cr, BRONZE_HI, 0.7)
        cr.set_line_width(4)
        cr.stroke()
        # raised relief: a sickle in the top/bottom panels, a stern face in the middle
        cx_, cy_ = at(0.5, (fa + fb) / 2)
        r = 0.16 * w
        if fa == 0.36 and emblem:
            _ell(cr, cx_, cy_, r * 0.9, r)
            _fs(cr, BRONZE, 4)
            for sx in (-1, 1):
                _ell(cr, cx_ + sx * r * 0.35, cy_ - r * 0.15, r * 0.14, r * 0.08)
                _src(cr, INK, 0.8)
                cr.fill()
            cr.move_to(cx_ - r * 0.35, cy_ + r * 0.45)
            cr.line_to(cx_ + r * 0.35, cy_ + r * 0.45)
            _src(cr, INK, 0.8)
            cr.set_line_width(4)
            cr.stroke()
            for k in range(7):                   # the beard of a Titan
                a = math.pi * (0.15 + 0.7 * k / 6)
                cr.move_to(cx_ + r * 0.8 * math.cos(a), cy_ + r * 0.6 * math.sin(a))
                cr.line_to(cx_ + r * 1.05 * math.cos(a), cy_ + r * 1.2 * math.sin(a))
            cr.stroke()
        elif emblem and r > 8:
            cr.arc(cx_, cy_, r * 0.7, math.pi * 0.9, math.pi * 2.1)
            _src(cr, BRONZE_HI, 0.8)
            cr.set_line_width(max(3, r * 0.18))
            cr.stroke()
    # rivet rows down both edges
    for k in range(13):
        for fx in (0.05, 0.95):
            x, y = at(fx, 0.04 + 0.92 * k / 12)
            _ell(cr, x, y, 8, 8)
            _fs(cr, BRONZE_HI, 3)
    # the heavy bar bracket and a ring knocker on the free edge
    bx, by = at(0.93, 0.5)
    cr.rectangle(bx - 26, by - 30, 52, 60)
    _fs(cr, hexc("#3a3a44"), 5)
    kx, ky = at(0.8, 0.5)
    _ell(cr, kx, ky + 34, 26, 30)
    _src(cr, BRONZE_HI)
    cr.set_line_width(9)
    cr.stroke()
    _ell(cr, kx, ky, 16, 16)
    _fs(cr, BRONZE, 4)
    cr.restore()


def gate(cr, open_, T, cx=W / 2, y0=150, y1=1030, half=400, light=0.0, bar=None):
    """The two-leaf bronze gate, hinged at cx +- half, opening from the middle. `bar` 0..1: the crossbar
    (1 = locked, slides away towards 0)."""
    if light > 0:
        g = _vg(y0, y1, (1, 0.95, 0.75, 0.95 * light), (1, 0.8, 0.45, 0.7 * light))
        cr.rectangle(cx - half, y0, 2 * half, y1 - y0)
        cr.set_source(g)
        cr.fill()
        glow(cr, cx, (y0 + y1) / 2, half * 1.6, hexc("#fff3c4"), 0.6 * light)
    # stone frame / lintel
    cr.rectangle(cx - half - 70, y0 - 90, 2 * half + 140, 100)
    _fs(cr, _vg(y0 - 90, y0 + 10, hexc("#4a3a40"), hexc("#241a20")), 7)
    for side in (-1, 1):
        cr.rectangle(cx + side * (half + 35) - 35, y0, 70, y1 - y0)
        _fs(cr, _vg(y0, y1, hexc("#3a2e34"), hexc("#1a1216")), 7)
    from cinecode.core import ease_io
    u = ease_io(min(1.0, max(0.0, open_)))
    wd = half * (1 - 0.86 * u)
    bronze_leaf(cr, cx - half, cx - half + wd, y0, y1, T)
    bronze_leaf(cr, cx + half, cx + half - wd, y0, y1, T)
    if bar is not None and bar > 0.01:
        bx = cx + (1 - bar) * half * 1.4
        cr.rectangle(bx - half * 0.7, (y0 + y1) / 2 - 26, half * 1.4, 52)
        _fs(cr, _vg((y0 + y1) / 2 - 26, (y0 + y1) / 2 + 26, hexc("#5a5a66"), hexc("#2a2a32")), 6)
    if 0 < u < 0.98:                             # light leaking through the opening seam
        glow(cr, cx, (y0 + y1) / 2, 120 + 300 * u, hexc("#ffe7a8"), 0.5 * (1 - u) + 0.3)
