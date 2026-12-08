"""LEVEL 6 of "Your Life as Zeus": THE STORM BENEATH (Typhon).

    python -m episodes.zeus.level6 [out.mp4] [--frames 5,12.5]
"""
import math

import cairo
import numpy as np

from cinecode import hud, env as E, audio as A, levelkit as K
from cinecode.chibi import (Chibi, Pose, INK, glow, prop_bolt, prop_sickle, draw_typhon, _fs, _smooth, _ell,
                            _src, _poly, _sparkle)
from cinecode.core import W, H, hexc, mix, shade, clamp, ease_out, ease_io, ease_in, back_out, shake
from cinecode.motion import act, walk, run, recoil, hop
from episodes.zeus.cast import CAST
from episodes.zeus.hook import cam, cached, flash, _vg, sky_face, MUSIC
from episodes.zeus.hud_preview import chibi_portrait
from episodes.zeus.levelbase import LevelBase
from episodes.zeus.animals import god_animal
from episodes.zeus.level3 import sky_bolt, speed_lines, dust, wind_streaks, BATTLE
from episodes.zeus.level4 import ZEUS
from episodes.zeus import fx

LINES = [
    ('x1', "Gaia isn't happy. You locked her children in the dark. Just like the Sky did."),
    ('x2', 'So she sends her last and worst child.'),
    ('x3', 'Typhon. So tall, his head scrapes the stars. A hundred snake heads. Eyes of fire.'),
    ('y1', 'The gods take one look... and run. They turn into animals and flee all the way to Egypt. Very godlike.'),
    ('y2', 'You stay. Alone.'),
    ('y3', 'You hit him with bolt after bolt. But he keeps coming.'),
    ('y4', 'He wraps you in his coils, grabs your own sickle, and cuts the tendons from your hands and feet.'),
    ('y5', 'Then he hides them in a cave.'),
    ('z1', "The king of the gods lies on the floor. He can't even stand."),
    ('z2', "This is the lowest you'll ever fall. If you're still with him, hit subscribe."),
    ('z3', "Because the hardest fight in your life isn't against a monster. It's against yourself."),
    ('z4', 'Still holding on to your answer?'),
    ('z5', 'Your son Hermes sneaks into the cave and steals them back.'),
    ('z6', "You rise. And this time, you don't miss."),
    ('z7', 'You throw a whole mountain on him. Mount Etna.'),
    ('z8', "They say every time it erupts, that's Typhon, still trying to get out."),
    ("cl", "The biggest monster in the world couldn't beat you. Your next enemy isn't even born yet."),
]
B = LevelBase("level6", LINES, pause_after={"x1": 0.3, "x3": 0.5, "y1": 0.3, "y2": 0.5, "y5": 0.4, "z1": 0.5,
                                            "z3": 0.4, "z4": 0.5, "z6": 0.2, "z7": 0.4})
V, w, END = B.V, B.w, B.END
SHOTS = B.shots([("gaia", "x1"), ("birth", "x2"), ("typhon", "x3"), ("flee", "y1"), ("alone", "y2"),
                 ("bolts", "y3"), ("coils", "y4"), ("cave", "y5"), ("floor", "z1"), ("low", "z2"),
                 ("hermes", "z5"), ("rise", "z6"), ("etna", "z7"), ("erupt", "z8")])
T0 = B.T0

SKYLIKE = w("x1", 10)                               # "Just like the Sky did."
HEADS = w("x3", 8)                                  # "A hundred snake heads."
EYES = w("x3", 12)                                  # "Eyes of fire."
RUN_T = w("y1", 5)                                  # "...and run."
POOF = w("y1", 8)                                   # "They turn into animals"
BOLT_T = [V("y3") + 0.25 + k * 0.45 for k in range(int((w("y3", 7) - V("y3")) / 0.45) + 1)]
COIL = V("y4") + 0.25
SICKLE = w("y4", 7)
CUT = w("y4", 11)
SUB = w("z2", 12)                                   # "...hit subscribe."
SELF = w("z3", 12)                                  # "...against yourself."
STEAL = w("z5", 8)
RISE = V("z6") + 0.1
MISS = w("z6", 6)                                   # "...you don't miss."
LIFT, HURL, LAND = V("z7") - 0.2, w("z7", 2), w("z7", 5) + 0.1
ERUPT = w("z8", 5)


# ====================================================================== sets
def set_badlands(cr):
    """A scorched land under a bruised storm sky: where the gods face Typhon."""
    E.sky(cr, [(0, "#0d0818"), (0.4, "#2a1236"), (0.7, "#6a1f2a"), (0.85, "#b0402a")], H * 0.85)
    glow(cr, 1300, 760, 520, hexc("#ff5a1f"), 0.35)
    E.range_(cr, 760, 220, 31, "#1a0e1e", top_col="#3a1a2a", peaks=6)
    E.range_(cr, 860, 120, 32, "#24121e", top_col="#4a2028", peaks=8)
    _smooth(cr, [(-20, H), (-20, 900), (600, 880), (1300, 905), (1940, 880), (1940, H)], close=True, k=0.4)
    _fs(cr, _vg(880, H, hexc("#3a2424"), hexc("#140a0e")), 0)
    for (x, y) in ((900, 980), (1400, 1020), (300, 1010)):     # glowing cracks in the ground
        cr.move_to(x - 140, y)
        cr.line_to(x - 40, y - 12)
        cr.line_to(x + 30, y + 6)
        cr.line_to(x + 150, y - 8)
        _src(cr, hexc("#ff7a2a"), 0.7)
        cr.set_line_width(4)
        cr.stroke()
    for k, x in enumerate((120, 1700, 1820)):
        E.rock(cr, x, 1000 + 20 * k, 1.2, col="#3a2a2a", seed=40 + k)


def set_deep(cr):
    """Deep inside the Earth: Gaia's chamber, roots and a red fissure."""
    cr.set_source(_vg(0, H, hexc("#1a1010"), hexc("#3a1a14")))
    cr.paint()
    for k in range(9):                       # hanging roots
        x = 80 + k * 230
        cr.move_to(x, 0)
        cr.curve_to(x + 30, 120, x - 40, 200, x + 10, 300 + 40 * (k % 3))
        _src(cr, hexc("#4a2e1e"))
        cr.set_line_width(14 - k % 3 * 3)
        cr.stroke()
    _smooth(cr, [(-20, H), (-20, 880), (700, 860), (1300, 880), (1940, 860), (1940, H)], close=True, k=0.4)
    _fs(cr, _vg(860, H, hexc("#4a2a1e"), hexc("#1a0e0a")), 0)
    for k in range(6):
        E.rock(cr, 150 + k * 340, 900 + 30 * (k % 2), 1.4, col="#3a2a22", seed=50 + k)


def set_starfield(cr):
    E.sky(cr, [(0, "#05030e"), (0.5, "#140a2a"), (0.8, "#3a1430"), (1, "#7a2a22")], H)
    rng = np.random.default_rng(5)
    for _ in range(260):
        x, y, r = rng.uniform(0, W), rng.uniform(0, H * 0.7), rng.uniform(0.8, 2.4)
        cr.arc(x, y, r, 0, 2 * math.pi)
        _src(cr, (1, 1, 1, rng.uniform(0.3, 0.9)))
        cr.fill()


def set_egypt(cr):
    """Dusk over the Nile: pyramids, palms, a long desert road."""
    E.sky(cr, [(0, "#3a2a6a"), (0.45, "#e0703a"), (0.7, "#ffc080"), (0.8, "#ffe0b0")], H * 0.8)
    glow(cr, 1500, 640, 300, hexc("#fff0b0"), 0.7)
    cr.arc(1500, 640, 90, 0, 2 * math.pi)
    _src(cr, hexc("#fff4d0"))
    cr.fill()
    for (x, b, h) in ((1180, 760, 300), (1520, 770, 220), (1760, 760, 150)):
        _poly(cr, [(x - h * 1.2, b), (x, b - h), (x + h * 1.2, b)])
        _fs(cr, _vg(b - h, b, hexc("#e0a060"), hexc("#a0603a")), 4)
        _poly(cr, [(x, b - h), (x + h * 1.2, b), (x + h * 0.3, b)])
        _src(cr, INK, 0.2)
        cr.fill()
    cr.rectangle(0, 760, W, 60)                # the Nile
    cr.set_source(_vg(760, 820, hexc("#3a8ab0"), hexc("#ffb070")))
    cr.fill()
    _smooth(cr, [(-20, H), (-20, 810), (600, 800), (1300, 820), (1940, 805), (1940, H)], close=True, k=0.4)
    _fs(cr, _vg(800, H, hexc("#f0c080"), hexc("#b07a40")), 0)
    for x in (140, 330, 1880):                 # palms
        cr.move_to(x, 820)
        cr.curve_to(x + 10, 720, x - 10, 640, x + 20, 580)
        _src(cr, hexc("#5a3a1e"))
        cr.set_line_width(14)
        cr.stroke()
        for k in range(5):
            a = math.pi * (1.05 + k * 0.22)
            cr.move_to(x + 20, 580)
            cr.curve_to(x + 20 + 60 * math.cos(a), 560 + 40 * math.sin(a), x + 20 + 120 * math.cos(a),
                        600 + 60 * math.sin(a) + 40, x + 20 + 140 * math.cos(a), 640 + 40 * math.sin(a))
            _src(cr, hexc("#3a7a3a"))
            cr.set_line_width(12)
            cr.stroke()


def set_cave(cr):
    """Typhon's cave: a deep hollow; the storm through the mouth on the left, crystals, a black pool, a ledge."""
    cr.set_source(_vg(0, H, hexc("#1a1424"), hexc("#2a1e2c")))
    cr.paint()
    # far wall: layered rock strata
    for k in range(6):
        y = 160 + k * 120
        _smooth(cr, [(380, y + 40), (700, y - 10), (1100, y + 30), (1500, y - 20), (1940, y + 20), (1940, y + 140),
                     (380, y + 140)], close=True, k=0.4)
        cr.set_source(_vg(y - 20, y + 140, mix(hexc("#4a3a56"), hexc("#2a1e30"), k / 6), hexc("#1a1220")))
        cr.fill_preserve()
        _src(cr, (0, 0, 0, 0.35))
        cr.set_line_width(3)
        cr.stroke()
    # the mouth: stormy night outside
    _smooth(cr, [(-20, 230), (150, 170), (340, 280), (410, 600), (320, 880), (-20, 910)], k=0.4)
    cr.set_source(_vg(170, 900, hexc("#3a3466"), hexc("#14122a")))
    cr.fill()
    rng = np.random.default_rng(5)
    for _ in range(30):
        cr.arc(rng.uniform(0, 330), rng.uniform(200, 600), 1.2, 0, 2 * math.pi)
        _src(cr, (1, 1, 1, 0.5))
        cr.fill()
    _smooth(cr, [(-20, 900), (100, 760), (220, 800), (330, 700), (400, 910)], close=True, k=0.3)   # far hills
    _src(cr, hexc("#0e0c1a"))
    cr.fill()
    # rock frame around the mouth
    _smooth(cr, [(330, -20), (300, 260), (440, 620), (360, 930), (520, 930), (560, 500), (470, 180), (520, -20)],
            close=True, k=0.4)
    _fs(cr, _vg(0, 930, hexc("#463648"), hexc("#1e141e")), 5)
    # stalactites, two depths
    for depth, (n, y0, col) in enumerate(((14, 0, "#3a2c40"), (9, -10, "#55425a"))):
        r2 = np.random.default_rng(30 + depth)
        for k in range(n):
            x = 480 + k * (1480 / n) + r2.uniform(-30, 30)
            h = r2.uniform(70, 190) * (1.3 if depth else 1)
            w = r2.uniform(22, 40)
            _smooth(cr, [(x - w, y0), (x + w, y0), (x + w * 0.3, y0 + h * 0.7), (x, y0 + h), (x - w * 0.3, y0 + h * 0.7)],
                    close=True, k=0.3)
            _fs(cr, _vg(0, h, hexc(col), shade(hexc(col), -0.3)), 3)
    # floor, with a black pool in the middle and stalagmites
    _smooth(cr, [(-20, H), (-20, 900), (700, 880), (1940, 900), (1940, H)], close=True, k=0.4)
    _fs(cr, _vg(880, H, hexc("#44333e"), hexc("#140c12")), 0)
    _ell(cr, 760, 960, 260, 40)
    cr.set_source(_vg(920, 1000, hexc("#1a2440"), hexc("#06080e")))
    cr.fill()
    for (x, h) in ((560, 120), (610, 70), (1820, 160), (1870, 90), (980, 60)):
        _smooth(cr, [(x - 26, 905), (x - 8, 905 - h), (x + 8, 905 - h), (x + 26, 905)], close=True, k=0.3)
        _fs(cr, _vg(905 - h, 905, hexc("#4a3a46"), hexc("#1e141c")), 3)
    # the ledge
    _smooth(cr, [(1000, 900), (1040, 790), (1400, 770), (1700, 790), (1760, 900)], close=True, k=0.3)
    _fs(cr, _vg(770, 900, hexc("#4a3a44"), hexc("#241a20")), 4)
    # crystal clusters in the walls
    for (cx_, cy_, sc) in ((1780, 640, 2.0), (640, 860, 1.4), (1240, 300, 1.2), (1900, 860, 1.6)):
        for j, (dx, hh, ang) in enumerate(((0, 90, 0), (-24, 60, -0.4), (22, 66, 0.35), (-8, 44, -0.15))):
            cr.save()
            cr.translate(cx_ + dx * sc, cy_)
            cr.rotate(ang)
            _poly(cr, [(-11 * sc, 0), (-11 * sc, -hh * sc * 0.8), (0, -hh * sc), (11 * sc, -hh * sc * 0.8), (11 * sc, 0)])
            _fs(cr, _vg(-hh * sc, 0, hexc("#c8b8ff"), hexc("#5a3aaa")), 3)
            cr.restore()


CRYSTALS = ((1780, 590, 2.0), (640, 820, 1.4), (1240, 260, 1.2), (1900, 820, 1.6))


def cave_life(cr, T):
    """Storm light pouring in through the mouth, glowing crystals, dust in the light, fog over the floor."""
    fl = fx.lightning_flicker(T, seed=3, rate=0.7)
    fx.shafts(cr, 120, 300, 0.25, 0.5, 1600, T, col="#c8c0ff", a=0.22 + 0.4 * fl, n=5, seed=3)
    if fl > 0:
        cr.save()
        _smooth(cr, [(-20, 230), (150, 170), (340, 280), (410, 600), (320, 880), (-20, 910)], k=0.4)
        cr.clip()
        cr.set_source_rgba(0.85, 0.85, 1, 0.6 * fl)
        cr.paint()
        cr.restore()
        glow(cr, 700, 600, 900, hexc("#a8a0ff"), 0.25 * fl)
    for k, (cx_, cy_, sc) in enumerate(CRYSTALS):
        pulse = 0.55 + 0.25 * math.sin(T * 1.7 + k * 2)
        glow(cr, cx_, cy_, 190 * sc, hexc("#9a7aff"), 0.55 * pulse)
        for j in range(3):                      # glints climbing the facets
            q = (T * 0.6 + j / 3 + k * 0.2) % 1
            _sparkle(cr, cx_ + (j - 1) * 20 * sc, cy_ - 60 * sc * q, 8 * sc * math.sin(math.pi * q), (1, 1, 1, 0.9))
    # the pool mirrors the crystals' light
    glow(cr, 760, 960, 240, hexc("#7a6aff"), 0.25 + 0.1 * math.sin(T * 1.3))
    E.drips(cr, T, [620, 780, 1170, 1430, 1690], 160, 900)
    fx.fog(cr, T, 860, 140, col="#5a4a7a", a=0.32, seed=6, speed=18, n=7)
    E.motes(cr, T, n=34, box=(150, 200, 1200, 700), col="#d8d0ff", a=0.35 + 0.3 * fl, size=2, rise=3)


def set_sicily(cr):
    """Sicily at night today: the sea, a town's lights, Etna smoking."""
    E.sky(cr, [(0, "#06061a"), (0.5, "#1a1640"), (0.75, "#4a2040")], H * 0.8)
    rng = np.random.default_rng(8)
    for _ in range(140):
        cr.arc(rng.uniform(0, W), rng.uniform(0, 500), rng.uniform(0.8, 2), 0, 2 * math.pi)
        _src(cr, (1, 1, 1, rng.uniform(0.3, 0.8)))
        cr.fill()
    _smooth(cr, [(-20, 900), (300, 820), (700, 520), (860, 360), (1060, 360), (1220, 520), (1600, 800),
                 (1940, 860), (1940, 960), (-20, 960)], close=True, k=0.25)
    _fs(cr, _vg(360, 960, hexc("#3a2a3a"), hexc("#140c18")), 5)
    for k in range(5):                         # old lava rivers down the flank
        x = 900 + k * 40
        cr.move_to(x, 380)
        cr.curve_to(x - 60 + k * 30, 520, x - 140 + k * 70, 700, x - 200 + k * 100, 900)
        _src(cr, hexc("#ff5a1f"), 0.35)
        cr.set_line_width(6)
        cr.stroke()
    cr.rectangle(0, 940, W, 140)               # the sea
    cr.set_source(_vg(940, H, hexc("#141a40"), hexc("#06081a")))
    cr.fill()
    for k in range(40):                        # town lights along the shore
        cr.arc(80 + k * 47 + 10 * math.sin(k), 925 + 8 * math.sin(k * 3), 3, 0, 2 * math.pi)
        _src(cr, hexc("#ffd36b"), 0.9)
        cr.fill()


SHOT_KIND = {"card": "storm", "gaia": "deep", "birth": "deep", "typhon": "stars", "flee": "egypt", "alone": "storm",
             "bolts": "storm", "coils": "storm", "cave": "cave", "floor": "rain", "low": "rain", "hermes": "cave",
             "rise": "storm", "etna": "storm", "erupt": "night"}


def ambience_back(cr, kind, T):
    if kind in ("storm", "rain"):
        E.drifting_clouds(cr, T, [(300, 160, 300, 60, 18), (1300, 120, 340, 64, 12), (800, 260, 260, 50, 24)],
                          lit="#4a2a4a", shade_col="#140a18", a=0.9)
        ph = (T * 0.37) % 1                    # distant sheet lightning
        if ph < 0.05:
            cr.set_source_rgba(0.8, 0.7, 1, 0.25 * (1 - ph / 0.05))
            cr.paint()
    elif kind in ("deep",):
        E.embers(cr, T, n=24, box=(0, 300, W, 700), col="#ff5a1f")
    elif kind == "egypt":
        E.birds(cr, T, n=4, y=300, seed=7, scale=0.6)
    elif kind == "cave":
        cave_life(cr, T)


def ambience_front(cr, kind, T):
    if kind == "storm":
        wind_streaks(cr, T)
        E.embers(cr, T, n=24, box=(0, 400, W, 680), col="#ff7a3a")
        E.grade(cr, "#ff3a4a", 0.12)
        E.vignette(cr, 0.6)
    elif kind == "rain":
        rain(cr, T)
        E.grade(cr, "#3a4a6a", 0.3)
        E.vignette(cr, 0.7)
    elif kind == "deep":
        E.motes(cr, T, n=26, box=(0, 100, W, 900), col="#ff9a6a", a=0.4, size=2.5, rise=14)
        E.grade(cr, "#ff4a1a", 0.14)
        E.vignette(cr, 0.7)
    elif kind == "stars":
        E.grade(cr, "#6a2aff", 0.1)
        E.vignette(cr, 0.55)
    elif kind == "egypt":
        E.motes(cr, T, n=30, box=(0, 600, W, 400), col="#ffe0a0", a=0.4, size=2, rise=4)
        E.grade(cr, "#ffa050", 0.14)
        E.vignette(cr, 0.4)
    elif kind == "cave":
        E.grade(cr, "#6a4aff", 0.12)
        E.vignette(cr, 0.55)
    elif kind == "night":
        E.vignette(cr, 0.5)


def bg(cr, name, fn, T, kind=None):
    cr.set_source_surface(cached(name, fn), 0, 0)
    cr.paint()
    ambience_back(cr, kind or name, T)


def rain(cr, T, n=120, a=0.35):
    rng = np.random.default_rng(21)
    cr.set_line_width(2)
    for _ in range(n):
        x0, sp, ph = rng.uniform(-200, W), rng.uniform(1500, 2100), rng.random()
        y = (ph * (H + 200) + T * sp) % (H + 200) - 100
        x = x0 + (y + 100) * 0.18
        cr.move_to(x, y)
        cr.line_to(x + 8, y + 40)
        _src(cr, (0.75, 0.8, 1, a))
        cr.stroke()


# ====================================================================== drawings
def typhon_eyes(cr, x, y, s, a):
    """Extra fire on the main eyes (head at y - 450 s)."""
    if a <= 0:
        return
    for sx in (-1, 1):
        glow(cr, x + sx * 30 * s, y - 450 * s, 120 * s, hexc("#ff5a1f"), 0.9 * a)
        for k in range(4):
            q = (CLOCK_T[0] * 1.6 + k / 4) % 1
            cr.arc(x + sx * 30 * s + 10 * math.sin(k * 3 + q * 6) * s, y - (450 + 80 * q) * s, (14 - 10 * q) * s,
                   0, 2 * math.pi)
            _src(cr, mix(hexc("#ffe08a"), hexc("#ff3a1a"), q), a * (1 - q))
            cr.fill()


CLOCK_T = [0.0]


def coil_band(cr, x, y, rx, ry, front=True, col="#3f5a3a"):
    """One loop of Typhon's tail around something: back half behind, front half over it."""
    cr.save()
    cr.new_path()
    if front:
        cr.arc(x, y, rx, 0.05, math.pi - 0.05)
    else:
        cr.arc(x, y, rx, math.pi + 0.05, 2 * math.pi - 0.05)
    cr.restore()
    cr.save()
    cr.translate(x, y)
    cr.scale(1, ry / rx)
    cr.new_path()
    if front:
        cr.arc(0, 0, rx, 0.05, math.pi - 0.05)
    else:
        cr.arc(0, 0, rx, math.pi + 0.05, 2 * math.pi - 0.05)
    cr.restore()
    _src(cr, INK)
    cr.set_line_width(44)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.stroke_preserve()
    _src(cr, hexc(col) if front else hexc("#2a3e28"))
    cr.set_line_width(32)
    cr.stroke_preserve()
    _src(cr, hexc("#9bb36a"), 0.6 if front else 0.2)
    cr.set_line_width(10)
    cr.stroke()


def snake_head(cr, x, y, s, sleep=0.0, T=0.0, flip=False):
    """A big guard serpent head resting on its coils (sleep 1 = eyes shut, Zz)."""
    cr.save()
    cr.translate(x, y)
    cr.scale(-s if flip else s, s)
    for k in range(3):
        _ell(cr, -60 + k * 50, 60, 150 - k * 30, 50)
        _fs(cr, _vg(10, 110, hexc("#4a6a3a"), hexc("#2a3e28")), 5)
    breathe = 1 + 0.03 * math.sin(T * 1.6)
    _smooth(cr, [(-60, 0), (-20, -60 * breathe), (90, -50), (150, -10), (110, 30), (-40, 30)], k=0.5)
    _fs(cr, _vg(-60, 30, hexc("#5a7a46"), hexc("#3f5a3a")), 5)
    if sleep > 0.5:
        cr.move_to(30, -30)
        cr.curve_to(42, -22, 58, -22, 70, -30)
        _src(cr, INK)
        cr.set_line_width(5)
        cr.stroke()
    else:
        glow(cr, 50, -30, 40, hexc("#ff5a1f"), 0.8)
        _ell(cr, 50, -30, 12, 9)
        _fs(cr, hexc("#ffe08a"), 3)
    cr.restore()
    if sleep > 0.5:
        for k in range(3):
            q = (T * 0.5 + k / 3) % 1
            hud.pixel_text(cr, "Z", x + (90 + 60 * q) * (-s if flip else s), y - 90 * s - 160 * q, 4 + int(3 * q),
                           hud.WHITE, alpha=1 - q)


def prop_bundle(cr, x, y, ang=0, sp=None, back=False):
    """The stolen tendons: a small glowing golden bundle."""
    if back:
        return
    glow(cr, x, y + 20, 70, hexc("#ffd36b"), 0.8)
    _ell(cr, x, y + 22, 26, 22)
    _fs(cr, _vg(y, y + 44, hexc("#ffe08a"), hexc("#c08a2a")), 4)
    cr.move_to(x - 12, y + 4)
    cr.line_to(x + 12, y + 4)
    _src(cr, INK)
    cr.set_line_width(4)
    cr.stroke()


def bundle_at(cr, x, y, s=1.0):
    cr.save()
    cr.translate(x, y)
    cr.scale(s, s)
    prop_bundle(cr, 0, -22)
    cr.restore()


def animal(cr, kind, x, y, s, T, col):
    """A fleeing god in animal shape: bird, cat, ram or cow (cartoon, running right)."""
    cr.save()
    cr.translate(x, y)
    cr.scale(s, s)
    ph = T * 14
    if kind == "bird":
        flap = math.sin(ph * 0.8)
        _ell(cr, 0, -120, 46, 26)
        _fs(cr, hexc(col), 4)
        _poly(cr, [(-10, -130), (-50, -130 - 70 * flap), (30, -128)])
        _fs(cr, mix(hexc(col), hexc("#ffffff"), 0.2), 4)
        _ell(cr, 46, -132, 18, 16)
        _fs(cr, hexc(col), 4)
        _poly(cr, [(60, -136), (86, -130), (60, -124)])
        _fs(cr, hexc("#ffc93a"), 3)
        cr.arc(50, -136, 3.5, 0, 2 * math.pi)
        _src(cr, INK)
        cr.fill()
        cr.restore()
        return
    body_h = {"cat": 34, "ram": 46, "cow": 56}[kind]
    body_w = {"cat": 70, "ram": 72, "cow": 90}[kind]
    leg = {"cat": 40, "ram": 46, "cow": 50}[kind]
    for k, (lx, p) in enumerate(((-body_w * 0.6, 0), (body_w * 0.55, math.pi), (-body_w * 0.45, math.pi),
                                 (body_w * 0.7, 0))):
        sw = math.sin(ph + p) * 0.6
        cr.move_to(lx, -leg - 6)
        cr.line_to(lx + math.sin(sw) * leg, -6 + 6 * (math.cos(ph + p) > 0))
        _src(cr, INK)
        cr.set_line_width(14)
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.stroke()
    by = -leg - body_h * 0.6 + 4 * math.sin(ph * 2)
    _ell(cr, 0, by, body_w, body_h)
    _fs(cr, hexc(col), 4)
    if kind == "cow":
        for (sx, sy, r) in ((-30, -8, 16), (24, 6, 12)):
            _ell(cr, sx, by + sy, r, r * 0.8)
            _src(cr, (1, 1, 1, 0.9))
            cr.fill()
    if kind == "ram":
        for k in range(7):
            _ell(cr, -body_w + 14 + k * 20, by - body_h * 0.5, 16, 14)
            _fs(cr, mix(hexc(col), hexc("#ffffff"), 0.4), 3)
    hx, hy = body_w + 20, by - body_h * 0.8
    _ell(cr, hx, hy, 30, 26)
    _fs(cr, hexc(col), 4)
    if kind == "cat":
        for sx in (-1, 1):
            _poly(cr, [(hx + sx * 16 - 10, hy - 18), (hx + sx * 18, hy - 46), (hx + sx * 16 + 10, hy - 18)])
            _fs(cr, hexc(col), 3)
        cr.move_to(-body_w, by)
        cr.curve_to(-body_w - 40, by - 20, -body_w - 30, by - 70 + 10 * math.sin(ph), -body_w - 60, by - 80)
        _src(cr, INK)
        cr.set_line_width(12)
        cr.stroke()
    elif kind == "ram":
        cr.arc(hx - 6, hy - 6, 22, math.pi * 0.9, math.pi * 2.4)
        _src(cr, hexc("#c9a46a"))
        cr.set_line_width(10)
        cr.stroke()
    elif kind == "cow":
        for sx in (-1, 1):
            cr.move_to(hx + sx * 14, hy - 20)
            cr.line_to(hx + sx * 30, hy - 40)
            _src(cr, hexc("#f4ead2"))
            cr.set_line_width(8)
            cr.stroke()
    _ell(cr, hx + 8, hy - 4, 7, 9)              # a scared eye
    _fs(cr, hexc("#ffffff"), 2)
    cr.arc(hx + 11, hy - 4, 3.5, 0, 2 * math.pi)
    _src(cr, INK)
    cr.fill()
    cr.restore()


def mountain(cr, x, y, s, rot=0.0, T=0.0, roots=True):
    """A whole mountain, torn out of the ground (base at y)."""
    cr.save()
    cr.translate(x, y)
    cr.rotate(rot)
    cr.scale(s, s)
    if roots:
        for k in range(7):
            rx = -240 + k * 80
            cr.move_to(rx, 0)
            cr.curve_to(rx + 10, 40, rx - 20, 70, rx + 6 * math.sin(T * 3 + k), 110)
            _src(cr, hexc("#5a3a22"))
            cr.set_line_width(10)
            cr.stroke()
        _smooth(cr, [(-300, 0), (-200, 50), (0, 80), (200, 50), (300, 0)], close=True, k=0.4)
        _fs(cr, hexc("#5a3e2a"), 5)
    _poly(cr, [(-300, 0), (-120, -300), (-40, -340), (40, -330), (130, -280), (300, 0)])
    _fs(cr, _vg(-340, 0, hexc("#8a7a6a"), hexc("#4a3a34")), 6)
    _poly(cr, [(-120, -300), (-40, -340), (40, -330), (130, -280), (80, -240), (20, -270), (-40, -230),
               (-80, -270)])
    _fs(cr, hexc("#f4f0ec"), 4)
    for k in range(4):                          # pines on the flanks
        px, py = -200 + k * 120, -60 - 30 * (k % 2)
        _poly(cr, [(px - 16, py), (px, py - 50), (px + 16, py)])
        _fs(cr, hexc("#2f5a34"), 3)
    cr.restore()


def zeus_lying(cr, x, y, s, rot=-math.pi / 2, expr="pain", alpha=1.0):
    """Zeus on the ground; rot rotates around his feet (-pi/2 = flat, head to the left)."""
    cr.save()
    cr.translate(x, y)
    cr.rotate(rot)
    Chibi(ZEUS).draw(cr, Pose(x=0, y=0, s=s, expr=expr, arm_l=(8, 6), arm_r=(14, 10), look=(0, 0.3),
                              legs=3, alpha=alpha))
    cr.restore()


# ====================================================================== shots
def shot_card(cr, t, T):
    bg(cr, "badlands", set_badlands, T, kind="storm")


def shot_gaia(cr, t, T):             # x1: Gaia isn't happy; you locked her children in the dark
    bg(cr, "deep", set_deep, T)
    sky_face(cr, 960, 260, clamp((T - SKYLIKE) / 0.6) * 0.8, T)
    cr.save()
    cam(cr, 1.2 + 0.1 * ease_io(t / 5), 960, 640)
    gp = act(T, Pose(x=960, y=1030, s=1.6, expr="sad", arm_l=(25, -110), arm_r=(25, -110), look=(0, 0.4)),
             [(w("x1", 3), dict(expr="angry", arm_l=(40, 30), arm_r=(40, 30), look=(0.5, 0.3)), 0.5),
              (SKYLIKE, dict(expr="furious", arm_l=(120, -40), arm_r=(120, -40), look=(0, -0.5), head_tilt=0), 0.4)])
    glow(cr, 960, 700, 380, hexc("#ff3a1a"), 0.25 + 0.25 * clamp((T - SKYLIKE) / 0.5))
    Chibi(CAST["gaia"]).draw(cr, gp)
    cr.restore()


def shot_birth(cr, t, T):            # x2: she sends her last and worst child
    bg(cr, "deep", set_deep, T)
    u = clamp((T - w("x2", 2)) / 1.6)
    cr.save()
    cam(cr, 1.0, 960, 540, *shake(T, 14 * u, 17))
    for side in (-1, 1):                      # the ground splits
        _poly(cr, [(960, 1080), (960 + side * 40 * u, 900), (960 + side * 380 * u, 880), (960 + side * 700 * u, 1080)])
        _src(cr, hexc("#ff5a1f"), 0.8 * u)
        cr.fill()
    glow(cr, 960, 900, 600, hexc("#ff5a1f"), 0.7 * u)
    if u > 0:                                  # a shape rising from the crack, only the eyes lit
        cr.push_group()
        draw_typhon(cr, 960, 1500 - 500 * ease_out(u), 1.5, n_heads=9, t=T, wing=u)
        pat = cr.pop_group()
        cr.set_source_rgba(0.05, 0.02, 0.05, 0.95)
        cr.mask(pat)
        for sx in (-1, 1):
            glow(cr, 960 + sx * 45, 1500 - 500 * ease_out(u) - 675, 60, hexc("#ff5a1f"), u)
    Chibi(CAST["gaia"]).draw(cr, Pose(x=260, y=1040, s=1.1, expr="sly", arm_l=(120, -30), arm_r=(20, 15),
                                      look=(0.7, 0)))
    cr.restore()


def shot_typhon(cr, t, T):           # x3: so tall his head scrapes the stars; a hundred heads; eyes of fire
    CLOCK_T[0] = T
    bg(cr, "stars", set_starfield, T)
    u = ease_io(clamp((T - V("x3")) / (HEADS - V("x3") - 0.2)))
    back = ease_io(clamp((T - HEADS + 0.2) / 0.7))
    z = 1.8 - 0.1 * u - 0.7 * back
    fy = 780 - 640 * u + (540 - 140) * back
    cr.save()
    cam(cr, z, 960, fy, *shake(T, 6 * recoil(T, EYES, d=0.8), 9))
    # the head brushes the stars: they scatter
    for k in range(14):
        a = k / 14 * 2 * math.pi
        d = 120 + 260 * clamp((T - w("x3", 5)) / 1.0)
        cr.arc(960 + math.cos(a) * d, 110 + math.sin(a) * d * 0.4, 3, 0, 2 * math.pi)
        _src(cr, (1, 1, 0.85, 0.9 * clamp((T - w("x3", 5)) / 0.3) * (1 - clamp((T - w("x3", 5) - 0.8) / 0.6))))
        cr.fill()
    n = 7 if T < HEADS else 7 + int(10 * clamp((T - HEADS) / 0.8))
    draw_typhon(cr, 960, 1090, 2.05, n_heads=n, t=T, rage=clamp((T - HEADS) / 0.5), wing=clamp((T - EYES) / 0.5))
    typhon_eyes(cr, 960, 1090, 2.05, clamp((T - EYES) / 0.3))
    # you, at his feet, for scale: the camera climbs from you to the stars
    Chibi(ZEUS).draw(cr, Pose(x=520, y=1060, s=0.42, expr="shocked", arm_l=(20, 15), arm_r=(30, 20),
                              look=(0.5, -1.0), lean=-6))
    cr.restore()
    if 0 <= T - EYES < 0.15:
        flash(cr, 0.4 * (1 - (T - EYES) / 0.15), (1, 0.4, 0.1))


ANIMALS = [("bird", "#3a3a3a", 0.0), ("cat", "#e0a040", 0.15), ("ram", "#c9b48a", 0.3), ("cow", "#f4ead2", 0.45),
           ("bird", "#c0392b", 0.6), ("cat", "#2a2a3a", 0.75)]
GODS_FLEE = ["poseidon", "hera", "hades", "demeter", "hestia", "hermes"]
# the parade in Egypt: (animal, start x, row 0 back / 1 front); each wears a sign of its god
PARADE = [("cow", 480, 1), ("ibis", 120, 0), ("horse", -300, 1), ("cat", -660, 0), ("ram", -1040, 1),
          ("goat", -1400, 0)]


def shot_flee(cr, t, T):             # y1: the gods take one look and run; animals; all the way to Egypt
    if T < POOF:
        bg(cr, "badlands", set_badlands, T, kind="storm")
        cr.save()
        cam(cr, 1.0, 960, 560)
        draw_typhon(cr, 1650, 1200, 1.4, t=T, rage=0.5)
        for i, key in enumerate(GODS_FLEE):
            x0 = 260 + i * 150
            pose = Pose(x=x0, y=1040, s=0.95, expr="neutral", arm_l=(20, 15), arm_r=(20, 15), look=(0.7, -0.4))
            pose = act(T, pose, [(w("y1", 3) + i * 0.05, dict(expr="shocked", arm_l=(150, -40), arm_r=(150, -40)),
                                  0.2)])
            if T > RUN_T:
                pose = pose.but(flip=True, expr="scared", **{k: v for k, v in run(T, RUN_T + i * 0.04, POOF + 0.6,
                                                                                  x0, x0 - 900).items()})
            Chibi(CAST[key]).draw(cr, pose)
        cr.restore()
        return
    bg(cr, "egypt", set_egypt, T)
    cr.save()
    cam(cr, 1.0, 960, 560)
    v = T - POOF
    order = sorted(range(len(PARADE)), key=lambda i: PARADE[i][2])          # back row first
    for i in order:
        kind, x0, row = PARADE[i]
        y, sc = (930, 0.8) if row == 0 else (1050, 1.05)
        x = x0 + 330 * v
        if not -400 < x < W + 400:
            continue
        if v < 0.35:                          # the poof: a god vanishes in a cloud, an animal comes out
            p = clamp(v / 0.35)
            for k in range(8):
                a_ = k / 8 * 2 * math.pi
                _ell(cr, x + math.cos(a_) * 90 * p, y - 120 + math.sin(a_) * 60 * p, 60 * (1 - p) + 14,
                     44 * (1 - p) + 10)
                _src(cr, (1, 1, 1, 0.95 * (1 - p)))
                cr.fill()
            if p < 0.5:
                continue
        dust(cr, x - 90 * sc, y, (T * 2 + i * 0.3) % 0.9, a=0.5, n=5)
        god, col = god_animal(cr, kind, x, y, sc, T + i * 0.37)
        top = {"ibis": 330, "cat": 250}.get(kind, 300) * sc
        hud.chip(cr, god, x + 40 * sc, y - top - 60, px=4, bg=hexc(col), fg=hud.INK)
    cr.restore()


def shot_alone(cr, t, T):            # y2: you stay. Alone.
    bg(cr, "badlands", set_badlands, T, kind="storm")
    cr.save()
    cam(cr, 1.0 + 0.25 * ease_io(t / 3), 760, 640)
    cr.push_group()
    draw_typhon(cr, 1500, 1260, 1.55, n_heads=11, t=T)
    pat = cr.pop_group()
    cr.set_source_rgba(0.06, 0.02, 0.06, 0.92)
    cr.mask(pat)
    for sx in (-1, 1):
        glow(cr, 1500 + sx * 46, 1260 - 698, 50, hexc("#ff5a1f"), 0.9)
    zp = act(T, Pose(x=620, y=1020, s=1.2, expr="scared", arm_l=(20, 15), arm_r=(30, 20), look=(0.4, 0),
                     hold_r=prop_bolt(150)),
             [(w("y2", 1), dict(expr="determined", arm_r=(150, -30), look=(0.7, -0.4), lean=-4), 0.5)])
    Chibi(ZEUS).draw(cr, zp)
    cr.restore()


def shot_bolts(cr, t, T):            # y3: bolt after bolt; he keeps coming
    bg(cr, "badlands", set_badlands, T, kind="storm")
    adv = ease_io(clamp((T - V("y3")) / (B.next_t("bolts") - V("y3"))))
    tx = 1560 - 260 * adv
    cr.save()
    cam(cr, 1.0, 960, 560, *shake(T, 8 * max([recoil(T, b + 0.25, d=0.3) for b in BOLT_T] + [0]), 23))
    draw_typhon(cr, tx, 1230, 1.3, n_heads=13, t=T, rage=0.6, wing=0.4)
    for b in BOLT_T:
        u = (T - b) / 0.25
        if 0 <= u < 1:
            x, y = 520 + (tx - 520) * u, 560 + (760 - 560) * u
            speed_lines(cr, x, y, math.atan2(200, tx - 520) + math.pi, n=5, length=200, a=0.9, col=(0.7, 0.9, 1))
            glow(cr, x, y, 80, hexc("#4fc3ff"), 0.9)
            cr.save()
            cr.translate(x, y)
            cr.rotate(math.atan2(200, tx - 520) + math.pi / 2)
            prop_bolt(120)(cr, 0, 60, 0, ZEUS, True)
            cr.restore()
        v = T - b - 0.25
        if 0 <= v < 0.35:
            glow(cr, tx - 20, 760, 180 * (1 - v / 0.35) + 40, hexc("#fff6b0"), 1 - v / 0.35)
            _sparkle(cr, tx - 20, 760, 60 * (1 - v / 0.35))
    ph = min([(T - b) for b in BOLT_T if T >= b - 0.3] + [9])
    arm = (175, -60) if ph < -0.05 or ph > 0.3 else (80, 20)
    zp = Pose(x=460, y=1020, s=1.25, expr="furious", arm_l=(40, 20), arm_r=arm, lean=-8 if arm[0] > 100 else 10,
              look=(0.7, -0.2), hold_r=prop_bolt(150) if arm[0] > 100 else None)
    if T > w("y3", 8):
        zp = act(T, zp, [(w("y3", 8), dict(expr="shocked", arm_r=(30, 20), lean=-6, hold_r=None), 0.3)])
    Chibi(ZEUS).draw(cr, zp)
    cr.restore()


def shot_coils(cr, t, T):            # y4: coils, your own sickle, the tendons
    bg(cr, "badlands", set_badlands, T, kind="storm")
    cut = clamp((T - CUT) / 0.2)
    cr.save()
    cam(cr, 1.25 + 0.2 * ease_io(t / 4), 960, 600, *shake(T, 16 * recoil(T, CUT, d=0.6) + 4 * (T > COIL), 29))
    draw_typhon(cr, 1460, 1250, 1.35, n_heads=13, t=T, rage=0.8, wing=0.6)
    lift = 60 * ease_io(clamp((T - COIL) / 1.0))
    bands = [(960, 960 - lift - k * 90, 150 - 6 * k, 50) for k in range(4)]
    nb = int(4 * clamp((T - COIL) / 1.0) + 0.999)
    for (x, y, rx, ry) in bands[:nb]:
        coil_band(cr, x, y, rx, ry, front=False)
    zp = act(T, Pose(x=960, y=1030 - lift, s=1.35, expr="shocked", arm_l=(150, -40), arm_r=(150, -40), look=(0.5, 0)),
             [(COIL + 0.4, dict(expr="pain", arm_l=(10, 10), arm_r=(10, 10)), 0.4),
              (CUT, dict(expr="pain", head_tilt=14, lean=6), 0.2)])
    Chibi(ZEUS).draw(cr, zp)
    for (x, y, rx, ry) in bands[:nb]:
        coil_band(cr, x, y, rx, ry, front=True)
    if T > SICKLE - 0.2:                       # the sickle, raised high in a tail tip
        s_up = ease_out(clamp((T - SICKLE + 0.2) / 0.4))
        sx, sy = 1260, 520 - 80 * s_up + 120 * ease_in(clamp((T - CUT + 0.15) / 0.15))
        cr.move_to(1460, 900)
        cr.curve_to(1500, 700, 1300, 640, sx, sy + 40)
        _src(cr, INK)
        cr.set_line_width(34)
        cr.stroke_preserve()
        _src(cr, hexc("#3f5a3a"))
        cr.set_line_width(22)
        cr.stroke()
        cr.save()
        cr.translate(sx, sy)
        cr.rotate(-0.6 - 1.4 * clamp((T - CUT + 0.15) / 0.15))
        prop_sickle(170)(cr, 0, 0, 0, ZEUS, True)
        cr.restore()
        if T < CUT:
            _sparkle(cr, sx + 40, sy - 70, 30 * abs(math.sin(T * 8)))
    cr.restore()
    if cut > 0:
        q = T - CUT
        if q < 0.25:
            flash(cr, 0.8 * (1 - q / 0.25), (1, 0.15, 0.1))
        cr.set_source_rgba(0.35, 0.35, 0.4, 0.45 * clamp(q / 0.8))
        cr.set_operator(cairo.OPERATOR_HSL_SATURATION)
        cr.paint()
        cr.set_operator(cairo.OPERATOR_OVER)


def shot_cave(cr, t, T):             # y5: he hides them in a cave
    bg(cr, "cave", set_cave, T)
    cr.save()
    cam(cr, 1.0, 960, 560)
    u = clamp((T - V("y5")) / 1.6)
    tip = (-100 + 1500 * ease_io(min(1, u * 1.4)), 760 - 40 * math.sin(math.pi * u))
    back = ease_in(clamp((T - V("y5") - 1.6) / 0.8))
    tipx = tip[0] - 1400 * back
    cr.move_to(-100, 820)
    cr.curve_to(300, 900, tipx - 400, 640, tipx, tip[1])
    _src(cr, INK)
    cr.set_line_width(64)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.stroke_preserve()
    _src(cr, hexc("#3f5a3a"))
    cr.set_line_width(48)
    cr.stroke()
    bx = min(tipx, 1380) if back == 0 else 1380
    bundle_at(cr, bx, 780 if back > 0 or u >= 1 / 1.4 else tip[1] + 10, 1.4)
    if back > 0:
        snake_head(cr, 1560, 860, 1.0, sleep=0.0, T=T, flip=True)
    cr.restore()


def shot_floor(cr, t, T):            # z1: the king of the gods lies on the floor
    bg(cr, "badlands", set_badlands, T, kind="rain")
    cr.save()
    cam(cr, 1.15 + 0.25 * ease_io(t / 5), 900, 820)
    try_up = recoil(T, w("z1", 9), 1.0, 0.9)     # "He can't even stand": he tries, and slumps
    zeus_lying(cr, 1100, 990, 1.25, rot=-math.pi / 2 + 0.35 * try_up, expr="pain" if try_up > 0.1 else "sad")
    for k in range(6):                          # splashes around him
        q = (T * 1.7 + k / 6) % 1
        _ell(cr, 620 + k * 110, 1010, 30 * q, 8 * q)
        _src(cr, (0.8, 0.85, 1, 0.6 * (1 - q)))
        cr.set_line_width(2)
        cr.stroke()
    cr.restore()


def shot_low(cr, t, T):              # z2-z4: the lowest point; the puddle; "against yourself"
    bg(cr, "badlands", set_badlands, T, kind="rain")
    cr.save()
    cam(cr, 1.0 + 0.12 * ease_io(t / 12), 900, 540)
    _smooth(cr, [(-40, H + 40), (-40, 700), (500, 690), (1200, 710), (1960, 690), (1960, H + 40)], close=True, k=0.4)
    _fs(cr, _vg(690, H, hexc("#3a2828"), hexc("#120a0e")), 0)
    zeus_lying(cr, 1720, 660, 2.0, expr="sad")
    # a rain puddle by his face, with a reflection that becomes his father
    px, py = 620, 830
    cr.save()
    _ell(cr, px, py, 300, 75)
    cr.clip()
    cr.set_source(_vg(py - 75, py + 75, hexc("#4a3a6a"), hexc("#1a1a2a")))
    cr.paint()
    kro = clamp((T - SELF + 0.2) / 0.5) * (1 - clamp((T - V("z4") - 0.6) / 0.6))
    wob = 4 * math.sin(T * 3)
    cr.translate(px + wob, py)
    cr.scale(1, 0.62)
    for key, expr, a in (("zeus_young", "sad", 0.75 * (1 - kro)), ("kronos", "smug", 0.85 * kro)):
        if a > 0:
            cr.push_group()
            chibi_portrait(key, expr)(cr, 0, 0, 230)
            cr.pop_group_to_source()
            cr.paint_with_alpha(a)
    if kro > 0:
        for sx in (-1, 1):
            glow(cr, sx * 26, -10, 34, hexc("#ff7a2a"), kro)
    cr.restore()
    for k in range(5):                          # ripples
        q = (T * 0.9 + k / 5) % 1
        _ell(cr, px - 180 + k * 90, py - 10 + 20 * (k % 2), 60 * q, 14 * q)
        _src(cr, (0.8, 0.85, 1, 0.5 * (1 - q)))
        cr.set_line_width(2)
        cr.stroke()
    _ell(cr, px, py, 300, 75)
    _src(cr, INK, 0.6)
    cr.set_line_width(4)
    cr.stroke()
    cr.restore()


def shot_hermes(cr, t, T):           # z5: Hermes sneaks in and steals them back
    bg(cr, "cave", set_cave, T)
    cr.save()
    cam(cr, 1.0, 960, 560)
    snake_head(cr, 1560, 860, 1.0, sleep=1.0, T=T, flip=True)
    if T < STEAL:
        bundle_at(cr, 1380, 780, 1.4)
        d = walk(T, V("z5") - 0.3, STEAL, -120, 1270, hz=1.1, lift=0.9, swing=10)
        hp = Pose(y=1040 + d.pop("bob") * 0.3, s=1.3, expr="sly", arm_l=(110, -120), arm_r=(60, -40), look=(0.8, 0),
                  lean=10, head_tilt=-6, **{k: v for k, v in d.items() if k not in ("arm_l", "arm_r", "lean")})
    else:
        d = run(T, STEAL + 0.25, STEAL + 1.4, 1270, -300)
        hp = Pose(y=1040 - d.pop("bob"), s=1.3, flip=True, expr="grin", arm_l=d.pop("arm_l"), arm_r=(150, -20) if d.pop("arm_r") else None,
                  look=(-0.8, 0), hold_r=prop_bundle, **d)
        speed_lines(cr, hp.x + 160, 860, 0, n=6, length=220, a=0.7 * clamp((T - STEAL - 0.25) / 0.2))
    Chibi(CAST["hermes"]).draw(cr, hp)
    cr.restore()


def shot_rise(cr, t, T):             # z6: you rise; this time you don't miss
    bg(cr, "badlands", set_badlands, T, kind="storm")
    up = ease_out(clamp((T - RISE) / 0.8))
    cr.save()
    cam(cr, 1.1, 960, 580, *shake(T, 28 * recoil(T, MISS + 0.2, d=0.8), 31))
    draw_typhon(cr, 1520, 1240, 1.35, n_heads=13, t=T, rage=0.5 * (1 - clamp((T - MISS - 0.2) / 0.3)), wing=0.5)
    glow(cr, 640, 760, 360, hexc("#ffd36b"), 0.6 * up)
    for k in range(10):                         # a ring of light lifting him
        a = k / 10 * 2 * math.pi + T
        _sparkle(cr, 640 + math.cos(a) * 200, 760 + math.sin(a) * 260 - 200 * up, 14 * up)
    cr.save()
    cr.translate(640, 1030)
    cr.rotate(-math.pi / 2 * (1 - up))
    zp = act(T, Pose(x=0, y=0, s=1.35, expr="pain", arm_l=(20, 15), arm_r=(25, 30), look=(0.6, -0.2)),
             [(RISE + 0.4, dict(expr="determined", arm_r=(150, -30), hold_r=prop_bolt(180)), 0.4),
              (MISS - 0.35, dict(arm_r=(175, -60), lean=-10), 0.25),
              (MISS, dict(arm_r=(80, 20), lean=14, expr="furious", hold_r=None), 0.1)])
    Chibi(ZEUS).draw(cr, zp)
    cr.restore()
    hit = MISS + 0.2
    if MISS <= T < hit:
        u = (T - MISS) / 0.2
        speed_lines(cr, 640 + 880 * u, 560 + 120 * u, math.pi + 0.13, n=8, length=300, a=0.9, col=(0.7, 0.9, 1))
    if T >= hit:
        v = T - hit
        sky_bolt(cr, 1520, -20, 760, 13, clamp(1 - v / 0.5))
        glow(cr, 1520, 700, 420 * clamp(1 - v / 0.8) + 60, hexc("#fff6b0"), clamp(1 - v / 0.8))
    cr.restore()
    if 0 <= T - hit < 0.2:
        flash(cr, 1 - (T - hit) / 0.2)


def shot_etna(cr, t, T):             # z7: a whole mountain on him. Mount Etna.
    bg(cr, "badlands", set_badlands, T, kind="storm")
    cr.save()
    cam(cr, 1.0, 960, 540, *shake(T, 40 * recoil(T, LAND, d=1.2), 37))
    landed = T >= LAND
    if not landed:
        draw_typhon(cr, 1450, 1240, 1.15, n_heads=13, t=T, rage=0.3)
    zp = act(T, Pose(x=520, y=1030, s=1.3, expr="determined", arm_l=(150, -20), arm_r=(150, -20), look=(0.3, -0.8)),
             [(LIFT, dict(arm_l=(175, -10), arm_r=(175, -10), expr="furious", legs=12), 0.4),
              (HURL - 0.1, dict(arm_l=(110, -20), arm_r=(110, -20), lean=14, look=(0.8, -0.2)), 0.2)])
    J = Chibi(ZEUS).draw(cr, zp)
    hx = 520 + (J["hand_l"][0] + J["hand_r"][0]) / 2 * 1.3
    hy = 1030 + (J["hand_l"][1] + J["hand_r"][1]) / 2 * 1.3
    if T < HURL:
        rip = ease_out(clamp((T - LIFT) / 0.5))
        mountain(cr, hx, hy + 120 * (1 - rip), 0.75, T=T)
        for k in range(8):
            q = ((T - LIFT) * 2 + k / 8) % 1
            cr.arc(hx - 200 + k * 55, hy + 60 + 300 * q, 8, 0, 2 * math.pi)
            _src(cr, (0.5, 0.4, 0.3, 0.8 * (1 - q) * rip))
            cr.fill()
    else:
        u = clamp((T - HURL) / (LAND - HURL))
        mx = hx + (1450 - hx) * u
        my = hy + (1110 - hy) * ease_in(u) - 380 * math.sin(math.pi * u)
        mountain(cr, mx, my, 0.75 + 0.85 * u, rot=0.3 * math.sin(math.pi * u), T=T, roots=not landed)
        if not landed:
            speed_lines(cr, mx - 200, my - 100, math.pi + 0.3, n=6, length=260, a=0.6)
        else:
            for k in range(4):                  # a few snake heads still wriggling out from under it
                a = math.pi * (1.1 + 0.26 * k)
                L = 120 * clamp((T - LAND - 0.3) / 0.6)
                x0, y0 = 1450 + math.cos(a) * 330, 1160
                cr.move_to(x0, y0)
                cr.curve_to(x0, y0 - L * 0.5, x0 + 30 * math.sin(T * 4 + k), y0 - L, x0 + 20 * math.sin(T * 3 + k),
                            y0 - L * 1.2)
                _src(cr, hexc("#3f5a3a"))
                cr.set_line_width(18)
                cr.stroke()
            dust(cr, 1450, 1080, T - LAND, a=1.0, n=16, w=3.0)
    cr.restore()


LAVA_PATHS = [((960 + k * 30, 372), (960 + k * 30 + 120 * (-1) ** k, 520), (960 + k * 150 - 100 * (-1) ** k, 700),
               (960 + k * 210, 905)) for k in (-3, -2, -1, 1, 2, 3)]


def _bez(p, u):
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = p
    v = 1 - u
    return (v ** 3 * x0 + 3 * v * v * u * x1 + 3 * v * u * u * x2 + u ** 3 * x3,
            v ** 3 * y0 + 3 * v * v * u * y1 + 3 * v * u * u * y2 + u ** 3 * y3)


def shot_erupt(cr, t, T):            # z8: every time it erupts, that's Typhon
    bg(cr, "sicily", set_sicily, T, kind="night")
    e = clamp((T - ERUPT + 0.3) / 0.6)
    fl = fx.lightning_flicker(T, seed=12, rate=1.3) * e
    cr.save()
    cam(cr, 1.0 + 0.15 * ease_io(t / 5), 960, 460, *shake(T, 8 * recoil(T, ERUPT, d=1.0), 17))
    # the sky over the mountain glows; the ash column towers up and spreads under the stars
    glow(cr, 960, 300, 520 + 260 * e, hexc("#ff4a1a"), 0.35 + 0.35 * e)
    fx.smoke(cr, 960, 360, T, seed=1, h=760, w=1.8 + 0.9 * e, a=0.95, lit="#ff7a3a", dark="#4a363c", n=14,
             speed=0.12, drift=30)
    fx.smoke(cr, 900, 330, T, seed=2, h=560, w=1.4 + 0.7 * e, a=0.85, lit="#ffa04a", dark="#5a4246", n=10,
             speed=0.16, drift=-50)
    glow(cr, 960, 330, 260, hexc("#ff7a2a"), 0.45 + 0.3 * e)        # the underside of the column, lit by the vent
    # lightning inside the ash cloud (volcanic lightning)
    if fl > 0:
        rng = np.random.default_rng(int(T * 3))
        x0 = 960 + rng.uniform(-200, 200)
        sky_bolt(cr, x0, 40 + rng.uniform(0, 60), 220, int(T * 3) % 50, fl)
        glow(cr, x0, 120, 300, hexc("#c8b8ff"), 0.4 * fl)
    # rivers of lava crawling down the flanks (bright pulses flowing along each channel)
    for k, path in enumerate(LAVA_PATHS):
        reach = clamp((T - ERUPT + 0.2 - k * 0.12) / 2.2) * 0.9 + 0.1
        n = 40
        cr.move_to(*_bez(path, 0))
        for i in range(1, n + 1):
            cr.line_to(*_bez(path, reach * i / n))
        path_ = cr.copy_path()
        _src(cr, hexc("#5a1208"), 0.9)
        cr.set_line_width(26)
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.set_line_join(cairo.LINE_JOIN_ROUND)
        cr.stroke()
        cr.append_path(path_)
        _src(cr, hexc("#ff4a1a"), 0.7 + 0.3 * e)
        cr.set_line_width(13)
        cr.stroke()
        cr.append_path(path_)
        _src(cr, hexc("#ffd36b"), 0.5 * e)
        cr.set_line_width(4)
        cr.stroke()
        for j in range(5):
            u = ((T * 0.25 + j / 5 + k * 0.13) % 1) * reach
            px, py = _bez(path, u)
            glow(cr, px, py, 40, hexc("#ffd36b"), 0.6)
    # the lava fountain in the crater: a spray of molten rock, white-hot at its root
    glow(cr, 960, 370, 200 + 120 * e, hexc("#ffd36b"), 0.8)
    rngf = np.random.default_rng(11)
    for k in range(int(90 * (0.3 + 0.7 * e))):
        per = rngf.uniform(0.7, 1.2)
        u = ((T + rngf.random() * per) % per) / per
        vx, vy = rngf.uniform(-90, 90), rngf.uniform(320, 520) * (0.4 + 0.6 * e)
        x = 960 + vx * u
        y = 372 - vy * u + vy * u * u * 1.1
        r = rngf.uniform(4, 9) * (1 - 0.5 * u)
        cr.arc(x, y, r, 0, 2 * math.pi)
        _src(cr, mix(hexc("#fff6c0"), hexc("#ff3a1a"), u))
        cr.fill()
    rng = np.random.default_rng(3)
    for k in range(60):                         # lava bombs with glowing trails
        st = ERUPT + rng.uniform(-0.2, 3.2)
        u = (T - st) / 1.3
        if 0 <= u < 1:
            vx = rng.uniform(-340, 340)
            hgt = rng.uniform(380, 620)
            pts = [(960 + vx * v, 360 - hgt * v * 1.6 + hgt * 1.6 * v * v) for v in (max(0, u - 0.08), u)]
            cr.move_to(*pts[0])
            cr.line_to(*pts[1])
            _src(cr, (1, 0.5, 0.15, 0.6 * (1 - u)))
            cr.set_line_width(6)
            cr.stroke()
            cr.arc(*pts[1], rng.uniform(5, 11), 0, 2 * math.pi)
            _src(cr, mix(hexc("#fff0a0"), hexc("#ff3a1a"), u))
            cr.fill()
    eyes = clamp((T - w("z8", 7)) / 0.5)        # "...that's Typhon": two eyes open in the smoke
    if eyes > 0:
        for sx in (-1, 1):
            glow(cr, 960 + sx * 70, 140, 70, hexc("#ff5a1f"), eyes)
            _poly(cr, [(960 + sx * 40, 140), (960 + sx * 100, 128), (960 + sx * 96, 150), (960 + sx * 44, 152)])
            _src(cr, hexc("#ffe08a"), eyes)
            cr.fill()
    # the sea mirrors the fire; the town lights tremble
    for k in range(10):
        y = 950 + k * 12
        wob = 20 * math.sin(T * 2 + k)
        cr.move_to(880 + wob - k * 6, y)
        cr.line_to(1040 + wob + k * 6, y)
        _src(cr, (1, 0.45, 0.15, (0.5 - k * 0.045) * (0.5 + 0.5 * e)))
        cr.set_line_width(5)
        cr.stroke()
    cr.restore()
    fx.sparks_up(cr, T, (600, 100, 700, 500), n=int(40 * e) + 6, seed=4, col="#ffb347", speed=160, swirl=50)
    fx.heat_tint(cr, 0.12 + 0.12 * e, y0=H * 0.2)
    if fl > 0:
        cr.set_source_rgba(0.7, 0.65, 1, 0.12 * fl)
        cr.paint()
    fade = clamp((T - (END - 0.8)) / 0.7)
    if fade > 0:
        cr.set_source_rgba(0, 0, 0, fade)
        cr.paint()


SHOT_FN = {k[5:]: v for k, v in dict(globals()).items() if k.startswith("shot_")}


# ====================================================================== HUD
def boss_hp(T):
    if T < BOLT_T[0] + 0.25:
        return 1.0
    v = 1.0 - 0.015 * sum(1 for b in BOLT_T if T > b + 0.25)
    if T > MISS + 0.2:
        v -= 0.45 * clamp((T - MISS - 0.2) / 0.4)
    if T > LAND:
        v = min(v, 0.55 * (1 - clamp((T - LAND) / 0.6)))
    return max(0.0, v)


def zeus_hp(T):
    if T < COIL:
        return 1.0
    if T < RISE + 0.3:
        return max(0.04, 1 - 0.3 * clamp((T - COIL) / 1.0) - 0.66 * clamp((T - CUT) / 0.3))
    return 0.04 + 0.96 * clamp((T - RISE - 0.3) / 0.8)


def hud_layer(cr, T):
    hud.level_card(cr, T, 6, "THE STORM BENEATH", total=9, dur=B.card)
    hud.stage_tag(cr, T - (V("x1") + 0.3), "DEEP IN THE EARTH", dur=2.6, accent=hud.RED)
    hud.player_card(cr, T - (V("x3") + 0.1), "TYPHON", "LAST CHILD OF GAIA", lvl="???", dur=2.8, player="BOSS",
                    accent=hud.RED)
    hud.callout(cr, T - (w("x3", 5) + 0.1), "STARS", 1500, 200, 1180, 140, col=hud.WHITE, dur=1.4)
    hud.score_pop(cr, T - (HEADS + 0.2), "x100", 1400, 420, col=hud.ORANGE, px=10)
    if T0["typhon"] + 0.3 < T < B.next_t("etna") + 1.0 and T > BOLT_T[0] - 2.5 or T0["typhon"] + 3.2 < T < T0["flee"]:
        a = 1.0 if T < LAND + 0.8 else clamp((LAND + 1.4 - T) / 0.6)
        if a > 0 and not (T0["cave"] <= T < T0["rise"]):
            v = boss_hp(T)
            hud.panel(cr, W / 2 - 520, 40, 1040, 70, border=hud.RED, step=5)
            hud.pixel_text(cr, "TYPHON", W / 2 - 500, 58, 5, hud.RED)
            cr.rectangle(W / 2 - 300, 58, 800 * v, 34)
            _src(cr, hud.RED)
            cr.fill()
    if T0["flee"] <= T < T0["bolts"]:
        n = 6 if T < RUN_T else (1 if T > RUN_T + 0.6 else 6 - int(5 * (T - RUN_T) / 0.6))
        hud.chip(cr, f"PARTY {n}/6", 70, 160, px=5, bg=hud.CYAN if n > 1 else hud.RED)
    hud.stage_tag(cr, T - (POOF + 0.2), "EGYPT", dur=2.4, accent=hud.GOLD)
    if T0["low"] <= T < T0["hermes"]:
        hud.chip(cr, "HP 1", 70, 70, px=6, bg=hud.RED)
    elif T0["bolts"] <= T < T0["cave"] or T0["floor"] <= T < T0["low"] or T0["rise"] <= T < T0["erupt"]:
        v = zeus_hp(T)
        hud.panel(cr, 60, H - 170, 520, 100, border=hud.CYAN, step=5)
        hud.pixel_text(cr, "ZEUS", 80, H - 150, 5, hud.WHITE)
        col = hud.GREEN if v > 0.5 else (hud.ORANGE if v > 0.2 else hud.RED)
        if v > 0.2 or int(T * 4) % 2:
            cr.rectangle(220, H - 150, 330 * v, 30)
            _src(cr, col)
            cr.fill()
        if v < 0.06:
            hud.pixel_text(cr, "HP 1", 560, H - 150, 5, hud.RED)
    hud.score_pop(cr, T - (CUT + 0.2), "CRITICAL", 960, 300, col=hud.RED, px=9)
    hud.stage_tag(cr, T - (V("y5") + 0.2), "A CAVE IN CILICIA", dur=2.2, accent=hud.MAGENTA)
    hud.save_game(cr, T - SUB, y=180, dur=2.8, click_t=0.9)
    hud.choose_box(cr, T - (V("z4") - 0.1), ["TRUST?", "SWALLOW?"], y=160, dur=2.4, pick_t=9)
    t_son = V("z5") + 1.0
    hx = walk(t_son + 0.4, V("z5") - 0.3, STEAL, -120, 1270)["x"]
    hud.callout(cr, T - t_son, "YOUR SON", hx + 250, 300, hx + 40, 640, col=hud.CYAN, dur=1.8)
    hud.score_pop(cr, T - (STEAL + 0.1), "ITEM STOLEN BACK!", 1100, 420, col=hud.GOLD, px=6)
    hud.score_pop(cr, T - (MISS + 0.3), "DIRECT HIT", 1400, 300, col=hud.GOLD, px=9)
    if T > LAND + 0.2:
        k = back_out(clamp((T - LAND - 0.2) / 0.3))
        a = clamp((B.next_t("etna") - T) / 0.3)
        if a > 0 and k > 0:
            cr.save()
            cr.translate(W / 2, 360)
            cr.scale(k, k)
            cr.push_group()
            hud.pixel_text(cr, "K.O.", 0, -60, 22, (hud.GOLD, hud.ORANGE), align="center")
            cr.pop_group_to_source()
            cr.paint_with_alpha(a)
            cr.restore()
    hud.stage_tag(cr, T - (w("z7", 7)), "MOUNT ETNA", dur=1.6, accent=hud.ORANGE)
    hud.stage_tag(cr, T - (V("z8") + 0.2), "SICILY • TODAY", dur=2.6, accent=hud.ORANGE)


# ====================================================================== audio
def build_audio():
    m = K.Mix(END)
    from episodes.zeus import amb as AMB                    # the scene's room: stereo ambience beds
    for c in AMB.cues(__name__.rsplit(".", 1)[-1], globals().get("T0") or dict(SHOTS), END):
        m.amb(*c)
    from episodes.zeus import foley                        # scene-change whooshes and the extra events
    for clip, t, pk, mx, rate in foley.cues(__name__.rsplit(".", 1)[-1], globals().get("T0") or dict(SHOTS), END):
        m.lib(clip, t, pk, mx, rate)
    m.bed("cave_drips", T0["gaia"], T0["typhon"], -32, fade=0.6)
    m.lib("heartbeat", V("x1") + 0.3, -32, 2.0)
    m.lib("magic_spell", SKYLIKE - 0.1, -28)
    m.lib("rock_break_small", w("x2", 2), -22)
    m.lib("cinematic_boom", w("x2", 5), -20)
    m._place(A.lp(A.noise(2.5, 6), 90) * np.linspace(0.2, 1, int(2.5 * A.SR)), w("x2", 2), -18)
    m.lib("monster_roar_low", V("x3") + 0.1, -18, 2.5)
    m.lib("whoosh_cinematic", w("x3", 4), -26)
    for k in range(5):
        m._place(A.bp(A.noise(0.5, 30 + k), 2500, 7000) * np.hanning(int(0.5 * A.SR)), HEADS + k * 0.15, -32)
    m.lib("fire_crackle", EYES, -22, 1.6)
    m.lib("monster_roar_low", EYES + 0.1, -20, 2.0, rate=0.85)
    m.retro("sfx_sounds_pause1_in", w("y1", 3), -30)
    for k in range(6):
        m.retro("sfx_menu_move1", RUN_T + k * 0.08, -32)
    m._place(A.sfx_poof(), POOF, -24)
    m.lib("eagle_screech", POOF + 0.4, -30, 1.2)
    m.lib("goat_bleat", POOF + 0.9, -30, 1.0)
    m.bed("wind_grass", T0["alone"], T0["cave"], -30, fade=0.6)
    m.lib("thunder_clap", V("y2") + 0.2, -26, 2.5)
    for b in BOLT_T:
        m.lib("lightning_strike", b, -24, 0.6, rate=1.1)
        m.retro("sfx_sounds_impact3", b + 0.25, -26)
    m.lib("monster_roar_low", w("y3", 8), -22, 1.6)
    m._place(A.sfx_creak(), COIL, -26)
    m.lib("heavy_impact", COIL + 0.4, -24, rate=0.8)
    m.retro("sfx_menu_select1", SICKLE, -26)
    m.lib("sword_clash", CUT - 0.05, -22, 0.5)
    m.retro("sfx_damage_hit2", CUT, -18)
    m.lib("heartbeat", CUT + 0.4, -28, 2.5)
    m.lib("whoosh_cinematic", V("y5"), -28)
    m.bed("cave_drips", T0["cave"], T0["floor"], -30, fade=0.4)
    m.bed("cave_drips", T0["hermes"], T0["rise"], -30, fade=0.4)
    rain_bed = A.lp(A.noise(T0["hermes"] - T0["floor"], 11), 4000)
    m._place(rain_bed, T0["floor"], -30, fade=0.8, mx=T0["hermes"] - T0["floor"])
    m.lib("heartbeat", V("z1") + 0.2, -26, 6.0)
    m.retro("sfx_menu_select1", SUB + 0.9, -22)
    m.retro("sfx_coin_double1", SUB + 1.2, -24)
    m.lib("magic_spell", SELF - 0.2, -26)
    m.retro("sfx_sounds_pause1_in", V("z4"), -26)
    for k in range(6):
        m._place(A.sfx_step(k), V("z5") + 0.2 + k * 0.32, -36)
    m.retro("sfx_coin_double1", STEAL + 0.05, -22)
    m.lib("whoosh_cinematic", STEAL + 0.3, -24)
    m.retro("sfx_sounds_powerup3", RISE + 0.2, -20)
    m.lib("magic_spell", RISE, -26)
    m.lib("whoosh_cinematic", MISS - 0.1, -22)
    m.lib("lightning_strike", MISS + 0.15, -14)
    m.lib("thunder_clap", MISS + 0.25, -16, 3.0)
    m.lib("monster_roar_low", MISS + 0.4, -20, 2.0, rate=1.1)
    m.lib("rock_break_small", LIFT + 0.1, -20)
    m._place(A.lp(A.noise(1.2, 9), 200), LIFT, -20)
    m.lib("whoosh_cinematic", HURL - 0.05, -18)
    m.lib("heavy_impact", LAND, -10)
    m.lib("cinematic_boom", LAND + 0.03, -12)
    m.lib("rock_break_small", LAND + 0.2, -18)
    m.retro("sfx_sounds_fanfare1", LAND + 0.5, -20)
    m._place(A.lp(A.noise(END - V("z8") + 0.3, 12), 150), V("z8") - 0.3, -24, fade=1.5, mx=END - V("z8") + 0.3)
    m.lib("cinematic_boom", ERUPT - 0.1, -20)
    m.lib("fire_crackle", ERUPT, -26, 3.0)
    m.lib("monster_roar_low", w("z8", 7), -28, 2.0, rate=0.8)
    return m.render(BATTLE, music_offset=100, narr=B.N, voice=B.voice, end=END,
                    music2=(MUSIC, T0["erupt"] - 0.2, 120, 1.5, -2),
                    dips=[(T0["floor"] - 0.3, RISE, -12)])


frame = B.main(SHOT_FN, hud_layer, build_audio, kinds=SHOT_KIND, amb_front=ambience_front)

if __name__ == "__main__":
    B.cli(build_audio)
