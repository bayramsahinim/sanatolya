"""LEVEL 3 of "Your Life as Zeus": BRING THEM BACK UP (Metis, the drink, Kronos throws up the five).

    python -m episodes.zeus.level3 [out.mp4] [--frames 5,12.5]   (--frames = stills only, for checks)

Timing follows the Charon take (assets/audio/tts_zeus/level3_Charon.json); set VOICE = None for a draft with
estimated timing and subtitles.
"""
import json
import math
import pathlib
import sys

import cairo
import numpy as np

from cinecode import hud, levelkit as K, env as E, audio as A
from cinecode.chibi import (set_clock, Chibi, Pose, INK, glow, prop_cup, prop_sickle, prop_bolt, prop_trident,
                            prop_torch, _fs, _smooth, _ell, _limb, _src, _sparkle, _poly)
from cinecode.core import W, H, hexc, mix, clamp, ease_out, ease_io, ease_in, back_out, shake
from episodes.zeus.cast import CAST
from episodes.zeus.hook import (cam, cached, flash, vignette, _vg, _column, paint_set, ambience_front as palace_front,
                                LAST_SET, set_palace, stone_bundle, kronos_mouth, silhouette, MUSIC)
from episodes.zeus.hud_preview import chibi_portrait, stone_icon

VOICE = "assets/audio/tts_zeus/level3_Charon.wav"   # None -> draft with estimated timing + subtitles
TAKE = json.loads(pathlib.Path(VOICE).with_suffix(".json").read_text()) if VOICE else None
BATTLE = "assets/audio/music/battle_dark_wizards.ogg"
LINES = [
    ("k1", "You can't beat Kronos in a fight. Not yet. You need a plan. And a smart friend."),
    ("k2", "Her name is Metis. The cleverest Titan alive."),
    ("k3", "She mixes a drink. Honey, wine... and something very bitter."),
    ("l1", "You sneak into your father's hall dressed as a servant."),
    ("l2", "Does he recognize you? He doesn't even look at you. Just like he never looked at that stone."),
    ("l3", "He drinks. Then he starts to choke."),
    ("m1", "The first thing he throws up... is the stone."),
    ("m2", "Then Poseidon. Hades. Hera. Demeter. Hestia. Fully grown. And very angry."),
    ("m3", "For the first time in your life, you have a family."),
    ("n1", "The stone lands at Delphi. People will call it the navel of the world."),
    ("n2", "You can still see it there today."),
    ("n3", "And Kronos? He wipes his mouth, and calls every Titan to war."),
]
CARD = K.HEAD + 0.3
N = K.Narration(LINES, lead=CARD - 0.3, measured=TAKE,
                pause_after={"k1": 0.3, "k3": 0.5, "l2": 0.3, "l3": 0.7, "m1": 0.6, "m2": 0.6, "m3": 0.9,
                             "n1": 0.3, "n2": 0.5})
V, word_t = N.V, N.word_t
END = N.end() + K.TAIL


def _tk(key, fallback):
    """A beat measured in the take (if we have it), else the estimate."""
    if TAKE and key in TAKE:
        v = TAKE[key]
        return [N.take_t(x) for x in v] if isinstance(v, list) else N.take_t(v)
    return fallback


SHOT_LINES = [("plan", "k1"), ("metis", "k2"), ("brew", "k3"), ("sneak", "l1"), ("pour", "l2"), ("choke", "l3"),
              ("stone", "m1"), ("five", "m2"), ("family", "m3"), ("delphi", "n1"), ("today", "n2"), ("war", "n3")]
SHOTS = [("card", 0.0)] + [(nm, 0.0 if i == 0 else V(k) - 0.3) for i, (nm, k) in enumerate(SHOT_LINES)]
T0 = dict(SHOTS)

ITEMS = _tk("_k3_items", [word_t("k3", 4), word_t("k3", 5), word_t("k3", 7)])   # honey, wine, the bitter thing
DRINK = V("l3") + 0.15
CHOKE = _tk("_choke", word_t("l3", 2))
HEAVE = word_t("m1", 4)                                                          # "...throws up"
STONE = _tk("_stone", word_t("m1", 7))                                           # "...is the stone."
SIBS = ["poseidon", "hades", "hera", "demeter", "hestia"]
SIB_OUT = [t - 0.1 for t in _tk("_m2_names", [word_t("m2", 1 + i) for i in range(5)])]
ANGRY = word_t("m2", 8)
LAND = word_t("n1", 3)                                                           # "...lands at Delphi"
WIPE = word_t("n3", 2)
CALL = word_t("n3", 7)
GREEN = hexc("#7ee08a")


# ====================================================================== sets (static, cached) + ambience
def set_othrys(cr):
    E.sky(cr, [(0, "#160d2a"), (0.4, "#45204a"), (0.72, "#b2434a"), (0.9, "#f08a4a")], H * 0.72)
    glow(cr, 1380, 330, 520, hexc("#ff5a3a"), 0.35)
    E.range_(cr, H * 0.64, 140, 3, "#3d2240", top_col="#5a3050", peaks=6)
    # Mount Othrys with the Titans' hall on top
    _smooth(cr, [(900, H * 0.7), (1150, 420), (1290, 300), (1470, 300), (1620, 430), (1900, H * 0.7)], close=True, k=0.3)
    _fs(cr, _vg(290, H * 0.7, hexc("#2a1530"), hexc("#1a0d22")), 0)
    cr.rectangle(1270, 210, 220, 96)
    _src(cr, hexc("#160a1c"))
    cr.fill()
    _smooth(cr, [(1250, 214), (1380, 150), (1510, 214)], close=True, k=0.1)
    cr.fill()
    for k in range(5):
        cr.rectangle(1292 + k * 40, 236, 16, 50)
        _src(cr, hexc("#ff9a3a"), 0.85)
        cr.fill()
    glow(cr, 1380, 260, 140, hexc("#ff7a2a"), 0.5)
    E.haze(cr, H * 0.56, H * 0.72, "#b2434a", 0.35)
    # our ridge
    _smooth(cr, [(-20, H), (-20, 760), (300, 720), (620, 780), (900, 880), (1200, 960), (1940, 1000), (1940, H)],
            close=True, k=0.4)
    _fs(cr, _vg(720, H, hexc("#3a2a3a"), hexc("#140c18")), 0)
    E.grass(cr, 740, 1000, 60, col="#2a1f30", seed=4, h=30, x0=0, x1=1000)
    E.rock(cr, 760, 900, 1.1, col="#4a3a4a", seed=2)


def set_grove(cr):
    E.sky(cr, [(0, "#070b22"), (0.55, "#18234e"), (1, "#2d3a6a")], H * 0.72)
    glow(cr, 1560, 190, 260, hexc("#cfe0ff"), 0.4)
    cr.arc(1560, 190, 62, 0, 2 * math.pi)
    _src(cr, hexc("#eef4ff"))
    cr.fill()
    E.range_(cr, H * 0.66, 120, 8, "#1b2244", top_col="#27305a", peaks=5)
    E.haze(cr, H * 0.58, H * 0.72, "#3a4a8a", 0.3)
    cr.rectangle(0, H * 0.7, W, H)
    cr.set_source(_vg(H * 0.7, H, hexc("#1e3a2e"), hexc("#0a1510")))
    cr.fill()
    for x, s, sd in ((140, 1.5, 1), (520, 1.0, 3), (1420, 1.1, 5), (1800, 1.6, 7)):
        E.olive(cr, x, 790, s, leaf="#2f4a3a", seed=sd)
    E.grass(cr, 760, H, 120, col="#16301f", seed=9, h=28)
    E.flowers(cr, 840, 1060, 30, seed=3, cols=("#cdb4db", "#9fd3ff", "#ffffff"), s=0.8)
    for x, sd in ((380, 1), (1650, 4)):
        E.rock(cr, x, 1000, 1.2, col="#3a4252", seed=sd, moss="#2f5a3a")
    # the branch the owl sits on
    _limb(cr, [(-20, 380), (200, 400), (380, 430)], 22, hexc("#3a2a20"), 5)


def _temple(cr, x, base, w, h, cols, roof="#ffc93a", marble="#f4efe4", shade_="#c9bfae"):
    """A marble temple on the summit: steps, columns, gilded pediment."""
    for k in range(3):
        cr.rectangle(x - w / 2 - 18 + k * 9, base - 12 * (k + 1), w + 36 - k * 18, 12)
        _fs(cr, hexc(shade_ if k % 2 else marble), 3)
    top = base - 36 - h
    for i in range(cols):
        cx_ = x - w / 2 + 12 + i * (w - 24) / (cols - 1)
        cr.rectangle(cx_ - 7, top, 14, h)
        _fs(cr, _vg(top, top + h, hexc(marble), hexc(shade_)), 2.5)
    cr.rectangle(x - w / 2 - 6, top - 16, w + 12, 16)
    _fs(cr, hexc(marble), 3)
    _poly(cr, [(x - w / 2 - 14, top - 16), (x, top - 16 - h * 0.38), (x + w / 2 + 14, top - 16)])
    _fs(cr, _vg(top - 16 - h * 0.38, top - 16, hexc("#fff1a8"), hexc(roof)), 3)
    cr.arc(x, top - 16 - h * 0.38, 7, 0, 2 * math.pi)
    _fs(cr, hexc("#fff6c8"), 2)


def set_dawn(cr):
    """Mount Olympus in a storm: black clouds all round, one shaft of sun on the gods' golden halls."""
    E.sky(cr, [(0, "#0c0f1e"), (0.35, "#1f2640"), (0.62, "#39405a"), (0.8, "#4a4a60")], H * 0.8)
    for (x, y, rx, ry) in ((260, 120, 340, 90), (1660, 140, 360, 96), (700, 60, 300, 70), (1250, 50, 320, 70)):
        E.cloud(cr, x, y, rx, ry, lit="#3a4260", shade_col="#141828", outline=0)
    E.range_(cr, H * 0.68, 120, 11, "#232a3e", top_col="#2f3850", peaks=7, snow="#8a94b0")
    E.haze(cr, H * 0.5, H * 0.7, "#5a6280", 0.4)
    # the break in the clouds over the summit
    glow(cr, 960, 160, 420, hexc("#ffe7a8"), 0.55)
    glow(cr, 960, 200, 200, hexc("#fff6d8"), 0.7)
    _smooth(cr, [(260, H * 0.78), (520, 560), (700, 420), (820, 300), (900, 245), (1020, 245), (1110, 300),
                 (1230, 410), (1420, 560), (1680, H * 0.78)], close=True, k=0.35)
    _fs(cr, _vg(240, H * 0.78, hexc("#5a5a72"), hexc("#20222e")), 0)
    _smooth(cr, [(780, 330), (860, 262), (900, 245), (1020, 245), (1070, 268), (1150, 340), (1080, 360), (1010, 320),
                 (960, 350), (900, 318), (840, 352)], close=True, k=0.3)
    _fs(cr, hexc("#e8ecf4"), 0)
    for (x, y, s_) in ((620, 470, 0.9), (1300, 470, 0.9)):
        _smooth(cr, [(x - 160 * s_, y + 80), (x, y - 60 * s_), (x + 160 * s_, y + 80)], close=True, k=0.3)
        _fs(cr, _vg(y - 60, y + 80, hexc("#4a4c62"), hexc("#262836")), 0)
    # halls: a great temple on the peak, smaller ones on the shoulders, stairs between
    _temple(cr, 960, 250, 230, 96, 8)
    _temple(cr, 800, 316, 110, 54, 5)
    _temple(cr, 1120, 316, 110, 54, 5)
    _temple(cr, 620, 420, 90, 44, 4, roof="#ffd166")
    _temple(cr, 1300, 420, 90, 44, 4, roof="#ffd166")
    for (x0, y0, x1, y1) in ((690, 410, 770, 318), (1230, 410, 1150, 318)):
        for k in range(9):
            q = k / 8
            cr.rectangle(x0 + (x1 - x0) * q - 10, y0 + (y1 - y0) * q, 20, 4)
            _src(cr, hexc("#f4efe4"), 0.9)
            cr.fill()
    for x in (840, 1080):                       # golden banners
        _poly(cr, [(x, 140), (x + 26, 150), (x, 160)])
        _fs(cr, hexc("#ffc93a"), 2)
        _limb(cr, [(x, 200), (x, 136)], 4, hexc("#f4efe4"), 1.5)
    # storm clouds churning round the mountain's waist
    for (x, y, rx, ry) in ((200, 560, 260, 50), (560, 590, 300, 56), (960, 600, 320, 60), (1360, 590, 300, 56),
                           (1720, 560, 260, 50)):
        E.cloud(cr, x, y, rx, ry, lit="#4a5270", shade_col="#1c2030", outline=0)
    E.haze(cr, H * 0.6, H * 0.8, "#2a3048", 0.45)
    # a bare rocky ledge
    _smooth(cr, [(-20, H), (-20, 870), (400, 845), (960, 835), (1500, 850), (1940, 870), (1940, H)], close=True, k=0.4)
    _fs(cr, _vg(835, H, hexc("#4a4a54"), hexc("#16161c")), 0)
    for x, sd in ((120, 3), (330, 5), (1600, 7), (1820, 9)):
        E.rock(cr, x, 930, 1.3, col="#5a5a66", seed=sd)
    E.grass(cr, 845, H, 70, col="#3a4a30", seed=2, h=26)


def set_delphi(cr):
    E.sky(cr, [(0, "#4a8fd8"), (0.6, "#9fd0f0"), (1, "#e8f4ff")], H * 0.7)
    for (x, y, rx, ry) in ((300, 180, 200, 40), (1200, 140, 260, 46)):
        E.cloud(cr, x, y, rx, ry)
    # Parnassus: the pink-grey cliffs behind Delphi
    E.range_(cr, H * 0.6, 300, 21, "#b89a8a", top_col="#d8c0b0", peaks=4, rough=0.7)
    E.haze(cr, H * 0.45, H * 0.65, "#e8f4ff", 0.35)
    E.range_(cr, H * 0.68, 120, 22, "#8aa06a", top_col="#a8b87a", peaks=6)
    cr.rectangle(0, H * 0.7, W, H)
    cr.set_source(_vg(H * 0.7, H, hexc("#c9b48a"), hexc("#8a7450")))
    cr.fill()
    # the temple ruins: a platform and a few standing columns
    cr.rectangle(980, 690, 760, 50)
    _fs(cr, _vg(690, 740, hexc("#e0d4bc"), hexc("#a8987a")), 4)
    for k, (x, h) in enumerate(((1020, 300), (1120, 300), (1220, 300), (1320, 180), (1520, 90), (1640, 250))):
        _column(cr, x, 70, 690 - h, 690, "#d8ccb4")
    for x in (300, 1800):
        E.cypress(cr, x, 760, 260)
    E.olive(cr, 620, 760, 1.0, seed=4)
    E.grass(cr, 760, H, 60, col="#8a9a4a", seed=5, h=22)
    for x, sd in ((200, 2), (1500, 6)):
        E.rock(cr, x, 1010, 1.0, col="#b8a88a", seed=sd)


SHOT_KIND = {"card": "othrys", "plan": "othrys", "metis": "grove", "brew": "grove", "family": "dawn",
             "today": "delphi"}


def ambience_back(cr, kind, T):
    if kind == "othrys":
        E.drifting_clouds(cr, T, [(300, 160, 200, 40, 9), (1000, 110, 260, 46, 6)], lit="#e0708a",
                          shade_col="#5a2a4a", a=0.8)
        E.birds(cr, T, n=4, y=240, seed=6, col=(0.1, 0.03, 0.1, 0.8), scale=0.8)
    elif kind == "grove":
        E.twinkle(cr, T, n=60, box=(0, 0, W, H * 0.6))
        E.shooting_star(cr, T, period=6.0, seed=3)
    elif kind == "dawn":
        E.drifting_clouds(cr, T, [(300, 240, 260, 50, 22), (1200, 200, 300, 56, 16), (1700, 300, 220, 44, 26)],
                          lit="#3a4260", shade_col="#141828", a=0.9)
        for at, x, sd in STORM_BOLTS:            # distant lightning
            u = T - at
            if 0 <= u < 0.35:
                sky_bolt(cr, x, 40, 520, sd, 1 - u / 0.35)
        E.god_rays(cr, 960, 60, math.pi / 2, 0.9, 700, T, col="#fff3c4", a=0.28, n=7)
        for k in range(14):                  # the halls glitter
            ph = (T * 0.8 + k * 0.37) % 1
            if ph < 0.25:
                _sparkle(cr, 620 + (k * 97) % 700, 150 + (k * 53) % 290, 10 * math.sin(ph / 0.25 * math.pi),
                         (1, 0.97, 0.8, 0.95))
        E.birds(cr, T, n=6, y=330, seed=4, col=(1, 1, 1, 0.85), scale=0.7)
    elif kind == "delphi":
        E.drifting_clouds(cr, T, [(500, 120, 180, 40, 10), (1600, 200, 220, 44, 7)])
        E.birds(cr, T, n=3, y=260, seed=9, scale=0.7)


def ambience_front(cr, kind, T):
    if kind == "othrys":
        E.embers(cr, T, n=24, box=(0, 400, W, 680), col="#ff9a5a")
        E.grade(cr, "#ff6a4a", 0.15)
        E.vignette(cr, 0.5)
    elif kind == "grove":
        E.fireflies(cr, T, n=26, box=(0, 500, W, 500))
        E.grade(cr, "#5a7aff", 0.12)
        E.vignette(cr, 0.55)
    elif kind == "dawn":
        wind_streaks(cr, T)
        E.motes(cr, T, n=24, box=(0, 300, W, 700), col="#fff3c4", a=0.4)
        E.grade(cr, "#4a6aff", 0.16)
        E.vignette(cr, 0.6)
        for at, x, sd in STORM_BOLTS:            # the whole sky lights up
            u = T - at
            if 0 <= u < 0.3:
                cr.set_source_rgba(0.85, 0.9, 1, 0.35 * (1 - u / 0.3) * (1 if u < 0.06 or u > 0.12 else 0.4))
                cr.paint()
    elif kind == "delphi":
        E.motes(cr, T, n=20, box=(0, 300, W, 700), col="#ffffff", a=0.3, size=2.5, rise=6)
        E.grade(cr, "#fff3c4", 0.12)
        E.vignette(cr, 0.3)


def sky_bolt(cr, x, y, length, seed, a):
    rng = np.random.default_rng(seed)
    pts, px, py = [(x, y)], x, y
    while py < y + length:
        px += rng.uniform(-40, 40)
        py += rng.uniform(30, 60)
        pts.append((px, py))
    for w, col, al in ((16, (0.6, 0.75, 1), 0.35), (5, (1, 1, 1), 1.0)):
        cr.move_to(*pts[0])
        for q in pts[1:]:
            cr.line_to(*q)
        cr.set_line_width(w)
        cr.set_line_join(cairo.LINE_JOIN_ROUND)
        _src(cr, (*col, al * a))
        cr.stroke()
    glow(cr, x, y + length * 0.3, 260, hexc("#a8c4ff"), 0.5 * a)


def wind_streaks(cr, T, n=16):
    rng = np.random.default_rng(14)
    for k in range(n):
        y0, sp, ph = rng.uniform(150, 1000), rng.uniform(900, 1500), rng.random()
        x = (T * sp + ph * (W + 600)) % (W + 600) - 300
        y = y0 + 20 * math.sin(T * 2 + k)
        cr.move_to(x, y)
        cr.curve_to(x - 60, y + 6, x - 120, y - 6, x - 200, y + 4)
        cr.set_line_width(2.5)
        _src(cr, (0.85, 0.9, 1, 0.25))
        cr.stroke()


def bg(cr, name, setfn, T):
    cr.set_source_surface(cached(name, setfn), 0, 0)
    cr.paint()
    ambience_back(cr, name, T)


def palace(cr):
    paint_set(cr, "throne", lambda c: set_palace(c, throne=True))


# ====================================================================== little drawings
def owl(cr, x, y, s, T):
    cr.save()
    cr.translate(x, y)
    cr.scale(s, s)
    _ell(cr, 0, 0, 48, 62)
    _fs(cr, _vg(-62, 62, hexc("#9a7a5a"), hexc("#5a4030")), 5)
    for sx in (-1, 1):
        _ell(cr, sx * 40, 8, 18, 44, sx * 0.2)
        _fs(cr, hexc("#6a4a32"), 4)
    cr.save()
    cr.rotate(0.25 * math.sin(T * 0.9) * (math.sin(T * 0.37) > 0.3))
    _ell(cr, 0, -58, 46, 38)
    _fs(cr, hexc("#8a6a4a"), 5)
    for sx in (-1, 1):
        _smooth(cr, [(sx * 26, -86), (sx * 40, -112), (sx * 42, -80)], k=0.2)
        _fs(cr, hexc("#8a6a4a"), 4)
        _ell(cr, sx * 20, -58, 19, 19)
        _fs(cr, hexc("#efe2c4"), 3)
        blink = (T * 0.7 + 0.3) % 3.3 < 0.12
        if blink:
            cr.move_to(sx * 20 - 12, -58)
            cr.line_to(sx * 20 + 12, -58)
            _src(cr, INK)
            cr.set_line_width(4)
            cr.stroke()
        else:
            _ell(cr, sx * 20, -58, 12, 12)
            _fs(cr, hexc("#ffc93a"), 2)
            _ell(cr, sx * 20, -58, 6, 6)
            _fs(cr, INK, 0)
    _smooth(cr, [(-7, -48), (7, -48), (0, -34)], k=0.1)
    _fs(cr, hexc("#e0a030"), 3)
    cr.restore()
    for sx in (-1, 1):
        _limb(cr, [(sx * 14, 58), (sx * 16, 70)], 8, hexc("#e0a030"), 3)
    cr.restore()


def cauldron(cr, x, y, s, T, liquid, glow_a=0.6):
    cr.save()
    cr.translate(x, y)
    cr.scale(s, s)
    # logs + fire
    for a in (-0.35, 0.35):
        cr.save()
        cr.translate(0, 150)
        cr.rotate(a)
        cr.rectangle(-150, -16, 300, 32)
        _fs(cr, hexc("#5a3a22"), 4)
        cr.restore()
    for k, dx in enumerate((-90, -30, 30, 90)):
        E.torch_flame(cr, dx, 140, T, 1.4, seed=k * 3)
    glow(cr, 0, 120, 220, hexc("#ff8a2a"), 0.45)
    # pot
    _smooth(cr, [(-190, -40), (190, -40), (210, 30), (160, 120), (0, 150), (-160, 120), (-210, 30)], k=0.45)
    _fs(cr, _vg(-40, 150, hexc("#5a4a3a"), hexc("#1a1410")), 6)
    _ell(cr, -90, 20, 30, 60, 0.3)
    _src(cr, (1, 0.8, 0.5, 0.12))
    cr.fill()
    # liquid surface + rim
    glow(cr, 0, -50, 260, liquid, glow_a)
    _ell(cr, 0, -44, 186, 36)
    _fs(cr, liquid, 0)
    rng = np.random.default_rng(3)
    for k in range(9):
        bx = rng.uniform(-150, 150)
        q = (T * rng.uniform(0.9, 1.6) + rng.random()) % 1
        r = 6 + 16 * q
        by = -44 + rng.uniform(-18, 14)
        _ell(cr, bx, by - r * 0.4, r, r * 0.75)
        _src(cr, mix(liquid, hexc("#ffffff"), 0.4), 0.9 * (1 - q ** 3))
        cr.set_line_width(3)
        cr.stroke()
    cr.set_line_width(14)
    _ell(cr, 0, -44, 196, 40)
    _src(cr, INK)
    cr.stroke()
    _ell(cr, 0, -44, 196, 40)
    cr.set_line_width(8)
    _src(cr, hexc("#7a6a58"))
    cr.stroke()
    cr.restore()


def jar(cr, x, y, s, rot, col, body="#e8c27a", wine=False):
    """A small honey pot (or wine jug) that tips over the cauldron."""
    cr.save()
    cr.translate(x, y)
    cr.rotate(rot)
    cr.scale(s, s)
    if wine:
        _smooth(cr, [(-22, -70), (22, -70), (26, -40), (54, 0), (40, 60), (0, 74), (-40, 60), (-54, 0), (-26, -40)],
                k=0.4)
        _fs(cr, _vg(-70, 74, hexc("#d0743a"), hexc("#8a3a1a")), 5)
        cr.rectangle(-44, -6, 88, 14)
        _src(cr, INK, 0.75)
        cr.fill()
        for sx in (-1, 1):
            _limb(cr, [(sx * 24, -56), (sx * 52, -46), (sx * 44, -12)], 8, hexc("#b0562a"), 4)
    else:
        _smooth(cr, [(-34, -40), (34, -40), (52, 10), (40, 50), (-40, 50), (-52, 10)], k=0.4)
        _fs(cr, _vg(-40, 50, hexc(body), hexc("#a8742a")), 5)
        cr.rectangle(-40, -52, 80, 16)
        _fs(cr, hexc("#d9a33a"), 4)
        _ell(cr, 0, -40, 34, 8)
        _fs(cr, col, 3)
    cr.restore()


def herbs(cr, x, y, s, rot):
    cr.save()
    cr.translate(x, y)
    cr.rotate(rot)
    cr.scale(s, s)
    for k in range(6):
        a = -0.9 + k * 0.36
        _ell(cr, math.sin(a) * 40, -math.cos(a) * 40, 12, 30, a)
        _fs(cr, hexc(["#2f5a2a", "#3f6a2f", "#24461f"][k % 3]), 3)
    for k in range(5):
        _ell(cr, -30 + k * 15, -70 - (k % 2) * 12, 9, 9)
        _fs(cr, hexc("#5a2a7a"), 3)
    _limb(cr, [(0, 0), (0, 40)], 10, hexc("#6a5a3a"), 3)
    cr.rectangle(-14, 6, 28, 12)
    _fs(cr, hexc("#c0392b"), 3)
    cr.restore()


def stream(cr, x0, y0, x1, y1, col, w=10, t=0.0, a=1.0):
    cr.move_to(x0, y0)
    cr.curve_to(x0 + (x1 - x0) * 0.2, y0 + 20, x1, y0 + (y1 - y0) * 0.4, x1, y1)
    cr.set_line_width(w)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    _src(cr, col, a)
    cr.stroke()
    for k in range(3):
        q = (t * 2.5 + k / 3) % 1
        cr.arc(x1 + 10 * math.sin(k * 3 + t * 8), y1 - 4 - 18 * math.sin(q * math.pi), 4, 0, 2 * math.pi)
        _src(cr, col, a * (1 - q))
        cr.fill()


def servant_jug(cr, x, y, s, rot):
    """The wine jug the disguised Zeus carries; returns the spout tip in world coordinates."""
    jar(cr, x, y, s, rot, None, wine=True)
    tip = (0, -74 * s)
    return (x + tip[0] * math.cos(rot) - tip[1] * math.sin(rot), y + tip[0] * math.sin(rot) + tip[1] * math.cos(rot))


def big_stone(cr, x, y, s, rot, slime=1.0):
    cr.save()
    cr.translate(x, y)
    cr.rotate(rot)
    cr.scale(s, s)
    pts = [(-1.0, 0.1), (-0.8, -0.55), (-0.2, -0.85), (0.55, -0.7), (1.0, -0.1), (0.85, 0.55), (0.1, 0.8),
           (-0.65, 0.65)]
    _smooth(cr, [(px * 90, py * 90) for px, py in pts], k=0.35)
    _fs(cr, _vg(-80, 80, hexc("#b0b4ba"), hexc("#5a5e66")), 6)
    for (px, py, r) in ((-30, -20, 10), (25, 15, 7), (40, -35, 6)):
        _ell(cr, px, py, r, r * 0.7)
        _src(cr, INK, 0.25)
        cr.fill()
    if slime > 0:
        for (px, py, rx) in ((-50, -50, 26), (30, -62, 20), (60, 20, 16)):
            _ell(cr, px, py, rx, rx * 0.45, 0.3)
            _src(cr, GREEN, 0.75 * slime)
            cr.fill()
        _ell(cr, -30, -45, 16, 8, -0.4)
        _src(cr, (1, 1, 1, 0.7))
        cr.fill()
    cr.restore()


def speed_lines(cr, x, y, ang, n=7, length=260, a=0.8, col=(1, 1, 1)):
    for k in range(n):
        off = (k - n / 2) * 22
        dx, dy = math.cos(ang), math.sin(ang)
        px, py = x - dy * off, y + dx * off
        L = length * (0.6 + 0.4 * ((k * 37) % 10) / 10)
        cr.move_to(px - dx * 40, py - dy * 40)
        cr.line_to(px - dx * L, py - dy * L)
        _src(cr, (*col, a))
        cr.set_line_width(5)
        cr.stroke()


def puke_bubbles(cr, x, y, t, a):
    for k in range(8):
        q = (t * 1.4 + k / 8) % 1
        bx = x + 40 * math.sin(k * 2.1 + t * 2) + (k - 4) * 12
        by = y - 160 * q
        cr.arc(bx, by, 8 + 10 * q, 0, 2 * math.pi)
        _src(cr, GREEN, a * (1 - q) * 0.8)
        cr.fill()


def dust(cr, x, y, t, a=1.0, n=10, w=1.0):
    if not 0 <= t < 0.9:
        return
    for k in range(n):
        ang = math.pi + k / (n - 1) * math.pi
        r = (40 + 160 * ease_out(t / 0.9)) * w
        _ell(cr, x + math.cos(ang) * r, y + math.sin(ang) * r * 0.25, 30 * (1 - t), 20 * (1 - t))
        _src(cr, (0.85, 0.8, 0.75, a * 0.7 * (1 - t / 0.9)))
        cr.fill()


def omphalos(cr, x, y, s, glow_a=0.0):
    cr.save()
    cr.translate(x, y)
    cr.scale(s, s)
    if glow_a > 0:
        glow(cr, 0, -110, 240, hexc("#fff3c4"), glow_a)
    cr.rectangle(-150, -20, 300, 60)
    _fs(cr, _vg(-20, 40, hexc("#d8ccb4"), hexc("#9a8a6a")), 5)
    path = [(-120, -20), (-118, -120), (-70, -200), (0, -220), (70, -200), (118, -120), (120, -20)]
    _smooth(cr, path, close=True, k=0.35)
    _fs(cr, _vg(-220, -20, hexc("#d8d0c0"), hexc("#8a8270")), 6)
    cr.save()
    _smooth(cr, path, close=True, k=0.35)
    cr.clip()
    _src(cr, INK, 0.35)
    cr.set_line_width(4)
    for k in range(-8, 9):
        cr.move_to(k * 34 - 120, -20)
        cr.line_to(k * 34 + 120, -240)
        cr.move_to(k * 34 + 120, -20)
        cr.line_to(k * 34 - 120, -240)
    cr.stroke()
    _ell(cr, -50, -150, 24, 50, 0.3)
    _src(cr, (1, 1, 1, 0.25))
    cr.fill()
    cr.restore()
    cr.restore()


def servant():
    return CAST["zeus_young"].but(outfit="chiton", cloth=hexc("#cbb894"), cloth2=hexc("#8a6a3a"),
                                  extras=("bare_arms",))


def sick_kronos(k):
    sp = CAST["kronos"]
    return sp.but(skin=mix(sp.skin, hexc("#8ab070"), 0.55 * k)) if k > 0 else sp


# ====================================================================== shots
def shot_card(cr, t, T):
    bg(cr, "othrys", set_othrys, T)


def shot_plan(cr, t, T):             # k1: you can't beat Kronos in a fight. Not yet. A plan, and a smart friend.
    bg(cr, "othrys", set_othrys, T)
    cr.save()
    cam(cr, 1.05 + 0.08 * ease_io(t / 6), 760, 620)
    noyet = T > word_t("k1", 7)
    Chibi(CAST["zeus_young"]).draw(cr, Pose(x=520, y=1000, s=1.4, expr="determined" if not noyet else "angry",
                                            arm_l=(20, 15), arm_r=(25, 20) if not noyet else (60, -40),
                                            turn=0.35, look=(0.8, -0.4), head_tilt=-4))
    cr.restore()


def shot_metis(cr, t, T):            # k2: Metis, the cleverest Titan alive
    bg(cr, "grove", set_grove, T)
    owl(cr, 300, 330, 0.9, T)
    cr.save()
    cam(cr, 1.08 + 0.06 * ease_io(t / 4), 960, 620)
    p = ease_out(clamp(t / 0.9))
    Chibi(CAST["metis"]).draw(cr, Pose(x=1180 - 120 * (1 - p), y=1000, s=1.5, expr="sly", arm_l=(20, 15),
                                       arm_r=(95, -60), turn=-0.2, look=(-0.5, 0.1)))
    # a little orb of light above her hand: her cleverness
    glow(cr, 1000, 610, 80, hexc("#cfe7ff"), 0.8)
    for k in range(5):
        a = T * 2 + k * 1.26
        _sparkle(cr, 1000 + 46 * math.cos(a), 610 + 30 * math.sin(a), 9, (1, 1, 0.85, 0.9))
    Chibi(CAST["zeus_young"]).draw(cr, Pose(x=520, y=1010, s=1.35, expr="neutral" if t < 1.5 else "happy",
                                            arm_l=(20, 15), arm_r=(20, 15), turn=0.3, look=(0.7, 0)))
    cr.restore()


LIQ = [hexc("#6ab4d8"), hexc("#e8c05a"), hexc("#b0506a"), GREEN]


def liquid_at(T):
    col = LIQ[0]
    for i, t in enumerate(ITEMS):
        col = mix(col, LIQ[i + 1], clamp((T - t - 0.4) / 0.5))
    return col


def shot_brew(cr, t, T):             # k3: honey, wine... and something very bitter
    bg(cr, "grove", set_grove, T)
    cr.save()
    cam(cr, 1.12, 900, 640)
    stir = T * 3.2
    J = Chibi(CAST["metis"]).draw(cr, Pose(x=1280, y=1000, s=1.4, expr="sly", arm_l=(70 + 10 * math.sin(stir), -40),
                                           arm_r=(25, 15), turn=-0.25, look=(-0.7, 0.4)))
    hx, hy = J["hand_l"]
    hx, hy = 1280 + hx * 1.4, 1000 + hy * 1.4
    cx_, cy_ = 820, 820
    liq = liquid_at(T)
    cauldron(cr, cx_, cy_, 1.0, T, liq, glow_a=0.5 + 0.3 * clamp((T - ITEMS[2] - 0.4) / 0.5))
    # the ladle, from her hand into the pot, stirring
    lx, ly = cx_ + 90 * math.cos(stir), cy_ - 44 + 16 * math.sin(stir)
    _limb(cr, [(hx, hy), (lx, ly - 10)], 12, hexc("#8a5a32"), 5)
    # ingredients: tip in, pour, splash
    for i, (tt, kind) in enumerate(zip(ITEMS, ("honey", "wine", "bitter"))):
        u = T - (tt - 0.5)
        if not 0 <= u < 1.6:
            continue
        a = clamp(u / 0.25) * clamp((1.6 - u) / 0.3)
        if kind == "bitter":
            fy = cy_ - 420 + 380 * ease_in(clamp(u / 0.55))
            if u < 0.6:
                herbs(cr, cx_ - 20, fy, 1.0, 0.4 * u)
            else:
                k = (u - 0.6) / 1.0
                for j in range(6):
                    _ell(cr, cx_ - 60 + j * 24, cy_ - 80 - 160 * k - 20 * (j % 2), 40 + 40 * k, 30 + 30 * k)
                    _src(cr, (0.18, 0.25, 0.15, 0.55 * (1 - k)))
                    cr.fill()
        else:
            jx, jy = cx_ - 70 + 140 * i, cy_ - 320
            tip = ease_out(clamp(u / 0.4)) * (1.9 if i == 0 else -1.9)
            jar(cr, jx, jy, 1.0, tip, LIQ[i + 1], wine=(kind == "wine"))
            if 0.35 < u < 1.3:
                sx = jx + (40 if i == 0 else -40)
                stream(cr, sx, jy + 6, cx_ - 20 + 40 * i, cy_ - 46, LIQ[i + 1], w=12, t=T, a=a)
    cr.restore()


def shot_sneak(cr, t, T):            # l1: you sneak into the hall dressed as a servant
    palace(cr)
    cr.save()
    cam(cr, 1.0 + 0.05 * ease_io(t / 3), 960, 600)
    Chibi(CAST["kronos"]).draw(cr, Pose(x=1180, y=960, s=1.45, expr="smug", hold_r=prop_cup(drink=hexc("#b0506a")),
                                        arm_l=(30, 30), arm_r=(60, -50), look=(0.6, -0.5), head_tilt=6))
    p = clamp(t / 2.6)
    x = 220 + 520 * ease_io(p)
    step = math.sin(t * 7) * (p < 1)
    J = Chibi(servant()).draw(cr, Pose(x=x, y=1010, s=1.25, expr="determined", arm_l=(20, 15), arm_r=(150, -150),
                                       look=(0.6, 0.4), head_tilt=8, lean=6, stride=step * 0.7, bob=abs(step) * 6))
    hx, hy = J["hand_r"]
    jar(cr, x + hx * 1.25 + 10, 1010 + hy * 1.25 - 50, 1.0, 0.15, None, wine=True)
    cr.restore()


def shot_pour(cr, t, T):             # l2: he doesn't even look at you
    palace(cr)
    cr.save()
    cam(cr, 1.3, 980, 640)
    kx, ky, ks = 1240, 1010, 1.6
    J = Chibi(CAST["kronos"]).draw(cr, Pose(x=kx, y=ky, s=ks, expr="smug", hold_l=prop_cup(drink=hexc("#b0506a")),
                                            arm_l=(70, -60), arm_r=(30, 30), look=(0.7, -0.6), head_tilt=10))
    cx_, cy_ = J["hand_l"]
    cup_x, cup_y = kx + cx_ * ks, ky + (cy_ - 48) * ks
    zx = 700
    pour = ease_io(clamp((t - 0.6) / 0.6)) * (1 - ease_io(clamp((T - (V("l2", 1) - 0.4)) / 0.5)))
    Z = Chibi(servant()).draw(cr, Pose(x=zx, y=1010, s=1.3, expr="determined", arm_l=(20, 15),
                                       arm_r=(80 + 30 * pour, -40), look=(0.7, -0.3), turn=0.3, head_tilt=6))
    hx, hy = Z["hand_r"]
    tip = servant_jug(cr, zx + hx * 1.3 + 30, 1010 + hy * 1.3 - 40, 1.0, 0.3 + 1.0 * pour)
    if pour > 0.6:
        stream(cr, tip[0], tip[1], cup_x, cup_y - 6, hexc("#b0506a"), w=9, t=T, a=clamp((pour - 0.6) / 0.2))
    cr.restore()
    # "just like he never looked at that stone": a sepia flashback
    fb = word_t("l2", 11)
    if T > fb:
        a = clamp((T - fb) / 0.3) * clamp((V("l2", 1) + 0.3 - T) / 0.3)
        cr.save()
        cr.push_group()
        hud.panel(cr, 1340, 190, 460, 330, border=hud.WHITE, step=6)
        cr.rectangle(1356, 206, 428, 298)
        cr.clip()
        cr.set_source_rgb(0.42, 0.3, 0.2)
        cr.paint()
        fs = 1.1
        _, my0 = kronos_mouth(0, 0, fs)
        fx, fy = 1500, 380 - my0
        Chibi(CAST["kronos"]).draw(cr, Pose(x=fx, y=fy, s=fs, expr="smug", blink=1.0, arm_l=(60, 40),
                                            arm_r=(20, 15), look=(0.8, -0.6)))
        mx, my = kronos_mouth(fx, fy, fs)
        stone_bundle(cr, mx + 160 - 90 * clamp((T - fb) / 1.2), my - 10, 0.5, 1.0)
        cr.set_source_rgba(0.75, 0.55, 0.3, 0.55)
        cr.set_operator(cairo.OPERATOR_MULTIPLY)
        cr.paint()
        cr.set_operator(cairo.OPERATOR_OVER)
        cr.reset_clip()
        hud.pixel_text(cr, "FLASHBACK", 1570, 478, 4, hud.WHITE, align="center")
        cr.pop_group_to_source()
        cr.paint_with_alpha(a)
        cr.restore()


def shot_choke(cr, t, T):            # l3: he drinks. Then he starts to choke.
    palace(cr)
    sick = clamp((T - CHOKE) / 1.2)
    cr.save()
    sx_, sy_ = shake(T, 14 * sick, 23) if sick > 0 else (0, 0)
    cam(cr, 1.55 + 0.15 * sick, 960, 520, sx_, sy_)
    kx, ky, ks = 960, 1060, 1.7
    if T < CHOKE:
        lift = ease_io(clamp((T - DRINK) / 0.5))
        J = Chibi(CAST["kronos"]).draw(cr, Pose(x=kx, y=ky, s=ks, expr="smug", blink=lift > 0.5,
                                                arm_l=(30 + 120 * lift, 30 - 160 * lift), arm_r=(30, 30),
                                                head_tilt=-10 * lift, look=(0.3, -0.5)))
        hx, hy = J["hand_l"]
        cr.save()
        cr.translate(kx + hx * ks, ky + hy * ks)
        cr.rotate(1.6 * lift)
        cr.scale(ks, ks)
        prop_cup(drink=hexc("#b0506a"))(cr, 0, 0, 0, CAST["kronos"], False)
        cr.restore()
    else:
        Chibi(sick_kronos(sick)).draw(cr, Pose(x=kx, y=ky, s=ks, expr="pain", arm_l=(160, -150), arm_r=(160, -150),
                                               head_tilt=8 * math.sin(T * 9), lean=4 * math.sin(T * 5)))
        mx, my = kronos_mouth(kx, ky, ks)
        puke_bubbles(cr, mx, my - 30, T, sick)
        # the cup falls and spills
        u = clamp((T - CHOKE) / 0.6)
        cr.save()
        cr.translate(kx - 260, ky - 520 + 500 * ease_in(u))
        cr.rotate(3 * u)
        cr.scale(ks, ks)
        prop_cup(drink=hexc("#b0506a"))(cr, 0, 0, 0, CAST["kronos"], False)
        cr.restore()
    cr.restore()
    if sick > 0:
        cr.set_source_rgba(0.3, 0.6, 0.2, 0.15 * sick * (0.7 + 0.3 * math.sin(T * 6)))
        cr.paint()


def heave(T, at, d=0.5):
    """0..1..0 pulse of a heave centred just before `at`."""
    u = (T - (at - d * 0.6)) / d
    return math.sin(clamp(u) * math.pi) if 0 <= u <= 1 else 0.0


def shot_stone(cr, t, T):            # m1: the first thing he throws up... is the stone
    palace(cr)
    h = max(heave(T, HEAVE + 0.4, 0.6), heave(T, STONE, 0.7))
    cr.save()
    sx_, sy_ = shake(T, 22 * clamp(1 - (T - STONE) / 0.6) if T > STONE else 6 * h, 11)
    cam(cr, 1.1, 960, 600, sx_, sy_)
    kx, ky, ks = 760, 1010, 1.6
    Chibi(sick_kronos(1.0)).draw(cr, Pose(x=kx, y=ky + 20 * h, s=ks, expr="furious" if h > 0.3 else "pain",
                                          arm_l=(90, -150), arm_r=(40, 20), lean=14 * h, head_tilt=-6 * h))
    mx, my = kronos_mouth(kx, ky + 20 * h, ks)
    u = (T - STONE) / 0.8
    if 0 <= u < 1:
        p = ease_in(u)
        x = mx + (W + 300 - mx) * p
        y = my - 500 * math.sin(p * math.pi * 0.7) - 200 * p
        speed_lines(cr, x, y, -0.5, a=0.8 * (1 - u))
        big_stone(cr, x, y, 1.1 - 0.3 * p, u * 9)
        for k in range(6):
            q = clamp(u * 1.5 - k * 0.08)
            cr.arc(mx + 60 * k * q, my - 30 + 120 * q * q - 60 * q, 10, 0, 2 * math.pi)
            _src(cr, GREEN, 0.8 * (1 - q))
            cr.fill()
    cr.restore()
    if 0 <= T - STONE < 0.15:
        flash(cr, 0.5 * (1 - (T - STONE) / 0.15))


SIB_X = [1690, 1490, 1290, 1090, 890]          # Poseidon flies farthest, Hestia lands nearest


def shot_five(cr, t, T):             # m2: Poseidon. Hades. Hera. Demeter. Hestia. Fully grown. Very angry.
    palace(cr)
    hv = max(heave(T, at) for at in SIB_OUT)
    cr.save()
    sx_, sy_ = shake(T, 8 * hv, 5)
    cam(cr, 1.0, 960, 560, sx_, sy_)
    kx, ky, ks = 430, 1010, 1.45
    Chibi(sick_kronos(1.0 - 0.5 * clamp((T - SIB_OUT[-1]) / 2))).draw(
        cr, Pose(x=kx, y=ky + 16 * hv, s=ks, expr="furious" if hv > 0.3 else "pain", arm_l=(90, -150),
                 arm_r=(40, 20), lean=12 * hv))
    mx, my = kronos_mouth(kx, ky + 16 * hv, ks)
    grown = clamp((T - word_t("m2", 6)) / 0.5)
    for i, (key, at) in enumerate(zip(SIBS, SIB_OUT)):
        u = (T - at) / 0.55
        if u < 0:
            continue
        lx, ly = SIB_X[i], 1010
        if u < 1:
            p = ease_io(u)
            x, y = mx + (lx - mx) * p, my + (ly - 120 - my) * p - 300 * math.sin(p * math.pi)
            glow(cr, x, y, 70, hexc("#fff3c4"), 0.8)
            cr.arc(x, y, 30, 0, 2 * math.pi)
            _src(cr, hexc("#fffbe6"))
            cr.fill()
            for k in range(4):
                q = clamp(u - k * 0.06)
                cr.arc(mx + (lx - mx) * ease_io(q), my + (ly - 120 - my) * ease_io(q) - 300 * math.sin(ease_io(q) * math.pi),
                       10 - 2 * k, 0, 2 * math.pi)
                _src(cr, hexc("#fff3c4"), 0.5)
                cr.fill()
            continue
        v = T - at - 0.55
        sc = 1.05 * (0.4 + 0.6 * back_out(clamp(v / 0.35)))
        if grown > 0:
            glow(cr, lx, ly - 260, 200, hexc("#fff3c4"), 0.35 * grown * (1 - clamp((T - word_t("m2", 6) - 1) / 1)))
        angry = T > ANGRY
        Chibi(CAST[key]).draw(cr, Pose(x=lx, y=ly, s=sc, expr=("angry" if i % 2 else "furious") if angry else "shocked",
                                       arm_l=(20, 15) if not angry else (40, -40), arm_r=(20, 15) if not angry else (40, -40),
                                       look=(-0.8, 0), turn=-0.2, lean=-6 * angry))
        dust(cr, lx, ly, v, n=8, w=0.8)
    cr.restore()


def prop_bident(size=230):
    def f(cr, x, y, ang, sp, back):
        if not back:
            return
        glow(cr, x, y - size * 0.7, size * 0.45, hexc("#9b5de5"), 0.7)
        _limb(cr, [(x, y + size * 0.35), (x, y - size * 0.55)], 10, hexc("#2a2030"), sp.outline * 0.8)
        for dx in (-1, 1):
            _poly(cr, [(x + dx * size * 0.09 - 7, y - size * 0.55), (x + dx * size * 0.09, y - size * 0.84),
                       (x + dx * size * 0.09 + 7, y - size * 0.55)])
            _fs(cr, hexc("#b08ae0"), sp.outline * 0.8)
        _smooth(cr, [(x - size * 0.12, y - size * 0.6), (x + size * 0.12, y - size * 0.6), (x + size * 0.1, y - size * 0.5),
                     (x - size * 0.1, y - size * 0.5)], k=0.2)
        _fs(cr, hexc("#6f2dbd"), sp.outline * 0.8)
    return f


def prop_scepter(size=220):
    def f(cr, x, y, ang, sp, back):
        if not back:
            return
        _limb(cr, [(x, y + size * 0.35), (x, y - size * 0.6)], 9, hexc("#ffc93a"), sp.outline * 0.7)
        cy_ = y - size * 0.7
        glow(cr, x, cy_, size * 0.3, hexc("#3a86ff"), 0.6)
        for k in range(5):                    # a peacock-feather crown
            a = -math.pi / 2 + (k - 2) * 0.42
            _ell(cr, x + math.cos(a) * 26, cy_ + math.sin(a) * 26, 12, 20, a + math.pi / 2)
            _fs(cr, hexc("#1d9e8a"), 3)
            _ell(cr, x + math.cos(a) * 30, cy_ + math.sin(a) * 30, 6, 6)
            _fs(cr, hexc("#1d3fa8"), 2)
        cr.arc(x, cy_, 13, 0, 2 * math.pi)
        _fs(cr, hexc("#ffc93a"), 3)
    return f


def prop_wheat(size=170):
    def f(cr, x, y, ang, sp, back):
        if not back:
            return
        for k, dx in enumerate((-16, -6, 4, 14)):
            tip = (x + dx * 1.8, y - size * (0.7 + 0.05 * (k % 2)))
            _limb(cr, [(x + dx * 0.3, y + size * 0.2), tip], 4, hexc("#c9a227"), 2)
            for j in range(5):
                q = 0.55 + j * 0.09
                px, py = x + dx * 0.3 + (tip[0] - x - dx * 0.3) * q, y + size * 0.2 + (tip[1] - y - size * 0.2) * q
                for sd in (-1, 1):
                    _ell(cr, px + sd * 6, py, 5, 9, sd * 0.5)
                    _fs(cr, hexc("#f4d35e"), 2)
        cr.rectangle(x - 16, y - 6, 32, 12)
        _fs(cr, hexc("#7bab4a"), 3)
    return f


STORM_BOLTS = [(T0["family"] + 0.72, 1500, 3), (T0["family"] + 2.7, 330, 8), (T0["family"] + 4.6, 1720, 5)]

FAMILY_GEAR = [("zeus_young", prop_bolt(170)), ("poseidon", prop_trident(250)), ("hades", prop_bident(240)),
               ("hera", prop_scepter(220)), ("demeter", prop_wheat(170)), ("hestia", prop_torch(120))]


def shot_family(cr, t, T):           # m3: for the first time in your life, you have a family
    bg(cr, "dawn", set_dawn, T)
    cr.save()
    cam(cr, 1.05 + 0.06 * ease_io(t / 5), 960, 640)
    gear = dict(FAMILY_GEAR)
    behind = [("poseidon", 470, "determined"), ("hades", 710, "smug"), ("hera", 1210, "determined"),
              ("demeter", 1450, "determined"), ("hestia", 1680, "determined")]
    order = [k for k, _ in FAMILY_GEAR]

    def arms(key):
        """Weapon raised in the right hand once it has appeared."""
        u = clamp((T - (T0["family"] + 0.7 + 0.22 * order.index(key))) / 0.35)
        return u, (Pose().arm_r if u <= 0 else (40 + 110 * ease_out(u), 60 - 70 * ease_out(u)))

    pops = []
    for k, (key, x, ex) in enumerate(behind):
        u, ar = arms(key)
        y = 940 - 30 * (k in (1, 2))
        J = Chibi(CAST[key]).draw(cr, Pose(x=x, y=y, s=1.1, expr=ex, arm_l=(20, 15), arm_r=ar,
                                           hold_r=gear[key] if u > 0 else None, look=((960 - x) / 600, 0.2)))
        pops.append((u, x + J["hand_r"][0] * 1.1, y + J["hand_r"][1] * 1.1 - 120))
    u, ar = arms("zeus_young")
    J = Chibi(CAST["zeus_young"]).draw(cr, Pose(x=960, y=1040, s=1.4, expr="grin" if u > 0 else "happy",
                                                arm_l=(20, 15), arm_r=ar, hold_r=gear["zeus_young"] if u > 0 else None,
                                                look=(0, 0.1)))
    pops.append((u, 960 + J["hand_r"][0] * 1.4, 1040 + J["hand_r"][1] * 1.4 - 120))
    for u, px, py in pops:                    # a shine as each weapon appears
        if 0 < u < 1:
            glow(cr, px, py, 160, hexc("#fff3c4"), 0.9 * (1 - u))
            for k in range(6):
                a = k * math.pi / 3 + u * 2
                _sparkle(cr, px + math.cos(a) * 90 * u, py + math.sin(a) * 90 * u, 14 * (1 - u), (1, 1, 0.85, 1))
    cr.restore()


GREECE = [(560, 120), (760, 90), (1040, 110), (1180, 210), (1120, 330), (1060, 420), (1180, 520), (1260, 600),
          (1120, 600), (960, 560), (900, 610), (980, 700), (920, 820), (800, 860), (700, 780), (620, 800),
          (540, 700), (600, 620), (720, 600), (640, 520), (520, 470), (470, 340)]
CRETE_I = [(880, 960), (1000, 930), (1160, 940), (1290, 965), (1160, 995), (980, 1000)]
PLACES = {"OLYMPUS": (880, 200), "OTHRYS": (860, 340), "DELPHI": (760, 500), "CRETE": (1080, 965)}


def shot_delphi(cr, t, T):           # n1: the stone lands at Delphi, the navel of the world
    cr.set_source_rgb(*hexc("#8fbcc0")[:3])
    cr.paint()
    cr.save()
    z = 1.0 + 0.5 * ease_io(clamp((T - LAND) / 1.6))
    cam(cr, z, 960 + (760 - 960) * ease_io(clamp((T - LAND) / 1.6)), 540 + (500 - 540) * ease_io(clamp((T - LAND) / 1.6)))
    for pts, c in ((GREECE, "#e8d6a4"), (CRETE_I, "#e8d6a4")):
        _smooth(cr, pts, close=True, k=0.35)
        _fs(cr, hexc(c), 6)
    rng = np.random.default_rng(2)
    for k in range(30):
        x, y = 560 + rng.random() * 600, 140 + rng.random() * 600
        _smooth(cr, [(x - 22, y + 10), (x, y - 16), (x + 22, y + 10)], close=False, k=0.0)
        _src(cr, hexc("#a8865a"), 0.7)
        cr.set_line_width(4)
        cr.stroke()
    for name, (x, y) in PLACES.items():
        cr.arc(x, y, 9, 0, 2 * math.pi)
        _fs(cr, hexc("#c0392b") if name == "DELPHI" else INK, 3)
        hud.pixel_text(cr, name, x + (50 if name == "DELPHI" else 18), y - 12, 3, INK, shadow=False)
    # the stone's flight, Othrys -> Delphi
    t0 = V("n1") - 0.4
    u = clamp((T - t0) / (LAND - t0))
    (x0, y0), (x1, y1) = PLACES["OTHRYS"], PLACES["DELPHI"]
    for k in range(int(u * 16)):
        q = k / 16
        cr.arc(x0 + (x1 - x0) * q, y0 + (y1 - y0) * q - 160 * math.sin(q * math.pi), 4, 0, 2 * math.pi)
        _src(cr, INK, 0.6)
        cr.fill()
    if u < 1:
        x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u - 160 * math.sin(u * math.pi)
        big_stone(cr, x, y, 0.3, u * 8, slime=0)
    else:
        v = T - LAND
        for k in range(2):
            q = clamp((v - k * 0.2) / 0.8)
            cr.arc(x1, y1, 20 + 90 * q, 0, 2 * math.pi)
            _src(cr, hexc("#c0392b"), 1 - q)
            cr.set_line_width(5)
            cr.stroke()
        omphalos(cr, x1, y1 + 4, 0.18 * back_out(clamp(v / 0.4)))
    cr.restore()
    # parchment edges
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, H * 0.9)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0.35, 0.22, 0.1, 0.55)
    cr.set_source(g)
    cr.paint()


def shot_today(cr, t, T):            # n2: you can still see it there today
    bg(cr, "delphi", set_delphi, T)
    cr.save()
    cam(cr, 1.0 + 0.12 * ease_io(t / 4), 760, 760)
    omphalos(cr, 760, 1000, 1.25, glow_a=0.4 + 0.2 * math.sin(T * 3))
    cr.restore()


def shot_war(cr, t, T):              # n3: he wipes his mouth, and calls every Titan to war
    palace(cr)
    rise = clamp((T - CALL + 0.2) / 1.2)
    if rise > 0:
        cr.set_source_rgba(0.25, 0.02, 0.05, 0.55 * rise)
        cr.paint()
        for k, (key, x, s) in enumerate((("kronos_young", 260, 1.9), ("koures", 600, 1.7), ("prometheus", 1320, 1.7),
                                          ("kronos_young", 1660, 1.9))):
            a = clamp((T - CALL - k * 0.18) / 0.6)
            if a <= 0:
                continue
            silhouette(cr, lambda c, key=key, x=x, s=s: Chibi(CAST[key]).draw(
                c, Pose(x=x, y=1000, s=s, expr="furious", arm_l=(30, 20), arm_r=(140, -30), flip=x > 960)),
                       a=0.85 * a, col=(0.05, 0.01, 0.04))
            _, _, head_y = Chibi(CAST[key])._geo(Pose())
            for dx in (-22, 22):
                glow(cr, x + dx * s, 1000 + head_y * s, 26, hexc("#ff5a1f"), a)
    cr.save()
    sx_, sy_ = shake(T, 10 * clamp(1 - abs(T - CALL - 0.3) / 0.8), 31)
    cam(cr, 1.15 + 0.1 * ease_io(t / 4), 960, 560, sx_, sy_)
    wipe = clamp((T - WIPE) / 1.0)
    wx = math.sin(wipe * math.pi)
    raised = ease_out(clamp((T - CALL + 0.3) / 0.5))
    Chibi(sick_kronos(0.3 * (1 - wipe))).draw(
        cr, Pose(x=960, y=1020, s=1.7, expr="furious" if raised > 0 else "angry",
                 arm_l=(140 - 60 * wx, -150 + 40 * wx) if 0 < wipe < 1 else (30, 30),
                 arm_r=(30 + 130 * raised, 30 - 60 * raised), hold_r=prop_sickle(150) if raised > 0 else None,
                 lean=-4 * raised))
    cr.restore()
    end = clamp((T - (END - 1.2)) / 1.0)
    if end > 0:
        cr.set_source_rgba(0, 0, 0, end)
        cr.paint()


SHOT_FN = {"card": shot_card, "plan": shot_plan, "metis": shot_metis, "brew": shot_brew, "sneak": shot_sneak,
           "pour": shot_pour, "choke": shot_choke, "stone": shot_stone, "five": shot_five, "family": shot_family,
           "delphi": shot_delphi, "today": shot_today, "war": shot_war}


# ====================================================================== HUD
def _potion_icon(cr, x, y, size):
    k = size / 120
    cr.save()
    cr.translate(x, y + 30 * k)
    cr.scale(k * 1.4, k * 1.4)
    prop_cup(drink=GREEN)(cr, 0, 0, 0, CAST["metis"], False)
    cr.restore()


def _omphalos_icon(cr, x, y, size):
    omphalos(cr, x, y + size * 0.4, size / 330)


def hud_layer(cr, T):
    hud.level_card(cr, T, 3, "BRING THEM BACK UP", total=9, dur=CARD)
    # k1: you vs. him
    t = T - (V("k1") + 0.3)
    if 0 <= t and T < V("k1", 1) - 0.2:
        hud.stat_bar(cr, t, "ZEUS  LV 1", 0.08, 0.08, x=W - 900, y=90, w=420, col=hud.CYAN, segs=20)
        hud.stat_bar(cr, t - 0.3, "KRONOS LV 99", 1.0, 1.0, x=W - 900, y=160, w=420, col=hud.RED, segs=20)
    hud.score_pop(cr, T - (word_t("k1", 7) + 0.1), "NOT YET", 1350, 330, col=hud.RED, px=9)
    hud.stage_tag(cr, T - (word_t("k1", 9) + 0.1), "NEW QUEST: MAKE A PLAN", dur=2.4, tag="QUEST", accent=hud.GOLD)
    # k2: Metis
    hud.player_card(cr, T - (word_t("k2", 3) - 0.1), "METIS", "TITANESS • THE CLEVER ONE", lvl=None,
                    portrait=chibi_portrait("metis", "sly"), dur=3.2, player="ALLY", accent=hud.MAGENTA)
    t = T - (word_t("k2", 5) + 0.2)
    if 0 <= t and T < V("k3") - 0.2:
        hud.stat_bar(cr, t, "INT", 0.3, 1.0, x=W - 760, y=90, w=480, col=hud.MAGENTA, segs=20, t_change=0.3)
    # k3: ingredients + the potion
    for i, (tt, name, col) in enumerate(zip(ITEMS, ("+ HONEY", "+ WINE", "+ ???"), (hud.GOLD, hud.RED, hud.GREEN))):
        hud.score_pop(cr, T - (tt + 0.15), name, 1300 + 120 * i, 300 + 60 * i, col=col, px=7)
    hud.item_get(cr, T - (ITEMS[2] + 0.9), "POTION", icon=_potion_icon, x=1400, y=360,
                 dur=min(2.2, T0["sneak"] - ITEMS[2] - 1.0))
    # l1/l2: sneaking in
    hud.stage_tag(cr, T - (V("l1") + 0.2), "KRONOS'S HALL • MOUNT OTHRYS", dur=3.0)
    if V("l1") + 0.6 <= T < V("l2", 1):
        hud.chip(cr, "DISGUISE: SERVANT", 70, 90, px=4, bg=hud.GOLD, fg=(0.1, 0.05, 0.1))
        hud.stat_bar(cr, 5, "DETECTED", 0.0, 0.0, x=W - 700, y=90, w=420, col=hud.RED, segs=16)
    hud.score_pop(cr, T - (V("l2") + 0.1), "?", 1180, 260, col=hud.WHITE, px=12)
    # l3: poisoned
    if CHOKE <= T < V("m3") - 0.3:
        hud.chip(cr, "STATUS: POISONED", 70, 90, px=4, bg=hud.GREEN, fg=(0.05, 0.1, 0.05))
    # m1/m2: what comes out
    hud.score_pop(cr, T - (STONE + 0.1), "+1 STONE", 1350, 330, col=hud.WHITE, px=8)
    for i, (key, at) in enumerate(zip(SIBS, SIB_OUT)):
        hud.score_pop(cr, T - (at + 0.6), f"+1 {key.upper()}", SIB_X[i], 560, col=hud.GOLD, px=5)
    if SIB_OUT[0] <= T < V("m3") + 0.2:
        keys = [(0, 1)] + [(at + 0.55 - SIB_OUT[0], i + 2) for i, at in enumerate(SIB_OUT)]
        hud.counter(cr, T - SIB_OUT[0], keys, 6, label="PARTY", col=hud.GOLD, icon="♥")
    hud.score_pop(cr, T - (ANGRY + 0.2), "RAGE x5", 1290, 220, col=hud.RED, px=8)
    # m3: the party panel
    t = T - (V("m3") + 0.3)
    if 0 <= t and T < V("m3", 1) + 0.8:
        a = clamp(t / 0.4) * clamp((V("m3", 1) + 0.8 - T) / 0.3)
        cr.save()
        cr.push_group()
        x0 = 100
        hud.panel(cr, x0 - 30, 60, 6 * 110 + 60, 200, border=hud.GOLD, step=6)
        hud.pixel_text(cr, "PARTY 6/6", x0 + 330, 78, 5, hud.WHITE, align="center")
        for i, key in enumerate(["zeus_young"] + SIBS):
            cx_ = x0 + i * 110 + 55
            cr.save()
            cr.rectangle(cx_ - 46, 128, 92, 92)
            cr.clip()
            chibi_portrait(key, "happy" if key in ("zeus_young", "hestia") else "smug")(cr, cx_, 174, 92)
            cr.restore()
            hud.heart(cr, cx_ - 14, 228, 4, full=True)
        cr.pop_group_to_source()
        cr.paint_with_alpha(a)
        cr.restore()
    # n1/n2: Delphi
    hud.stage_tag(cr, T - (T0["family"] + 0.5), "MOUNT OLYMPUS", dur=2.6, accent=hud.CYAN)
    hud.stage_tag(cr, T - (LAND + 0.3), "DELPHI • 'NAVEL OF THE WORLD'", dur=3.4, accent=hud.GOLD)
    hud.chip(cr, "TODAY", 70, 90, px=5, bg=hud.CYAN) if V("n2") <= T < V("n3") - 0.3 else None
    hud.item_get(cr, T - (V("n2") + 0.4), "THE OMPHALOS", icon=_omphalos_icon, x=1400, y=360, dur=2.2,
                 label="STILL THERE", accent=hud.WHITE)
    # n3: war
    t = T - (CALL + 0.4)
    if 0 <= t and T < END - 1.0:
        k = back_out(clamp(t / 0.35))
        cr.save()
        cr.translate(W / 2, 200)
        cr.scale(k, k)
        hud.pixel_text(cr, "WAR!", 0, -110, 18, (hud.RED, hud.ORANGE), align="center")
        cr.restore()
        hud.stage_tag(cr, t - 0.3, "NEXT: THE TITANS", dur=3.0, tag="BOSS", accent=hud.RED)


# ====================================================================== frame + audio
def shot_at(T):
    cur = SHOTS[0]
    for sh in SHOTS:
        if T >= sh[1]:
            cur = sh
    return cur


def frame(cr, T):
    set_clock(T)
    LAST_SET[0] = None
    name, t0 = shot_at(T)
    cr.set_source_rgb(0, 0, 0)
    cr.paint()
    SHOT_FN[name](cr, T - t0, T)
    if name in SHOT_KIND:
        ambience_front(cr, SHOT_KIND[name], T)
    else:
        palace_front(cr, T)
    for nm, ts in SHOTS[2:]:
        if 0 <= T - ts < 0.12:
            flash(cr, 0.2 * (1 - (T - ts) / 0.12))
    hud_layer(cr, T)
    if VOICE is None:
        K.subtitle(cr, T, N)


def bubbling(d, seed=1):
    sr = A.SR
    n = int(d * sr)
    out = np.zeros(n)
    rng = np.random.default_rng(seed)
    t = 0.0
    while t < d - 0.1:
        f0 = rng.uniform(250, 800)
        L = rng.uniform(0.03, 0.07)
        tt = np.arange(int(L * sr)) / sr
        x = np.sin(2 * np.pi * f0 * (1 + 1.5 * tt / L) * tt) * np.exp(-tt / (L * 0.4)) * rng.uniform(0.3, 1)
        A.add(out, x, t)
        t += rng.exponential(1 / 14)
    out += A.lp(A.noise(d, seed), 300) * 0.15
    return A.fade(out, 0.2, 0.3)


def pouring(d, seed=2):
    sr = A.SR
    x = A.bp(A.noise(d, seed), 700, 3200)
    tt = np.arange(len(x)) / sr
    x *= 0.6 + 0.4 * np.sin(2 * np.pi * 9 * tt + 2 * np.sin(2 * np.pi * 1.3 * tt))
    rng = np.random.default_rng(seed)
    for k in range(int(d * 4)):
        L = 0.06
        g = np.arange(int(L * sr)) / sr
        A.add(x, np.sin(2 * np.pi * rng.uniform(180, 320) * g) * np.exp(-g / 0.02) * 0.8, rng.uniform(0, d - L))
    return A.fade(x, 0.15, 0.25)


def build_audio():
    m = K.Mix(END)
    from episodes.zeus import amb as AMB                    # the scene's room: stereo ambience beds
    for c in AMB.cues(__name__.rsplit(".", 1)[-1], globals().get("T0") or dict(SHOTS), END):
        m.amb(*c)
    from episodes.zeus import foley                        # scene-change whooshes and the extra events
    for clip, t, pk, mx, rate in foley.cues(__name__.rsplit(".", 1)[-1], globals().get("T0") or dict(SHOTS), END):
        m.lib(clip, t, pk, mx, rate)
    m.lib("whoosh_cinematic", V("k1") - 0.3, -26)
    m.lib("cinematic_boom", word_t("k1", 7) - 0.1, -24)
    m.retro("sfx_menu_select1", word_t("k1", 9) + 0.1, -26)
    # Metis + the brew
    m.lib("magic_spell", word_t("k2", 3) - 0.2, -24)
    m.bed("fire_crackle", T0["metis"], T0["sneak"], -30, fade=0.8)
    m._place(bubbling(T0["sneak"] - T0["brew"]), T0["brew"], -22)
    for i, tt in enumerate(ITEMS):
        m._place(A.sfx_splash(0.6), tt + (0.3 if i < 2 else 0.05), -22)
        if i < 2:
            m._place(pouring(0.9, seed=i), tt - 0.1, -28)
    m.lib("magic_spell", V("k3", 1) - 0.1, -22, rate=1.2)
    m.retro("sfx_sounds_powerup3", V("k3", 1) + 0.1, -24)
    # the hall
    m.bed("fire_crackle", T0["sneak"], T0["family"], -32, fade=0.6)
    for k in range(5):
        m._place(A.sfx_step(seed=k), T0["sneak"] + 0.3 + k * 0.45, -32)
    m.lib("heartbeat", V("l2"), -26, 2.6)
    m._place(pouring(1.6, seed=5), T0["pour"] + 1.0, -27)
    m.retro("sfx_sounds_pause1_in", word_t("l2", 11), -28)
    m.retro("user_swallow_1", DRINK + 0.5, -18)
    m.lib("gagging", CHOKE + 0.05, -18)
    m.lib("gagging", CHOKE + 1.1, -20, rate=0.9)
    # what comes up
    m.lib("gagging", HEAVE + 0.1, -18, rate=0.95)
    m.lib("vomit", STONE - 0.5, -16)
    m.lib("whoosh_cinematic", STONE, -20)
    m.retro("sfx_coin_double1", STONE + 0.15, -24)
    for i, at in enumerate(SIB_OUT):
        m.lib("gagging", at - 0.25, -21, 0.5, rate=1.0 + 0.06 * i)
        m._place(A.sfx_pop(), at, -22)
        m._place(A.sfx_thud(), at + 0.55, -18)
        m.retro("sfx_coin_double1", at + 0.6, -27)
    m.lib("crowd_shouting", ANGRY, -26, 1.8)
    m.retro("sfx_sounds_fanfare1", V("m3") + 0.3, -22)
    for i in range(6):                        # each weapon appears with a shine; Zeus's bolt crackles
        m.retro("sfx_sounds_powerup3", T0["family"] + 0.7 + 0.22 * i, -30)
    for at, _, _ in STORM_BOLTS:
        m.lib("thunder_clap", at + 0.05, -24)
    m.lib("lightning_strike", T0["family"] + 0.75, -26, 1.2)
    m.bed("wind_grass", T0["family"], T0["delphi"] + 0.3, -26, fade=0.5)
    # Delphi
    m.lib("whoosh_cinematic", V("n1") - 0.4, -24)
    m.lib("heavy_impact", LAND, -18)
    m.lib("rock_break_small", LAND + 0.05, -24)
    m.bed("wind_grass", T0["today"], T0["war"] + 0.5, -30, fade=0.6)
    m.retro("sfx_sounds_pause1_in", V("n2") + 0.4, -28)
    # war
    m.lib("cinematic_boom", CALL, -16)
    m.lib("monster_roar_low", CALL + 0.2, -24)
    m.lib("crowd_shouting", CALL + 0.4, -24, END - CALL - 1.2)
    m.bed("war_drum_loop", CALL - 0.3, END - 0.6, -24, fade=0.6)
    from episodes.zeus.hook import MAGIC
    return m.render(MAGIC, music_offset=40, narr=N, voice=VOICE, end=END,
                    music2=(BATTLE, V("n3") - 0.4, 36, 1.5, 3))


if __name__ == "__main__":
    args = sys.argv[1:]
    fr = None
    if "--frames" in args:
        i = args.index("--frames")
        fr = [float(x) for x in args[i + 1].split(",")]
        args = args[:i] + args[i + 2:]
    print(K.render(args[0] if args else "output/zeus/level3/level3.mp4", frame, END, build_audio, fr,
                   prefix="l3", voiced=VOICE is not None))
