"""LEVEL 9 of "Your Life as Zeus": CHAINS ON OLYMPUS (the gods rebel).

    python -m episodes.zeus.level9 [out.mp4] [--frames 5,12.5]
"""
import math

import cairo
import numpy as np

from cinecode import hud, env as E, audio as A, levelkit as K
from cinecode.chibi import Chibi, Pose, INK, glow, draw_hundred_hander, _fs, _smooth, _ell, _src, _poly, _sparkle, _limb
from cinecode.core import W, H, hexc, mix, clamp, ease_out, ease_io, ease_in, back_out, shake
from cinecode.motion import act, walk, run, recoil, hop, nod
from episodes.zeus.cast import CAST
from episodes.zeus.hook import cam, cached, flash, _vg, sky_face, MUSIC
from episodes.zeus.hud_preview import chibi_portrait
from episodes.zeus.levelbase import LevelBase
from episodes.zeus.level3 import puke_bubbles, speed_lines, dust, BATTLE
from episodes.zeus.level4 import ZEUS
from episodes.zeus.level5 import set_hall, throne
from episodes.zeus.level7 import set_night_hall, sepia

LINES = [
    ('i1', 'Not everyone loves their king.'),
    ('i2', 'One night, while you sleep, Hera, Poseidon and Athena tie you down with a hundred knots.'),
    ('i3', 'You wake up in chains. In your own palace. By your own family.'),
    ('i4', 'Just like the Sky. Just like Kronos. Is this how it ends?'),
    ('j1', 'But Thetis runs for help. And she comes back with an old friend.'),
    ('j2', 'One of the Hundred-Handers you freed from Tartarus.'),
    ('j3', 'He sits down beside your throne. Nobody dares move.'),
    ('j4', 'The rebellion ends without a single blow.'),
    ('j5', 'You freed them once. They never forgot.'),
    ("cl", "But one prisoner never got a second chance. Your father. And he's still down there... waiting."),
]
B = LevelBase("level9", LINES, pause_after={"i1": 0.3, "i3": 0.4, "i4": 0.6, "j2": 0.3, "j3": 0.5, "j4": 0.4})
V, w, END = B.V, B.w, B.END
SHOTS = B.shots([("unrest", "i1"), ("knots", "i2"), ("wake", "i3"), ("flash", "i4"), ("thetis", "j1"),
                 ("hander", "j2"), ("sits", "j3"), ("ends", "j4"), ("bond", "j5")])
T0 = B.T0
TETHER = w("i2", 9)                                  # "...tie you down"
WAKE = V("i3") + 0.1
FAMILY = w("i3", 9)
SKY_T, KRONOS_T, ENDS_T = w("i4", 0), w("i4", 4), w("i4", 7)
RUN_T = w("j1", 2)
BACK_T = w("j1", 5)
SIT = w("j3", 1)
FREEZE = w("j3", 6)
DROP_T = V("j4") + 0.4
REBELS = [("hera", 1240), ("poseidon", 1460), ("athena", 1680)]


# ====================================================================== drawings
def rope_band(cr, x, y, rx, ry, front=True):
    cr.save()
    cr.translate(x, y)
    cr.scale(1, ry / rx)
    cr.new_path()
    if front:
        cr.arc(0, 0, rx, 0.1, math.pi - 0.1)
    else:
        cr.arc(0, 0, rx, math.pi + 0.1, 2 * math.pi - 0.1)
    cr.restore()
    _src(cr, INK)
    cr.set_line_width(20)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.stroke_preserve()
    _src(cr, hexc("#d9b26f") if front else hexc("#9a7a4a"))
    cr.set_line_width(12)
    cr.stroke_preserve()
    cr.set_dash([6, 10])
    _src(cr, hexc("#8a6a3a"), 0.8)
    cr.set_line_width(4)
    cr.stroke()
    cr.set_dash([])


def knot(cr, x, y, s=1.0):
    _ell(cr, x, y, 14 * s, 11 * s)
    _fs(cr, hexc("#c9a25f"), 3)
    for sx in (-1, 1):
        _limb(cr, [(x + sx * 8 * s, y + 6 * s), (x + sx * 16 * s, y + 26 * s)], 7 * s, hexc("#c9a25f"), 3)


def tied_zeus(cr, x, y, s, T, pose, n_bands, wake=0.0):
    """Zeus on his throne, wrapped in ropes; struggling makes the ropes jitter."""
    bands = [(x, y - (70 + k * 60) * s / 1.45, 140 * s / 1.45, 40 * s / 1.45) for k in range(4)]
    for b in bands[:n_bands]:
        rope_band(cr, *b, front=False)
    J = Chibi(ZEUS).draw(cr, pose)
    jit = 3 * wake * math.sin(T * 30)
    for k, b in enumerate(bands[:n_bands]):
        rope_band(cr, b[0] + jit, b[1], b[2], b[3], front=True)
        knot(cr, b[0] + jit + (40 if k % 2 else -40) * s / 1.45, b[1] + b[3], s / 1.45)
    return J


def doorway(cr, x, w_, h, glow_a=0.0):
    cr.rectangle(x - w_ / 2, 860 - h, w_, h)
    cr.set_source(_vg(860 - h, 860, hexc("#0a0a1a"), hexc("#14142a")))
    cr.fill()
    if glow_a > 0:
        glow(cr, x, 860 - h / 2, w_, hexc("#9fb4ff"), glow_a)
    cr.rectangle(x - w_ / 2 - 20, 860 - h - 30, w_ + 40, 30)
    _fs(cr, hexc("#ffc93a"), 4)


def sweat(cr, x, y, T, a=1.0):
    for k in range(2):
        q = (T * 1.6 + k / 2) % 1
        cr.arc(x + k * 16, y + 60 * q, 7, 0, 2 * math.pi)
        _src(cr, (0.7, 0.85, 1, 0.85 * (1 - q) * a))
        cr.fill()


SHOT_KIND = {"card": "hall", "unrest": "hall", "knots": "night", "wake": "night", "flash": "void", "thetis": "night",
             "hander": "night", "sits": "night", "ends": "dawn", "bond": "dawn"}


def ambience_front(cr, kind, T):
    if kind == "hall":
        E.motes(cr, T, n=30, box=(0, 100, W, 900), col="#fff3c4", a=0.4, size=2.5, rise=8)
        E.grade(cr, "#ffe0a0", 0.08)
        E.vignette(cr, 0.4)
    elif kind == "night":
        E.motes(cr, T, n=24, box=(300, 150, 1300, 750), col="#b0c0ff", a=0.3, size=2, rise=3)
        E.vignette(cr, 0.7)
    elif kind == "void":
        E.vignette(cr, 0.7)
    elif kind == "dawn":
        E.motes(cr, T, n=40, box=(0, 100, W, 900), col="#ffe0a0", a=0.5, size=2.5, rise=8)
        E.grade(cr, "#ffb070", 0.12)
        E.vignette(cr, 0.4)


def bg(cr, name, fn, T):
    cr.set_source_surface(cached(name, fn), 0, 0)
    cr.paint()


def set_dawn_hall(cr):
    set_hall(cr)
    cr.set_source_rgba(1, 0.6, 0.3, 0.18)
    cr.paint()


# ====================================================================== shots
def shot_card(cr, t, T):
    bg(cr, "hall", set_hall, T)


def shot_unrest(cr, t, T):           # i1: not everyone loves their king
    bg(cr, "hall", set_hall, T)
    cr.save()
    cam(cr, 1.1, 960, 600)
    throne(cr, 520, 960, 1.9, 0.8)
    Chibi(ZEUS).draw(cr, Pose(x=520, y=1040, s=1.35, expr="grin", arm_l=(60, 40), arm_r=(160, -20), look=(0.3, -0.2)))
    for i, (key, x) in enumerate(REBELS):      # three heads together, whispering, side-eyeing the king
        lean = 8 * math.sin(T * 2 + i)
        Chibi(CAST[key]).draw(cr, Pose(x=x - 60 * i + 60, y=1040, s=1.15, expr="sly" if i != 1 else "angry",
                                       arm_l=(20, 15), arm_r=(70, -120) if i == 0 else (20, 15),
                                       look=(-0.8, 0), lean=-6 + lean * 0.3, flip=i == 2))
    cr.restore()


def shot_knots(cr, t, T):            # i2: while you sleep, they tie you down with a hundred knots
    bg(cr, "nighthall", set_night_hall, T)
    cr.save()
    cam(cr, 1.15, 860, 620)
    throne(cr, 700, 960, 1.9, 0.2)
    n = int(4 * clamp((T - TETHER) / 1.6) + 0.999) if T > TETHER else 0
    tied_zeus(cr, 700, 1040, 1.35, T, Pose(x=700, y=1040, s=1.35, expr="sleep", arm_l=(20, 15), arm_r=(20, 15),
                                           head_tilt=10), n)
    for k in range(3):                         # Zzz
        q = (T * 0.5 + k / 3) % 1
        hud.pixel_text(cr, "Z", 790 + 50 * q, 470 - 150 * q, 4 + int(3 * q), hud.WHITE, alpha=1 - q)
    for i, (key, x) in enumerate(REBELS):
        x1 = 920 + i * 150
        d = walk(T, V("i2") + 0.2 + i * 0.25, TETHER, 2100 + i * 150, x1, hz=1.0, lift=0.9, swing=8)
        bob = d.pop("bob")
        pp = Pose(y=1040 - bob * 0.3, s=1.15, flip=True, expr="sly", lean=-10, look=(-0.6, 0),
                  arm_l=(110, -120), arm_r=(60, -40), **{k: v for k, v in d.items() if k not in ("arm_l", "arm_r",
                                                                                                 "lean")})
        if T > TETHER:
            pull = math.sin((T - TETHER) * 6 + i)
            pp = pp.but(arm_l=(70 + 20 * pull, -30), arm_r=(80 - 20 * pull, -40), lean=-14, expr="determined")
            cr.move_to(pp.x - 60, 840)
            cr.line_to(760, 880 - 40 * i)
            _src(cr, hexc("#d9b26f"))
            cr.set_line_width(6)
            cr.stroke()
        Chibi(CAST[key]).draw(cr, pp)
    cr.restore()


def shot_wake(cr, t, T):             # i3: you wake up in chains, in your palace, by your family
    bg(cr, "nighthall", set_night_hall, T)
    pull = ease_io(clamp((T - FAMILY + 0.6) / 1.0))
    cr.save()
    cam(cr, 1.9 - 0.8 * pull, 760 + 200 * pull, 560 + 60 * pull, *shake(T, 4 * clamp((T - WAKE) / 0.3), 5))
    throne(cr, 700, 960, 1.9, 0.2)
    pose = act(T, Pose(x=700, y=1040, s=1.35, expr="sleep", arm_l=(20, 15), arm_r=(20, 15), head_tilt=10),
               [(WAKE, dict(expr="shocked", head_tilt=0, look=(0, 0)), 0.15),
                (WAKE + 0.8, dict(expr="angry", look=(0.7, 0), lean=4 * math.sin(T * 9)), 0.2)])
    tied_zeus(cr, 700, 1040, 1.35, T, pose, 4, wake=clamp((T - WAKE - 0.8) / 0.3))
    for i, (key, x) in enumerate(REBELS):
        Chibi(CAST[key]).draw(cr, Pose(x=x - 100, y=1040, s=1.2, flip=True, expr="smug", arm_l=(70, -150),
                                       arm_r=(70, -150), look=(-0.7, 0)))
    cr.restore()


def shot_flash(cr, t, T):            # i4: just like the Sky; just like Kronos; is this how it ends?
    cr.set_source_rgb(0.03, 0.02, 0.06)
    cr.paint()
    if T < KRONOS_T - 0.1:                      # the Sky, fleeing upward
        u = clamp((T - SKY_T) / 1.2)
        sky_face(cr, 960, 500 - 260 * u, 1.0, T)
        sepia(cr, 0.5)
    elif T < ENDS_T - 0.15:                     # Kronos, choking
        cr.save()
        cam(cr, 1.2, 960, 560, *shake(T, 6, 7))
        Chibi(CAST["kronos"]).draw(cr, Pose(x=960, y=1060, s=1.5, expr="pain", arm_l=(160, -150), arm_r=(20, 15),
                                            lean=6 * math.sin(T * 8)))
        puke_bubbles(cr, 960, 520, T, 1.0)
        cr.restore()
        sepia(cr, 0.5)
    else:                                       # and now him
        cr.save()
        cam(cr, 2.2 + 0.4 * ease_io(clamp((T - ENDS_T) / 2.0)), 700, 560)
        bg(cr, "nighthall", set_night_hall, T)
        throne(cr, 700, 960, 1.9, 0.2)
        tied_zeus(cr, 700, 1040, 1.35, T, Pose(x=700, y=1040, s=1.35, expr="scared", arm_l=(20, 15), arm_r=(20, 15),
                                               look=(0, 0.3)), 4)
        sweat(cr, 790, 500, T)
        cr.restore()
    for ts in (KRONOS_T - 0.1, ENDS_T - 0.15):
        if 0 <= T - ts < 0.12:
            flash(cr, 0.7 * (1 - (T - ts) / 0.12))


def shot_thetis(cr, t, T):           # j1: Thetis runs for help; she comes back with an old friend
    bg(cr, "nighthall", set_night_hall, T)
    cr.save()
    cam(cr, 1.0, 960, 560)
    doorway(cr, 1560, 360, 620, glow_a=0.4 * clamp((T - BACK_T) / 0.6))
    throne(cr, 520, 960, 1.9, 0.2)
    tied_zeus(cr, 520, 1040, 1.25, T, Pose(x=520, y=1040, s=1.25, expr="sad", arm_l=(20, 15), arm_r=(20, 15),
                                           look=(0.8, 0)), 4)
    if T < BACK_T:
        d = run(T, RUN_T - 0.4, BACK_T - 0.2, 900, 1700)
        bob = d.pop("bob")
        Chibi(CAST["thetis"]).draw(cr, Pose(y=1040 - bob, s=1.2, expr="determined", look=(0.6, 0), **d))
    else:                                       # back she comes, and a huge shadow fills the door behind her
        d = run(T, BACK_T, BACK_T + 1.0, 1640, 1200)
        bob = d.pop("bob")
        cr.push_group()
        draw_hundred_hander(cr, 1560, 900, 0.75, t=T * 2, chained=False)
        pat = cr.pop_group()
        cr.save()
        cr.rectangle(1560 - 180, 240, 360, 620)
        cr.clip()
        cr.set_source_rgba(0.04, 0.04, 0.1, 0.95 * clamp((T - BACK_T - 0.3) / 0.6))
        cr.mask(pat)
        cr.restore()
        Chibi(CAST["thetis"]).draw(cr, Pose(y=1040 - bob, s=1.2, flip=True, expr="grin", look=(-0.6, 0), **d))
    cr.restore()


def shot_hander(cr, t, T):           # j2: one of the Hundred-Handers you freed
    bg(cr, "nighthall", set_night_hall, T)
    cr.save()
    step = ease_out(clamp((T - V("j2") + 0.2) / 1.2))
    cam(cr, 1.0, 960, 560, *shake(T, 14 * max(recoil(T, V("j2") + 0.2, d=0.4), recoil(T, V("j2") + 0.9, d=0.4)), 13))
    glow(cr, 1300, 700, 500, hexc("#9fb4ff"), 0.25)
    draw_hundred_hander(cr, 1500 - 300 * step, 1100, 1.1, t=T * 2, lift=0.2 + 0.3 * math.sin(T), chained=False)
    for i, (key, x) in enumerate(REBELS):
        Chibi(CAST[key]).draw(cr, Pose(x=300 + i * 200, y=1040 + hop(T, V("j2") + 0.25 + i * 0.05, 30, 0.3), s=1.1,
                                       expr="shocked", arm_l=(150, -40), arm_r=(150, -40), look=(0.8, -0.4)))
    cr.restore()
    # memory: LEVEL 4, the chains breaking
    a = clamp((T - w("j2", 5)) / 0.3) * clamp((B.next_t("hander") - T) / 0.3)
    if a > 0:
        cr.save()
        cr.push_group()
        hud.panel(cr, 120, 120, 420, 280, border=hud.WHITE, step=6)
        cr.rectangle(136, 136, 388, 248)
        cr.clip()
        cr.set_source_rgb(0.4, 0.2, 0.14)
        cr.paint()
        draw_hundred_hander(cr, 330, 520, 0.45, t=T * 2, lift=0.8, chained=True)
        sepia(cr)
        cr.reset_clip()
        hud.pixel_text(cr, "LEVEL 4", 330, 360, 4, hud.WHITE, align="center")
        cr.pop_group_to_source()
        cr.paint_with_alpha(a)
        cr.restore()


def shot_sits(cr, t, T):             # j3: he sits down beside your throne; nobody dares move
    bg(cr, "nighthall", set_night_hall, T)
    sit = ease_io(clamp((T - SIT) / 0.8))
    cr.save()
    cam(cr, 1.05, 960, 580, *shake(T, 18 * recoil(T, SIT + 0.7, d=0.5), 17))
    throne(cr, 760, 960, 1.9, 0.3)
    draw_hundred_hander(cr, 1120, 1100 + 120 * sit, 1.0, t=T * 2 * (1 - 0.8 * clamp((T - FREEZE) / 0.3)),
                        lift=0.1 - 0.4 * sit, chained=False)
    tied_zeus(cr, 760, 1040, 1.3, T, Pose(x=760, y=1040, s=1.3, expr="grin" if T > SIT + 0.6 else "neutral",
                                          arm_l=(20, 15), arm_r=(20, 15), look=(0.7, -0.3)), 4)
    for i, (key, x) in enumerate(REBELS):       # frozen, sweating
        x1 = 1500 + i * 150
        Chibi(CAST[key]).draw(cr, Pose(x=x1, y=1040, s=1.1, flip=True, expr="scared", arm_l=(20, 15), arm_r=(20, 15),
                                       look=(-0.8, -0.3), blink=T > FREEZE))
        if T > FREEZE:
            sweat(cr, x1 + 50, 640, T + i)
    cr.restore()


def shot_ends(cr, t, T):             # j4: the rebellion ends without a single blow
    bg(cr, "dawnhall", set_dawn_hall, T)
    cr.save()
    cam(cr, 1.05, 960, 580)
    throne(cr, 760, 960, 1.9, 0.9)
    draw_hundred_hander(cr, 1120, 1220, 1.0, t=T * 0.5, lift=-0.3, chained=False)
    drop = clamp((T - DROP_T) / 0.4)
    J = Chibi(ZEUS).draw(cr, act(T, Pose(x=760, y=1040, s=1.3, expr="neutral", arm_l=(20, 15), arm_r=(20, 15),
                                         look=(0.7, 0)),
                                 [(DROP_T + 0.2, dict(expr="smug", arm_l=(150, -30), arm_r=(150, -30)), 0.4)]))
    for k in range(4):                          # the ropes fall away
        y = 940 - k * 50 + 160 * ease_in(drop)
        if drop < 1:
            rope_band(cr, 760 + 30 * drop * (k % 2 * 2 - 1), y, 140 + 60 * drop, 40, front=True)
    if drop >= 1:
        for k in range(4):
            _ell(cr, 700 + k * 40, 1050, 60, 10)
            _src(cr, hexc("#d9b26f"))
            cr.set_line_width(8)
            cr.stroke()
    for i, (key, x) in enumerate(REBELS):       # they back away, heads bowed
        back = ease_io(clamp((T - DROP_T - 0.4 - i * 0.1) / 1.2))
        Chibi(CAST[key]).draw(cr, Pose(x=1500 + i * 150 + 200 * back, y=1040, s=1.1, flip=True, expr="sad",
                                       arm_l=(20, 15), arm_r=(20, 15), look=(-0.4, 0.5), head_tilt=-12 * back))
    cr.restore()


def shot_bond(cr, t, T):             # j5: you freed them once; they never forgot
    bg(cr, "dawnhall", set_dawn_hall, T)
    cr.save()
    cam(cr, 1.3, 960, 640)
    bump = w("j5", 4)
    draw_hundred_hander(cr, 1200, 1200, 1.0, t=T * 0.8, lift=0.2 + 0.5 * clamp((T - bump + 0.3) / 0.3), chained=False)
    Chibi(ZEUS).draw(cr, act(T, Pose(x=760, y=1040, s=1.35, expr="kind", arm_l=(20, 15), arm_r=(20, 15),
                                     look=(0.7, -0.4)),
                             [(bump - 0.3, dict(expr="grin", arm_r=(100, -10)), 0.3)]))
    if T > bump:
        _sparkle(cr, 980, 820, 50 * clamp(1 - (T - bump) / 0.5))
        for k in range(4):
            q = ((T - bump) * 0.6 + k / 4) % 1
            cr.save()
            cr.translate(980 + 50 * math.sin(k * 2 + T), 760 - 260 * q)
            hud.heart(cr, 0, 0, 4, full=True)
            cr.restore()
    cr.restore()
    fade = clamp((T - (END - 0.9)) / 0.8)
    if fade > 0:
        cr.set_source_rgba(0, 0, 0, fade)
        cr.paint()


SHOT_FN = {k[5:]: v for k, v in dict(globals()).items() if k.startswith("shot_")}


# ====================================================================== HUD
def hud_layer(cr, T):
    hud.level_card(cr, T, 9, "CHAINS ON OLYMPUS", total=9, dur=B.card)
    if T0["unrest"] + 0.4 <= T < T0["knots"]:
        v = 0.8 - 0.55 * clamp((T - T0["unrest"] - 0.6) / 1.5)
        hud.panel(cr, W - 620, 80, 550, 110, border=hud.GOLD, step=6)
        hud.pixel_text(cr, "APPROVAL", W - 600, 100, 4, hud.WHITE)
        cr.rectangle(W - 600, 140, 510 * v, 30)
        _src(cr, hud.GREEN if v > 0.5 else hud.RED)
        cr.fill()
    if TETHER <= T < T0["wake"]:
        n = min(100, 1 + int(99 * clamp((T - TETHER) / (T0["wake"] - TETHER - 0.2))))
        hud.panel(cr, W - 380, 70, 310, 120, border=hud.ORANGE, step=6)
        hud.pixel_text(cr, "KNOTS", W - 360, 92, 4, hud.WHITE)
        hud.pixel_text(cr, f"{n}/100", W - 100, 130, 6, hud.ORANGE, align="right")
    hud.callout(cr, T - (FAMILY - 0.1), "YOUR FAMILY", 1400, 300, 1300, 600, col=hud.RED, dur=2.0)
    hud.score_pop(cr, T - (SKY_T + 0.2), "OURANOS", 960, 200, col=hud.CYAN, px=7)
    hud.score_pop(cr, T - (KRONOS_T + 0.1), "KRONOS", 960, 200, col=hud.ORANGE, px=7)
    if ENDS_T < T < T0["thetis"]:
        hud.pixel_text(cr, "YOU?", W / 2, 140, 9, hud.RED, align="center")
    hud.score_pop(cr, T - (RUN_T + 0.2), "HELP!", 1300, 420, col=hud.CYAN, px=7)
    hud.player_card(cr, T - (V("j2") + 0.1), "BRIAREOS", "OLD FRIEND", dur=2.8, player="ALLY",
                    portrait=lambda c, x, y, size: draw_hundred_hander(c, x, y + size * 1.05, size / 300, t=T,
                                                                       chained=False),
                    accent=hud.GREEN, x=W - 790)
    if T > FREEZE and T < T0["ends"]:
        hud.chip(cr, "NOBODY MOVES", W / 2 - 220, 110, px=6, bg=hud.CYAN, fg=(0.05, 0.05, 0.1))
    if T > V("j4") + 0.3:
        k = back_out(clamp((T - V("j4") - 0.3) / 0.3))
        a = clamp((B.next_t("ends") - T) / 0.3)
        if a > 0 and k > 0:
            cr.save()
            cr.translate(W / 2, 220)
            cr.rotate(-0.06)
            cr.scale(k, k)
            cr.push_group()
            hud.panel(cr, -450, -70, 900, 140, border=hud.RED, step=7)
            hud.pixel_text(cr, "REBELLION FAILED", 0, -38, 9, hud.RED, align="center")
            cr.pop_group_to_source()
            cr.paint_with_alpha(a)
            cr.restore()
    hud.score_pop(cr, T - (w("j4", 4) + 0.3), "0 HITS", 960, 380, col=hud.WHITE, px=8)
    hud.score_pop(cr, T - (w("j5", 4) + 0.1), "REMEMBERED", 980, 360, col=hud.MAGENTA, px=7)


# ====================================================================== audio
def build_audio():
    m = K.Mix(END)
    from episodes.zeus import amb as AMB                    # the scene's room: stereo ambience beds
    for c in AMB.cues(__name__.rsplit(".", 1)[-1], globals().get("T0") or dict(SHOTS), END):
        m.amb(*c)
    from episodes.zeus import foley                        # scene-change whooshes and the extra events
    for clip, t, pk, mx, rate in foley.cues(__name__.rsplit(".", 1)[-1], globals().get("T0") or dict(SHOTS), END):
        m.lib(clip, t, pk, mx, rate)
    m._place(A.sfx_crowd_murmur(2.5), V("i1"), -30)
    m.retro("sfx_damage_hit2", V("i1") + 1.2, -30)
    m._place(A.sfx_crickets(T0["flash"] - T0["knots"]), T0["knots"], -34, fade=0.5, mx=T0["flash"] - T0["knots"])
    for k in range(10):
        m._place(A.sfx_step(k), V("i2") + 0.3 + k * 0.33, -38)
    for k in range(8):
        m._place(A.sfx_rope_tug(), TETHER + k * 0.22, -30)
    m.retro("sfx_sounds_pause1_in", WAKE, -24)
    m.lib("cinematic_boom", WAKE + 0.05, -24)
    for k in range(5):
        m._place(A.sfx_rope_tug(), WAKE + 0.8 + k * 0.18, -26)
    m.lib("heartbeat", FAMILY, -26, 2.0)
    m.lib("thunder_clap", SKY_T, -26, 1.2)
    m.lib("gagging", KRONOS_T, -26, 1.0)
    m.lib("heartbeat", ENDS_T, -22, 2.5)
    m.retro("sfx_menu_move1", RUN_T, -30)
    for k in range(6):
        m._place(A.sfx_step(k + 3), RUN_T + k * 0.18, -32)
    m.lib("door_open_close", BACK_T - 0.2, -26)
    for k in range(3):
        m.lib("heavy_impact", V("j2") + 0.2 + k * 0.7, -22 - 2 * k, rate=0.7)
    m.retro("sfx_sounds_pause1_in", w("j2", 5), -28)
    m.lib("heavy_impact", SIT + 0.7, -18, rate=0.8)
    m._place(A.sfx_gulp(), FREEZE + 0.3, -28)
    m._place(A.sfx_rope_tug(), DROP_T, -26)
    m._place(A.sfx_thud(90, 0.3), DROP_T + 0.4, -28)
    m.retro("sfx_sounds_fanfare1", V("j4") + 0.3, -22)
    m.retro("sfx_coin_double1", w("j5", 4), -24)
    m._place(A.sfx_ding(), w("j5", 4) + 0.1, -28)
    return m.render(MUSIC, music_offset=200, narr=B.N, voice=B.voice, end=END,
                    dips=[(T0["knots"], T0["thetis"], -9)])


frame = B.main(SHOT_FN, hud_layer, build_audio, kinds=SHOT_KIND, amb_front=ambience_front)

if __name__ == "__main__":
    B.cli(build_audio)
