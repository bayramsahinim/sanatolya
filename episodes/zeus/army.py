"""Armies for the battle shots: small readable soldiers in depth-sorted ranks, plus a spear prop for chibis.

    army(cr, T, side=-1, ...)   # side -1: Titans (left, facing right), +1: gods (right, facing left)
"""
import math

import cairo
import numpy as np

from cinecode.chibi import INK, _fs, _ell, _poly, _limb, _src, glow
from cinecode.core import hexc, mix

TITAN = dict(tunic="#5a1a1a", armour="#2a1a22", shield="#3a1418", rim="#c0392b", crest="#ff5a2a",
             emblem="#ff8a3a", skin="#b88a6a")
GOD = dict(tunic="#e8e0cc", armour="#c9a24a", shield="#1d3fa8", rim="#ffd166", crest="#4fc3ff",
           emblem="#ffe08a", skin="#f2c09a")


def soldier(cr, x, y, s, side, T, ph=0.0, kit=TITAN, fight=1.0, lw=4.0):
    """One soldier, feet at (x, y), about 150 px tall at s=1, facing -side (towards the enemy)."""
    f = -side                                    # facing direction
    k = {n: hexc(c) for n, c in kit.items()}
    step = math.sin(T * 7 + ph)
    thrust = max(0.0, math.sin(T * 4.5 + ph * 1.7)) ** 3 * fight
    cr.save()
    cr.translate(x, y - abs(step) * 4 * s)
    cr.scale(s * f, s)
    # back leg, front leg
    for d, sw in ((-1, -step), (1, step)):
        _limb(cr, [(d * 8, -60), (d * 8 + 14 * sw, -30), (d * 6 + 18 * sw, 0)], 13, k["skin"], lw)
        _ell(cr, d * 6 + 18 * sw + 6, -2, 11, 6)
        _fs(cr, hexc("#5a3a22"), lw * 0.8)
    # spear behind the body (thrusts forward)
    sx = 18 + 40 * thrust
    _limb(cr, [(sx - 70, -70 + 8 * thrust), (sx + 70, -96 - 4 * thrust)], 5, hexc("#7a5a3a"), lw * 0.7)
    _poly(cr, [(sx + 66, -102 - 4 * thrust), (sx + 96, -101 - 5 * thrust), (sx + 68, -89 - 4 * thrust)])
    _fs(cr, hexc("#d9dde2"), lw * 0.7)
    # torso: tunic skirt + cuirass
    _poly(cr, [(-22, -64), (22, -64), (28, -40), (-28, -40)])
    _fs(cr, k["tunic"], lw)
    _poly(cr, [(-20, -112), (20, -112), (18, -62), (-18, -62)])
    _fs(cr, k["armour"], lw)
    _limb(cr, [(-14, -92), (14, -92)], 3, mix(k["armour"], (1, 1, 1, 1), 0.35), 0)
    # head + helmet with crest
    _ell(cr, 2, -132, 20, 20)
    _fs(cr, k["skin"], lw)
    cr.move_to(-22, -130)
    cr.curve_to(-22, -162, 24, -162, 24, -130)
    cr.line_to(24, -122)
    cr.line_to(8, -122)
    cr.line_to(8, -132)
    cr.line_to(-22, -130)
    cr.close_path()
    _fs(cr, k["armour"], lw)
    cr.move_to(-26, -150)
    cr.curve_to(-14, -176, 16, -178, 26, -156)
    cr.curve_to(10, -164, -10, -162, -26, -150)
    _fs(cr, k["crest"], lw * 0.8)
    _ell(cr, 14, -132, 3, 3.5)
    _src(cr, INK)
    cr.fill()
    # round shield in front (with the side's emblem), arm hidden behind it
    _ell(cr, 22, -84, 30, 32)
    _fs(cr, k["shield"], lw)
    _ell(cr, 22, -84, 22, 24)
    _src(cr, k["rim"])
    cr.set_line_width(4)
    cr.stroke()
    if kit is GOD:                                # a little bolt
        _poly(cr, [(24, -102), (14, -84), (22, -84), (16, -66), (32, -88), (24, -88), (30, -102)])
    else:                                         # a sickle moon
        cr.arc(22, -84, 12, 0.6, 5.6)
        cr.arc_negative(27, -84, 9, 5.4, 0.9)
        cr.close_path()
    _fs(cr, k["emblem"], 2)
    cr.restore()


def army(cr, T, side, x_front, y_back=700, y_front=900, rows=4, per_row=16, spread=760, seed=0, kit=None,
         haze=(0.25, 0.12, 0.16), advance=0.0):
    """Ranks of soldiers from the back (small, hazy) to the front; x_front is where the front line stands."""
    kit = kit or (TITAN if side < 0 else GOD)
    rng = np.random.default_rng(seed)
    for r in range(rows):
        q = r / max(1, rows - 1)                  # 0 back .. 1 front
        y = y_back + (y_front - y_back) * q
        s = 0.32 + 0.4 * q
        a_h = 0.55 * (1 - q)
        for i in range(per_row):
            x = x_front + side * (i * spread / per_row + rng.uniform(-12, 12) + (r % 2) * spread / per_row / 2)
            x += -side * advance * 40 * math.sin(T * 0.8 + r)
            cr.push_group()
            soldier(cr, x, y + rng.uniform(-6, 6), s, side, T, ph=rng.uniform(0, 6), kit=kit,
                    fight=1.0 if i < 3 else 0.35, lw=3.0 + 2 * q)
            if a_h > 0:                           # atmospheric haze on the far ranks
                cr.set_operator(cairo.OPERATOR_ATOP)      # the haze stays inside the figure
                cr.set_source_rgba(*haze, a_h)
                cr.paint()
            cr.pop_group_to_source()
            cr.paint()


def clash_sparks(cr, T, x, y0, y1, n=14, seed=4):
    """Metal sparks where the two front lines meet."""
    rng = np.random.default_rng(seed)
    for k in range(n):
        p = rng.uniform(0.6, 1.4)
        q = ((T + rng.uniform(0, 2)) / p) % 1
        if q > 0.35:
            continue
        cx, cy = x + rng.uniform(-60, 60), rng.uniform(y0, y1)
        a = 1 - q / 0.35
        glow(cr, cx, cy, 40, hexc("#ffd166"), 0.7 * a)
        for j in range(5):
            ang = rng.uniform(0, 2 * math.pi)
            ln = 10 + 50 * q
            cr.move_to(cx + math.cos(ang) * ln * 0.3, cy + math.sin(ang) * ln * 0.3)
            cr.line_to(cx + math.cos(ang) * ln, cy + math.sin(ang) * ln)
        _src(cr, hexc("#fff3b0"), a)
        cr.set_line_width(3)
        cr.stroke()


def prop_spear(size=260, col=hexc("#d9dde2")):
    """A spear held upright-ish for a chibi hand."""
    def f(cr, x, y, ang, sp, back):
        if not back:
            return
        _limb(cr, [(x, y + size * 0.4), (x, y - size * 0.55)], 9, hexc("#7a5a3a"), sp.outline * 0.8)
        _poly(cr, [(x - 12, y - size * 0.55), (x, y - size * 0.75), (x + 12, y - size * 0.55)])
        _fs(cr, col, sp.outline * 0.8)
    return f
