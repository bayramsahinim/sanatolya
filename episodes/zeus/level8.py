"""LEVEL 8 of "Your Life as Zeus": THE THIEF OF FIRE (Prometheus, Thetis).

    python -m episodes.zeus.level8 [out.mp4] [--frames 5,12.5]
"""
import math

import numpy as np

from cinecode import hud, env as E, audio as A, levelkit as K
from cinecode.chibi import Chibi, Pose, INK, glow, draw_baby, prop_torch, _fs, _smooth, _ell, _src, _poly, _sparkle, _limb
from cinecode.core import W, H, hexc, mix, clamp, ease_out, ease_io, ease_in, shake
from cinecode.motion import act, walk, run, recoil, hop, nod
from episodes.zeus.cast import CAST, KOURES
from episodes.zeus.hook import cam, cached, _vg, whisper, crown, set_olympus, MUSIC
from episodes.zeus.hud_preview import chibi_portrait
from episodes.zeus.levelbase import LevelBase
from episodes.zeus.level3 import speed_lines
from episodes.zeus.level4 import ZEUS, chain, arrow
from episodes.zeus.level5 import throne, set_hall
from episodes.zeus import fx
from episodes.zeus.level3 import sky_bolt
from cinecode.chibi import Spec
import cairo

LINES = [
    ('e1', 'Your cousin Prometheus loves humans. He made them out of clay.'),
    ('e2', 'He tricks you at a feast. You get the bones, they get the meat. Then he steals your fire and gives it to them.'),
    ('f1', 'You chain him to a mountain. Every day, an eagle eats his liver. Every night, it grows back.'),
    ('f2', 'Is that justice? Or is that what your father would do?'),
    ('g1', "Prometheus doesn't break. Because he knows a secret about you."),
    ('g2', 'A sea goddess, Thetis, will have a son greater than his father.'),
    ('g3', 'If that father is you, you fall.'),
    ('h1', 'Centuries later, he trades that secret for his freedom.'),
    ('h2', 'And this time, you choose differently.'),
    ('h3', "You don't swallow anyone. You let Thetis marry a mortal man."),
    ('h4', 'Their son will be greater than his father. His name is Achilles.'),
    ("cl", "But while you're watching the future... your own family is watching you."),
]
B = LevelBase("level8", LINES, pause_after={"e1": 0.2, "e2": 0.3, "f1": 0.3, "f2": 0.6, "g1": 0.3, "g3": 0.6,
                                            "h1": 0.3, "h2": 0.4, "h3": 0.3})
V, w, END = B.V, B.w, B.END
B.shots([("clay", "e1"), ("feast", "e2"), ("chain", "f1"), ("justice", "f2"), ("secret", "g1"), ("thetis", "g2"),
         ("fall", "g3"), ("free", "h1"), ("choose", "h2"), ("wedding", "h3"), ("achilles", "h4")])
B.shot_list = sorted(B.shot_list + [("fire", B.w("e2", 14) - 0.15)], key=lambda s: s[1])     # a cut mid-line
B.T0 = T0 = dict(B.shot_list)
PRO = CAST["prometheus"]
THETIS = CAST["thetis"]
PELEUS = KOURES.but(name="Peleus", crown="none", cloth=hexc("#2a6fb0"), cloth2=hexc("#ffc93a"))
ACHILLES = PELEUS.but(name="Achilles", hair=hexc("#c98a1f"), crown="helmet", cloth=hexc("#c0392b"), beard="none")

ALIVE = w("e1", 7)                                   # "He made them out of clay."
PICK = w("e2", 6) - 0.1                              # "You get the bones"
MEAT = w("e2", 10)
STEAL = w("e2", 16)
GIVE = w("e2", 20)
EAGLE = w("f1", 8)
NIGHT = w("f1", 13)
FATHER_T = w("f2", 7)
SECRET = w("g1", 7)
GREATER = w("g2", 8)
FALL_T = w("g3", 6)
ARROW_T = V("h1") + 0.7
LETGO = w("h2", 4)
WED = w("h3", 7)
NAME = w("h4", 11)


# ====================================================================== sets
def set_river(cr):
    """Dawn of the world: a quiet river bank with soft clay."""
    E.sky(cr, [(0, "#6a9ad8"), (0.5, "#b8d8f0"), (0.8, "#ffe8c0")], H * 0.75)
    glow(cr, 400, 520, 400, hexc("#fff3c4"), 0.5)
    E.range_(cr, 700, 140, 41, "#7aa8a0", top_col="#a8c8c0", peaks=4)
    cr.rectangle(0, 740, W, 120)
    cr.set_source(_vg(740, 860, hexc("#6ac0e0"), hexc("#3a90b8")))
    cr.fill()
    _smooth(cr, [(-20, H), (-20, 860), (500, 840), (1200, 870), (1940, 850), (1940, H)], close=True, k=0.4)
    _fs(cr, _vg(840, H, hexc("#c08a5a"), hexc("#8a5a3a")), 0)
    E.grass(cr, 850, 900, 70, col="#5a8a3a", seed=4, h=24)
    E.flowers(cr, 880, 1060, 20, seed=2, s=0.8)
    for x in (120, 1820):
        E.olive(cr, x, 860, 1.3, seed=int(x) % 7)


def set_feast(cr):
    """A long feast table under the open sky of Mekone."""
    E.sky(cr, [(0, "#3a5aa8"), (0.6, "#ffb070"), (0.85, "#ffe0a0")], H * 0.8)
    glow(cr, 960, 600, 600, hexc("#fff0c0"), 0.4)
    E.range_(cr, 760, 120, 12, "#6a5a7a", top_col="#9a8aa8", peaks=5)
    _smooth(cr, [(-20, H), (-20, 820), (960, 800), (1940, 820), (1940, H)], close=True, k=0.4)
    _fs(cr, _vg(800, H, hexc("#c9b48a"), hexc("#7a6a4a")), 0)


def set_caucasus(cr):
    """The edge of the world: a storm-lit crag in the Caucasus. He hangs in the notch between two rock horns."""
    E.sky(cr, [(0, "#1a2034"), (0.45, "#3a4460"), (0.7, "#8a8070"), (0.85, "#c8b48a")], H)
    glow(cr, 1450, 520, 420, hexc("#ffe0a0"), 0.25)                # a break in the storm
    E.range_(cr, 820, 260, 7, "#3a4258", top_col="#5a6480", peaks=6, snow="#c8d2e8")
    E.range_(cr, 940, 160, 8, "#262c40", top_col="#3a4258", peaks=8, snow="#a8b4d0")
    # the crag: two horns of rock with a notch between them, cliffs falling away below
    crag = [(380, H + 20), (470, 820), (560, 600), (640, 420), (700, 300), (760, 280), (810, 380), (850, 560),
            (900, 640), (1000, 662), (1100, 640), (1150, 560), (1190, 380), (1240, 270), (1300, 290),
            (1360, 430), (1440, 620), (1530, 820), (1620, H + 20)]
    _smooth(cr, crag, close=True, k=0.25)
    path = cr.copy_path()
    _fs(cr, _vg(270, H, hexc("#6a5a5a"), hexc("#241a1e")), 7)
    cr.save()
    cr.append_path(path)
    cr.clip()
    rng = np.random.default_rng(14)
    for k in range(26):                         # cliff faces: light planes and deep cracks
        x = rng.uniform(420, 1580)
        y = rng.uniform(300, H)
        _poly(cr, [(x, y), (x + rng.uniform(30, 90), y + rng.uniform(40, 120)), (x + rng.uniform(-20, 20),
                                                                                y + rng.uniform(120, 220))])
        _src(cr, (0.9, 0.85, 0.8, 0.08))
        cr.fill()
        cr.move_to(x, y)
        cr.line_to(x + rng.uniform(-30, 30), y + rng.uniform(60, 160))
        cr.line_to(x + rng.uniform(-40, 40), y + rng.uniform(160, 260))
        _src(cr, INK, 0.45)
        cr.set_line_width(3)
        cr.stroke()
    for (x, y) in ((730, 290), (1270, 280)):                      # snow caught on the tops
        _ell(cr, x, y + 10, 70, 16)
        _src(cr, hexc("#eef2fa"), 0.9)
        cr.fill()
    cr.restore()


def set_beach(cr):
    E.sky(cr, [(0, "#3a8ad8"), (0.6, "#a8e0f0"), (0.8, "#fff0d0")], H * 0.7)
    glow(cr, 1500, 500, 400, hexc("#fff3c4"), 0.5)
    cr.rectangle(0, 600, W, 260)
    cr.set_source(_vg(600, 860, hexc("#2ec4b6"), hexc("#1a6aa8")))
    cr.fill()
    _smooth(cr, [(-20, H), (-20, 860), (700, 830), (1300, 860), (1940, 840), (1940, H)], close=True, k=0.4)
    _fs(cr, _vg(830, H, hexc("#f4e0b0"), hexc("#c9a46a")), 0)
    for k, x in enumerate((200, 1700)):
        E.rock(cr, x, 900, 1.3, col="#8a7a6a", seed=60 + k)


SHOT_KIND = {"card": "day", "clay": "day", "feast": "feast", "fire": "night", "chain": "peak", "justice": "olympus",
             "secret": "peak", "thetis": "sea", "fall": "sea", "free": "peak", "choose": "olympus",
             "wedding": "sea", "achilles": "sea"}


def ambience_back(cr, kind, T):
    if kind == "day":
        fx.shafts(cr, 400, 500, 0.25, 1.6, 1500, T, col="#fff0c0", a=0.18, n=8, seed=1)
        E.drifting_clouds(cr, T, [(300, 160, 200, 40, 10), (1200, 120, 240, 46, 7)])
        E.birds(cr, T, n=4, y=240, seed=5, scale=0.6)
        E.sea_glitter(cr, T, 745, 855, 0, W, n=40)
        fx.fog(cr, T, 730, 110, col="#fff4e0", a=0.35, seed=1, speed=12, n=7)
    elif kind == "sea":
        fx.shafts(cr, 1500, 440, math.pi * 0.62, 1.6, 1400, T, col="#fff6d0", a=0.16, n=8, seed=4)
        E.drifting_clouds(cr, T, [(300, 160, 200, 40, 10), (1200, 120, 240, 46, 7)])
        E.birds(cr, T, n=6, y=240, seed=5, scale=0.7)
        for k in range(4):                      # waves running up the sand and sliding back
            q = (T * 0.35 + k / 4) % 1
            y = 850 + 40 * math.sin(math.pi * q)
            cr.move_to(-20, y)
            for j in range(12):
                cr.line_to(j * 180, y + 8 * math.sin(T * 2 + j + k))
            _src(cr, (1, 1, 1, 0.55 * math.sin(math.pi * q)))
            cr.set_line_width(6)
            cr.stroke()
    elif kind == "peak":
        fl = fx.lightning_flicker(T, seed=21, rate=0.6)
        fx.clouds_band(cr, T, 40, 260, col="#1e2438", lit="#5a6480" if fl < 0.3 else "#c8d0ff", a=0.95, seed=8,
                       speed=30, n=12)
        if fl > 0.3:                            # a bolt behind the crag
            sky_bolt(cr, 300 + (int(T * 2) * 397) % 1300, 60, 560, int(T * 2) % 40, fl)
        if fl > 0:
            cr.set_source_rgba(0.85, 0.9, 1, 0.22 * fl)
            cr.paint()
    elif kind == "feast":
        E.birds(cr, T, n=3, y=260, seed=9, scale=0.6)
        glow(cr, 960, 700, 700, hexc("#ffb070"), 0.25)
    elif kind == "olympus":
        fx.shafts(cr, 1500, 200, math.pi * 0.7, 1.4, 1500, T, col="#fff3c4", a=0.2, n=8, seed=2)


def ambience_front(cr, kind, T):
    if kind == "day":
        E.butterflies(cr, T, n=4, box=(0, 600, W, 300))
        E.motes(cr, T, n=40, box=(0, 200, W, 800), col="#ffe8a0", a=0.45, size=2.4, rise=6)
        E.grade(cr, "#ffc070", 0.14)
        E.vignette(cr, 0.4)
    elif kind == "sea":
        E.sea_glitter(cr, T, 610, 840, 0, W)
        E.motes(cr, T, n=24, box=(0, 300, W, 600), col="#ffffff", a=0.35, size=2.4, rise=5)     # sea spray
        E.grade(cr, "#8ae0ff", 0.1)
        E.vignette(cr, 0.4)
    elif kind == "feast":
        E.motes(cr, T, n=24, box=(0, 400, W, 500), col="#ffe0a0", a=0.4, size=2, rise=4)
        E.grade(cr, "#ff9a4a", 0.12)
        E.vignette(cr, 0.4)
    elif kind == "night":
        E.grade(cr, "#ff8a3a", 0.1)
        E.vignette(cr, 0.6)
    elif kind == "peak":
        fx.clouds_band(cr, T, 860, 200, col="#8a90a8", lit="#c8ccdc", a=0.55, seed=5, speed=90, n=9, scale=1.2)
        fx.fog(cr, T, 700, 300, col="#a8b0c8", a=0.22, seed=3, speed=70, n=6)
        for k in range(50):                     # wind-driven snow
            q = (T * 0.9 + k * 0.137) % 1
            x = (k * 397 + q * 1400) % (W + 200) - 100
            y = (k * 173) % H + 80 * q
            cr.move_to(x, y)
            cr.line_to(x + 18, y + 5)
            _src(cr, (1, 1, 1, 0.55))
            cr.set_line_width(3)
            cr.stroke()
        E.grade(cr, "#8aa8ff", 0.1)
        E.vignette(cr, 0.5)
    elif kind == "olympus":
        fx.clouds_band(cr, T, 880, 200, col="#ffffff", lit="#ffe8c8", a=0.6, seed=7, speed=25, n=8, scale=1.1)
        E.motes(cr, T, n=44, box=(0, 100, W, 900), col="#fff3c4", a=0.5, size=2.4, rise=6)
        E.grade(cr, "#ffd38a", 0.14)
        E.vignette(cr, 0.5)


def bg(cr, name, fn, T, kind=None):
    cr.set_source_surface(cached(name, fn), 0, 0)
    cr.paint()
    ambience_back(cr, kind or name, T)


# ====================================================================== drawings
CLAY = hexc("#a8693a")
HUMANS = [   # the first people: a mix of men, women and children, in plain homespun
    Spec(name="h0", head_r=60, hair=hexc("#3a2414"), hair_style="short", beard="short", skin=hexc("#d9a27a"),
         cloth=hexc("#c8b48a"), cloth2=hexc("#8a5a3a"), outfit="exomis", extras=("bare_arms",), torso_h=110, leg_l=80),
    Spec(name="h1", head_r=60, hair=hexc("#5a3018"), hair_style="long_straight", skin=hexc("#f0c09a"),
         cloth=hexc("#e8d8b8"), cloth2=hexc("#b8603a"), outfit="robe", extras=("lips",), torso_h=106, leg_l=80),
    Spec(name="h2", head_r=56, hair=hexc("#1e1410"), hair_style="curly_short", skin=hexc("#a8724a"),
         cloth=hexc("#d8c8a0"), cloth2=hexc("#5a7a3a"), outfit="chiton", eyes="big", torso_h=80, leg_l=60),
    Spec(name="h3", head_r=60, hair=hexc("#2a1a10"), hair_style="bun", skin=hexc("#c88a5a"),
         cloth=hexc("#b8a8d8"), cloth2=hexc("#6a4a8a"), outfit="robe", extras=("lips",), torso_h=106, leg_l=80),
    Spec(name="h4", head_r=60, hair=hexc("#7a4a20"), hair_style="wild", beard="short", skin=hexc("#e0a880"),
         cloth=hexc("#a8c0d8"), cloth2=hexc("#3a5a7a"), outfit="exomis", extras=("bare_arms",), torso_h=110, leg_l=80),
    Spec(name="h5", head_r=56, hair=hexc("#c88a3a"), hair_style="short", skin=hexc("#f4caa4"), eyes="big",
         cloth=hexc("#e8c8a0"), cloth2=hexc("#c05a3a"), outfit="chiton", torso_h=80, leg_l=60),
]


def _clay_spec(sp):
    return sp.but(skin=CLAY, hair=shade_(CLAY, -0.08), cloth=shade_(CLAY, 0.05), cloth2=shade_(CLAY, -0.12),
                  brow=shade_(CLAY, -0.2), iris=CLAY, sandal=shade_(CLAY, -0.15), extras=tuple(
                      e for e in sp.extras if e != "lips"))


def shade_(c, k):
    from cinecode.core import shade
    return shade(c, k)


def clay_person(cr, x, y, s, alive, T, seed=0, expr=None, look=(0, 0), flip=False, arms=None):
    """One of the first humans: a still clay figure (eyes shut, all one earthy colour) that warms into a
    living person -- skin, hair, clothes -- and starts to move."""
    sp = HUMANS[seed % len(HUMANS)]
    life = clamp(alive)
    bob = abs(10 * math.sin(T * 3 + seed)) * life * (expr in (None, "happy", "grin"))
    wave = life * (0.5 + 0.5 * math.sin(T * 5 + seed))
    arm_l, arm_r = arms or ((20, 15), (20 + 120 * wave * (seed % 2), -30 * wave))
    pose = Pose(x=x, y=y - bob, s=0.62 * s, flip=flip, look=look, arm_l=arm_l, arm_r=arm_r,
                expr=expr or ("awe" if life < 0.8 else ("happy" if seed % 3 else "grin")))
    if life < 1:
        Chibi(_clay_spec(sp)).draw(cr, pose.but(expr="sleep", arm_l=(14, 8), arm_r=(14, 8)))
        if life > 0:
            cr.push_group()
            Chibi(sp).draw(cr, pose)
            cr.pop_group_to_source()
            cr.paint_with_alpha(life)
    else:
        Chibi(sp).draw(cr, pose)


def breath_of_life(cr, x, y, u):
    """A golden swirl of sparks spiralling into a clay figure as it wakes (u: 0..1)."""
    if not 0 < u < 1:
        return
    for k in range(10):
        q = clamp(u * 1.4 - k * 0.04)
        a = q * 6 + k * 0.63
        r = 140 * (1 - q)
        px, py = x + math.cos(a) * r, y - 120 + math.sin(a) * r * 0.6
        _sparkle(cr, px, py, 10 * (1 - q) + 3, (1, 0.95, 0.6, 0.9 * (1 - q)))
    glow(cr, x, y - 100, 160 * math.sin(math.pi * u), hexc("#ffd36b"), 0.6 * math.sin(math.pi * u))


def dish(cr, x, y, s, kind, lid=0.0, T=0.0):
    """kind 'shiny': glossy fat wrapped around bones. kind 'plain': an ugly stomach bag full of meat."""
    cr.save()
    cr.translate(x, y)
    cr.scale(s, s)
    _ell(cr, 0, 0, 120, 26)
    _fs(cr, _vg(-26, 26, hexc("#ffe08a"), hexc("#c08a2a")), 5)
    if kind == "shiny":
        if lid < 0.5:
            _smooth(cr, [(-80, -10), (-70, -80), (0, -110), (70, -80), (80, -10)], k=0.4)
            _fs(cr, _vg(-110, -10, hexc("#fff8e0"), hexc("#f0c880")), 5)
            for k in range(3):
                _sparkle(cr, -40 + k * 40, -70 - 20 * (k % 2), 12 * (0.6 + 0.4 * math.sin(T * 5 + k)))
        else:                                  # just bones
            for k in range(3):
                bx = -50 + k * 50
                _limb(cr, [(bx - 30, -20 - 8 * k), (bx + 30, -30 - 8 * k)], 12, hexc("#f4ead2"), 4)
                for ex in (-32, 32):
                    _ell(cr, bx + ex, -25 - 8 * k - ex / 6.4, 10, 10)
                    _fs(cr, hexc("#f4ead2"), 4)
    else:
        if lid < 0.5:
            _smooth(cr, [(-70, -10), (-60, -60), (0, -78), (60, -60), (70, -10)], k=0.5)
            _fs(cr, _vg(-78, -10, hexc("#a8806a"), hexc("#6a4a3a")), 5)
            for k in range(3):
                cr.arc(-30 + k * 30, -40, 6, 0, 2 * math.pi)
                _src(cr, INK, 0.4)
                cr.fill()
        else:                                  # juicy roast
            _ell(cr, 0, -40, 70, 40)
            _fs(cr, _vg(-80, 0, hexc("#c0502a"), hexc("#7a2a14")), 5)
            _limb(cr, [(50, -50), (100, -80)], 14, hexc("#f4ead2"), 4)
            for k in range(3):                 # steam
                q = (T * 0.8 + k / 3) % 1
                cr.move_to(-30 + k * 30, -90 - 80 * q)
                cr.curve_to(-20 + k * 30, -100 - 80 * q, -40 + k * 30, -120 - 80 * q, -30 + k * 30, -130 - 80 * q)
                _src(cr, (1, 1, 1, 0.5 * (1 - q)))
                cr.set_line_width(5)
                cr.stroke()
    cr.restore()


def eagle(cr, x, y, s, T, flap=None, flip=False):
    cr.save()
    cr.translate(x, y)
    cr.scale(-s if flip else s, s)
    f = math.sin(T * 9) if flap is None else flap
    for side in (-1, 1):                       # wings
        _smooth(cr, [(0, -10), (side * 60, -40 - 60 * f), (side * 170, -30 - 90 * f), (side * 150, 0 - 40 * f),
                     (side * 90, 10), (side * 30, 20)], k=0.35)
        _fs(cr, _vg(-120, 20, hexc("#6a4a2a"), hexc("#3a2414")), 5)
    _ell(cr, 0, 10, 46, 30)
    _fs(cr, hexc("#5a3a1e"), 5)
    _poly(cr, [(-30, 30), (0, 80), (30, 30)])
    _fs(cr, hexc("#4a2e18"), 4)
    _ell(cr, 46, -14, 30, 26)
    _fs(cr, hexc("#f4f0e8"), 5)
    _poly(cr, [(66, -20), (100, -8), (70, 2)])
    _fs(cr, hexc("#ffc93a"), 4)
    cr.arc(54, -22, 5, 0, 2 * math.pi)
    _src(cr, INK)
    cr.fill()
    cr.move_to(38, -34)
    cr.line_to(66, -26)
    _src(cr, INK)
    cr.set_line_width(5)
    cr.stroke()
    cr.restore()


def sun_moon(cr, T, t0, speed, cx=960, cy=900, r=760):
    """Day/night cycling fast: sun and moon swinging around the peak. Returns how dark it is (0..1)."""
    ph = max(0.0, T - t0) * speed
    a = math.pi + (ph % 1) * 2 * math.pi
    for k, col in ((0, "#fff0a0"), (1, "#e8eeff")):
        aa = a + k * math.pi
        x, y = cx + math.cos(aa) * r, cy + math.sin(aa) * r * 0.75
        if y < cy:
            glow(cr, x, y, 90, hexc(col), 0.6)
            cr.arc(x, y, 44, 0, 2 * math.pi)
            _src(cr, hexc(col))
            cr.fill()
    return 0.5 + 0.5 * math.sin(a + math.pi / 2)


def campfire(cr, x, y, s, T, a=1.0):
    if a <= 0:
        return
    for k in range(4):
        _limb(cr, [(x - 50 * s + k * 30 * s, y), (x - 20 * s + k * 10 * s, y - 20 * s)], 12 * s, hexc("#6a4628"), 3)
    E.torch_flame(cr, x, y - 10 * s, T, s=1.6 * s * a)
    glow(cr, x, y - 60 * s, 260 * s, hexc("#ffb347"), 0.6 * a)


ANCHORS = {-1: (760, 430), 1: (1250, 420)}          # iron spikes hammered into the two rock horns


def spike(cr, x, y, side):
    """A great iron spike driven into the rock, with a ring for the chain."""
    _poly(cr, [(x - side * 10, y - 16), (x + side * 70, y - 6), (x + side * 70, y + 6), (x - side * 10, y + 16)])
    _fs(cr, _vg(y - 16, y + 16, hexc("#6a6a76"), hexc("#2a2a32")), 5)
    _ell(cr, x - side * 12, y, 14, 22)
    _fs(cr, hexc("#4a4a56"), 5)
    cr.arc(x - side * 30, y + 6, 18, 0, 2 * math.pi)
    _src(cr, INK)
    cr.set_line_width(12)
    cr.stroke()
    cr.arc(x - side * 30, y + 6, 18, 0, 2 * math.pi)
    _src(cr, hexc("#7a7a86"))
    cr.set_line_width(6)
    cr.stroke()


def chained_pro(cr, T, pose, broken=0.0):
    J = Chibi(PRO).draw(cr, pose)
    for side, hand in ((-1, "hand_l"), (1, "hand_r")):
        hx, hy = pose.x + J[hand][0] * pose.s, pose.y + J[hand][1] * pose.s
        ax, ay = ANCHORS[side]
        spike(cr, ax, ay, side)
        chain(cr, hx, hy, ax - side * 30, ay + 6, sag=24, t=T, broken=broken)
        _ell(cr, hx, hy, 16, 12)                # the shackle on the wrist
        _fs(cr, hexc("#5a5a66"), 4)
    return J


# ====================================================================== shots
def shot_card(cr, t, T):
    bg(cr, "river", set_river, T, kind="day")


def shot_clay(cr, t, T):             # e1: Prometheus loves humans; he made them out of clay
    bg(cr, "river", set_river, T, kind="day")
    cr.save()
    cam(cr, 1.2 + 0.1 * ease_io(t / 5), 960, 680)
    pp = act(T, Pose(x=640, y=1030, s=1.45, expr="kind", arm_l=(60, -60), arm_r=(70, -50), look=(0.6, 0.4),
                     lean=10),
             [(ALIVE, dict(expr="grin", arm_l=(150, -20), arm_r=(150, -20), lean=0, look=(0.6, 0)), 0.4)])
    if T < ALIVE:                              # kneading
        pp = pp.but(arm_l=(pp.arm_l[0] + 8 * math.sin(T * 7), pp.arm_l[1]), arm_r=(pp.arm_r[0] - 8 * math.sin(T * 7),
                                                                                 pp.arm_r[1]))
    Chibi(PRO).draw(cr, pp)
    # a wet clay pit at his knees, and the figures he has shaped, standing in a row
    _ell(cr, 760, 1040, 170, 30)
    _fs(cr, _vg(1010, 1070, hexc("#8a5030"), hexc("#5a3018")), 4)
    for k in range(5):
        x = 900 + k * 150
        u = (T - ALIVE - k * 0.22) / 0.7
        clay_person(cr, x, 1030 - 8 * (k % 2), 1.0 + 0.1 * (k % 2), clamp(u), T, seed=k,
                    look=(-0.5, -0.2) if u < 1.5 else (0, 0))
        breath_of_life(cr, x, 1030, u)
    cr.restore()


def shot_feast(cr, t, T):            # e2a: the feast trick: you get the bones, they get the meat
    bg(cr, "feast", set_feast, T)
    fx.shafts(cr, 960, 560, -math.pi / 2, 3.0, 1200, T, col="#ffd8a0", a=0.16, n=10, seed=8)
    # the altar fire behind the table: the sacrifice smoke rises to the gods
    fx.smoke(cr, 1180, 760, T, seed=4, h=700, w=0.8, a=0.45, lit="#ffb070", dark="#8a7a7a", n=9, drift=40)
    cr.save()
    cam(cr, 1.15, 960, 640)
    cr.rectangle(1110, 700, 140, 120)
    _fs(cr, _vg(700, 820, hexc("#e8dcc8"), hexc("#a89a88")), 5)
    fx.flame(cr, 1180, 704, 90, T, seed=2)
    for tx in (240, 1700):                      # torches on poles
        cr.rectangle(tx - 7, 700, 14, 360)
        _fs(cr, hexc("#5a3a20"), 4)
        fx.flame(cr, tx, 700, 70, T, seed=tx)
    cr.rectangle(300, 860, 1320, 40)            # the table
    _fs(cr, _vg(860, 900, hexc("#a8784a"), hexc("#6a4628")), 5)
    for x in (360, 1560):
        cr.rectangle(x - 20, 900, 40, 160)
        _fs(cr, hexc("#6a4628"), 4)
    Chibi(PRO).draw(cr, act(T, Pose(x=960, y=1040, s=1.3, expr="sly", arm_l=(80, -40), arm_r=(80, -40),
                                    look=(-0.5, 0)),
                            [(PICK, dict(expr="grin", arm_l=(20, 15), arm_r=(150, -150), look=(-0.6, -0.1)), 0.3)]))
    dish(cr, 620, 850, 1.0, "shiny", lid=clamp((T - PICK - 0.4) / 0.2), T=T)
    dish(cr, 1300, 850, 0.9, "plain", lid=clamp((T - MEAT) / 0.2), T=T)
    zp = act(T, Pose(x=360, y=1040, s=1.4, expr="happy", arm_l=(20, 15), arm_r=(60, -40), look=(0.6, 0.2)),
             [(PICK - 0.2, dict(arm_r=(90, -10), look=(0.8, 0.4)), 0.25),
              (PICK + 0.4, dict(expr="shocked", arm_r=(150, -150), arm_l=(150, -150), head_tilt=8), 0.25)])
    Chibi(ZEUS).draw(cr, zp)
    for k in range(3):                         # the humans get the meat
        clay_person(cr, 1540 + k * 120, 1040, 1.0, 1.0, T + k, seed=k + 3, flip=True, look=(-0.6, -0.1),
                    expr="grin" if T > MEAT else "worried")
    cr.restore()


def shot_fire(cr, t, T):             # e2b: then he steals your fire and gives it to them
    if T < GIVE - 0.4:
        bg(cr, "hall", set_hall, T, kind="olympus")
        cr.save()
        cam(cr, 1.15, 960, 620)
        E.brazier(cr, 760, 760, 1.4)
        if T < STEAL + 0.1:
            E.torch_flame(cr, 760, 760, T, s=2.4)
            glow(cr, 760, 680, 300, hexc("#ffb347"), 0.5)
            d = walk(T, T0["fire"], STEAL + 0.1, 1500, 900, hz=1.2, lift=0.9, swing=12)
            pp = Pose(y=1040 - d.pop("bob") * 0.3, s=1.3, flip=True, expr="sly", lean=-8, look=(-0.6, -0.2),
                      arm_l=(110, -120), arm_r=(130, -40),
                      **{k: v for k, v in d.items() if k not in ("arm_l", "arm_r", "lean")})
        else:
            E.torch_flame(cr, 760, 760, T, s=1.0)   # only embers left
            r = run(T, STEAL + 0.3, GIVE - 0.4, 900, 2200)
            pp = Pose(y=1040 - r.pop("bob"), s=1.3, expr="grin", arm_l=r.pop("arm_l"), arm_r=(150, -20),
                      hold_r=prop_torch(150), **{k: v for k, v in r.items() if k != "arm_r"})
            speed_lines(cr, pp.x - 150, 860, math.pi, n=6, length=220, a=0.6)
        Chibi(PRO).draw(cr, pp)
        cr.restore()
        return
    # night on earth: the first fire. Faces lit for the first time, and the light spreading through the dark
    cr.set_source(_vg(0, H, hexc("#060a1e"), hexc("#20162a")))
    cr.paint()
    fx.starfield(cr, T, seed=4, n=260, box=(0, 0, W, 700))
    fx.nebula(cr, 1300, 260, 520, "#3a2a6a", a=0.18, seed=6, T=T)
    lit = clamp((T - GIVE + 0.2) / 0.4)
    _smooth(cr, [(-20, 860), (300, 760), (620, 820), (980, 740), (1400, 800), (1700, 730), (1940, 780), (1940, 900),
                 (-20, 900)], close=True, k=0.4)                    # dark hills
    _src(cr, hexc("#0c0a14"))
    cr.fill()
    for k, (x, y) in enumerate(((300, 790), (1460, 780), (1760, 760), (640, 812))):   # other fires catch, far away
        f = clamp((T - GIVE - 0.8 - k * 0.35) / 0.4)
        if f > 0:
            glow(cr, x, y, 50, hexc("#ffb347"), 0.7 * f)
            _ell(cr, x, y, 5 * f, 7 * f)
            _src(cr, hexc("#ffe08a"))
            cr.fill()
    _smooth(cr, [(-20, H), (-20, 880), (960, 860), (1940, 880), (1940, H)], close=True, k=0.4)
    _fs(cr, _vg(860, H, hexc("#2a2018"), hexc("#0e0a08")), 0)
    cr.save()
    cam(cr, 1.15, 960, 660)
    glow(cr, 960, 1010, 700 * lit, hexc("#ff8a2a"), 0.35 * lit)       # the warm pool of light on the ground
    for k in range(4):
        _limb(cr, [(910 + k * 30, 1010), (930 + k * 10, 990)], 12, hexc("#6a4628"), 3)
    fx.flame(cr, 960, 1005, 150 * lit, T, seed=9, a=lit)
    for k in range(6):
        x = 500 + k * 185 + (70 if k >= 3 else -70)
        side = -1 if x < 960 else 1
        clay_person(cr, x, 1040, 1.05, 1.0, T + k * 0.3, seed=k, flip=side > 0,
                    look=(-0.6 * side, 0.1), expr="awe" if T < GIVE + 1.2 else ("grin" if k % 2 else "happy"),
                    arms=((20, 15), (100, -30)) if k % 3 == 0 else None)
    Chibi(PRO).draw(cr, Pose(x=1640, y=1040, s=1.3, expr="proud", arm_l=(20, 15), arm_r=(60, -40), look=(-0.6, 0)))
    # firelight on everyone (warm wash from the fire's side)
    cr.restore()
    fx.sparks_up(cr, T, (760, 300, 400, 700), n=int(40 * lit), seed=3, speed=150, swirl=50)
    fx.heat_tint(cr, 0.12 * lit, y0=H * 0.5)
    cr.set_source_rgba(0.05, 0.03, 0.12, 0.5 * (1 - lit))
    cr.paint()


def shot_chain(cr, t, T):            # f1: chained to a mountain; the eagle; it grows back
    bg(cr, "caucasus", set_caucasus, T, kind="peak")
    if T > NIGHT:
        night = sun_moon(cr, T, NIGHT, 0.7)
        cr.set_source_rgba(0.02, 0.03, 0.12, 0.55 * night)
        cr.paint()
    else:
        night = 0.0
    cr.save()
    cam(cr, 1.1, 960, 600)
    hit = max(recoil(T, EAGLE + 0.6 + k * 0.5, d=0.3) for k in range(3))
    chained_pro(cr, T, Pose(x=1000, y=660, s=1.2, expr="pain" if hit > 0.1 else "determined", arm_l=(130, -10),
                            arm_r=(130, -10), look=(0.4, -0.2), lean=4 * hit))
    if T > EAGLE - 0.8:                         # the eagle comes down, pecks three times, flies off
        u = clamp((T - EAGLE + 0.8) / 0.8)
        leave = clamp((T - NIGHT + 0.2) / 0.7)
        ex = 1700 - 520 * ease_out(u) + 900 * ease_in(leave)
        ey = 150 + 420 * ease_out(u) - 600 * ease_in(leave)
        eagle(cr, ex, ey - 30 * hit, 0.9, T, flap=None if (u < 1 or leave > 0) else 0.3 * math.sin(T * 3), flip=True)
    if night > 0.5 and T > NIGHT + 0.6:         # healing sparkles each night
        for k in range(5):
            _sparkle(cr, 1000 + 40 * math.sin(k * 2 + T * 3), 560 + 30 * math.cos(k * 3 + T * 2), 14)
    cr.restore()


def shot_justice(cr, t, T):          # f2: is that justice? or is that what your father would do?
    bg(cr, "olympus", set_olympus, T)
    cr.save()
    cam(cr, 1.2, 960, 620)
    throne(cr, 960, 920, 1.5, 0.6)
    ghost = clamp((T - FATHER_T + 0.2) / 0.5)
    if ghost > 0:                               # his father's shadow on the wall behind
        cr.push_group()
        Chibi(CAST["kronos"]).draw(cr, Pose(x=1000, y=1080, s=2.4, expr="smug", arm_l=(60, 40), arm_r=(60, 40)))
        pat = cr.pop_group()
        cr.set_source_rgba(0.1, 0.04, 0.1, 0.55 * ghost)
        cr.mask(pat)
    Chibi(ZEUS).draw(cr, act(T, Pose(x=960, y=1040, s=1.45, expr="angry", arm_l=(60, 40), arm_r=(60, 40),
                                     look=(0, 0.3)),
                             [(FATHER_T, dict(expr="sad", look=(0.5, 0.2), head_tilt=6), 0.6)]))
    cr.restore()


def shot_secret(cr, t, T):           # g1: he doesn't break; he knows a secret about you
    bg(cr, "caucasus", set_caucasus, T, kind="peak")
    cr.save()
    cam(cr, 1.9, 1000, 520)
    chained_pro(cr, T, act(T, Pose(x=1000, y=660, s=1.2, expr="determined", arm_l=(130, -10), arm_r=(130, -10),
                                   look=(-0.3, 0.1)),
                           [(w("g1", 3), dict(expr="smug", look=(-0.6, -0.1), head_tilt=-6), 0.5)]))
    whisper(cr, 760, 330, T, clamp((T - SECRET) / 0.4), r=80)
    cr.restore()


def shot_thetis(cr, t, T):           # g2: Thetis will have a son greater than his father
    bg(cr, "beach", set_beach, T, kind="sea")
    cr.save()
    cam(cr, 1.15, 960, 620)
    Chibi(THETIS).draw(cr, Pose(x=1250, y=1030 + 6 * math.sin(T * 2), s=1.4, expr="kind", arm_l=(30, 40),
                                arm_r=(120, 30), look=(-0.4, 0), turn=0.1))
    g = clamp((T - GREATER + 0.3) / 0.8)
    if g > 0:                                   # a son's shadow grows taller than Zeus
        cr.push_group()
        Chibi(ACHILLES).draw(cr, Pose(x=900, y=1040, s=1.4 + 1.0 * ease_out(g), expr="determined", arm_l=(20, 15),
                                      arm_r=(165, -10)))
        pat = cr.pop_group()
        cr.set_source_rgba(0.12, 0.04, 0.2, 0.75 * g)
        cr.mask(pat)
    Chibi(ZEUS).draw(cr, act(T, Pose(x=620, y=1030, s=1.4, expr="happy", arm_l=(20, 15), arm_r=(60, -40),
                                     look=(0.7, 0)),
                             [(GREATER, dict(expr="scared", arm_r=(20, 15), look=(0.5, -0.6)), 0.4)]))
    cr.restore()


def shot_fall(cr, t, T):             # g3: if that father is you, you fall
    bg(cr, "beach", set_beach, T, kind="sea")
    f = clamp((T - FALL_T + 0.1) / 0.6)
    cr.save()
    cam(cr, 1.6, 900, 600, *shake(T, 10 * recoil(T, FALL_T, d=0.5), 3))
    zp = act(T, Pose(x=900, y=1040, s=1.5, expr="shocked", arm_l=(20, 15), arm_r=(20, 15), look=(0, -0.4)),
             [(FALL_T, dict(arm_l=(150, -150), arm_r=(150, -150), head_tilt=10), 0.3)])
    J = Chibi(ZEUS).draw(cr, zp)
    hx, hy = J["head"]
    crown(cr, hx + 200 * f, hy - 170 + 600 * f * f, 0.55, crack=f, rot=3 * f)
    cr.restore()


def shot_free(cr, t, T):             # h1: centuries later, he trades that secret for his freedom
    bg(cr, "caucasus", set_caucasus, T, kind="peak")
    night = sun_moon(cr, T, T0["free"], 4.0 * (1 - clamp((T - ARROW_T + 0.3) / 0.3)))
    cr.set_source_rgba(0.02, 0.03, 0.12, 0.45 * night * (1 - clamp((T - ARROW_T) / 0.4)))
    cr.paint()
    cr.save()
    cam(cr, 1.1, 960, 600)
    brk = clamp((T - ARROW_T - 0.9) / 0.4)
    chained_pro(cr, T, act(T, Pose(x=1000, y=660, s=1.2, expr="determined", arm_l=(130, -10), arm_r=(130, -10),
                                   look=(0.4, -0.2)),
                           [(ARROW_T + 0.9, dict(expr="grin", arm_l=(150, -20), arm_r=(150, -20)), 0.3)]), broken=brk)
    # an arrow from off-screen (a hero's), the eagle tumbles away in a puff of feathers
    if T < ARROW_T + 0.25:
        eagle(cr, 1380, 420 + 10 * math.sin(T * 3), 0.85, T, flip=True)
    if ARROW_T - 0.1 < T < ARROW_T + 0.25:
        u = (T - ARROW_T + 0.1) / 0.35
        arrow(cr, -100 + 1480 * u, 700 - 280 * u, -0.19, 1.2)
    if T > ARROW_T + 0.25:
        v = T - ARROW_T - 0.25
        eagle(cr, 1380 + 300 * v, 420 + 600 * v * v, 0.85, T, flap=-0.8, flip=True)
        q = clamp(v / 1.4)
        for k in range(10):                     # feathers
            a = k * 0.63
            _ell(cr, 1380 + math.cos(a) * 160 * q, 420 + math.sin(a) * 100 * q + 200 * q * q, 12, 5, a + T)
            _src(cr, hexc("#6a4a2a"), 1 - q)
            cr.fill()
    cr.restore()


def shot_choose(cr, t, T):           # h2: and this time, you choose differently
    bg(cr, "olympus", set_olympus, T)
    cr.save()
    cam(cr, 1.25, 960, 640)
    Chibi(ZEUS).draw(cr, act(T, Pose(x=960, y=1040, s=1.45, expr="neutral", arm_l=(150, -150), arm_r=(20, 15),
                                     look=(-0.3, -0.3), head_tilt=-6),
                             [(LETGO, dict(expr="kind", arm_l=(20, 15), arm_r=(90, -20), look=(0.2, 0.1), head_tilt=0),
                               0.6)]))
    cr.restore()


def shot_wedding(cr, t, T):          # h3: you don't swallow anyone; you let Thetis marry a mortal man
    bg(cr, "beach", set_beach, T, kind="sea")
    cr.save()
    cam(cr, 1.1, 960, 600)
    for side in (-1, 1):                        # a flower arch
        _limb(cr, [(960 + side * 260, 1040), (960 + side * 250, 620), (960 + side * 120, 500)], 18, hexc("#f4ead2"), 4)
    for k in range(14):
        a = math.pi * (1.1 + 0.8 * k / 13)
        cr.arc(960 + math.cos(a) * 250, 640 + math.sin(a) * 160, 14, 0, 2 * math.pi)
        _src(cr, hexc(["#ff9ac8", "#ffffff", "#ffd166"][k % 3]))
        cr.fill()
    together = ease_io(clamp((T - WED + 0.6) / 0.8))
    Chibi(THETIS).draw(cr, Pose(x=1180 - 110 * together, y=1030, s=1.3, expr="happy", arm_l=(20, 15),
                                arm_r=(60, -40), look=(-0.6, 0)))
    Chibi(PELEUS).draw(cr, Pose(x=740 + 110 * together, y=1030, s=1.3, expr="grin", arm_l=(60, -40), arm_r=(20, 15),
                                look=(0.6, 0)))
    if T > WED + 0.3:
        for k in range(16):                     # petals
            q = ((T - WED) * 0.4 + k / 16) % 1
            _ell(cr, 600 + (k * 113) % 760 + 40 * math.sin(T + k), -20 + 1000 * q, 8, 5, T + k)
            _src(cr, hexc("#ff9ac8"), 0.9)
            cr.fill()
    # Zeus watches from a cloud, and lets go
    E.cloud(cr, 300, 360, 170, 44)
    Chibi(ZEUS).draw(cr, Pose(x=300, y=360, s=0.7, expr="kind", arm_l=(20, 15), arm_r=(60, -40),
                              look=(0.6, 0.4), head_tilt=nod(T, V("h3") + 0.3, 2, 6)))
    cr.restore()


def shot_achilles(cr, t, T):         # h4: their son will be greater than his father; his name is Achilles
    bg(cr, "beach", set_beach, T, kind="sea")
    grow = ease_io(clamp((T - w("h4", 4)) / 1.4))
    cr.save()
    cam(cr, 1.15, 960, 600)
    Chibi(PELEUS).draw(cr, Pose(x=560, y=1030, s=1.3, expr="happy", arm_l=(20, 15), arm_r=(20, 15),
                                look=(0.6, -0.3 * grow)))
    if grow < 0.35:
        draw_baby(cr, 1100, 1000, 0.6, expr="happy", spark=False, hair=hexc("#c98a1f"))
    else:
        g = (grow - 0.35) / 0.65
        glow(cr, 1100, 700, 320, hexc("#ffd36b"), 0.5 * g)
        Chibi(ACHILLES).draw(cr, Pose(x=1100, y=1040, s=1.0 + 0.65 * g, expr="determined", arm_l=(40, 60),
                                      arm_r=(165, -10), look=(-0.3, -0.2)))
        if g < 0.3:
            _sparkle(cr, 1100, 800, 80 * (1 - g / 0.3))
    cr.restore()
    fade = clamp((T - (END - 0.9)) / 0.8)
    if fade > 0:
        cr.set_source_rgba(0, 0, 0, fade)
        cr.paint()


SHOT_FN = {k[5:]: v for k, v in dict(globals()).items() if k.startswith("shot_")}


# ====================================================================== HUD
def _fire_icon(cr, x, y, size):
    E.torch_flame(cr, x, y + size * 0.3, 0.0, s=size / 60)


def hud_layer(cr, T):
    hud.level_card(cr, T, 8, "THE THIEF OF FIRE", total=9, dur=B.card)
    hud.player_card(cr, T - (V("e1") + 0.2), "PROMETHEUS", "TITAN • FRIEND OF HUMANS",
                    portrait=chibi_portrait("prometheus", "grin"), dur=2.6, player="COUSIN", accent=hud.ORANGE)
    hud.score_pop(cr, T - (ALIVE + 0.3), "+HUMANS", 1180, 520, col=hud.GREEN, px=7)
    hud.callout(cr, T - (PICK + 0.5), "BONES", 900, 380, 640, 700, col=hud.WHITE, dur=1.6)
    hud.callout(cr, T - (MEAT + 0.2), "MEAT", 1550, 380, 1310, 720, col=hud.ORANGE, dur=1.6)
    hud.item_get(cr, T - (GIVE + 0.1), "FIRE", icon=_fire_icon, x=W / 2, y=300, dur=2.2, label="HUMANS GOT",
                 accent=hud.ORANGE)
    hud.stage_tag(cr, T - (V("f1") + 0.2), "CAUCASUS MOUNTAINS", dur=2.4, accent=hud.CYAN)
    if T0["chain"] + 0.5 <= T < T0["justice"]:
        days = 1 + int(max(0.0, T - NIGHT) * 0.7 * 6)
        hud.panel(cr, W - 340, 70, 270, 120, border=hud.CYAN, step=6)
        hud.pixel_text(cr, "DAY", W - 320, 92, 5, hud.WHITE)
        hud.pixel_text(cr, str(days), W - 100, 92, 10, hud.CYAN, align="right")
    if T0["justice"] + 0.3 <= T < T0["secret"]:
        tilt = 0.12 * math.sin(T * 1.7) + 0.35 * clamp((T - FATHER_T) / 0.6)
        cx_, cy_ = W - 220, 230
        cr.save()
        cr.translate(cx_, cy_)
        cr.rotate(tilt)
        cr.rectangle(-140, -6, 280, 12)
        _src(cr, hud.GOLD)
        cr.fill()
        for sx in (-1, 1):
            cr.arc(sx * 130, 50, 40, 0, math.pi)
            _src(cr, hud.GOLD)
            cr.set_line_width(6)
            cr.stroke()
        cr.restore()
        cr.rectangle(cx_ - 6, cy_, 12, 140)
        _src(cr, hud.GOLD)
        cr.fill()
        hud.pixel_text(cr, "JUSTICE?", cx_, cy_ + 160, 5, hud.WHITE, align="center")
    if T0["secret"] + 0.3 <= T < T0["choose"]:
        hud.chip(cr, "PROPHECY", W - 330, 80, px=6, bg=(0.6, 0.25, 0.9), fg=hud.WHITE)
    hud.player_card(cr, T - (V("g2") + 0.2), "THETIS", "SEA GODDESS", portrait=chibi_portrait("thetis", "kind"),
                    dur=2.4, player="NPC", accent=hud.CYAN)
    hud.score_pop(cr, T - (GREATER + 0.3), "SON > FATHER", 1300, 300, col=hud.RED, px=7)
    hud.score_pop(cr, T - (FALL_T + 0.2), "GAME OVER?", 960, 260, col=hud.RED, px=9)
    hud.stage_tag(cr, T - (V("h1") + 0.1), "CENTURIES LATER", dur=2.2, tag="TIME", accent=hud.GOLD)
    hud.score_pop(cr, T - (ARROW_T + 1.0), "FREED", 1000, 300, col=hud.GREEN, px=8)
    if T0["choose"] <= T < T0["wedding"] + 1.0:
        hud.choose_box(cr, T - T0["choose"], ["TRUST?", "SWALLOW?", "LET GO"], y=110,
                       dur=T0["wedding"] + 1.0 - T0["choose"], pick=1 if T < LETGO else 2, pick_t=0.0)
    hud.score_pop(cr, T - (WED + 0.2), "JUST MARRIED", 960, 330, col=hud.MAGENTA, px=6)
    hud.player_card(cr, T - (NAME - 0.1), "ACHILLES", "HERO OF TROY", portrait=chibi_portrait(ACHILLES, "determined"), dur=3.0, player="FUTURE HERO",
                    accent=hud.GOLD, x=W - 790)


# ====================================================================== audio
def build_audio():
    m = K.Mix(END)
    from episodes.zeus import amb as AMB                    # the scene's room: stereo ambience beds
    for c in AMB.cues(__name__.rsplit(".", 1)[-1], globals().get("T0") or dict(SHOTS), END):
        m.amb(*c)
    from episodes.zeus import foley                        # scene-change whooshes and the extra events
    for clip, t, pk, mx, rate in foley.cues(__name__.rsplit(".", 1)[-1], globals().get("T0") or dict(SHOTS), END):
        m.lib(clip, t, pk, mx, rate)
    m.bed("wind_grass", T0["clay"], T0["feast"], -34, fade=0.6)
    for k in range(5):
        m._place(A.sfx_pop(), ALIVE + k * 0.15, -28)
    m._place(A.sfx_laugh(1.5), ALIVE + 0.6, -32)
    m._place(A.sfx_crowd_murmur(T0["fire"] - T0["feast"]), T0["feast"], -34, fade=0.5, mx=T0["fire"] - T0["feast"])
    m._place(A.sfx_sparkle(), PICK - 0.1, -28)
    m.retro("sfx_damage_hit2", PICK + 0.45, -24)
    m._place(A.sfx_wah(), PICK + 0.6, -26)
    m.retro("sfx_coin_double1", MEAT + 0.1, -26)
    m.lib("fire_crackle", T0["fire"], -28, STEAL - T0["fire"] + 0.5)
    m.lib("whoosh_cinematic", STEAL + 0.2, -24)
    m.lib("fire_crackle", GIVE - 0.2, -24, 2.5)
    m._place(A.sfx_cheer(1.8), GIVE + 0.1, -28)
    m.retro("sfx_sounds_powerup3", GIVE + 0.1, -26)
    m.bed("wind_grass", T0["chain"], T0["justice"], -28, fade=0.5)
    m.lib("metal_door_chains", V("f1") + 0.1, -22, 1.6)
    m.lib("eagle_screech", EAGLE - 0.7, -22, 1.5)
    for k in range(3):
        m.retro("sfx_sounds_impact3", EAGLE + 0.6 + k * 0.5, -28)
    for k in range(4):
        m._place(A.sfx_whoosh(0.4, 400, 1200), NIGHT + 0.2 + k * 0.7, -32)
    m.lib("heartbeat", FATHER_T, -28, 2.4)
    m.bed("wind_grass", T0["secret"], T0["thetis"], -30, fade=0.4)
    m.lib("magic_spell", SECRET, -26)
    m._place(A.sfx_splash(), V("g2"), -30)
    m.lib("cinematic_boom", GREATER, -22)
    m.retro("sfx_damage_hit2", FALL_T, -22)
    m._place(A.sfx_bonk(), FALL_T + 0.5, -28)
    m._place(A.sfx_whoosh(0.35, 1400, 3200), ARROW_T - 0.1, -24)
    m.lib("eagle_screech", ARROW_T + 0.25, -24, 1.0, rate=1.2)
    m.lib("metal_door_chains", ARROW_T + 0.9, -22, 1.2, rate=1.1)
    m.retro("sfx_menu_move1", V("h2") + 0.3, -28)
    m.retro("sfx_menu_select1", LETGO, -22)
    m._place(A.sfx_ding(), WED + 0.2, -24)
    m._place(A.sfx_cheer(2.0), WED + 0.3, -30)
    m.retro("sfx_sounds_powerup3", w("h4", 4), -24)
    m.retro("sfx_sounds_fanfare1", NAME, -20)
    return m.render(MUSIC, music_offset=150, narr=B.N, voice=B.voice, end=END,
                    dips=[(T0["chain"], T0["thetis"], -6), (T0["fall"], T0["choose"], -8)])


frame = B.main(SHOT_FN, hud_layer, build_audio, kinds=SHOT_KIND, amb_front=ambience_front)

if __name__ == "__main__":
    B.cli(build_audio)
