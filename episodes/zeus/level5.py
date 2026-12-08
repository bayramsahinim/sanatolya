"""LEVEL 5 of "Your Life as Zeus": THREE BROTHERS, THREE LOTS.

    python -m episodes.zeus.level5 [out.mp4] [--frames 5,12.5]
"""
import math

import cairo
import numpy as np

from cinecode import hud, env as E, audio as A, levelkit as K
from cinecode.chibi import (Chibi, Pose, INK, glow, prop_bolt, prop_trident, _fs, _smooth, _ell, _limb, _src,
                            _sparkle, _poly)
from cinecode.core import shade, W, H, hexc, mix, clamp, ease_out, ease_io, ease_in, back_out, shake
from cinecode.motion import act, walk, recoil, hop, nod
from episodes.zeus.cast import CAST
from episodes.zeus.hook import cam, cached, flash, vignette, _vg, crown, MUSIC, MAGIC
from episodes.zeus.hud_preview import chibi_portrait
from episodes.zeus.levelbase import LevelBase
from episodes.zeus.level3 import _temple, dust, BATTLE
from episodes.zeus.level4 import helmet, ZEUS
from episodes.zeus import fx

LINES = [
    ('v1', "Now someone has to rule. You could take it all. But you don't."),
    ('v2', 'You and your brothers shake three lots in a helmet.'),
    ('v3', 'Poseidon pulls the sea. Hades pulls the underworld. You pull the sky.'),
    ('w1', 'And because the sky sees everything, you become king of them all.'),
    ('w2', 'You build a palace on Olympus. You marry Hera.'),
    ('w3', "It's... not a happy marriage. But that's another video."),
    ('w4', 'For a moment, everything is perfect. Then the ground starts to shake.'),
]
B = LevelBase("level5", LINES, pause_after={"v1": 0.3, "v3": 0.3, "w1": 0.3, "w3": 0.3})
V, w, END = B.V, B.w, B.END
SHOTS = B.shots([("rule", "v1"), ("lots", "v2"), ("draw", "v3"), ("king", "w1"), ("palace", "w2"),
                 ("marriage", "w3"), ("shake", "w4")])
T0 = B.T0

PICKS = [w("v3", 1), w("v3", 5), w("v3", 10)]     # sea, underworld, sky
REFUSE = w("v1", 11)                             # "But you don't."
WED = w("w2", 7)                                 # "You marry Hera."
QUAKE = w("w4", 8)                               # "...the ground starts to shake."
RATTLE = (V("v2") + 0.5, B.next_t("lots") - 0.1)


# ====================================================================== sets
def set_summit(cr):
    """Olympus after the war: clear dawn, a sea of gold clouds below."""
    E.sky(cr, [(0, "#3a5aa8"), (0.45, "#8ab4e8"), (0.7, "#ffd8a8"), (0.82, "#fff0d0")], H * 0.8)
    glow(cr, 1500, 620, 600, hexc("#fff3c4"), 0.55)
    for (x, y, rx, ry) in ((200, 640, 300, 60), (700, 680, 340, 60), (1200, 660, 320, 56), (1700, 640, 300, 60)):
        E.cloud(cr, x, y, rx, ry, lit="#fff8ee", shade_col="#f0c8b0")
    _smooth(cr, [(-20, H), (-20, 820), (500, 790), (960, 780), (1400, 790), (1940, 820), (1940, H)], close=True, k=0.4)
    _fs(cr, _vg(780, H, hexc("#e0d8c8"), hexc("#8a8270")), 0)
    for k in range(9):                       # marble paving
        cr.move_to(k * 240 - 100, 1080)
        cr.line_to(800 + k * 60, 790)
    _src(cr, INK, 0.12)
    cr.set_line_width(3)
    cr.stroke()


def set_hall(cr):
    """The new palace of Olympus: open marble colonnade over the sky, gold trim, a dais for twelve thrones."""
    E.sky(cr, [(0, "#4a78c8"), (0.5, "#9cc4f0"), (0.8, "#ffe6c0")], 860)
    glow(cr, 960, 300, 700, hexc("#fff3c4"), 0.5)
    for (x, y, rx, ry) in ((260, 420, 220, 44), (980, 380, 260, 50), (1650, 440, 220, 44), (600, 640, 300, 50),
                           (1400, 620, 320, 54)):
        E.cloud(cr, x, y, rx, ry, lit="#fffaf0", shade_col="#f0d0b8")
    # entablature with a frieze of little lightning bolts
    cr.rectangle(0, 0, W, 130)
    _fs(cr, _vg(0, 130, hexc("#fffaf0"), hexc("#d8ccb4")), 5)
    cr.rectangle(0, 112, W, 18)
    _src(cr, hexc("#ffc93a"))
    cr.fill()
    for x in range(40, W, 120):
        _poly(cr, [(x, 30), (x - 14, 62), (x + 2, 62), (x - 10, 96), (x + 18, 52), (x + 2, 52), (x + 12, 30)])
        _fs(cr, hexc("#ffc93a"), 2)
    for x in range(80, W + 1, 352):            # fluted columns
        cr.rectangle(x - 46, 130, 92, 740)
        _fs(cr, _vg(130, 870, hexc("#fffaf0"), hexc("#cfc2a8")), 4)
        for k in (-24, 0, 24):
            cr.move_to(x + k, 160)
            cr.line_to(x + k, 840)
        _src(cr, INK, 0.12)
        cr.set_line_width(3)
        cr.stroke()
        cr.rectangle(x - 60, 128, 120, 34)
        _fs(cr, hexc("#ffc93a"), 4)
        cr.rectangle(x - 60, 836, 120, 34)
        _fs(cr, hexc("#e8dcc4"), 4)
    for x in range(256, W, 352):               # hanging banners
        cr.move_to(x - 40, 130)
        cr.line_to(x + 40, 130)
        cr.line_to(x + 40, 330)
        cr.line_to(x, 300)
        cr.line_to(x - 40, 330)
        cr.close_path()
        _fs(cr, _vg(130, 330, hexc("#1d3fa8"), hexc("#14286a")), 4)
        _poly(cr, [(x + 4, 170), (x - 10, 210), (x + 2, 210), (x - 8, 250), (x + 14, 200), (x + 2, 200), (x + 10, 170)])
        _fs(cr, hexc("#ffc93a"), 0)
    # the dais
    cr.rectangle(0, 860, W, H)
    cr.set_source(_vg(860, H, hexc("#efe4cc"), hexc("#a8987a")))
    cr.fill()
    for y in (860, 900):
        cr.rectangle(0, y - 3, W, 6)
        _src(cr, hexc("#ffc93a"))
        cr.fill()
    cr.rectangle(640, 900, 640, 180)           # a red carpet
    cr.set_source(_vg(900, H, hexc("#c0392b"), hexc("#7a1a14")))
    cr.fill()
    for x in (640, 1274):
        cr.rectangle(x, 900, 6, 180)
        _src(cr, hexc("#ffc93a"))
        cr.fill()


def throne(cr, x, y, s, lit, col="#ffc93a"):
    """A god's throne: tall marble back with a gold frame and pediment, armrests with scrolls, a cushion
    in the god's colour, a stepped base. Feet at (x, y), about 280 units tall."""
    gold, gold_d = hexc("#ffc93a"), hexc("#b8862a")
    marble = _vg(-280, 0, hexc("#fffaf0"), hexc("#c9bfae"))
    c = hexc(col)
    cr.save()
    cr.translate(x, y)
    cr.scale(s, s)
    if lit > 0:
        glow(cr, 0, -140, 190, c, 0.6 * lit)
    cr.rectangle(-104, -16, 208, 16)                          # stepped base
    _fs(cr, _vg(-16, 0, hexc("#e8e0d0"), hexc("#a8a090")), 4)
    cr.rectangle(-90, -28, 180, 14)
    _fs(cr, _vg(-28, -14, hexc("#f4ece0"), hexc("#b8b0a0")), 4)
    # tall back with pediment
    _poly(cr, [(-66, -96), (-66, -236), (0, -282), (66, -236), (66, -96)])
    cr.set_source(marble)
    cr.fill_preserve()
    _src(cr, INK)
    cr.set_line_width(5)
    cr.stroke()
    _poly(cr, [(-52, -110), (-52, -228), (0, -262), (52, -228), (52, -110)])
    _src(cr, mix(gold_d, c, 0.35 * lit), 0.9)
    cr.set_line_width(6)
    cr.stroke()
    _poly(cr, [(-40, -120), (-40, -220), (40, -220), (40, -120)])  # the panel in the god's colour
    _fs(cr, mix(hexc("#d8cfbf"), c, 0.35 + 0.5 * lit), 3)
    cr.arc(0, -246, 12, 0, 2 * math.pi)                       # medallion in the pediment
    _fs(cr, mix(gold_d, c, lit), 3)
    for sx in (-1, 1):                                        # finials
        _ell(cr, sx * 66, -240, 10, 10)
        _fs(cr, gold, 3)
    # armrests with scrolled fronts
    for sx in (-1, 1):
        cr.rectangle(sx * 66 - (24 if sx > 0 else 0), -150, 24, 112)
        _fs(cr, _vg(-150, -38, hexc("#f4ece0"), hexc("#b8b0a0")), 4)
        cr.rectangle(sx * 66 - (30 if sx > 0 else -6) - 3, -160, 30, 14)
        _fs(cr, gold, 3)
        cr.arc(sx * 80, -128, 13, 0, 2 * math.pi)
        _fs(cr, gold, 3)
        cr.arc(sx * 80, -128, 6, 0, 2 * math.pi)
        _src(cr, gold_d)
        cr.fill()
    # seat: cushion and front apron
    cr.rectangle(-64, -104, 128, 28)
    _fs(cr, _vg(-104, -76, shade(c, 0.25), shade(c, -0.25)), 4)
    cr.rectangle(-66, -76, 132, 48)
    cr.set_source(marble)
    cr.fill_preserve()
    _src(cr, INK)
    cr.set_line_width(4)
    cr.stroke()
    cr.rectangle(-66, -62, 132, 8)
    _fs(cr, mix(gold_d, gold, lit), 2)
    cr.restore()


SHOT_KIND = {"card": "summit", "rule": "summit", "lots": "summit", "draw": "summit", "king": "sky", "palace": "hall",
             "marriage": "hall", "shake": "hall"}


def ambience_back(cr, kind, T):
    if kind in ("summit", "sky"):
        E.drifting_clouds(cr, T, [(300, 160, 200, 40, 10), (1200, 120, 240, 46, 7)])
        E.birds(cr, T, n=4, y=260, seed=3, col=(1, 1, 1, 0.8), scale=0.7)
        E.god_rays(cr, 1500, 600, math.pi * 1.1, 1.6, 1400, T, col="#fff3c4", a=0.14, n=8)


def ambience_front(cr, kind, T):
    if kind in ("summit", "sky"):
        E.motes(cr, T, n=30, box=(0, 200, W, 800), col="#fff3c4", a=0.45)
        E.grade(cr, "#ffd38a", 0.14)
        E.vignette(cr, 0.3)
    elif kind == "hall":
        E.motes(cr, T, n=40, box=(0, 100, W, 900), col="#fff3c4", a=0.5, size=2.5, rise=8)
        E.grade(cr, "#ffe0a0", 0.12)
        E.vignette(cr, 0.35)


def bg(cr, name, fn, T, kind=None):
    cr.set_source_surface(cached(name, fn), 0, 0)
    cr.paint()
    ambience_back(cr, kind or name, T)


# ====================================================================== drawings
def lot_icon(cr, x, y, kind, s=1.0, a=1.0):
    cr.save()
    cr.translate(x, y)
    cr.scale(s, s)
    cr.push_group()
    _ell(cr, 0, 0, 46, 40)
    _fs(cr, _vg(-40, 40, hexc("#f4efe4"), hexc("#a8987a")), 5)
    if kind == "sea":
        for k in range(2):
            cr.move_to(-30, -6 + k * 18)
            for j in range(4):
                cr.curve_to(-22 + j * 16, -18 + k * 18, -14 + j * 16, 6 + k * 18, -6 + j * 16, -6 + k * 18)
            _src(cr, hexc("#1a8aa8"))
            cr.set_line_width(6)
            cr.stroke()
    elif kind == "skull":
        _ell(cr, 0, -6, 22, 20)
        _fs(cr, hexc("#3a2a4a"), 0)
        for sx in (-1, 1):
            _ell(cr, sx * 8, -8, 6, 7)
            _fs(cr, hexc("#f4efe4"), 0)
        cr.rectangle(-12, 10, 24, 12)
        _fs(cr, hexc("#3a2a4a"), 0)
    else:
        for (cx_, cy_, r) in ((-14, 4, 14), (4, -6, 18), (18, 6, 12)):
            _ell(cr, cx_, cy_, r, r)
            _fs(cr, hexc("#8ab4e8"), 0)
        cr.rectangle(-28, 6, 56, 12)
        _fs(cr, hexc("#8ab4e8"), 0)
    cr.pop_group_to_source()
    cr.paint_with_alpha(a)
    cr.restore()


def heart_icon(cr, x, y, r, col, crack=0.0):
    cr.save()
    cr.translate(x, y)
    cr.move_to(0, r * 0.9)
    cr.curve_to(-r * 1.6, -r * 0.2, -r * 0.6, -r * 1.3, 0, -r * 0.4)
    cr.curve_to(r * 0.6, -r * 1.3, r * 1.6, -r * 0.2, 0, r * 0.9)
    _fs(cr, hexc(col), 4)
    if crack > 0:
        cr.move_to(0, -r * 0.4)
        cr.line_to(-r * 0.2 * crack, 0)
        cr.line_to(r * 0.2 * crack, r * 0.3 * crack)
        cr.line_to(0, r * 0.9 * crack)
        _src(cr, INK)
        cr.set_line_width(4)
        cr.stroke()
    cr.restore()


# ====================================================================== shots
def shot_card(cr, t, T):
    bg(cr, "summit", set_summit, T)


def shot_rule(cr, t, T):             # v1: you could take it all. But you don't.
    bg(cr, "summit", set_summit, T)
    cr.save()
    cam(cr, 1.15 + 0.1 * ease_io(t / 5), 960, 620)
    tempt = clamp((T - w("v1", 5)) / 0.6) * (1 - clamp((T - REFUSE) / 0.5))
    zp = act(T, Pose(x=880, y=1010, s=1.5, expr="determined", arm_l=(20, 15), arm_r=(70, -60), look=(0.6, -0.1),
                     hold_l=prop_bolt(150)),
             [(w("v1", 5), dict(expr="sly", arm_r=(100, -80), look=(0.7, -0.3)), 0.6),
              (REFUSE, dict(expr="kind", arm_r=(40, 20), look=(0.2, 0.3), head_tilt=-6), 0.5)])
    J = Chibi(ZEUS).draw(cr, zp)
    hx, hy = 880 + J["hand_r"][0] * 1.5, 1010 + J["hand_r"][1] * 1.5
    # the old crown floats in his palm, tempting, then he sets it down on a stone
    put = ease_io(clamp((T - REFUSE) / 0.6))
    cx_ = hx + 30 + (1250 - hx - 30) * put
    cy_ = hy - 60 + (930 - hy + 60) * put
    E.rock(cr, 1250, 1010, 1.2, col="#c9bfae", seed=3)
    glow(cr, cx_, cy_ - 20, 140, hexc("#ff7a2a"), 0.6 * tempt)
    crown(cr, cx_, cy_, 0.55)
    cr.restore()


def shot_lots(cr, t, T):             # v2: you and your brothers shake three lots in a helmet
    bg(cr, "summit", set_summit, T)
    cr.save()
    cam(cr, 1.25, 960, 640)
    sh = math.sin(T * 26) * (RATTLE[0] < T < RATTLE[1])
    for key, x, flip in (("poseidon", 560, False), ("hades", 1360, True)):
        Chibi(CAST[key]).draw(cr, Pose(x=x, y=1010, s=1.35, flip=flip, expr="determined" if key == "poseidon" else "smug",
                                       arm_l=(20, 15), arm_r=(70, -50), look=(0.6, 0.4), lean=4 * sh))
    zp = Pose(x=960, y=1050, s=1.4, expr="grin", arm_l=(90 + 8 * sh, -110), arm_r=(90 - 8 * sh, -110), look=(0, 0.6))
    J = Chibi(ZEUS).draw(cr, zp)
    hx = 960 + (J["hand_l"][0] + J["hand_r"][0]) / 2 * 1.4
    hy = 1050 + (J["hand_l"][1] + J["hand_r"][1]) / 2 * 1.4
    cr.save()
    cr.translate(hx, hy - 40)
    cr.rotate(math.pi + 0.15 * sh)
    helmet(cr, 0, 0, 1.2)
    cr.restore()
    for k in range(3):                        # lots jumping inside
        lot_icon(cr, hx - 40 + k * 40, hy - 70 - abs(18 * math.sin(T * 26 + k * 2)) * (abs(sh) > 0), "", 0.45)
    cr.restore()


def realm_sea(cr, x0, w, T):
    """Poseidon's lot: inside a great wave -- deep teal, light shafts from the surface, bubbles, foam crests."""
    cr.rectangle(x0, 0, w, H)
    cr.set_source(_vg(0, H, hexc("#3fb6d8"), hexc("#062a44")))
    cr.fill()
    fx.shafts(cr, x0 + w * 0.6, -60, math.pi / 2 + 0.15, 0.9, 1100, T, col="#c8f4ff", a=0.22, n=7, seed=2)
    # caustic ripples
    for k in range(10):
        y = 120 + k * 60
        cr.move_to(x0, y + 10 * math.sin(T * 2 + k))
        for j in range(8):
            cr.line_to(x0 + (j + 1) * w / 8, y + 12 * math.sin(T * 2.4 + j * 1.3 + k))
        _src(cr, (0.8, 0.97, 1, 0.07))
        cr.set_line_width(3)
        cr.stroke()
    # swelling wave walls with foam lips, rolling across
    for k in range(4):
        base = 700 - k * 120
        col = mix(hexc("#1fa3b8"), hexc("#0a3a5a"), k / 4)
        cr.move_to(x0, H)
        pts = []
        for j in range(9):
            xx = x0 + j * w / 8
            yy = base + 50 * math.sin(T * (1.6 + 0.3 * k) + j * 0.9 + k * 2)
            pts.append((xx, yy))
            cr.line_to(xx, yy)
        cr.line_to(x0 + w, H)
        cr.close_path()
        _src(cr, col, 0.45)
        cr.fill()
        for (xx, yy) in pts:
            _ell(cr, xx, yy, 26, 9)
            _src(cr, (1, 1, 1, 0.35 - k * 0.07))
            cr.fill()
    rng = np.random.default_rng(3)
    for k in range(40):
        q = (T * (0.2 + 0.25 * rng.random()) + rng.random()) % 1
        bx = x0 + rng.random() * w + 14 * math.sin(T * 3 + k)
        by = H - q * (H + 40)
        r = 3 + 7 * rng.random()
        _ell(cr, bx, by, r, r)
        _src(cr, (0.9, 1, 1, 0.6 * (1 - q)))
        cr.set_line_width(2)
        cr.stroke()
    # a school of little fish flashing past
    for k in range(7):
        fx_ = x0 + ((T * 160 + k * 90) % (w + 200)) - 100
        fy = 380 + 40 * math.sin(k * 1.7) + 10 * math.sin(T * 5 + k)
        _ell(cr, fx_, fy, 16, 7)
        _src(cr, (0.85, 0.95, 1, 0.55))
        cr.fill()
        _poly(cr, [(fx_ - 14, fy), (fx_ - 26, fy - 8), (fx_ - 26, fy + 8)])
        cr.fill()


def realm_under(cr, x0, w, T):
    """Hades' lot: a cavern under the world -- the green-glowing Styx, ghost wisps, purple fire, hanging rock."""
    cr.rectangle(x0, 0, w, H)
    cr.set_source(_vg(0, H, hexc("#0a0612"), hexc("#1e0f2e")))
    cr.fill()
    fx.nebula(cr, x0 + w / 2, 520, 420, "#4a1a6a", a=0.25, seed=7, T=T)
    # stalactites
    rng = np.random.default_rng(12)
    for k in range(9):
        sx_ = x0 + (k + 0.5) * w / 9 + rng.uniform(-20, 20)
        ln = rng.uniform(90, 260)
        _poly(cr, [(sx_ - 34, -10), (sx_ + 34, -10), (sx_ + 4, ln), (sx_ - 4, ln)])
        _fs(cr, _vg(0, ln, hexc("#2a1a3a"), hexc("#120a1a")), 4)
    # the river Styx, glowing
    glow(cr, x0 + w / 2, 1010, 500, hexc("#3aff9a"), 0.25)
    for k in range(5):
        y = 960 + k * 26
        cr.move_to(x0, y)
        for j in range(8):
            cr.line_to(x0 + (j + 1) * w / 8, y + 8 * math.sin(T * 1.5 + j + k))
        _src(cr, (0.3, 1, 0.65, 0.22 - k * 0.03))
        cr.set_line_width(10)
        cr.stroke()
    # purple fire on two braziers
    for bx in (x0 + 80, x0 + w - 80):
        _poly(cr, [(bx - 40, 760), (bx + 40, 760), (bx + 22, 800), (bx - 22, 800)])
        _fs(cr, hexc("#3a2a4a"), 4)
        cr.rectangle(bx - 8, 800, 16, 150)
        _fs(cr, hexc("#2a1a3a"), 4)
        glow(cr, bx, 700, 200, hexc("#9b5de5"), 0.5)
        for j, (col, sc) in enumerate((("#6f2dbd", 1.0), ("#b38aff", 0.65), ("#f0e0ff", 0.3))):
            fl = 0.85 + 0.2 * math.sin(T * 13 + j + bx)
            hh = 120 * sc * fl
            ww = 38 * sc
            sw = 10 * math.sin(T * 8 + j + bx)
            cr.move_to(bx - ww, 760)
            cr.curve_to(bx - ww, 760 - hh * 0.5, bx + sw, 760 - hh * 0.8, bx + sw, 760 - hh)
            cr.curve_to(bx + sw, 760 - hh * 0.8, bx + ww, 760 - hh * 0.5, bx + ww, 760)
            cr.close_path()
            _src(cr, hexc(col), 0.9)
            cr.fill()
    # drifting souls
    for k in range(7):
        q = (T * 0.12 + k / 7) % 1
        gx = x0 + (k + 0.5) * w / 7 + 30 * math.sin(T + k)
        gy = 900 - 700 * q
        a = 0.5 * math.sin(math.pi * q)
        glow(cr, gx, gy, 60, hexc("#9affd0"), a * 0.6)
        _smooth(cr, [(gx - 18, gy + 30), (gx - 20, gy - 10), (gx, gy - 30), (gx + 20, gy - 10), (gx + 18, gy + 30),
                     (gx + 6, gy + 18), (gx, gy + 34), (gx - 6, gy + 18)], k=0.4)
        _src(cr, (0.85, 1, 0.92, a))
        cr.fill()
        for ex in (-7, 7):
            _ell(cr, gx + ex, gy - 6, 3.5, 5)
            _src(cr, (0.1, 0.2, 0.2, a * 1.4))
            cr.fill()
    fx.fog(cr, T, 780, 220, col="#6a4a8a", a=0.3, seed=2, speed=25, n=4)


def realm_sky(cr, x0, w, T):
    """Your lot: the open sky above the clouds -- sun, rays, a sea of cloud, a far storm flickering."""
    cr.rectangle(x0, 0, w, H)
    cr.set_source(_vg(0, H, hexc("#1f5fbf"), hexc("#bfe6ff")))
    cr.fill()
    sx_, sy_ = x0 + w * 0.7, 230
    fx.shafts(cr, sx_, sy_, math.pi * 0.6, 2.4, 1100, T, col="#fff6d0", a=0.22, n=9, seed=5)
    glow(cr, sx_, sy_, 300, hexc("#fff3c4"), 0.85)
    _ell(cr, sx_, sy_, 70, 70)
    _src(cr, hexc("#fffbe6"))
    cr.fill()
    fl = fx.lightning_flicker(T, seed=9, rate=0.8)
    if fl > 0:                                   # a storm far off, lighting up its cloud
        glow(cr, x0 + 120, 420, 200, hexc("#c8d8ff"), 0.6 * fl)
    fx.clouds_band(cr, T, 600, 160, col="#ffffff", lit="#ffe0b0", a=0.95, seed=4, speed=22, n=9, scale=0.9)
    fx.clouds_band(cr, T, 820, 220, col="#f4f8ff", lit="#ffffff", a=1.0, seed=6, speed=35, n=9, scale=1.1)
    # an eagle circling
    a = T * 0.9
    ex, ey = x0 + w / 2 + math.cos(a) * 180, 330 + math.sin(a) * 60
    flap = math.sin(T * 9) * 0.5
    cr.move_to(ex - 46, ey - 12 * flap)
    cr.curve_to(ex - 20, ey - 20 - 10 * flap, ex - 6, ey - 4, ex, ey)
    cr.curve_to(ex + 6, ey - 4, ex + 20, ey - 20 - 10 * flap, ex + 46, ey - 12 * flap)
    _src(cr, (0.25, 0.18, 0.12, 0.85))
    cr.set_line_width(6)
    cr.stroke()


REALMS = {"sea": realm_sea, "skull": realm_under, "cloud": realm_sky}


def shot_draw(cr, t, T):             # v3: Poseidon the sea, Hades the underworld, you the sky
    bg(cr, "summit", set_summit, T)
    cr.set_source_rgba(0, 0, 0, 0.35 * clamp((T - PICKS[0] + 0.2) / 0.3))
    cr.paint()
    panels = [("poseidon", "sea", PICKS[0]), ("hades", "skull", PICKS[1]), ("zeus", "cloud", PICKS[2])]
    for i, (key, lot, at) in enumerate(panels):
        a = clamp((T - at + 0.2) / 0.35)
        if a <= 0:
            continue
        pw = W / 3
        x0 = i * pw
        u = T - at
        # the panel tears open from its centre line, then the world inside keeps living
        open_ = ease_out(a)
        cx_ = x0 + pw / 2
        cr.save()
        cr.rectangle(cx_ - (pw / 2 - 6) * open_, 0, (pw - 12) * open_, H)
        cr.clip()
        cr.save()
        drift = 20 * math.sin(T * 0.4 + i)               # a slow camera drift inside each world
        cr.translate(drift, 0)
        REALMS[lot](cr, x0 - 30, pw + 60, T)
        cr.restore()
        sp = ZEUS if key == "zeus" else CAST[key]
        hold = {"poseidon": prop_trident(260), "zeus": prop_bolt(180)}.get(key)
        react = {"poseidon": "grin", "hades": "angry", "zeus": "proud"}[key]
        pose = act(T, Pose(x=cx_, y=1010 - 30 * (1 - back_out(clamp(u / 0.4))), s=1.35, expr="shocked",
                           arm_l=(20, 15), arm_r=(150, -30), look=(0, -0.4), hold_r=None),
                   [(at + 0.5, dict(expr=react, arm_r=(165, -10) if key != "hades" else (30, 30),
                                    hold_r=hold, head_tilt=8 if key == "hades" else 0,
                                    look=(0, 0) if key != "hades" else (0.3, 0.4)), 0.35)])
        # a rim of the realm's own light on the brother
        glow(cr, cx_, 760, 260, hexc({"sea": "#7fe8ff", "skull": "#9b5de5", "cloud": "#fff3c4"}[lot]), 0.35)
        Chibi(sp).draw(cr, pose)
        lot_icon(cr, cx_, 200 - 30 * back_out(clamp(u / 0.4)), lot, 1.6)
        # the realm's mood over everything in the panel
        E.grade(cr, {"sea": "#2ab8d8", "skull": "#7a3aaa", "cloud": "#ffd38a"}[lot], 0.18)
        E.vignette(cr, 0.35)
        cr.restore()
        # glowing gold dividers between the worlds
        for xx in (cx_ - (pw / 2 - 6) * open_, cx_ + (pw / 2 - 6) * open_):
            cr.move_to(xx, 0)
            cr.line_to(xx, H)
            _src(cr, (1, 0.85, 0.45, 0.9 * a))
            cr.set_line_width(5)
            cr.stroke()
            glow(cr, xx, H / 2, 120, hexc("#ffd36b"), 0.15 * a)


def shot_king(cr, t, T):             # w1: the sky sees everything; king of them all
    bg(cr, "summit", set_summit, T, kind="sky")
    rise = ease_out(clamp((T - w("w1", 9)) / 0.8))
    cr.save()
    cam(cr, 1.0 + 0.15 * ease_io(t / 4), 960, 560)
    # an eye in the sky opens: the sky sees everything
    eye = clamp((T - w("w1", 3)) / 0.5) * (1 - clamp((T - w("w1", 9)) / 0.6))
    if eye > 0:
        glow(cr, 960, 200, 200, hexc("#fff3c4"), 0.7 * eye)
        _ell(cr, 960, 200, 160, 70 * eye)
        _fs(cr, hexc("#fffaf0"), 5)
        _ell(cr, 960, 200, 50 * eye, 50 * eye)
        _fs(cr, hexc("#4a8ad8"), 4)
    for k, (key, x) in enumerate((("poseidon", 380), ("hades", 620), ("hera", 1300), ("demeter", 1540),
                                  ("hestia", 1760))):
        bow = ease_io(clamp((T - w("w1", 10) - k * 0.1) / 0.5))
        Chibi(CAST[key]).draw(cr, Pose(x=x, y=1040, s=1.0, expr="kind" if key != "hades" else "smug",
                                       arm_l=(20, 15), arm_r=(20, 15), lean=-14 * bow * (1 if x > 960 else -1),
                                       head_tilt=10 * bow * (1 if x > 960 else -1), look=((960 - x) / 600, -0.3)))
    Chibi(ZEUS).draw(cr, Pose(x=960, y=1010 - 160 * rise, s=1.45, expr="grin", arm_l=(20, 15), arm_r=(165, -10),
                              hold_r=prop_bolt(200), look=(0, -0.2)))
    for k in range(3):
        E.cloud(cr, 860 + k * 100, 1030 - 160 * rise, 90 * rise, 26 * rise)
    if rise > 0:
        crown(cr, 960, 1010 - 160 * rise - 470 - 120 * (1 - ease_out(clamp((T - w("w1", 10)) / 0.4))), 0.6)
    cr.restore()


def shot_palace(cr, t, T):           # w2: you build a palace on Olympus; you marry Hera
    bg(cr, "hall", set_hall, T, kind="hall")
    cr.save()
    cam(cr, 1.0, 960, 560)
    for k in range(12):                      # twelve thrones rise and light up, one by one
        u = clamp((T - V("w2") - 0.1 - k * 0.12) / 0.4)
        if u <= 0:
            continue
        x = 140 + k * 149
        throne(cr, x, 880 + 160 * (1 - back_out(u)), 0.95, clamp((T - V("w2") - 0.4 - k * 0.12) / 0.3),
               col=["#2ec4b6", "#9b5de5", "#1d3fa8", "#7bab4a", "#e0703a", "#ffc93a"][k % 6])
    wed = ease_io(clamp((T - WED + 0.3) / 0.7))
    hp = Pose(x=1500 - 380 * wed, y=1040, s=1.35, expr="smug", arm_l=(20, 15), arm_r=(20, 15), look=(-0.7, 0))
    if T < WED + 0.4:
        hp = hp.but(**{k: v for k, v in walk(T, WED - 0.3, WED + 0.4, 1500, 1120).items() if k != "x"})
    Chibi(CAST["hera"]).draw(cr, hp)
    Chibi(ZEUS).draw(cr, act(T, Pose(x=800, y=1040, s=1.4, expr="grin", arm_l=(20, 15), arm_r=(20, 15),
                                     look=(0.7, 0)), [(WED, dict(arm_r=(70, -40)), 0.4)]))
    if T > WED + 0.3:
        for k in range(5):
            q = ((T - WED) * 0.8 + k / 5) % 1
            heart_icon(cr, 960 + 80 * math.sin(k * 2 + T), 700 - 300 * q, 14 + 8 * (1 - q), "#ff6fa8")
    cr.restore()


def shot_marriage(cr, t, T):         # w3: not a happy marriage. But that's another video.
    bg(cr, "hall", set_hall, T, kind="hall")
    cr.save()
    cam(cr, 1.3, 960, 620)
    awk = clamp((T - V("w3") - 0.3) / 0.4)
    Chibi(CAST["hera"]).draw(cr, act(T, Pose(x=1160, y=1040, s=1.4, expr="smug", arm_l=(20, 15), arm_r=(20, 15),
                                             look=(-0.7, 0)),
                                     [(V("w3") + 0.2, dict(expr="angry", arm_l=(70, -150), arm_r=(70, -150),
                                                           look=(0.6, -0.2), head_tilt=-10), 0.35)]))
    Chibi(ZEUS).draw(cr, act(T, Pose(x=760, y=1040, s=1.4, expr="grin", arm_l=(20, 15), arm_r=(20, 15),
                                     look=(0.7, 0)),
                             [(V("w3") + 0.5, dict(expr="scared", arm_r=(150, -150), look=(0.3, 0.4),
                                                   head_tilt=8), 0.35)]))
    heart_icon(cr, 960, 420 + 8 * math.sin(T * 3), 50, "#ff6fa8", crack=awk)
    if awk > 0.5:
        for k in range(3):                    # sweat drop on Zeus
            q = (T * 1.4 + k / 3) % 1
            cr.arc(830 + k * 14, 470 + 80 * q, 7, 0, 2 * math.pi)
            _src(cr, (0.7, 0.85, 1, 0.8 * (1 - q)))
            cr.fill()
    cr.restore()


def shot_shake(cr, t, T):            # w4: everything is perfect... then the ground starts to shake
    q = clamp((T - QUAKE + 0.2) / 0.5)
    rumble = q * (0.7 + 0.3 * math.sin(T * 13))
    bg(cr, "hall", set_hall, T, kind="hall")
    cr.save()
    cam(cr, 1.05 + 0.05 * ease_io(t / 3), 960, 560, *shake(T, 22 * rumble, 61))
    for k in range(12):
        throne(cr, 140 + k * 149, 880, 0.95, 1.0 - 0.5 * q,
               col=["#2ec4b6", "#9b5de5", "#1d3fa8", "#7bab4a", "#e0703a", "#ffc93a"][k % 6])
    for k, (key, x) in enumerate((("poseidon", 380), ("hera", 700), ("hestia", 1260), ("demeter", 1560))):
        Chibi(CAST[key]).draw(cr, Pose(x=x, y=1040 + hop(T, QUAKE + 0.1 + k * 0.07, 20, 0.3), s=1.1,
                                       expr="happy" if q < 0.3 else "shocked", arm_l=(20, 15) if q < 0.3 else (120, -60),
                                       arm_r=(20, 15) if q < 0.3 else (120, -60), look=(0, 0.5 * q)))
    Chibi(ZEUS).draw(cr, Pose(x=960, y=1050, s=1.4, expr="happy" if q < 0.3 else "shocked", arm_l=(20, 15),
                              arm_r=(40, 20), hold_r=prop_bolt(150), look=(0, 0.6 * q)))
    if q > 0:                                # the floor cracks
        u = ease_out(clamp((T - QUAKE) / 0.8))
        for side in (-1, 1):
            _smooth(cr, [(960, 1080), (960 + side * 200 * u, 1000), (960 + side * 420 * u, 1050),
                         (960 + side * 700 * u, 980)], close=False, k=0.2)
            _src(cr, INK)
            cr.set_line_width(7)
            cr.stroke()
        for k in range(14):                  # dust trickling from the ceiling
            v = ((T - QUAKE) * 1.3 + k * 0.17) % 1
            cr.arc(100 + k * 130, -20 + 600 * v * v, 5, 0, 2 * math.pi)
            _src(cr, (0.6, 0.55, 0.5, 0.7 * (1 - v)))
            cr.fill()
    cr.restore()
    if q > 0:
        cr.set_source_rgba(0.6, 0.05, 0.05, 0.18 * q * (0.6 + 0.4 * math.sin(T * 8)))
        cr.paint()
    fade = clamp((T - (END - 0.8)) / 0.7)
    if fade > 0:
        cr.set_source_rgba(0, 0, 0, fade)
        cr.paint()


SHOT_FN = {k[5:]: v for k, v in dict(globals()).items() if k.startswith("shot_")}


# ====================================================================== HUD
def hud_layer(cr, T):
    hud.level_card(cr, T, 5, "THREE BROTHERS, THREE LOTS", total=9, dur=B.card)
    hud.stage_tag(cr, T - (V("v1") + 0.3), "MOUNT OLYMPUS • AFTER THE WAR", dur=3.0)
    hud.score_pop(cr, T - (REFUSE + 0.1), "POWER: DECLINED", 1250, 380, col=hud.CYAN, px=6)
    if RATTLE[0] <= T < RATTLE[1]:
        hud.chip(cr, "DRAWING LOTS...", 70, 90, px=5, bg=hud.GOLD, fg=(0.1, 0.05, 0.1))
    for i, (at, name, col) in enumerate(zip(PICKS, ("SEA", "UNDERWORLD", "SKY"), (hud.CYAN, hud.MAGENTA, hud.GOLD))):
        hud.score_pop(cr, T - (at + 0.3), name, W / 6 + i * W / 3, 420, col=col, px=8)
    hud.player_card(cr, T - (w("w1", 9) + 0.2), "ZEUS", "KING OF GODS", lvl=99, portrait=chibi_portrait("zeus_young", "grin"),
                    dur=3.0, accent=hud.GOLD)
    if V("w2") + 0.2 <= T < B.next_t("palace"):
        n = sum(1 for k in range(12) if T > V("w2") + 0.4 + k * 0.12)
        hud.panel(cr, W - 380, 70, 310, 120, border=hud.GOLD, step=6)
        hud.pixel_text(cr, "THRONES", W - 360, 92, 4, hud.WHITE)
        hud.pixel_text(cr, f"{n}/12", W - 100, 130, 6, hud.GOLD, align="right")
    hud.player_card(cr, T - (WED + 0.3), "HERA", "QUEEN OF GODS", portrait=chibi_portrait("hera", "smug"), dur=2.4,
                    player="SPOUSE", accent=hud.MAGENTA, x=W - 720)
    hud.score_pop(cr, T - (w("w3", 6) + 0.1), "ANOTHER VIDEO", 960, 260, col=hud.MAGENTA, px=6)
    hud.callout(cr, T - (w("v1", 5) + 0.2), "KRONOS' OLD CROWN", 1450, 330, 1130, 560, col=hud.ORANGE, dur=1.8)
    hud.callout(cr, T - (V("w3") + 0.5), "MOOD: NO", 1500, 300, 1240, 520, col=hud.MAGENTA, dur=2.0)
    if T > QUAKE:
        if int((T - QUAKE) * 4) % 2 == 0:
            hud.chip(cr, "WARNING", W / 2 - 150, 120, px=8, bg=hud.RED)


# ====================================================================== audio
def rattle(d):
    out = np.zeros(int(d * A.SR))
    rng = np.random.default_rng(4)
    t = 0.0
    while t < d - 0.05:
        x = A.bp(A.noise(0.04, int(t * 100)), 1800, 6000) * np.exp(-np.arange(int(0.04 * A.SR)) / (0.006 * A.SR))
        A.add(out, x * rng.uniform(0.4, 1), t)
        t += rng.uniform(0.03, 0.09)
    return out


def build_audio():
    m = K.Mix(END)
    from episodes.zeus import amb as AMB                    # the scene's room: stereo ambience beds
    for c in AMB.cues(__name__.rsplit(".", 1)[-1], globals().get("T0") or dict(SHOTS), END):
        m.amb(*c)
    from episodes.zeus import foley                        # scene-change whooshes and the extra events
    for clip, t, pk, mx, rate in foley.cues(__name__.rsplit(".", 1)[-1], globals().get("T0") or dict(SHOTS), END):
        m.lib(clip, t, pk, mx, rate)
    m.bed("wind_grass", T0["rule"], T0["king"], -32, fade=0.8)
    m.lib("magic_spell", w("v1", 5) - 0.1, -28)
    m.retro("sfx_menu_select1", REFUSE + 0.1, -26)
    m._place(rattle(RATTLE[1] - RATTLE[0]), RATTLE[0], -24)
    m._place(A.lp(A.noise(1.6, 2), 700) * np.hanning(int(1.6 * A.SR)), PICKS[0] - 0.1, -22)     # the wave
    m.lib("monster_roar_low", PICKS[1] + 0.1, -28, 1.2)
    m.lib("thunder_clap", PICKS[2] + 0.1, -22, 2.0)
    for at in PICKS:
        m.retro("sfx_coin_double1", at + 0.3, -27)
    m.lib("magic_spell", w("w1", 3), -26)
    m.retro("sfx_sounds_powerup3", w("w1", 9) + 0.2, -24)
    m._place(A.sfx_cheer(2.0), w("w1", 10), -30)
    for k in range(12):
        m.retro("sfx_menu_move1", V("w2") + 0.4 + k * 0.12, -32)
    m.retro("sfx_sounds_fanfare1", WED + 0.3, -24)
    m.retro("sfx_damage_hit2", V("w3") + 0.4, -26)
    m.lib("cinematic_boom", QUAKE - 0.05, -16)
    m.lib("rock_break_small", QUAKE + 0.2, -22)
    m._place(A.lp(A.noise(END - QUAKE, 5), 120) * np.linspace(0.3, 1, int((END - QUAKE) * A.SR)), QUAKE, -16)
    return m.render(MAGIC, music_offset=100, narr=B.N, voice=B.voice, end=END,
                    music2=(BATTLE, QUAKE - 0.1, 60, 1.0, 0))


frame = B.main(SHOT_FN, hud_layer, build_audio, kinds=SHOT_KIND, amb_front=ambience_front)

if __name__ == "__main__":
    B.cli(build_audio)
