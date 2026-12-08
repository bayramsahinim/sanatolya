"""LEVEL 2 of "Your Life as Zeus": THE CAVE THAT COULDN'T CRY (Crete, the nymphs, the bees, Amalthea, the Kouretes).

    python -m episodes.zeus.level2 [out.mp4] [--frames 5,12.5]   (--frames = stills only, for checks)

Draft timings are estimated until the Charon take for this level exists (then fill MEASURED + VOICE).
"""
import math
import sys

import cairo
import numpy as np

from cinecode import hud, levelkit as K, env as E
from cinecode.chibi import (set_clock, Chibi, Pose, INK, draw_baby, draw_goat, draw_goat_horn, goat_horn_base, glow, _fs, _smooth, _ell, _limb, _cloud, _src,
                            _sparkle, meander, _poly)
from cinecode.core import W, H, hexc, shade, mix, clamp, ease_out, ease_io, ease_in, back_out, shake
from episodes.zeus.cast import CAST
from episodes.zeus.hook import cam, cached, flash, vignette, _vg, _grad, MUSIC, MAGIC, BABY_HAIR
from episodes.zeus.hud_preview import chibi_portrait

VOICE = "assets/audio/tts_zeus/level2_Charon.wav"   # None -> draft with estimated timing + subtitles
MEASURED = ({k: tuple(v) for k, v in __import__("json").loads(
    __import__("pathlib").Path(VOICE).with_suffix(".json").read_text()).items()} if VOICE else None)
LINES = [
    ("f1", "Your mother hides you in a cave on the island of Crete."),
    ("f2", "Nymphs raise you. Bees bring you honey. And a goat named Amalthea gives you her milk."),
    ("f3", "Don't forget her, either."),
    ("g1", "But babies cry. And if Kronos hears you, it's over."),
    ("g2", "So warriors called the Kouretes dance outside the cave all day, smashing spears on shields."),
    ("g3", "Every time you cry, they get louder."),
    ("h1", "You grow up in that noise. Fast."),
    ("h2", "You snap one of Amalthea's horns by accident, and it fills with food that never runs out."),
    ("h3", "You climb with her. Sleep against her. Learn to fight against her horns."),
    ("h4", "She's the closest thing you have to a father."),
    ("i1", "But goats don't live forever. One morning, Amalthea doesn't wake up."),
    ("i2", "You keep her skin. It's the first thing you ever lose."),
    ("j1", "Then your mother tells you the truth. Five brothers and sisters. Still alive. Still inside him."),
    ("j2", "How do you get five gods out of a Titan's stomach?"),
]
CARD = K.HEAD + 0.3                                   # LEVEL 2 card at the start
N = K.Narration(LINES, lead=CARD - 0.3, measured=MEASURED,
                pause_after={"f3": 0.5, "g1": 0.4, "h1": 0.6, "h4": 0.6, "i1": 4.0, "i2": 3.4}, cap=4.0)
V, word_t = N.V, N.word_t
END = N.end() + K.TAIL

SHOT_LINES = [("crete", "f1"), ("nursery", "f2"), ("goat", "f3"), ("cry", "g1"), ("kouretes", "g2"),
              ("louder", "g3"), ("grow", "h1"), ("horn", "h2"), ("life", "h3"), ("father", "h4"),
              ("autumn", "i1"), ("skin", "i2"), ("truth", "j1"), ("plan", "j2")]
SHOTS = [("card", 0.0)] + [(nm, 0.0 if i == 0 else V(k) - 0.3) for i, (nm, k) in enumerate(SHOT_LINES)]
SHOTS.insert([n for n, _ in SHOTS].index("skin"), ("dig", 0.0))

BLEAT = word_t("f2", 13) + 0.1               # "...a goat named Amalthea"
GOAT_IN = BLEAT - 0.8                        # she starts walking in from the right
GOAT_SEEN = GOAT_IN + 0.3                    # her head is on screen: bleat here
SNAP = word_t("h2", 7) + 0.05                # "...by accident": the horn gives way
GROW_D = V("h1", 1) - V("h1") + 1.6          # the growth montage (baby -> child -> boy)
DIES = word_t("i1", 9)                       # "...doesn't wake up."
SOUL = DIES + 0.9                            # her spirit leaves, rising to the sky
DIG = DIES + 2.3                             # cut: you dig her grave
FLOWER = V("i2", 1) + 0.3                    # a flower on the mound
STAR = V("i2", 1) + 1.3                      # tilt up: her star
SHOTS[[n for n, _ in SHOTS].index("dig")] = ("dig", DIG)


# ====================================================================== sets (static, cached) + ambience (per frame)
def set_crete(cr):
    E.sky(cr, [(0, "#1d1450"), (0.35, "#5a2d6e"), (0.62, "#e0705a"), (0.75, "#ffb36a")], H * 0.66)
    glow(cr, 1450, 600, 700, hexc("#ff9a5a"), 0.35)
    glow(cr, 1450, 600, 300, hexc("#ffe7a8"), 0.8)
    cr.arc(1450, 610, 88, 0, 2 * math.pi)
    _src(cr, hexc("#fff0c4"))
    cr.fill()
    for (x, y, rx, ry) in ((300, 300, 260, 34), (900, 220, 340, 30), (1700, 360, 220, 26), (1200, 440, 300, 22)):
        _ell(cr, x, y, rx, ry)
        cr.set_source(_vg(y - ry, y + ry, hexc("#ffb38a"), hexc("#a85a7a")))
        cr.fill()
    # far islands in the haze
    for (x, w, h, c) in ((1700, 260, 70, "#7a4a6a"), (1950, 380, 110, "#6a3f62"), (180, 200, 50, "#7a4a6a")):
        _smooth(cr, [(x - w, H * 0.66), (x - w * 0.3, H * 0.66 - h), (x + w * 0.2, H * 0.66 - h * 0.8),
                     (x + w, H * 0.66)], close=True, k=0.4)
        _src(cr, hexc(c))
        cr.fill()
    E.haze(cr, H * 0.55, H * 0.67, "#ffb38a", 0.35)
    cr.rectangle(0, H * 0.66, W, H)
    cr.set_source(_vg(H * 0.66, H, hexc("#3a6a9a"), hexc("#0f2240")))
    cr.fill()
    for k in range(14):
        y = H * 0.68 + k * k * 1.6 + k * 14
        _src(cr, hexc("#1c3a62"), 0.6)
        cr.set_line_width(3)
        for x in range(-40, W, 160):
            xx = x + (k * 53) % 160
            cr.move_to(xx, y)
            cr.curve_to(xx + 20, y - 6, xx + 40, y - 6, xx + 60, y)
        cr.stroke()
    # the island: slopes, forest, cliffs, path to the cave, Mount Ida with snow
    _smooth(cr, [(40, 790), (260, 600), (470, 400), (640, 290), (800, 350), (1010, 520), (1220, 700), (1300, 800)],
            close=True, k=0.35)
    _fs(cr, _vg(280, 800, hexc("#6f9a52"), hexc("#2a4a2a")), 7)
    cr.save()
    _smooth(cr, [(40, 790), (260, 600), (470, 400), (640, 290), (800, 350), (1010, 520), (1220, 700), (1300, 800)],
            close=True, k=0.35)
    cr.clip()
    E.range_(cr, 560, 120, 3, hexc("#5a8a46"), hexc("#7aa85a"), peaks=3)
    E.haze(cr, 280, 520, "#ffb38a", 0.25)
    rng = np.random.default_rng(14)
    for _ in range(70):
        x, y = 120 + rng.random() * 1100, 520 + rng.random() * 260
        E.cypress(cr, x, y, 40 + 30 * rng.random(), "#2f5a34")
    _src(cr, hexc("#c9a86a"), 0.9)
    cr.set_line_width(6)
    cr.move_to(1000, 790)
    cr.curve_to(900, 720, 760, 690, 690, 650)
    cr.stroke()
    cr.restore()
    _smooth(cr, [(560, 360), (640, 290), (730, 345), (690, 385), (640, 362), (600, 390)], k=0.4)
    _fs(cr, hexc("#f4f6ff"), 5)
    cr.move_to(570, 650)
    cr.curve_to(570, 565, 710, 565, 710, 650)
    cr.close_path()
    _fs(cr, _vg(565, 650, hexc("#1a0f08"), hexc("#000000")), 6)
    glow(cr, 640, 630, 80, hexc("#ffb347"), 0.5)
    _src(cr, hexc("#ffd36b"), 0.5)
    cr.set_line_width(4)
    cr.move_to(1300, 800)
    cr.curve_to(900, 820, 400, 815, 40, 795)
    cr.stroke()


def set_cave(cr):
    """Inside the cave: layered rock, a skylight with roots, honeycomb, jars, moss, a puddle."""
    E.sky(cr, [(0, "#2a1a10"), (0.5, "#4a3020"), (1, "#140b06")])
    # deep back chamber
    _ell(cr, 960, 560, 620, 360)
    cr.set_source(_vg(200, 920, hexc("#1a0f08"), hexc("#2a1a10")))
    cr.fill()
    # skylight with roots and greenery at the top
    cr.save()
    _ell(cr, 1250, 40, 170, 80)
    cr.clip()
    E.sky(cr, [(0, "#bfe6ff"), (1, "#7fbf5a")], 120)
    cr.restore()
    _ell(cr, 1250, 40, 170, 80)
    _src(cr, INK)
    cr.set_line_width(8)
    cr.stroke()
    for k, dx in enumerate((-120, -60, 20, 90, 140)):
        _limb(cr, [(1250 + dx, 60), (1250 + dx + 10, 120 + 30 * (k % 3)), (1250 + dx - 6, 170 + 40 * (k % 2))],
              7, hexc("#5a3a20"), 3)
    # layered rock walls
    for (pts, c0, c1) in (
            ([(-50, -50), (520, -50), (420, 220), (300, 520), (380, 900), (-50, 900)], "#5a3e2a", "#2a1a10"),
            ([(W + 50, -50), (1450, -50), (1560, 260), (1660, 560), (1560, 900), (W + 50, 900)], "#5a3e2a", "#2a1a10"),
            ([(-50, -50), (W + 50, -50), (W + 50, 60), (1500, 110), (1100, 70), (700, 140), (300, 90), (-50, 120)],
             "#4a3020", "#2a1a10")):
        _smooth(cr, pts, k=0.25)
        _fs(cr, _vg(-50, 900, hexc(c0), hexc(c1)), 7)
    rng = np.random.default_rng(21)
    _src(cr, INK, 0.3)
    cr.set_line_width(4)
    for _ in range(30):
        x = rng.choice([rng.random() * 380, 1560 + rng.random() * 360])
        y = 100 + rng.random() * 760
        cr.move_to(x, y)
        cr.line_to(x + rng.uniform(-40, 40), y + rng.uniform(20, 70))
    cr.stroke()
    for _ in range(18):
        x = rng.choice([rng.random() * 380, 1560 + rng.random() * 360])
        _ell(cr, x, 150 + rng.random() * 700, 30 + 30 * rng.random(), 10, rng.random())
        _src(cr, hexc("#5a7a3a"), 0.55)
        cr.fill()
    # stalactites
    for i, x in enumerate(range(260, 1720, 95)):
        h = 50 + (i * 37) % 110
        y0 = 90 + 20 * math.sin(i)
        _smooth(cr, [(x - 24, y0), (x + 24, y0), (x + 5, y0 + h), (x - 5, y0 + h)], k=0.3)
        _fs(cr, _vg(y0, y0 + h, hexc("#5a3e2a"), hexc("#3a2616")), 5)
    # honeycomb on the wall (the bees' home)
    for r_ in range(3):
        for c_ in range(4 - r_ % 2):
            hx, hy = 1660 + c_ * 34 + (r_ % 2) * 17, 300 + r_ * 30
            cr.new_path()
            for a in range(6):
                cr.line_to(hx + 18 * math.cos(a * math.pi / 3 + math.pi / 6), hy + 18 * math.sin(a * math.pi / 3 + math.pi / 6))
            cr.close_path()
            _fs(cr, hexc("#ffb31f"), 3)
    # torches in brackets
    for x in (380, 1540):
        _limb(cr, [(x, 470), (x, 560)], 18, hexc("#6b4628"), 5)
        cr.rectangle(x - 22, 520, 44, 14)
        _fs(cr, hexc("#6d6478"), 4)
    # floor, rocks, jars, puddle
    cr.rectangle(0, 880, W, 200)
    cr.set_source(_vg(880, H, hexc("#4a3020"), hexc("#140b05")))
    cr.fill()
    cr.rectangle(0, 874, W, 12)
    _src(cr, INK)
    cr.fill()
    for (x, y, sc, sd) in ((200, 905, 60, 1), (1720, 910, 70, 2), (560, 940, 34, 3), (1380, 950, 40, 4)):
        E.rock(cr, x, y, sc, "#6e5a4a", sd, moss="#5a7a3a")
    for (x, h, c) in ((1500, 90, "#b5652a"), (1560, 70, "#c97a3a"), (330, 80, "#a8552a")):
        _smooth(cr, [(x - 30, 900), (x - 36, 900 - h * 0.6), (x - 14, 900 - h), (x + 14, 900 - h),
                     (x + 36, 900 - h * 0.6), (x + 30, 900)], k=0.4)
        _fs(cr, _vg(900 - h, 900, hexc(c), shade(hexc(c), -0.35)), 5)
        meander(cr, x - 30, 900 - h * 0.62, x + 30, 900 - h * 0.5, hexc("#2a1a10"), bg=shade(hexc(c), -0.1))
    _ell(cr, 1250, 990, 160, 26)
    cr.set_source(_vg(965, 1015, hexc("#3a5a7a"), hexc("#1a2a3a")))
    cr.fill()
    # straw bed with a blanket edge and flowers
    _ell(cr, 960, 900, 260, 60)
    _fs(cr, _vg(840, 960, hexc("#e9c46a"), hexc("#b08a3a")), 6)
    _src(cr, hexc("#8a6a2a"), 0.7)
    cr.set_line_width(3)
    for k in range(40):
        a = k * 0.157
        cr.move_to(960 + math.cos(a) * 190, 900 + math.sin(a) * 38)
        cr.line_to(960 + math.cos(a + 0.25) * 262, 900 + math.sin(a + 0.25) * 60)
    cr.stroke()
    E.flowers(cr, 860, 880, 7, seed=3, x0=720, x1=1200, s=0.9)


def set_cave_mouth(cr):
    """Outside the cave in daylight: far ranges in haze, the cliff with the dark arch, olive trees, a meadow."""
    E.sky(cr, [(0, "#3f8fe0"), (0.6, "#a8d8ff"), (1, "#e8f6ff")], 760)
    glow(cr, 1700, 120, 420, hexc("#fff6d8"), 0.6)
    E.range_(cr, 700, 300, 1, hexc("#9ab8d8"), hexc("#c8dcf0"), peaks=4, snow="#ffffff")
    E.haze(cr, 420, 720, "#e8f6ff", 0.5)
    E.range_(cr, 800, 200, 2, hexc("#7a9a6a"), hexc("#a8c08a"), peaks=6)
    E.haze(cr, 600, 820, "#e8f6ff", 0.35)
    for x in (900, 980, 1840):
        E.cypress(cr, x, 830, 150, "#3f6a3a")
    # the cliff with the cave
    _smooth(cr, [(-50, 900), (-50, 120), (300, 60), (620, 200), (760, 520), (820, 900)], k=0.35)
    _fs(cr, _vg(60, 900, hexc("#a8988a"), hexc("#5a4a3e")), 7)
    cr.save()
    _smooth(cr, [(-50, 900), (-50, 120), (300, 60), (620, 200), (760, 520), (820, 900)], k=0.35)
    cr.clip()
    rng = np.random.default_rng(31)
    for _ in range(22):
        x, y = rng.random() * 760, 100 + rng.random() * 760
        _ell(cr, x, y, 40 + 50 * rng.random(), 14 + 10 * rng.random(), rng.uniform(-0.4, 0.4))
        _src(cr, (0, 0, 0, 0.12))
        cr.fill()
        _ell(cr, x - 6, y - 6, 30 + 30 * rng.random(), 6, rng.uniform(-0.4, 0.4))
        _src(cr, (1, 1, 1, 0.12))
        cr.fill()
    for _ in range(10):
        _ell(cr, rng.random() * 700, 80 + rng.random() * 300, 50, 16, rng.random())
        _src(cr, hexc("#6a9a4a"), 0.8)
        cr.fill()
    cr.restore()
    for k in range(7):                       # ivy hanging over the arch
        x = 170 + k * 55
        _limb(cr, [(x, 470), (x + 6, 520 + 20 * (k % 3)), (x - 4, 560 + 30 * (k % 2))], 8, hexc("#4f8f3f"), 3)
    cr.move_to(140, 880)
    cr.curve_to(140, 480, 560, 480, 560, 880)
    cr.close_path()
    _fs(cr, _vg(480, 880, hexc("#1a1008"), hexc("#000000")), 7)
    glow(cr, 350, 760, 120, hexc("#ff9a3a"), 0.25)
    for x, sd in ((1250, 2), (1700, 5)):
        E.olive(cr, x, 885, 0.95, seed=sd)
    cr.rectangle(0, 880, W, 200)
    cr.set_source(_vg(880, H, hexc("#c9a86a"), hexc("#7a5a3a")))
    cr.fill()
    cr.rectangle(0, 874, W, 12)
    _src(cr, INK)
    cr.fill()
    E.grass(cr, 878, 900, 60, "#6a8a3a", seed=2, h=24)
    for (x, y, sc, sd) in ((80, 1000, 70, 6), (1860, 1010, 80, 7), (620, 1040, 40, 8)):
        E.rock(cr, x, y, sc, "#a8988a", sd)


def set_meadow(cr):
    E.sky(cr, [(0, "#3f9ae8"), (0.65, "#b8e0ff"), (1, "#f0f8ff")], 780)
    glow(cr, 1500, 140, 460, hexc("#fff6d8"), 0.6)
    E.range_(cr, 650, 280, 11, hexc("#9ab0d0"), hexc("#c8d8ee"), peaks=3, snow="#ffffff")
    E.haze(cr, 380, 680, "#f0f8ff", 0.45)
    _smooth(cr, [(-50, 760), (300, 520), (560, 420), (760, 520), (1000, 640), (1300, 480), (1600, 380),
                 (W + 50, 520), (W + 50, H + 50), (-50, H + 50)], k=0.35)
    _fs(cr, _vg(380, 900, hexc("#a8b898"), hexc("#6a7a60")), 7)
    rng = np.random.default_rng(12)
    for _ in range(26):
        x = rng.random() * W
        E.cypress(cr, x, 700 + rng.random() * 140, 50 + 40 * rng.random(), "#4a6a40")
    E.haze(cr, 600, 860, "#f0f8ff", 0.3)
    _smooth(cr, [(-50, 880), (600, 820), (1300, 860), (W + 50, 820), (W + 50, H + 50), (-50, H + 50)], k=0.4)
    _fs(cr, _vg(820, H, hexc("#8fcf62"), hexc("#3f7f3a")), 7)
    E.grass(cr, 840, 1070, 160, "#4f8f3a", seed=9, h=30)
    E.flowers(cr, 860, 1070, 50, seed=4)
    for (x, y, sc, sd) in ((150, 990, 60, 1), (1780, 1000, 70, 2)):
        E.rock(cr, x, y, sc, "#9a8a7a", sd, moss="#6a9a4a")


def set_autumn(cr):
    E.sky(cr, [(0, "#4a2a5a"), (0.45, "#b0506a"), (0.8, "#ffb36a")], 860)
    glow(cr, 1500, 700, 520, hexc("#ffd36b"), 0.55)
    E.range_(cr, 760, 220, 21, hexc("#8a5a6a"), hexc("#b07a7a"), peaks=4)
    E.haze(cr, 520, 790, "#ffb38a", 0.45)
    E.range_(cr, 840, 120, 22, hexc("#9a5a3a"), hexc("#c07a4a"), peaks=7)
    for x, sd in ((1250, 1), (1650, 3), (1850, 4)):
        E.olive(cr, x, 860, 0.7, leaf="#d9823a", seed=sd)
    E.haze(cr, 700, 880, "#ffb38a", 0.3)
    _smooth(cr, [(-50, 880), (600, 840), (1300, 870), (W + 50, 840), (W + 50, H + 50), (-50, H + 50)], k=0.4)
    _fs(cr, _vg(840, H, hexc("#c0843a"), hexc("#5a3a1a")), 7)
    E.grass(cr, 850, 1060, 110, "#a8742a", seed=5, h=26)
    rng = np.random.default_rng(9)
    for k in range(60):
        _ell(cr, rng.random() * W, 870 + rng.random() * 200, 12, 6, rng.random() * 3)
        _src(cr, hexc(["#e76f2a", "#d9a33a", "#b5452a"][k % 3]))
        cr.fill()
    # bare tree with twigs
    _limb(cr, [(360, 880), (380, 600), (330, 380)], 46, hexc("#4a2c18"), 7)
    for (a, b) in (((380, 560), (520, 420)), ((350, 450), (220, 330)), ((340, 400), (430, 300)),
                   ((500, 440), (560, 380)), ((240, 340), (200, 280))):
        _limb(cr, [a, b], 20, hexc("#4a2c18"), 6)


def set_dusk_mouth(cr):
    set_cave_mouth(cr)
    cr.set_source_rgba(0.35, 0.12, 0.25, 0.45)
    cr.paint()
    glow(cr, 1500, 400, 600, hexc("#ff8a3a"), 0.35)


SHOT_KIND = {"card": "crete", "crete": "crete", "nursery": "cave", "goat": "cave", "cry": "cave",
             "kouretes": "mouth", "louder": "mouth", "grow": "meadow", "horn": "meadow", "father": "dusk",
             "autumn": "autumn", "dig": "autumn", "skin": "autumn", "truth": "dusk", "plan": "dusk"}


def ambience_back(cr, kind, T):
    """Animated things behind the characters (drawn right after the set)."""
    if kind == "crete":
        E.sea_glitter(cr, T, H * 0.67, H, 1150, 1750)
        E.birds(cr, T, n=6, y=380, seed=2, col=(0.25, 0.1, 0.25, 0.8))
    elif kind == "cave":
        E.god_rays(cr, 1250, 40, math.pi * 0.62, 0.5, 1000, T, a=0.16)
        for x in (380, 1540):
            E.torch_flame(cr, x, 470, T, 1.0, seed=x)
        E.drips(cr, T, (520, 760, 1150, 1420), 160, 880)
    elif kind in ("mouth", "meadow"):
        E.drifting_clouds(cr, T, [(200, 150, 160, 44, 12), (900, 110, 220, 54, 8), (1500, 210, 140, 38, 15)])
        E.birds(cr, T, n=4, y=160, seed=5, scale=0.8)
    elif kind == "dusk":
        E.drifting_clouds(cr, T, [(400, 160, 200, 40, 8), (1300, 120, 240, 46, 6)], lit="#ffb38a",
                          shade_col="#8a4a6a", a=0.85)
        E.birds(cr, T, n=4, y=200, seed=8, col=(0.15, 0.05, 0.15, 0.8), scale=0.8)
    elif kind == "autumn":
        E.god_rays(cr, 1500, 700, math.pi, 1.2, 1300, T, col="#ffd36b", a=0.12, n=7)
        E.birds(cr, T, n=5, y=260, seed=3, col=(0.2, 0.08, 0.15, 0.7), speed=50)


def ambience_front(cr, kind, T):
    """Animated things in front of everyone (screen space, after the shot)."""
    if kind == "cave":
        E.motes(cr, T, n=46, box=(900, 80, 800, 900), col="#fff3c4", a=0.55)
        E.grade(cr, "#ff9a3a", 0.18)
        E.vignette(cr, 0.55)
    elif kind in ("mouth", "meadow"):
        E.butterflies(cr, T, n=3, box=(0, 640, W, 240))
        E.motes(cr, T, n=18, box=(0, 300, W, 700), col="#ffffff", a=0.35, size=2.5, rise=6)
        E.grade(cr, "#fff3c4", 0.12)
        E.vignette(cr, 0.3)
    elif kind == "crete":
        E.grade(cr, "#ff9a5a", 0.15)
        E.vignette(cr, 0.4)
    elif kind == "dusk":
        E.fireflies(cr, T, n=18, box=(0, 560, W, 420))
        E.grade(cr, "#ff8a5a", 0.15)
        E.vignette(cr, 0.5)
    elif kind == "autumn":
        E.motes(cr, T, n=30, box=(600, 200, 1300, 800), col="#ffd36b", a=0.5)
        E.grade(cr, "#ff9a3a", 0.15)
        E.vignette(cr, 0.5)


def bg(cr, name, setfn, T):
    cr.set_source_surface(cached(name, setfn), 0, 0)
    cr.paint()
    ambience_back(cr, {"crete": "crete", "cave": "cave", "mouth": "mouth", "meadow": "meadow", "autumn": "autumn",
                       "dusk": "dusk"}.get(name, ""), T)


# ====================================================================== little drawings
def bee(cr, x, y, s, t, honey=True):
    cr.save()
    cr.translate(x, y)
    cr.scale(s, s)
    flap = 0.6 + 0.4 * math.sin(t * 60)
    for sx in (-1, 1):
        _ell(cr, sx * 8, -22, 14, 22 * flap, sx * 0.5)
        _fs(cr, (0.9, 0.95, 1.0, 0.75), 3)
    _ell(cr, 0, 0, 30, 21)
    _fs(cr, hexc("#ffc93a"), 4)
    cr.save()
    _ell(cr, 0, 0, 30, 21)
    cr.clip()
    for k in (-10, 6):
        cr.rectangle(k, -25, 9, 50)
        _src(cr, INK)
        cr.fill()
    cr.restore()
    _ell(cr, 28, -2, 6, 6)
    _fs(cr, INK, 0)
    if honey:
        cr.move_to(-6, 22)
        cr.curve_to(4, 34, 4, 44, -6, 44)
        cr.curve_to(-16, 44, -16, 34, -6, 22)
        _fs(cr, hexc("#ffb31f"), 3)
    cr.restore()


def tears(cr, x, y, t, a=1.0):
    for sx in (-1, 1):
        for k in range(2):
            q = (t * 1.8 + k * 0.5) % 1
            px, py = x + sx * (40 + 60 * q), y - 10 + 50 * q * q - 20 * q
            cr.arc(px, py, 7, 0, 2 * math.pi)
            _src(cr, (0.6, 0.85, 1, a * (1 - q)))
            cr.fill()


def cry_rings(cr, x, y, t, a):
    for k in range(3):
        q = (t * 1.4 + k / 3) % 1
        cr.arc(x, y, 60 + 260 * q, -math.pi * 0.95, -math.pi * 0.05)
        _src(cr, hexc("#ff5a7a"), a * (1 - q) * 0.8)
        cr.set_line_width(8)
        cr.stroke()


def prop_spear(size=230):
    def f(cr, x, y, ang, sp, back):
        if back:
            _limb(cr, [(x, y + size * 0.35), (x, y - size * 0.75)], 11, hexc("#7a5030"), sp.outline * 0.8)
            _smooth(cr, [(x - 16, y - size * 0.72), (x, y - size * 0.95), (x + 16, y - size * 0.72)], k=0.2)
            _fs(cr, hexc("#d9a33a"), sp.outline)
    return f


def prop_shield(r=70):
    def f(cr, x, y, ang, sp, back):
        if back:
            _ell(cr, x, y, r, r)
            _fs(cr, _vg(y - r, y + r, hexc("#f0c060"), hexc("#a8742a")), sp.outline)
            _ell(cr, x, y, r * 0.62, r * 0.62)
            _src(cr, INK, 0.5)
            cr.set_line_width(4)
            cr.stroke()
            _ell(cr, x, y, r * 0.2, r * 0.2)
            _fs(cr, hexc("#c0392b"), 4)
    return f


def cornucopia(cr, x, y, s, fill=1.0):
    cr.save()
    cr.translate(x, y)
    cr.scale(s, s)
    _smooth(cr, [(-150, -30), (-60, -20), (40, -60), (90, -110), (110, 30), (40, 60), (-60, 40), (-150, -10)],
            k=0.4)
    _fs(cr, _vg(-110, 60, hexc("#ffe08a"), hexc("#b8862a")), 6)
    if fill > 0:
        fr = [(80, -80, 26, "#e63946"), (120, -40, 24, "#7bc043"), (60, -40, 22, "#f4a261"), (110, -100, 20, "#9b5de5"),
              (150, -70, 22, "#ffd166"), (95, -15, 18, "#e63946")]
        for i, (fx, fy, r, c) in enumerate(fr[:int(len(fr) * fill + 0.99)]):
            _ell(cr, fx, fy, r, r)
            _fs(cr, hexc(c), 4)
            _ell(cr, fx - r * 0.3, fy - r * 0.35, r * 0.25, r * 0.2)
            _src(cr, (1, 1, 1, 0.5))
            cr.fill()
    cr.restore()


def leaves(cr, t, n=26, a=1.0):
    rng = np.random.default_rng(6)
    for k in range(n):
        x0, sp, ph = rng.random() * (W + 300), 60 + 80 * rng.random(), rng.random()
        q = (t * sp / H + ph) % 1
        x = x0 - 300 * q + 30 * math.sin(t * 2 + k)
        y = -40 + (H + 80) * q
        cr.save()
        cr.translate(x, y)
        cr.rotate(t * 2 + k)
        _ell(cr, 0, 0, 16, 8)
        _fs(cr, (*hexc(["#e76f2a", "#d9a33a", "#b5452a"][k % 3])[:3], a), 3)
        cr.restore()


def zeus_on_goat(cr, gx, gy, gs, spec_key, t, expr="grin"):
    """The child riding Amalthea (goat faces right; rider sits over her back)."""
    draw_goat(cr, gx, gy - 6 * abs(math.sin(t * 6)), gs, expr="happy", broken_horn=True)
    Chibi(CAST[spec_key]).draw(cr, Pose(x=gx - 10 * gs, y=gy - 190 * gs - 6 * abs(math.sin(t * 6)), s=0.8 * gs / 0.9,
                                        expr=expr, legs=38, arm_l=(150, -20), arm_r=(60, 60), lean=6))


# ====================================================================== shots
def shot_card(cr, t, T):
    bg(cr, "crete", set_crete, T)


def shot_crete(cr, t, T):            # f1: Rhea hides you in a cave on Crete
    bg(cr, "crete", set_crete, T)
    p = ease_io(clamp((T - V("f1")) / (V("f1", 1) - V("f1") + 0.4)))
    cr.save()
    cam(cr, 1.0 + 0.5 * p, 630, 600)
    # Rhea, tiny, walking up to the cave with the bundle
    x = 980 - 330 * p
    y = 700 - 80 * p
    Chibi(CAST["rhea"]).draw(cr, Pose(x=x, y=y, s=0.22, flip=True, expr="sad", stride=math.sin(T * 8) * (p < 1),
                                      arm_l=(25, -110), arm_r=(25, -110)))
    cr.restore()


def shot_nursery(cr, t, T):          # f2: nymphs, bees with honey, the goat with milk
    bg(cr, "cave", set_cave, T)
    cr.save()
    cam(cr, 1.05, 960, 600)
    draw_baby(cr, 960, 880 + 3 * math.sin(T * 2), 0.75, expr="happy", spark=True)
    # nymph rocking the baby
    Chibi(CAST["nymph"]).draw(cr, Pose(x=620, y=900, s=1.2, expr="kind", head_tilt=8 * math.sin(T * 1.6),
                                       arm_l=(30, 40), arm_r=(60, 50), turn=0.2, look=(0.6, 0.3)))
    # bees arrive on "Bees bring you honey"
    tb = T - word_t("f2", 3)
    for k in range(3):
        q = clamp((tb - k * 0.25) / 1.6)
        if q > 0:
            x = 1800 - 760 * ease_out(q) + 60 * math.sin(T * 5 + k)
            y = 300 + k * 70 + 40 * math.sin(T * 7 + k * 2) + 380 * ease_out(q) * (k == 0) * 0.5
            bee(cr, x, y, 0.9, T + k, honey=q < 0.95 or k)
    # goat walks in on "a goat named Amalthea"
    q = ease_out(clamp((T - GOAT_IN) / 1.0))
    if q > 0:
        draw_goat(cr, 2200 - 800 * q, 900, 0.95, expr="happy", broken_horn=False)
    cr.restore()


def shot_goat(cr, t, T):             # f3: don't forget her
    bg(cr, "cave", set_cave, T)
    cr.save()
    cam(cr, 1.35, 1000, 700)
    draw_goat(cr, 1220, 900, 1.0, expr="kind")
    draw_baby(cr, 960, 880, 0.75, expr="happy", spark=False, look=(0.6, -0.2))
    glow(cr, 1100, 620, 200, hexc("#ff8fb0"), 0.35 * clamp((T - V("f3")) / 0.6))
    cr.restore()


def shot_cry(cr, t, T):              # g1: babies cry; if Kronos hears, it's over
    bg(cr, "cave", set_cave, T)
    over = word_t("g1", 8)
    cr.save()
    cam(cr, 1.4 + 0.15 * ease_io(clamp(t / 3)), 960, 720)
    bx, by = 960, 880
    wob = 4 * math.sin(T * 30) if T > V("g1") + 0.4 else 0
    draw_baby(cr, bx + wob, by, 0.75, expr="pain", spark=False)
    if T > V("g1") + 0.4:
        cry_rings(cr, bx, by - 180, T, 1.0)
        tears(cr, bx, by - 175, T)
    cr.restore()
    # Kronos' eye opens far away
    a = clamp((T - over + 0.6) / 0.6)
    if a > 0:
        vignette(cr, hexc("#5a0010"), 0.8 * a)
        for ex in (-70, 70):
            glow(cr, 960 + ex, 160, 70, hexc("#ff8a1f"), 0.9 * a)
            _ell(cr, 960 + ex, 160, 34, 12 * a)
            _fs(cr, (1, 0.6, 0.2, a), 0)


DANCE_BPS = 1.1                                     # moves per second (steady: they never speed up)
DANCE = ["strike", "spin", "leap", "overhead", "bash", "kick"]
STRIKE_AT = {"strike": 0.75, "leap": 0.9, "overhead": 0.5, "bash": 0.5}   # phase of the clang in each move
KOURES_X = (700, 1000, 1330, 1630)


def dance(T, i):
    """Choreography for warrior i at time T: pairs (0,1) and (2,3) run the same six moves one beat apart,
    so the line is never in unison; 'bash' brings each pair together shield-to-shield."""
    b = T * DANCE_BPS + 0.12 * i
    beat, ph = int(b), b % 1
    mv = DANCE[(beat + (i // 2)) % len(DANCE)]
    side = -1 if i % 2 == 0 else 1                  # partner is to the right (+) for even i
    k = dict(dx=0.0, dy=0.0, legs=12, stride=0.0, arm_r=(60, -10), arm_l=(70, 50), lean=0.0, flip=False,
             bob=0.0, head_tilt=0.0, look=(0, 0), expr="grin", spear_up=False)
    hop = abs(math.sin(ph * math.pi))
    if mv == "strike":                               # spear high, smash it down on the shield
        r = ease_out(ph / 0.5) if ph < 0.5 else 1 - ease_in(clamp((ph - 0.5) / 0.25))
        k.update(dy=-22 * hop, legs=10 + 14 * r, arm_r=(60 + 110 * r, -10), lean=-6 + 12 * r,
                 stride=0.6 * math.sin(ph * 2 * math.pi))
    elif mv == "spin":                               # jump and turn around in the air
        k.update(dy=-70 * hop, flip=ph > 0.5, arm_r=(165, -10), arm_l=(150, 10), legs=20, stride=0.4,
                 head_tilt=12 * math.sin(ph * 2 * math.pi))
    elif mv == "leap":                               # crouch, big leap with spear overhead, land on the beat
        if ph < 0.3:
            c = ease_out(ph / 0.3)
            k.update(bob=30 * c, legs=12 + 16 * c, lean=8 * c, arm_r=(60 + 40 * c, -10))
        else:
            v = clamp((ph - 0.3) / 0.6)
            k.update(dy=-150 * math.sin(v * math.pi), legs=34 * math.sin(v * math.pi) + 10, arm_r=(170, -20),
                     arm_l=(120, 20), lean=-8 * math.sin(v * math.pi), expr="happy" if v < 0.9 else "grin")
    elif mv == "overhead":                           # shield over the head, spear strikes it from below
        r = ease_in(clamp(ph / 0.5)) if ph < 0.5 else 1 - ease_out(clamp((ph - 0.5) / 0.5))
        k.update(arm_l=(165, -15), arm_r=(110 + 50 * r, -60 + 40 * r), look=(0, -0.7), head_tilt=-6,
                 dy=-12 * hop, legs=18, stride=0.5 * math.sin(ph * 4 * math.pi))
    elif mv == "bash":                               # step to the partner and bang shields together
        m = math.sin(clamp(ph / 0.5) * math.pi / 2) if ph < 0.5 else math.cos(clamp((ph - 0.5) / 0.5) * math.pi / 2)
        k.update(dx=-side * 58 * m, flip=side > 0, arm_l=(95, -10), arm_r=(150, -30), lean=14 * m,
                 stride=0.8 * m, legs=14)
    elif mv == "kick":                               # high kick, spear thrust to the sky
        kk = math.sin(ph * math.pi)
        k.update(stride=1.0 * kk, lean=-12 * kk, arm_r=(175, -5), arm_l=(110, 30), dy=-30 * kk, legs=14,
                 expr="grin")
    return mv, ph, k


def koures(cr, x, y, s, T, i):
    mv, ph, k = dance(T, i)
    Chibi(CAST["koures"]).draw(cr, Pose(
        x=x + k["dx"], y=y + k["dy"], s=s, expr=k["expr"], legs=k["legs"], stride=k["stride"], flip=k["flip"],
        arm_r=k["arm_r"], arm_l=k["arm_l"], bob=k["bob"], head_tilt=k["head_tilt"], look=k["look"],
        hold_r=prop_spear(200), hold_l=prop_shield(62), lean=k["lean"]))
    sp = STRIKE_AT.get(mv)
    if sp is not None and 0 <= ph - sp < 0.12:       # the clang: a flash where the spear meets the shield
        a = 1 - (ph - sp) / 0.12
        gx = x + k["dx"] + (-70 if not k["flip"] else 70)
        gy = y + k["dy"] + (-380 if mv == "overhead" else -200)
        if mv == "bash":
            gx = x + k["dx"] - (-1 if i % 2 == 0 else 1) * 40
        glow(cr, gx, gy, 110, hexc("#fff3c4"), 0.9 * a)
        for r in range(6):
            ang = r * math.pi / 3 + 0.3
            cr.move_to(gx + math.cos(ang) * 30, gy + math.sin(ang) * 30)
            cr.line_to(gx + math.cos(ang) * (60 + 40 * (1 - a)), gy + math.sin(ang) * (60 + 40 * (1 - a)))
        _src(cr, hexc("#fff3c4"), a)
        cr.set_line_width(6)
        cr.stroke()
    return mv, ph


def strikes(t0, t1):
    """Every clang between t0 and t1 (for the sound), at most one per 0.16 s."""
    out, last = [], -1.0
    T = t0
    while T < t1:
        for i in range(4):
            mv, ph, _ = dance(T, i)
            sp = STRIKE_AT.get(mv)
            if sp is not None and 0 <= ph - sp < DANCE_BPS / 30 and T - last > 0.16:
                out.append(T)
                last = T
        T += 1 / 30
    return out


def shot_kouretes(cr, t, T):         # g2: the Kouretes dance, smashing spears on shields
    bg(cr, "mouth", set_cave_mouth, T)
    cr.save()
    cam(cr, 1.0 + 0.08 * ease_io(t / 5), 960, 560)
    for i, x in enumerate(KOURES_X):
        koures(cr, x, 960, 1.0, T, i)
    cr.restore()


def shot_louder(cr, t, T):           # g3: every time you cry, they get louder (same tempo, more of them)
    bg(cr, "mouth", set_cave_mouth, T)
    cr.save()
    cam(cr, 1.1 + 0.06 * ease_io(clamp(t / 3.0)), 1100, 560)
    for i, x in enumerate(KOURES_X):
        koures(cr, x, 960, 1.0, T, i)
    cr.restore()
    # inset: the crying baby in the cave
    cr.save()
    hud.panel(cr, 80, 240, 360, 300, border=hud.RED, step=6)
    cr.rectangle(92, 252, 336, 276)
    cr.clip()
    cr.set_source_rgb(*hexc("#2a1a10")[:3])
    cr.paint()
    draw_baby(cr, 260, 520, 0.6, expr="pain", spark=False)
    tears(cr, 260, 380, T)
    cry_rings(cr, 260, 360, T, 0.9)
    cr.restore()


def shot_grow(cr, t, T):             # h1: you grow up in that noise. Fast.
    bg(cr, "meadow", set_meadow, T)
    q = clamp(t / GROW_D)
    stage = 0 if q < 0.33 else (1 if q < 0.66 else 2)
    pop = (q * 3) % 1
    k = back_out(clamp(pop / 0.25))
    cr.save()
    cr.translate(960, 900)
    cr.scale(k, k)
    cr.translate(-960, -900)
    if stage == 0:
        draw_baby(cr, 960, 900, 0.9, expr="happy", spark=True)
    elif stage == 1:
        Chibi(CAST["zeus_child"]).draw(cr, Pose(x=960, y=900, s=1.2, expr="grin", arm_l=(150, -10), arm_r=(150, -10)))
    else:
        Chibi(CAST["zeus_child"].but(torso_h=104, leg_l=70, arm_l=80)).draw(
            cr, Pose(x=960, y=900, s=1.4, expr="determined", arm_l=(20, 10), arm_r=(165, -10)))
    cr.restore()
    glow(cr, 960, 700, 300 * (1 - pop), hexc("#ffffff"), 0.5 * (1 - pop))


FOODS = [("#e63946", 22), ("#7bc043", 20), ("#f4a261", 19), ("#9b5de5", 17), ("#ffd166", 21), ("#ff8fab", 16),
         ("#e63946", 18), ("#7bc043", 23)]


BOY = CAST["zeus_child"].but(torso_h=104, leg_l=70, arm_l=80)


def _hand_at(chibi, pose, hand):
    """Screen position of a hand for a pose (Chibi.draw reports hands in the body's own unscaled frame)."""
    scratch = cairo.Context(cairo.ImageSurface(cairo.FORMAT_A8, 4, 4))
    hx, hy = chibi.draw(scratch, pose)[hand]
    sg = -1 if pose.flip else 1
    a = math.radians(pose.lean)
    hx, hy = hx * math.cos(a) - hy * math.sin(a), hx * math.sin(a) + hy * math.cos(a)
    return pose.x + sg * hx * pose.s, pose.y + hy * pose.s


def _reach(chibi, pose, target, hand="hand_r"):
    """Pick the arm angle whose hand height meets the target, then slide the body so the hand lands on it."""
    best = None
    for ang in range(80, 176, 4):
        q = pose.but(**{"arm_r" if hand == "hand_r" else "arm_l": (ang, -15)})
        hx, hy = _hand_at(chibi, q, hand)
        if best is None or abs(hy - target[1]) < best[0]:
            best = (abs(hy - target[1]), q, hx)
    _, q, hx = best
    return q.but(x=q.x + target[0] - hx)


def _fruit(cr, x, y, r, col, spin=0.0):
    _ell(cr, x, y, r, r * 0.92, spin)
    _fs(cr, hexc(col), 3.5)
    _ell(cr, x - r * 0.3, y - r * 0.35, r * 0.28, r * 0.2)
    _src(cr, (1, 1, 1, 0.55))
    cr.fill()
    cr.move_to(x, y - r * 0.9)
    cr.line_to(x + r * 0.15, y - r * 1.3)
    _src(cr, INK)
    cr.set_line_width(3)
    cr.stroke()


def shot_horn(cr, t, T):             # h2: a horn-wrestling game; the horn snaps; it fills with endless food
    bg(cr, "meadow", set_meadow, T)
    t0 = SHOTS[[n for n, _ in SHOTS].index("horn")][1]
    since = T - SNAP
    snapped = since >= 0
    gs = 1.05
    # the game: you grab her horn with both hands and pull; she pulls back, harder each time
    play = clamp((T - t0) / max(0.1, SNAP - t0))
    tug = math.sin((T - t0) * 6.5) * (6 + 12 * play) if not snapped else 0.0
    strain = ease_in(clamp((T - (SNAP - 0.5)) / 0.5)) if not snapped else 0.0
    sh = shake(T, 9 * clamp(1 - since / 0.35)) if 0 <= since < 0.35 else (0, 0)
    z = 1.2 + 0.12 * play if not snapped else 1.32 - 0.12 * ease_io(clamp(since / 1.2))
    cr.save()
    cam(cr, z, 1120, 660, *sh)
    # the goat leans back against the pull, recoils at the snap, then comes back to nuzzle you
    recoil = -50 * math.sin(math.pi * clamp(since / 0.7)) if snapped else 0.0
    back = 40 * ease_io(clamp((since - 1.6) / 0.8)) if snapped else 0.0
    gx = 1000 - tug * 0.5 - 14 * strain + recoil + back
    gexpr = ("neutral" if play > 0.6 else "kind") if not snapped else (
        "wince" if since < 0.6 else ("neutral" if since < 1.6 else "happy"))
    dip = (38 + 6 * math.sin((T - t0) * 6.5)) if not snapped else 38 * (1 - ease_out(clamp(since / 0.5)))
    draw_goat(cr, gx, 900, gs, expr=gexpr, broken_horn=snapped, head_dip=dip)
    hbx, hby = goat_horn_base(gx, 900, gs, dip)
    kid = Chibi(BOY)
    if not snapped:
        # head to head: you grab her horn with both hands and push; she pushes back, harder each time
        pose = Pose(x=1400, y=900, s=1.35, expr="grin" if play < 0.5 else ("determined" if strain < 0.3 else "angry"),
                    flip=True, lean=-16 - 8 * strain + tug * 0.3, legs=30, stride=0.5 * math.sin(T * 7),
                    look=(0.8, 0.3))
        grip = (hbx - 10 * gs, hby - 40 * gs)
        pose = _reach(kid, pose, grip)
        pose = pose.but(arm_l=(30, 75))
        kid.draw(cr, pose)
        if strain > 0:                                           # the creak before the break
            for k in range(3):
                a = -1.2 + k * 0.6
                ln = 30 * strain
                cr.move_to(hbx + math.cos(a) * 20, hby - 30 + math.sin(a) * 20)
                cr.line_to(hbx + math.cos(a) * (20 + ln), hby - 30 + math.sin(a) * (20 + ln))
            _src(cr, hud.WHITE, 0.8 * strain)
            cr.set_line_width(5)
            cr.stroke()
    else:
        # you fly back and land on your bottom, the horn in your hands
        fly = ease_out(clamp(since / 0.45))
        hop = 70 * math.sin(math.pi * clamp(since / 0.45))
        kx = 1330 + 190 * fly
        sit = clamp(since / 0.45)
        fill = clamp((T - word_t("h2", 10)) / 0.8)
        expr = "shocked" if since < 0.9 else ("worried" if fill <= 0 else ("awe" if fill < 0.9 else "grin"))
        pose = Pose(x=kx, y=900 - hop + 40 * sit, s=1.25, expr=expr, flip=True, arm_l=(70, -50), arm_r=(95, -40),
                    lean=8 * sit, legs=70 * sit, look=(0.6, 0.2) if fill <= 0 else (-0.3, 0.5))
        kid.draw(cr, pose)
        hx_, hy_ = _hand_at(kid, pose, "hand_r")
        ang = -0.9 + 0.9 * fly + (0.15 * math.sin(T * 3) if fill > 0 else 0)
        if fill > 0:
            glow(cr, hx_ - 30, hy_ - 30, 150 + 30 * math.sin(T * 6), hexc("#ffd36b"), 0.55 * fill)
        draw_goat_horn(cr, hx_ + 10, hy_ + 5, gs, ang)
        # endless food: fruit keeps tumbling out of the broken end and piling up beside you
        if fill > 0:
            mx, my = hx_ + 10, hy_ + 5
            rate = 8.0
            n = int((T - word_t("h2", 10)) * rate)
            rng = np.random.default_rng(31)
            pile = []
            for i in range(min(n + 1, 60)):
                c, r = FOODS[i % len(FOODS)]
                r *= 1.05
                born = word_t("h2", 10) + i / rate
                q = T - born
                if q < 0:
                    continue
                vx, vy = -160 - 140 * rng.random(), -260 - 120 * rng.random()
                land_x = mx - 60 - 220 * rng.random()
                land_y = 975 + 25 * rng.random() - 9 * (i // 7)
                fly_t = 0.7
                if q < fly_t:
                    u = q / fly_t
                    x = mx + (land_x - mx) * u
                    y = my + vy * u + (land_y - my - vy) * u * u
                    _fruit(cr, x, y, r, c, spin=q * 8)
                else:
                    pile.append((land_y, land_x, r, c))
            for (y, x, r, c) in sorted(pile):
                _fruit(cr, x, y, r, c)
        # the snap itself: a burst and horn chips at the goat's head
        if since < 0.5:
            u = since / 0.5
            hud_burst(cr, hbx - 10, hby - 40, u)
    cr.restore()
    if 0 <= since < 0.12:
        flash(cr, 0.55 * (1 - since / 0.12))


def hud_burst(cr, x, y, u):
    """A comic impact star with flying chips (u: 0..1 over the burst)."""
    k = back_out(clamp(u / 0.3)) * (1 - clamp((u - 0.6) / 0.4))
    pts = []
    for i in range(16):
        a = i / 16 * 2 * math.pi
        r = (70 if i % 2 else 30) * k
        pts.append((x + math.cos(a) * r, y + math.sin(a) * r))
    if k > 0.02:
        _poly(cr, pts)
        _fs(cr, hexc("#fff3b0"), 4)
    rng = np.random.default_rng(3)
    for i in range(7):
        a = -math.pi * (0.1 + 0.8 * rng.random())
        d = 40 + 140 * u
        cx_, cy_ = x + math.cos(a) * d, y + math.sin(a) * d + 200 * u * u
        _poly(cr, [(cx_ - 7, cy_), (cx_, cy_ - 9), (cx_ + 8, cy_ + 2), (cx_ - 1, cy_ + 8)])
        _fs(cr, (*hexc("#d9b77c")[:3], 1 - u), 3)


def shot_life(cr, t, T):             # h3: climb with her, sleep against her, fight her horns
    third = [word_t("h3", 0), word_t("h3", 4), word_t("h3", 7)]
    i = 0 if T < third[1] - 0.1 else (1 if T < third[2] - 0.1 else 2)
    tt = T - third[i]
    if i == 0:                                       # climbing the cliff together, ledge by ledge
        climb(cr, T - (V("h3") - 0.3), T)
    elif i == 1:                                     # asleep against her, under the stars
        bg(cr, "cave", set_cave, T)
        cr.set_source_rgba(0.05, 0.05, 0.2, 0.55)
        cr.paint()
        cr.save()
        cam(cr, 1.3, 960, 720)
        draw_goat(cr, 1060, 900, 1.0, expr="sleep", broken_horn=True)
        Chibi(CAST["zeus_child"]).draw(cr, Pose(x=800, y=905, s=1.0, expr="happy", blink=1.0, head_tilt=14,
                                                arm_l=(20, 10), arm_r=(20, 10), legs=20))
        for k in range(3):
            q = (T * 0.6 + k / 3) % 1
            hud.pixel_text(cr, "Z", 760 + 40 * q + k * 10, 640 - 120 * q, 5 + k, hud.WHITE, alpha=1 - q)
        cr.restore()
    else:                                            # horn wrestling
        bg(cr, "meadow", set_meadow, T)
        cr.save()
        cam(cr, 1.2, 1000, 640)
        push = math.sin(T * 5) * 22
        draw_goat(cr, 820 + push, 900, 1.0, expr="neutral", broken_horn=True)
        Chibi(CAST["zeus_child"].but(torso_h=104, leg_l=70, arm_l=80)).draw(
            cr, Pose(x=1110 + push, y=900, s=1.25, expr="determined", flip=True, lean=-18, legs=22,
                     arm_l=(100, -10), arm_r=(110, -20), stride=0.5))
        cr.restore()
        hud.score_pop(cr, tt - 0.6, "+1 STR", 1300, 380, col=hud.GREEN, px=7)


LEDGES = [(380, 960), (620, 840), (820, 720), (1040, 610), (1240, 500), (1460, 400), (1660, 310)]
HOP = 0.36                                           # seconds per hop


def set_cliff(cr):
    E.sky(cr, [(0, "#3f9ae8"), (0.6, "#b8e0ff"), (1, "#f0f8ff")])
    glow(cr, 300, 160, 400, hexc("#fff6d8"), 0.6)
    E.range_(cr, 760, 320, 13, hexc("#9ab0d0"), hexc("#c8d8ee"), peaks=3, snow="#ffffff")
    E.haze(cr, 460, 800, "#f0f8ff", 0.5)
    E.range_(cr, 900, 220, 14, hexc("#8aa07a"), hexc("#a8b898"), peaks=5)
    E.haze(cr, 700, 950, "#f0f8ff", 0.4)
    _smooth(cr, [(-50, 900), (400, 700), (800, 520), (1200, 380), (1600, 260), (1900, 200), (W + 50, 200),
                 (W + 50, H + 50), (-50, H + 50)], k=0.3)
    _fs(cr, _vg(200, H, hexc("#9a8a7a"), hexc("#4a3e34")), 7)
    rng = np.random.default_rng(11)
    _src(cr, INK, 0.25)
    cr.set_line_width(4)
    for _ in range(26):
        x, y = rng.random() * W, 400 + rng.random() * 700
        cr.move_to(x, y)
        cr.line_to(x + 40 + rng.random() * 60, y + 20 - rng.random() * 40)
    cr.stroke()
    for (x, y) in LEDGES:
        _smooth(cr, [(x - 120, y), (x + 120, y), (x + 100, y + 40), (x - 110, y + 46)], k=0.25)
        _fs(cr, _vg(y, y + 46, hexc("#b8a894"), hexc("#7a6a58")), 6)
        cr.rectangle(x - 110, y - 6, 220, 10)
        _src(cr, hexc("#7fbf5a"))
        cr.fill()
        E.grass(cr, y - 4, y + 2, 8, "#5f9f3f", seed=int(x), h=18, x0=x - 100, x1=x + 100)
    rng = np.random.default_rng(15)
    for _ in range(12):
        E.rock(cr, rng.uniform(500, W), rng.uniform(600, 1050), rng.uniform(20, 40), "#8a7a68", int(rng.random() * 99))


def _hop(k, u):
    """Position between ledge k and k+1 at u (0..1): crouch, parabolic jump, land."""
    a, b = LEDGES[min(k, len(LEDGES) - 1)], LEDGES[min(k + 1, len(LEDGES) - 1)]
    if u < 0.25:                                     # crouch
        return a[0], a[1], 1 - 0.18 * math.sin(u / 0.25 * math.pi / 2), 0.0
    v = (u - 0.25) / 0.75
    x = a[0] + (b[0] - a[0]) * v
    y = a[1] + (b[1] - a[1]) * v - 150 * math.sin(v * math.pi)
    stretch = 1 + 0.12 * math.sin(v * math.pi) if v < 0.85 else 1 - 0.15 * math.sin((v - 0.85) / 0.15 * math.pi)
    return x, y, stretch, v


def climb(cr, t, T):
    cr.set_source_surface(cached("cliff", set_cliff), 0, 0)
    cr.paint()
    E.drifting_clouds(cr, T, [(200, 180, 180, 46, 14), (1100, 120, 240, 56, 9)])
    E.birds(cr, T, n=4, y=200, seed=6, scale=0.9)
    gk, gu = divmod(t / HOP, 1)                      # goat hop index and phase
    zk, zu = divmod(max(0.0, t - HOP * 0.8) / HOP, 1)  # Zeus follows one beat behind
    gx, gy, gst, gv = _hop(int(gk) + 1, gu)
    zx, zy, zst, zv = _hop(int(zk), zu)
    cr.save()
    cam(cr, 1.25, (gx + zx) / 2 + 60, (gy + zy) / 2 - 180)
    for k in range(4):                               # pebbles kicked loose on landing
        q = gu * 1.0
        if int(gk) > 0 and q < 0.6:
            lx, ly = LEDGES[min(int(gk) + 1, len(LEDGES) - 1)]
            cr.arc(lx - 40 + k * 25, ly + 20 + 300 * q * q + k * 6, 6 + k % 2 * 3, 0, 2 * math.pi)
            _fs(cr, hexc("#8a7a68"), 3)

    def squashed(x, y, st, fn):
        cr.save()
        cr.translate(x, y)
        cr.scale(1 / math.sqrt(st), st)
        cr.translate(-x, -y)
        fn()
        cr.restore()
    squashed(gx, gy, gst, lambda: draw_goat(cr, gx, gy, 0.7, expr="happy", broken_horn=True))
    arms = (160, -20) if 0 < zv < 0.9 else (40, 40)
    squashed(zx, zy, zst, lambda: Chibi(CAST["zeus_child"]).draw(
        cr, Pose(x=zx, y=zy, s=0.85, expr="grin", arm_l=(160, -20), arm_r=arms, lean=10, legs=12 + 14 * (zv > 0),
                 stride=0.8 if 0 < zv < 0.9 else 0)))
    cr.restore()


def shot_father(cr, t, T):           # h4: the closest thing to a father
    bg(cr, "dusk", set_dusk_mouth, T)
    cr.save()
    cam(cr, 1.15 + 0.1 * ease_io(t / 4), 1100, 640)
    draw_goat(cr, 1240, 900, 1.0, expr="kind", broken_horn=True)
    Chibi(CAST["zeus_child"].but(torso_h=104, leg_l=70, arm_l=80)).draw(
        cr, Pose(x=1000, y=905, s=1.2, expr="happy", head_tilt=10, arm_l=(20, 10), arm_r=(90, -40), turn=0.3))
    cr.restore()


def _leaf_mound(cr, x0, x1, y, seed=4):
    _smooth(cr, [(x0, y + 90), (x0 + 80, y - 50), (x0 + 380, y - 75), (x1 - 330, y - 70), (x1 - 80, y - 45),
                 (x1, y + 90)], k=0.4)
    _fs(cr, _vg(y - 75, y + 90, hexc("#c8742f"), hexc("#7a3f1a")), 4)
    rng = np.random.default_rng(seed)
    for k in range(40):
        x, yy = x0 + 100 + rng.random() * (x1 - x0 - 200), y - 60 + rng.random() * 110
        _ell(cr, x, yy, 16, 8, rng.random() * 3)
        _fs(cr, hexc(["#e76f2a", "#d9a33a", "#b5452a"][k % 3]), 3)


def _desaturate(cr, a):
    if a <= 0:
        return
    cr.set_source_rgba(0.25, 0.2, 0.3, a)
    cr.set_operator(cairo.OPERATOR_SATURATE)
    cr.paint()
    cr.set_operator(cairo.OPERATOR_OVER)


YOUNG = CAST["zeus_young"].but(extras=("bare_arms",))


def shot_autumn(cr, t, T):           # i1: one morning, Amalthea doesn't wake up -- and she really is gone
    bg(cr, "autumn", set_autumn, T)
    since = T - DIES
    gone = clamp(since / 1.2)
    cr.save()
    cam(cr, 1.15 + 0.25 * ease_io(clamp(t / 6.0)), 1080, 760)
    # her head sinks as the last breath goes out of her
    dip = 8 + 42 * ease_io(clamp((since + 0.2) / 0.9))
    draw_goat(cr, 1000, 1010, 1.0, expr="sleep" if since < 0 else "dead", broken_horn=True, head_dip=dip)
    # you kneel beside her and nudge her, softly at first, then harder
    nudge = 0.0 if since > 0 else math.sin(T * 7) * (4 + 6 * clamp((T - V("i1")) / 3))
    if since < -2.2:
        expr = "happy"
    elif since < 0:
        expr = "worried"
    elif since < 0.5:
        expr = "shocked"
    else:
        expr = "cry"
    soul = clamp((T - SOUL) / 2.2)
    look = (-0.6, 0.6) if soul <= 0 else (-0.3, -0.9)
    hug = ease_out(clamp((since - 0.5) / 0.6))
    Chibi(YOUNG).draw(cr, Pose(x=1400 - 90 * hug, y=1010, s=1.15, flip=True, expr=expr, look=look,
                               arm_l=(15 + 10 * hug, 15), arm_r=(80 + 40 * hug, -30 + 20 * hug),
                               head_tilt=8 + 10 * gone, lean=10 + nudge + 14 * hug))
    _leaf_mound(cr, 520, 1660, 1010)
    # her spirit: a pale, starry Amalthea that rises out of her and drifts up into the sky
    if 0 < soul < 1:
        cr.save()
        cr.push_group()
        draw_goat(cr, 1000, 1010 - 520 * ease_in(soul), 1.0, expr="kind", broken_horn=True, star=True)
        cr.pop_group_to_source()
        cr.paint_with_alpha(0.55 * math.sin(math.pi * soul) ** 0.6)
        cr.restore()
        glow(cr, 1020, 820 - 520 * ease_in(soul), 260, hexc("#cfe8ff"), 0.4 * math.sin(math.pi * soul))
    cr.restore()
    leaves(cr, T)
    _desaturate(cr, 0.45 * gone)
    if gone > 0:
        vignette(cr, hexc("#000000"), 0.6 * gone)


def _hole(cr, x, y, w, depth):
    _ell(cr, x, y, w, 34 + 12 * depth)
    _fs(cr, hexc("#3a2414"), 4)
    _ell(cr, x, y + 8, w * 0.85, (26 + 10 * depth))
    _src(cr, hexc("#1a0e08"), 0.8)
    cr.fill()


def _dirt_pile(cr, x, y, h):
    _smooth(cr, [(x - 40 - 140 * h, y + 30), (x - 60 * h, y - 30 - 90 * h), (x + 60 * h, y - 34 - 90 * h),
                 (x + 40 + 140 * h, y + 30)], k=0.45)
    _fs(cr, _vg(y - 120 * h, y + 30, hexc("#7a4a26"), hexc("#3a2414")), 4)
    rng = np.random.default_rng(8)
    for k in range(int(10 * h)):
        _ell(cr, x + (rng.random() - 0.5) * 220 * h, y - rng.random() * 70 * h, 9, 6)
        _fs(cr, hexc("#5a3418"), 2.5)


def _stick(cr, x, y, ang, sp, back=False):
    """A rough wooden digging stick, gripped in the middle."""
    if not back:
        return
    cr.save()
    cr.translate(x, y)
    cr.rotate(ang + 1.3)
    cr.move_to(-120, 0)
    cr.line_to(110, 0)
    _src(cr, INK)
    cr.set_line_width(20)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.stroke()
    cr.move_to(-120, 0)
    cr.line_to(110, 0)
    _src(cr, hexc("#8a5a32"))
    cr.set_line_width(11)
    cr.stroke()
    cr.restore()


def shot_dig(cr, t, T):              # (pause) you dig her grave with your own hands, in the rain
    bg(cr, "autumn", set_autumn, T)
    cr.set_source_rgba(0.12, 0.1, 0.22, 0.55)
    cr.paint()
    cr.save()
    cam(cr, 1.25, 960, 700)
    dig = clamp(t / 2.0)
    _dirt_pile(cr, 640, 1000, 0.35 + 0.65 * dig)
    _hole(cr, 960, 1010, 230, dig)
    # you kneel at the hole; arms rake the earth out, one after the other
    ph = t * 5.0
    stab = 0.5 + 0.5 * math.sin(ph)                         # raise the digging stick, drive it down
    Chibi(YOUNG).draw(cr, Pose(x=1150, y=985, s=1.2, flip=True, expr="cry", look=(-0.4, 0.8),
                               lean=18 + 10 * (1 - stab), head_tilt=12, arm_l=(15, 20), legs=34,
                               arm_r=(55 + 70 * stab, -20 - 30 * stab), hold_r=_stick))
    # clods of earth thrown onto the pile
    for k in range(6):
        q = (t * 1.6 + k / 6) % 1
        x = 980 - 340 * q
        y = 990 - 220 * math.sin(math.pi * q)
        _ell(cr, x, y, 10, 8, q * 6)
        _fs(cr, hexc("#5a3418"), 2.5)
    cr.restore()
    from cinecode import props as P
    P.rain(cr, T, 0, W, 0, H, density=1.2, alpha=0.8)
    _desaturate(cr, 0.45)
    vignette(cr, hexc("#000000"), 0.65)


def _fleece(cr, x, y, s, front=False):
    """Amalthea's white fleece worn as a cape (behind the body) or over the shoulders (front)."""
    cr.save()
    cr.translate(x, y)
    cr.scale(s, s)
    if not front:
        _cloud(cr, 0, 95, 92, 115, n=12, bump=0.2)
        _fs(cr, _vg(-20, 210, hexc("#efe4cf"), hexc("#b8a684")), 5)
    else:
        for sx_ in (-1, 1):
            _cloud(cr, sx_ * 62, 6, 46, 30, n=8, bump=0.3)
            _fs(cr, hexc("#fbf3e4"), 4.5)
    cr.restore()


def _grave(cr, x, y, flower):
    _smooth(cr, [(x - 260, y + 20), (x - 180, y - 60), (x + 160, y - 66), (x + 250, y + 20)], k=0.45)
    _fs(cr, _vg(y - 70, y + 20, hexc("#7a4a26"), hexc("#3a2414")), 5)
    # the stone, with her horn carved in it
    _smooth(cr, [(x - 70, y - 40), (x - 76, y - 190), (x, y - 232), (x + 76, y - 190), (x + 70, y - 40)], k=0.3)
    _fs(cr, _vg(y - 232, y - 40, hexc("#b8b0a8"), hexc("#6e6660")), 5)
    draw_goat_horn(cr, x + 22, y - 110, 0.62, 0.15)
    if flower > 0:
        k = back_out(clamp(flower / 0.4))
        for i in range(5):
            a = i / 5 * 2 * math.pi
            _ell(cr, x - 150 + math.cos(a) * 14 * k, y - 66 + math.sin(a) * 14 * k, 11 * k, 7 * k, a)
            _fs(cr, hexc("#ff8fab"), 3)
        _ell(cr, x - 150, y - 66, 7 * k, 7 * k)
        _fs(cr, hexc("#ffd166"), 3)


def shot_skin(cr, t, T):             # i2: you keep her skin; the first thing you ever lose. Then: her star.
    up = ease_io(clamp((T - STAR) / 1.4))
    # the grave at dusk (the whole view slides down as the camera tilts up to the sky)
    cr.set_source_rgb(*hexc("#3a2050")[:3])
    cr.paint()
    cr.save()
    cr.translate(0, 750 * up)
    bg(cr, "autumn", set_autumn, T)
    cr.set_source_rgba(0.12, 0.08, 0.22, 0.5)
    cr.paint()
    cam(cr, 1.2 + 0.1 * ease_io(clamp(t / 3)), 960, 700)
    _grave(cr, 820, 1010, T - FLOWER)
    zx, zy, zs = 1180, 1010, 1.25
    sp = Chibi(CAST["zeus_young"])
    head = Chibi(CAST["zeus_young"]).draw(cairo.Context(cairo.ImageSurface(cairo.FORMAT_A8, 4, 4)),
                                          Pose(x=zx, y=zy, s=zs))["head"]
    sh_y = head[1] + CAST["zeus_young"].head_r * 0.78 * zs
    _fleece(cr, zx, sh_y, zs)
    reach = ease_io(clamp((T - (FLOWER - 0.5)) / 0.5)) * (1 - ease_io(clamp((T - FLOWER - 0.5) / 0.5)))
    expr = "sad" if T < word_t("i2", 5) else "cry"
    sp.draw(cr, Pose(x=zx, y=zy, s=zs, expr=expr, arm_l=(40 + 60 * reach, 40 - 50 * reach), arm_r=(20, 10),
                     look=(-0.5, 0.5) if up < 0.2 else (0, -0.9), head_tilt=-8, lean=-8 * reach))
    _fleece(cr, zx, sh_y, zs, front=True)
    cr.restore()
    leaves(cr, T, n=14, a=0.7 * (1 - up))
    # the night sky she rose into: a new, bright star with a goat drawn between its neighbours
    if up > 0:
        cr.save()
        cr.translate(0, -H * (1 - up))
        cr.push_group()
        _fs_sky = _vg(0, H, hexc("#0a0c2a"), hexc("#3a2050"))
        cr.rectangle(0, 0, W, H)
        cr.set_source(_fs_sky)
        cr.fill()
        rng = np.random.default_rng(5)
        for k in range(160):
            _ell(cr, rng.random() * W, rng.random() * H, 1.6, 1.6)
            _src(cr, (1, 1, 1, 0.3 + 0.5 * rng.random()))
            cr.fill()
        E.twinkle(cr, T, n=26, box=(0, 0, W, H))
        pts = [(760, 420), (880, 360), (1010, 380), (1120, 330), (1180, 420), (1080, 520), (900, 520), (1220, 280)]
        draw = clamp((T - STAR - 0.9) / 1.0)
        seg = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 0), (3, 7)]
        for i, (a, b) in enumerate(seg):
            u = clamp(draw * len(seg) - i)
            if u <= 0:
                continue
            (x0, y0), (x1, y1) = pts[a], pts[b]
            cr.move_to(x0, y0)
            cr.line_to(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u)
            _src(cr, (0.75, 0.85, 1, 0.55))
            cr.set_line_width(3)
            cr.stroke()
        for (x, y) in pts:
            _sparkle(cr, x, y, 9, (0.9, 0.95, 1, 0.9))
        cap = pts[3]
        pulse = 1 + 0.15 * math.sin(T * 4)
        glow(cr, cap[0], cap[1], 140 * pulse, hexc("#cfe8ff"), 0.7)
        _sparkle(cr, cap[0], cap[1], 30 * pulse, (1, 1, 0.95, 1))
        cr.pop_group_to_source()
        mask = cairo.LinearGradient(0, 0, 0, H)                 # the sky melts into the dusk below
        mask.add_color_stop_rgba(0.0, 0, 0, 0, 1)
        mask.add_color_stop_rgba(0.62, 0, 0, 0, 1)
        mask.add_color_stop_rgba(1.0, 0, 0, 0, 0)
        cr.mask(mask)
        cr.restore()
    _desaturate(cr, 0.35 * (1 - up))
    vignette(cr, hexc("#000000"), 0.55)


def shot_truth(cr, t, T):            # j1: your mother tells you the truth
    bg(cr, "dusk", set_dusk_mouth, T)
    cr.save()
    cam(cr, 1.1, 900, 600)
    Chibi(CAST["rhea"]).draw(cr, Pose(x=640, y=930, s=1.35, expr="sad", arm_l=(40, 60), arm_r=(80, -30),
                                      look=(0.7, 0), turn=0.25))
    shocked = T > word_t("j1", 6)
    Chibi(CAST["zeus_young"]).draw(cr, Pose(x=1060, y=930, s=1.4, expr="shocked" if shocked else "neutral",
                                            arm_l=(15, 10), arm_r=(15, 10), look=(-0.7, 0), turn=-0.25))
    cr.restore()


def shot_plan(cr, t, T):             # j2: how do you get five gods out of a Titan's stomach?
    bg(cr, "dusk", set_dusk_mouth, T)
    cr.set_source_rgba(0, 0, 0, 0.3)
    cr.paint()
    cr.save()
    cam(cr, 1.1 + 0.2 * ease_io(t / 3.5), 960, 580)
    Chibi(CAST["zeus_young"]).draw(cr, Pose(x=960, y=960, s=1.45, expr="determined", arm_l=(15, 10),
                                            arm_r=(120, -120), look=(0.2, -0.4)))
    cr.restore()
    dark = clamp((T - V("j2", 1) - 0.6) / 1.2)
    if dark > 0:
        cr.set_source_rgba(0, 0, 0, dark)
        cr.paint()


SHOT_FN = {"card": shot_card, "crete": shot_crete, "nursery": shot_nursery, "goat": shot_goat, "cry": shot_cry,
           "kouretes": shot_kouretes, "louder": shot_louder, "grow": shot_grow, "horn": shot_horn,
           "life": shot_life, "father": shot_father, "autumn": shot_autumn, "dig": shot_dig, "skin": shot_skin,
           "truth": shot_truth, "plan": shot_plan}


# ====================================================================== HUD
def _goat_portrait(cr, x, y, size):
    draw_goat(cr, x - size * 0.45, y + size * 0.75, size / 330, expr="happy")


def _skin_icon(cr, x, y, size):
    cr.save()
    cr.translate(x, y)
    k = size / 120
    cr.scale(k, k)
    pts = []
    for i in range(18):
        a = i / 18 * 2 * math.pi
        r = 52 if i % 2 else 44
        pts.append((math.cos(a) * r, math.sin(a) * r * 0.85))
    _smooth(cr, pts, k=0.3)
    _fs(cr, hexc("#efe2c4"), 5)
    _ell(cr, 0, 0, 30, 26)
    _fs(cr, _vg(-26, 26, hexc("#fff4dc"), hexc("#d9c7a0")), 4)
    _ell(cr, 0, 0, 11, 11)
    _fs(cr, hexc("#ffc93a"), 3.5)
    cr.restore()


def _horn_icon(cr, x, y, size):
    cornucopia(cr, x + size * 0.05, y + size * 0.08, size / 330, 1.0)


def noise_level(T):
    """0..1: the baby's cries vs. the warriors' noise during the Kouretes shots."""
    return clamp(0.35 + 0.15 * math.sin(T * 3) + 0.5 * clamp((T - V("g3")) / 2.0))


def hud_layer(cr, T):
    hud.level_card(cr, T, 2, "THE CAVE THAT COULDN'T CRY", total=9, dur=CARD)
    hud.stage_tag(cr, T - (V("f1") + 0.4), "CRETE • MOUNT IDA", dur=3.4)
    hud.player_card(cr, T - (BLEAT - 0.2), "AMALTHEA", "THE GOAT • NANNY", portrait=_goat_portrait, dur=3.4,
                    player="NPC", accent=hud.GREEN, hearts=(3, 3))
    hud.score_pop(cr, T - (V("f3") + 0.2), "♥ REMEMBER HER", 1100, 380, col=hud.MAGENTA, px=7)
    # the noise meter: crying (red) vs. the Kouretes' racket (gold)
    if V("g1") + 0.4 <= T < V("h1") - 0.3:
        cry = clamp(0.3 + 0.5 * clamp((T - V("g1") - 0.4) / 1.5) + 0.15 * math.sin(T * 5))
        hud.stat_bar(cr, 5, "CRY", cry, cry, x=W - 640, y=90, w=420, col=hud.RED, segs=16)
        if T >= V("g2"):
            loud = clamp(cry + 0.15 + 0.1 * clamp((T - V("g3")) / 2))
            hud.stat_bar(cr, 5, "NOISE", loud, loud, x=W - 680, y=150, w=420, col=hud.GOLD, segs=16)
    hud.stage_tag(cr, T - (V("g2") + 0.3), "THE KOURETES", dur=3.2, tag="ALLIES", accent=hud.GOLD)
    # AGE counter spins during the growth montage
    if V("h1") - 0.2 <= T < V("h2") - 0.3:
        age = min(12, int(1 + 11 * clamp((T - SHOTS[7][1]) / GROW_D)))
        hud.panel(cr, W - 330, 70, 260, 120, border=hud.CYAN, step=6)
        hud.pixel_text(cr, "AGE", W - 310, 92, 5, hud.WHITE)
        hud.pixel_text(cr, str(age), W - 100, 92, 10, (hud.GOLD, hud.ORANGE), align="right")
    hud.item_get(cr, T - (word_t("h2", 10) + 0.3), "HORN OF PLENTY", icon=_horn_icon, x=640, y=330, dur=2.6)
    hud.score_pop(cr, T - (V("h4") + 0.4), "♥", 1120, 560, col=hud.MAGENTA, px=12)
    # Amalthea's hearts drain and stop
    if V("i1") <= T < V("i2"):
        n = 3 if T < DIES - 0.6 else (1 if T < DIES else 0)
        hud.player_card(cr, 5, "AMALTHEA", "THE GOAT • NANNY", portrait=_goat_portrait, player="NPC",
                        accent=hud.GREEN, hearts=(n, 3))
    hud.item_get(cr, T - (word_t("i2", 3) + 0.2), "AMALTHEA'S SKIN", icon=_skin_icon, x=1450, y=360, dur=3.0,
                 label="KEEPSAKE", accent=hud.WHITE)
    # the five, still alive inside him
    t5 = word_t("j1", 7)
    if t5 <= T < V("j2", 1) + 0.8:
        a = clamp((T - t5) / 0.4)
        cr.save()
        cr.push_group()
        x0 = W / 2 - 5 * 120 / 2
        hud.panel(cr, x0 - 30, 110, 5 * 120 + 60, 230, border=hud.RED, step=6)
        hud.pixel_text(cr, "INSIDE KRONOS", W / 2, 128, 5, hud.WHITE, align="center")
        for i in range(5):
            cx_ = x0 + i * 120 + 60
            draw_baby(cr, cx_, 300, 0.42, expr="sad", spark=False, hair=hexc(BABY_HAIR[i]))
            alive = T > word_t("j1", 12) + i * 0.1
            hud.heart(cr, cx_ - 14, 312, 4, full=alive)
        cr.pop_group_to_source()
        cr.paint_with_alpha(a)
        cr.restore()
    if T > V("j2") + 0.8 and T < END - 0.8:
        pulse = 1 + 0.08 * math.sin(T * 5)
        cr.save()
        cr.translate(W - 140, 520)
        cr.scale(pulse, pulse)
        hud.panel(cr, -50, -50, 100, 100, border=hud.MAGENTA, step=6)
        hud.pixel_text(cr, "?", 0, -32, 9, hud.GOLD, align="center")
        cr.restore()


# ====================================================================== frame + audio
def shot_at(T):
    cur = SHOTS[0]
    for sh in SHOTS:
        if T >= sh[1]:
            cur = sh
    return cur


def frame(cr, T):
    set_clock(T)
    name, t0 = shot_at(T)
    cr.set_source_rgb(0, 0, 0)
    cr.paint()
    SHOT_FN[name](cr, T - t0, T)
    if name in SHOT_KIND:
        ambience_front(cr, SHOT_KIND[name], T)
    for nm, ts in SHOTS[2:]:
        if 0 <= T - ts < 0.12:
            flash(cr, 0.2 * (1 - (T - ts) / 0.12))
    hud_layer(cr, T)
    if VOICE is None:
        K.subtitle(cr, T, N)


def build_audio():
    m = K.Mix(END)
    from episodes.zeus import amb as AMB                    # the scene's room: stereo ambience beds
    for c in AMB.cues(__name__.rsplit(".", 1)[-1], globals().get("T0") or dict(SHOTS), END):
        m.amb(*c)
    from episodes.zeus import foley                        # scene-change whooshes and the extra events
    for clip, t, pk, mx, rate in foley.cues(__name__.rsplit(".", 1)[-1], globals().get("T0") or dict(SHOTS), END):
        m.lib(clip, t, pk, mx, rate)
    m.lib("whoosh_cinematic", V("f1") - 0.3, -26)
    m.bed("cave_drips", SHOTS[2][1], SHOTS[4][1] + 1.0, -30)
    m.bed("bees_buzzing", word_t("f2", 3) - 0.2, word_t("f2", 3) + 4.0, -7, fade=0.6)   # quiet file: peak -7 ~ -35 dB RMS
    m.lib("goat_bleat", GOAT_SEEN, -20)
    m.retro("sfx_sounds_pause1_in", BLEAT - 0.1, -27)
    m.lib("goat_bleat", V("f3") + 0.5, -26, rate=1.05)
    m.lib("baby_cry", V("g1") + 0.4, -22, 2.6)
    m.lib("baby_cry", V("g3") + 0.2, -24, 2.0)
    m.lib("cinematic_boom", word_t("g1", 8) - 0.3, -18)
    # the Kouretes: drums underneath, a shield clang on every strike (they speed up on g3)
    m.bed("war_drum_loop", V("g2") - 0.2, V("h1") + 0.3, -29, fade=0.6)
    rng = np.random.default_rng(2)
    for T in strikes(SHOTS[5][1], SHOTS[7][1]):
        m.lib("shield_hit", T, -35 + rng.uniform(-3, 0), rate=rng.uniform(0.9, 1.12))
    for k in range(3):                       # the same power-up sound on every growth pop
        m.retro("sfx_sounds_powerup3", SHOTS[7][1] + k * GROW_D / 3, -26)
    for k in range(3):                                                  # creak... creak... CRACK
        m.lib("rock_break_small", SNAP - 0.75 + k * 0.25, -34 + 2 * k, rate=1.8)
    m.lib("rock_break_small", SNAP, -18, rate=1.2)
    m.lib("heavy_impact", SNAP + 0.42, -26)                             # you land on your bottom
    m.lib("goat_bleat", SNAP + 0.15, -22, rate=1.1)
    m.retro("sfx_coin_double1", word_t("h2", 10) + 0.25, -25)
    m.lib("goat_bleat", word_t("h3", 0) + 0.3, -27, rate=0.95)
    m.lib("goat_bleat", word_t("h3", 7) + 0.4, -24, rate=0.9)
    m.bed("wind_grass", V("i1") - 0.3, V("j1") - 0.2, -28, fade=1.0)
    m.lib("heartbeat", V("i1") + 0.2, -22, DIES - V("i1") + 0.4)      # ...and then it stops
    m.lib("magic_spell", SOUL - 0.2, -30, rate=0.8)                     # her spirit rises
    for k in range(int((V("i2") - DIG) / 0.4)):                         # the stick biting into wet earth
        m.lib("rock_break_small", DIG + 0.15 + k * 0.4, -31 - 2 * (k % 2), rate=0.55)
    m.lib("magic_spell", STAR + 0.8, -27, rate=1.1)                     # her star lights up
    m.retro("sfx_sounds_pause1_in", word_t("i2", 3) + 0.1, -29)
    m.lib("cinematic_boom", word_t("j1", 7) - 0.1, -22)
    m.retro("sfx_sounds_pause1_out", V("j2") + 0.8, -27)
    return m.render(MAGIC, music_offset=12, narr=N, voice=VOICE, end=END,
                    dips=[(DIES - 0.3, V("i2", 1) + 0.5, -6), (STAR, V("j1") - 0.2, 3)])


if __name__ == "__main__":
    args = sys.argv[1:]
    fr = None
    if "--frames" in args:
        i = args.index("--frames")
        fr = [float(x) for x in args[i + 1].split(",")]
        args = args[:i] + args[i + 2:]
    print(K.render(args[0] if args else "output/zeus/level2/level2.mp4", frame, END, build_audio, fr,
                   prefix="l2", voiced=VOICE is not None))
