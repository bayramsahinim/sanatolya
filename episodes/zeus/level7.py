"""LEVEL 7 of "Your Life as Zeus": THE WIFE WHO WAS TOO WISE (Metis, Athena).

    python -m episodes.zeus.level7 [out.mp4] [--frames 5,12.5]
"""
import math

import cairo
import numpy as np

from cinecode import hud, env as E, audio as A, levelkit as K
from cinecode.chibi import Chibi, Pose, INK, glow, draw_baby, _fs, _smooth, _ell, _src, _poly, _sparkle, _limb
from cinecode.core import W, H, hexc, mix, clamp, ease_out, ease_io, ease_in, back_out, shake
from cinecode.motion import act, walk, recoil, hop, nod
from episodes.zeus.cast import CAST
from episodes.zeus.hook import cam, cached, flash, _vg, whisper, crown, kronos_mouth, BABY_HAIR, MUSIC, MAGIC, MIDNIGHT
from episodes.zeus.hud_preview import chibi_portrait
from episodes.zeus.levelbase import LevelBase
from episodes.zeus.level3 import set_grove, owl, cauldron, speed_lines, dust
from episodes.zeus.level4 import ZEUS
from episodes.zeus.level5 import set_hall, heart_icon, throne

LINES = [
    ('a1', 'Your first wife is Metis. The friend who saved your family. The one who brewed the drink.'),
    ('a2', 'Then Gaia tells you a prophecy.'),
    ('a3', 'Metis will have a daughter. Then a son. And that son will be king of gods and men.'),
    ('a4', 'Sound familiar?'),
    ('b1', 'You know how this goes. You lived it.'),
    ('b2', 'You could tell her. You could trust her.'),
    ('b3', 'Instead, you smile. Can you really turn into anything? Show me. Something small.'),
    ('b4', 'She becomes a drop of water.'),
    ('b5', 'And you swallow her.'),
    ('c1', 'Just like your father.'),
    ('d1', 'Months later, you get the worst headache in history.'),
    ('d2', 'Someone splits your head open with an axe... and out steps a woman in full armor.'),
    ('d3', "Athena. Metis' daughter. Goddess of wisdom."),
    ('d4', "The son is never born. You're safe. So why does it feel like you lost?"),
    ("cl", "And down on Earth, someone in your own family is about to steal from you."),
]
B = LevelBase("level7", LINES, pause_after={"a1": 0.3, "a3": 0.3, "a4": 0.6, "b1": 0.3, "b2": 0.5, "b4": 0.3,
                                            "b5": 0.6, "c1": 0.8, "d2": 0.3, "d3": 0.3})
V, w, END = B.V, B.w, B.END
SHOTS = B.shots([("metis", "a1"), ("whisper", "a2"), ("vision", "a3"), ("familiar", "a4"), ("split", "b1"),
                 ("choice", "b2"), ("trick", "b3"), ("drop", "b4"), ("swallow", "b5"), ("father", "c1"),
                 ("headache", "d1"), ("axe", "d2"), ("athena", "d3"), ("lost", "d4")])
T0 = B.T0
METIS = CAST["metis"]

DRINK = w("a1", 14)                                  # "The one who brewed the drink."
DAUGHTER, SON, KING = w("a3", 4), w("a3", 7), w("a3", 13)
SMILE = w("b3", 2)
SMALL = w("b3", 11)
DROP = w("b4", 3)
GULP = w("b5", 2) + 0.15
AXE = w("d2", 6)
OUT = w("d2", 9)
NEVER = w("d4", 3)


# ====================================================================== sets
def set_night_hall(cr):
    """The palace at night: same marble as LEVEL 5, cold blue, a single brazier."""
    set_hall(cr)
    cr.set_source_rgba(0.04, 0.05, 0.16, 0.62)
    cr.paint()
    glow(cr, 960, 380, 500, hexc("#9fb4ff"), 0.15)


SHOT_KIND = {"card": "grove", "metis": "grove", "whisper": "grove", "vision": "void", "familiar": "grove",
             "split": "void", "choice": "grove", "trick": "grove", "drop": "grove", "swallow": "grove",
             "father": "void", "headache": "hall", "axe": "hall", "athena": "hall", "lost": "night"}


def ambience_back(cr, kind, T):
    if kind == "grove":
        E.twinkle(cr, T, n=40, box=(0, 0, W, 500))
        E.fireflies(cr, T, n=18, box=(0, 560, W, 420))
    elif kind == "hall":
        E.drifting_clouds(cr, T, [(300, 520, 200, 40, 10), (1300, 480, 240, 46, 7)], lit="#fffaf0",
                          shade_col="#f0d0b8", a=0.6)


def ambience_front(cr, kind, T):
    if kind == "grove":
        E.motes(cr, T, n=26, box=(0, 300, W, 700), col="#cfe0ff", a=0.35, size=2.2, rise=6)
        E.grade(cr, "#6a7aff", 0.12)
        E.vignette(cr, 0.55)
    elif kind == "void":
        E.motes(cr, T, n=30, box=(0, 0, W, H), col="#d0a0ff", a=0.35, size=2.5, rise=10)
        E.vignette(cr, 0.7)
    elif kind == "hall":
        E.motes(cr, T, n=34, box=(0, 100, W, 900), col="#fff3c4", a=0.45, size=2.5, rise=8)
        E.grade(cr, "#ffe0a0", 0.1)
        E.vignette(cr, 0.35)
    elif kind == "night":
        E.motes(cr, T, n=20, box=(400, 200, 1100, 700), col="#b0c0ff", a=0.3, size=2, rise=3)
        E.vignette(cr, 0.75)


def bg(cr, name, fn, T, kind=None):
    cr.set_source_surface(cached(name, fn), 0, 0)
    cr.paint()
    ambience_back(cr, kind or name, T)


def void(cr, T, col="#2a0a3a"):
    """The prophecy space: deep purple, slow spiral of smoke."""
    g = cairo.RadialGradient(960, 540, 50, 960, 540, 1100)
    g.add_color_stop_rgb(0, *hexc(col)[:3])
    g.add_color_stop_rgb(1, 0.02, 0.0, 0.04)
    cr.set_source(g)
    cr.paint()
    for k in range(6):
        cr.new_path()
        for i in range(80):
            th = i / 80 * 2 * math.pi
            r = 300 + k * 140 + 30 * math.sin(th * 3 + T + k)
            x, y = 960 + math.cos(th + T * 0.1 * (1 + k % 2)) * r, 540 + math.sin(th + T * 0.1) * r * 0.6
            cr.line_to(x, y) if i else cr.move_to(x, y)
        cr.close_path()
        _src(cr, (0.7, 0.4, 1, 0.07))
        cr.set_line_width(30)
        cr.stroke()


# ====================================================================== drawings
def water_drop(cr, x, y, s, T, a=1.0):
    cr.save()
    cr.translate(x, y)
    cr.scale(s, s * (1 + 0.04 * math.sin(T * 6)))
    cr.push_group()
    glow(cr, 0, 0, 70, hexc("#9fe8ff"), 0.6)
    cr.move_to(0, -46)
    cr.curve_to(14, -22, 30, -4, 30, 14)
    cr.curve_to(30, 34, 14, 46, 0, 46)
    cr.curve_to(-14, 46, -30, 34, -30, 14)
    cr.curve_to(-30, -4, -14, -22, 0, -46)
    cr.close_path()
    _fs(cr, _vg(-46, 46, hexc("#dff8ff"), hexc("#4ab4e8")), 4)
    _ell(cr, -10, 8, 6, 10, -0.3)
    _src(cr, (1, 1, 1, 0.9))
    cr.fill()
    # a tiny face: it's still her
    for sx in (-1, 1):
        cr.arc(sx * 9, 18, 3, 0, 2 * math.pi)
        _src(cr, INK)
        cr.fill()
    cr.arc(0, 26, 5, 0.2, math.pi - 0.2)
    _src(cr, INK)
    cr.set_line_width(2)
    cr.stroke()
    cr.pop_group_to_source()
    cr.paint_with_alpha(a)
    cr.restore()


def axe(cr, x, y, ang, s=1.0):
    cr.save()
    cr.translate(x, y)
    cr.rotate(ang)
    cr.scale(s, s)
    _limb(cr, [(0, 0), (0, -320)], 18, hexc("#7a5030"), 5)
    _smooth(cr, [(0, -320), (90, -360), (130, -300), (110, -230), (0, -250)], k=0.3)
    _fs(cr, _vg(-360, -230, hexc("#e8eef4"), hexc("#8a9aa8")), 5)
    cr.restore()


def daze_stars(cr, x, y, T, r=90, a=1.0):
    for k in range(4):
        ang = T * 4 + k * math.pi / 2
        _sparkle(cr, x + math.cos(ang) * r, y + math.sin(ang) * r * 0.35, 16, col=(1, 0.9, 0.3, a))


def sepia(cr, a=0.55):
    cr.set_source_rgba(0.75, 0.55, 0.3, a)
    cr.set_operator(cairo.OPERATOR_MULTIPLY)
    cr.paint()
    cr.set_operator(cairo.OPERATOR_OVER)


def kronos_gulps(cr, x, y, s, T, t_gulp):
    """LEVEL 1 callback: Kronos with a baby flying into his mouth."""
    mx, my = kronos_mouth(x, y, s)
    u = clamp((T - (t_gulp - 0.8)) / 0.8)
    Chibi(CAST["kronos"]).draw(cr, Pose(x=x, y=y, s=s, expr="furious" if u < 1 else "smug", arm_l=(60, -40),
                                        arm_r=(20, 15), look=(-0.6, -0.2)))
    if u < 1:
        bx = (x - 360) + (mx - x + 360) * ease_in(u)
        by = (y - 250) + (my - y + 250) * u - 140 * math.sin(math.pi * u)
        draw_baby(cr, bx, by, 0.4 * (1 - 0.6 * u), expr="scared", spark=False, hair=hexc(BABY_HAIR[2]))


def zeus_at(x, y, s, **kw):
    return Pose(x=x, y=y, s=s, **{"expr": "neutral", "arm_l": (20, 15), "arm_r": (20, 15), **kw})


# ====================================================================== shots
def shot_card(cr, t, T):
    bg(cr, "grove", set_grove, T)


def shot_metis(cr, t, T):            # a1: your first wife is Metis; the friend; the drink
    bg(cr, "grove", set_grove, T)
    owl(cr, 300, 380, 0.8, T)
    cr.save()
    cam(cr, 1.15 + 0.1 * ease_io(t / 6), 960, 620)
    Chibi(METIS).draw(cr, act(T, Pose(x=1120, y=1020, s=1.4, expr="kind", arm_l=(30, 30), arm_r=(70, -60),
                                      look=(-0.6, 0), head_tilt=-4),
                              [(w("a1", 5), dict(expr="happy", arm_l=(40, 60)), 0.4)]))
    Chibi(ZEUS).draw(cr, act(T, Pose(x=800, y=1020, s=1.4, expr="happy", arm_l=(20, 15), arm_r=(60, -40),
                                     look=(0.6, -0.1)),
                             [(w("a1", 5), dict(expr="grin", head_tilt=6), 0.4)]))
    for k in range(4):
        q = ((T - V("a1")) * 0.6 + k / 4) % 1
        heart_icon(cr, 960 + 60 * math.sin(k * 2.3 + T), 640 - 260 * q, 12 + 6 * (1 - q), "#ff9ac8")
    cr.restore()
    # a little memory of the potion she brewed for you (LEVEL 3)
    a = clamp((T - DRINK) / 0.3) * clamp((B.next_t("metis") - T) / 0.3)
    if a > 0:
        cr.save()
        cr.push_group()
        hud.panel(cr, 1360, 150, 420, 300, border=hud.WHITE, step=6)
        cr.rectangle(1376, 166, 388, 268)
        cr.clip()
        cr.set_source_rgb(0.42, 0.3, 0.2)
        cr.paint()
        cauldron(cr, 1570, 330, 0.6, T, hexc("#7ee08a"))
        sepia(cr)
        cr.reset_clip()
        hud.pixel_text(cr, "LEVEL 3", 1570, 410, 4, hud.WHITE, align="center")
        cr.pop_group_to_source()
        cr.paint_with_alpha(a)
        cr.restore()


def shot_whisper(cr, t, T):          # a2: then Gaia tells you a prophecy
    bg(cr, "grove", set_grove, T)
    cr.save()
    cam(cr, 1.35, 900, 600)
    Chibi(METIS).draw(cr, Pose(x=1260, y=1020, s=1.4, expr="kind", arm_l=(20, 15), arm_r=(30, 30), look=(-0.4, 0),
                               alpha=0.8))
    zp = act(T, Pose(x=820, y=1020, s=1.45, expr="happy", arm_l=(20, 15), arm_r=(20, 15), look=(0.5, 0)),
             [(V("a2") + 0.6, dict(expr="shocked", look=(-0.6, -0.3), head_tilt=-8), 0.3)])
    J = Chibi(ZEUS).draw(cr, zp)
    u = ease_io(clamp((T - V("a2")) / 1.2))
    ex, ey = J["head"][0] - 110, J["head"][1]
    whisper(cr, 300 + (ex - 300) * u, 320 + (ey - 320) * u, T, clamp((T - V("a2") + 0.2) / 0.4), r=130 - 50 * u)
    cr.restore()


def shot_vision(cr, t, T):           # a3: a daughter; then a son; king of gods and men
    void(cr, T)
    cr.save()
    cam(cr, 1.0, 960, 540)
    d = back_out(clamp((T - DAUGHTER + 0.2) / 0.4))
    if d > 0:
        glow(cr, 560, 560, 200, hexc("#cfe0ff"), 0.6 * d)
        draw_baby(cr, 560, 560 + 80 * 0.6 * d, 0.6 * d, expr="happy", spark=False, hair=hexc("#4a2c1d"))
    s = clamp((T - SON + 0.2) / 0.4)
    if s > 0:
        grow = 1 + 1.6 * ease_io(clamp((T - KING + 0.6) / 1.2))
        cr.push_group()
        Chibi(ZEUS).draw(cr, Pose(x=1360, y=860 + 160 * grow * 0.6, s=0.7 * grow, expr="smug", arm_l=(20, 15),
                                  arm_r=(165, -10), look=(-0.4, 0)))
        pat = cr.pop_group()
        cr.set_source_rgba(0.08, 0.02, 0.1, 0.95 * s)
        cr.mask(pat)
        for sx in (-1, 1):
            glow(cr, 1360 + sx * 22 * grow, 860 + 96 * grow - 290 * 0.7 * grow, 26 * grow, hexc("#ff5a1f"), s)
        if T > KING - 0.3:
            kk = back_out(clamp((T - KING + 0.3) / 0.4))
            crown(cr, 1360, 860 + 96 * grow - 420 * 0.7 * grow, 0.5 * grow * kk)
    cr.restore()


def shot_familiar(cr, t, T):         # a4: sound familiar?
    bg(cr, "grove", set_grove, T)
    cr.save()
    cam(cr, 2.0 + 0.3 * ease_io(t / 2.5), 960, 560)
    ghost = clamp((T - V("a4") - 0.2) / 0.5)
    if ghost > 0:                              # Kronos' face fades in behind his
        cr.push_group()
        Chibi(CAST["kronos"]).draw(cr, Pose(x=1020, y=1180, s=1.6, expr="smug", look=(-0.2, 0.2)))
        cr.pop_group_to_source()
        cr.paint_with_alpha(0.35 * ghost)
        for sx in (-1, 1):
            glow(cr, 1020 + sx * 38, 640, 30, hexc("#ff7a2a"), 0.6 * ghost)
    Chibi(ZEUS).draw(cr, Pose(x=900, y=1100, s=1.6, expr="shocked", arm_l=(20, 15), arm_r=(20, 15), look=(0.2, 0.3),
                              head_tilt=4 * math.sin(T * 1.3)))
    cr.restore()


def shot_split(cr, t, T):            # b1: you know how this goes; you lived it
    void(cr, T, col="#1a0a24")
    slide = ease_out(clamp((T - V("b1") + 0.1) / 0.5))
    for side in (0, 1):
        x0 = side * W / 2
        cr.save()
        cr.rectangle(x0 + 10, 60, W / 2 - 20, H - 120)
        cr.clip()
        cr.translate((1 - slide) * (-500 if side == 0 else 500), 0)
        if side == 0:
            cr.set_source_rgb(0.32, 0.24, 0.18)
            cr.paint()
            kronos_gulps(cr, 560, 1020, 1.25, T, V("b1") + 1.6)
            sepia(cr)
            hud.pixel_text(cr, "KRONOS", x0 + W / 4, 100, 6, hud.ORANGE, align="center")
        else:
            cr.set_source(_vg(0, H, hexc("#18234e"), hexc("#0a1510")))
            cr.paint()
            Chibi(METIS).draw(cr, Pose(x=1640, y=1020, s=1.2, expr="kind", arm_l=(20, 15), arm_r=(30, 30),
                                       look=(-0.5, 0)))
            Chibi(ZEUS).draw(cr, act(T, Pose(x=1300, y=1020, s=1.25, expr="neutral", arm_l=(60, -40),
                                             arm_r=(20, 15), look=(0.6, -0.2)),
                                     [(w("b1", 5), dict(expr="sly"), 0.4)]))
            hud.pixel_text(cr, "YOU", x0 + W / 4, 100, 6, hud.CYAN, align="center")
        cr.restore()
    cr.rectangle(W / 2 - 6, 0, 12, H)
    _src(cr, INK)
    cr.fill()


def shot_choice(cr, t, T):           # b2: you could tell her; you could trust her
    bg(cr, "grove", set_grove, T)
    cr.save()
    cam(cr, 1.2, 960, 640)
    Chibi(METIS).draw(cr, act(T, Pose(x=1180, y=1020, s=1.4, expr="happy", arm_l=(20, 15), arm_r=(30, 30),
                                      look=(-0.6, 0)),
                              [(w("b2", 4), dict(expr="kind", head_tilt=-8, look=(-0.6, -0.1)), 0.4)]))
    Chibi(ZEUS).draw(cr, act(T, Pose(x=760, y=1020, s=1.4, expr="sad", arm_l=(20, 15), arm_r=(40, 30), look=(0.6, 0.2)),
                             [(w("b2", 2), dict(arm_r=(80, -40), look=(0.6, 0)), 0.5),     # almost reaches for her
                              (w("b2", 6), dict(arm_r=(30, 20), look=(0.2, 0.4)), 0.6)]))
    cr.restore()


def shot_trick(cr, t, T):            # b3: instead, you smile; can you really turn into anything?
    bg(cr, "grove", set_grove, T)
    cr.save()
    cam(cr, 1.2 + 0.1 * ease_io(t / 4), 960, 640)
    shrink = ease_in(clamp((T - SMALL - 0.1) / 0.5))
    if shrink < 1:
        mp = act(T, Pose(x=1180, y=1020, s=1.4, expr="kind", arm_l=(20, 15), arm_r=(30, 30), look=(-0.6, 0)),
                 [(w("b3", 3), dict(expr="grin", arm_l=(150, -30), arm_r=(150, -30)), 0.3),       # "anything?" she shows off
                  (w("b3", 9), dict(expr="happy", arm_l=(20, 15), arm_r=(20, 15), y=1020 + hop(T, w("b3", 9), 30)),
                   0.3)])
        Chibi(METIS).draw(cr, mp.but(s=1.4 * (1 - 0.92 * shrink), y=1020 - 300 * shrink))
        for k in range(10):                     # shapeshift sparkles
            a = k / 10 * 2 * math.pi + T * 3
            _sparkle(cr, 1180 + math.cos(a) * 160 * (1 - shrink), 840 + math.sin(a) * 200 * (1 - shrink),
                     18 * clamp((T - SMALL + 0.3) / 0.3))
    Chibi(ZEUS).draw(cr, act(T, Pose(x=760, y=1020, s=1.4, expr="neutral", arm_l=(20, 15), arm_r=(20, 15),
                                     look=(0.6, 0)),
                             [(SMILE - 0.2, dict(expr="sly", head_tilt=6, arm_l=(60, -110)), 0.3),
                              (w("b3", 9), dict(arm_r=(80, -40), look=(0.6, -0.2)), 0.3)]))
    cr.restore()


def shot_drop(cr, t, T):             # b4: she becomes a drop of water
    bg(cr, "grove", set_grove, T)
    cr.save()
    cam(cr, 1.8, 900, 620)
    J = Chibi(ZEUS).draw(cr, Pose(x=760, y=1020, s=1.4, expr="sly", arm_l=(20, 15), arm_r=(70, -80), look=(0.6, 0.3)))
    hx, hy = 760 + J["hand_r"][0] * 1.4, 1020 + J["hand_r"][1] * 1.4
    u = ease_io(clamp((T - V("b4")) / 0.9))
    x, y = 1060 + (hx + 30 - 1060) * u, 760 + (hy - 40 - 760) * u - 80 * math.sin(math.pi * u)
    water_drop(cr, x, y, 0.9 + 0.3 * clamp((T - DROP) / 0.3), T)
    cr.restore()


def shot_swallow(cr, t, T):          # b5: and you swallow her
    bg(cr, "grove", set_grove, T)
    cr.save()
    cam(cr, 1.9, 900, 560, *shake(T, 6 * recoil(T, GULP, d=0.4), 5))
    zp = act(T, Pose(x=820, y=1020, s=1.45, expr="sly", arm_l=(20, 15), arm_r=(70, -80), look=(0.5, 0.3)),
             [(V("b5") + 0.1, dict(arm_r=(150, -150), look=(0, -0.4), head_tilt=-14), 0.4),
              (GULP + 0.2, dict(expr="neutral", arm_r=(20, 15), look=(0, 0.3), head_tilt=0), 0.5)])
    J = Chibi(ZEUS).draw(cr, zp)
    if T < GULP:
        hx, hy = 820 + J["hand_r"][0] * 1.45, 1020 + J["hand_r"][1] * 1.45
        water_drop(cr, hx + 20, hy - 40, 0.9, T)
    cr.restore()
    if 0 <= T - GULP < 0.12:
        flash(cr, 0.3)


def shot_father(cr, t, T):           # c1: just like your father
    void(cr, T, col="#2a0612")
    cr.save()
    cam(cr, 1.0 + 0.08 * ease_io(t / 3), 960, 540)
    al = ease_io(clamp((T - V("c1")) / 1.2))
    cr.push_group()                            # his father's shadow settles exactly over him
    Chibi(CAST["kronos"]).draw(cr, Pose(x=960 + 260 * (1 - al), y=1040, s=1.7, expr="smug", arm_l=(20, 15),
                                        arm_r=(20, 15)))
    pat = cr.pop_group()
    cr.set_source_rgba(0.5, 0.05, 0.05, 0.6)
    cr.mask(pat)
    Chibi(ZEUS).draw(cr, Pose(x=960, y=1040, s=1.5, expr="neutral", arm_l=(20, 15), arm_r=(20, 15), look=(0, 0.2)))
    if al >= 1:
        for sx in (-1, 1):
            glow(cr, 960 + sx * 36, 590, 24, hexc("#ff3a1a"), 0.7)
    cr.restore()


def shot_headache(cr, t, T):         # d1: months later, the worst headache in history
    bg(cr, "hall", set_hall, T)
    cr.save()
    pain = clamp((T - w("d1", 5)) / 0.8)
    cam(cr, 1.2 + 0.2 * pain, 960, 620, *shake(T, 5 * pain, 3))
    throne(cr, 960, 900, 1.3, 0.6)
    zp = act(T, Pose(x=960, y=1040, s=1.45, expr="neutral", arm_l=(20, 15), arm_r=(20, 15), look=(0, 0.2)),
             [(V("d1") + 0.4, dict(expr="sad", arm_l=(150, -150), arm_r=(150, -150), head_tilt=6), 0.4),
              (w("d1", 5), dict(expr="pain", head_tilt=-8, lean=4 * math.sin(T * 9)), 0.3)])
    J = Chibi(ZEUS).draw(cr, zp)
    hx, hy = J["head"]
    for k in range(6):                         # throbbing pain marks
        a = -math.pi / 2 + (k - 2.5) * 0.4
        r0 = 170 + 20 * math.sin(T * 12)
        cr.move_to(hx + math.cos(a) * r0, hy + math.sin(a) * r0)
        cr.line_to(hx + math.cos(a) * (r0 + 50 * pain), hy + math.sin(a) * (r0 + 50 * pain))
        _src(cr, hexc("#ff3a3a"), pain)
        cr.set_line_width(9)
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.stroke()
    cr.restore()


def shot_axe(cr, t, T):              # d2: someone splits your head open with an axe; out steps Athena
    bg(cr, "hall", set_hall, T)
    cr.save()
    cam(cr, 1.15, 960, 600, *shake(T, 24 * recoil(T, AXE + 0.2, d=0.6), 7))
    zp = Pose(x=960, y=1040, s=1.45, expr="pain", arm_l=(150, -150), arm_r=(150, -150), head_tilt=-6)
    if T > AXE + 0.2:
        zp = zp.but(expr="shocked", arm_l=(120, -30), arm_r=(120, -30), head_tilt=0)
    J = Chibi(ZEUS).draw(cr, zp)
    hx, hy = J["head"]
    # the axe comes in from off-screen (whose hand, we never see)
    sw = clamp((T - AXE) / 0.2)
    if 0 < sw and T < AXE + 0.9:
        axe(cr, 1900 - 700 * ease_in(sw), 200 + 300 * ease_in(sw), -1.2 + 1.0 * ease_in(sw), 1.1)
    if T > AXE + 0.2:                          # light pours out of his head
        beam = clamp((T - AXE - 0.2) / 0.4)
        g = cairo.LinearGradient(hx, hy - 150, hx, -100)
        g.add_color_stop_rgba(0, 1, 0.95, 0.75, 0.8 * beam)
        g.add_color_stop_rgba(1, 1, 0.95, 0.75, 0)
        cr.set_source(g)
        _poly(cr, [(hx - 60, hy - 150), (hx + 60, hy - 150), (hx + 260, -100), (hx - 260, -100)])
        cr.fill()
    if T > OUT - 0.2:                          # Athena leaps out, flips and lands in full armor
        u = clamp((T - OUT + 0.2) / 0.9)
        ax = hx + (1380 - hx) * ease_io(u)
        ay = (hy - 180) + (1040 - hy + 180) * u - 320 * math.sin(math.pi * u)
        cr.save()
        cr.translate(ax, ay)
        cr.rotate(2 * math.pi * ease_io(clamp((u - 0.1) / 0.7)))
        Chibi(CAST["athena"]).draw(cr, Pose(x=0, y=0, s=1.3, expr="determined", arm_l=(150, -20), arm_r=(150, -20)))
        cr.restore()
        if u >= 1:
            dust(cr, 1380, 1040, T - OUT - 0.7, n=10, w=1.5)
    cr.restore()


def shot_athena(cr, t, T):           # d3: Athena, Metis' daughter, goddess of wisdom
    bg(cr, "hall", set_hall, T)
    cr.save()
    cam(cr, 1.15, 1100, 600)
    Chibi(ZEUS).draw(cr, Pose(x=700, y=1040, s=1.35, expr="shocked", arm_l=(150, -150), arm_r=(20, 15),
                              head_tilt=8 * math.sin(T * 2)))
    daze_stars(cr, 700, 440, T)
    ap = act(T, Pose(x=1380, y=1040, s=1.4, expr="determined", arm_l=(20, 15), arm_r=(40, 60), look=(-0.5, 0)),
             [(w("d3", 3), dict(expr="kind", arm_r=(150, -40), look=(0, -0.2)), 0.4)])
    J = Chibi(CAST["athena"]).draw(cr, ap)
    # an owl lands on her shoulder: her mother's owl
    u = ease_out(clamp((T - w("d3", 1)) / 1.0))
    sx, sy = 1380 - 80, J["head"][1] + 120
    owl(cr, 1900 + (sx - 1900) * u, 300 + (sy - 300) * u - 80 * math.sin(math.pi * u), 0.55, T)
    cr.restore()


def shot_lost(cr, t, T):             # d4: the son is never born; safe; so why does it feel like you lost?
    bg(cr, "nighthall", set_night_hall, T, kind="night")
    cr.save()
    cam(cr, 1.0 + 0.2 * ease_io(t / 7), 960, 640)
    throne(cr, 820, 900, 1.25, 0.3)
    throne(cr, 1140, 900, 1.25, 0.0, col="#9b5de5")      # her empty seat
    Chibi(ZEUS).draw(cr, act(T, Pose(x=820, y=1040, s=1.35, expr="neutral", arm_l=(40, 60), arm_r=(40, 60),
                                     look=(0.6, 0.1)),
                             [(w("d4", 5), dict(expr="sad", look=(0.7, 0.2), head_tilt=8), 0.8)]))
    glow(cr, 1140, 760, 60, hexc("#9fe8ff"), 0.3 + 0.1 * math.sin(T * 2))   # a single glint on her seat
    water_drop(cr, 1140, 760, 0.35, T, a=0.6)
    cr.restore()
    fade = clamp((T - (END - 0.9)) / 0.8)
    if fade > 0:
        cr.set_source_rgba(0, 0, 0, fade)
        cr.paint()


SHOT_FN = {k[5:]: v for k, v in dict(globals()).items() if k.startswith("shot_")}


# ====================================================================== HUD
def hud_layer(cr, T):
    hud.level_card(cr, T, 7, "THE WIFE WHO WAS TOO WISE", total=9, dur=B.card)
    hud.player_card(cr, T - (V("a1") + 0.4), "METIS", "WIFE • CLEVEREST TITAN", portrait=chibi_portrait("metis", "kind"),
                    dur=2.8, player="SPOUSE", accent=hud.MAGENTA)
    if T0["whisper"] + 0.6 <= T < T0["choice"]:
        hud.chip(cr, "PROPHECY", W - 330, 80, px=6, bg=(0.6, 0.25, 0.9), fg=hud.WHITE)
    hud.score_pop(cr, T - (DAUGHTER + 0.2), "DAUGHTER", 560, 330, col=hud.CYAN, px=7)
    hud.score_pop(cr, T - (SON + 0.2), "SON", 1360, 300, col=hud.RED, px=8)
    if T0["vision"] + 0.5 <= T < T0["familiar"] and T > KING:
        hud.pixel_text(cr, "KING OF GODS AND MEN", W / 2, 140, 7, (hud.GOLD, hud.ORANGE), align="center")
    hud.callout(cr, T - (V("a4") + 0.3), "DEJA VU", 1460, 260, 1110, 470, col=hud.ORANGE, dur=1.8)
    hud.choose_box(cr, T - (V("b2") - 0.1), ["TRUST?", "SWALLOW?"], y=110, dur=B.next_t("choice") - V("b2") + 0.1,
                   pick=0 if T < w("b2", 4) else None, pick_t=1.0)
    hud.callout(cr, T - (DROP + 0.2), "METIS", 1350, 330, 1100, 520, col=hud.CYAN, dur=1.8)
    if T > GULP:
        hud.choose_box(cr, T - GULP, ["TRUST?", "SWALLOW?"], y=110, dur=B.next_t("father") - GULP, pick=1, pick_t=0.0)
    if T0["father"] + 0.3 < T < B.next_t("father"):
        k = back_out(clamp((T - T0["father"] - 0.3) / 0.3))
        a = clamp((B.next_t("father") - T) / 0.3)
        cr.save()
        cr.translate(W / 2, 900)
        cr.rotate(-0.08)
        cr.scale(k, k)
        cr.push_group()
        hud.panel(cr, -400, -70, 800, 140, border=hud.RED, step=7)
        hud.pixel_text(cr, "JUST LIKE HIM", 0, -38, 10, hud.RED, align="center")
        cr.pop_group_to_source()
        cr.paint_with_alpha(a)
        cr.restore()
    hud.stage_tag(cr, T - (V("d1") + 0.2), "MONTHS LATER", dur=2.2, tag="TIME", accent=hud.GOLD)
    if T0["headache"] + 0.4 <= T < T0["axe"] + 0.6:
        v = 0.2 + 1.2 * clamp((T - V("d1") - 0.3) / 2.0)
        hud.panel(cr, W - 620, 80, 550, 110, border=hud.RED, step=6)
        hud.pixel_text(cr, "HEADACHE", W - 600, 100, 4, hud.WHITE)
        cr.rectangle(W - 600, 140, 510 * min(v, 1.0), 30)
        _src(cr, hud.RED if v < 1 else (hud.MAGENTA if int(T * 8) % 2 else hud.RED))
        cr.fill()
        if v >= 1:
            hud.pixel_text(cr, "ERROR", W - 250, 100, 4, hud.MAGENTA)
    hud.player_card(cr, T - (V("d3") + 0.05), "ATHENA", "GODDESS OF WISDOM", portrait=chibi_portrait("athena", "determined"),
                    dur=3.0, player="NEW HERO", accent=hud.GOLD, x=W - 790)
    hud.score_pop(cr, T - (NEVER + 0.1), "SON: NEVER BORN", 1400, 330, col=hud.CYAN, px=6)
    if T > w("d4", 7):
        a = clamp((T - w("d4", 7)) / 0.6) * (1 - clamp((T - END + 1.2) / 0.5))
        cr.push_group()
        hud.pixel_text(cr, "YOU WIN?", W / 2, 140, 8, hud.WHITE, align="center")
        cr.pop_group_to_source()
        cr.paint_with_alpha(a)


# ====================================================================== audio
def build_audio():
    m = K.Mix(END)
    from episodes.zeus import amb as AMB                    # the scene's room: stereo ambience beds
    for c in AMB.cues(__name__.rsplit(".", 1)[-1], globals().get("T0") or dict(SHOTS), END):
        m.amb(*c)
    from episodes.zeus import foley                        # scene-change whooshes and the extra events
    for clip, t, pk, mx, rate in foley.cues(__name__.rsplit(".", 1)[-1], globals().get("T0") or dict(SHOTS), END):
        m.lib(clip, t, pk, mx, rate)
    m._place(A.sfx_crickets(T0["vision"] - T0["metis"]), T0["metis"], -34, fade=0.5, mx=T0["vision"] - T0["metis"])
    m.retro("sfx_sounds_pause1_in", DRINK, -28)
    m.lib("magic_spell", V("a2") - 0.1, -24)
    m.retro("sfx_coin_double1", DAUGHTER + 0.1, -28)
    m.lib("heartbeat", SON, -28, 2.0)
    m.lib("cinematic_boom", KING, -22)
    m.lib("whoosh_cinematic", V("a4") - 0.1, -28)
    m.retro("sfx_menu_move1", V("b1") + 0.1, -26)
    m._place(A.sfx_gulp(), V("b1") + 1.6, -26)
    for k in range(4):
        m.retro("sfx_menu_move1", V("b2") + 0.5 + k * 0.5, -30)
    m._place(A.sfx_sparkle(), SMALL, -26)
    m._place(A.sfx_slide_down(), SMALL + 0.1, -30)
    m._place(A.sfx_drip(), DROP + 0.1, -24)
    m.retro("user_swallow_2", GULP - 0.05, -18)
    m.retro("sfx_menu_select1", GULP + 0.1, -24)
    m.lib("heartbeat", V("c1"), -24, 2.4)
    m.lib("cinematic_boom", T0["father"] + 0.3, -20)
    m._place(A.sfx_heartbeat(), V("d1") + 0.4, -26)
    m._place(A.sfx_heartbeat(), V("d1") + 1.2, -24)
    m._place(A.sfx_beep(1200, 0.5), w("d1", 6), -30)
    m.lib("whoosh_cinematic", AXE - 0.05, -22)
    m.retro("sfx_sounds_impact3", AXE + 0.2, -18)
    m._place(A.sfx_bonk(), AXE + 0.22, -22)
    m.retro("sfx_sounds_powerup3", OUT - 0.1, -22)
    m.retro("sfx_sounds_fanfare1", OUT + 0.7, -22)
    m.lib("shield_hit", OUT + 0.7, -26)
    m._place(A.sfx_flap(), w("d3", 1) + 0.2, -28)
    m.retro("sfx_sounds_pause1_out", NEVER, -30)
    return m.render(MIDNIGHT, music_offset=18, narr=B.N, voice=B.voice, end=END,
                    dips=[(T0["vision"], T0["headache"] - 0.2, -10), (T0["lost"], END + 1, -8)])


frame = B.main(SHOT_FN, hud_layer, build_audio, kinds=SHOT_KIND, amb_front=ambience_front)

if __name__ == "__main__":
    B.cli(build_audio)
