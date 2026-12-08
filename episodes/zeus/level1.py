"""LEVEL 1 of "Your Life as Zeus": THE STONE IN THE BLANKET (Ouranos, Gaia's sickle, Kronos, the stone).

    python -m episodes.zeus.level1 [out.mp4] [--frames 3,12.5]   (--frames = stills only, for checks)

Until the Charon narration for this level exists, line timings are estimated (~2.7 words/s) and the
draft is rendered with the narration as on-screen subtitles. When the take exists, put its measured
sentence spans in VT_MEASURED (seconds in the take) and set VOICE: every scene and cue follows.
"""
import math
import pathlib
import subprocess
import sys

import cairo
import numpy as np

from cinecode import hud, audio as A, env as E, levelkit as K
from cinecode.chibi import (set_clock, Chibi, Pose, INK, draw_baby, glow, prop_sickle, _fs, _smooth, _ell, _limb, _cloud, _src,
                            _sparkle, _poly)
from cinecode.core import W, H, hexc, shade, mix, clamp, ease_out, ease_io, ease_in, back_out, shake
from episodes.zeus.cast import CAST, SHEET_POSES
from episodes.zeus.hook import (cam, cached, paint_set, ambience_front, AMB_BACK, AMB_FRONT, LAST_SET, set_palace, set_sky_tall, giant_hand, whisper, crown, silhouette,
                                stone_bundle, sky_face, vignette, flash, kronos_mouth, _vg, _grad, _db, _load,
                                MUSIC, SFX_DIR, BABY_HAIR)
from episodes.zeus.hud_preview import chibi_portrait, stone_icon

FPS = 30
LEAD = K.HEAD
VOICE = "assets/audio/tts_zeus/level1_Charon.wav"   # None -> draft with estimated timing + subtitles
_TAKE = __import__("json").loads(__import__("pathlib").Path(VOICE).with_suffix(".json").read_text()) if VOICE else {}
VT_MEASURED = {k: tuple(v) for k, v in _TAKE.items() if not k.startswith("_")}   # line -> (start, end) in the take

LINES = [
    ("a1", "Before you, there was the Sky. Your grandfather, Ouranos."),
    ("a2", "Every night, he lay over the Earth. And he hated what they made together: his own children."),
    ("a3", "So he pushed them back down, deep inside the Earth."),
    ("a4", "The Earth was their mother, Gaia. And it hurt her."),
    ("b1", "So she made a sickle of grey stone and asked her sons: who will stop him?"),
    ("b2", "Five of them said nothing. Only the youngest said yes. Kronos. Your father."),
    ("c1", "That night, he hid in the dark. When the Sky came down, he swung."),
    ("c2", "The Sky fled, forever. And Kronos took the throne."),
    ("c3", "But as Ouranos rose away, he shouted a curse: One day, your own son will do the same to you."),
    ("d1", "So Kronos made sure he'd never have a son."),
    ("d2", "Every time your mother Rhea gave birth, he took the baby... and swallowed it."),
    ("d3", "Hestia. Demeter. Hera. Hades. Poseidon."),
    ("e1", "Then you're born. Rhea runs into the night."),
    ("e2", "And when Kronos holds out his hand, she gives him a stone, wrapped in a blanket."),
    ("e3", "He swallows it without even looking."),
    ("e4", "Was it really that easy? For now, yes."),
         ("cl", "But a baby can't stay quiet forever. And your father is listening."),
]
TEXT = dict(LINES)
# extra breathing room after a line (dramatic beats)
PAUSE_AFTER = {"a4": 0.5, "b2": 0.5, "c1": 0.4, "c3": 0.6, "d3": 0.5, "e3": 0.4}


def _estimate():
    vt, t = {}, 0.0
    for k, txt in LINES:
        words = len(txt.replace("...", " ").split())
        # names read slower; every full stop adds a little pause
        d = words / 2.7 + 0.18 * max(0, txt.count(".") - 1)
        if k == "d3":
            d = 4.2                   # five names, read one by one
        vt[k] = (round(t, 2), round(t + d, 2))
        t += d + 0.45 + PAUSE_AFTER.get(k, 0)
    return vt


if VT_MEASURED:   # the real take, with the dramatic beats pasted back in between lines
    VT, PIECES = K.space_take(VT_MEASURED, [k for k, _ in LINES], PAUSE_AFTER)
else:
    VT, PIECES = _estimate(), None


def V(k, i=0):
    return VT[k][i] + LEAD


def frac(T, k):
    """Progress 0..1 through line k."""
    a, b = V(k), V(k, 1)
    return clamp((T - a) / max(0.01, b - a))


END = V("cl", 1) + K.TAIL
# shot -> line it starts on (cut lands a hair before the line)
SHOT_LINES = [("cosmos", "a1"), ("lovers", "a2"), ("buried", "a3"), ("gaia", "a4"), ("forge", "b1"),
              ("brothers", "b2"), ("ambush", "c1"), ("fled", "c2"), ("curse", "c3"), ("throne", "d1"),
              ("first", "d2"), ("five", "d3"), ("run", "e1"), ("swap", "e2"), ("gulp", "e3"), ("easy", "e4")]
SHOTS = [(nm, 0.0 if i == 0 else V(k) - 0.25) for i, (nm, k) in enumerate(SHOT_LINES)]
NAMES = ["HESTIA", "DEMETER", "HERA", "HADES", "POSEIDON"]


def _word_t(k, n_words_before):
    """Rough time a word lands inside line k (for gulps on each name, etc.)."""
    a, b = V(k), V(k, 1)
    tot = len(TEXT[k].replace("...", " ").split())
    return a + (b - a) * n_words_before / tot


GULPS5 = ([t - VT_MEASURED["d3"][0] + VT["d3"][0] + LEAD + 0.25 for t in _TAKE["_d3_names"]] if "_d3_names" in _TAKE
          else [_word_t("d3", i) + 0.25 for i in range(5)])
FIRST_GULP = _word_t("d2", 11) + 0.35          # "...and swallowed it."
STONE_GULP = _word_t("e3", 2) + 0.1            # "He swallows it..."
SWING = _word_t("c1", 12)
BURY_HIT = V("a3") + 1.0                       # the Sky's hand hits the ground                      # "he swung."


# ====================================================================== sets
def set_earth(cr):
    """Night sky over the curve of the Earth."""
    _grad(cr, "#05031a", "#2a1d5c", 0, H * 0.8)
    cr.paint()
    rng = np.random.default_rng(4)
    for _ in range(260):
        cr.arc(rng.random() * W, rng.random() * H * 0.75, 1 + rng.random() ** 3 * 3, 0, 2 * math.pi)
        _src(cr, (1, 1, 1, 0.3 + 0.6 * rng.random()))
        cr.fill()
    glow(cr, W * 0.25, H * 0.3, 500, hexc("#7a4fd8"), 0.2)
    glow(cr, W * 0.8, H * 0.2, 420, hexc("#3a8cff"), 0.18)
    glow(cr, W / 2, H * 0.92, 900, hexc("#7ad0ff"), 0.25)
    cr.arc(W / 2, H * 0.78 + 2600, 2600, 0, 2 * math.pi)
    _fs(cr, _vg(H * 0.75, H, hexc("#3f8f4a"), hexc("#1d3a22")), 7)
    for x0, w in ((300, 260), (1250, 340), (820, 200), (1650, 220)):
        _smooth(cr, [(x0 - w, H * 0.86), (x0 - w * 0.3, H * 0.79), (x0 + w * 0.2, H * 0.8), (x0 + w, H * 0.87)],
                close=False)
        _src(cr, hexc("#2f6f3a"))
        cr.set_line_width(5)
        cr.stroke()


def set_cutaway(cr):
    """A slice of the Earth: grass on top, layers of soil, a glowing hollow deep below."""
    _grad(cr, "#0b0626", "#2a1d5c", 0, 300)
    cr.rectangle(0, 0, W, 300)
    cr.fill()
    layers = [(300, "#3f8f4a", "#2d6a35"), (340, "#7a4f2c", "#5c3a20"), (560, "#5c3a20", "#3f2716"),
              (780, "#3f2716", "#24160c")]
    for i, (y0, c0, c1) in enumerate(layers):
        y1 = layers[i + 1][0] if i + 1 < len(layers) else H
        cr.move_to(0, y0)
        for x in range(0, W + 1, 60):
            cr.line_to(x, y0 + 10 * math.sin(x * 0.01 + i))
        cr.line_to(W, H)
        cr.line_to(0, H)
        cr.close_path()
        cr.set_source(_vg(y0, y1, hexc(c0), hexc(c1)))
        cr.fill_preserve()
        _src(cr, INK)
        cr.set_line_width(6)
        cr.stroke()
    rng = np.random.default_rng(8)
    for _ in range(46):
        x, y = rng.random() * W, 380 + rng.random() * 660
        _ell(cr, x, y, 14 + rng.random() * 30, 9 + rng.random() * 16, rng.random())
        _fs(cr, shade(hexc("#6e5a4a"), rng.random() * 0.3 - 0.15), 4)
    # roots reaching down from the grass, worm tunnels, glowing crystals by the hollow
    rng = np.random.default_rng(18)
    for _ in range(16):
        x = rng.random() * W
        pts = [(x, 300)]
        for k in range(4):
            pts.append((pts[-1][0] + rng.uniform(-30, 30), pts[-1][1] + rng.uniform(30, 60)))
        _limb(cr, pts, 6, hexc("#8a6a3a"), 2)
    for _ in range(8):
        x, y = rng.random() * W, 420 + rng.random() * 500
        _smooth(cr, [(x, y), (x + 60, y + 20), (x + 120, y - 10)], close=False)
        _src(cr, hexc("#2a1a0c"), 0.6)
        cr.set_line_width(9)
        cr.stroke()
    E.grass(cr, 292, 306, 120, "#2d6a35", seed=3, h=22)
    E.flowers(cr, 290, 300, 20, seed=2, s=0.7)
    # the hollow where the children are kept
    _ell(cr, W / 2, 900, 520, 120)
    _fs(cr, _vg(780, 1020, hexc("#170c06"), hexc("#2c1a0e")), 6)
    for (x, y, h) in ((500, 940, 50), (540, 950, 34), (1400, 945, 46), (1440, 955, 30), (760, 990, 28)):
        glow(cr, x, y - h / 2, 60, hexc("#9b5de5"), 0.5)
        _smooth(cr, [(x - 10, y), (x, y - h), (x + 10, y)], k=0.1)
        _fs(cr, hexc("#c9a0ff"), 3)


def set_dusk_hill(cr):
    _grad(cr, "#2a1d5c", "#ff8a5c", 0, H * 0.75)
    cr.paint()
    glow(cr, 1500, 620, 420, hexc("#ffd36b"), 0.6)
    E.range_(cr, 760, 260, 41, hexc("#7a4a7a"), hexc("#a8608a"), peaks=4)
    E.haze(cr, 480, 780, "#ff9a7a", 0.45)
    E.range_(cr, 820, 140, 42, hexc("#5a6a4a"), hexc("#7a7a5a"), peaks=6)
    E.haze(cr, 640, 840, "#ff9a7a", 0.3)
    _smooth(cr, [(-50, H + 50), (-50, 760), (500, 640), (960, 610), (1400, 650), (W + 50, 740), (W + 50, H + 50)],
            k=0.4)
    _fs(cr, _vg(600, H, hexc("#4f8f3f"), hexc("#1d3a22")), 7)
    E.grass(cr, 640, 1060, 160, "#3f7f3a", seed=7, h=28)
    E.flowers(cr, 660, 1060, 40, seed=8)
    for (x, y, sc, sd) in ((220, 900, 60, 1), (1700, 880, 70, 2)):
        E.rock(cr, x, y, sc, "#7a7a6a", sd, moss="#5a8a4a")


def set_forge(cr):
    """Gaia's forge: a cave inside the Earth with lava seams."""
    _grad(cr, "#24160c", "#0a0604")
    cr.paint()
    for (x, y, rx, ry) in ((200, 200, 380, 260), (1700, 160, 420, 280), (960, -60, 700, 220)):
        _cloud(cr, x, y, rx, ry, n=10, bump=0.18)
        _fs(cr, hexc("#3a2616"), 6)
    for pts in ([(0, 520), (220, 560), (380, 520), (560, 600)], [(1400, 420), (1580, 480), (1760, 450), (W, 520)],
                [(700, 140), (820, 200), (900, 170)]):
        _smooth(cr, pts, close=False)
        _src(cr, hexc("#ff7a1f"), 0.5)
        cr.set_line_width(16)
        cr.stroke_preserve()
        _src(cr, hexc("#ffd36b"))
        cr.set_line_width(5)
        cr.stroke()
    glow(cr, 1100, 760, 520, hexc("#ff7a1f"), 0.35)
    for (x, y, h) in ((160, 900, 70), (1780, 900, 90), (1850, 900, 50)):
        glow(cr, x, y - h / 2, 70, hexc("#ff7a1f"), 0.5)
        _smooth(cr, [(x - 14, y), (x, y - h), (x + 14, y)], k=0.1)
        _fs(cr, hexc("#ffb347"), 3)
    cr.rectangle(0, 900, W, 180)
    cr.set_source(_vg(900, H, hexc("#3a2616"), hexc("#140b05")))
    cr.fill()
    cr.rectangle(0, 894, W, 12)
    _src(cr, INK)
    cr.fill()


def set_dusk_plain(cr):
    _grad(cr, "#1a1048", "#d9603a", 0, H * 0.8)
    cr.paint()
    glow(cr, W / 2, 760, 700, hexc("#ffb347"), 0.55)
    E.range_(cr, 840, 300, 51, hexc("#5a2a4a"), hexc("#8a3a4a"), peaks=3)
    E.haze(cr, 540, 860, "#ff9a5a", 0.45)
    E.range_(cr, 880, 120, 52, hexc("#3a1f2f"), hexc("#5a2a3a"), peaks=8)
    cr.rectangle(0, 880, W, 200)
    cr.set_source(_vg(880, H, hexc("#3a2433"), hexc("#140b14")))
    cr.fill()
    cr.rectangle(0, 874, W, 12)
    _src(cr, INK)
    cr.fill()


def set_ambush(cr):
    _grad(cr, "#05031a", "#1a1048", 0, H)
    cr.paint()
    rng = np.random.default_rng(12)
    for _ in range(180):
        cr.arc(rng.random() * W, rng.random() * H * 0.6, 1 + rng.random() ** 3 * 2.5, 0, 2 * math.pi)
        _src(cr, (1, 1, 1, 0.25 + 0.5 * rng.random()))
        cr.fill()
    E.range_(cr, 840, 220, 61, hexc("#141a3a"), hexc("#1f2a50"), peaks=4)
    E.haze(cr, 620, 860, "#3a4a8a", 0.3)
    _smooth(cr, [(-50, H + 50), (-50, 860), (600, 820), (1300, 850), (W + 50, 820), (W + 50, H + 50)], k=0.4)
    _fs(cr, _vg(800, H, hexc("#1d2a3a"), hexc("#080a14")), 7)
    E.grass(cr, 830, 1060, 120, "#24344a", seed=6, h=30)


def _l1_amb():
    AMB_BACK.update({
        "earth": lambda cr, T: (E.twinkle(cr, T, n=26, box=(0, 0, W, H * 0.7), seed=2),
                                E.shooting_star(cr, T, period=3.3, seed=5)),
        "hill": lambda cr, T: (E.god_rays(cr, 1500, 620, math.pi, 1.3, 1300, T, col="#ffd36b", a=0.12, n=7),
                               E.drifting_clouds(cr, T, [(300, 200, 200, 40, 10), (1200, 140, 240, 46, 7)],
                                                 lit="#ffb38a", shade_col="#8a4a6a", a=0.8),
                               E.birds(cr, T, n=4, y=300, seed=4, col=(0.2, 0.08, 0.2, 0.7))),
        "plain": lambda cr, T: (E.god_rays(cr, W / 2, 760, -math.pi / 2, 2.6, 1100, T, col="#ffb347", a=0.12, n=9),),
        "ambush": lambda cr, T: (E.twinkle(cr, T, n=20, box=(0, 0, W, H * 0.55), seed=8),),
        "cutaway": lambda cr, T: None,
        "forge": lambda cr, T: None,
    })
    AMB_FRONT.update({
        "earth": lambda cr, T: E.vignette(cr, 0.45),
        "cutaway": lambda cr, T: (E.motes(cr, T, n=24, box=(0, 320, W, 700), col="#c9a0ff", a=0.4, rise=-8),),
        "hill": lambda cr, T: (E.butterflies(cr, T, n=2, box=(0, 640, W, 260)), E.grade(cr, "#ff9a5a", 0.12),
                               E.vignette(cr, 0.35)),
        "forge": lambda cr, T: (E.embers(cr, T, n=40, seed=6), E.grade(cr, "#ff7a1f", 0.15), E.vignette(cr, 0.5)),
        "plain": lambda cr, T: (E.motes(cr, T, n=30, box=(0, 300, W, 700), col="#ffd36b", a=0.45, rise=4),
                                E.grade(cr, "#ff8a3a", 0.12), E.vignette(cr, 0.4)),
        "ambush": lambda cr, T: (E.fireflies(cr, T, n=14, box=(0, 760, W, 300), seed=9), E.grade(cr, "#3a5aff", 0.1),
                                 E.vignette(cr, 0.5)),
    })


_l1_amb()


def boulder(cr, x, y, s):
    cr.save()
    cr.translate(x, y)
    cr.scale(s, s)
    _smooth(cr, [(-220, 0), (-200, -140), (-90, -230), (60, -220), (190, -150), (230, 0)], k=0.45)
    _fs(cr, _vg(-230, 0, hexc("#4a5062"), hexc("#1c1f2a")), 7)
    _src(cr, INK, 0.4)
    cr.set_line_width(5)
    for pts in ([(-60, -200), (-30, -120), (-70, -60)], [(90, -180), (120, -100)]):
        _smooth(cr, pts, close=False)
        cr.stroke()
    cr.restore()


# ====================================================================== props
def prop_hammer(size=110):
    def f(cr, x, y, ang, sp, back):
        if not back:
            return
        _limb(cr, [(x, y + size * 0.25), (x, y - size)], 13, hexc("#6b4628"), sp.outline * 0.8)
        _smooth(cr, [(x - size * 0.42, y - size * 1.3), (x + size * 0.42, y - size * 1.3),
                     (x + size * 0.42, y - size * 0.92), (x - size * 0.42, y - size * 0.92)], k=0.12)
        _fs(cr, _vg(y - size * 1.3, y - size * 0.9, hexc("#a7a29a"), hexc("#55524f")), sp.outline)
    return f


def prop_baby(s=0.5):
    """A swaddled baby carried in the arms (drawn at the hand)."""
    def f(cr, x, y, ang, sp, back):
        if back:
            draw_baby(cr, x + 10, y + 40, s, expr="happy", spark=False)
    return f


def anvil(cr, x, y, s):
    cr.save()
    cr.translate(x, y)
    cr.scale(s, s)
    _smooth(cr, [(-150, 0), (-120, -70), (-60, -90), (-70, -140), (-180, -150), (-200, -190), (170, -190),
                 (190, -150), (70, -140), (60, -90), (120, -70), (150, 0)], k=0.12)
    _fs(cr, _vg(-190, 0, hexc("#6d6478"), hexc("#2a2530")), 7)
    cr.restore()


def sickle_shape(cr, x, y, s, heat):
    """The grey stone sickle lying on the anvil (heat 0..1 glows it orange)."""
    cr.save()
    cr.translate(x, y)
    cr.scale(s, s)
    cr.arc_negative(0, 0, 120, 0, math.pi * 1.05)
    cr.arc(0, 18, 92, math.pi * 1.05, 0)
    cr.close_path()
    col = mix(hexc("#9aa3ad"), hexc("#ff9a3a"), heat)
    _fs(cr, _vg(-120, 20, shade(col, 0.3), col), 6)
    _limb(cr, [(-120, 10), (-210, 30)], 22, hexc("#6b4628"), 6)
    if heat > 0:
        glow(cr, 0, -40, 200, hexc("#ff7a1f"), 0.5 * heat)
    cr.restore()


def stone_to_sickle(cr, x, y, s, k, heat, flash=0.0):
    """A raw grey boulder on the anvil, knocked into a sickle: k = 0 rough stone .. 1 finished blade (with handle)."""
    rng = np.random.default_rng(5)
    cr.save()
    cr.translate(x, y)
    cr.scale(s, s)
    # the blade emerging (stone grey, glowing with heat at each blow)
    a_bl = clamp((k - 0.1) / 0.7)
    if a_bl > 0:
        cr.push_group()
        cr.arc_negative(0, 0, 120, 0, math.pi * 1.05)
        cr.arc(0, 18, 92, math.pi * 1.05, 0)
        cr.close_path()
        col = mix(hexc("#9aa3ad"), hexc("#ff9a3a"), heat)
        _fs(cr, _vg(-120, 20, shade(col, 0.3), col), 6)
        if k > 0.85:
            _limb(cr, [(-120, 10), (-210, 30)], 22, hexc("#6b4628"), 6)
        cr.pop_group_to_source()
        cr.paint_with_alpha(a_bl)
    # the boulder around it: big and rough at first, chipped smaller with every blow, then gone
    a_rock = 1 - clamp((k - 0.45) / 0.5)
    if a_rock > 0:
        rr = 1 - 0.45 * k
        pts = []
        for j in range(11):
            ang = 2 * math.pi * j / 11
            r = (135 + rng.uniform(-26, 26)) * rr
            pts.append((-10 + math.cos(ang) * r * 1.25, -55 + math.sin(ang) * r * 0.8))
        cr.push_group()
        _poly(cr, pts)
        _fs(cr, _vg(-130, 40, hexc("#5f6670"), hexc("#a3abb5")), 6)
        for j in range(5):                                   # cracks
            cx0, cy0 = pts[j * 2]
            cr.move_to(cx0 * 0.7 - 10 * 0.3, cy0 * 0.7 - 55 * 0.3)
            cr.line_to(-10 + (cx0 + 10) * 0.25, -55 + (cy0 + 55) * 0.25)
        _src(cr, INK, 0.5)
        cr.set_line_width(3)
        cr.stroke()
        if heat > 0:
            glow(cr, -10, -60, 160 * rr, hexc("#ff7a1f"), 0.35 * heat)
        cr.pop_group_to_source()
        cr.paint_with_alpha(a_rock)
    if heat > 0 and a_bl > 0:
        glow(cr, 0, -40, 200, hexc("#ff7a1f"), 0.5 * heat * a_bl)
    if flash > 0:                                            # the last blow: it's done
        glow(cr, -40, -40, 320, hexc("#fff3b0"), 0.8 * flash)
    cr.restore()


def stone_chips(cr, x, y, u, seed, a=1.0):
    """Grey chips knocked off by one blow, u = 0..1 seconds-ish after it."""
    if a <= 0 or u < 0 or u > 1:
        return
    rng = np.random.default_rng(seed)
    for j in range(7):
        ang = -math.pi * rng.uniform(0.05, 0.95)
        sp = rng.uniform(260, 520)
        px = x + math.cos(ang) * sp * u
        py = y + math.sin(ang) * sp * u + 900 * u * u
        r = rng.uniform(6, 13)
        _poly(cr, [(px - r, py), (px, py - r * 0.8), (px + r * 0.9, py + r * 0.3), (px - r * 0.2, py + r)])
        _fs(cr, hexc("#8a929c"), 3)


def little_titan(cr, x, y, s, t, i):
    """One of Ouranos' children: a small glowing chibi in swaddle, eyes open."""
    glow(cr, x, y - 80 * s, 150 * s, hexc("#ffd36b"), 0.55)
    draw_baby(cr, x, y + math.sin(t * 3 + i) * 6, s, expr="scared" if i % 2 else "sad", spark=False,
              hair=hexc(["#c98a1f", "#6b3e1f", "#1b1b2a", "#7a2a6a", "#2a6a7a", "#d9603a"][i % 6]))


def sparks(cr, x, y, t, a, n=16, col="#ffd36b"):
    if a <= 0:
        return
    for j in range(n):
        ang = -math.pi * (0.1 + 0.8 * ((j * 0.37) % 1))
        r = 40 + 260 * t * (0.6 + 0.4 * ((j * 0.61) % 1))
        px, py = x + math.cos(ang) * r, y + math.sin(ang) * r + 400 * t * t
        cr.arc(px, py, 4 + j % 3, 0, 2 * math.pi)
        _src(cr, hexc(col), a)
        cr.fill()


def tear(cr, x, y, a):
    if a <= 0:
        return
    cr.move_to(x, y - 14)
    cr.curve_to(x + 10, y, x + 10, y + 12, x, y + 12)
    cr.curve_to(x - 10, y + 12, x - 10, y, x, y - 14)
    _fs(cr, (0.6, 0.85, 1, a), 3)


def _capsule(cr, p0, p1, w0, w1):
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln, dx / ln
    a0, a1 = w0 / 2, w1 / 2
    cr.new_sub_path()
    cr.move_to(p0[0] + nx * a0, p0[1] + ny * a0)
    cr.line_to(p1[0] + nx * a1, p1[1] + ny * a1)
    cr.arc_negative(p1[0], p1[1], a1, math.atan2(ny, nx), math.atan2(ny, nx) - math.pi)
    cr.line_to(p0[0] - nx * a0, p0[1] - ny * a0)
    cr.arc_negative(p0[0], p0[1], a0, math.atan2(-ny, -nx), math.atan2(-ny, -nx) - math.pi)
    cr.close_path()


def _rrect(cr, x0, y0, x1, y1, r):
    cr.new_sub_path()
    cr.arc(x1 - r, y0 + r, r, -math.pi / 2, 0)
    cr.arc(x1 - r, y1 - r, r, 0, math.pi / 2)
    cr.arc(x0 + r, y1 - r, r, math.pi / 2, math.pi)
    cr.arc(x0 + r, y0 + r, r, math.pi, 1.5 * math.pi)
    cr.close_path()


FINGERS = ((-72, 118, 44), (-25, 146, 47), (22, 140, 46), (68, 112, 41))


def star_hand(cr, x, y, s, spread=0.0, sq=(1.0, 1.0), a=1.0, t=0.0):
    """Ouranos' hand, made of night sky: seen from the back, pointing down, wrist at (x, y).
    The forearm fades into the sky above; stars twinkle inside; a cyan rim glows around it."""
    if a <= 0:
        return

    def shapes(c, g, src):
        def fill():
            c.set_source(src) if isinstance(src, cairo.Pattern) else _src(c, src)
            c.fill()
        _capsule(c, (0, -950), (0, -20), 200 + 2 * g, 170 + 2 * g)
        fill()
        _rrect(c, -102 - g, -45 - g, 102 + g, 150 + g, 55 + g)
        fill()
        for i, (fx, ln, w) in enumerate(FINGERS):
            ang = (i - 1.5) * 0.13 * spread
            b = (fx + math.sin(ang) * ln * 0.5, 125 + math.cos(ang) * ln * 0.5)
            e = (fx + math.sin(ang) * ln, 125 + math.cos(ang) * ln)
            _capsule(c, (fx, 110), b, w + 2 * g, w * 0.95 + 2 * g)
            fill()
            _capsule(c, b, e, w * 0.95 + 2 * g, w * 0.82 + 2 * g)
            fill()
        th = 0.35 * spread
        _capsule(c, (-78, 20), (-140 - 30 * th, 95 + 10 * th), 52 + 2 * g, 46 + 2 * g)
        fill()
        _capsule(c, (-140 - 30 * th, 95 + 10 * th), (-158 - 45 * th, 150 + 15 * th), 46 + 2 * g, 38 + 2 * g)
        fill()

    cr.save()
    cr.translate(x, y)
    cr.scale(s * sq[0], s * sq[1])
    cr.push_group()
    shapes(cr, 26, (0.45, 0.75, 1.0, 0.22))
    shapes(cr, 9, hexc("#bfe6ff"))
    body = cairo.LinearGradient(0, -400, 0, 280)
    body.add_color_stop_rgba(0, *hexc("#120a3a"))
    body.add_color_stop_rgba(0.6, *hexc("#2a3a9a"))
    body.add_color_stop_rgba(1, *hexc("#5a4ac8"))
    shapes(cr, 0, body)
    # stars, nebulae and knuckle lines, masked to the hand
    cr.push_group()
    shapes(cr, 0, (1, 1, 1, 1))
    mask = cr.pop_group()
    cr.push_group()
    glow(cr, -40, -150, 180, hexc("#b04fff"), 0.35)
    glow(cr, 50, 90, 140, hexc("#4fc3ff"), 0.35)
    rng = np.random.default_rng(17)
    for k in range(90):
        sx_, sy_ = rng.uniform(-170, 170), rng.uniform(-900, 290)
        r = 1.5 + rng.random() ** 3 * 5
        tw = 0.55 + 0.45 * math.sin(t * 6 + k)
        cr.arc(sx_, sy_, r, 0, 2 * math.pi)
        _src(cr, (1, 1, 1, tw))
        cr.fill()
    for k in range(6):
        _sparkle(cr, rng.uniform(-90, 90), rng.uniform(-300, 200), 10 + 6 * math.sin(t * 4 + k), (1, 1, 1, 0.9))
    _src(cr, hexc("#bfe6ff"), 0.55)
    cr.set_line_width(5)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for fx, ln, w in FINGERS:
        cr.arc(fx, 112, w * 0.32, math.pi * 0.15, math.pi * 0.85)
        cr.stroke()
    cr.pop_group_to_source()
    cr.mask(mask)
    hand = cr.pop_group()
    # fade the forearm into the sky
    fade = cairo.LinearGradient(0, -700, 0, -120)
    fade.add_color_stop_rgba(0, 0, 0, 0, 0)
    fade.add_color_stop_rgba(1, 0, 0, 0, a)
    cr.set_source(hand)
    cr.mask(fade)
    cr.restore()


# ====================================================================== scenes (t = time in shot, T = global)
def shot_cosmos(cr, t, T):           # a1: before you, there was the Sky
    sky = set_sky_tall()
    cr.set_source_surface(sky, 0, -H * 0.15 * ease_io(clamp(t / 4)))
    cr.paint()
    E.twinkle(cr, T, n=34, box=(0, 0, W, H))
    E.shooting_star(cr, T, period=2.9, seed=1)
    sky_face(cr, W / 2, 440, clamp((T - V("a1") - 1.2) / 1.6), T)


def ouranos_angry(cr, x, y, a, t, rage):
    sky_face(cr, x, y, a, t)
    if rage > 0:
        for sx in (-1, 1):
            glow(cr, x + sx * 230, y, 90, hexc("#ff3a3a"), 0.7 * rage)
        # frown: two brow strokes of stars
        _src(cr, hexc("#ff9a9a"), 0.8 * rage)
        cr.set_line_width(6)
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        for sx in (-1, 1):
            cr.move_to(x + sx * 330, y - 90)
            cr.line_to(x + sx * 140, y - 40)
        cr.stroke()


def shot_lovers(cr, t, T):           # a2: he lay over the Earth; hated their children
    paint_set(cr, "earth", set_earth)
    cr.save()
    cam(cr, 1.0 + 0.06 * ease_io(t / 6), 960, 520)
    rage = clamp((T - _word_t("a2", 9)) / 0.8)
    ouranos_angry(cr, W / 2, 300 + 40 * ease_io(clamp(t / 3)), 1.0, T, rage)
    # the children appear on the Earth
    for i, x in enumerate((560, 760, 960, 1160, 1360, 1560)):
        p = clamp((T - _word_t("a2", 13) - i * 0.12) / 0.5)
        if p > 0:
            little_titan(cr, x, 900 - 20 * math.sin(i), 0.32 * back_out(p), T, i)
    cr.restore()


def shot_buried(cr, t, T):           # a3: pushed back down, deep inside the Earth
    """The starlight hand slams down, the ground splits open, the children fall into the hollow, it shuts."""
    hit = BURY_HIT
    t0 = hit - 0.7
    down = ease_in(clamp((T - t0) / 0.7))
    split = ease_out(clamp((T - hit) / 0.35)) * (1 - ease_io(clamp((T - hit - 2.2) / 0.6)))
    fall = ease_in(clamp((T - hit - 0.15) / 0.9))
    since = T - hit
    amp = 26 * math.exp(-max(0, since) * 3.5) if since > 0 else 3 * down
    if 2.2 < since < 2.9:
        amp = max(amp, 14 * (1 - (since - 2.2) / 0.7))       # second thud when it closes
    sx, sy = shake(T, amp)
    cr.save()
    cr.translate(sx, sy)
    paint_set(cr, "cutaway", set_cutaway)
    # the chasm: a jagged wedge from the grass to the hollow
    if split > 0:
        # jagged V: wide at the grass, narrowing toward the hollow
        rng = np.random.default_rng(31)
        ys = np.linspace(296, 860, 16)
        left = [(960 - split * (230 * (1 - (y - 296) / 600) + 40) + rng.normal(0, 22) * split, y) for y in ys]
        right = [(960 + split * (230 * (1 - (y - 296) / 600) + 40) + rng.normal(0, 22) * split, y) for y in ys]
        cr.move_to(*left[0])
        for pt in left[1:]:
            cr.line_to(*pt)
        for pt in reversed(right):
            cr.line_to(*pt)
        cr.close_path()
        path = cr.copy_path()
        cr.set_source(_vg(290, 880, hexc("#0a0604"), hexc("#000000")))
        cr.fill()
        cr.append_path(path)
        _src(cr, hexc("#ff7a1f"), 0.8 * split)
        cr.set_line_width(14)
        cr.stroke()
        cr.append_path(path)
        _src(cr, INK)
        cr.set_line_width(6)
        cr.stroke()
        glow(cr, 960, 880, 420 * split, hexc("#ff7a1f"), 0.5 * split)
        # side cracks running out through the soil
        for k, (ex, ey) in enumerate(((420, 460), (1500, 520), (560, 760), (1380, 780), (300, 360), (1640, 380))):
            q = clamp((since - 0.05 * k) / 0.4)
            if q <= 0:
                continue
            x0 = 960 + (-1 if ex < 960 else 1) * 150
            cr.move_to(x0, 330 + k * 40)
            mx_, my_ = (x0 + ex) / 2, (330 + k * 40 + ey) / 2 + 30
            cr.line_to(x0 + (mx_ - x0) * min(1, q * 2), 330 + k * 40 + (my_ - 330 - k * 40) * min(1, q * 2))
            if q > 0.5:
                cr.line_to(mx_ + (ex - mx_) * (q - 0.5) * 2, my_ + (ey - my_) * (q - 0.5) * 2)
            _src(cr, INK, 0.9 * split)
            cr.set_line_width(7)
            cr.stroke()
    # the children: pressed down, then falling into the chasm
    for i, x in enumerate((680, 790, 900, 1020, 1130, 1240)):
        if T < hit:
            y, xx, rot = 280 + 20 * down, x, 0
        else:
            f = clamp(fall * (1.15 - i * 0.04))
            xx = x + (960 - x) * 0.55 * f
            y = 280 + 600 * f
            rot = (i - 2.5) * 0.4 * f
        if y < 870:
            cr.save()
            cr.translate(xx, y)
            cr.rotate(rot)
            little_titan(cr, 0, 0, 0.26 * (1 - 0.3 * fall), T, i)
            cr.restore()
    # rock chunks + dust blown out of the ground
    if since > 0:
        rng = np.random.default_rng(5)
        for k in range(22):
            ang = -math.pi * (0.1 + 0.8 * rng.random())
            v = 500 + 900 * rng.random()
            tt = min(since, 1.6)
            px = 960 + math.cos(ang) * v * tt
            py = 300 + math.sin(ang) * v * tt + 1400 * tt * tt
            if py < H + 60:
                cr.save()
                cr.translate(px, py)
                cr.rotate(tt * (4 + 6 * rng.random()))
                r = 10 + 22 * rng.random()
                _smooth(cr, [(-r, -r * 0.6), (r * 0.3, -r), (r, -r * 0.1), (r * 0.5, r * 0.8), (-r * 0.7, r * 0.6)],
                        k=0.3)
                _fs(cr, hexc("#7a4f2c") if k % 3 else hexc("#3f8f4a"), 4)
                cr.restore()
        for k in range(8):
            q = clamp(since / 1.4)
            _cloud(cr, 960 + (k - 3.5) * 120 * (0.4 + q), 300 - 60 * q - (k % 3) * 20, 70 + 120 * q, 40 + 50 * q,
                   n=9, bump=0.2)
            _src(cr, (0.55, 0.45, 0.35, 0.55 * (1 - q)))
            cr.fill()
    # the Sky's hand: drifts in, winds up, slams, presses, then lifts and dissolves
    hs = 1.15
    if T < hit - 0.35:                                   # drift in from the sky
        k = ease_out(clamp((T - (hit - 1.05)) / 0.7))
        hy, spread, a = -520 + 430 * k, 0.2, k
    elif T < hit:                                        # wind-up then slam
        u = (T - (hit - 0.35)) / 0.35
        if u < 0.45:
            hy, spread = -90 - 80 * ease_out(u / 0.45), 0.2 - 0.4 * (u / 0.45)
        else:
            v = ease_in((u - 0.45) / 0.55)
            hy, spread = -170 + 230 * v, -0.2 + 1.2 * v
        a = 1.0
    else:                                                # press, then lift away
        press = ease_out(clamp(since / 0.45))
        lift = ease_in(clamp((since - 0.9) / 0.9))
        hy, spread = 60 + 80 * press - 700 * lift, 1.0 - 0.5 * lift
        a = 1 - clamp((since - 1.3) / 0.5)
    squash = math.exp(-since * 9) if since > 0 else 0.0
    if hit - 0.16 < T < hit:                             # speed lines during the slam
        for k in range(7):
            lx = 960 + (k - 3) * 48
            cr.move_to(lx, hy - 520)
            cr.line_to(lx, hy - 140 - 40 * (k % 2))
            _src(cr, (0.8, 0.92, 1.0, 0.55))
            cr.set_line_width(6)
            cr.stroke()
    if a > 0:
        glow(cr, 960, hy + 200 * hs, 320, hexc("#7ad0ff"), 0.45 * a)
        star_hand(cr, 960, hy, hs, spread=spread, sq=(1 + 0.14 * squash, 1 - 0.12 * squash), a=a, t=T)
    if since > 1.0:                                      # it breaks up into stars as it leaves
        q = clamp((since - 1.0) / 0.9)
        rng = np.random.default_rng(3)
        for k in range(26):
            px = 960 + rng.uniform(-200, 200) * (1 + q)
            py = hy + rng.uniform(0, 320) - 200 * q * rng.random()
            _sparkle(cr, px, py, 8 + 8 * rng.random(), (0.8, 0.92, 1.0, (1 - q) * 0.9))
    cr.restore()
    if since > 0:
        flash(cr, 0.55 * clamp(1 - since / 0.2))
    vignette(cr, hexc("#000000"), 0.5)


def shot_gaia(cr, t, T):             # a4: their mother, Gaia. And it hurt her.
    paint_set(cr, "hill", set_dusk_hill)
    cr.save()
    cam(cr, 1.0 + 0.12 * ease_io(t / 4), 960, 560)
    hurt = clamp((T - _word_t("a4", 6)) / 0.6)
    # cracks glowing in the hill
    for k, pts in enumerate(([(420, 690), (520, 760), (480, 860), (560, 960)],
                             [(1380, 680), (1300, 780), (1360, 880), (1290, 1000)],
                             [(960, 640), (1000, 700), (940, 760)])):
        _smooth(cr, pts, close=False)
        _src(cr, hexc("#ff5a1f"), 0.7 * hurt)
        cr.set_line_width(14)
        cr.stroke_preserve()
        _src(cr, hexc("#ffd36b"), hurt)
        cr.set_line_width(5)
        cr.stroke()
    expr = "kind" if hurt < 0.3 else "sad"
    hx = 960
    Chibi(CAST["gaia"]).draw(cr, SHEET_POSES["gaia"].but(x=hx, y=930, s=1.55, expr=expr, head_tilt=-6 * hurt,
                                                        arm_l=(12, 25), arm_r=(12, 25),
                                                        bob=4 * math.sin(T * 2)))
    _, _, head_y = Chibi(CAST["gaia"])._geo(Pose())
    ty = 930 + head_y * 1.55 + 40 + 120 * ((T * 0.7) % 1)
    tear(cr, hx - 52, ty, hurt * (1 - (T * 0.7) % 1))
    cr.restore()


def shot_forge(cr, t, T):            # b1: a sickle of grey stone; "who will stop him?"
    ask = _word_t("b1", 10)          # "...asked her sons"
    if T < ask:
        paint_set(cr, "forge", set_forge)
        cr.save()
        cam(cr, 1.08 + 0.3 * ease_io(clamp(t / 1.2)), 1020, 640)     # close in on the anvil
        period = 0.55
        ph = (t % period) / period
        hit = ph < 0.18
        a1 = 150 - 95 * ease_in(clamp(ph / 0.18)) if hit else 55 + 95 * ease_out(clamp((ph - 0.18) / 0.82))
        anvil(cr, 1160, 900, 1.1)
        # each blow (at ph = 0.18 of a period) knocks the boulder closer to a sickle
        n_hits = max(1, int((ask - SHOTS[4][1] - 0.1) / period))
        blows = clamp((t - 0.18 * period) / period + 1, 0, n_hits)
        k = clamp(math.floor(blows) / n_hits + 0.25 * ease_out(clamp((blows % 1) * 4)) / n_hits)
        heat = (1 - ph) ** 2 if ph >= 0.18 else 0.0
        done = clamp((t - (n_hits - 1 + 0.18) * period) / 0.4)
        stone_to_sickle(cr, 1180, 690, 0.75, k, 0.8 * heat, flash=(1 - done) * (done > 0))
        if ph >= 0.18:
            stone_chips(cr, 1160, 660, (ph - 0.18) * period * 1.6, int(t / period), a=1 - k * 0.5)
        Chibi(CAST["gaia"]).draw(cr, Pose(x=820, y=930, s=1.5, expr="determined", arm_r=(a1, -20), arm_l=(30, 40),
                                          hold_r=prop_hammer(100), lean=4))
        sparks(cr, 1150, 690, ph, 1 - ph if ph < 0.6 else 0)
        cr.restore()
    else:
        paint_set(cr, "plain", set_dusk_plain)
        line_up(cr, T, step_back=0.0)
        Chibi(CAST["gaia"]).draw(cr, Pose(x=300, y=980, s=1.35, expr="determined", arm_r=(120, -30),
                                          arm_l=(20, 20), hold_r=prop_sickle(140), turn=0.2))


TITANS = ["kronos_old", "hades", "prometheus", "poseidon", "kronos_young", "hermes"]
TITAN_X = [720, 920, 1120, 1320, 1520, 1720]


def line_up(cr, T, step_back=0.0, kronos_lit=0.0, kronos_step=0.0):
    """Six sons as dark silhouettes against the dusk; the youngest (index 4) is Kronos."""
    for i, key in enumerate(TITANS):
        if i == 4:
            continue
        back = step_back * (0.5 + 0.5 * ((i * 0.37) % 1))
        s = 1.05 * (1 - 0.25 * back)
        y = 880 - 60 * back
        sp = CAST[key]
        pose = Pose(x=TITAN_X[i], y=y, s=s, arm_l=(10, 5), arm_r=(10, 5), expr="neutral",
                    head_tilt=10 * back * (1 if i % 2 else -1))
        silhouette(cr, lambda c, sp=sp, pose=pose: Chibi(sp.but(crown="none")).draw(c, pose), a=0.92 - 0.25 * back)
        for ex in (-22, 22):
            glow(cr, TITAN_X[i] + ex * s, y + Chibi(sp)._geo(Pose())[2] * s, 14, hexc("#ffd36b"), 0.7 * (1 - back))
    x = TITAN_X[4] - 380 * ease_io(kronos_step)
    y = 880 + 120 * ease_io(kronos_step)
    s = 1.05 + 0.4 * ease_io(kronos_step)
    pose = SHEET_POSES["kronos_young"].but(x=x, y=y, s=s, hold_r=None, arm_r=(20, 10), arm_l=(10, 5),
                                           stride=math.sin(kronos_step * math.pi * 3) * (0 < kronos_step < 1))
    if kronos_lit < 1:
        silhouette(cr, lambda c: Chibi(CAST["kronos_young"]).draw(c, pose), a=0.92 * (1 - kronos_lit))
    if kronos_lit > 0:
        glow(cr, x, y - 200 * s, 360 * s, hexc("#ffb347"), 0.45 * kronos_lit)
        Chibi(CAST["kronos_young"]).draw(cr, pose.but(alpha=kronos_lit, expr="determined"))


def shot_brothers(cr, t, T):         # b2: five said nothing; the youngest said yes
    paint_set(cr, "plain", set_dusk_plain)
    yes = _word_t("b2", 9)
    back = ease_io(clamp((T - V("b2") - 0.3) / 1.4))
    step = clamp((T - yes + 0.2) / 1.3)
    lit = clamp((T - yes) / 0.6)
    cr.save()
    cam(cr, 1.0 + 0.15 * ease_io(clamp((T - yes) / 3)), 1100, 560)
    line_up(cr, T, step_back=back, kronos_lit=lit, kronos_step=step)
    cr.restore()


def shot_ambush(cr, t, T):           # c1: hid in the dark; the Sky came down; he swung
    paint_set(cr, "ambush", set_ambush)
    down = ease_in(clamp((T - _word_t("c1", 7)) / (SWING - _word_t("c1", 7))))
    after = T - SWING
    sx, sy = shake(T, 18 * clamp(1 - after / 0.7)) if after > 0 else (0, 0)
    cr.save()
    cam(cr, 1.0, 960, 540, sx, sy)
    # the starry Sky lowering: a dark curtain full of stars with the face
    cy = -700 + 820 * down
    cr.save()
    cr.rectangle(0, cy - 900, W, 900 + 260)
    cr.clip()
    cr.set_source_surface(set_sky_tall(), 0, cy - 900)
    cr.paint()
    cr.restore()
    _smooth(cr, [(0, cy + 200), (480, cy + 280), (960, cy + 300), (1440, cy + 280), (W, cy + 200)], close=False)
    _src(cr, hexc("#7ad0ff"), 0.5)
    cr.set_line_width(8)
    cr.stroke()
    ouranos_angry(cr, W / 2, cy, 0.9, T, 0.0)
    # Kronos crouched behind the boulder, then rising with the swing
    rise = ease_out(clamp((after + 0.25) / 0.3))
    sw = clamp((after + 0.1) / 0.25)
    arm = (40 + 130 * rise - 150 * ease_in(sw) * (after > -0.1), 60 - 70 * rise)
    Chibi(CAST["kronos_young"]).draw(cr, SHEET_POSES["kronos_young"].but(
        x=1100 + 120 * rise, y=990 - 60 * rise, s=1.35, lean=-14 * (1 - rise) + 10 * sw, legs=18 - 10 * rise,
        bob=24 * (1 - rise), arm_r=arm, hold_r=prop_sickle(170), expr="furious" if rise > 0.5 else "determined",
        look=(0, -0.6)))
    boulder(cr, 920, 1000, 1.1 - 0.2 * rise)
    # slash arc
    if 0 <= after < 0.4:
        a = 1 - after / 0.4
        cr.arc(1220, 480, 420, math.pi * 1.05, math.pi * 1.05 + math.pi * 0.9 * clamp(after / 0.12))
        _src(cr, (1, 1, 1, a))
        cr.set_line_width(26 * a + 4)
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.stroke()
    cr.restore()
    if after > 0:
        flash(cr, 0.9 * clamp(1 - after / 0.3))


def shot_fled(cr, t, T):             # c2: the Sky fled forever; Kronos took the throne
    up = ease_in(clamp(t / 1.6))
    cr.set_source_surface(set_sky_tall(), 0, -H + H * 0.0 - 900 * up + H)
    cr.paint()
    cr.set_source_surface(cached("ambush", set_ambush), 0, 0)
    cr.paint_with_alpha(0.0)
    sky_face(cr, W / 2, 300 - 700 * up, 1 - up, T)
    _smooth(cr, [(-50, H + 50), (-50, 860), (600, 820), (1300, 850), (W + 50, 820), (W + 50, H + 50)], k=0.4)
    _fs(cr, _vg(800, H, hexc("#1d2a3a"), hexc("#080a14")), 7)
    throne = _word_t("c2", 5)
    land = clamp((T - throne) / 0.7)
    landed = land >= 1
    sp = CAST["kronos_young"].but(crown=CAST["kronos"].crown) if landed else CAST["kronos_young"]
    fig = Chibi(sp)
    pose = SHEET_POSES["kronos_young"].but(x=960, y=1000, s=1.5, expr="smug" if landed else "determined",
                                           arm_r=(160, -10), hold_r=prop_sickle(170), look=(0, -0.5))
    fig.draw(cr, pose)
    _, _, head_y = fig._geo(pose)
    if T >= throne and not landed:
        crown(cr, 960, 1000 + head_y * 1.5 - 90 - 700 * (1 - ease_in(land)), 0.75, rot=0.6 * (1 - land))
    if landed:
        glow(cr, 960, 1000 + head_y * 1.5 - 90, 240, hexc("#ffb347"), 0.6 * clamp(1 - (T - throne - 0.7) / 0.8))


def shot_curse(cr, t, T):            # c3: Ouranos rises away shouting a curse
    paint_set(cr, "ambush", set_ambush)
    shout = _word_t("c3", 9)
    cr.save()
    cam(cr, 1.0 + 0.2 * ease_io(clamp((T - shout) / 3)), 960, 420)
    face_y = 260 - 60 * clamp(t / 4)
    ouranos_angry(cr, W / 2, face_y, 0.9 - 0.3 * clamp((T - shout - 3) / 1.5), T, clamp((T - shout) / 0.4))
    # shout rings travel down
    for k in range(4):
        tt = (T - shout - k * 0.35)
        if 0 < tt < 1.4:
            cr.arc(W / 2, face_y + 140, 120 + 520 * tt, math.pi * 0.15, math.pi * 0.85)
            _src(cr, hexc("#ff9a9a"), 0.6 * (1 - tt / 1.4))
            cr.set_line_width(10)
            cr.stroke()
    sp = CAST["kronos_young"].but(crown=CAST["kronos"].crown)
    expr = "smug" if T < shout + 0.6 else "shocked"
    Chibi(sp).draw(cr, SHEET_POSES["kronos_young"].but(x=960, y=1040, s=1.3, expr=expr, arm_r=(20, 10),
                                                      hold_r=prop_sickle(150), look=(0, -0.7)))
    whisper(cr, 1380, 620, T, clamp((T - _word_t("c3", 11)) / 0.8), r=120)
    cr.restore()
    vignette(cr, hexc("#2a0a40"), 0.6 * clamp((T - shout) / 1.0))


def shot_throne(cr, t, T):           # d1: made sure he'd never have a son
    paint_set(cr, "throne", lambda c: set_palace(c, throne=True))
    cr.save()
    cam(cr, 1.05 + 0.1 * ease_io(t / 3), 960, 560)
    Chibi(CAST["kronos"]).draw(cr, SHEET_POSES["kronos"].but(x=960, y=1010, s=1.65, expr="smug", hold_r=None,
                                                            arm_l=(60, 40), arm_r=(60, 40)))
    cr.restore()


def shot_first(cr, t, T):            # d2: Rhea gives birth; he takes the baby and swallows it
    paint_set(cr, "throne", lambda c: set_palace(c, throne=True))
    kx, ky, ks = 1180, 1010, 1.6
    mx, my = kronos_mouth(kx, ky, ks)
    take = _word_t("d2", 8)
    fly = clamp((T - take) / max(0.5, FIRST_GULP - take))
    bob = -16 * math.sin(clamp((T - FIRST_GULP) / 0.35) * math.pi) if T > FIRST_GULP else 0
    Chibi(CAST["kronos"]).draw(cr, SHEET_POSES["kronos"].but(x=kx, y=ky + bob, s=ks, hold_r=None,
                                                            expr="furious" if fly > 0 else "smug",
                                                            arm_l=(20, 15), arm_r=(20, 15)))
    rhea = CAST["rhea"]
    holding = fly <= 0
    Chibi(rhea).draw(cr, Pose(x=520, y=1000, s=1.4, expr="kind" if T < take - 0.8 else "scared",
                              arm_l=(25, -110), arm_r=(25, -110) if holding else (70, -20), look=(0.6, 0.2)))
    hip_y, sh_y, _ = Chibi(rhea)._geo(Pose())
    by0 = 1000 + (sh_y * 0.7 + hip_y * 0.3) * 1.4 + 70
    if holding:
        draw_baby(cr, 520, by0, 0.5, expr="happy" if T < take - 0.8 else "scared", spark=False,
                  hair=hexc(BABY_HAIR[0]))
    elif fly < 1:
        p = ease_io(fly)
        x0, y0 = 520, by0 - 80
        x = (1 - p) ** 2 * x0 + 2 * (1 - p) * p * 860 + p * p * mx
        y = (1 - p) ** 2 * y0 + 2 * (1 - p) * p * 180 + p * p * my
        cr.save()
        cr.translate(x, y)
        cr.rotate(p * 5)
        draw_baby(cr, 0, 80 * (0.5 * (1 - p) + 0.12) / 0.5, 0.5 * (1 - p) + 0.12, expr="scared", spark=False,
                  hair=hexc(BABY_HAIR[0]))
        cr.restore()


def shot_five(cr, t, T):             # d3: Hestia. Demeter. Hera. Hades. Poseidon.
    paint_set(cr, "throne", lambda c: set_palace(c, throne=True))
    kx, ky, ks = 1060, 1010, 1.75
    mx, my = kronos_mouth(kx, ky, ks)
    cr.save()
    cam(cr, 1.0 + 0.14 * ease_io(t / 4), 1000, 560)
    bob = 0
    for g in GULPS5:
        if 0 <= T - g < 0.35:
            bob = -18 * math.sin((T - g) / 0.35 * math.pi)
    expr = "furious" if any(-0.5 < T - g < 0.15 for g in GULPS5) else "smug"
    Chibi(CAST["kronos"]).draw(cr, SHEET_POSES["kronos"].but(x=kx, y=ky + bob, s=ks, expr=expr, arm_r=(20, 15),
                                                            arm_l=(60, 40), hold_r=None))
    # babies 2..5 fly in; the first one (Hestia) was already swallowed on screen, so she is a ghost portrait
    hair_by_name = {"HESTIA": BABY_HAIR[0], "DEMETER": BABY_HAIR[1], "HERA": BABY_HAIR[2], "HADES": BABY_HAIR[4],
                    "POSEIDON": BABY_HAIR[3]}
    for i, g in enumerate(GULPS5):
        fl = 0.6
        p = (T - (g - fl)) / fl
        if p < 0 or p > 1:
            continue
        p = ease_io(p)
        x0, y0 = 80 + i * 40, 900 - i * 40
        x = (1 - p) ** 2 * x0 + 2 * (1 - p) * p * 380 + p * p * mx
        y = (1 - p) ** 2 * y0 + 2 * (1 - p) * p * 80 + p * p * my
        sc = 1.1 * (1 - p) ** 0.7 + 0.15
        cr.save()
        cr.translate(x, y)
        cr.rotate(p * 6 + i)
        draw_baby(cr, 0, 100 * sc * 2, sc, expr="scared", hair=hexc(hair_by_name[NAMES[i]]), spark=False)
        cr.restore()
    cr.restore()


def run_bg(cr, T):
    """Night run: moon, far hills (slow), near rocks and grass (fast)."""
    _grad(cr, "#070418", "#26306a", 0, H)
    cr.paint()
    rng = np.random.default_rng(21)
    for _ in range(140):
        cr.arc(rng.random() * W, rng.random() * H * 0.6, 1 + rng.random() ** 3 * 2.5, 0, 2 * math.pi)
        _src(cr, (1, 1, 1, 0.3 + 0.5 * rng.random()))
        cr.fill()
    glow(cr, 1500, 220, 260, hexc("#cfe2ff"), 0.5)
    cr.arc(1500, 220, 70, 0, 2 * math.pi)
    _src(cr, hexc("#f4f7ff"))
    cr.fill()
    for speed, base, amp, col, k in ((60, 760, 90, "#1b2148", 0.004), (220, 880, 50, "#11162e", 0.008)):
        off = (T * speed) % (2 * math.pi / k)
        cr.move_to(-10, H)
        for x in range(-10, W + 40, 30):
            cr.line_to(x, base - amp * (0.5 + 0.5 * math.sin((x + off) * k)) - amp * 0.3 * math.sin((x + off) * k * 2.3))
        cr.line_to(W + 40, H)
        cr.close_path()
        _src(cr, hexc(col))
        cr.fill()
    # near ground + rocks rushing past
    cr.rectangle(0, 960, W, 120)
    _src(cr, hexc("#0a0d1e"))
    cr.fill()
    E.twinkle(cr, T, n=16, box=(0, 0, W, H * 0.5), seed=4)
    for j in range(6):
        x = W + 200 - ((T * 900 + j * 420) % (W + 400))
        _ell(cr, x, 975, 60 + 20 * (j % 3), 34)
        _fs(cr, hexc("#1d2440"), 6)


def shot_run(cr, t, T):              # e1: you're born; Rhea runs into the night
    born = t < (V("e1", 0) + 1.3 - SHOTS[12][1])
    if born:
        paint_set(cr, "night_room", lambda c: _night_room(c))
        cr.save()
        cam(cr, 1.15, 960, 640)
        glow(cr, 960, 760, 320, hexc("#ffe9b0"), 0.5)
        draw_baby(cr, 960, 860, 1.0, expr="happy", spark=True)
        cr.restore()
        return
    run_bg(cr, T)
    ph = T * 7
    rhea = CAST["rhea"]
    pose = Pose(x=880, y=980 - 14 * abs(math.sin(ph)), s=1.35, expr="scared", lean=10, stride=math.sin(ph),
                arm_l=(25, -110), arm_r=(25, -110), look=(-0.6, 0), head_tilt=-4)
    fig = Chibi(rhea)
    fig.draw(cr, pose)
    hip_y, sh_y, _ = fig._geo(pose)
    cr.save()
    cr.translate(880, pose.y)
    cr.rotate(math.radians(10))
    draw_baby(cr, 0, (sh_y * 0.7 + hip_y * 0.3) * 1.35 + 70, 0.5, expr="neutral", spark=True)
    cr.restore()
    # dust puffs
    for j in range(5):
        tt = (T * 1.6 + j / 5) % 1
        _cloud(cr, 820 - 380 * tt, 990 - 30 * tt, 30 + 40 * tt, 16 + 18 * tt, n=7, bump=0.2)
        _src(cr, (0.6, 0.65, 0.85, 0.35 * (1 - tt)))
        cr.fill()


def _night_room(cr):
    from episodes.zeus.hook import set_night
    set_night(cr)


def shot_swap(cr, t, T):             # e2: he holds out his hand; she gives him a stone in a blanket
    paint_set(cr, "throne", lambda c: set_palace(c, throne=True))
    cr.save()
    cam(cr, 1.05 + 0.08 * ease_io(t / 5), 960, 600)
    give = _word_t("e2", 8)
    reach = ease_io(clamp((T - V("e2") - 0.2) / 0.8))
    kx, ky, ks = 1380, 1010, 1.6
    kpose = SHEET_POSES["kronos"].but(x=kx, y=ky, s=ks, expr="smug", hold_r=None, arm_r=(20, 15),
                                      arm_l=(20 + 70 * reach, 15 - 25 * reach), look=(-0.5, 0))
    J = Chibi(CAST["kronos"]).draw(cr, kpose)
    hx, hy = J["hand_l"]
    hand_x, hand_y = kx + hx * ks, ky + hy * ks
    rhea = CAST["rhea"]
    p = ease_io(clamp((T - give) / 1.0))
    fig = Chibi(rhea)
    rx = 640 + 180 * p
    pose = Pose(x=rx, y=1000, s=1.45, expr="determined", arm_l=(25, -110) if p < 0.3 else (60, -30),
                arm_r=(25, -110) if p < 0.3 else (75, -20), look=(0.8, 0.1), lean=6 * p,
                stride=math.sin(p * math.pi * 2) * (0 < p < 1) * 0.6)
    fig.draw(cr, pose)
    hip_y, sh_y, _ = fig._geo(pose)
    bx0, by0 = rx, 1000 + (sh_y * 0.75 + hip_y * 0.25) * 1.45
    q = ease_io(clamp((p - 0.4) / 0.6))
    bx, by = bx0 + (hand_x - 20 - bx0) * q, by0 + (hand_y - 60 - by0) * q
    stone_bundle(cr, bx, by, 0.75, 1.0)
    # a wink of the stone under the blanket, for us only
    if p > 0.95:
        _sparkle(cr, bx - 30, by - 70, 22, (1, 1, 1, 0.9))
    cr.restore()


def shot_gulp(cr, t, T):             # e3: he swallows it without even looking
    paint_set(cr, "throne", lambda c: set_palace(c, throne=True))
    kx, ky, ks = 960, 1060, 1.9
    mx, my = kronos_mouth(kx, ky, ks)
    cr.save()
    cam(cr, 1.25, 960, 460)
    fly = clamp((T - (STONE_GULP - 0.5)) / 0.5)
    bob = -20 * math.sin(clamp((T - STONE_GULP) / 0.35) * math.pi) if T > STONE_GULP else 0
    Chibi(CAST["kronos"]).draw(cr, SHEET_POSES["kronos"].but(x=kx, y=ky + bob, s=ks, hold_r=None, blink=1.0,
                                                            expr="smug", arm_l=(60, 40), arm_r=(20, 15),
                                                            head_tilt=-8, look=(0.8, -0.6)))
    if fly < 1:
        p = ease_in(fly)
        stone_bundle(cr, 1500 + (mx - 1500) * p, 620 + (my - 620) * p - 160 * math.sin(p * math.pi),
                     0.6 * (1 - 0.7 * p), 1.0)
    cr.restore()


def shot_easy(cr, t, T):             # e4: was it really that easy? For now, yes.
    paint_set(cr, "throne", lambda c: set_palace(c, throne=True))
    yes = _word_t("e4", 6)
    cr.save()
    z = 1.0 + 0.6 * ease_io(clamp((T - V("e4")) / 3.0))
    cam(cr, z, 960, 760)
    pat = math.sin(T * 6) * 8
    Chibi(CAST["kronos"]).draw(cr, SHEET_POSES["kronos"].but(x=960, y=1010, s=1.65, hold_r=None, expr="smug",
                                                            arm_l=(40 + pat, -60), arm_r=(40 - pat, -60)))
    # the stone, inside him, glows faintly
    glow(cr, 960, 790, 120, hexc("#9aa0a8"), 0.5 * clamp((T - V("e4") - 0.6) / 1.0))
    cr.restore()
    dark = clamp((T - yes - 0.6) / 1.4)
    if dark > 0:
        cr.set_source_rgba(0, 0, 0, 0.85 * dark)
        cr.paint()


SHOT_FN = {"cosmos": shot_cosmos, "lovers": shot_lovers, "buried": shot_buried, "gaia": shot_gaia,
           "forge": shot_forge, "brothers": shot_brothers, "ambush": shot_ambush, "fled": shot_fled,
           "curse": shot_curse, "throne": shot_throne, "first": shot_first, "five": shot_five, "run": shot_run,
           "swap": shot_swap, "gulp": shot_gulp, "easy": shot_easy}


# ====================================================================== HUD
def _sickle_icon(cr, x, y, size):
    cr.save()
    cr.translate(x + size * 0.12, y + size * 0.1)
    s = size / 300
    cr.scale(s, s)
    cr.rotate(-0.5)
    sickle_shape(cr, 0, 0, 1.0, 0.0)
    cr.restore()


def _whisper_icon(cr, x, y, size):
    whisper(cr, x, y, 1.0, 1.0, r=size * 0.4)


def _belly_icon(i):
    def f(cr, x, y, size):
        if i < 5:
            draw_baby(cr, x, y + size * 0.95, size / 210, expr="scared", spark=False, hair=hexc(BABY_HAIR[i]))
        else:
            stone_icon(cr, x, y, size)
    return f


def hud_layer(cr, T):
    hud.level_card(cr, T, 1, "THE STONE IN THE BLANKET", total=9)
    hud.stage_tag(cr, T - (V("a1") + 0.3), "THE BEGINNING OF TIME", dur=4.0, tag="STAGE")
    hud.player_card(cr, T - (_word_t("a1", 7) - 0.1), "OURANOS", "THE SKY • GRANDFATHER", lvl=None,
                    portrait=_sky_icon,
                    dur=3.2, player="BOSS", accent=hud.CYAN)
    hud.player_card(cr, T - (_word_t("a4", 4) - 0.1), "GAIA", "THE EARTH • GRANDMOTHER",
                    portrait=chibi_portrait("gaia", "sad"), dur=3.0, player="NPC", accent=hud.GREEN)
    hud.item_get(cr, T - (_word_t("b1", 6)), "SICKLE", icon=_sickle_icon, x=1500, y=380, dur=1.9)
    hud.player_card(cr, T - (_word_t("b2", 12) - 0.1), "KRONOS", "YOUR FATHER", lvl=12,
                    portrait=chibi_portrait("kronos_young", "determined"), dur=3.4, player="PLAYER 2",
                    accent=hud.ORANGE)
    hud.score_pop(cr, T - (_word_t("c2", 6)), "NEW KING", 960, 300, col=hud.GOLD, px=9)
    hud.item_get(cr, T - (_word_t("c3", 11) + 0.4), "THE CURSE", icon=_whisper_icon, x=1450, y=330,
                 dur=2.8, label="CURSED!", accent=hud.MAGENTA)
    hud.stage_tag(cr, T - (V("d1") + 0.2), "TITAN PALACE", dur=3.0)
    # stomach counter, from the first baby to the stone
    t0 = V("d2")
    keys = [(0, 0), (FIRST_GULP - t0, 1)] + [(g - t0, i + 2) for i, g in enumerate(GULPS5[1:])]
    keys.append((STONE_GULP - t0, 6))
    hud.counter(cr, T - t0, keys, 6, label="SWALLOWED", dur=V("e4", 1) - t0)
    for i, g in enumerate(GULPS5):
        hud.score_pop(cr, T - g + 0.1, NAMES[i], 300 + i * 150 + (i % 2) * 60, 470 - (i % 2) * 110, col=hud.WHITE, px=7)
    hud.score_pop(cr, T - FIRST_GULP, "NOM", 1180, 300, col=hud.RED, px=8)
    hud.stage_tag(cr, T - (V("e1") + 1.2), "INTO THE NIGHT", dur=2.6, tag="ESCAPE", accent=hud.MAGENTA)
    hud.item_get(cr, T - (_word_t("e2", 12)), "STONE", icon=stone_icon, x=1450, y=330, dur=1.8,
                 label="DECOY!", accent=hud.CYAN)
    hud.score_pop(cr, T - STONE_GULP, "+1 ...STONE?", 960, 280, col=hud.GOLD, px=8)
    yes = _word_t("e4", 6)
    if T > V("e4") + 0.3:
        a = clamp((T - V("e4") - 0.3) / 0.4) * (1 - clamp((T - END + 0.6) / 0.5))
        pulse = 1 + 0.08 * math.sin(T * 5)
        cr.save()
        cr.translate(W / 2, 520)
        cr.scale(pulse, pulse)
        cr.push_group()
        hud.panel(cr, -55, -55, 110, 110, border=hud.MAGENTA, step=6)
        hud.pixel_text(cr, "?", 0, -34, 10, hud.GOLD, align="center")
        cr.pop_group_to_source()
        cr.paint_with_alpha(a)
        cr.restore()
    if T > yes + 0.9:
        a = clamp((T - yes - 0.9) / 0.3)
        hud.pixel_text(cr, "LEVEL 1 CLEAR", W / 2, 700, 9, (hud.GOLD, hud.ORANGE), align="center", alpha=a,
                       reveal=clamp((T - yes - 0.9) / 0.8))
        hud.pixel_text(cr, "FOR NOW...", W / 2, 820, 6, hud.CYAN, align="center", alpha=clamp((T - yes - 1.6) / 0.3))


def _sky_icon(cr, x, y, size):
    _grad(cr, "#070418", "#2a1d5c", y - size / 2, y + size / 2)
    cr.paint()
    cr.save()
    cr.translate(x, y + size * 0.05)
    cr.scale(size / 900, size / 900)
    sky_face(cr, 0, 0, 1.0, 0.5)
    cr.restore()


# ====================================================================== frame
def shot_at(T):
    cur = SHOTS[0]
    for sh in SHOTS:
        if T >= sh[1]:
            cur = sh
    return cur


def subtitle(cr, T):
    """Draft-only: the narration as text, since the voice isn't recorded yet."""
    for k, txt in LINES:
        if V(k) - 0.1 <= T <= V(k, 1) + 0.25:
            cr.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            cr.set_font_size(34)
            words, rows, row = txt.split(), [], ""
            for w in words:
                if cr.text_extents(row + " " + w).width > 1500 and row:
                    rows.append(row)
                    row = w
                else:
                    row = (row + " " + w).strip()
            rows.append(row)
            for i, r in enumerate(rows):
                ext = cr.text_extents(r)
                y = H - 70 - (len(rows) - 1 - i) * 46
                cr.rectangle(W / 2 - ext.width / 2 - 14, y - 36, ext.width + 28, 46)
                cr.set_source_rgba(0, 0, 0, 0.6)
                cr.fill()
                cr.move_to(W / 2 - ext.width / 2, y)
                cr.set_source_rgb(1, 1, 1)
                cr.show_text(r)


def frame(cr, T, subs=True):
    set_clock(T)
    name, t0 = shot_at(T)
    cr.set_source_rgb(0, 0, 0)
    cr.paint()
    LAST_SET[0] = None
    SHOT_FN[name](cr, T - t0, T)
    ambience_front(cr, T)
    for nm, ts in SHOTS[1:]:
        if 0 <= T - ts < 0.12 and nm not in ("fled",):
            flash(cr, 0.2 * (1 - (T - ts) / 0.12))
    if T < 0.5:
        flash(cr, 1 - T / 0.5, (0, 0, 0))
    hud_layer(cr, T)
    if subs and VOICE is None:
        subtitle(cr, T)


# ====================================================================== audio
def build_audio():
    """Music bed + sound design. With VOICE set, the bed ducks under the narration as in the hook."""
    import soundfile as sf
    from cinecode import sfxlib
    SR = A.SR
    n = int((END + K.OVER) * SR)
    vox = np.zeros(n)
    if VOICE:
        vox = K.voice_track(VOICE, PIECES, LEAD, n, SR)
    else:
        # stand-in for ducking: treat the estimated line spans as speech
        for k, _ in LINES:
            a, b = int(V(k) * SR), int(V(k, 1) * SR)
            vox[a:b] = _db(-18)
    sfx = np.zeros(n)

    def lib(name, t, pk, mx=None, rate=1.0):
        x = A.resample(sfxlib.load(name), sfxlib.SR, SR)
        if rate != 1.0:
            x = np.interp(np.arange(0, len(x) - 1, rate), np.arange(len(x)), x)
        if mx:
            k = min(len(x), int(mx * SR))
            x = x[:k] * np.concatenate([np.ones(max(0, k - int(0.3 * SR))), np.linspace(1, 0, min(k, int(0.3 * SR)))])
        A.add(sfx, x / (np.abs(x).max() + 1e-9) * _db(pk), t)

    def retro(name, t, pk):
        x = A.lp(_load(f"{SFX_DIR}/{name}.wav", SR), 5500)
        A.add(sfx, x / (np.abs(x).max() + 1e-9) * _db(pk), t)

    lib("magic_spell", V("a1") + 1.1, -27)
    lib("monster_roar_low", _word_t("a2", 9), -24, 2.0, rate=0.85)
    lib("whoosh_cinematic", BURY_HIT - 0.45, -26, 0.6)
    lib("heavy_impact", BURY_HIT - 0.02, -18)
    lib("rock_break_small", BURY_HIT + 0.08, -22)
    lib("rock_break_small", BURY_HIT + 2.2, -26)
    lib("rock_break_small", _word_t("a4", 6), -22)
    # Gaia's hammer: one hit per swing while the forge is on screen
    t, period = SHOTS[4][1], 0.55
    while t + 0.1 < _word_t("b1", 10):
        lib("hammer_anvil", t + 0.1, -25, 0.5)
        t += period
    retro("sfx_coin_double1", _word_t("b1", 6) - 0.05, -25)
    retro("sfx_menu_select1", _word_t("b2", 9), -26)
    retro("sfx_sounds_pause1_in", _word_t("b2", 12) - 0.1, -26)
    lib("whoosh_cinematic", SWING - 0.25, -18)
    lib("cinematic_boom", SWING, -14)
    lib("thunder_clap", SWING + 0.15, -20, 3.0)
    retro("sfx_sounds_powerup3", _word_t("c2", 6) - 0.1, -27)
    lib("monster_roar_low", _word_t("c3", 9), -20, 2.5, rate=0.8)
    lib("magic_spell", _word_t("c3", 11) + 0.2, -24)
    lib("door_open_close", V("d1") + 0.1, -30, 1.5)
    lib("baby_cry", _word_t("d2", 5), -27, 1.4)
    for i, g in enumerate([FIRST_GULP] + GULPS5[1:] + [STONE_GULP]):
        x = _load(f"{SFX_DIR}/user_swallow_{i % 3 + 1}.wav", SR)
        rate = (0.9, 0.84, 0.88, 0.82, 0.86, 0.78)[i]
        x = np.interp(np.arange(0, len(x) - 1, rate), np.arange(len(x)), x)
        x = x / (np.abs(x).max() + 1e-9) * _db(-15)
        on = np.argmax(np.abs(x) > _db(-30))
        A.add(sfx, x[on:], g - 0.05)
    for g in GULPS5[1:]:
        retro("sfx_damage_hit2", g + 0.15, -32)
    lib("baby_cry", V("e1") + 0.1, -26, 1.2)
    lib("whoosh_cinematic", SHOTS[12][1] + 1.3, -24)
    retro("sfx_menu_move1", _word_t("e2", 12), -26)
    retro("sfx_sounds_pause1_out", V("e4") + 0.3, -27)
    retro("sfx_sounds_fanfare1", _word_t("e4", 6) + 0.9, -24)
    # music
    m, msr = sf.read(MUSIC, always_2d=True)
    m = np.stack([A.resample(m[:, c], msr, SR) for c in range(2)], axis=1)
    off = int(45 * SR)                       # pick up later in the piece than the hook did
    m = m[off:off + n]
    if len(m) < n:
        m = np.pad(m, ((0, n - len(m)), (0, 0)))
    m *= _db(-41 + K.MUSIC_TRIM) / (np.sqrt((m[: int(30 * SR)] ** 2).mean()) + 1e-9)
    env = A.envelope_follow(vox, att=0.05, rel=0.6)
    speaking = np.clip(env / (_db(-18) * 0.6), 0, 1)
    tt = np.arange(n) / SR
    t_last = V("cl", 1) + 0.15
    speaking = speaking * np.clip(1 - (tt - V("cl", 1) - 0.05) / 0.3, 0, 1)   # let go after the last word
    gap_db = np.where(tt < t_last, 3, 3 + (K.STING_DB - 3) * np.clip((tt - t_last) / 0.4, 0, 1))
    m *= (10 ** (gap_db / 20) * (1 - speaking) + speaking)[:, None]
    fi = int(0.4 * SR)
    m[:fi] *= np.linspace(0, 1, fi)[:, None]
    e = int(END * SR)                        # the bed rings on past the end: the assembler crossfades it
    k = min(n - e, int(K.OVER * SR))
    m[e:e + k] *= (np.linspace(1, 0, k) ** 1.5)[:, None]
    m[e + k:] = 0
    sfx = sfx * _db(K.SFX_TRIM) * (1 - K.SFX_DUCK * speaking)   # effects step back under the voice (-6 dB)
    mono = (vox if VOICE else 0) + sfx
    out = m + np.asarray(mono)[:, None] if VOICE else m + sfx[:, None]
    from cinecode.ambience import ambience_track            # the scene's room: stereo ambience beds
    from episodes.zeus import amb as AMB
    out += ambience_track(AMB.cues("level1", dict(SHOTS), END), n, SR) * (1 - K.AMB_DUCK * speaking)[:, None]
    pk = np.abs(out).max()
    if pk > _db(-1.5):
        out *= _db(-1.5) / pk
    return out.astype(np.float32)


def render(out, frames=None):
    out = pathlib.Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    if frames is not None:
        paths = []
        for T in frames:
            cr = cairo.Context(surf)
            frame(cr, T)
            hud.crt(surf, T, grain=0.006)
            p = out.parent / f"l1_{T:05.2f}.png"
            surf.write_to_png(str(p))
            paths.append(p)
        return paths
    import soundfile as sf
    wav = out.with_suffix(".wav")
    sf.write(str(wav), build_audio(), A.SR)
    silent = out.with_name(out.stem + "_v.mp4")
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-pix_fmt", "yuv420p",
           str(silent)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(END * FPS)):
        T = i / FPS
        cr = cairo.Context(surf)
        frame(cr, T)
        hud.crt(surf, T, grain=0.006)
        surf.flush()
        K.pixel_wipe(surf, K.wipe_amount(T, END))
        p.stdin.write(bytes(surf.get_data()))
    p.stdin.close()
    p.wait()
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(silent), "-i", str(wav), "-c:v", "copy",
                    "-af", "volume=3dB" if VOICE else "volume=3dB",   # no voice yet: keep the hook's levels
                    "-ar", "48000", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", "-movflags", "+faststart", str(out)], check=True)
    silent.unlink()
    return [out, wav]


if __name__ == "__main__":
    args = sys.argv[1:]
    fr = None
    if "--frames" in args:
        i = args.index("--frames")
        fr = [float(x) for x in args[i + 1].split(",")]
        args = args[:i] + args[i + 2:]
    print(render(args[0] if args else "output/zeus/level1/level1.mp4", fr))
