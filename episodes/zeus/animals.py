"""The gods in animal shape (LEVEL 6, the flight to Egypt): big, readable cartoon animals, each wearing a sign
of the god inside it, so the viewer knows who is who.

    god_animal(cr, kind, x, y, s, T)   feet at (x, y), running right; about 300 px tall at s=1
    kinds: cow (Hera), ibis (Hermes), horse (Poseidon), ram (Hades), goat (Demeter), cat (Hestia)
"""
import math

import cairo

from cinecode.chibi import INK, glow, _fs, _ell, _poly, _smooth, _src, _limb
from cinecode.core import hexc, mix, shade

SPEC = {
    "cow": dict(body="#f6efe0", spot="#5a4a3a", leg="#e8dcc6", god="HERA", accent="#1d3fa8"),
    "ibis": dict(body="#f4f1ea", spot="#2a2a2a", leg="#e07a3a", god="HERMES", accent="#ffd166"),
    "horse": dict(body="#3aa8a0", spot="#1f5f7a", leg="#2e8a84", god="POSEIDON", accent="#2ec4b6"),
    "ram": dict(body="#3a3048", spot="#6f2dbd", leg="#2a2236", god="HADES", accent="#9b5de5"),
    "goat": dict(body="#d9b26f", spot="#7bab4a", leg="#b8904f", god="DEMETER", accent="#f4d35e"),
    "cat": dict(body="#e0703a", spot="#a84a1a", leg="#c85a2a", god="HESTIA", accent="#ffd166"),
}


def _eye(cr, x, y, r, look=(1, 0), scared=True):
    _ell(cr, x, y, r, r * 1.15)
    _fs(cr, hexc("#ffffff"), 3)
    _ell(cr, x + look[0] * r * 0.3, y + look[1] * r * 0.3, r * 0.55, r * 0.65)
    _src(cr, INK)
    cr.fill()
    _ell(cr, x + look[0] * r * 0.3 - r * 0.2, y - r * 0.3, r * 0.18, r * 0.18)
    _src(cr, (1, 1, 1, 1))
    cr.fill()
    if scared:                                   # raised, worried brow
        cr.move_to(x - r * 0.9, y - r * 1.35)
        cr.curve_to(x - r * 0.3, y - r * 1.75, x + r * 0.3, y - r * 1.6, x + r * 0.9, y - r * 1.25)
        _src(cr, INK)
        cr.set_line_width(4)
        cr.stroke()


def _legs(cr, xs, top, ln, ph, col, w=16, hoof=None):
    for k, (lx, p) in enumerate(xs):
        sw = math.sin(ph + p)
        lift = max(0.0, math.cos(ph + p))
        kx = lx + sw * ln * 0.35
        fx = lx + sw * ln * 0.6
        _limb(cr, [(lx, top), (kx, top + ln * 0.55 - 8 * lift), (fx, top + ln - 14 * lift)], w, hexc(col), 4)
        if hoof:
            _ell(cr, fx + 2, top + ln - 14 * lift, w * 0.6, w * 0.4)
            _fs(cr, hexc(hoof), 3)


def god_animal(cr, kind, x, y, s, T, label=True):
    sp = SPEC[kind]
    body, spot, leg = sp["body"], sp["spot"], sp["leg"]
    ph = T * 13
    bob = 6 * abs(math.sin(ph))
    cr.save()
    cr.translate(x, y)
    cr.scale(s, s)
    cr.translate(0, -bob)
    if kind == "ibis":
        # long legs, round body, long curved beak, Hermes' winged cap
        _legs(cr, [(-6, 0.0), (10, math.pi)], -120, 120, ph, leg, w=9)
        _ell(cr, 0, -150, 70, 46, -0.15)
        _fs(cr, hexc(body), 5)
        flap = math.sin(ph * 0.7)
        _smooth(cr, [(-20, -170), (-90, -190 - 60 * flap), (-120, -150 - 40 * flap), (-40, -140)], k=0.35)
        _fs(cr, mix(hexc(body), hexc("#c9c3b8"), 0.4), 4)
        _poly(cr, [(-70, -150), (-118, -136), (-70, -128)])          # black tail tips
        _fs(cr, hexc(spot), 3)
        _limb(cr, [(50, -170), (70, -220), (78, -250)], 18, hexc(body), 5)   # neck
        _ell(cr, 84, -262, 34, 30)
        _fs(cr, hexc(body), 5)
        cr.move_to(108, -262)
        cr.curve_to(150, -258, 180, -235, 196, -200)
        cr.curve_to(176, -228, 150, -246, 108, -250)
        cr.close_path()
        _fs(cr, hexc("#3a3a3a"), 4)
        _eye(cr, 92, -268, 11)
        # winged cap
        cr.move_to(54, -280)
        cr.curve_to(60, -312, 112, -312, 116, -282)
        cr.close_path()
        _fs(cr, hexc(sp["accent"]), 4)
        for k in range(3):
            _ell(cr, 50 - k * 14, -296 - k * 8, 18, 7, -0.5)
            _fs(cr, hexc("#ffffff"), 3)
    elif kind == "cat":
        _legs(cr, [(-70, 0), (60, math.pi), (-50, math.pi), (80, 0)], -70, 70, ph, leg, w=17)
        _ell(cr, 0, -96, 100, 44)
        _fs(cr, hexc(body), 5)
        for k in range(3):                                         # stripes
            cr.move_to(-50 + k * 34, -136)
            cr.curve_to(-46 + k * 34, -116, -56 + k * 34, -100, -50 + k * 34, -86)
            _src(cr, hexc(spot))
            cr.set_line_width(9)
            cr.stroke()
        cr.move_to(-96, -100)                                      # tail with Hestia's flame at the tip
        tx, ty = -170, -200 + 12 * math.sin(ph * 0.5)
        cr.curve_to(-150, -110, -160, -160, tx, ty)
        _src(cr, INK)
        cr.set_line_width(22)
        cr.stroke_preserve()
        _src(cr, hexc(body))
        cr.set_line_width(14)
        cr.stroke()
        glow(cr, tx, ty - 20, 50, hexc("#ffb347"), 0.8)
        _smooth(cr, [(tx - 14, ty), (tx - 6, ty - 40), (tx + 4, ty - 26), (tx + 10, ty - 52), (tx + 18, ty)], k=0.4)
        _fs(cr, hexc("#ffd166"), 3)
        hx, hy = 110, -150
        for sx in (-1, 1):
            _poly(cr, [(hx + sx * 30 - 16, hy - 40), (hx + sx * 40, hy - 92), (hx + sx * 30 + 20, hy - 46)])
            _fs(cr, hexc(body), 4)
        _ell(cr, hx, hy, 62, 54)
        _fs(cr, hexc(body), 5)
        _ell(cr, hx + 8, hy + 22, 28, 18)
        _fs(cr, hexc("#fff0dc"), 3)
        _eye(cr, hx - 14, hy - 6, 14)
        _eye(cr, hx + 30, hy - 6, 14)
        for sx in (-1, 1):                                         # whiskers
            cr.move_to(hx + 8 + sx * 20, hy + 20)
            cr.line_to(hx + 8 + sx * 66, hy + 12)
        _src(cr, INK)
        cr.set_line_width(3)
        cr.stroke()
    else:
        # four-legged: cow, horse, ram, goat
        dims = {"cow": (120, 62, 90), "horse": (118, 52, 112), "ram": (104, 60, 80), "goat": (96, 48, 92)}
        bw, bh, ln = dims[kind]
        top = -ln
        hoof = "#3a2a20" if kind != "ram" else "#18121f"
        _legs(cr, [(-bw * 0.65, 0), (bw * 0.55, math.pi), (-bw * 0.45, math.pi), (bw * 0.75, 0)], top, ln, ph,
              leg, w=20, hoof=hoof)
        by = top - bh * 0.55
        if kind == "ram":                                          # a woolly cloud body
            for k in range(9):
                a = k / 9 * 2 * math.pi
                _ell(cr, math.cos(a) * bw * 0.8, by + math.sin(a) * bh * 0.7, 40, 34)
                _fs(cr, hexc(body), 4)
        _ell(cr, 0, by, bw, bh)
        _fs(cr, hexc(body), 5)
        if kind == "cow":
            for (sx, sy, r) in ((-50, -14, 26), (34, 10, 20), (-6, 26, 14)):
                _ell(cr, sx, by + sy, r, r * 0.8)
                _src(cr, hexc(spot))
                cr.fill()
        if kind == "horse":                                        # sea-foam mane and tail
            for k in range(5):
                _ell(cr, -bw - 10 - k * 6, by - 10 + k * 16, 22, 12, 0.6)
                _fs(cr, hexc("#a8e6e2"), 3)
        else:
            _limb(cr, [(-bw, by - 6), (-bw - 30, by + 30 + 8 * math.sin(ph))], 8, hexc(body), 3)
        # neck and head
        hx, hy = bw + 34, by - bh - 30
        _limb(cr, [(bw * 0.7, by - 10), (hx - 10, hy + 20)], 40 if kind != "goat" else 30, hexc(body), 5)
        if kind == "horse":
            for k in range(5):
                _ell(cr, bw * 0.6 + k * 12, by - bh * 0.7 - k * 16, 18, 11, 0.8)
                _fs(cr, hexc("#a8e6e2"), 3)
        hr = {"cow": 56, "horse": 50, "ram": 50, "goat": 44}[kind]
        _ell(cr, hx, hy, hr, hr * 0.92)
        _fs(cr, hexc(body if kind != "ram" else "#d9cfc6"), 5)
        _ell(cr, hx + hr * 0.55, hy + hr * 0.45, hr * 0.55, hr * 0.38)    # muzzle
        _fs(cr, mix(hexc(body if kind != "ram" else "#d9cfc6"), hexc("#f4c0b0"), 0.5), 4)
        for sx in (-0.15, 0.15):
            _ell(cr, hx + hr * (0.6 + sx), hy + hr * 0.45, 4, 5)
            _src(cr, INK)
            cr.fill()
        _eye(cr, hx - hr * 0.25, hy - hr * 0.2, hr * 0.24)
        _eye(cr, hx + hr * 0.3, hy - hr * 0.2, hr * 0.24)
        if kind == "cow":                                          # horns and Hera's diadem
            for sx in (-1, 1):
                cr.move_to(hx + sx * hr * 0.6, hy - hr * 0.7)
                cr.curve_to(hx + sx * hr * 1.0, hy - hr * 1.0, hx + sx * hr * 1.1, hy - hr * 1.3, hx + sx * hr * 0.9,
                            hy - hr * 1.45)
                _src(cr, INK)
                cr.set_line_width(14)
                cr.stroke_preserve()
                _src(cr, hexc("#f4ead2"))
                cr.set_line_width(8)
                cr.stroke()
            _poly(cr, [(hx - 36, hy - hr * 0.78), (hx - 18, hy - hr * 1.12), (hx, hy - hr * 0.86),
                       (hx + 18, hy - hr * 1.12), (hx + 36, hy - hr * 0.78)])
            _fs(cr, hexc("#ffc93a"), 4)
            _ell(cr, hx, hy - hr * 0.9, 6, 6)
            _fs(cr, hexc(sp["accent"]), 2)
        elif kind == "ram":                                        # curled horns, a dark helm crest
            for sx in (-1, 1):
                cr.arc(hx + sx * hr * 0.75, hy - hr * 0.1, hr * 0.42, 0, 2 * math.pi)
                _src(cr, INK)
                cr.set_line_width(20)
                cr.stroke()
                cr.arc(hx + sx * hr * 0.75, hy - hr * 0.1, hr * 0.42, 0, 2 * math.pi)
                _src(cr, hexc("#8a7a9a"))
                cr.set_line_width(12)
                cr.stroke()
            _poly(cr, [(hx - 30, hy - hr * 0.82), (hx + 30, hy - hr * 0.82), (hx + 10, hy - hr * 1.3),
                       (hx - 10, hy - hr * 1.3)])
            _fs(cr, hexc(sp["accent"]), 4)
        elif kind == "goat":                                       # little horns, beard, a wheat crown
            for sx in (-1, 1):
                _poly(cr, [(hx + sx * 14 - 8, hy - hr * 0.8), (hx + sx * 30, hy - hr * 1.5), (hx + sx * 14 + 8,
                                                                                            hy - hr * 0.8)])
                _fs(cr, hexc("#f4ead2"), 4)
            _poly(cr, [(hx + hr * 0.4, hy + hr * 0.8), (hx + hr * 0.6, hy + hr * 1.4), (hx + hr * 0.8, hy + hr * 0.8)])
            _fs(cr, hexc("#f4ead2"), 3)
            for k in range(5):
                _ell(cr, hx - 30 + k * 15, hy - hr * 0.86, 6, 12, 0.3 * (k - 2))
                _fs(cr, hexc(sp["accent"]), 2)
        elif kind == "horse":                                      # ears and a small trident brand
            for sx in (-1, 1):
                _poly(cr, [(hx + sx * 16 - 9, hy - hr * 0.8), (hx + sx * 22, hy - hr * 1.3), (hx + sx * 16 + 9,
                                                                                            hy - hr * 0.8)])
                _fs(cr, hexc(body), 4)
            tx_, ty_ = -bw * 0.4, by - 4
            cr.move_to(tx_, ty_ + 26)
            cr.line_to(tx_, ty_ - 20)
            for dx in (-14, 0, 14):
                cr.move_to(tx_ + dx, ty_ - 6)
                cr.line_to(tx_ + dx, ty_ - 26)
            cr.move_to(tx_ - 14, ty_ - 6)
            cr.line_to(tx_ + 14, ty_ - 6)
            _src(cr, hexc("#ffd166"))
            cr.set_line_width(6)
            cr.stroke()
    cr.restore()
    return sp["god"], sp["accent"]
