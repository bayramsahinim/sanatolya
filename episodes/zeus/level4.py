"""LEVEL 4 of "Your Life as Zeus": TEN YEARS OF THUNDER (the Titanomachy).

    python -m episodes.zeus.level4 [out.mp4] [--frames 5,12.5]
"""
import math

import cairo
import numpy as np

from cinecode import hud, env as E, audio as A, levelkit as K
from cinecode.chibi import (Chibi, Pose, INK, glow, prop_bolt, prop_trident, prop_torch, _fs, _smooth, _ell, _limb,
                            _src, _sparkle, _poly, draw_cyclops, draw_hundred_hander, draw_goat, bolt as bolt_path)
from cinecode.core import W, H, hexc, mix, shade, clamp, ease_out, ease_io, ease_in, back_out, shake
from cinecode.motion import act, walk, recoil, hop, nod
from episodes.zeus.cast import CAST
from episodes.zeus.hook import cam, cached, flash, vignette, _vg, paint_set, set_palace, crown, whisper, MUSIC
from episodes.zeus.hud_preview import chibi_portrait
from episodes.zeus.levelbase import LevelBase
from episodes.zeus.level1 import set_forge, anvil, sparks
from episodes.zeus.level3 import set_dawn, sky_bolt, wind_streaks, big_stone, dust, speed_lines, BATTLE, set_othrys

LINES = [
    ('p1', 'The Titans hold Mount Othrys. You hold Mount Olympus. For ten years, nobody wins.'),
    ('p2', 'Then your grandmother Gaia whispers a secret.'),
    ('p3', 'Your father has prisoners in Tartarus. The same ones the Sky locked away. He promised to free them. He never did.'),
    ('q1', 'Three Cyclopes, the greatest smiths who ever lived.'),
    ('q2', 'And three giants with a hundred arms and fifty heads each.'),
    ('q3', "You go down into the dark and break their chains. Don't forget them."),
    ('r1', 'To thank you, the Cyclopes forge three gifts.'),
    ('r2', 'For Hades, a helmet that makes him invisible.'),
    ('r3', 'For Poseidon, a trident that shakes the earth.'),
    ('r4', 'And for you... lightning.'),
    ('s1', "You stretch Amalthea's skin over your arm. Arrows bounce off it."),
    ('s2', "They'll call it the Aegis. She's still protecting you."),
    ('t1', 'You throw the first bolt. Forests burn. The sea boils.'),
    ('t2', 'The Hundred-Handers hurl three hundred rocks at a time. The sky goes dark with them.'),
    ('u1', "The Titans fall. You lock them in Tartarus, the prison your father wouldn't open."),
    ('u2', 'Atlas, their general, gets a special punishment. He has to hold up the sky. Forever.'),
    ('u3', "You won. So why can't you stop staring at your father's empty throne?"),
]
B = LevelBase("level4", LINES, pause_after={"p1": 0.3, "p3": 0.4, "q3": 0.4, "r4": 0.5, "s2": 0.3, "t2": 0.4,
                                            "u2": 0.4})
V, w, END = B.V, B.w, B.END
SHOTS = B.shots([("war", "p1"), ("gaia", "p2"), ("prison", "p3"), ("cyclopes", "q1"), ("handers", "q2"),
                 ("free", "q3"), ("forge", "r1"), ("helm", "r2"), ("trident", "r3"), ("bolt", "r4"),
                 ("aegis", "s1"), ("aegis2", "s2"), ("firstbolt", "t1"), ("rocks", "t2"), ("fall", "u1"),
                 ("atlas", "u2"), ("throne", "u3")])
T0 = B.T0

ZEUS = CAST["zeus_young"].but(extras=tuple(e for e in CAST["zeus_young"].extras if e != "aegis_arm"))

# ---- beats, locked to the words
YEARS = (V("p1"), w("p1", 13))                   # the year counter spins 1 -> 10 over "...ten years, nobody wins"
SNAP = [w("q3", 7) + 0.1, w("q3", 8) + 0.35]     # "...break their chains"
STRIKES = [T0["forge"] + 0.5 + k * 0.62 for k in range(8)]
VANISH = w("r2", 5)                              # "...makes him invisible"
SLAM = w("r3", 6) + 0.1                          # "...shakes the earth"
CATCH = w("r4", 3)                               # "...lightning."
ARROWS = [V("s1") + 1.0 + k * 0.33 for k in range(7)]
THROW = V("t1") + 0.45                           # "You throw the first bolt"
BURN, BOIL = w("t1", 6), w("t1", 8)
GATE = w("u1", 6)                                # "...lock them in Tartarus"
ROCKS_T = V("t2") + 0.4


# ====================================================================== sets
def set_thessaly(cr):
    E.sky(cr, [(0, "#1a1430"), (0.4, "#4a2a4a"), (0.7, "#a8504a"), (0.85, "#e08a4a")], H * 0.7)
    E.range_(cr, H * 0.62, 90, 4, "#3a2440", top_col="#4a3050", peaks=8)
    # Othrys (left): black rock, red windows
    _smooth(cr, [(-60, H * 0.72), (160, 400), (300, 250), (440, 230), (560, 380), (820, H * 0.72)], close=True, k=0.3)
    _fs(cr, _vg(230, H * 0.72, hexc("#2a1426"), hexc("#140a14")), 0)
    cr.rectangle(300, 160, 150, 80)
    _src(cr, hexc("#120810"))
    cr.fill()
    for k in range(4):
        cr.rectangle(316 + k * 34, 180, 14, 40)
        _src(cr, hexc("#ff6a3a"), 0.9)
        cr.fill()
    glow(cr, 375, 200, 160, hexc("#ff4a2a"), 0.5)
    # Olympus (right): pale peak, gold halls
    _smooth(cr, [(1100, H * 0.72), (1360, 380), (1480, 240), (1600, 220), (1720, 360), (2000, H * 0.72)], close=True,
            k=0.3)
    _fs(cr, _vg(220, H * 0.72, hexc("#8a8aa8"), hexc("#3a3a52")), 0)
    _smooth(cr, [(1440, 280), (1540, 222), (1660, 240), (1700, 300), (1600, 290), (1520, 310)], close=True, k=0.3)
    _fs(cr, hexc("#eef0f8"), 0)
    for k, x in enumerate((1490, 1560, 1630)):
        cr.rectangle(x - 26, 160 - 20 * (k == 1), 52, 60 + 20 * (k == 1))
        _fs(cr, hexc("#f4efe4"), 2)
        _poly(cr, [(x - 32, 160 - 20 * (k == 1)), (x, 136 - 20 * (k == 1)), (x + 32, 160 - 20 * (k == 1))])
        _fs(cr, hexc("#ffc93a"), 2)
    glow(cr, 1560, 170, 180, hexc("#ffe7a8"), 0.5)
    E.haze(cr, H * 0.55, H * 0.75, "#a8504a", 0.4)
    # the scorched plain between them
    cr.rectangle(0, H * 0.72, W, H)
    cr.set_source(_vg(H * 0.72, H, hexc("#4a3030"), hexc("#160c0c")))
    cr.fill()
    rng = np.random.default_rng(3)
    for k in range(22):
        x, y = rng.uniform(0, W), rng.uniform(H * 0.75, H)
        _ell(cr, x, y, rng.uniform(30, 90), rng.uniform(6, 14))
        _src(cr, INK, 0.35)
        cr.fill()
    for x in (520, 1320):
        E.rock(cr, x, 960, 1.4, col="#4a3a3a", seed=int(x))


def set_tartarus(cr):
    """The pit: a shaft of rock falling away into red darkness."""
    cr.set_source(_vg(0, H, hexc("#0c0810"), hexc("#2a0808")))
    cr.paint()
    for side in (-1, 1):
        pts = [(W / 2 + side * 1100, -20)]
        rng = np.random.default_rng(5 + side)
        for k in range(12):
            y = -20 + k * 100
            pts.append((W / 2 + side * (520 - 220 * (k / 11) + rng.uniform(-50, 50)), y))
        pts.append((W / 2 + side * 1100, H + 20))
        _smooth(cr, pts, close=True, k=0.3)
        _fs(cr, _vg(0, H, hexc("#2a2028"), hexc("#140c10")), 5)
        for k in range(8):
            y = rng.uniform(60, H - 60)
            x = W / 2 + side * (420 - 160 * y / H + rng.uniform(0, 60))
            cr.move_to(x, y)
            cr.line_to(x + side * rng.uniform(40, 90), y + rng.uniform(10, 40))
            _src(cr, INK, 0.5)
            cr.set_line_width(4)
            cr.stroke()
    glow(cr, W / 2, H + 80, 700, hexc("#ff3a1a"), 0.55)
    glow(cr, W / 2, H + 40, 300, hexc("#ffb347"), 0.5)


def set_cell(cr):
    """A dungeon deep down: rough walls, iron rings, a dead forge."""
    cr.set_source(_vg(0, H, hexc("#1a1418"), hexc("#0a0608")))
    cr.paint()
    rng = np.random.default_rng(8)
    for k in range(70):
        x, y = rng.uniform(0, W), rng.uniform(0, 860)
        _ell(cr, x, y, rng.uniform(40, 90), rng.uniform(24, 50), rng.uniform(0, 3))
        _src(cr, hexc("#2a2228"), 0.8)
        cr.fill_preserve()
        _src(cr, INK, 0.5)
        cr.set_line_width(3)
        cr.stroke()
    for x in (360, 960, 1560):
        _ell(cr, x, 360, 22, 22)
        _src(cr, hexc("#5a5a66"))
        cr.set_line_width(9)
        cr.stroke()
    cr.rectangle(0, 860, W, H)
    cr.set_source(_vg(860, H, hexc("#2a2026"), hexc("#0c080a")))
    cr.fill()
    cr.rectangle(0, 856, W, 8)
    _src(cr, INK)
    cr.fill()
    E.rock(cr, 140, 960, 1.4, col="#3a3238", seed=2)
    E.rock(cr, 1800, 980, 1.6, col="#3a3238", seed=4)


def set_sea_forest(cr):
    """The world the bolt hits: a forest on a coast."""
    E.sky(cr, [(0, "#1a1a3a"), (0.5, "#3a3a6a"), (1, "#6a5a8a")], H * 0.62)
    E.range_(cr, H * 0.55, 140, 31, "#2a2a4a", top_col="#3a3a5a", peaks=5)
    cr.rectangle(1050, H * 0.6, W, H)
    cr.set_source(_vg(H * 0.6, H, hexc("#2a4a7a"), hexc("#0f1f3a")))
    cr.fill()
    _smooth(cr, [(-20, H), (-20, H * 0.6), (500, H * 0.58), (900, H * 0.62), (1150, H * 0.75), (1100, H)], close=True,
            k=0.4)
    _fs(cr, _vg(H * 0.58, H, hexc("#2a4a2a"), hexc("#0f1a0f")), 0)
    for k, x in enumerate(range(60, 1000, 70)):
        E.cypress(cr, x, 700 + 30 * math.sin(k), 200 + 40 * ((k * 7) % 3), col="#1f3a24")


def set_gate(cr):
    set_tartarus(cr)
    cr.rectangle(420, 120, 1080, 900)
    _fs(cr, _vg(120, 1020, hexc("#3a2a1a"), hexc("#1a120a")), 8)


def set_sky_dome(cr):
    E.sky(cr, [(0, "#1a1a3a"), (0.6, "#3a2a5a"), (1, "#a8604a")], H * 0.75)
    E.range_(cr, H * 0.72, 160, 41, "#2a1a2a", top_col="#3a2a3a", peaks=4)
    cr.rectangle(0, H * 0.74, W, H)
    cr.set_source(_vg(H * 0.74, H, hexc("#3a2a2a"), hexc("#120a0a")))
    cr.fill()
    E.rock(cr, 960, 1000, 3.2, col="#4a3a3a", seed=7)


SHOT_KIND = {"card": "thessaly", "war": "thessaly", "gaia": "dusk", "prison": "pit", "cyclopes": "cell",
             "handers": "cell", "free": "cell", "forge": "forge", "helm": "forge", "trident": "forge", "bolt": "forge",
             "aegis": "storm", "aegis2": "storm", "firstbolt": "storm", "rocks": "thessaly", "fall": "pit",
             "atlas": "atlas", "throne": "palace"}


def ambience_back(cr, kind, T):
    if kind == "thessaly":
        E.drifting_clouds(cr, T, [(300, 140, 260, 50, 10), (1200, 100, 300, 56, 8)], lit="#7a4a6a",
                          shade_col="#2a1a2a", a=0.85)
        for k in range(5):                      # smoke columns over the battlefield
            x = 500 + k * 220
            for j in range(6):
                q = (T * 0.15 + j / 6 + k * 0.13) % 1
                _ell(cr, x + 40 * math.sin(T * 0.5 + j), 760 - 380 * q, 40 + 80 * q, 30 + 50 * q)
                _src(cr, (0.15, 0.1, 0.12, 0.35 * (1 - q)))
                cr.fill()
    elif kind in ("pit", "cell"):
        E.embers(cr, T, n=30, box=(300, 200, 1300, 880), col="#ff6a3a")
    elif kind == "storm":
        E.drifting_clouds(cr, T, [(300, 240, 260, 50, 22), (1200, 200, 300, 56, 16)], lit="#3a4260",
                          shade_col="#141828", a=0.9)
    elif kind == "atlas":
        E.twinkle(cr, T, n=40, box=(0, 0, W, 500))


def ambience_front(cr, kind, T):
    if kind == "thessaly":
        E.embers(cr, T, n=30, box=(0, 300, W, 780), col="#ff9a5a")
        E.grade(cr, "#ff6a4a", 0.16)
        E.vignette(cr, 0.55)
    elif kind == "dusk":
        E.fireflies(cr, T, n=16, box=(0, 500, W, 500))
        E.grade(cr, "#ff8a5a", 0.15)
        E.vignette(cr, 0.5)
    elif kind in ("pit", "cell"):
        E.motes(cr, T, n=30, box=(200, 100, 1500, 900), col="#ff9a6a", a=0.4, size=2.5, rise=20)
        E.grade(cr, "#ff3a1a", 0.14)
        E.vignette(cr, 0.7)
    elif kind == "forge":
        E.embers(cr, T, n=40, box=(500, 300, 1100, 700), col="#ffb347")
        E.grade(cr, "#ff8a2a", 0.15)
        E.vignette(cr, 0.55)
    elif kind == "storm":
        wind_streaks(cr, T)
        E.grade(cr, "#4a6aff", 0.15)
        E.vignette(cr, 0.6)
    elif kind == "atlas":
        E.motes(cr, T, n=20, box=(400, 200, 1100, 800), col="#ffd36b", a=0.4)
        E.grade(cr, "#8a5aff", 0.12)
        E.vignette(cr, 0.55)
    elif kind == "palace":
        E.motes(cr, T, n=36, box=(400, 100, 1100, 900), col="#ffe7a8", a=0.35, size=2.2, rise=4)
        E.grade(cr, "#3a4aff", 0.1)
        E.vignette(cr, 0.65)


def bg(cr, name, fn, T, kind=None):
    cr.set_source_surface(cached(name, fn), 0, 0)
    cr.paint()
    ambience_back(cr, kind or name, T)


# ====================================================================== drawings
def chain(cr, x0, y0, x1, y1, sag=40, t=0.0, broken=0.0, lw=7):
    """Iron chain from (x0,y0) to (x1,y1); `broken` 0..1 pulls the two halves apart and down."""
    n = max(4, int(math.hypot(x1 - x0, y1 - y0) / 26))
    for i in range(n):
        q = (i + 0.5) / n
        x = x0 + (x1 - x0) * q
        y = y0 + (y1 - y0) * q + sag * 4 * q * (1 - q) + 3 * math.sin(t * 3 + i)
        if broken > 0:
            side = -1 if q < 0.5 else 1
            x += side * 60 * broken
            y += 140 * broken * (abs(q - 0.5) < 0.5) * (1 - abs(q - 0.5) * 2) + 60 * broken
        _ell(cr, x, y, 12 if i % 2 else 7, 7 if i % 2 else 11, math.atan2(y1 - y0, x1 - x0))
        _src(cr, INK)
        cr.set_line_width(lw + 3)
        cr.stroke_preserve()
        _src(cr, hexc("#6a6e7a"))
        cr.set_line_width(lw)
        cr.stroke()


def helmet(cr, x, y, s, a=1.0):
    cr.save()
    cr.translate(x, y)
    cr.scale(s, s)
    cr.push_group()
    glow(cr, 0, -20, 120, hexc("#6f2dbd"), 0.6)
    _smooth(cr, [(-70, 30), (-74, -40), (-40, -90), (40, -90), (74, -40), (70, 30), (40, 40), (30, -10), (-30, -10),
                 (-40, 40)], k=0.35)
    _fs(cr, _vg(-90, 40, hexc("#4a3a5a"), hexc("#16101e")), 6)
    _smooth(cr, [(-20, -88), (0, -150), (20, -88)], k=0.2)
    _fs(cr, hexc("#6f2dbd"), 5)
    cr.rectangle(-8, -10, 16, 46)
    _fs(cr, hexc("#16101e"), 4)
    cr.pop_group_to_source()
    cr.paint_with_alpha(a)
    cr.restore()


def arrow(cr, x, y, ang, s=1.0):
    cr.save()
    cr.translate(x, y)
    cr.rotate(ang)
    cr.scale(s, s)
    _limb(cr, [(-70, 0), (30, 0)], 5, hexc("#8a6a3a"), 2.5)
    _poly(cr, [(30, -9), (52, 0), (30, 9)])
    _fs(cr, hexc("#9aa3ad"), 3)
    for d in (-1, 1):
        _poly(cr, [(-70, 0), (-58, d * 12), (-48, 0)])
        _fs(cr, hexc("#e0e0e0"), 2)
    cr.restore()


def flame_tree(cr, x, y, T, k, burn):
    c = mix(hexc("#1f3a24"), hexc("#2a1208"), burn)
    E.cypress(cr, x, y, 230, col="#%02x%02x%02x" % tuple(int(v * 255) for v in c[:3]))
    if burn > 0:
        for j in range(3):
            E.torch_flame(cr, x - 20 + j * 20, y - 60 - j * 50, T, 2.2 * burn, seed=k * 5 + j)
        glow(cr, x, y - 120, 200, hexc("#ff7a1f"), 0.5 * burn)


def sky_sphere(cr, x, y, r, T):
    glow(cr, x, y, r * 1.4, hexc("#8a6aff"), 0.45)
    _ell(cr, x, y, r, r)
    g = cairo.RadialGradient(x - r * 0.3, y - r * 0.3, r * 0.1, x, y, r)
    g.add_color_stop_rgb(0, 0.3, 0.32, 0.7)
    g.add_color_stop_rgb(1, 0.06, 0.05, 0.2)
    _fs(cr, g, 6)
    rng = np.random.default_rng(4)
    cr.save()
    _ell(cr, x, y, r, r)
    cr.clip()
    for k in range(40):
        a, rr = rng.uniform(0, 2 * math.pi), r * math.sqrt(rng.random())
        px, py = x + rr * math.cos(a + T * 0.05), y + rr * math.sin(a + T * 0.05)
        tw = 0.6 + 0.4 * math.sin(T * 3 + k)
        _sparkle(cr, px, py, 5 + 4 * (k % 3), (1, 1, 0.9, tw))
    for k in range(3):                                  # constellation lines
        cr.move_to(x - r * 0.6 + k * 60, y - r * 0.2)
        cr.line_to(x - r * 0.3 + k * 70, y + r * 0.2 - k * 30)
    _src(cr, (0.7, 0.8, 1, 0.4))
    cr.set_line_width(2)
    cr.stroke()
    cr.restore()


def gift_card(cr, T, t0, name, sub, icon, col):
    """'GIFT UNLOCKED' screen (bottom right)."""
    t = T - t0
    if not 0 <= t < 2.6:
        return
    a = clamp(t / 0.3) * clamp((2.6 - t) / 0.3)
    k = back_out(clamp(t / 0.35))
    cr.save()
    cr.push_group()
    cr.translate(1460, 760)
    cr.scale(k, k)
    hud.panel(cr, -300, -150, 600, 300, border=col, step=7)
    hud.pixel_text(cr, "GIFT UNLOCKED", 0, -128, 4, hud.WHITE, align="center")
    icon(cr, -190, 20)
    hud.pixel_text(cr, name, 50, -40, 6, col, align="center")
    hud.pixel_text(cr, sub, 50, 30, 3, hud.WHITE, align="center")
    cr.pop_group_to_source()
    cr.paint_with_alpha(a)
    cr.restore()


# ====================================================================== shots
def shot_card(cr, t, T):
    bg(cr, "thessaly", set_thessaly, T)


def shot_war(cr, t, T):              # p1: Othrys vs Olympus, ten years, nobody wins
    bg(cr, "thessaly", set_thessaly, T)
    cr.save()
    cam(cr, 1.0 + 0.08 * ease_io(t / 7), 960, 560)
    # volleys crossing the plain: fire from Othrys, gold from Olympus
    for k in range(10):
        for side, (x0, x1, col) in enumerate(((420, 1500, "#ff6a3a"), (1520, 420, "#ffe08a"))):
            u = ((T - T0["war"]) * 0.7 + k * 0.23 + side * 0.11) % 1.6
            if u > 1:
                continue
            x = x0 + (x1 - x0) * u
            y = 380 - 260 * math.sin(math.pi * u) + 30 * (k % 3)
            cr.arc(x, y, 7, 0, 2 * math.pi)
            _src(cr, hexc(col))
            cr.fill()
            glow(cr, x, y, 30, hexc(col), 0.5)
            if u > 0.93:
                glow(cr, x1, 720, 80, hexc(col), 0.6 * (1 - (u - 0.93) / 0.07))
    # tiny armies clashing in the middle
    rng = np.random.default_rng(2)
    for k in range(40):
        side = -1 if k < 20 else 1
        x = 960 + side * (40 + rng.uniform(0, 380)) + side * 25 * math.sin(T * 3 + k)
        y = 760 + rng.uniform(0, 160)
        cr.save()
        cr.translate(x, y)
        cr.scale(0.5, 0.5)
        _ell(cr, 0, -40, 14, 14)
        _fs(cr, hexc("#3a1a1a") if side < 0 else hexc("#e0d0b0"), 3)
        cr.rectangle(-10, -28, 20, 30)
        _fs(cr, hexc("#5a1a1a") if side < 0 else hexc("#2f6fdb"), 3)
        _limb(cr, [(side * -10, -30), (side * -10 + side * 20 * math.sin(T * 6 + k), -80)], 3, hexc("#c0c0c0"), 1.5)
        cr.restore()
    cr.restore()


def shot_gaia(cr, t, T):             # p2: Gaia whispers a secret
    bg(cr, "othrys", set_othrys, T, kind="none")
    cr.set_source_rgba(0.05, 0.08, 0.15, 0.35)
    cr.paint()
    rise = ease_out(clamp((T - V("p2")) / 1.0))
    cr.save()
    cam(cr, 1.15 + 0.1 * ease_io(t / 3), 960, 640)
    # Gaia grows out of the earth, flowers opening round her
    for k in range(12):
        bloom = clamp((T - V("p2") - 0.2 - k * 0.06) / 0.4)
        if bloom > 0:
            fx = 1120 + (k - 6) * 40
            _limb(cr, [(fx, 1000), (fx + 6 * math.sin(k), 1000 - 40 * bloom)], 4, hexc("#3f7f3a"), 2)
            for j in range(5):
                a = j * 1.26 + T
                _ell(cr, fx + 6 * math.sin(k) + 10 * bloom * math.cos(a), 1000 - 40 * bloom + 10 * bloom * math.sin(a),
                     6 * bloom, 6 * bloom)
                _src(cr, hexc(["#ffd166", "#f28482", "#cdb4db"][k % 3]))
                cr.fill()
    Chibi(CAST["gaia"]).draw(cr, act(T, Pose(x=1200, y=1010 + 360 * (1 - rise), s=1.4, expr="kind", flip=True,
                                               arm_l=(25, 15), arm_r=(25, 15), look=(-0.6, 0.2)),
                                      [(V("p2") + 0.8, dict(arm_l=(80, -60), lean=-10, head_tilt=-10, expr="sly"))],
                                      dur=0.5))
    lean_in = ease_io(clamp((T - V("p2") - 1.0) / 0.6))
    Chibi(ZEUS).draw(cr, act(T, Pose(x=760, y=1010, s=1.4, expr="determined", arm_l=(20, 15),
                                                     arm_r=(20, 15), look=(0.2, 0)),
                                            [(V("p2") + 0.4, dict(look=(0.8, 0), head_tilt=8, lean=6 * lean_in,
                                                                  expr="shocked"), 0.4)]))
    whisper(cr, 1000, 560, T, clamp((T - V("p2") - 0.9) / 0.6) * clamp((B.next_t("gaia") + 0.2 - T) / 0.4), r=90,
            col="#5ad08a")
    cr.restore()


def shot_prison(cr, t, T):           # p3: prisoners in Tartarus; he promised, he never did
    bg(cr, "tartarus", set_tartarus, T, kind="pit")
    cr.save()
    dive = ease_io(clamp(t / 3.5))
    cam(cr, 1.0 + 0.35 * dive, 960, 300 + 500 * dive)
    # shapes in chains far below
    for k, x in enumerate((780, 960, 1140)):
        cr.push_group()
        if k == 1:
            draw_hundred_hander(cr, x, 1000, 0.55, t=T * 0.3, lift=-0.2)
        else:
            draw_cyclops(cr, x, 1000, 0.55, arm_l=(10, 10), arm_r=(10, 10), hammer=False, lid=0.7)
        pat = cr.pop_group()
        cr.set_source_rgba(0.12, 0.02, 0.02, 0.85)
        cr.mask(pat)
        glow(cr, x - 14, 1000 - 280 * 0.55, 10, hexc("#ff8a3a"), 0.6 + 0.4 * math.sin(T * 2 + k))
    cr.restore()
    # the broken promise
    pt = w("p3", 13)
    if T > pt:
        u = T - pt
        k = back_out(clamp(u / 0.35))
        cr.save()
        cr.translate(1500, 360)
        cr.rotate(-0.08)
        cr.scale(k, k)
        hud.panel(cr, -220, -90, 440, 180, border=hud.GOLD, step=6)
        hud.pixel_text(cr, "PROMISE:", 0, -60, 4, hud.WHITE, align="center")
        hud.pixel_text(cr, "FREE THEM", 0, -14, 6, hud.GOLD, align="center")
        if T > w("p3", 17):
            s2 = back_out(clamp((T - w("p3", 17)) / 0.25))
            cr.save()
            cr.rotate(-0.25)
            cr.scale(s2 * 1.1, s2 * 1.1)
            cr.rectangle(-170, -40, 340, 80)
            _src(cr, hud.RED, 0.9)
            cr.set_line_width(8)
            cr.stroke()
            hud.pixel_text(cr, "BROKEN", 0, -24, 8, hud.RED, align="center", shadow=False)
            cr.restore()
        cr.restore()


def shot_cyclopes(cr, t, T):         # q1: three Cyclopes, the greatest smiths
    bg(cr, "cell", set_cell, T, kind="cell")
    cr.save()
    cam(cr, 1.08 + 0.08 * ease_io(t / 3), 960, 640)
    anvil(cr, 1740, 960, 0.7)
    for k, x in enumerate((420, 900, 1360)):
        wake = clamp((T - V("q1") - 0.5 - k * 0.3) / 0.5)
        s_ = 1.3
        for sd in (-1, 1):
            chain(cr, x + sd * 95 * s_, 1000 - 120 * s_, x + sd * 260, 300, sag=50, t=T + sd)
        draw_cyclops(cr, x, 1000 - 6 * math.sin(T * 1.3 + k), s_, arm_l=(15, 10), arm_r=(15, 10), hammer=False,
                     lid=0.75 - 0.6 * wake, look=(0.5 * wake * (1 if k < 2 else -1), -0.4 * wake), lean=3 * math.sin(T + k))
    cr.restore()


def shot_handers(cr, t, T):          # q2: three giants, a hundred arms, fifty heads
    bg(cr, "cell", set_cell, T, kind="cell")
    cr.save()
    zoom = ease_io(clamp(t / 3.0))
    cam(cr, 0.9 + 0.12 * zoom, 960, 560 - 60 * zoom)
    for k, x in enumerate((420, 960, 1500)):
        strain = 0.25 * math.sin(T * 1.7 + k * 2)
        for side in (-1, 1):
            chain(cr, x + side * 130, 620, x + side * 420, 300, sag=60, t=T + k)
        draw_hundred_hander(cr, x, 1010, 0.82, t=T + k, lift=strain - 0.1)
    cr.restore()


def shot_free(cr, t, T):             # q3: you go down and break their chains
    bg(cr, "cell", set_cell, T, kind="cell")
    cr.save()
    cam(cr, 1.05, 900, 600, *shake(T, 12 * max(recoil(T, SNAP[0]), recoil(T, SNAP[1])), 7))
    giants = [(560, "h"), (1320, "c")]
    for i, (x, kind) in enumerate(giants):
        broke = ease_out(clamp((T - SNAP[i]) / 0.4))
        up = ease_out(clamp((T - SNAP[i] - 0.3) / 0.8))
        chain(cr, x, 640, x + (300 if i else -300), 300, sag=70, t=T, broken=broke)
        if kind == "h":
            draw_hundred_hander(cr, x, 1010 + 30 * (1 - up), 0.85, t=T, lift=-0.3 + 1.1 * up, chained=broke < 0.5)
        else:
            draw_cyclops(cr, x, 1010 + 20 * (1 - up), 1.25, arm_l=(15 + 140 * up, 10 - 90 * up),
                         arm_r=(15 + 140 * up, 10 - 90 * up), hammer=False, lid=0.6 * (1 - up), look=(-0.6, -0.3))
        if 0 <= T - SNAP[i] < 0.6:
            sparks(cr, x + (150 if i else -150), 470, T - SNAP[i], 1.0, n=22)
            glow(cr, x + (150 if i else -150), 470, 140, hexc("#ffd36b"), 0.8 * (1 - (T - SNAP[i]) / 0.6))
    # Zeus walks in with a torch, then yanks each chain
    yank = max(recoil(T, SNAP[0] - 0.15, d=0.6), recoil(T, SNAP[1] - 0.15, d=0.6))
    p = Pose(x=0, y=1010, s=1.3, expr="determined", hold_l=prop_torch(100), arm_l=(60, -40), arm_r=(20, 15),
             look=(-0.2, -0.3))
    x0 = walk(T, T0["free"], SNAP[0] - 0.4, -200, 940)
    xo = x0["x"]
    p = p.but(x=xo, stride=x0["stride"], bob=x0["bob"], lean=x0["lean"] - 14 * yank,
              arm_r=(150 - 60 * yank, -40), expr="angry" if yank > 0.2 else "determined")
    Chibi(ZEUS).draw(cr, p)
    cr.restore()


def forge_scene(cr, T, glow_k=1.0):
    paint_set(cr, "forge", set_forge)
    cr.save()
    return cr


def cyclops_at_anvil(cr, x, y, s, T, ph, flip=False):
    """A Cyclops hammering in rhythm; ph = phase offset (strikes)."""
    beat = ((T - STRIKES[0] + ph) / 0.62) % 1
    up = ease_out(beat / 0.7) if beat < 0.7 else 1 - ease_in((beat - 0.7) / 0.3)
    cr.save()
    if flip:
        cr.translate(x, 0)
        cr.scale(-1, 1)
        cr.translate(-x, 0)
    draw_cyclops(cr, x, y, s, arm_l=(40, 30), arm_r=(70 + 100 * up, -60 * up - 10), lean=6 - 8 * up,
                 look=(0.5, 0.7))
    cr.restore()


def shot_forge(cr, t, T):            # r1: the Cyclopes forge three gifts
    paint_set(cr, "forge", set_forge)
    cr.save()
    hit = max(recoil(T, st, d=0.25) for st in STRIKES)
    cam(cr, 1.1 + 0.08 * ease_io(t / 3), 960, 640, *shake(T, 5 * hit, 3))
    glow(cr, 960, 860, 300, hexc("#ff8a2a"), 0.5 + 0.3 * hit)
    anvil(cr, 960, 930, 0.85)
    cr.rectangle(905, 858, 110, 20)          # the glowing work on the anvil
    _fs(cr, mix(hexc("#ff5a1a"), hexc("#fff3c4"), 0.4 + 0.5 * hit), 4)
    cyclops_at_anvil(cr, 700, 1030, 1.35, T, 0.0)
    cyclops_at_anvil(cr, 1220, 1030, 1.35, T, 0.31, flip=True)
    draw_cyclops(cr, 1680, 1030, 1.1, arm_l=(60 + 20 * math.sin(T * 6), -80), arm_r=(60 - 20 * math.sin(T * 6), -80),
                 hammer=False, look=(-0.8, 0.4))   # the third one works the bellows
    for st in STRIKES:
        if 0 <= T - st < 0.6:
            sparks(cr, 960, 850, T - st, 1.0, n=18)
    cr.restore()


def _helm_icon(cr, x, y):
    helmet(cr, x, y + 30, 0.9)


def _trident_icon(cr, x, y):
    cr.save()
    cr.translate(x, y + 90)
    prop_trident(220)(cr, 0, 0, 0, CAST["poseidon"], True)
    cr.restore()


def _bolt_icon(cr, x, y):
    cr.save()
    cr.translate(x, y + 70)
    prop_bolt(170)(cr, 0, 0, 0, CAST["zeus_young"], True)
    cr.restore()


def shot_helm(cr, t, T):             # r2: for Hades, a helmet of invisibility
    paint_set(cr, "forge", set_forge)
    cr.save()
    cam(cr, 1.2, 860, 600)
    gone = ease_io(clamp((T - VANISH) / 0.8))
    on = ease_io(clamp((T - V("r2") - 0.5) / 0.6))
    hx, hy = 860, 1010
    _, _, head_y = Chibi(CAST["hades"])._geo(Pose())
    hp = act(T, Pose(x=hx, y=hy, s=1.45, expr="smug", arm_l=(20, 15), arm_r=(20, 15), look=(0.4, -0.3)),
             [(V("r2") + 0.1, dict(arm_l=(160, -40), arm_r=(160, -40)), 0.4),
              (V("r2") + 1.0, dict(arm_l=(20, 15), arm_r=(20, 15), expr="grin"), 0.4)])
    shimmer = (0.5 + 0.5 * math.sin(T * 9)) * gone
    Chibi(CAST["hades"]).draw(cr, hp.but(alpha=1 - 0.93 * gone))
    hy0 = hy + head_y * 1.45 - 10
    helmet(cr, hx, hy0 - 300 * (1 - on), 1.75, a=1 - 0.93 * gone)
    if gone > 0:                             # a heat-haze outline where he stood
        for k in range(10):
            a = k * 0.63 + T * 2
            _sparkle(cr, hx + 150 * math.cos(a) * 0.8, hy - 300 + 260 * math.sin(a), 8, (0.8, 0.6, 1, 0.6 * shimmer))
    cyclops_at_anvil(cr, 1500, 1030, 1.2, T, 0.2, flip=True)
    cr.restore()
    gift_card(cr, T, V("r2") + 0.3, "HELM OF DARKNESS", "FOR HADES • INVISIBLE", _helm_icon, hud.MAGENTA)


def shot_trident(cr, t, T):          # r3: for Poseidon, a trident that shakes the earth
    paint_set(cr, "forge", set_forge)
    q = recoil(T, SLAM, d=0.9)
    cr.save()
    cam(cr, 1.15, 900, 600, *shake(T, 26 * q, 17))
    pp = act(T, Pose(x=900, y=1010, s=1.45, expr="determined", arm_l=(20, 15), arm_r=(75, 70),
                     hold_r=prop_trident(260), look=(0.3, -0.2)),
             [(SLAM - 0.5, dict(arm_r=(165, -10), y=990, lean=-8, expr="angry"), 0.35),
              (SLAM - 0.08, dict(arm_r=(60, 80), y=1010, lean=10, expr="furious"), 0.08)])
    Chibi(CAST["poseidon"]).draw(cr, pp)
    if T > SLAM:                             # the floor splits
        u = ease_out(clamp((T - SLAM) / 0.4))
        for side in (-1, 1):
            _smooth(cr, [(1000, 1010), (1000 + side * 260 * u, 1030), (1000 + side * 520 * u, 1015)], close=False, k=0.3)
            _src(cr, hexc("#ff7a1f"))
            cr.set_line_width(8)
            cr.stroke()
        for k in range(8):
            v = (T - SLAM) / 0.9
            if v < 1:
                cr.arc(1000 + (k - 4) * 40 * v * 3, 1000 - 300 * v + 400 * v * v, 12, 0, 2 * math.pi)
                _src(cr, hexc("#5ac8d8"), 1 - v)
                cr.fill()
        dust(cr, 1000, 1010, T - SLAM, w=1.6)
    cr.restore()
    gift_card(cr, T, V("r3") + 0.3, "TRIDENT", "FOR POSEIDON • QUAKES", _trident_icon, hud.CYAN)


def shot_bolt(cr, t, T):             # r4: and for you... lightning
    paint_set(cr, "forge", set_forge)
    got = ease_out(clamp((T - CATCH) / 0.3))
    cr.save()
    cam(cr, 1.15 + 0.15 * ease_io(clamp((T - CATCH) / 1.5)), 960, 560, *shake(T, 14 * recoil(T, CATCH, d=0.8), 9))
    # it comes down out of the forge fire into your hand
    zp = act(T, Pose(x=960, y=1010, s=1.5, expr="determined", arm_l=(20, 15), arm_r=(20, 15), look=(0, -0.6)),
             [(V("r4") + 0.2, dict(arm_r=(165, -10), expr="shocked"), 0.4),
              (CATCH, dict(expr="grin", head_tilt=-6), 0.2)])
    J = Chibi(ZEUS).draw(cr, zp.but(hold_r=prop_bolt(200) if got > 0 else None))
    hx, hy = 960 + J["hand_r"][0] * 1.5, 1010 + J["hand_r"][1] * 1.5
    if T < CATCH:
        u = clamp((T - V("r4") - 0.2) / max(0.2, CATCH - V("r4") - 0.2))
        by = -100 + (hy - 140 + 100) * ease_in(u)
        glow(cr, hx, by, 180, hexc("#4fc3ff"), 0.9)
        prop_bolt(200)(cr, hx, by + 90, 0, CAST["zeus_young"], True)
    else:
        for k in range(6):
            a = k * 1.05 + T * 5
            cr.move_to(hx, hy - 120)
            cr.line_to(hx + math.cos(a) * 200 * got, hy - 120 + math.sin(a) * 200 * got)
        _src(cr, (0.8, 0.95, 1, 0.6 * (0.6 + 0.4 * math.sin(T * 30))))
        cr.set_line_width(3)
        cr.stroke()
    cr.restore()
    if 0 <= T - CATCH < 0.2:
        flash(cr, 0.8 * (1 - (T - CATCH) / 0.2), (0.85, 0.95, 1))
    gift_card(cr, T, CATCH + 0.4, "THUNDERBOLT", "FOR YOU • POWER MAX", _bolt_icon, hud.GOLD)


def shot_aegis(cr, t, T):            # s1: Amalthea's skin over your arm; arrows bounce off
    bg(cr, "dawn", set_dawn, T, kind="storm")
    cr.save()
    cam(cr, 1.1, 900, 640)
    guard = ease_out(clamp((ARROWS[0] - 0.7 - T) * -1 / 0.4))
    zp = Pose(x=760, y=1010, s=1.45, expr="determined", arm_l=(20 + 120 * guard, -90 * guard), arm_r=(30, 30),
              hold_r=prop_bolt(160), look=(0.8, 0), lean=-4 * guard, turn=0.2)
    hits = [recoil(T, a + 0.55, d=0.25) for a in ARROWS]
    zp = zp.but(lean=zp.lean - 6 * max(hits))
    J = Chibi(ZEUS).draw(cr, zp)
    sx_, sy_ = 760 + J["hand_l"][0] * 1.45, 1010 + J["hand_l"][1] * 1.45
    if guard > 0:                            # the goat-skin shield on his arm
        glow(cr, sx_ + 20, sy_ - 20, 140, hexc("#ffe7a8"), 0.35 + 0.4 * max(hits))
        _ell(cr, sx_ + 30, sy_ - 20, 85, 100)
        _fs(cr, _vg(sy_ - 120, sy_ + 80, hexc("#f4ead2"), hexc("#c9b48a")), 6)
        _ell(cr, sx_ + 30, sy_ - 20, 30, 30)
        _fs(cr, hexc("#ffc93a"), 4)
        for k in range(10):
            a = k * 0.63
            _ell(cr, sx_ + 30 + 70 * math.cos(a), sy_ - 20 + 84 * math.sin(a), 8, 5, a)
            _src(cr, hexc("#d9c7a0"))
            cr.fill()
    for i, a in enumerate(ARROWS):
        u = (T - a) / 0.55
        if 0 <= u < 1:
            arrow(cr, W + 100 - (W + 100 - sx_ - 120) * u, sy_ - 40 + 30 * math.sin(i) - 60 * (1 - u), math.pi + 0.08)
        elif 1 <= u < 2.4:
            v = u - 1
            arrow(cr, sx_ + 120 + 300 * v, sy_ - 40 - 400 * v + 600 * v * v, -1.2 + 6 * v)
            if v < 0.3:
                _sparkle(cr, sx_ + 115, sy_ - 40, 34 * (1 - v / 0.3), (1, 1, 0.8, 1))
    cr.restore()


def shot_aegis2(cr, t, T):           # s2: the Aegis; she's still protecting you
    bg(cr, "dawn", set_dawn, T, kind="storm")
    cr.save()
    cam(cr, 1.35 + 0.1 * ease_io(t / 3), 900, 560)
    ghost = clamp((T - w("s2", 5)) / 0.8)
    if ghost > 0:                            # Amalthea, faint, standing guard behind him
        cr.push_group()
        draw_goat(cr, 1180, 1000, 1.0, expr="kind", broken_horn=True)
        pat = cr.pop_group()
        glow(cr, 1150, 800, 300, hexc("#fff3c4"), 0.35 * ghost)
        cr.set_source_rgba(1, 0.97, 0.85, 0.45 * ghost)
        cr.mask(pat)
    zp = Pose(x=840, y=1010, s=1.45, expr="kind" if ghost > 0.3 else "determined", arm_l=(110, -80), arm_r=(30, 30),
              look=(0.5, 0.2), head_tilt=6 * ghost)
    J = Chibi(ZEUS).draw(cr, zp)
    sx_, sy_ = 840 + J["hand_l"][0] * 1.45, 1010 + J["hand_l"][1] * 1.45
    glow(cr, sx_ + 30, sy_ - 20, 170, hexc("#ffe7a8"), 0.5)
    _ell(cr, sx_ + 30, sy_ - 20, 85, 100)
    _fs(cr, _vg(sy_ - 120, sy_ + 80, hexc("#f4ead2"), hexc("#c9b48a")), 6)
    _ell(cr, sx_ + 30, sy_ - 20, 30, 30)
    _fs(cr, hexc("#ffc93a"), 4)
    cr.restore()


def shot_firstbolt(cr, t, T):        # t1: the first bolt; forests burn; the sea boils
    hit = THROW + 0.35
    if T < hit:
        bg(cr, "dawn", set_dawn, T, kind="storm")
        cr.save()
        cam(cr, 1.15, 960, 600)
        zp = act(T, Pose(x=960, y=1010, s=1.5, expr="determined", arm_l=(40, 20), arm_r=(150, -20),
                         hold_r=prop_bolt(200), look=(0.4, -0.4)),
                 [(THROW - 0.4, dict(arm_r=(175, -60), lean=-10, y=1000), 0.3),       # wind-up
                  (THROW, dict(arm_r=(80, 20), lean=14, expr="furious", hold_r=None), 0.12)])
        Chibi(ZEUS).draw(cr, zp)
        if T > THROW:
            u = (T - THROW) / 0.35
            speed_lines(cr, 960 + 900 * u, 500 - 300 * u, -0.3, a=0.9)
            glow(cr, 960 + 900 * u, 500 - 300 * u, 120, hexc("#4fc3ff"), 0.9)
        cr.restore()
        return
    bg(cr, "seaforest", set_sea_forest, T, kind="storm")
    v = T - hit
    cr.save()
    cam(cr, 1.0, 960, 560, *shake(T, 22 * recoil(T, hit, d=1.0), 41))
    sky_bolt(cr, 560, -20, 720, 7, clamp(1 - v / 0.6) + 0.2 * (v < 0.1))
    for k, x in enumerate(range(60, 1000, 70)):
        burn = clamp((T - BURN + 0.2 - abs(x - 560) / 900) / 0.5)
        flame_tree(cr, x, 700 + 30 * math.sin(k), T, k, burn)
    boil = clamp((T - BOIL + 0.3) / 0.6)
    for k in range(40):                      # the boiling sea
        q = (T * 1.2 + k * 0.37) % 1
        x = 1150 + (k * 97) % 760
        y = 760 + (k * 53) % 300
        _ell(cr, x, y - 20 * q, 8 + 16 * q, 6 + 12 * q)
        _src(cr, (0.85, 0.95, 1, 0.8 * boil * (1 - q)))
        cr.set_line_width(3)
        cr.stroke()
        _ell(cr, x, y - 160 * q, 30 + 40 * q, 20 + 30 * q)
        _src(cr, (0.9, 0.9, 0.95, 0.25 * boil * (1 - q)))
        cr.fill()
    cr.restore()
    if v < 0.25:
        flash(cr, 1.0 - v / 0.25)


def shot_rocks(cr, t, T):            # t2: three hundred rocks at a time; the sky goes dark
    bg(cr, "thessaly", set_thessaly, T)
    dark = clamp((T - ROCKS_T - 1.0) / 2.0)
    cr.save()
    cam(cr, 1.0, 960, 560)
    for k, x in enumerate((240, 520, 800)):
        throw = (T - ROCKS_T + k * 0.3) % 1.4 / 1.4
        draw_hundred_hander(cr, x, 1060, 0.7, t=T * 2 + k, lift=-0.4 + 1.6 * math.sin(math.pi * throw) ** 2,
                            chained=False)
    rng = np.random.default_rng(9)
    n = int(120 * clamp((T - ROCKS_T) / 1.6))
    for k in range(n):
        st = ROCKS_T + rng.uniform(0, 3.5)
        u = (T - st) / 1.6
        if not 0 <= u < 1:
            continue
        x0, y0 = rng.uniform(150, 900), 700
        x1, y1 = rng.uniform(1100, 2000), rng.uniform(600, 900)
        x = x0 + (x1 - x0) * u
        y = y0 + (y1 - y0) * u - rng.uniform(500, 800) * math.sin(math.pi * u)
        big_stone(cr, x, y, rng.uniform(0.18, 0.4), u * 6 + k, slime=0)
    cr.restore()
    if dark > 0:
        cr.set_source_rgba(0.04, 0.02, 0.05, 0.6 * dark)
        cr.paint()


def shot_fall(cr, t, T):             # u1: the Titans fall; the gate of Tartarus slams shut
    paint_set(cr, "tartarus", set_tartarus)
    cr.save()
    shut = ease_in(clamp((T - GATE + 0.5) / 0.5))
    cam(cr, 1.0, 960, 540, *shake(T, 30 * recoil(T, GATE, d=1.0), 51))
    for k in range(6):                       # Titans tumbling down into the red
        u = clamp((T - V("u1") - k * 0.25) / 1.6)
        if 0 < u < 1:
            x = 700 + (k * 113) % 520
            cr.push_group()
            Chibi(CAST[["kronos_young", "atlas", "koures"][k % 3]]).draw(
                cr, Pose(x=0, y=0, s=0.9 * (1 - 0.6 * u), expr="scared", arm_l=(160, -40), arm_r=(150, -30)))
            pat = cr.pop_group()
            cr.save()
            cr.translate(x, 200 + 900 * ease_in(u))
            cr.rotate(u * 4 * (1 if k % 2 else -1))
            cr.set_source_rgba(0.08, 0.02, 0.04, 0.9)
            cr.mask(pat)
            cr.restore()
    # bronze doors swing shut over the pit
    for side in (-1, 1):
        wdt = 560
        x_edge = W / 2 + side * (wdt + 300 * (1 - shut))
        cr.save()
        x0 = min(x_edge, W / 2 + side * (300 * (1 - shut)))
        cr.rectangle(x0 if side > 0 else x_edge, 0, wdt, H)
        _fs(cr, _vg(0, H, hexc("#b8863a"), hexc("#5a3a12")), 8)
        for yy in (180, 540, 900):
            cr.rectangle((x0 if side > 0 else x_edge) + 30, yy - 30, wdt - 60, 60)
            _fs(cr, hexc("#8a5a1f"), 5)
            for k in range(6):
                cr.arc((x0 if side > 0 else x_edge) + 70 + k * 85, yy, 10, 0, 2 * math.pi)
                _fs(cr, hexc("#ffd166"), 3)
        cr.restore()
    if T > GATE:
        dust(cr, W / 2, 1060, T - GATE, w=3.0, n=14)
    cr.restore()


def shot_atlas(cr, t, T):            # u2: Atlas holds up the sky, forever
    bg(cr, "skydome", set_sky_dome, T, kind="atlas")
    load = ease_out(clamp((T - w("u2", 9)) / 0.7))
    cr.save()
    cam(cr, 1.0 + 0.12 * ease_io(t / 5), 960, 520)
    sink = 30 * load + 6 * math.sin(T * 1.8) * load
    sky_sphere(cr, 960, 230 + 300 * (1 - load) - 300 * (1 - load) + sink * 0.6, 280, T)
    Chibi(CAST["atlas"]).draw(cr, Pose(x=960, y=880 + sink * 0.3, s=1.45, expr="pain" if load > 0.4 else "angry",
                                       arm_l=(165, -30), arm_r=(165, -30), legs=40 + 20 * load, lean=2 * math.sin(T * 1.8)))
    for k in range(3):                       # sweat
        q = (T * 1.5 + k / 3) % 1
        cr.arc(900 + k * 60, 500 + 120 * q, 6, 0, 2 * math.pi)
        _src(cr, (0.7, 0.85, 1, 0.8 * (1 - q) * load))
        cr.fill()
    cr.restore()


def shot_throne(cr, t, T):           # u3: you won; you stare at your father's empty throne
    paint_set(cr, "throne", lambda c: set_palace(c, throne=True))
    cr.set_source_rgba(0.05, 0.05, 0.12, 0.45)
    cr.paint()
    cr.save()
    push = ease_io(clamp(t / 5.5))
    cam(cr, 1.0 + 0.3 * push, 960, 560)
    # a cold shaft of light on the empty seat, the old crown left on it
    g = cairo.LinearGradient(960, 0, 960, 900)
    g.add_color_stop_rgba(0, 0.8, 0.85, 1, 0.0)
    g.add_color_stop_rgba(1, 0.8, 0.85, 1, 0.22)
    _poly(cr, [(860, 0), (1060, 0), (1260, 900), (660, 900)])
    cr.set_source(g)
    cr.fill()
    crown(cr, 960, 760, 0.9)
    zp = act(T, Pose(x=520, y=1030, s=1.35, expr="determined", hold_r=prop_bolt(150), arm_l=(20, 15),
                     arm_r=(30, 30), look=(0.8, -0.3), turn=0.4),
             [(w("u3", 2), dict(expr="sad", head_tilt=6), 0.6),
              (w("u3", 9), dict(look=(0.9, -0.5), lean=4), 0.8)])
    Chibi(ZEUS).draw(cr, zp.but(**walk(T, T0["throne"], T0["throne"] + 2.0, 300, 520)) if T < T0[
        "throne"] + 2.0 else zp)
    cr.restore()
    fade = clamp((T - (END - 1.0)) / 0.9)
    if fade > 0:
        cr.set_source_rgba(0, 0, 0, fade)
        cr.paint()


SHOT_FN = {k[5:]: v for k, v in dict(globals()).items() if k.startswith("shot_")}


# ====================================================================== HUD
def hud_layer(cr, T):
    hud.level_card(cr, T, 4, "TEN YEARS OF THUNDER", total=9, dur=B.card)
    hud.stage_tag(cr, T - (V("p1") + 0.3), "THESSALY • OTHRYS VS OLYMPUS", dur=3.0)
    if YEARS[0] <= T < B.next_t("war"):
        yr = 1 + int(9 * clamp((T - YEARS[0]) / (YEARS[1] - YEARS[0])))
        hud.panel(cr, W - 340, 70, 270, 120, border=hud.ORANGE, step=6)
        hud.pixel_text(cr, "YEAR", W - 320, 92, 5, hud.WHITE)
        hud.pixel_text(cr, str(yr), W - 100, 92, 10, (hud.GOLD, hud.ORANGE), align="right")
        tug = 0.5 + 0.08 * math.sin(T * 2.3)
        hud.stat_bar(cr, 5, "TITANS", tug, tug, x=W - 900, y=220, w=380, col=hud.RED, segs=16)
        hud.stat_bar(cr, 5, "GODS", 1 - tug, 1 - tug, x=W - 900, y=280, w=380, col=hud.CYAN, segs=16)
    hud.score_pop(cr, T - (w("p1", 15) + 0.1), "STALEMATE", 960, 300, col=hud.ORANGE, px=8)
    hud.player_card(cr, T - (w("p2", 3) - 0.1), "GAIA", "THE EARTH • GRANDMOTHER",
                    portrait=chibi_portrait("gaia", "kind"), dur=2.6, player="NPC", accent=hud.GREEN)
    hud.stage_tag(cr, T - (V("p3") + 0.3), "TARTARUS • THE PIT", dur=2.8, accent=hud.RED)
    hud.stage_tag(cr, T - (V("q1") + 0.2), "CYCLOPES x3 • MASTER SMITHS", dur=2.8, tag="PRISONERS", accent=hud.ORANGE)
    hud.stage_tag(cr, T - (V("q2") + 0.2), "HUNDRED-HANDERS x3", dur=2.8, tag="PRISONERS", accent=hud.ORANGE)
    for i, s in enumerate(SNAP):
        hud.score_pop(cr, T - (s + 0.1), "FREED!", [560, 1320][i], 300, col=hud.GREEN, px=8)
    hud.score_pop(cr, T - (w("q3", 10) + 0.1), "♥ REMEMBER THEM", 960, 220, col=hud.MAGENTA, px=6)
    hud.item_get(cr, T - (w("s2", 2) + 0.1), "AEGIS", icon=lambda c, x, y, sz: _aegis_icon(c, x, y, sz), x=1450, y=360,
                 dur=2.4, label="ITEM GET!", accent=hud.WHITE)
    t = T - (THROW + 0.4)
    if 0 <= t < 3.0:
        hud.stat_bar(cr, t, "POWER", 0.2, 1.0, x=W - 760, y=90, w=480, col=hud.GOLD, segs=20, t_change=0.1)
        hud.score_pop(cr, t - 0.2, "MAX", W - 200, 180, col=hud.GOLD, px=7)
    hud.score_pop(cr, T - (w("t2", 4) + 0.2), "x300", 1300, 330, col=hud.ORANGE, px=10)
    if T > GATE - 0.05:
        k = back_out(clamp((T - GATE) / 0.3))
        a = clamp((B.next_t("fall") - T) / 0.3)
        if a > 0 and k > 0:
            cr.save()
            cr.translate(W / 2, 520)
            cr.scale(k, k)
            cr.push_group()
            hud.panel(cr, -330, -70, 660, 140, border=hud.RED, step=7)
            hud.pixel_text(cr, "TARTARUS", 0, -40, 11, (hud.RED, hud.ORANGE), align="center")
            cr.pop_group_to_source()
            cr.paint_with_alpha(a)
            cr.restore()
    hud.player_card(cr, T - (V("u2") + 0.1), "ATLAS", "TITAN GENERAL", lvl=80,
                    portrait=chibi_portrait("atlas", "angry"), dur=2.6, player="BOSS", accent=hud.RED)
    if w("u2", 14) <= T < B.next_t("atlas"):
        hud.panel(cr, W - 380, 70, 310, 120, border=hud.MAGENTA, step=6)
        hud.pixel_text(cr, "TIME LEFT", W - 360, 92, 4, hud.WHITE)
        hud.pixel_text(cr, "FOREVER", W - 100, 130, 5, hud.MAGENTA, align="right")
    hud.score_pop(cr, T - (V("u3") + 0.2), "VICTORY?", 1300, 300, col=hud.GOLD, px=7)


def _aegis_icon(cr, x, y, size):
    k = size / 120
    _ell(cr, x, y, 46 * k, 54 * k)
    _fs(cr, _vg(y - 54 * k, y + 54 * k, hexc("#f4ead2"), hexc("#c9b48a")), 4)
    _ell(cr, x, y, 16 * k, 16 * k)
    _fs(cr, hexc("#ffc93a"), 3)


# ====================================================================== audio
def build_audio():
    m = K.Mix(END)
    m.retro("sfx_sounds_fanfare1", 0.15, -20)
    m.lib("war_drum_loop", 0, -32)
    m.bed("war_drum_loop", V("p1") - 0.2, T0["gaia"] + 0.2, -28, fade=0.6)
    m.lib("crowd_shouting", V("p1") + 0.2, -30, T0["gaia"] - V("p1"))
    for k in range(6):
        m.lib("sword_clash", V("p1") + 0.6 + k * 0.9, -32, rate=0.9 + 0.05 * k)
    m.lib("magic_spell", V("p2") + 0.7, -26)
    m.lib("cinematic_boom", V("p3") - 0.1, -24)
    m.bed("cave_drips", T0["prison"], T0["forge"], -30, fade=0.6)
    m.lib("heartbeat", V("p3") + 0.5, -30, 2.5)
    m.retro("sfx_damage_hit2", w("p3", 17), -24)
    m.lib("metal_door_chains", V("q1") + 0.3, -30, 2.0)
    for s in SNAP:
        m.lib("metal_door_chains", s - 0.05, -20, 0.9, rate=1.15)
        m.lib("rock_break_small", s, -22)
        m.retro("sfx_coin_double1", s + 0.15, -27)
    m.bed("fire_crackle", T0["forge"], T0["aegis"], -28, fade=0.5)
    for st in STRIKES:
        if st < T0["helm"]:
            m.lib("hammer_anvil", st - 0.02, -22, 0.5, rate=1.0 + 0.04 * (STRIKES.index(st) % 3))
    m.lib("magic_spell", VANISH - 0.1, -22)
    m.retro("sfx_sounds_powerup3", V("r2") + 0.3, -26)
    m.lib("heavy_impact", SLAM, -16)
    m.lib("rock_break_small", SLAM + 0.05, -20)
    m.retro("sfx_sounds_powerup3", V("r3") + 0.3, -26)
    m.lib("lightning_strike", CATCH - 0.05, -16, 1.6)
    m.retro("sfx_sounds_fanfare1", CATCH + 0.4, -22)
    m.bed("wind_grass", T0["aegis"], T0["firstbolt"] + 0.4, -30, fade=0.5)
    for a in ARROWS:
        m._place(A.sfx_whoosh(0.3, 1200, 3000), a + 0.2, -30)
        m.lib("shield_hit", a + 0.55, -24, rate=1.2)
    m.retro("sfx_sounds_pause1_in", w("s2", 2), -28)
    m.lib("whoosh_cinematic", THROW - 0.2, -22)
    m.lib("lightning_strike", THROW + 0.3, -14)
    m.lib("thunder_clap", THROW + 0.45, -16, 3.5)
    m.lib("fire_crackle", BURN, -22, 3.0)
    m._place(A.lp(A.noise(2.5, 3), 900) * np.linspace(0, 1, int(2.5 * A.SR)) ** 0.5, BOIL - 0.2, -24)
    for k in range(6):
        m.lib("heavy_impact", ROCKS_T + 0.9 + k * 0.45, -26 - 2 * (k % 2), rate=1.1 + 0.05 * k)
    m.lib("crowd_shouting", V("t2"), -28, 3.0)
    m.lib("whoosh_cinematic", V("u1") - 0.2, -24)
    m.lib("metal_door_chains", GATE - 0.3, -18, 1.4)
    m.lib("heavy_impact", GATE, -14)
    m.lib("cinematic_boom", GATE + 0.05, -16)
    m.lib("monster_roar_low", V("u2") + 0.2, -28)
    m.lib("heavy_impact", w("u2", 9), -22, rate=0.8)
    m.lib("heartbeat", V("u3") + 0.4, -30, 3.0)
    return m.render(BATTLE, music_offset=42, narr=B.N, voice=B.voice, end=END,
                    music2=(MUSIC, T0["throne"] - 0.3, 205, 1.8, -4))


frame = B.main(SHOT_FN, hud_layer, build_audio, kinds=SHOT_KIND, amb_front=ambience_front)

if __name__ == "__main__":
    B.cli(build_audio)
