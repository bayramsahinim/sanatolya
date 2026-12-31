"""Picture for "My New Year" (the owner's reference reel redone in our look): Just Needy lies on the sofa on his
phone while the TV counts down, the clock card flips to 00:00 / 1 January 2027, fireworks go off in the window,
outside the neighbours laugh and cheer in party hats (his bored face in the lit window), and back inside he sits
alone staring at the TV; his one party blower half unrolls and droops. Fade out.

Our look: the warm blurred room at night, the blue tube-body Just Needy, Poppins, plum pills and cards.

usage: python -m episodes.my_new_year.render still 0.5 3.5 ...  -> build/my_new_year/stills/
       python -m episodes.my_new_year.render sheet              -> build/my_new_year/sheet.png
       python -m episodes.my_new_year.render video              -> build/my_new_year/video.mp4
"""
import json
import math
import os
import random
import subprocess
import sys

import cairo
import numpy as np

from episodes.how_to_deodorant import art as A
from episodes.how_to_deodorant.render import W, H, FPS, clamp, ease, ramp, pop, lerp, lerp2, text_shadowed, vignette
from episodes.new_year import render as NY  # night room, blower, fit()
from episodes.my_new_year import sfx as SFX

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUILD = os.path.join(ROOT, "build", "my_new_year")
TM = json.load(open(os.path.join(BUILD, "timing.json")))
DUR = TM["duration"]
L = TM["lines"]

# scenes
T_CARD = 2.1          # camera pushes in to the wall clock
FLIP = L["hny"]["start"]  # 23:59 -> 00:00
T_IN2 = 3.95          # back on the sofa: fireworks
T_OUT = 6.0           # outside: the neighbours
T_IN3 = 10.4          # inside: alone
GAG = 12.0            # the sad blower
FADE = (14.8, DUR)

S = 0.8               # Just Needy's scale in the room shots
SEAT_Y = 1350
LIE_ROT = -1.30                 # slumped: neck up by the pillow, hips sunk in the seat
_HIP_W = (-40.0, 1395.0)        # where his hips sit
_HIP_L = A.body_points(0, 0, S)["hip"]
LIE_FEET = (_HIP_W[0] + _HIP_L * math.sin(LIE_ROT), _HIP_W[1] - _HIP_L * math.cos(LIE_ROT))
_SH = A.body_points(0, 0, S)["shoulder_r"]
_ARM = (A.GEOM["upper"] + A.GEOM["lower"]) * S
REST_R = (_SH[0] - 30, _SH[1] + _ARM * 0.995)   # the free arm lies limp along his side
LEG_UP = (232.0, 1262.0)        # shoe on the armrest
LEG_DOWN = (150.0, 1596.0)      # shoe on the floor
BEND = 1
SIT_X = -170.0
SIT_FEET = (SIT_X, SEAT_Y + 75 + 256)  # hips sink into the seat
BLOWER_SEAT = (-10.0, SEAT_Y + 40)

FIRE_COLS = [(1, 0.83, 0.22), (1, 0.4, 0.55), (0.45, 0.85, 1.0), (0.6, 1, 0.5), (1, 1, 1), (1, 0.6, 0.2)]


def bursts(t0, t1, seed, every=0.42):
    rnd = random.Random(seed)
    out, t = [], t0
    while t < t1:
        out.append((t, rnd.random(), rnd.random(), rnd.randrange(len(FIRE_COLS)), rnd.uniform(0.75, 1.2)))
        t += every * rnd.uniform(0.6, 1.3)
    return out


# the real fireworks recording (BigSoundBank 0831): segment A under midnight inside, B from the outside cut on
FW_A = (119.5, T_OUT - FLIP)          # file start, length; plays from FLIP
FW_B = (146.0, DUR - T_OUT)           # plays from T_OUT


def _from_onsets(t_start, seg, seed):
    rnd = random.Random(seed)
    return [(t_start + o, rnd.random(), rnd.random(), rnd.randrange(len(FIRE_COLS)), rnd.uniform(0.8, 1.2))
            for o in SFX.onsets("0831", seg[0], round(seg[1], 2))]


ALL_A = _from_onsets(FLIP, FW_A, 3)
ALL_B = _from_onsets(T_OUT, FW_B, 5)
WIN_BURSTS = [b for b in ALL_A if b[0] >= T_IN2 - 0.3] + [b for b in ALL_B if b[0] >= T_IN3 - 0.3]
SKY_BURSTS = [b for b in ALL_B if b[0] < T_IN3]


def burst(c, x, y, rr_max, k, col, a0=1.0):
    """One firework at age k (s)."""
    if not 0 <= k < 1.2:
        return
    rr = rr_max * (0.25 + 0.75 * ease(clamp(k / 0.55)))
    a = a0 * (1 - clamp((k - 0.35) / 0.85))
    g = cairo.RadialGradient(x, y, 0, x, y, rr * 1.35)
    g.add_color_stop_rgba(0, col[0], col[1], col[2], 0.33 * a)
    g.add_color_stop_rgba(1, col[0], col[1], col[2], 0)
    A.circle(c, x, y, rr * 1.35)
    c.set_source(g)
    c.fill()
    n = 16
    for j in range(n):
        ang = j / n * 2 * math.pi + x
        px, py = x + math.cos(ang) * rr, y + math.sin(ang) * rr + k * k * rr_max * 0.35
        A.lin(c, [(x + math.cos(ang) * rr * 0.6, y + math.sin(ang) * rr * 0.6 + k * k * rr_max * 0.2), (px, py)],
              rr_max * 0.035, col, a * 0.7)
        A.circle(c, px, py, rr_max * 0.05)
        A.rgb(c, col, a)
        c.fill()


def flash(t, bl):
    """Colour and strength of the firework light on the room right now."""
    best = None
    for t0, _, _, ci, _ in bl:
        k = t - t0
        if 0 <= k < 0.45:
            v = 1 - k / 0.45
            if best is None or v > best[1]:
                best = (FIRE_COLS[ci], v)
    return best


# ---------------------------------------------------------------- props

def sofa(c):
    sx, sy = -480, 1150
    line = (0.04, 0.05, 0.1)
    A.rrect(c, sx, sy, 700, 260, 40)
    A.fill_stroke(c, (0.10, 0.17, 0.38), 7, line)
    for k in range(2):
        A.rrect(c, sx + 30 + k * 290, sy + 30, 270, 170, 30)
        A.rgb(c, (0.13, 0.22, 0.46))
        c.fill()
    A.rrect(c, sx - 10, sy + 200, 740, 210, 36)
    A.fill_stroke(c, (0.12, 0.20, 0.43), 7, line)
    A.lin(c, [(sx + 360, sy + 214), (sx + 360, sy + 330)], 5, line, 0.6)
    A.rrect(c, sx + 600, sy + 120, 150, 300, 40)
    A.fill_stroke(c, (0.11, 0.18, 0.40), 7, line)
    # little legs
    for lx in (sx + 20, sx + 690):
        c.rectangle(lx, sy + 410, 26, 34)
        A.fill_stroke(c, (0.25, 0.16, 0.09), 5)


def pillow(c):
    c.save()
    c.translate(-420, 1290)
    c.rotate(-0.25)
    A.rrect(c, -70, -55, 140, 110, 40)
    A.fill_stroke(c, (0.95, 0.78, 0.36), 7)
    c.restore()


_TV_ENV = None


def tv_level(t):
    """0..1 loudness of the TV host's voice at time t (drives the screen glow)."""
    global _TV_ENV
    if _TV_ENV is None:
        import soundfile as sf
        x, sr = sf.read(os.path.join(BUILD, "voice_tv.wav"))
        x = x.mean(1) if x.ndim > 1 else x
        hop = int(sr / FPS)
        n = len(x) // hop
        e = np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(1))
        _TV_ENV = np.clip(e / (np.percentile(e, 98) + 1e-9), 0, 1)
    i = int(t * FPS)
    return float(_TV_ENV[i]) if 0 <= i < len(_TV_ENV) else 0.0


def tv(c, t):
    x0, y0, w, h = 40, 1690, 330, 200
    # the glow of the screen spilling round the edges (it faces him); it jumps with the host's voice
    f = 0.70 + 0.18 * math.sin(t * 13) * math.sin(t * 5.3) + 0.55 * tv_level(t)
    g = cairo.RadialGradient(x0 + w / 2, y0 + 40, 40, x0 + w / 2, y0 + 40, 330)
    g.add_color_stop_rgba(0, 0.55, 0.75, 1.0, 0.30 * f)
    g.add_color_stop_rgba(1, 0.55, 0.75, 1.0, 0)
    A.circle(c, x0 + w / 2, y0 + 40, 330)
    c.set_source(g)
    c.fill()
    A.rrect(c, x0, y0, w, h, 16)
    A.fill_stroke(c, (0.07, 0.07, 0.09), 8)
    A.rrect(c, x0 + 70, y0 + 40, w - 140, h - 80, 12)
    A.rgb(c, (0.12, 0.12, 0.15))
    c.fill()
    c.rectangle(x0 + w / 2 - 16, y0 + h, 32, 60)
    A.fill_stroke(c, (0.07, 0.07, 0.09), 7)
    A.rrect(c, x0 + w / 2 - 110, y0 + h + 52, 220, 24, 10)
    A.fill_stroke(c, (0.07, 0.07, 0.09), 7)


def phone(c, x, y, s):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    A.rrect(c, -22, -44, 44, 88, 10)
    A.fill_stroke(c, (0.10, 0.10, 0.14), 6)
    c.restore()


def party_hat(c, x, y, s, rot, col, col2):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    c.new_path()
    c.move_to(-62, 0)
    c.line_to(0, -170)
    c.line_to(62, 0)
    c.close_path()
    p = c.copy_path()
    A.rgb(c, col)
    c.fill_preserve()
    c.save()
    c.clip()
    for k in range(-3, 4):
        c.new_path()
        c.move_to(k * 50 - 40, 10)
        c.line_to(k * 50 + 60, -190)
        A.stroke(c, 16, col2)
    c.restore()
    c.new_path()
    c.append_path(p)
    A.stroke(c, 7)
    A.circle(c, 0, -172, 20)
    A.fill_stroke(c, (1, 0.83, 0.22), 6)
    c.restore()


def laugh_mouth(c, x, y, r, tilt, open_=1.0):
    c.save()
    c.translate(x, y)
    c.rotate(tilt)
    h = r * (0.22 + 0.16 * open_)
    c.new_path()
    c.move_to(-r * 0.34, r * 0.22)
    c.line_to(r * 0.34, r * 0.22)
    c.curve_to(r * 0.30, r * 0.22 + h * 1.2, -r * 0.30, r * 0.22 + h * 1.2, -r * 0.34, r * 0.22)
    c.close_path()
    p = c.copy_path()
    A.rgb(c, (0.35, 0.03, 0.06))
    c.fill_preserve()
    c.save()
    c.clip()
    A.ellipse(c, 0, r * 0.22 + h * 0.95, r * 0.2, r * 0.12)
    A.rgb(c, (0.95, 0.45, 0.5))
    c.fill()
    c.rectangle(-r * 0.3, r * 0.22, r * 0.6, r * 0.07)
    A.rgb(c, (1, 1, 1))
    c.fill()
    c.restore()
    c.new_path()
    c.append_path(p)
    A.stroke(c, r * 0.05)
    c.restore()


def neighbour(c, x, y, s, t, col, ph, hat, sparkler=False):
    """A laughing neighbour in our style (tube body in another colour), bouncing, arms up."""
    keep = (A.HOOD, A.HOOD_SH, A.HOOD_LT)
    A.HOOD, A.HOOD_SH, A.HOOD_LT = col
    bob = -abs(math.sin(t * 9 + ph)) * 26 * s
    tilt = 0.12 * math.sin(t * 6 + ph)
    P = A.body_points(x, y, s, bob)
    top = P["top"]
    wave = math.sin(t * 11 + ph) * 24 * s
    hl = (x - 230 * s, top - 120 * s + wave)
    hr = (x + 230 * s, top - 120 * s - wave)
    props = {}
    if sparkler:
        def spk(c, hx, hy, s_):
            A.lin(c, [(hx, hy), (hx + 30 * s_, hy - 150 * s_)], 6 * s_, (0.5, 0.5, 0.55))
            sx, sy = hx + 30 * s_, hy - 150 * s_
            rnd = random.Random(int(t * 30))
            for _ in range(16):
                a = rnd.uniform(0, 2 * math.pi)
                d = rnd.uniform(10, 60) * s_
                A.lin(c, [(sx, sy), (sx + math.cos(a) * d, sy + math.sin(a) * d)], 3 * s_, (1, 0.9, 0.5), 0.9)
            A.circle(c, sx, sy, 10 * s_)
            A.rgb(c, (1, 1, 0.85))
            c.fill()
        props["prop_r"] = spk
    P = A.needy(c, x, y, s, kind="proud", hand_l=hl, hand_r=hr, bob=bob, tilt=tilt, shadow=False, **props)
    A.HOOD, A.HOOD_SH, A.HOOD_LT = keep
    hx, hy = P["head"]
    laugh_mouth(c, hx, hy, P["r"], tilt, 0.6 + 0.4 * abs(math.sin(t * 14 + ph)))
    # party hat on top of the head
    ax, ay = hx + math.sin(tilt) * P["r"] * 0.92, hy - math.cos(tilt) * P["r"] * 0.92
    party_hat(c, ax, ay, s * 0.95, tilt + hat[2], hat[0], hat[1])


# ---------------------------------------------------------------- inside

def room_surface():
    return NY.room_surface()


def lying_needy(c, t, look, kind, phone_up=True):
    """Slumped on the sofa like the reference: head propped on the pillow, body sagging diagonally into the seat,
    one foot up on the armrest, the other leg hanging to the floor. Phone held up at eye level in front of his
    face, eyes on it, worn out (heavy lids, red bags, mouth turned down); its cold light on his face."""
    cr, sr = math.cos(LIE_ROT), math.sin(LIE_ROT)

    def to_world(lx, ly):
        return LIE_FEET[0] + lx * cr - ly * sr, LIE_FEET[1] + lx * sr + ly * cr

    def to_local(wx, wy):
        dx, dy = wx - LIE_FEET[0], wy - LIE_FEET[1]
        return dx * cr + dy * sr, -dx * sr + dy * cr

    P0 = A.body_points(0, 0, S)
    hx, hy = to_world(*P0["head"])
    r = P0["r"]
    breath = 2.0 * math.sin(t * 1.6)
    hy += breath * 0.5
    flick = 3 * max(0.0, math.sin(t * 2.3)) ** 8   # a thumb flick every ~2.7 s
    ph = (hx + r * 1.55, hy - r * 0.42 - flick)    # phone centre: in front of his face, at eye level
    hand = (ph[0] - 2, ph[1] + 42)
    # legs: one foot up on the armrest, the other hanging off the seat to the floor
    hip = to_world(0, P0["hip"])
    A.lin(c, [hip, (hip[0] + 150, hip[1] - 52), LEG_UP], 9 * S)
    A._shoe(c, LEG_UP[0], LEG_UP[1], S, 1)
    A.lin(c, [hip, (hip[0] + 120, hip[1] + 40), LEG_DOWN], 9 * S)
    A._shoe(c, LEG_DOWN[0], LEG_DOWN[1], S, 1)
    c.save()
    c.translate(*LIE_FEET)
    c.rotate(LIE_ROT)
    A.needy(c, 0, 0, S, kind=kind, look=look, hand_l=to_local(*hand), hand_r=REST_R,
            shadow=False, head_on=False, legs=False, bob=breath, bends={-1: BEND})
    c.restore()
    blink = 1.0 if any(b <= t < b + 0.22 for b in (1.4, 4.9)) else 0.0   # slow, heavy blinks
    A.head(c, hx, hy, r, kind, look, 0.10, blink)
    # the screen's light on his face
    c.save()
    A.circle(c, hx, hy, r)
    c.clip()
    g = cairo.RadialGradient(ph[0], ph[1], 10, ph[0], ph[1], r * 2.2)
    g.add_color_stop_rgba(0, 0.65, 0.85, 1.0, 0.28)
    g.add_color_stop_rgba(1, 0.65, 0.85, 1.0, 0)
    c.set_source(g)
    c.paint()
    c.restore()
    # the phone, tilted toward his face: we see its back and the glow round its edge
    c.save()
    c.translate(*ph)
    c.rotate(-0.2)
    g = cairo.RadialGradient(0, 40, 5, 0, 40, 110)
    g.add_color_stop_rgba(0, 0.7, 0.88, 1.0, 0.35)
    g.add_color_stop_rgba(1, 0.7, 0.88, 1.0, 0)
    c.set_source(g)
    A.circle(c, 0, 40, 110)
    c.fill()
    A.rrect(c, -24, -46, 48, 92, 11)
    A.fill_stroke(c, (0.12, 0.12, 0.16), 6)
    A.circle(c, -10, -32, 5)
    A.rgb(c, (0.3, 0.3, 0.36))
    c.fill()
    c.restore()
    # thumb on the edge of the phone (the hand dot, redrawn over the phone)
    A.circle(c, hand[0] - 2, hand[1] - 16, 10)
    A.rgb(c, A.INK)
    c.fill()


def sitting_needy(c, t):
    p = dict(kind="tired", look=(0.55, 0.65))
    P0 = A.body_points(SIT_X, SIT_FEET[1], S)
    top = P0["top"]
    hand_l = (SIT_X - 120, SEAT_Y + 50)
    hand_r = (SIT_X + 120, SEAT_Y + 52)
    blow = None
    g0, g1, g2, g3 = GAG, GAG + 0.45, GAG + 0.6, GAG + 1.55
    hx, hy = P0["head"]
    mouth = (hx + P0["r"] * 0.06, hy + P0["r"] * 0.46)
    if g0 - 0.2 <= t < g0:
        hand_r = lerp2(hand_r, (BLOWER_SEAT[0] + 22, BLOWER_SEAT[1] + 8), ease((t - g0 + 0.2) / 0.2))
        blow = ("seat",)
    elif g0 <= t < g1:
        k = ease((t - g0) / (g1 - g0))
        bx, by = lerp2(BLOWER_SEAT, mouth, k)
        blow = ("air", bx, by, lerp(0.0, -0.1, k), 0.0)
        hand_r = (bx + 22, by + 10)
    elif g1 <= t < g3:
        # one weak blow: it unrolls half way and droops
        e = 0.45 * ease(clamp((t - g2) / 0.3)) * (1 - 0.35 * ease(clamp((t - g2 - 0.5) / 0.4)))
        droop = 0.95 * ease(clamp((t - g2 - 0.35) / 0.5))
        blow = ("air", mouth[0], mouth[1], -0.1 + droop, e)
        hand_r = (mouth[0] + 22, mouth[1] + 10)
    elif g3 <= t < g3 + 0.45:
        k = ease((t - g3) / 0.45)
        bx, by = lerp2(mouth, BLOWER_SEAT, k)
        blow = ("air", bx, by, lerp(0.85, 0.0, k), 0.0)
        hand_r = (bx + 22, by + 10)
    else:
        blow = ("seat",)
    if GAG <= t < g3 + 0.45:
        p["look"] = (0.2, 0.2)
    # sitting legs: short thighs splayed toward us, shins down to the floor
    hip = P0["hip"]
    for side in (-1, 1):
        kx = SIT_X + side * 92
        A.lin(c, [(SIT_X + side * 40, hip - 8), (kx, hip + 30), (kx - side * 6, 1592)], 9 * S)
        A._shoe(c, kx - side * 6, 1592, S, side)
    A.needy(c, SIT_X, SIT_FEET[1], S, kind=p["kind"], look=p["look"], hand_l=hand_l, hand_r=hand_r,
            bob=1.5 * math.sin(t * 1.7), shadow=False, legs=False,
            blink=1.0 if any(b <= t < b + 0.12 for b in (11.3, 13.9)) else 0.0)
    if blow[0] == "seat":
        NY.blower(c, BLOWER_SEAT[0], BLOWER_SEAT[1], 0.75, 0.0, 0.0)
    else:
        NY.blower(c, blow[1], blow[2], 0.75, blow[3], blow[4])
    return P0


CLK = (-275.0, 905.0)   # the digital clock on the wall, above the sofa, left of the window
CLK_W, CLK_H = 300.0, 150.0
LED = (1.0, 0.20, 0.16)
_SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc",
        "7": "abc", "8": "abcdefg", "9": "abcdfg"}


def _seven(c, x, y, w, h, ch, on_a, off_a):
    """One seven-segment digit, top-left (x, y); unlit segments faintly visible as on a real LED clock."""
    th = w * 0.17
    segs = {"a": (x + th * 0.6, y, w - th * 1.2, th), "g": (x + th * 0.6, y + h / 2 - th / 2, w - th * 1.2, th),
            "d": (x + th * 0.6, y + h - th, w - th * 1.2, th),
            "f": (x, y + th * 0.6, th, h / 2 - th * 0.9), "b": (x + w - th, y + th * 0.6, th, h / 2 - th * 0.9),
            "e": (x, y + h / 2 + th * 0.3, th, h / 2 - th * 0.9), "c": (x + w - th, y + h / 2 + th * 0.3, th, h / 2 - th * 0.9)}
    lit = _SEG.get(ch, "")
    c.save()
    c.translate(x, y + h)
    c.transform(cairo.Matrix(1, 0, -0.08, 1, 0, 0))   # LED digits lean a little (the whole digit)
    c.translate(-x, -y - h)
    for k, (sx, sy, sw, sh) in segs.items():
        A.rrect(c, sx, sy, sw, sh, min(sw, sh) / 2)
        A.rgb(c, LED, on_a if k in lit else off_a)
        c.fill()
    c.restore()


def wall_clock(c, t):
    after = t >= FLIP
    # blinks for a second at midnight, like a clock alarm
    on = 1.0 if not (FLIP <= t < FLIP + 1.2) or (t - FLIP) % 0.3 < 0.18 else 0.25
    x0, y0 = CLK[0] - CLK_W / 2, CLK[1] - CLK_H / 2
    # its red glow on the wall
    g = cairo.RadialGradient(CLK[0], CLK[1], 20, CLK[0], CLK[1], 300)
    g.add_color_stop_rgba(0, *LED, 0.20 * on)
    g.add_color_stop_rgba(1, *LED, 0)
    A.circle(c, CLK[0], CLK[1], 300)
    c.set_source(g)
    c.fill()
    # soft contact shadow, case, screen
    A.rrect(c, x0 + 6, y0 + 12, CLK_W, CLK_H, 26)
    A.rgb(c, (0, 0, 0), 0.30)
    c.fill()
    A.rrect(c, x0, y0, CLK_W, CLK_H, 26)
    A.fill_stroke(c, (0.09, 0.08, 0.09), 6, (0.03, 0.03, 0.04))
    A.rrect(c, x0 + 16, y0 + 14, CLK_W - 32, CLK_H - 28, 14)
    A.rgb(c, (0.05, 0.02, 0.03))
    c.fill()
    digits = "0000" if after else "2359"
    dw, dh, gap = 46.0, 82.0, 12.0
    xs = CLK[0] - (4 * dw + 3 * gap + 22) / 2
    yd = y0 + 24
    for i, ch in enumerate(digits):
        _seven(c, xs, yd, dw, dh, ch, 0.95 * on, 0.07)
        xs += dw + gap + (22 if i == 1 else 0)
        if i == 1:   # the colon blinks every second
            colon = (t % 1.0) < 0.55 or after
            for cy in (yd + dh * 0.3, yd + dh * 0.7):
                A.circle(c, xs - gap / 2 - 11, cy, 5)
                A.rgb(c, LED, (0.95 * on if colon else 0.07))
                c.fill()
    A.font(c, 19)
    txt = "THU 01 JAN 2027" if after else "WED 31 DEC 2026"
    ext = c.text_extents(txt)
    c.move_to(CLK[0] - ext.x_advance / 2, y0 + CLK_H - 22)
    c.text_path(txt)
    A.rgb(c, LED, 0.8 * on)
    c.fill()
    # a glint on the glass
    c.save()
    A.rrect(c, x0 + 16, y0 + 14, CLK_W - 32, CLK_H - 28, 14)
    c.clip()
    c.move_to(x0 + 40, y0 + 14)
    c.line_to(x0 + 90, y0 + 14)
    c.line_to(x0 + 40, y0 + CLK_H - 14)
    c.line_to(x0 - 10, y0 + CLK_H - 14)
    c.close_path()
    A.rgb(c, (1, 1, 1), 0.05)
    c.fill()
    c.restore()


def window_fireworks(c, t):
    c.save()
    c.rectangle(-40, 740, 290, 360)
    c.clip()
    for t0, u, v, ci, sz in WIN_BURSTS:
        burst(c, -20 + u * 250, 770 + v * 170, 70 * sz, t - t0, FIRE_COLS[ci])
    c.restore()


def draw_inside(c, t):
    c.save()
    c.translate(A.WX0, A.WY0)
    c.scale(1 / A.ROOM_SCALE, 1 / A.ROOM_SCALE)
    c.set_source_surface(room_surface(), 0, 0)
    c.paint()
    c.restore()
    window_fireworks(c, t)
    wall_clock(c, t)
    sofa(c)
    if t < T_OUT:
        pillow(c)
        kind = "tired"
        if T_IN2 + 0.4 <= t < T_IN2 + 1.3:
            kind = "tired_open"                  # the bangs make him open his eyes a bit; still miserable
        lying_needy(c, t, (1.0, -0.1), kind)     # eyes on the phone
    else:
        sitting_needy(c, t)
    tv(c, t)
    fl = flash(t, WIN_BURSTS + [b for b in ALL_A if b[0] < T_IN2 - 0.3])
    if fl:
        c.rectangle(A.WX0, A.WY0, A.WX1 - A.WX0, A.WY1 - A.WY0)
        A.rgb(c, fl[0], 0.08 * fl[1])
        c.fill()


def clock_mix(t):
    """0 = the sofa shot, 1 = pushed in on the wall clock (end of the countdown and midnight)."""
    if t < T_CARD - 0.2 or t >= T_OUT:
        return 0.0
    if t < T_IN2:
        return ease(clamp((t - T_CARD + 0.2) / 0.55))
    return 1 - ease(clamp((t - T_IN2) / 0.55))


def inside_cam(t):
    if t < T_OUT:
        k = clamp(t / T_CARD) if t < T_CARD else clamp((t - T_IN2) / (T_OUT - T_IN2))
        base = (-100.0, 1250.0, 1.3 + 0.05 * k)
        clock = (CLK[0] - 20, CLK[1] + 90, 2.15 + 0.10 * clamp((t - T_CARD) / (T_IN2 - T_CARD)))
        m = clock_mix(t)
        return lerp(base[0], clock[0], m), lerp(base[1], clock[1], m), lerp(base[2], clock[2], m)
    if t < GAG + 1.9:
        k = clamp((t - T_IN3) / (GAG + 1.9 - T_IN3))
        return -70, 1240, 1.3 + 0.06 * k
    k = ease(clamp((t - GAG - 1.9) / (DUR - GAG - 1.9)))
    return lerp(-70, SIT_X + 20, k), lerp(1240, 1110, k), 1.36 + 0.32 * k


# ---------------------------------------------------------------- outside

def draw_outside(c, t):
    k = t - T_OUT
    z = 1.0 + 0.04 * k / (T_IN3 - T_OUT)
    c.save()
    c.translate(540, 960)
    c.scale(z, z)
    c.translate(-540, -960)
    c.rectangle(-100, -100, W + 200, H + 200)
    c.set_source(A.grad(0, 0, 0, 1300, [(0, (0.03, 0.04, 0.12)), (1, (0.10, 0.11, 0.26))]))
    c.fill()
    rnd = random.Random(2)
    for _ in range(70):
        A.circle(c, rnd.uniform(0, W), rnd.uniform(250, 1100), rnd.uniform(1.5, 3.5))
        A.rgb(c, (1, 1, 0.9), rnd.uniform(0.3, 0.8) * (0.7 + 0.3 * math.sin(t * 3 + rnd.random() * 6)))
        c.fill()
    A.circle(c, 900, 360, 56)
    A.rgb(c, (1, 0.97, 0.85))
    c.fill()
    A.circle(c, 924, 344, 48)
    A.rgb(c, (0.04, 0.05, 0.14))
    c.fill()
    for t0, u, v, ci, sz in SKY_BURSTS:
        burst(c, 130 + u * 820, 480 + v * 230, 125 * sz, t - t0, FIRE_COLS[ci])
    # lawn
    c.rectangle(-100, 1230, W + 200, 900)
    c.set_source(A.grad(0, 1230, 0, 1920, [(0, (0.10, 0.22, 0.13)), (1, (0.05, 0.12, 0.07))]))
    c.fill()
    # house
    A.rrect(c, 250, 760, 580, 500, 8)
    A.fill_stroke(c, (0.80, 0.66, 0.48), 8)
    for row in range(8):
        y = 790 + row * 58
        off = 40 if row % 2 else 0
        for x in range(260 + off, 820, 120):
            A.rrect(c, x, y, 100, 40, 6)
            A.rgb(c, (0.72, 0.58, 0.41), 0.6)
            c.fill()
    c.new_path()
    c.move_to(200, 790)
    c.line_to(540, 560)
    c.line_to(880, 790)
    c.close_path()
    A.fill_stroke(c, (0.45, 0.18, 0.14), 8)
    c.rectangle(700, 600, 70, 120)
    A.fill_stroke(c, (0.45, 0.18, 0.14), 8)
    # door
    A.rrect(c, 600, 1050, 130, 210, 10)
    A.fill_stroke(c, (0.36, 0.20, 0.12), 8)
    A.circle(c, 705, 1160, 9)
    A.rgb(c, (1, 0.83, 0.22))
    c.fill()
    # the lit window: him inside, bored
    wx, wy, ww, wh = 300, 880, 220, 180
    c.rectangle(wx, wy, ww, wh)
    c.set_source(A.grad(0, wy, 0, wy + wh, [(0, (1.0, 0.86, 0.5)), (1, (0.95, 0.72, 0.35))]))
    c.fill()
    c.save()
    c.rectangle(wx, wy, ww, wh)
    c.clip()
    c.rectangle(wx + ww / 2 - 48, wy + 120, 96, 120)
    A.fill_stroke(c, A.HOOD, 6)
    A.head(c, wx + ww / 2, wy + 88, 52, "tired", (0.0, 0.3))
    c.restore()
    c.rectangle(wx, wy, ww, wh)
    A.stroke(c, 10, (0.95, 0.92, 0.85))
    A.lin(c, [(wx + ww / 2, wy), (wx + ww / 2, wy + 34)], 8, (0.95, 0.92, 0.85))
    # fence
    for x in range(-20, W + 40, 78):
        c.new_path()
        c.move_to(x, 1330)
        c.line_to(x, 1210)
        c.line_to(x + 26, 1182)
        c.line_to(x + 52, 1210)
        c.line_to(x + 52, 1330)
        c.close_path()
        A.fill_stroke(c, (0.88, 0.86, 0.80), 6)
    c.rectangle(-40, 1240, W + 80, 22)
    A.fill_stroke(c, (0.80, 0.78, 0.72), 6)
    # the neighbours
    neighbour(c, 255, 2240, 1.2, t, ((1.0, 0.55, 0.12), (0.85, 0.38, 0.05), (1.0, 0.72, 0.4)), 0.0,
              ((0.2, 0.6, 1.0), (1, 1, 1), -0.08))
    neighbour(c, 830, 2290, 1.2, t, ((0.22, 0.75, 0.38), (0.12, 0.55, 0.25), (0.45, 0.9, 0.55)), 1.7,
              ((1, 0.35, 0.45), (1, 1, 1), 0.1), sparkler=True)
    c.restore()
    if t >= T_OUT:
        A.confetti(c, t, T_OUT - 0.6, seed=5, n=80)


# ---------------------------------------------------------------- the clock card

# ---------------------------------------------------------------- text

SUBS = [(l, L[l]["start"], L[l]["end"], L[l]["text"]) for l in ("three", "two", "one", "hny")]


def draw_subtitle(c, t):
    for i, (l, t0, t1, txt) in enumerate(SUBS):
        nxt = SUBS[i + 1][1] if i + 1 < len(SUBS) else T_IN2
        if t0 - 0.02 <= t < min(t1 + 0.1, nxt):
            sc = 1 + 0.12 * (1 - clamp((t - t0) / 0.1))
            # on the clock shot the line sits on the wall just under the clock, clear of him
            cx, cy, z = inside_cam(t)
            y = lerp(1430, 960 + (CLK[1] + CLK_H / 2 + 80 - cy) * z, clock_mix(t))
            c.save()
            c.translate(540, y)
            c.scale(sc, sc)
            text_shadowed(c, txt, 0, 0, 74, (1, 1, 1), outline=6, shadow=8)
            c.restore()
            return


def pill(c, txt, y, size, col_txt, t0, t, bg=(0.17, 0.08, 0.16)):
    sc = pop(t, t0, 0.24, 0.12) if t >= t0 else 0
    if sc <= 0.01:
        return
    c.save()
    c.translate(540, y)
    c.scale(sc, sc)
    A.font(c, size)
    w = c.text_extents(txt).x_advance + size * 1.1
    h = size * 1.5
    A.rrect(c, -w / 2, -h / 2, w, h, h / 2)
    A.rgb(c, bg, 0.92)
    c.fill()
    ext = c.text_extents(txt)
    c.move_to(-ext.x_advance / 2, size * 0.36)
    c.text_path(txt)
    A.rgb(c, col_txt)
    c.fill()
    c.restore()


def draw_labels(c, t):
    pill(c, "MY NEW YEAR", 150, 62, A.YELLOW, -0.2, t)
    if T_OUT <= t < T_IN3:
        pill(c, "THE NEIGHBOURS", 262, 46, (1, 1, 1), T_OUT + 0.05, t)
    elif t >= T_IN3:
        pill(c, "ME", 262, 46, (1, 1, 1), T_IN3 + 0.05, t)


# ---------------------------------------------------------------- frame

def frame(t):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(s)
    if T_OUT <= t < T_IN3:
        draw_outside(c, t)
        c.set_source_surface(vignette(), 0, 0)
        c.paint()
    else:
        cx, cy, z = inside_cam(t)
        c.save()
        c.translate(W / 2, H / 2)
        c.scale(z, z)
        c.translate(-cx, -cy)
        draw_inside(c, t)
        c.restore()
        c.set_source_surface(vignette(), 0, 0)
        c.paint()
    draw_labels(c, t)
    draw_subtitle(c, t)
    if t >= FADE[0]:
        c.rectangle(0, 0, W, H)
        A.rgb(c, (0, 0, 0), ease(clamp((t - FADE[0]) / (FADE[1] - FADE[0] - 0.1))))
        c.fill()
    s.flush()
    return s


def still(ts):
    os.makedirs(os.path.join(BUILD, "stills"), exist_ok=True)
    for t in ts:
        fn = os.path.join(BUILD, "stills", f"t{t:05.2f}.png")
        frame(t).write_to_png(fn)
        print(fn)


def sheet(ts=None):
    from PIL import Image
    ts = ts or [0.0, 0.8, 1.6, 2.3, 2.9, 3.1, 3.5, 4.1, 4.6, 5.4, 6.1, 6.8, 7.6, 8.6, 9.8, 10.5, 11.4, 12.1, 12.7,
                13.3, 14.0, 14.9]
    ims = []
    for t in ts:
        s = frame(t)
        arr = np.ndarray((H, W, 4), np.uint8, s.get_data(), strides=(s.get_stride(), 4, 1))[:, :, [2, 1, 0]]
        ims.append(Image.fromarray(arr.copy()).resize((270, 480)))
    cols = 11
    rows = (len(ims) + cols - 1) // cols
    sh = Image.new("RGB", (cols * 270, rows * 480))
    for i, im in enumerate(ims):
        sh.paste(im, ((i % cols) * 270, (i // cols) * 480))
    fn = os.path.join(BUILD, "sheet.png")
    sh.save(fn)
    print(fn)


def video():
    out = os.path.join(BUILD, "video.mp4")
    n = int(round(DUR * FPS))
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                          "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(bytes(frame(i / FPS).get_data()))
    p.stdin.close()
    p.wait()
    print(out)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "still":
        still([float(x) for x in sys.argv[2:]])
    elif cmd == "sheet":
        sheet([float(x) for x in sys.argv[2:]] or None)
    elif cmd == "video":
        video()
