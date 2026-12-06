"""LEVEL 2 of "Your Life as Zeus": THE CAVE THAT COULDN'T CRY (Crete, the nymphs, the bees, Amalthea, the Kouretes).

    python -m episodes.zeus.level2 [out.mp4] [--frames 5,12.5]   (--frames = stills only, for checks)

Draft timings are estimated until the Charon take for this level exists (then fill MEASURED + VOICE).
"""
import math
import sys

import cairo
import numpy as np

from cinecode import hud, levelkit as K
from cinecode.chibi import (Chibi, Pose, INK, draw_baby, draw_goat, glow, _fs, _smooth, _ell, _limb, _cloud, _src,
                            _sparkle, meander)
from cinecode.core import W, H, hexc, shade, mix, clamp, ease_out, ease_io, ease_in, back_out, shake
from episodes.zeus.cast import CAST
from episodes.zeus.hook import cam, cached, flash, vignette, _vg, _grad, MUSIC, BABY_HAIR
from episodes.zeus.hud_preview import chibi_portrait

VOICE = None
MEASURED = None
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
CARD = 3.2                                   # LEVEL 2 card at the start
N = K.Narration(LINES, lead=CARD + 0.5, measured=MEASURED,
                pause_after={"f3": 0.5, "g1": 0.4, "h1": 0.9, "h4": 0.8, "i1": 1.2, "i2": 0.9})
V, word_t = N.V, N.word_t
END = N.end() + 2.4

SHOT_LINES = [("crete", "f1"), ("nursery", "f2"), ("goat", "f3"), ("cry", "g1"), ("kouretes", "g2"),
              ("louder", "g3"), ("grow", "h1"), ("horn", "h2"), ("life", "h3"), ("father", "h4"),
              ("autumn", "i1"), ("skin", "i2"), ("truth", "j1"), ("plan", "j2")]
SHOTS = [("card", 0.0)] + [(nm, V(k) - 0.3) for nm, k in SHOT_LINES]

BLEAT = word_t("f2", 13) + 0.1               # "...a goat named Amalthea"
GOAT_IN = BLEAT - 0.8                        # she starts walking in from the right
GOAT_SEEN = GOAT_IN + 0.3                    # her head is on screen: bleat here
SNAP = word_t("h2", 2) + 0.15
GROW_D = V("h1", 1) - V("h1") + 1.6          # the growth montage (baby -> child -> boy), 1 s slower than before                # "You snap one..."
DIES = word_t("i1", 9)                       # "...doesn't wake up."


# ====================================================================== sets
def set_crete(cr):
    _grad(cr, "#2a1d5c", "#ff9a6a", 0, H * 0.62)
    cr.paint()
    glow(cr, 1450, 560, 380, hexc("#ffd36b"), 0.7)
    cr.arc(1450, 600, 90, 0, 2 * math.pi)
    _src(cr, hexc("#ffe7a8"))
    cr.fill()
    cr.rectangle(0, H * 0.6, W, H)
    cr.set_source(_vg(H * 0.6, H, hexc("#2f6f9a"), hexc("#0f2a4a")))
    cr.fill()
    for k in range(9):
        y = H * 0.62 + k * 38
        cr.move_to(1300 - k * 30, y)
        cr.line_to(1600 + k * 30, y)
        _src(cr, hexc("#ffd36b"), 0.35 - k * 0.03)
        cr.set_line_width(5)
        cr.stroke()
    # the island + Mount Ida
    _smooth(cr, [(80, 760), (300, 560), (520, 380), (640, 300), (780, 360), (1000, 520), (1200, 700), (1260, 780)],
            close=True, k=0.35)
    _fs(cr, _vg(300, 780, hexc("#5f8f4a"), hexc("#2a4a2a")), 7)
    _smooth(cr, [(560, 360), (640, 300), (720, 345), (680, 380), (620, 370)], k=0.4)
    _fs(cr, hexc("#f4f6ff"), 5)
    # cave mouth
    cr.move_to(560, 640)
    cr.curve_to(560, 560, 700, 560, 700, 640)
    cr.close_path()
    _fs(cr, hexc("#120a06"), 6)
    glow(cr, 630, 620, 70, hexc("#ffb347"), 0.6)


def set_cave(cr):
    """Inside the cave: warm torchlight, a straw bed, stalactites."""
    _grad(cr, "#4a3020", "#140b06")
    cr.paint()
    for (x, y, rx, ry) in ((120, 300, 300, 520), (1800, 280, 320, 540), (960, -80, 900, 260)):
        _cloud(cr, x, y, rx, ry, n=11, bump=0.16)
        _fs(cr, hexc("#2a1a10"), 6)
    for i, x in enumerate(range(300, 1700, 130)):
        h = 60 + (i * 37) % 90
        _smooth(cr, [(x - 26, 120), (x + 26, 120), (x + 4, 120 + h), (x - 4, 120 + h)], k=0.3)
        _fs(cr, hexc("#3a2616"), 5)
    for x in (380, 1540):
        glow(cr, x, 420, 360, hexc("#ff9a3a"), 0.45)
        _limb(cr, [(x, 470), (x, 560)], 18, hexc("#6b4628"), 5)
        _smooth(cr, [(x - 22, 470), (x, 400), (x + 22, 470)], k=0.4)
        _fs(cr, hexc("#ffb347"), 4)
    cr.rectangle(0, 880, W, 200)
    cr.set_source(_vg(880, H, hexc("#3a2616"), hexc("#140b05")))
    cr.fill()
    cr.rectangle(0, 874, W, 12)
    _src(cr, INK)
    cr.fill()
    # straw bed
    _ell(cr, 960, 900, 260, 60)
    _fs(cr, _vg(840, 960, hexc("#e9c46a"), hexc("#b08a3a")), 6)
    _src(cr, hexc("#8a6a2a"), 0.7)
    cr.set_line_width(3)
    for k in range(26):
        a = k * 0.24
        cr.move_to(960 + math.cos(a) * 200, 900 + math.sin(a) * 40)
        cr.line_to(960 + math.cos(a + 0.3) * 250, 900 + math.sin(a + 0.3) * 52)
    cr.stroke()


def set_cave_mouth(cr):
    """Outside the cave in daylight: the dark arch on the left, a rocky slope, olive trees."""
    _grad(cr, "#4fa3e8", "#cfeaff", 0, 700)
    cr.paint()
    for (x, y, rx, ry) in ((1400, 180, 220, 60), (600, 140, 180, 50)):
        _cloud(cr, x, y, rx, ry, n=10, bump=0.14)
        _fs(cr, hexc("#ffffff"), 5)
    _smooth(cr, [(-50, 900), (-50, 120), (300, 60), (620, 200), (760, 520), (820, 900)], k=0.35)
    _fs(cr, _vg(60, 900, hexc("#9a8a7a"), hexc("#5a4a3e")), 7)
    cr.move_to(140, 880)
    cr.curve_to(140, 480, 560, 480, 560, 880)
    cr.close_path()
    _fs(cr, _vg(480, 880, hexc("#1a1008"), hexc("#000000")), 7)
    for x in (1250, 1700):
        _limb(cr, [(x, 880), (x - 10, 700), (x + 15, 600)], 34, hexc("#6b4628"), 6)
        _cloud(cr, x + 10, 520, 170, 110, n=11, bump=0.2)
        _fs(cr, _vg(420, 620, hexc("#7a9a4a"), hexc("#4a6a2a")), 6)
    cr.rectangle(0, 880, W, 200)
    cr.set_source(_vg(880, H, hexc("#c9a86a"), hexc("#7a5a3a")))
    cr.fill()
    cr.rectangle(0, 874, W, 12)
    _src(cr, INK)
    cr.fill()


def set_meadow(cr):
    _grad(cr, "#5fb0f0", "#e6f4ff", 0, 760)
    cr.paint()
    _smooth(cr, [(-50, 760), (300, 520), (560, 420), (760, 520), (1000, 640), (1300, 480), (1600, 380),
                 (W + 50, 520), (W + 50, H + 50), (-50, H + 50)], k=0.35)
    _fs(cr, _vg(380, 900, hexc("#9aa890"), hexc("#6a7a60")), 7)
    _smooth(cr, [(-50, 880), (600, 820), (1300, 860), (W + 50, 820), (W + 50, H + 50), (-50, H + 50)], k=0.4)
    _fs(cr, _vg(820, H, hexc("#7fbf5a"), hexc("#3f7f3a")), 7)


def set_autumn(cr):
    _grad(cr, "#7a3a5a", "#ffb36a", 0, 820)
    cr.paint()
    glow(cr, 1500, 700, 420, hexc("#ffd36b"), 0.5)
    _smooth(cr, [(-50, 880), (600, 840), (1300, 870), (W + 50, 840), (W + 50, H + 50), (-50, H + 50)], k=0.4)
    _fs(cr, _vg(840, H, hexc("#b0743a"), hexc("#5a3a1a")), 7)
    # bare tree
    _limb(cr, [(360, 880), (380, 600), (330, 380)], 46, hexc("#4a2c18"), 7)
    for (a, b) in (((380, 560), (520, 420)), ((350, 450), (220, 330)), ((340, 400), (430, 300))):
        _limb(cr, [a, b], 20, hexc("#4a2c18"), 6)


def set_dusk_mouth(cr):
    set_cave_mouth(cr)
    cr.set_source_rgba(0.35, 0.12, 0.25, 0.45)
    cr.paint()
    glow(cr, 1500, 400, 600, hexc("#ff8a3a"), 0.35)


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
    cr.set_source_surface(cached("crete", set_crete), 0, 0)
    cr.paint()


def shot_crete(cr, t, T):            # f1: Rhea hides you in a cave on Crete
    cr.set_source_surface(cached("crete", set_crete), 0, 0)
    cr.paint()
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
    cr.set_source_surface(cached("cave", set_cave), 0, 0)
    cr.paint()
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
    cr.set_source_surface(cached("cave", set_cave), 0, 0)
    cr.paint()
    cr.save()
    cam(cr, 1.35, 1000, 700)
    draw_goat(cr, 1220, 900, 1.0, expr="kind")
    draw_baby(cr, 960, 880, 0.75, expr="happy", spark=False, look=(0.6, -0.2))
    glow(cr, 1100, 620, 200, hexc("#ff8fb0"), 0.35 * clamp((T - V("f3")) / 0.6))
    cr.restore()


def shot_cry(cr, t, T):              # g1: babies cry; if Kronos hears, it's over
    cr.set_source_surface(cached("cave", set_cave), 0, 0)
    cr.paint()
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
    cr.set_source_surface(cached("mouth", set_cave_mouth), 0, 0)
    cr.paint()
    cr.save()
    cam(cr, 1.0 + 0.08 * ease_io(t / 5), 960, 560)
    for i, x in enumerate(KOURES_X):
        koures(cr, x, 960, 1.0, T, i)
    cr.restore()


def shot_louder(cr, t, T):           # g3: every time you cry, they get louder (same tempo, more of them)
    cr.set_source_surface(cached("mouth", set_cave_mouth), 0, 0)
    cr.paint()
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
    cr.set_source_surface(cached("meadow", set_meadow), 0, 0)
    cr.paint()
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


def shot_horn(cr, t, T):             # h2: you snap a horn; it fills with endless food
    cr.set_source_surface(cached("meadow", set_meadow), 0, 0)
    cr.paint()
    cr.save()
    cam(cr, 1.15, 980, 640)
    snapped = T >= SNAP
    pull = ease_in(clamp((T - (SNAP - 0.8)) / 0.8))
    draw_goat(cr, 1080, 900, 1.05, expr="happy" if snapped and T > SNAP + 1.2 else ("neutral" if snapped else "kind"),
              broken_horn=snapped)
    Chibi(CAST["zeus_child"]).draw(cr, Pose(x=1390 + 30 * pull + 60 * snapped * clamp((T - SNAP) / 0.3), y=900,
                                            s=1.15, expr="shocked" if snapped else "grin",
                                            arm_l=(140, -20), arm_r=(140, -20), lean=-14 * pull, flip=True))
    if snapped:
        fill = clamp((T - word_t("h2", 10)) / 1.4)
        q = ease_out(clamp((T - SNAP) / 0.5))
        hx, hy = 1250 + 60 * q, 660 + 190 * q - 120 * math.sin(q * math.pi)
        if fill > 0:
            glow(cr, hx, hy, 220, hexc("#ffd36b"), 0.6 * fill)
        cornucopia(cr, hx, hy, 0.7, fill)
        if T < SNAP + 0.25:
            flash(cr, 0.5 * (1 - (T - SNAP) / 0.25))
    cr.restore()


def shot_life(cr, t, T):             # h3: climb with her, sleep against her, fight her horns
    third = [word_t("h3", 0), word_t("h3", 4), word_t("h3", 7)]
    i = 0 if T < third[1] - 0.1 else (1 if T < third[2] - 0.1 else 2)
    tt = T - third[i]
    if i == 0:                                       # climbing the cliff together, ledge by ledge
        climb(cr, T - (V("h3") - 0.3), T)
    elif i == 1:                                     # asleep against her, under the stars
        cr.set_source_surface(cached("cave", set_cave), 0, 0)
        cr.paint()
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
        cr.set_source_surface(cached("meadow", set_meadow), 0, 0)
        cr.paint()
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
    _grad(cr, "#5fb0f0", "#e6f4ff", 0, H)
    cr.paint()
    for (x, y, rx, ry) in ((300, 200, 200, 50), (1500, 120, 240, 60)):
        _cloud(cr, x, y, rx, ry, n=10, bump=0.14)
        _fs(cr, hexc("#ffffff"), 5)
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
    cr.set_source_surface(cached("dusk", set_dusk_mouth), 0, 0)
    cr.paint()
    cr.save()
    cam(cr, 1.15 + 0.1 * ease_io(t / 4), 1100, 640)
    draw_goat(cr, 1240, 900, 1.0, expr="kind", broken_horn=True)
    Chibi(CAST["zeus_child"].but(torso_h=104, leg_l=70, arm_l=80)).draw(
        cr, Pose(x=1000, y=905, s=1.2, expr="happy", head_tilt=10, arm_l=(20, 10), arm_r=(90, -40), turn=0.3))
    cr.restore()


def shot_autumn(cr, t, T):           # i1: one morning, Amalthea doesn't wake up
    cr.set_source_surface(cached("autumn", set_autumn), 0, 0)
    cr.paint()
    gone = clamp((T - DIES) / 1.2)
    cr.save()
    cam(cr, 1.1 + 0.2 * ease_io(t / 5), 1000, 700)
    draw_goat(cr, 1000, 1010, 1.0, expr="sleep", broken_horn=True)
    Chibi(CAST["zeus_young"].but(extras=("bare_arms",))).draw(
        cr, Pose(x=1420, y=1010, s=1.15, flip=True, expr="neutral" if gone < 0.3 else "sad",
                 arm_l=(95, -20), arm_r=(80, -30), head_tilt=8 + 8 * gone, look=(0.6, 0.6), lean=10))
    # a mound of fallen leaves hides their legs (she is lying down, he is kneeling)
    _smooth(cr, [(520, 1100), (600, 960), (900, 935), (1250, 940), (1580, 965), (1660, 1100)], k=0.4)
    _fs(cr, _vg(930, 1100, hexc("#c8742f"), hexc("#7a3f1a")), 4)
    rng = np.random.default_rng(4)
    for k in range(40):
        x, y = 620 + rng.random() * 960, 950 + rng.random() * 110
        _ell(cr, x, y, 16, 8, rng.random() * 3)
        _fs(cr, hexc(["#e76f2a", "#d9a33a", "#b5452a"][k % 3]), 3)
    cr.restore()
    leaves(cr, T)
    # grey the world as she goes
    if gone > 0:
        cr.set_source_rgba(0.25, 0.2, 0.3, 0.45 * gone)
        cr.set_operator(cairo.OPERATOR_SATURATE)
        cr.paint()
        cr.set_operator(cairo.OPERATOR_OVER)
        vignette(cr, hexc("#000000"), 0.6 * gone)


def shot_skin(cr, t, T):             # i2: you keep her skin; the first thing you ever lose
    cr.set_source_surface(cached("autumn", set_autumn), 0, 0)
    cr.paint()
    cr.set_source_rgba(0.1, 0.08, 0.15, 0.5)
    cr.paint()
    cr.save()
    cam(cr, 1.2, 960, 640)
    Chibi(CAST["zeus_young"]).draw(cr, Pose(x=960, y=930, s=1.35, expr="sad", arm_l=(40, 60), arm_r=(20, 10),
                                            look=(-0.4, 0.4), head_tilt=-6))
    cr.restore()
    leaves(cr, T, n=14, a=0.7)


def shot_truth(cr, t, T):            # j1: your mother tells you the truth
    cr.set_source_surface(cached("dusk", set_dusk_mouth), 0, 0)
    cr.paint()
    cr.save()
    cam(cr, 1.1, 900, 600)
    Chibi(CAST["rhea"]).draw(cr, Pose(x=640, y=930, s=1.35, expr="sad", arm_l=(40, 60), arm_r=(80, -30),
                                      look=(0.7, 0), turn=0.25))
    shocked = T > word_t("j1", 6)
    Chibi(CAST["zeus_young"]).draw(cr, Pose(x=1060, y=930, s=1.4, expr="shocked" if shocked else "neutral",
                                            arm_l=(15, 10), arm_r=(15, 10), look=(-0.7, 0), turn=-0.25))
    cr.restore()


def shot_plan(cr, t, T):             # j2: how do you get five gods out of a Titan's stomach?
    cr.set_source_surface(cached("dusk", set_dusk_mouth), 0, 0)
    cr.paint()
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
           "life": shot_life, "father": shot_father, "autumn": shot_autumn, "skin": shot_skin,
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
    name, t0 = shot_at(T)
    cr.set_source_rgb(0, 0, 0)
    cr.paint()
    SHOT_FN[name](cr, T - t0, T)
    for nm, ts in SHOTS[2:]:
        if 0 <= T - ts < 0.12:
            flash(cr, 0.2 * (1 - (T - ts) / 0.12))
    hud_layer(cr, T)
    if VOICE is None:
        K.subtitle(cr, T, N)


def build_audio():
    m = K.Mix(END)
    m.retro("sfx_sounds_fanfare1", 0.15, -20)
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
    m.lib("rock_break_small", SNAP, -20, rate=1.2)
    m.lib("goat_bleat", SNAP + 0.15, -22, rate=1.1)
    m.retro("sfx_coin_double1", word_t("h2", 10) + 0.25, -25)
    m.lib("goat_bleat", word_t("h3", 0) + 0.3, -27, rate=0.95)
    m.lib("goat_bleat", word_t("h3", 7) + 0.4, -24, rate=0.9)
    m.bed("wind_grass", V("i1") - 0.3, V("j1") - 0.2, -28, fade=1.0)
    m.lib("heartbeat", V("i1") + 0.2, -22, DIES - V("i1") - 0.2)
    m.retro("sfx_sounds_pause1_in", word_t("i2", 3) + 0.1, -29)
    m.lib("cinematic_boom", word_t("j1", 7) - 0.1, -22)
    m.retro("sfx_sounds_pause1_out", V("j2") + 0.8, -27)
    return m.render(MUSIC, music_offset=95, narr=N, voice=VOICE, end=END)


if __name__ == "__main__":
    args = sys.argv[1:]
    fr = None
    if "--frames" in args:
        i = args.index("--frames")
        fr = [float(x) for x in args[i + 1].split(",")]
        args = args[:i] + args[i + 2:]
    print(K.render(args[0] if args else "output/zeus/level2/level2_draft.mp4", frame, END, build_audio, fr,
                   prefix="l2", voiced=VOICE is not None))
