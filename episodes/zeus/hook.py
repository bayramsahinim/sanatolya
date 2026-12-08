"""HOOK of "Your Life as Zeus": a fully animated ~41 s opening timed to the Charon narration.

    python -m episodes.zeus.hook [out.mp4] [--frames 0,5,12]   (--frames = stills only, for checks)

Scenes follow the narration sentence by sentence (timings measured from the take's pauses):
A crib + PLAYER 1 · B Kronos swallows five · C the giant hand · D the prophecy + cracking crown ·
E LVL 99 lightning · F the whisper returns · G CHOOSE + shadow becomes Kronos · H the stone in the
blanket + ITEM GET · I the starry Sky (Ouranos) · J LEVEL 1 card.
"""
import math
import pathlib
import subprocess
import sys

import cairo
import numpy as np

from cinecode import hud, audio as A, env as E, levelkit as K
from cinecode.chibi import (set_clock, Chibi, Pose, INK, draw_baby, bolt, glow, meander, prop_bolt, prop_sickle,
                            _fs, _smooth, _ell, _limb, _limb2, _cloud, _src)
from cinecode.core import W, H, hexc, shade, mix, clamp, prog, smooth, ease_out, ease_io, back_out, shake
from cinecode.tts import read_wav
from episodes.zeus.cast import CAST, SHEET_POSES

FPS = 30
LEAD = 0.5                      # voice starts this many seconds into the video
VOICE = "assets/audio/tts_zeus/hook_Charon.wav"
LINES = [("l1", "You are Zeus."), ("l2", "Your father has eaten five of his children."), ("brothers", "Your brothers."),
         ("sisters", "Your sisters."), ("whole", "Swallowed whole."), ("l4", "And now, he's reaching for you."),
         ("l5", "Why would a father do that?"), ("l6", "Because of one prophecy."), ("l7", "Your son will take your throne."),
         ("l8a", "One day, you'll throw lightning."), ("l8b", "You'll rule the sky."),
         ("l9", "And a voice will whisper that same prophecy to you."), ("l10", "So what will you do?"),
         ("trust", "Trust them?"), ("swallow", "Or swallow them?"), ("l12", "Will you become your father?"),
         ("l13", "Hold on to your answer."), ("l14", "Tonight, your mother wraps a stone in a blanket."),
         ("l15", "Don't forget that stone."), ("l16", "But to understand your father, you have to meet his.")]
# sentence (or phrase) spans in the first (audition) take, seconds; the picture was timed to these
VT_OLD = dict(l1=(0.30, 1.76), l2=(1.88, 4.21), brothers=(4.39, 5.08), sisters=(5.22, 6.04), whole=(6.25, 7.64),
          l4=(7.95, 9.91), l5=(10.27, 11.52), l6=(11.87, 13.30), l7=(13.66, 15.66), l8a=(16.13, 17.71),
          l8b=(17.94, 19.27), l9=(19.58, 22.70), l10=(23.03, 24.14), trust=(24.38, 24.89), swallow=(25.20, 25.98),
          l12=(26.55, 27.80), l13=(28.44, 29.38), l14=(29.70, 32.41), l15=(33.01, 33.97), l16=(34.51, 37.64))


VT = {k: tuple(v) for k, v in __import__("json").loads(
    __import__("pathlib").Path(VOICE).with_suffix(".json").read_text()).items()}


def _remap_fn():
    """Old video time -> new video time, piecewise linear through every phrase start/end."""
    old, new = [0.0], [0.0]
    for k, _ in LINES:
        for i in (0, 1):
            old.append(VT_OLD[k][i] + LEAD)
            new.append(VT[k][i] + LEAD)
    old.append(41.6)
    new.append(new[-1] + 41.6 - old[-1])
    return lambda t: float(np.interp(t, old, new, right=t - old[-1] + new[-1]))


R = _remap_fn()


def V(k, i=0):
    """Video time of a voice span start (i=0) or end (i=1)."""
    return VT[k][i] + LEAD


END = V("l16", 1) + K.TAIL           # no level card any more: the hook runs straight into LEVEL 1


SHOTS = [("A", 0.0), ("B", 2.3), ("C", 8.35), ("D", 10.65), ("E", 16.5), ("F", 19.95), ("G", 23.4),
         ("H", 30.05), ("I", 34.85), ("J", 38.4)]
SHOTS = [(n, R(t)) for n, t in SHOTS]
GULPS = [R(g) for g in (3.1, 3.7, 5.0, 5.85, 6.9)]
CARD_T = R(38.4)
BABY_HAIR = ["#6b3e1f", "#1b1b2a", "#c98a1f", "#1f5f7a", "#18121f"]   # Hestia, Demeter, Hera, Poseidon, Hades


# ====================================================================== camera
def cam(cr, z, fx, fy, sx=0.0, sy=0.0):
    z = max(1.0, z)
    fx = clamp(fx, W / (2 * z), W - W / (2 * z))
    fy = clamp(fy, H / (2 * z), H - H / (2 * z))
    cr.translate(W / 2 + sx, H / 2 + sy)
    cr.scale(z, z)
    cr.translate(-fx, -fy)


# ====================================================================== static sets (cached)
_CACHE = {}


def cached(name, fn):
    if name not in _CACHE:
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        fn(cairo.Context(s))
        _CACHE[name] = s
    return _CACHE[name]


def _grad(cr, top, bot, y0=0, y1=H):
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgba(0, *hexc(top))
    g.add_color_stop_rgba(1, *hexc(bot))
    cr.set_source(g)


def _stone_wall(cr, top, bot, line_a=0.18):
    _grad(cr, top, bot)
    cr.paint()
    cr.set_line_width(3)
    _src(cr, INK, line_a)
    for r, yy in enumerate(range(0, 900, 90)):
        cr.move_to(0, yy)
        cr.line_to(W, yy)
        off = 0 if r % 2 == 0 else 110
        for xx in range(-off, W, 220):
            cr.move_to(xx, yy)
            cr.line_to(xx, yy + 90)
    cr.stroke()


def _column(cr, x, w, y0, y1, col):
    g = cairo.LinearGradient(x - w / 2, 0, x + w / 2, 0)
    g.add_color_stop_rgba(0, *shade(hexc(col), 0.15))
    g.add_color_stop_rgba(0.6, *hexc(col))
    g.add_color_stop_rgba(1, *shade(hexc(col), -0.35))
    cr.rectangle(x - w / 2, y0, w, y1 - y0)
    cr.set_source(g)
    cr.fill_preserve()
    _src(cr, INK)
    cr.set_line_width(6)
    cr.stroke()
    _src(cr, INK, 0.25)
    cr.set_line_width(3)
    for k in (-0.25, 0.0, 0.25):
        cr.move_to(x + k * w, y0 + 40)
        cr.line_to(x + k * w, y1 - 40)
    cr.stroke()
    for (yy, hh) in ((y0, 40), (y1 - 40, 40)):
        cr.rectangle(x - w * 0.68, yy, w * 1.36, hh)
        _fs(cr, shade(hexc(col), 0.05), 6)


def _banner(cr, x, w, y0, y1, col, trim):
    cr.move_to(x - w / 2, y0)
    cr.line_to(x + w / 2, y0)
    cr.line_to(x + w / 2, y1)
    cr.line_to(x, y1 - 50)
    cr.line_to(x - w / 2, y1)
    cr.close_path()
    _fs(cr, _vg(y0, y1, shade(hexc(col), 0.1), shade(hexc(col), -0.3)), 6)
    meander(cr, x - w / 2 + 6, y0 + 20, x + w / 2 - 6, y0 + 48, hexc(trim), bg=shade(hexc(col), -0.45))
    # sickle emblem
    cr.arc(x, y0 + 190, 46, math.pi * 0.9, math.pi * 2.1)
    _src(cr, INK)
    cr.set_line_width(20)
    cr.stroke()
    cr.arc(x, y0 + 190, 46, math.pi * 0.9, math.pi * 2.1)
    _src(cr, hexc(trim))
    cr.set_line_width(10)
    cr.stroke()


def _vg(y0, y1, c0, c1):
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgba(0, *c0)
    g.add_color_stop_rgba(1, *c1)
    return g


def _floor(cr, top, bot, y=860):
    cr.rectangle(0, y, W, H - y)
    cr.set_source(_vg(y, H, hexc(top), hexc(bot)))
    cr.fill()
    _src(cr, INK, 0.3)
    cr.set_line_width(3)
    for k in range(-12, 13):
        cr.move_to(W / 2 + k * 120, y)
        cr.line_to(W / 2 + k * 260, H)
    for yy in (y + 40, y + 100, y + 180):
        cr.move_to(0, yy)
        cr.line_to(W, yy)
    cr.stroke()
    cr.rectangle(0, y - 6, W, 12)
    _src(cr, INK)
    cr.fill()


def set_palace(cr, throne=False):
    _stone_wall(cr, "#3a2c48", "#15101f")
    for x in (150, 1770):
        _column(cr, x, 130, 40, 860, "#6d6478")
    for x in (520, 1400):
        glow(cr, x, 360, 260, hexc("#ff7a1f"), 0.25)
        _banner(cr, x, 210, 0, 560, "#7a1f2a", "#d9a33a")
    for x in (360, 1560):
        E.brazier(cr, x, 700, 1.0)
    rng = np.random.default_rng(5)
    _src(cr, INK, 0.3)
    cr.set_line_width(4)
    for _ in range(14):                      # cracks in the old walls
        x, y = 260 + rng.random() * 1400, 80 + rng.random() * 600
        cr.move_to(x, y)
        cr.line_to(x + rng.uniform(-30, 30), y + rng.uniform(20, 60))
        cr.line_to(x + rng.uniform(-40, 40), y + rng.uniform(60, 110))
    cr.stroke()
    if throne:
        x = W / 2
        _smooth(cr, [(x - 300, 860), (x - 300, 380), (x - 230, 300), (x - 170, 170), (x - 90, 260), (x, 120),
                     (x + 90, 260), (x + 170, 170), (x + 230, 300), (x + 300, 380), (x + 300, 860)], k=0.15)
        _fs(cr, _vg(120, 860, hexc("#5a5262"), hexc("#26202e")), 7)
        meander(cr, x - 250, 330, x + 250, 362, hexc("#d9a33a"), bg=hexc("#3a1c22"))
    _floor(cr, "#2a2033", "#0d0914")
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.3, W / 2, H / 2, H * 0.95)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0, 0, 0, 0.6)
    cr.set_source(g)
    cr.paint()


def set_olympus(cr):
    _grad(cr, "#2d5bd1", "#ffd9a0")
    cr.paint()
    glow(cr, 1500, 260, 520, hexc("#fff3c4"), 0.8)
    E.range_(cr, 860, 320, 31, hexc("#b8c8f0"), hexc("#e8eeff"), peaks=3, snow="#ffffff")
    E.haze(cr, 500, 860, "#ffe9c8", 0.55)
    # a far temple on a cloud
    for k in range(6):
        cr.rectangle(1180 + k * 34, 470, 16, 90)
        _fs(cr, hexc("#fff6e6"), 3)
    _smooth(cr, [(1160, 470), (1280, 420), (1400, 470)], k=0.1)
    _fs(cr, hexc("#fff6e6"), 3)
    for (cx_, cy_, rx, ry, c) in ((300, 760, 420, 120, "#ffffff"), (1650, 740, 460, 130, "#ffffff"),
                                 (960, 880, 900, 170, "#f4f6ff"), (180, 980, 520, 160, "#e8ecff"),
                                 (1750, 1000, 520, 160, "#e8ecff")):
        _cloud(cr, cx_, cy_, rx, ry, n=14, bump=0.12)
        _fs(cr, _vg(cy_ - ry, cy_ + ry, hexc(c), hexc("#c9d3f2")), 6)
    for x in (210, 1710):
        _column(cr, x, 110, 180, 720, "#f3eee2")


def set_zeus_throne(cr):
    set_olympus(cr)
    x = W / 2
    _smooth(cr, [(x - 280, 860), (x - 280, 380), (x - 200, 260), (x, 200), (x + 200, 260), (x + 280, 380),
                 (x + 280, 860)], k=0.3)
    _fs(cr, _vg(200, 860, hexc("#fff6e0"), hexc("#d8c9a8")), 7)
    meander(cr, x - 230, 330, x + 230, 362, hexc("#ffc93a"), bg=hexc("#2f6fdb"))
    glow(cr, x, 250, 120, hexc("#43b8ff"), 0.6)
    bolt(cr, x - 25, 205, 90, 0.2)
    _fs(cr, hexc("#fff6b0"), 5)


def set_night(cr):
    _stone_wall(cr, "#202a52", "#0c1028", 0.22)
    # arched window with moon
    x, y, w, h = 1350, 140, 360, 460
    cr.move_to(x - w / 2, y + h)
    cr.line_to(x - w / 2, y + w / 2)
    cr.arc(x, y + w / 2, w / 2, math.pi, 2 * math.pi)
    cr.line_to(x + w / 2, y + h)
    cr.close_path()
    path = cr.copy_path()
    cr.set_source(_vg(y, y + h, hexc("#0b1640"), hexc("#3a3f8a")))
    cr.fill()
    cr.save()
    cr.append_path(path)
    cr.clip()
    glow(cr, x + 60, y + 150, 220, hexc("#cfe2ff"), 0.6)
    cr.arc(x + 60, y + 150, 62, 0, 2 * math.pi)
    _src(cr, hexc("#f4f7ff"))
    cr.fill()
    rng = np.random.default_rng(3)
    for _ in range(40):
        cr.arc(x - w / 2 + rng.random() * w, y + rng.random() * h, 1.5 + rng.random() * 2, 0, 2 * math.pi)
        _src(cr, (1, 1, 1, 0.7))
        cr.fill()
    cr.restore()
    cr.append_path(path)
    _src(cr, INK)
    cr.set_line_width(26)
    cr.stroke()
    cr.append_path(path)
    _src(cr, hexc("#5b5f7a"))
    cr.set_line_width(14)
    cr.stroke()
    # moonbeam
    cr.move_to(x - w / 2, y + h)
    cr.line_to(x + w / 2, y + h)
    cr.line_to(x - 80, 1080)
    cr.line_to(x - 700, 1080)
    cr.close_path()
    _src(cr, hexc("#cfe2ff"), 0.08)
    cr.fill()
    glow(cr, 420, 520, 280, hexc("#ffb347"), 0.25)
    # a little table with oil lamps
    cr.rectangle(300, 700, 240, 22)
    _fs(cr, hexc("#5a3a24"), 5)
    for dx in (-80, 80):
        _limb(cr, [(420 + dx, 720), (420 + dx, 860)], 14, hexc("#4a2c18"), 4)
    for dx in (-60, 40):
        _ell(cr, 420 + dx, 690, 26, 12)
        _fs(cr, hexc("#d9a33a"), 4)
    _floor(cr, "#1c2246", "#080a1a")


def set_sky_tall(cr_unused=None):
    """Starfield twice the screen height (for the tilt-up)."""
    if "sky" in _CACHE:
        return _CACHE["sky"]
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H * 2)
    cr = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, H * 2)
    for o, c in ((0, "#070418"), (0.5, "#1a1048"), (0.85, "#2a1d5c"), (1, "#3a2a70")):
        g.add_color_stop_rgba(o, *hexc(c))
    cr.set_source(g)
    cr.paint()
    rng = np.random.default_rng(9)
    for _ in range(420):
        x, y = rng.random() * W, rng.random() * H * 2
        r = 1 + rng.random() ** 3 * 3.5
        cr.arc(x, y, r, 0, 2 * math.pi)
        _src(cr, (1, 1, 1, 0.35 + 0.6 * rng.random()))
        cr.fill()
    glow(cr, W * 0.3, H * 0.6, 500, hexc("#7a4fd8"), 0.18)
    glow(cr, W * 0.75, H * 0.3, 420, hexc("#3a8cff"), 0.15)
    # mountain silhouette at the bottom (the night room is below us)
    _smooth(cr, [(0, H * 2), (0, H * 1.8), (300, H * 1.7), (620, H * 1.78), (900, H * 1.66), (1250, H * 1.76),
                 (1600, H * 1.68), (W, H * 1.75), (W, H * 2)], k=0.3)
    _src(cr, hexc("#0a0716"))
    cr.fill()
    _CACHE["sky"] = s
    return s


# ====================================================================== ambience (per frame, keyed by set name)
LAST_SET = [None]


def _t():
    from cinecode import chibi
    return chibi.CLOCK or 0.0


def _palace_back(cr, T):
    for x in (360, 1560):
        E.torch_flame(cr, x, 690, T, 1.1, seed=x)


def _palace_front(cr, T):
    E.embers(cr, T, n=14, box=(260, 300, 200, 400), seed=3)
    E.embers(cr, T, n=14, box=(1460, 300, 200, 400), seed=4)
    E.motes(cr, T, n=30, box=(0, 100, W, 900), col="#ffcf8a", a=0.4)
    E.grade(cr, "#ff8a3a", 0.12)


def _olympus_back(cr, T):
    E.god_rays(cr, 1500, 260, math.pi * 0.75, 1.6, 1400, T, col="#fff6d8", a=0.16, n=8)
    E.birds(cr, T, n=4, y=260, seed=9, col=(1, 1, 1, 0.9), speed=50)


def _olympus_front(cr, T):
    E.motes(cr, T, n=36, box=(0, 0, W, H), col="#fff6d8", a=0.6, size=3.5, rise=10)
    E.grade(cr, "#fff3c4", 0.15)


def _night_back(cr, T):
    for dx in (-60, 40):
        E.torch_flame(cr, 420 + dx, 684, T, 0.45, seed=dx)


def _night_front(cr, T):
    E.motes(cr, T, n=30, box=(700, 300, 900, 780), col="#cfe2ff", a=0.45, rise=5)
    E.grade(cr, "#4a6aff", 0.12)
    E.vignette(cr, 0.45)


AMB_BACK = {"palace": _palace_back, "throne": _palace_back, "olympus": _olympus_back, "zthrone": _olympus_back,
            "night": _night_back, "night_room": _night_back}
AMB_FRONT = {"palace": _palace_front, "throne": _palace_front, "olympus": _olympus_front,
             "zthrone": _olympus_front, "night": _night_front, "night_room": _night_front}


def paint_set(cr, name, fn):
    """Paint a cached set plus its animated background life; remembers it for the foreground pass."""
    cr.set_source_surface(cached(name, fn), 0, 0)
    cr.paint()
    LAST_SET[0] = name
    if name in AMB_BACK:
        AMB_BACK[name](cr, _t())


def ambience_front(cr, T):
    if LAST_SET[0] in AMB_FRONT:
        AMB_FRONT[LAST_SET[0]](cr, T)


# ====================================================================== props + effects
def cradle(cr, x, y, s):
    cr.save()
    cr.translate(x, y)
    cr.scale(s, s)
    _smooth(cr, [(-190, -130), (190, -130), (170, -40), (110, 0), (-110, 0), (-170, -40)], k=0.4)
    _fs(cr, _vg(-130, 0, hexc("#8a5a34"), hexc("#4a2c18")), 6)
    meander(cr, -150, -110, 150, -84, hexc("#ffc93a"), bg=hexc("#3a2416"))
    for xx in (-140, 140):
        _ell(cr, xx, 0, 22, 14)
        _fs(cr, hexc("#3a2416"), 5)
    cr.restore()


def giant_hand(cr, x, y, s, ang, curl=0.0):
    """Kronos' hand reaching along +x (rotated by ang), fingers spread, sleeve behind."""
    skin = shade(CAST["kronos"].skin, -0.3)
    cr.save()
    cr.translate(x, y)
    cr.rotate(ang)
    cr.scale(s, s)
    cr.rectangle(-900, -95, 820, 190)
    _fs(cr, _vg(-95, 95, hexc("#8a2a32"), hexc("#4a1218")), 7)
    meander(cr, -150, -95, -80, 95, hexc("#d9a33a"), bg=hexc("#3a1c22"))
    cr.rectangle(-150, -95, 70, 190)
    _src(cr, INK)
    cr.set_line_width(7)
    cr.stroke()
    for i, (oy, ln) in enumerate(((-66, 150), (-22, 175), (24, 165), (66, 130))):
        a1 = (0.08 * (i - 1.5)) + curl * 0.5
        bx, by = 120 + math.cos(a1) * ln * 0.55, oy + math.sin(a1) * ln * 0.55
        a2 = a1 + curl * 0.9
        cx_, cy_ = bx + math.cos(a2) * ln * 0.5, by + math.sin(a2) * ln * 0.5
        _limb2(cr, (100, oy), (bx, by), (cx_, cy_), 46, 40, skin, 7)
    _limb2(cr, (40, -70), (95, -135), (150, -150 + curl * 60), 50, 42, skin, 7)
    _ell(cr, 45, 0, 100, 88)
    _fs(cr, skin, 7)
    _src(cr, INK, 0.35)
    cr.set_line_width(5)
    for k in (-1, 1):
        cr.move_to(20, k * 30)
        cr.curve_to(60, k * 20, 90, k * 40, 120, k * 28)
    cr.stroke()
    cr.restore()


def whisper(cr, x, y, t, a, r=150, col="#b04fff"):
    """The prophecy: a purple spiral of smoke with an eye in its centre."""
    if a <= 0:
        return
    c = hexc(col)
    cr.save()
    cr.push_group()
    glow(cr, x, y, r * 1.6, c, 0.55)
    for k in range(3):
        cr.new_path()
        for i in range(60):
            th = i / 60 * 4 * math.pi
            rr = r * (0.15 + th / (4 * math.pi)) * (1 + 0.05 * math.sin(t * 4 + i * 0.3))
            ang = th + t * 1.6 + k * 2 * math.pi / 3
            px, py = x + math.cos(ang) * rr, y + math.sin(ang) * rr * 0.7
            cr.line_to(px, py) if i else cr.move_to(px, py)
        _src(cr, shade(c, 0.3), 0.55)
        cr.set_line_width(10 - k * 2)
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.stroke()
    # eye
    bl = 1.0 if (t % 2.6) > 0.12 else 0.15
    ew, eh = r * 0.42, r * 0.22 * bl
    cr.move_to(x - ew, y)
    cr.curve_to(x - ew * 0.4, y - eh * 1.6, x + ew * 0.4, y - eh * 1.6, x + ew, y)
    cr.curve_to(x + ew * 0.4, y + eh * 1.6, x - ew * 0.4, y + eh * 1.6, x - ew, y)
    cr.close_path()
    _fs(cr, hexc("#fbefff"), 6, cel=False)
    if bl > 0.5:
        _ell(cr, x + math.sin(t * 1.3) * ew * 0.25, y, eh * 0.9, eh * 0.9)
        _fs(cr, c, 0)
        _ell(cr, x + math.sin(t * 1.3) * ew * 0.25, y, eh * 0.4, eh * 0.4)
        _fs(cr, INK, 0)
    for j in range(10):
        ang = j * 0.63 + t * 0.7
        rr = r * (0.9 + 0.4 * ((t * 0.4 + j * 0.13) % 1))
        cr.arc(x + math.cos(ang) * rr, y + math.sin(ang) * rr * 0.7, 3 + j % 3, 0, 2 * math.pi)
        _src(cr, (1, 0.85, 1, 0.8))
        cr.fill()
    cr.pop_group_to_source()
    cr.paint_with_alpha(clamp(a))
    cr.restore()


def crown(cr, x, y, s, crack=0.0, rot=0.0):
    cr.save()
    cr.translate(x, y)
    cr.rotate(rot)
    cr.scale(s, s)
    pts = [(-120, 60), (-120, -20), (-90, -90), (-60, -20), (-30, -110), (0, -30), (30, -110), (60, -20),
           (90, -90), (120, -20), (120, 60)]
    _smooth(cr, pts, k=0.05)
    path = _fs(cr, _vg(-110, 60, hexc("#6a6470"), hexc("#2a2530")), 7)
    for gx in (-60, 0, 60):
        _ell(cr, gx, 25, 13, 13)
        _fs(cr, hexc("#ff8a1f"), 4)
    if crack > 0:
        cr.save()
        cr.append_path(path)
        cr.clip()
        cr.new_path()
        lines = [[(0, -100), (-12, -40), (10, 0), (-6, 40), (8, 70)], [(10, 0), (50, 20), (70, 60)],
                 [(-12, -40), (-55, -55)]]
        for ln in lines:
            n = len(ln) - 1
            k = crack * n
            cr.move_to(*ln[0])
            for i in range(1, n + 1):
                if k >= i:
                    cr.line_to(*ln[i])
                elif k > i - 1:
                    f = k - (i - 1)
                    cr.line_to(ln[i - 1][0] + (ln[i][0] - ln[i - 1][0]) * f, ln[i - 1][1] + (ln[i][1] - ln[i - 1][1]) * f)
            _src(cr, hexc("#ffd36b"))
            cr.set_line_width(6)
            cr.stroke()
        cr.restore()
        glow(cr, 0, 0, 160, hexc("#ffb347"), 0.35 * crack)
    cr.restore()


def silhouette(cr, draw, a=0.75, col=(0.04, 0.02, 0.08)):
    cr.push_group()
    draw(cr)
    pat = cr.pop_group()
    cr.set_source_rgba(*col, a)
    cr.mask(pat)


def stone_bundle(cr, x, y, s, wrap):
    """A grey stone that gets swaddled like a baby (wrap 0..1)."""
    cr.save()
    cr.translate(x, y)
    cr.scale(s, s)
    # flat blanket underneath
    _ell(cr, 0, 40, 150 - 40 * wrap, 46)
    _fs(cr, _vg(0, 80, hexc("#ffffff"), hexc("#c3cfdd")), 6)
    # the stone (it peeks out as the 'head' when wrapped)
    _smooth(cr, [(-62, -40), (-20, -78), (40, -70), (70, -20), (50, 30), (-30, 36), (-70, 0)], k=0.5)
    _fs(cr, _vg(-80, 40, hexc("#a7a29a"), hexc("#55524f")), 6)
    for (sx, sy) in ((-20, -30), (25, -10), (5, 15)):
        cr.arc(sx, sy, 5, 0, 2 * math.pi)
        _src(cr, INK, 0.3)
        cr.fill()
    if wrap > 0:
        w = ease_io(wrap)
        for side in (-1, 1):
            cr.save()
            cr.translate(side * 150 * (1 - w) + side * 10, 30)
            cr.rotate(side * (1 - w) * 1.2)
            _smooth(cr, [(-side * 0, -20 - 60 * w), (side * 0 - side * 120 * w, -30 * w), (-side * 110 * w, 60),
                         (side * 40, 70), (side * 60, 0)], k=0.5)
            _fs(cr, _vg(-80, 70, hexc("#ffffff"), hexc("#c9d4e2")), 6)
            cr.restore()
        if w > 0.6:
            _src(cr, INK, 0.45 * (w - 0.6) / 0.4)
            cr.set_line_width(4)
            for pts in [[(-80, 10), (0, 30), (80, 0)], [(-60, 55), (8, 66), (60, 50)]]:
                _smooth(cr, pts, close=False)
                cr.stroke()
    cr.restore()


def sky_face(cr, x, y, a, t):
    """Ouranos: a face drawn by stars."""
    if a <= 0:
        return
    pts = []
    for sx in (-1, 1):
        for i in range(9):
            th = i / 9 * 2 * math.pi
            pts.append((x + sx * 230 + math.cos(th) * 95, y + math.sin(th) * 45))
    for i in range(9):
        th = math.pi * (0.15 + 0.7 * i / 8)
        pts.append((x + math.cos(th) * 260, y + 120 + math.sin(th) * 110))
    for i in range(5):
        pts.append((x - 330 + i * 80, y - 110 - math.sin(i / 4 * math.pi) * 30))
        pts.append((x + 10 + i * 80, y - 110 - math.sin(i / 4 * math.pi) * 30))
    cr.save()
    glow(cr, x, y + 30, 520, hexc("#7aa8ff"), 0.25 * a)
    n = len(pts)
    shown = int(n * clamp(a * 1.3))
    _src(cr, hexc("#cfe2ff"), 0.25 * a)
    cr.set_line_width(2.5)
    for i in range(min(shown, 18) - 1):
        if i % 9 != 8:
            cr.move_to(*pts[i])
            cr.line_to(*pts[i + 1])
    cr.stroke()
    for i, (px, py) in enumerate(pts[:shown]):
        tw = 0.6 + 0.4 * math.sin(t * 5 + i)
        glow(cr, px, py, 18, hexc("#cfe2ff"), 0.7 * a * tw)
        cr.arc(px, py, 4, 0, 2 * math.pi)
        _src(cr, (1, 1, 1, a))
        cr.fill()
    # pupils that open last
    if a > 0.8:
        for sx in (-1, 1):
            glow(cr, x + sx * 230, y, 40, hexc("#ffffff"), (a - 0.8) * 4)
    cr.restore()


def vignette(cr, col, a):
    if a <= 0:
        return
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.25, W / 2, H / 2, H * 0.9)
    g.add_color_stop_rgba(0, *col[:3], 0)
    g.add_color_stop_rgba(1, *col[:3], a)
    cr.set_source(g)
    cr.paint()


def flash(cr, a, col=(1, 1, 1)):
    if a > 0:
        cr.set_source_rgba(*col, clamp(a))
        cr.paint()


def kronos_mouth(x, y, s):
    sp = CAST["kronos"]
    _, _, head_y = Chibi(sp)._geo(Pose())
    return x, y + (head_y + sp.head_r * 0.72) * s


# ====================================================================== scenes
def scene_A(cr, t):          # 0 - 2.3: the crib in the dark, spotlight
    paint_set(cr, "palace", set_palace)
    cr.set_source_rgba(0, 0, 0, 0.55)
    cr.paint()
    z = 1.0 + 0.08 * ease_io(t / 2.3)
    cr.save()
    cam(cr, z, 960, 640)
    lt = clamp(t / 0.6)
    cr.save()
    cr.move_to(820, -50)
    cr.line_to(1100, -50)
    cr.line_to(1300, 960)
    cr.line_to(620, 960)
    cr.close_path()
    g = cairo.LinearGradient(0, 0, 0, 960)
    g.add_color_stop_rgba(0, 1, 0.95, 0.8, 0.0)
    g.add_color_stop_rgba(1, 1, 0.95, 0.8, 0.22 * lt)
    cr.set_source(g)
    cr.fill()
    cr.restore()
    glow(cr, 960, 820, 330, hexc("#ffe9b0"), 0.45 * lt)
    draw_baby(cr, 960, 860, 1.0, expr="neutral", spark=True)
    cradle(cr, 960, 900, 1.15)
    cr.restore()


def scene_B(cr, t):          # 2.3 - 8.35: Kronos swallows five
    T = t + 2.3
    paint_set(cr, "throne", lambda c: set_palace(c, throne=True))
    z = 1.0 + 0.12 * ease_io(t / 6.0)
    kx, ky, ks = 1060, 1010, 1.75
    mx, my = kronos_mouth(kx, ky, ks)
    cr.save()
    cam(cr, z, 1000, 560)
    # bounce on each gulp
    bob = 0
    for g in GULPS:
        if 0 <= T - g < 0.35:
            bob = -18 * math.sin((T - g) / 0.35 * math.pi)
    expr = "furious" if any(-0.6 < T - g < 0.15 for g in GULPS) else "smug"
    Chibi(CAST["kronos"]).draw(cr, SHEET_POSES["kronos"].but(x=kx, y=ky + bob, s=ks, expr=expr, arm_r=(20, 15),
                                                            arm_l=(60, 40), hold_r=None))
    for i, g in enumerate(GULPS):
        fl = 0.8
        p = (T - (g - fl)) / fl
        if p < 0 or p > 1:
            continue
        p = ease_io(p)
        x0, y0 = 60 + i * 30, 900 - i * 30
        cxp, cyp = 380, 80
        x = (1 - p) ** 2 * x0 + 2 * (1 - p) * p * cxp + p * p * mx
        y = (1 - p) ** 2 * y0 + 2 * (1 - p) * p * cyp + p * p * my
        sc = 1.25 * (1 - p) ** 0.7 + 0.15
        cr.save()
        cr.translate(x, y)
        cr.rotate(p * 6 + i)
        draw_baby(cr, 0, 100 * sc * 2, sc, expr="scared", hair=hexc(BABY_HAIR[i]), spark=False)
        cr.restore()
    cr.restore()


def scene_C(cr, t):          # 8.35 - 10.65: the giant hand reaches for the crib
    paint_set(cr, "palace", set_palace)
    cr.set_source_rgba(0, 0, 0, 0.45)
    cr.paint()
    sx, sy = shake(t, 6 * clamp((t - 0.6) / 1.5))
    cr.save()
    cam(cr, 1.12 + 0.1 * ease_io(t / 2.3), 960, 700, sx, sy)
    for ex in (-60, 60):
        glow(cr, 1300 + ex, 180, 50, hexc("#ff8a1f"), 0.9 * clamp((t - 0.2) / 0.5))
    glow(cr, 960, 820, 300, hexc("#ffe9b0"), 0.3)
    draw_baby(cr, 960, 860, 1.0, expr="scared", spark=False, look=(0.4, -0.4))
    cradle(cr, 960, 900, 1.15)
    p = ease_out(clamp(t / 2.2))
    hx = 1900 - 620 * p
    hy = -80 + 520 * p
    giant_hand(cr, hx, hy, 1.15, math.radians(145), curl=0.15 + 0.35 * p)
    cr.restore()
    vignette(cr, hexc("#5a0010"), 0.75 * clamp(t / 0.8) * (0.85 + 0.15 * math.sin(t * 8)))


def scene_D(cr, t):          # 10.65 - 16.5: the prophecy, the crown cracks
    T = t + 10.65
    paint_set(cr, "throne", lambda c: set_palace(c, throne=True))
    z = 1.0 + 0.25 * ease_io(t / 5.85)
    cr.save()
    cam(cr, z, 980, 470)
    a_w = clamp((T - V("l6")) / 0.8)
    if a_w > 0:
        vignette(cr, hexc("#2a0a40"), 0.7 * a_w)
    expr = "sad" if T < V("l6") else ("scared" if T < V("l7") else "shocked")
    lifted = T >= V("l7") - 0.2
    kspec = CAST["kronos"].but(crown="none") if lifted else CAST["kronos"]
    Chibi(kspec).draw(cr, SHEET_POSES["kronos"].but(x=960, y=1010, s=1.65, expr=expr, arm_r=(15, 20),
                                                            arm_l=(15, 20), hold_r=None, look=(-0.5, -0.2)))
    whisper(cr, 520, 380, T, a_w)
    # the crown lifts off his head on "your son will take your throne"
    if T >= V("l7") - 0.2:
        p = ease_io(clamp((T - V("l7") + 0.2) / 1.4))
        crack = clamp((T - V("l7") - 0.5) / 1.2)
        crown(cr, 960 - 300 * p, 300 - 20 * p + 6 * math.sin(T * 3), 0.85 + 0.25 * p, crack=crack, rot=-0.3 * p)
    cr.restore()


def scene_E(cr, t):          # 16.5 - 19.95: LVL 99, lightning
    T = t + 16.5
    paint_set(cr, "olympus", set_olympus)
    strike = V("l8a") + 0.9
    sx, sy = shake(T, 14 * clamp(1 - (T - strike) / 0.6)) if T > strike else (0, 0)
    cr.save()
    cam(cr, 1.05 + 0.08 * ease_io(t / 3.4), 900, 560, sx, sy)
    up = clamp((T - strike + 0.5) / 0.4)
    arm = (165 * up + 40 * (1 - up), -15 * up + 60 * (1 - up))
    Chibi(CAST["zeus_king"]).draw(cr, SHEET_POSES["zeus_king"].but(x=760, y=950, s=1.55,
                                                                  expr="angry" if T < strike + 0.8 else "smug",
                                                                  arm_r=arm, hold_r=prop_bolt(200)))
    if strike <= T < strike + 0.45:
        for k, (x0, y0) in enumerate(((1250, -40), (1500, -40))):
            cr.save()
            jag = [(x0, y0)]
            rng = np.random.default_rng(int(T * 30) + k)
            for i in range(1, 9):
                jag.append((x0 - i * 25 + rng.normal(0, 30), y0 + i * 105))
            cr.move_to(*jag[0])
            for p in jag[1:]:
                cr.line_to(*p)
            _src(cr, hexc("#43b8ff"), 0.6)
            cr.set_line_width(28)
            cr.stroke_preserve()
            _src(cr, (1, 1, 0.85, 1))
            cr.set_line_width(10)
            cr.stroke()
            cr.restore()
    cr.restore()
    flash(cr, 0.8 * clamp(1 - (T - strike) / 0.25) if T >= strike else 0)


def scene_F(cr, t):          # 19.95 - 23.4: the whisper returns
    T = t + 19.95
    paint_set(cr, "zthrone", set_zeus_throne)
    a_w = clamp((T - V("l9") - 0.6) / 1.0)
    cr.set_source_rgba(0.1, 0.0, 0.2, 0.45 * a_w)
    cr.paint()
    cr.save()
    cam(cr, 1.0 + 0.22 * ease_io(t / 3.45), 1000, 420)
    expr = "smug" if T < V("l9") + 1.6 else "shocked"
    Chibi(CAST["zeus_king"]).draw(cr, Pose(x=960, y=1000, s=1.6, expr=expr, arm_l=(15, 10), arm_r=(15, 10),
                                           look=(0.6, -0.1) if expr == "shocked" else (0, 0)))
    whisper(cr, 1360, 360, T, a_w, r=130)
    cr.restore()
    vignette(cr, hexc("#2a0a40"), 0.7 * a_w)


def scene_G(cr, t):          # 23.4 - 30.05: CHOOSE, the shadow becomes Kronos
    T = t + 23.4
    paint_set(cr, "palace", set_palace)
    morph = ease_io(clamp((T - V("l12")) / 0.9))
    cr.save()
    cam(cr, 1.0 + 0.06 * ease_io(t / 6.6), 960, 560)
    glow(cr, 1350, 560, 760, hexc("#ffcf8a"), 0.55)
    glow(cr, 200, 640, 380, hexc("#ffb347"), 0.45)

    def shadow_of(key, s):
        def d(c):
            c.save()
            c.translate(1250, 960)
            c.transform(cairo.Matrix(1, 0, -0.35, 1, 0, 0))
            c.translate(-1250, -960)
            sp_pose = SHEET_POSES[key].but(x=1250, y=960, s=s, hold_r=None, hold_l=None,
                                           arm_r=(25, 20), arm_l=(25, 20))
            Chibi(CAST[key]).draw(c, sp_pose)
            c.restore()
        return d
    if morph < 1:
        silhouette(cr, shadow_of("zeus_king", 1.75), a=0.85 * (1 - morph))
    if morph > 0:
        silhouette(cr, shadow_of("kronos", 1.6 + 0.15 * morph), a=0.9 * morph)
        for ex in (-55, 55):
            glow(cr, 1250 + ex + 175, 400, 36, hexc("#ff8a1f"), 0.9 * morph)
    Chibi(CAST["zeus_king"]).draw(cr, Pose(x=640, y=960, s=1.45, expr="shocked" if morph > 0.3 else "sad",
                                           arm_l=(15, 10), arm_r=(15, 10), turn=0.3, look=(0.7, 0)))
    cr.restore()


def scene_H(cr, t):          # 30.05 - 34.85: the stone in the blanket
    T = t + 30.05
    paint_set(cr, "night", set_night)
    cr.save()
    cam(cr, 1.06 + 0.14 * ease_io(t / 4.8), 860, 560)
    sp = CAST["rhea"]
    pose = Pose(x=760, y=980, s=1.55, expr="sad", arm_l=(25, -110), arm_r=(25, -110), look=(0, 0.4), head_tilt=-6)
    fig = Chibi(sp)
    fig.draw(cr, pose)
    hip_y, sh_y, head_y = fig._geo(pose)
    by = 980 + (sh_y * 0.75 + hip_y * 0.25) * 1.55
    wrap = clamp((T - V("l14") - 0.9) / 1.6)
    stone_bundle(cr, 760, by, 0.85, wrap)
    cr.restore()


def scene_I(cr, t):          # 34.85 - 38.4: up into the starry Sky
    T = t + 34.85
    sky = set_sky_tall()
    p = ease_io(clamp(t / 2.4))
    cr.set_source_surface(sky, 0, -H * (1 - p))
    cr.paint()
    LAST_SET[0] = "sky"
    E.twinkle(cr, T, n=30, box=(0, 0, W, H * 0.8))
    E.shooting_star(cr, T, period=2.6, seed=3)
    sky_face(cr, W / 2, 430, clamp((T - V("l16") - 1.0) / 1.6), T)


SCENES = {"A": scene_A, "B": scene_B, "C": scene_C, "D": scene_D, "E": scene_E, "F": scene_F, "G": scene_G,
          "H": scene_H, "I": scene_I}


# ====================================================================== HUD layer (independent of cuts)
def hud_layer(cr, T):
    hud.player_card(cr, T - V("l1"), "ZEUS", "KING OF GODS", lvl=1,
                    portrait=lambda c, x, y, s: draw_baby(c, x, y + s * 0.95, s / 210, spark=False), dur=3.3,
                    hearts=(3, 3))
    c0 = R(2.45)
    keys = [(0, 0)] + [(g - c0, i + 1) for i, g in enumerate(GULPS)]
    hud.counter(cr, T - c0, keys, 6, label="SWALLOWED", dur=R(10.65) - c0)
    hud.stage_tag(cr, T - 2.7, "TITAN PALACE", dur=5.3)
    hud.stage_tag(cr, T - 16.7, "OLYMPUS", dur=3.0, tag="FUTURE", accent=hud.GOLD)
    hud.score_pop(cr, T - (V("l1") + 0.15), "LVL 1", 960, 390, col=hud.GOLD, px=10)   # the cold open's rewind lands here
    hud.score_pop(cr, T - (V("l8b") - 0.1), "LVL 99", 760, 300, col=hud.GOLD, px=10)
    # CHOOSE: cursor follows the narration, then the box shrinks into a '?' kept in the corner
    t0 = 23.45
    if T >= t0:
        sel = None
        if V("trust") <= T < V("swallow"):
            sel = 0
        elif T >= V("swallow"):
            sel = 1
        shrink = ease_io(clamp((T - V("l13") - 0.2) / 0.55))
        if shrink < 1:
            cr.save()
            tx, ty = W - 130, 120
            cx0, cy0 = W / 2, 300
            k = 1 - 0.85 * shrink
            cr.translate(cx0 + (tx - cx0) * shrink, cy0 + (ty - cy0) * shrink)
            cr.scale(k, k)
            cr.translate(-cx0, -cy0)
            hud.choose_box(cr, T - t0, ["TRUST", "SWALLOW"], y=190, sel=sel)
            cr.restore()
        if shrink > 0.7 and T < CARD_T:
            a = clamp((shrink - 0.7) / 0.3)
            pulse = 1 + 0.08 * math.sin(T * 5)
            cr.save()
            cr.translate(W - 130, 120)
            cr.scale(pulse, pulse)
            hud.panel(cr, -45, -45, 90, 90, border=hud.MAGENTA, step=6)
            hud.pixel_text(cr, "?", 0, -28, 8, hud.GOLD, align="center", alpha=a)
            cr.restore()
    hud.item_get(cr, T - (V("l15") - 0.1), "STONE", icon=_stone_icon, x=1450, y=420, dur=1.9)


def _stone_icon(cr, x, y, size):
    from episodes.zeus.hud_preview import stone_icon
    stone_icon(cr, x, y, size)


# ====================================================================== frame + audio
def scene_at(T):
    cur = SHOTS[0]
    for sh in SHOTS:
        if T >= sh[1]:
            cur = sh
    return cur


def frame(cr, T):
    set_clock(T)
    name, t0 = scene_at(T)
    cr.set_source_rgb(0, 0, 0)
    cr.paint()
    LAST_SET[0] = None
    if name in SCENES:
        SCENES[name](cr, T - t0)
    ambience_front(cr, T)
    # short white flash on every hard cut except into the level card
    for nm, ts in SHOTS[1:-1]:
        if 0 <= T - ts < 0.12:
            flash(cr, 0.25 * (1 - (T - ts) / 0.12))
    if T < 0.35:
        flash(cr, 1 - T / 0.35, (0, 0, 0))
    hud_layer(cr, T)


SFX_DIR = "assets/audio/sfx_retro"
MUSIC = "assets/audio/music/adventure_medieval.ogg"
# calm wonder and mystery, Kevin MacLeod (CC BY 4.0). "Magical Fantasy" was replaced: it is under Content ID.
MAGIC = "assets/audio/music/enchanted_valley.ogg"
TALES = "assets/audio/music/teller_of_the_tales.ogg"
MIDNIGHT = "assets/audio/music/midnight_tale.ogg"


def _db(x):
    return 10 ** (x / 20)


def _load(path, sr_out):
    import soundfile as sf
    x, sr = sf.read(path, always_2d=True)
    x = x.mean(axis=1) if x.shape[1] > 1 else x[:, 0]
    return A.resample(x, sr, sr_out)


def build_audio():
    """Voice first: speech at -18 dBFS RMS, music ~20 dB under speech (ducked), retro SFX kept small,
    softened and mostly placed in the gaps between sentences. Returns stereo (n, 2)."""
    import soundfile as sf
    SR = A.SR
    n = int((END + K.OVER) * SR)
    # --- voice
    vox = K.dub_voice("hook", n, SR)
    if vox is None:
        vox = np.zeros(n)
        A.add(vox, _load(VOICE, SR), LEAD)
    act = np.abs(vox) > 0.01
    rms = np.sqrt((vox[act] ** 2).mean())
    vox *= _db(-18) / rms
    # --- sfx: (file, video time, peak dBFS)
    cues = [("sfx_sounds_pause1_in", V("l1") - 0.1, -24), ("sfx_menu_select1", R(2.4), -28)]
    cues += [("sfx_damage_hit2", g + 0.15, -32) for g in GULPS]
    cues += [("sfx_sounds_impact3", V("l7") + 0.5, -26), ("sfx_sounds_powerup3", V("l8b") - 0.15, -27),
             ("sfx_sounds_pause1_in", R(23.45), -26),
             ("sfx_menu_move1", V("trust"), -26), ("sfx_menu_move1", V("swallow"), -26),
             ("sfx_sounds_pause1_out", V("l13") + 0.25, -27), ("sfx_coin_double1", V("l15") - 0.1, -25)]
    sfx = np.zeros(n)
    for name, t, pk in cues:
        x = _load(f"{SFX_DIR}/{name}.wav", SR)
        x = A.lp(x, 5500)                     # take the 8-bit edge off
        x = x / (np.abs(x).max() + 1e-9) * _db(pk)
        A.add(sfx, x, t)
    # --- music bed (stereo), ducked under the voice
    m, msr = sf.read(MUSIC, always_2d=True)
    m = np.stack([A.resample(m[:, c], msr, SR) for c in range(2)], axis=1)[:n]
    if len(m) < n:
        m = np.pad(m, ((0, n - len(m)), (0, 0)))
    mrms = np.sqrt((m[: int(30 * SR)] ** 2).mean())
    m *= _db(-40 + K.MUSIC_TRIM) / (mrms + 1e-9)             # under speech (as in the LEVELs)
    env = A.envelope_follow(vox, att=0.05, rel=0.6)
    speaking = np.clip(env / (_db(-18) * 0.6), 0, 1)
    tt0 = np.arange(n) / SR
    # lift in the gaps; as the camera rises into the starry sky the gaps swell further (only the gaps: under the
    # voice the bed stays ducked), and after the last line the bed carries the swell into LEVEL 1
    rise = np.clip((tt0 - R(34.85)) / 1.6, 0, 1)
    gap_db = 4 + (K.STING_DB - 4) * np.maximum(rise * rise * (3 - 2 * rise),
                                               np.clip((tt0 - V("l16", 1) - 0.15) / 0.4, 0, 1))
    speaking = speaking * np.clip(1 - (tt0 - V("l16", 1) - 0.05) / 0.3, 0, 1)
    gain = 10 ** (gap_db / 20) * (1 - speaking) + 1.0 * speaking      # lift in the gaps, a swell at the end
    m *= gain[:, None]
    tt = tt0
    fi, fo = int(1.5 * SR), int(1.2 * SR)
    m[:fi] *= np.linspace(0, 1, fi)[:, None]
    e = int(END * SR)                        # the bed rings on past the end: the assembler crossfades it
    k = min(n - e, int(K.OVER * SR))
    m[e:e + k] *= (np.linspace(1, 0, k) ** 1.5)[:, None]
    m[e + k:] = 0
    # cinematic layer from the sound library (owner-supplied, Pixabay licence): (name, time, peak dB, max s)
    from cinecode import sfxlib
    lib = [("baby_cry", R(8.6), -26, 1.6), ("magic_spell", V("l6") - 0.1, -24, None),
           ("lightning_strike", V("l8a") + 0.88, -14, None), ("thunder_clap", V("l8a") + 1.0, -17, 4.0),
           ("magic_spell", V("l9") + 0.5, -25, None), ("cinematic_boom", V("l12") - 0.05, -14, None),
           ("whoosh_cinematic", R(34.85), -20, None)]
    for name, t, pk, mx in lib:
        x = A.resample(sfxlib.load(name), sfxlib.SR, SR)
        if mx:
            k = int(mx * SR)
            x = x[:k] * np.concatenate([np.ones(max(0, k - int(0.4 * SR))), np.linspace(1, 0, min(k, int(0.4 * SR)))])[:len(x[:k])]
        A.add(sfx, x / (np.abs(x).max() + 1e-9) * _db(pk), t)
    # Kronos swallowing: the owner's three swallow takes in turn, each a little lower (titan-sized)
    for i, g in enumerate(GULPS):
        x = _load(f"{SFX_DIR}/user_swallow_{i % 3 + 1}.wav", SR)
        rate = (0.9, 0.84, 0.88, 0.82, 0.86)[i]
        idx = np.arange(0, len(x) - 1, rate)          # slower playback = lower, bigger gulp
        x = np.interp(idx, np.arange(len(x)), x)
        x = x / (np.abs(x).max() + 1e-9) * _db(-15)
        on = np.argmax(np.abs(x) > _db(-30))             # line the gulp onset up with the swallow frame
        A.add(sfx, x[on:], g - 0.05)
    mono = vox + sfx * _db(K.SFX_TRIM) * (1 - K.SFX_DUCK * speaking)   # effects step back under the voice (-6 dB)
    out = m + mono[:, None]
    from cinecode.ambience import ambience_track            # the scene's room: stereo ambience beds
    from episodes.zeus import amb as AMB
    out += ambience_track(AMB.cues("hook", dict(SHOTS), END), n, SR) * (1 - K.AMB_DUCK * speaking)[:, None]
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
            p = out.parent / f"hook_{T:05.2f}.png"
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
                    "-af", "volume=3dB", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)], check=True)
    silent.unlink()
    return [out, wav]


if __name__ == "__main__":
    args = sys.argv[1:]
    fr = None
    if "--frames" in args:
        i = args.index("--frames")
        fr = [float(x) for x in args[i + 1].split(",")]
        args = args[:i] + args[i + 2:]
    print(render(args[0] if args else "output/zeus/hook/hook.mp4", fr))
