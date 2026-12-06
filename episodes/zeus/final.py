"""FINAL LEVEL of "Your Life as Zeus": THE DOOR TO TARTARUS.

    python -m episodes.zeus.final [out.mp4] [--frames 5,12.5]
"""
import math

import cairo
import numpy as np

from cinecode import hud, env as E, audio as A, levelkit as K
from cinecode.chibi import Chibi, Pose, INK, glow, draw_goat, prop_bolt, _fs, _smooth, _ell, _src, _poly, _sparkle, _limb
from cinecode.core import W, H, hexc, mix, clamp, ease_out, ease_io, ease_in, back_out, shake
from cinecode.motion import act, walk, recoil, hop, nod
from episodes.zeus.cast import CAST
from episodes.zeus.hook import cam, cached, flash, _vg, sky_face, stone_bundle, MUSIC
from episodes.zeus.hud_preview import chibi_portrait
from episodes.zeus.levelbase import LevelBase
from episodes.zeus.level4 import ZEUS, set_tartarus, set_gate, chain
from episodes.zeus.level5 import set_hall, throne
from episodes.zeus.level7 import water_drop, sepia
from episodes.zeus.level8 import ACHILLES

LINES = [
    ('k1', 'Ages pass. Your children rule beside you: Athena, Apollo, Artemis, Hermes.'),
    ('k2', 'Not inside you. Beside you.'),
    ('k3', 'So, trust or swallow? You did both.'),
    ('k4', 'You swallowed Metis. You chained Prometheus.'),
    ('k5', 'But you let Thetis go. And the family you freed never left your side.'),
    ('l1', 'Some stories say your father stayed in Tartarus forever.'),
    ('l2', 'But others say you went down there one more time.'),
    ('l3', 'To the deepest prison in the universe. To the man who swallowed you... or tried to.'),
    ('l4', "He's old now. Smaller than you remember."),
    ('l5', 'And you open the door.'),
    ('m1', 'You make him king of the Isles of the Blessed, a paradise at the edge of the world, where heroes rest.'),
    ('n1', 'Your grandfather locked his children in the dark. Your father ate his.'),
    ('n2', 'You did it too, once.'),
    ('n3', "But you're the first one who opened the door."),
    ('o1', "And above Crete, there's a bright star the Romans called Capella. The little goat."),
    ('o2', 'You put her there.'),
    ('o3', "So... did you become your father? The myths don't agree. So you decide."),
]
B = LevelBase("final", LINES, pause_after={"k2": 0.5, "k3": 0.3, "k5": 0.6, "l2": 0.3, "l3": 0.4, "l4": 0.5,
                                           "l5": 0.6, "m1": 0.6, "n2": 0.4, "n3": 0.8, "o2": 0.8}, tail=4.0)
V, w, END = B.V, B.w, B.END
SHOTS = B.shots([("court", "k1"), ("beside", "k2"), ("both", "k3"), ("legend", "l1"), ("descend", "l2"),
                 ("prison", "l3"), ("old", "l4"), ("door", "l5"), ("isles", "m1"), ("three", "n1"),
                 ("capella", "o1"), ("decide", "o3")])
T0 = B.T0
KIDS = [("athena", w("k1", 7)), ("apollo", w("k1", 8)), ("artemis", w("k1", 9)), ("hermes", w("k1", 10))]
INSIDE, BESIDE = V("k2"), w("k2", 3)
SWAL, CHAINED, LETGO, FAMILY = w("k4", 1), w("k4", 4), w("k5", 2), w("k5", 7)
TRIED = w("l3", 13)
OPEN_T = w("l5", 3)
PANELS = [V("n1"), w("n1", 7), V("n2"), V("n3")]
STAR = w("o1", 5)
CAPELLA = w("o1", 10)
PUT = V("o2")


# ====================================================================== sets
def set_court(cr):
    set_hall(cr)
    for k in range(12):
        throne(cr, 140 + k * 149, 880, 0.95, 1.0,
               col=["#2ec4b6", "#9b5de5", "#1d3fa8", "#7bab4a", "#e0703a", "#ffc93a"][k % 6])


def set_isles(cr):
    """The Isles of the Blessed: a golden island at the edge of the world, endless light."""
    E.sky(cr, [(0, "#ffd38a"), (0.5, "#ffe8c0"), (0.8, "#fff8e8")], H * 0.75)
    glow(cr, 960, 640, 800, hexc("#fff3c4"), 0.8)
    cr.rectangle(0, 640, W, 300)
    cr.set_source(_vg(640, 940, hexc("#8ad8e8"), hexc("#3a9ac8")))
    cr.fill()
    _smooth(cr, [(260, 960), (420, 760), (760, 700), (1160, 700), (1500, 760), (1660, 960)], close=True, k=0.4)
    _fs(cr, _vg(700, 960, hexc("#9ad86a"), hexc("#4a8a3a")), 6)
    cr.rectangle(0, 940, W, 140)
    cr.set_source(_vg(940, H, hexc("#3a9ac8"), hexc("#1a5a8a")))
    cr.fill()
    for x in (520, 1400):
        E.olive(cr, x, 760, 1.2, leaf="#6a9a4a", seed=int(x) % 5)
    E.flowers(cr, 720, 860, 30, seed=7, s=0.8, x0=420, x1=1500)


def set_crete_night(cr):
    E.sky(cr, [(0, "#04041a"), (0.6, "#14184a"), (0.85, "#2a2a5a")], H)
    rng = np.random.default_rng(31)
    for _ in range(300):
        x, y, r = rng.uniform(0, W), rng.uniform(0, H * 0.75), rng.uniform(0.6, 2.2)
        cr.arc(x, y, r, 0, 2 * math.pi)
        _src(cr, (1, 1, 1, rng.uniform(0.25, 0.9)))
        cr.fill()
    E.range_(cr, 940, 200, 5, "#0e1028", top_col="#1a1c3a", peaks=3)     # Mount Ida
    cr.rectangle(0, 960, W, 120)
    cr.set_source(_vg(960, H, hexc("#0a1028"), hexc("#04060e")))
    cr.fill()


def void(cr, col="#140a24"):
    g = cairo.RadialGradient(960, 540, 80, 960, 540, 1100)
    g.add_color_stop_rgb(0, *hexc(col)[:3])
    g.add_color_stop_rgb(1, 0.01, 0.0, 0.03)
    cr.set_source(g)
    cr.paint()


SHOT_KIND = {"card": "gold", "court": "gold", "beside": "gold", "both": "void", "legend": "pit", "descend": "pit",
             "prison": "pit", "old": "cell", "door": "cell", "isles": "isles", "three": "void", "capella": "stars",
             "decide": "stars"}


def ambience_front(cr, kind, T):
    if kind == "gold":
        E.motes(cr, T, n=40, box=(0, 100, W, 900), col="#fff3c4", a=0.5, size=2.5, rise=8)
        E.grade(cr, "#ffd38a", 0.1)
        E.vignette(cr, 0.35)
    elif kind in ("pit", "cell"):
        E.embers(cr, T, n=30, box=(300, 200, 1300, 880), col="#ff6a3a")
        E.grade(cr, "#ff3a1a", 0.12)
        E.vignette(cr, 0.7)
    elif kind == "isles":
        E.motes(cr, T, n=40, box=(0, 100, W, 900), col="#ffffff", a=0.5, size=2.5, rise=6)
        E.butterflies(cr, T, n=4, box=(300, 600, 1300, 300))
        E.vignette(cr, 0.25)
    elif kind == "void":
        E.motes(cr, T, n=30, box=(0, 0, W, H), col="#d0a0ff", a=0.3, size=2.5, rise=6)
        E.vignette(cr, 0.6)
    elif kind == "stars":
        E.vignette(cr, 0.55)


def bg(cr, name, fn):
    cr.set_source_surface(cached(name, fn), 0, 0)
    cr.paint()


# ====================================================================== drawings
def bronze_gate(cr, open_, T, light=0.0):
    """The bronze gate of Tartarus (from LEVEL 4), swinging open from the middle."""
    cr.save()
    if light > 0:
        g = cairo.LinearGradient(960, 0, 960, H)
        g.add_color_stop_rgba(0, 1, 0.95, 0.75, 0.9 * light)
        g.add_color_stop_rgba(1, 1, 0.85, 0.5, 0.6 * light)
        cr.rectangle(560, 160, 800, 860)
        cr.set_source(g)
        cr.fill()
    for side in (-1, 1):
        wd = 400 * (1 - 0.85 * ease_io(open_))
        x0 = 960 + side * 400
        x1 = x0 - side * wd
        _poly(cr, [(x0, 160), (x1, 160 - 30 * open_), (x1, 1020 + 30 * open_), (x0, 1020)])
        _fs(cr, _vg(160, 1020, hexc("#b0783a"), hexc("#5a3a1a")), 8)
        for k in range(4):
            y = 260 + k * 200
            cr.move_to(x0, y)
            cr.line_to(x1, y - 10 * open_ * side * 0)
            _src(cr, INK, 0.5)
            cr.set_line_width(10)
            cr.stroke()
        # inset panels and bronze studs
        for k in range(4):
            ya, yb = 185 + k * 200, 235 + k * 200 + 150
            xa = x0 - side * wd * 0.12
            xb = x0 - side * wd * 0.88
            _poly(cr, [(xa, ya), (xb, ya), (xb, yb - 40), (xa, yb - 40)])
            _src(cr, INK, 0.18)
            cr.fill_preserve()
            _src(cr, hexc("#e0a85a"), 0.55)
            cr.set_line_width(4)
            cr.stroke()
        for k in range(9):
            for xf in (0.05, 0.95):
                _ell(cr, x0 - side * wd * xf, 190 + k * 100, 9, 9)
                _src(cr, hexc("#ffd27a"))
                cr.fill_preserve()
                _src(cr, INK, 0.7)
                cr.set_line_width(3)
                cr.stroke()
        _ell(cr, x1 + side * 40 * (1 - open_), 600, 22, 22)
        _src(cr, hexc("#ffc93a"))
        cr.set_line_width(8)
        cr.stroke()
    cr.restore()


def mini_panel(cr, x, y, w_, h_, title, col, draw, a=1.0, sep=False):
    if a <= 0:
        return
    cr.save()
    cr.push_group()
    hud.panel(cr, x, y, w_, h_, border=col, step=6)
    cr.rectangle(x + 14, y + 14, w_ - 28, h_ - 28)
    cr.clip()
    draw(cr)
    if sep:
        sepia(cr, 0.45)
    cr.reset_clip()
    hud.pixel_text(cr, title, x + w_ / 2, y + h_ - 50, 5, col, align="center")
    cr.pop_group_to_source()
    cr.paint_with_alpha(a)
    cr.restore()


def constellation(cr, T, u, cx=1260, cy=300, s=1.0):
    """A goat drawn in stars around Capella (u 0..1 sketches the lines)."""
    pts = [(-180, 40), (-100, 0), (20, -10), (120, -30), (170, -90), (200, -140), (150, -60), (130, 40), (60, 110),
           (-40, 110), (-150, 100)]
    pts = [(cx + x * s, cy + y * s) for x, y in pts]
    n = int(len(pts) * u)
    if n > 1:
        cr.move_to(*pts[0])
        for p in pts[1:n]:
            cr.line_to(*p)
        _src(cr, (0.7, 0.85, 1, 0.6))
        cr.set_line_width(3)
        cr.stroke()
    for i, (x, y) in enumerate(pts[:max(1, n)]):
        cr.arc(x, y, 4, 0, 2 * math.pi)
        _src(cr, (1, 1, 1, 0.9))
        cr.fill()


# ====================================================================== shots
def shot_card(cr, t, T):
    bg(cr, "court", set_court)


def shot_court(cr, t, T):            # k1: ages pass; your children rule beside you
    bg(cr, "court", set_court)
    cr.save()
    cam(cr, 1.05 + 0.1 * ease_io(t / 6), 960, 620)
    king = CAST["zeus_king"]
    Chibi(king).draw(cr, Pose(x=960, y=1050, s=1.45, expr="kind", arm_l=(20, 15), arm_r=(150, -20),
                              hold_r=prop_bolt(160), look=(0, 0.1)))
    for i, (key, at) in enumerate(KIDS):
        u = back_out(clamp((T - at + 0.15) / 0.4))
        if u <= 0:
            continue
        x = [620, 1300, 400, 1520][i]
        Chibi(CAST[key]).draw(cr, Pose(x=x, y=1050 + 40 * (1 - u), s=1.2 * u, expr="happy" if key != "athena" else "kind",
                                       arm_l=(20, 15), arm_r=(60, -40) if i % 2 else (20, 15),
                                       look=((960 - x) / 700, -0.1), flip=x > 960))
        if (T - at) < 0.4:
            _sparkle(cr, x, 700, 14 * (1 - (T - at) / 0.4))
    cr.restore()


def shot_beside(cr, t, T):           # k2: not inside you; beside you
    bg(cr, "court", set_court)
    cr.save()
    cam(cr, 1.3, 960, 640)
    king = CAST["zeus_king"]
    zp = act(T, Pose(x=960, y=1050, s=1.45, expr="neutral", arm_l=(20, 15), arm_r=(20, 15), look=(0, 0.4)),
             [(INSIDE, dict(arm_l=(40, -110), arm_r=(40, -110), expr="smug"), 0.3),       # pats his belly: empty
              (BESIDE, dict(arm_l=(110, -10), arm_r=(110, -10), expr="happy", look=(0, -0.1)), 0.4)])
    for i, (key, _) in enumerate(KIDS):
        x = [700, 1220, 520, 1400][i]
        hug = ease_io(clamp((T - BESIDE - 0.1 * i) / 0.5))
        Chibi(CAST[key]).draw(cr, Pose(x=x + (960 - x) * 0.25 * hug, y=1050, s=1.15, expr="happy",
                                       arm_l=(20 + 60 * hug, 15), arm_r=(20 + 60 * hug, 15), flip=x > 960,
                                       look=((960 - x) / 700, -0.2)))
    Chibi(king).draw(cr, zp)
    cr.restore()


def shot_both(cr, t, T):             # k3-k5: trust or swallow? you did both
    void(cr)
    cr.save()
    cam(cr, 1.0, 960, 540)

    def metis_panel(c):
        c.set_source_rgb(0.15, 0.2, 0.35)
        c.paint()
        water_drop(c, 360, 560, 1.4, T)

    def pro_panel(c):
        c.set_source_rgb(0.35, 0.4, 0.55)
        c.paint()
        Chibi(CAST["prometheus"]).draw(c, Pose(x=760, y=760, s=0.8, expr="pain", arm_l=(130, -10), arm_r=(130, -10)))
        chain(c, 700, 560, 620, 520, sag=10, t=T)
        chain(c, 820, 560, 900, 520, sag=10, t=T)

    def thetis_panel(c):
        c.set_source(_vg(420, 760, hexc("#8ae0f0"), hexc("#2a8ab8")))
        c.paint()
        Chibi(CAST["thetis"]).draw(c, Pose(x=1160, y=760, s=0.8, expr="happy", arm_l=(150, -20), arm_r=(20, 15)))

    def family_panel(c):
        c.set_source(_vg(420, 760, hexc("#fff0c0"), hexc("#e0a060")))
        c.paint()
        from cinecode.chibi import draw_hundred_hander
        draw_hundred_hander(c, 1560, 820, 0.36, t=T * 2, chained=False)
        Chibi(ZEUS).draw(c, Pose(x=1480, y=760, s=0.6, expr="grin", arm_l=(20, 15), arm_r=(150, -20)))

    for i, (title, col, fn, at) in enumerate((("SWALLOWED", hud.RED, metis_panel, SWAL),
                                              ("CHAINED", hud.RED, pro_panel, CHAINED),
                                              ("LET GO", hud.GREEN, thetis_panel, LETGO),
                                              ("FREED", hud.GREEN, family_panel, FAMILY))):
        k = back_out(clamp((T - at + 0.1) / 0.35))
        if k > 0:
            cr.save()
            cx_ = 240 + i * 400 + 160
            cr.translate(cx_, 590)
            cr.scale(k, k)
            cr.translate(-cx_, -590)
            mini_panel(cr, 240 + i * 400, 420, 320, 340, title, col, fn)
            cr.restore()
    cr.restore()


def shot_legend(cr, t, T):           # l1: some stories say your father stayed in Tartarus forever
    bg(cr, "tartarus", set_tartarus)
    cr.save()
    cam(cr, 1.0 + 0.3 * ease_io(t / 4), 960, 640)
    cr.push_group()
    Chibi(CAST["kronos"]).draw(cr, Pose(x=960, y=1050, s=1.0, expr="sad", arm_l=(20, 15), arm_r=(20, 15)))
    pat = cr.pop_group()
    cr.set_source_rgba(0.06, 0.02, 0.04, 0.9)
    cr.mask(pat)
    cr.restore()


def shot_descend(cr, t, T):          # l2: but others say you went down there one more time
    bg(cr, "tartarus", set_tartarus)
    cr.save()
    cam(cr, 1.1, 960, 560)
    for k in range(9):                          # a stair of rocks winding down into the red
        x = 1500 - k * 120
        y = 300 + k * 90
        _ell(cr, x, y, 90, 22)
        _fs(cr, _vg(y - 22, y + 22, hexc("#4a3a3a"), hexc("#241a1a")), 4)
    u = clamp((T - V("l2") + 0.3) / (B.next_t("descend") - V("l2") + 0.3))
    k = 8 * u
    x, y = 1500 - k * 120, 300 + k * 90
    d = walk(T, V("l2") - 0.3, B.next_t("descend"), 0, 1, hz=1.5)
    bob = d.pop("bob")
    glow(cr, x, y - 150, 220, hexc("#9fd8ff"), 0.4)
    Chibi(ZEUS).draw(cr, Pose(x=x, y=y - bob * 0.5, s=0.9, flip=True, expr="determined", stride=d["stride"],
                              arm_l=d["arm_l"], arm_r=(150, -30), hold_r=prop_bolt(110), look=(-0.4, 0.5)))
    cr.restore()


def shot_prison(cr, t, T):           # l3: the deepest prison; the man who swallowed you... or tried to
    bg(cr, "tartarus", set_tartarus)
    cr.save()
    cam(cr, 1.0 + 0.1 * ease_io(t / 5), 960, 560)
    eyes = clamp((T - w("l3", 7)) / 0.5)
    glow(cr, 960, 560, 300, hexc("#ff3a1a"), 0.3 * eyes)
    for sx in (-1, 1):                          # two eyes in the dark behind the gate
        glow(cr, 960 + sx * 60, 480, 40, hexc("#ff7a2a"), eyes)
    bronze_gate(cr, 0.0, T)
    Chibi(ZEUS).draw(cr, Pose(x=960, y=1060, s=1.3, expr="determined", arm_l=(20, 15), arm_r=(20, 15),
                              look=(0, -0.4)))
    s = back_out(clamp((T - TRIED) / 0.4))
    if s > 0:                                   # "...or tried to": the stone from the hook pops in
        stone_bundle(cr, 1460, 420, 0.7 * s, 1.0)
    cr.restore()


def shot_old(cr, t, T):              # l4: he's old now; smaller than you remember
    bg(cr, "tartarus", set_tartarus)
    cr.save()
    cam(cr, 1.0 + 0.4 * ease_io(t / 5), 960, 700)
    _ell(cr, 960, 1040, 260, 40)
    _src(cr, INK, 0.5)
    cr.fill()
    shrink = ease_io(clamp((T - w("l4", 3)) / 1.2))
    Chibi(CAST["kronos_old"]).draw(cr, Pose(x=960, y=1040, s=1.4 - 0.45 * shrink, expr="sad", arm_l=(10, 30),
                                            arm_r=(10, 30), legs=4, look=(0, 0.5), head_tilt=6))
    cr.restore()


def shot_door(cr, t, T):             # l5: and you open the door
    bg(cr, "tartarus", set_tartarus)
    op = ease_io(clamp((T - OPEN_T) / 1.2))
    cr.save()
    cam(cr, 1.0, 960, 560, *shake(T, 6 * recoil(T, OPEN_T, d=0.6), 3))
    Chibi(CAST["kronos_old"]).draw(cr, Pose(x=960, y=900, s=0.95, expr="sad" if op < 0.5 else "shocked",
                                            arm_l=(10, 30) if op < 0.5 else (150, -150), arm_r=(10, 30),
                                            legs=4, look=(0, 0.2)))
    bronze_gate(cr, op, T, light=op)
    Chibi(ZEUS).draw(cr, act(T, Pose(x=1440, y=1060, s=1.2, flip=True, expr="neutral", arm_l=(20, 15), arm_r=(20, 15),
                                     look=(-0.6, -0.2)),
                             [(OPEN_T - 0.3, dict(arm_r=(80, -10)), 0.3)]))
    cr.restore()


def shot_isles(cr, t, T):            # m1: king of the Isles of the Blessed, where heroes rest
    bg(cr, "isles", set_isles)
    cr.save()
    cam(cr, 1.0 + 0.12 * ease_io(t / 6), 960, 600)
    throne(cr, 960, 780, 0.9, 0.7)
    Chibi(CAST["kronos_old"]).draw(cr, Pose(x=960, y=880, s=1.0, expr="kind", arm_l=(20, 15), arm_r=(60, -40),
                                            legs=4, look=(0, -0.2), head_tilt=nod(T, V("m1") + 2.0, 2, 4)))
    hz = w("m1", 18)                            # "...where heroes rest": a familiar hero, napping under a tree
    a = clamp((T - hz) / 0.5)
    if a > 0:
        Chibi(ACHILLES).draw(cr, Pose(x=1400, y=880, s=0.75, expr="sleep", arm_l=(150, -150), arm_r=(150, -150),
                                      alpha=a))
    for k in range(5):                          # seabirds and sparkles on the water
        _sparkle(cr, 200 + k * 380, 900 + 20 * math.sin(T + k), 10 * (0.5 + 0.5 * math.sin(T * 3 + k)))
    cr.restore()


def shot_three(cr, t, T):            # n1-n3: grandfather locked; father ate; you too, once; but you opened the door
    void(cr, "#120818")

    def sky_panel(c):
        c.set_source_rgb(0.05, 0.05, 0.15)
        c.paint()
        sky_face(c, 360, 420, 0.8, T)
        c.rectangle(250, 560, 220, 160)
        _fs(c, hexc("#3a2a1a"), 5)
        for k in range(3):
            c.rectangle(270 + k * 70, 560, 14, 160)
            _src(c, INK)
            c.fill()

    def kronos_panel(c):
        c.set_source_rgb(0.25, 0.1, 0.08)
        c.paint()
        Chibi(CAST["kronos"]).draw(c, Pose(x=960, y=820, s=0.75, expr="furious", arm_l=(60, -40), arm_r=(20, 15)))

    def zeus_panel(c):
        c.set_source_rgb(0.1, 0.12, 0.25)
        c.paint()
        op = ease_io(clamp((T - PANELS[3]) / 0.8))
        if op > 0:
            g = cairo.RadialGradient(1560, 560, 10, 1560, 560, 300)
            g.add_color_stop_rgba(0, 1, 0.95, 0.75, op)
            g.add_color_stop_rgba(1, 1, 0.95, 0.75, 0)
            c.set_source(g)
            c.paint()
        Chibi(ZEUS).draw(c, Pose(x=1560, y=820, s=0.75, expr="kind" if op > 0 else "neutral", arm_l=(20, 15),
                                 arm_r=(80, -10) if op > 0 else (20, 15)))
        if T > PANELS[2] and op < 0.5:
            water_drop(c, 1660, 520, 0.7, T, a=1 - op * 2)

    for i, (title, col, fn, at) in enumerate((("OURANOS", hud.CYAN, sky_panel, PANELS[0]),
                                              ("KRONOS", hud.ORANGE, kronos_panel, PANELS[1]),
                                              ("YOU", hud.GOLD, zeus_panel, PANELS[2]))):
        k = back_out(clamp((T - at + 0.1) / 0.35))
        if k > 0:
            cr.save()
            cx_ = 160 + i * 600 + 200
            cr.translate(cx_, 560)
            cr.scale(k, k)
            cr.translate(-cx_, -560)
            mini_panel(cr, 160 + i * 600, 300, 400, 500, title, col, fn, sep=i < 2)
            cr.restore()


def shot_capella(cr, t, T):          # o1-o2: above Crete, a bright star: Capella, the little goat
    bg(cr, "crete", set_crete_night)
    cr.save()
    cam(cr, 1.0, 960, 540)
    b = clamp((T - STAR + 0.2) / 0.6)
    glow(cr, 1200, 290, 120 + 60 * b, hexc("#cfe8ff"), 0.4 + 0.5 * b)
    _sparkle(cr, 1200, 290, 30 + 30 * b + 6 * math.sin(T * 4))
    c = clamp((T - CAPELLA) / 1.4)
    if c > 0:
        cr.push_group()
        draw_goat(cr, 1250, 420, 0.9, broken_horn=True, star=True)
        cr.pop_group_to_source()
        cr.paint_with_alpha(0.35 * c)
        constellation(cr, T, c, cx=1250, cy=320, s=1.1)
    # a small figure on Mount Ida, looking up
    zp = act(T, Pose(x=520, y=780, s=0.55, expr="kind", arm_l=(20, 15), arm_r=(20, 15), look=(0.6, -0.8)),
             [(PUT, dict(arm_r=(150, -20)), 0.6)])
    cr.push_group()
    Chibi(ZEUS).draw(cr, zp)
    pat = cr.pop_group()
    cr.set_source_rgba(0.02, 0.02, 0.08, 0.95)
    cr.mask(pat)
    cr.restore()


def shot_decide(cr, t, T):           # o3: did you become your father? the myths don't agree. you decide.
    bg(cr, "crete", set_crete_night)
    cr.save()
    cam(cr, 1.0, 960, 540)
    for (key, x, a) in (("kronos", 640, 0.6), ("zeus_king", 1280, 0.9)):     # two silhouettes facing each other
        cr.push_group()
        Chibi(CAST[key]).draw(cr, Pose(x=x, y=1080, s=1.3, expr="neutral", flip=x > 960, arm_l=(20, 15),
                                       arm_r=(20, 15)))
        pat = cr.pop_group()
        cr.set_source_rgba(0.02, 0.02, 0.06, a)
        cr.mask(pat)
    cr.restore()
    fade = clamp((T - (END - 1.2)) / 1.1)
    if fade > 0:
        cr.set_source_rgba(0, 0, 0, fade)
        cr.paint()


SHOT_FN = {k[5:]: v for k, v in dict(globals()).items() if k.startswith("shot_")}


# ====================================================================== HUD
def hud_layer(cr, T):
    hud.level_card(cr, T, 10, "THE DOOR TO TARTARUS", total=9, dur=B.card, accent=hud.GOLD)
    hud.stage_tag(cr, T - (V("k1") + 0.1), "AGES LATER", y=H - 250, dur=2.0, tag="TIME", accent=hud.GOLD)
    for i, (key, at) in enumerate(KIDS):
        x = [620, 1300, 400, 1520][i]
        hud.score_pop(cr, T - (at + 0.1), key.upper(), x, 560, col=[hud.GOLD, hud.ORANGE, hud.GREEN, hud.CYAN][i], px=5)
    if INSIDE - 0.1 <= T < B.next_t("beside"):
        hud.panel(cr, 70, 70, 330, 120, border=hud.CYAN, step=6)
        hud.pixel_text(cr, "STOMACH", 90, 92, 4, hud.WHITE)
        hud.pixel_text(cr, "0", 370, 92, 10, hud.GREEN, align="right")
    hud.callout(cr, T - (BESIDE + 0.3), "BESIDE", 960, 260, 960, 500, col=hud.GOLD, dur=1.6)
    if T0["both"] <= T < T0["legend"]:
        hud.choose_box(cr, T - T0["both"], ["TRUST? ★", "SWALLOW? ★"], y=90, dur=T0["legend"] - T0["both"],
                       sel=int((T - T0["both"]) * 2) % 2)
    hud.stage_tag(cr, T - (V("l1") + 0.1), "TARTARUS", y=H - 250, dur=2.4, accent=hud.RED)
    hud.score_pop(cr, T - (TRIED + 0.3), "THE STONE", 1460, 260, col=hud.WHITE, px=6)
    hud.player_card(cr, T - (V("l4") + 0.2), "KRONOS", "OLD • SMALL • ALONE", lvl=1,
                    portrait=chibi_portrait("kronos_old", "sad"), dur=2.6, player="FATHER", accent=hud.ORANGE)
    hud.score_pop(cr, T - (OPEN_T + 0.5), "DOOR OPENED", 960, 220, col=hud.GOLD, px=8)
    hud.stage_tag(cr, T - (V("m1") + 0.3), "ISLES OF THE BLESSED", y=H - 250, dur=3.2, accent=hud.GOLD)
    hud.callout(cr, T - (w("m1", 18) + 0.4), "A FAMILIAR HERO", 1500, 500, 1400, 700, col=hud.CYAN, dur=1.8)
    hud.stage_tag(cr, T - (V("o1") + 0.1), "CRETE • TONIGHT", y=H - 250, dur=2.4, accent=hud.CYAN)
    hud.score_pop(cr, T - (CAPELLA + 0.2), "CAPELLA", 1250, 140, col=hud.CYAN, px=8)
    hud.callout(cr, T - (w("o1", 12) + 0.1), "AMALTHEA", 820, 160, 1110, 290, col=hud.WHITE, dur=2.2)
    if T > V("o3") - 0.2:
        hud.choose_box(cr, T - V("o3") + 0.2, ["TRUST?", "SWALLOW?"], y=300, dur=END - V("o3") - 0.4)
    if T > w("o3", 10):
        a = clamp((T - w("o3", 10)) / 0.5) * (1 - clamp((T - END + 1.0) / 0.8))
        cr.push_group()
        hud.pixel_text(cr, "YOU DECIDE", W / 2, 140, 10, (hud.GOLD, hud.ORANGE), align="center")
        hud.pixel_text(cr, "TELL US IN THE COMMENTS", W / 2, 820, 5, hud.WHITE, align="center")
        cr.pop_group_to_source()
        cr.paint_with_alpha(a)


# ====================================================================== audio
def build_audio():
    m = K.Mix(END)
    m.retro("sfx_sounds_fanfare1", 0.15, -20)
    for key, at in KIDS:
        m.retro("sfx_coin_double1", at, -26)
    m._place(A.sfx_bonk(), INSIDE + 0.3, -30)
    m._place(A.sfx_laugh(1.5), BESIDE + 0.2, -32)
    m.retro("sfx_sounds_pause1_in", V("k3"), -26)
    for at in (SWAL, CHAINED):
        m.retro("sfx_damage_hit2", at, -28)
    for at in (LETGO, FAMILY):
        m.retro("sfx_sounds_powerup3", at, -28)
    m.lib("cinematic_boom", V("l1") - 0.1, -24)
    m.bed("cave_drips", T0["legend"], T0["isles"], -30, fade=0.8)
    for k in range(10):
        m._place(A.sfx_step(k, heavy=True), V("l2") + k * 0.4, -34)
    m.lib("heartbeat", w("l3", 7), -26, 2.5)
    m._place(A.sfx_ding(), TRIED + 0.3, -28)
    m.lib("metal_door_chains", OPEN_T - 0.1, -22, 1.6)
    m.lib("door_creak_3", OPEN_T, -22)
    m.retro("sfx_sounds_powerup3", OPEN_T + 0.8, -26)
    m.lib("wind_grass", T0["isles"], -32, 6.0)
    m._place(A.sfx_splash(1.5), T0["isles"] + 0.5, -34)
    m.retro("sfx_movement_portal1", PANELS[0], -28)
    m.retro("sfx_menu_move1", PANELS[1], -28)
    m.retro("sfx_menu_move1", PANELS[2], -28)
    m.retro("sfx_sounds_fanfare1", PANELS[3] + 0.3, -24)
    m._place(A.sfx_crickets(T0["decide"] - T0["capella"]), T0["capella"], -36, fade=0.6,
             mx=T0["decide"] - T0["capella"])
    m._place(A.sfx_sparkle(), STAR, -26)
    m._place(A.sfx_sparkle(), CAPELLA + 0.4, -28)
    m.lib("goat_bleat", w("o1", 12), -32, 1.0)
    m.retro("sfx_sounds_pause1_in", V("o3"), -26)
    return m.render(MUSIC, music_offset=230, narr=B.N, voice=B.voice, end=END,
                    dips=[(T0["legend"], T0["door"] + 1.0, -8), (T0["capella"], T0["decide"], -3)])


frame = B.main(SHOT_FN, hud_layer, build_audio, kinds=SHOT_KIND, amb_front=ambience_front)

if __name__ == "__main__":
    B.cli(build_audio)
