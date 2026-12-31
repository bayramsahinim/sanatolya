"""Picture for "Me on New Year's Eve" (owner's idea, 31 Dec 2026): 23:59:57, Just Needy is working at his desk, a
Santa hat and a party blower next to him. "Three! Two! One!": he rushes the hat on and the blower in. 00:00:00:
he blows it, confetti, fireworks in the window, HAPPY NEW YEAR 2027. 00:00:01: everything off in a blink, "Okay.",
back to work. The last frames match the first (hat and blower back on the desk, typing) so the Short loops.

Same look as the How-to videos: the warm blurred room (window at night here), the blue tube-body Just Needy,
Poppins titles, a plum pill on top (the clock, like the STEP badge).

usage: python -m episodes.new_year.render still 0.5 3.5 ...  -> build/new_year/stills/
       python -m episodes.new_year.render sheet              -> build/new_year/sheet.png
       python -m episodes.new_year.render video              -> build/new_year/video.mp4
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
from episodes.how_to_deodorant.render import (W, H, FPS, clamp, ease, ramp, pop, lerp, lerp2, text_shadowed,
                                              vignette)

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUILD = os.path.join(ROOT, "build", "new_year")
TM = json.load(open(os.path.join(BUILD, "timing.json")))
DUR = TM["duration"]
L = TM["lines"]

YEAR = "2027"
M = 3.35            # 00:00:00
S1 = 5.7            # 00:00:01: party over
SEC = [(0.0, "23:59:57"), (1.1, "23:59:58"), (2.2, "23:59:59"), (M, "00:00:00"), (S1, "00:00:01"),
       (S1 + 1.0, "00:00:02"), (S1 + 2.0, "00:00:03")]

FX, FY = A.FEET
P0 = A.body_points(FX, FY)
TOP = P0["top"]
HX, HY = P0["head"]
R0 = P0["r"]
DESK_Y = 1305       # back edge of the desk top
DESK_F = 1362       # front edge
KEY_L = (FX - 72, 1333)
KEY_R = (FX + 72, 1333)
HAT_DESK = (FX - 268, DESK_Y + 28)      # hat standing on the desk (base centre)
HAT_HEAD = (HX + 8, HY - R0 * 0.80)    # hat on the head (base centre)
HORN_DESK = (FX + 182, DESK_Y + 30)    # blower lying on the desk (mouthpiece end)
MOUTH = (HX + R0 * 0.06, HY + R0 * 0.46)
HAT_S = 0.9
HORN_ROT = -0.58  # blown up and to the right, over the monitor

# beats
HAT_GRAB, HAT_ON = 0.22, 0.86
HORN_GRAB, HORN_ON = 1.05, 1.72
INHALE = 2.45
BLOW = (M, M + 0.55)
SHOUT = L["hny"]["start"]
OFF = (S1, S1 + 0.24)  # hat + blower back on the desk
TYPE_AGAIN = S1 + 0.3


# ---------------------------------------------------------------- props

RED = (0.86, 0.11, 0.14)
RED_SH = (0.62, 0.05, 0.09)


def santa_hat(c, x, y, s=1.0, rot=0.0):
    """Santa hat, base centre at (x, y), pointing up, tip flopped to the left (away from him on the desk)."""
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(-s, s)
    bw = 116
    c.new_path()
    c.move_to(-bw + 14, -16)
    c.curve_to(-78, -118, -10, -168, 70, -160)
    c.curve_to(120, -156, 150, -120, 150, -84)
    c.curve_to(128, -112, 96, -118, 74, -104)
    c.curve_to(98, -70, bw - 10, -40, bw - 14, -16)
    c.close_path()
    path = c.copy_path()
    A.rgb(c, RED)
    c.fill_preserve()
    c.save()
    c.clip()
    c.new_path()
    c.move_to(30, -150)
    c.curve_to(70, -100, 100, -50, bw, -10)
    c.line_to(bw + 40, -10)
    c.line_to(bw + 40, -170)
    c.close_path()
    A.rgb(c, RED_SH, 0.8)
    c.fill()
    c.new_path()
    c.move_to(-70, -40)
    c.curve_to(-60, -90, -30, -130, 10, -146)
    A.stroke(c, 12, (1, 0.45, 0.45), 0.5)
    c.restore()
    c.new_path()
    c.append_path(path)
    A.stroke(c, 7)
    # fur band
    A.rrect(c, -bw, -34, bw * 2, 50, 25)
    A.fill_stroke(c, (0.98, 0.97, 0.95), 7)
    for k in range(-4, 5):
        A.circle(c, k * 25, -9 + (k % 2) * 4, 5)
        A.rgb(c, (0.85, 0.84, 0.86))
        c.fill()
    # pompom
    A.circle(c, 150, -80, 28)
    A.fill_stroke(c, (0.98, 0.97, 0.95), 7)
    c.restore()


def blower(c, x, y, s=1.0, rot=0.0, e=0.0):
    """Party blower: mouthpiece at (x, y) pointing along rot; e = 0 rolled up, 1 fully blown out."""
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    A.rrect(c, -6, -10, 50, 20, 8)
    A.fill_stroke(c, (1, 0.83, 0.22), 6)
    L0 = 44
    Ln = L0 + e * 290
    w = 30
    # tube
    if Ln > L0 + 2:
        c.rectangle(L0, -w / 2, Ln - L0, w)
        A.rgb(c, (0.2, 0.6, 1.0))
        c.fill()
        c.save()
        c.rectangle(L0, -w / 2, Ln - L0, w)
        c.clip()
        k = L0 - 30
        i = 0
        while k < Ln + 30:
            c.new_path()
            c.move_to(k, w)
            c.line_to(k + 18, w)
            c.line_to(k + 48, -w)
            c.line_to(k + 30, -w)
            c.close_path()
            A.rgb(c, (1, 0.35, 0.35) if i % 2 else (1, 1, 1))
            c.fill()
            k += 36
            i += 1
        c.restore()
        c.rectangle(L0, -w / 2, Ln - L0, w)
        A.stroke(c, 6)
    # coil at the end (shrinks as it blows out)
    rc = 8 + (1 - e) * 26
    c.new_path()
    for j in range(80):
        a = j / 79 * (2.2 * math.pi) * (1 - 0.6 * e)
        rr = rc * (1 - j / 110)
        px, py = Ln + math.sin(a) * rr, -rc + math.cos(a) * rr + rc * 0.0
        py = py + rc - w / 2 + 2 if True else py
        (c.move_to if j == 0 else c.line_to)(px, py)
    A.stroke(c, w * 0.75, (0.2, 0.6, 1.0))
    c.new_path()
    for j in range(80):
        a = j / 79 * (2.2 * math.pi) * (1 - 0.6 * e)
        rr = rc * (1 - j / 110)
        px, py = Ln + math.sin(a) * rr, math.cos(a) * rr - w / 2 + 2
        (c.move_to if j == 0 else c.line_to)(px, py)
    A.stroke(c, 5, (1, 0.35, 0.35))
    c.restore()


def desk(c):
    x0, x1 = FX - 430, FX + 560
    # top surface (slight perspective)
    c.new_path()
    c.move_to(x0 + 16, DESK_Y)
    c.line_to(x1 - 16, DESK_Y)
    c.line_to(x1, DESK_F)
    c.line_to(x0, DESK_F)
    c.close_path()
    c.set_source(A.grad(0, DESK_Y, 0, DESK_F, [(0, (0.62, 0.43, 0.26)), (1, (0.76, 0.55, 0.34))]))
    c.fill_preserve()
    A.stroke(c, 7)
    # front panel
    c.rectangle(x0, DESK_F, x1 - x0, 30)
    A.fill_stroke(c, (0.55, 0.37, 0.21), 7)
    c.rectangle(x0, DESK_F + 30, x1 - x0, 900)
    c.set_source(A.grad(0, DESK_F, 0, DESK_F + 700, [(0, (0.46, 0.30, 0.17)), (1, (0.30, 0.19, 0.10))]))
    c.fill_preserve()
    A.stroke(c, 7)
    for gx in (FX - 160, FX + 290):
        A.rrect(c, gx - 70, DESK_F + 120, 140, 18, 9)
        A.rgb(c, (0.22, 0.13, 0.07), 0.7)
        c.fill()


def keyboard(c):
    A.rrect(c, FX - 148, DESK_Y + 10, 296, 38, 10)
    A.fill_stroke(c, (0.20, 0.20, 0.25), 6)
    for row in range(2):
        for k in range(10):
            c.rectangle(FX - 134 + k * 27.7, DESK_Y + 17 + row * 14, 22, 9)
            A.rgb(c, (0.55, 0.56, 0.64))
            c.fill()


def monitor(c, t):
    bx = FX + 352
    A.ellipse(c, bx, DESK_Y + 22, 70, 12)
    A.fill_stroke(c, (0.16, 0.16, 0.2), 6)
    c.rectangle(bx - 14, DESK_Y - 70, 28, 92)
    A.fill_stroke(c, (0.16, 0.16, 0.2), 6)
    pts = [(FX + 228, 1032), (FX + 470, 1000), (FX + 470, 1252), (FX + 228, 1244)]
    c.new_path()
    for i, p in enumerate(pts):
        (c.move_to if i == 0 else c.line_to)(*p)
    c.close_path()
    A.fill_stroke(c, (0.10, 0.10, 0.13), 7)
    inner = [(FX + 244, 1048), (FX + 456, 1020), (FX + 456, 1236), (FX + 244, 1230)]
    c.new_path()
    for i, p in enumerate(inner):
        (c.move_to if i == 0 else c.line_to)(*p)
    c.close_path()
    c.set_source(A.grad(0, 1020, 0, 1236, [(0, (0.80, 0.90, 1.0)), (1, (0.64, 0.80, 0.98))]))
    c.fill_preserve()
    c.save()
    c.clip()
    # a spreadsheet: rows of cells, one row filling in while he types
    rnd = random.Random(3)
    for r_ in range(9):
        y = 1050 + r_ * 21
        for k in range(4):
            x = FX + 252 + k * 52
            wcell = rnd.uniform(20, 42)
            if r_ == 8 and k * 0.5 > (t * 1.3) % 2.5:
                continue
            c.rectangle(x, y - (x - FX - 244) * 0.13, wcell, 8)
            A.rgb(c, [(0.2, 0.4, 0.8), (0.3, 0.6, 0.35), (0.25, 0.3, 0.45), (0.85, 0.4, 0.3)][(k + r_) % 4], 0.8)
            c.fill()
    c.restore()


FIRE_COLS = [(1, 0.83, 0.22), (1, 0.4, 0.55), (0.45, 0.85, 1.0), (0.6, 1, 0.5), (1, 1, 1)]
FW_SEG = (16.0, 2.35)   # the real fireworks recording (BigSoundBank 0831) under 00:00:00-00:00:01
_FW_ON = [0.08, 0.64, 0.98, 1.5, 1.9]   # its bangs (episodes.my_new_year.sfx.onsets); bursts go off on them
BURSTS = [(M + o, x, y, k) for o, (x, y, k) in zip(_FW_ON, ((50, 810, 0), (190, 790, 1), (110, 860, 2),
                                                             (220, 840, 3), (30, 780, 4)))]


def fireworks(c, t):
    if not (M <= t < S1):
        return
    c.save()
    c.rectangle(-40, 740, 290, 360)
    c.clip()
    for t0, x, y, i in BURSTS:
        k = t - t0
        if not 0 <= k < 1.1:
            continue
        rr = 22 + 85 * ease(clamp(k / 0.6))
        a = 1 - clamp((k - 0.3) / 0.8)
        col = FIRE_COLS[i % len(FIRE_COLS)]
        A.circle(c, x, y, rr * 1.3)
        g = cairo.RadialGradient(x, y, 0, x, y, rr * 1.3)
        g.add_color_stop_rgba(0, col[0], col[1], col[2], 0.35 * a)
        g.add_color_stop_rgba(1, col[0], col[1], col[2], 0)
        c.set_source(g)
        c.fill()
        for j in range(14):
            ang = j / 14 * 2 * math.pi + i
            px, py = x + math.cos(ang) * rr, y + math.sin(ang) * rr + k * k * 30
            A.circle(c, px, py, 5)
            A.rgb(c, col, a)
            c.fill()
            A.lin(c, [(x + math.cos(ang) * rr * 0.55, y + math.sin(ang) * rr * 0.55), (px, py)], 3, col, a * 0.6)
    c.restore()


# ---------------------------------------------------------------- the room

_ROOM_SURF = None
_KEEP = []


def room_surface():
    global _ROOM_SURF
    if _ROOM_SURF is None:
        cache = os.path.join(BUILD, "room_night.npy")
        if os.path.exists(cache):
            room = np.load(cache)
        else:
            A.NIGHT = True
            room = A.render_room()
            A.NIGHT = False
            np.save(cache, room)
        h, w = room.shape[:2]
        bgra = np.empty((h, w, 4), np.uint8)
        bgra[:, :, 0], bgra[:, :, 1], bgra[:, :, 2], bgra[:, :, 3] = room[:, :, 2], room[:, :, 1], room[:, :, 0], 255
        _ROOM_SURF = cairo.ImageSurface.create_for_data(memoryview(bgra), cairo.FORMAT_RGB24, w, h)
        _KEEP.append(bgra)
    return _ROOM_SURF


# ---------------------------------------------------------------- animation

def shots(t):
    if t < M:
        return FX + 20, 1130, 1.32 + 0.06 * t / M
    if t < S1:
        k = t - M
        return FX + 60, 1062, 1.46 + 0.04 * k / (S1 - M)
    k = ease(clamp((t - S1) / (DUR - S1)))
    return FX + 20, 1130 - 18 * k, 1.32 + 0.07 * k  # slow push-in while he works


def shake(t):
    if M <= t < M + 0.4:
        k = (t - M) / 0.4
        a = 9 * (1 - k)
        return a * math.sin(t * 90), a * math.cos(t * 77)
    return 0.0, 0.0


def arc(p, q, k, lift):
    x, y = lerp2(p, q, ease(k))
    return x, y - math.sin(math.pi * k) * lift


def typing(side, t):
    base = KEY_L if side < 0 else KEY_R
    ph = t * 22 + (0 if side < 0 else 1.9)
    return base[0] + side * 8 * math.sin(t * 3.1 + side), base[1] - 9 * abs(math.sin(ph))


def pose(t):
    p = dict(kind="deadpan", look=(0.55, 0.15), bob=0.0, squash=1.0, hat=("desk", 0.0), horn=("desk", 0.0, 0.0))
    hand_l, hand_r = typing(-1, t), typing(1, t)
    # --- the countdown: wide eyes, look up at the clock
    if 0.08 <= t < M:
        p["kind"] = "wide"
        p["look"] = (0.0, -1.0) if t < 0.3 or 2.0 < t else (-0.4, -0.3)
    # hat: grab from the desk, arc onto the head
    if HAT_GRAB - 0.15 <= t < HAT_GRAB:
        hand_l = lerp2(typing(-1, t), (HAT_DESK[0] + 60, HAT_DESK[1] - 70), ease((t - HAT_GRAB + 0.15) / 0.15))
    if HAT_GRAB <= t < HAT_ON:
        k = (t - HAT_GRAB) / (HAT_ON - HAT_GRAB)
        hx, hy = arc(HAT_DESK, HAT_HEAD, k, 140)
        p["hat"] = ("air", (hx, hy, lerp(0.0, 0.14, ease(k))))
        hand_l = (hx - 100, hy - 25)
    if t >= HAT_ON and t < OFF[0]:
        p["hat"] = ("head", 0.0)
        if t < HAT_ON + 0.22:
            hand_l = lerp2((HAT_HEAD[0] - 100, HAT_HEAD[1] - 25), typing(-1, t), ease((t - HAT_ON) / 0.22))
    # blower: grab, to the mouth
    if HORN_GRAB - 0.15 <= t < HORN_GRAB:
        hand_r = lerp2(typing(1, t), (HORN_DESK[0] + 24, HORN_DESK[1] - 4), ease((t - HORN_GRAB + 0.15) / 0.15))
    if HORN_GRAB <= t < HORN_ON:
        k = (t - HORN_GRAB) / (HORN_ON - HORN_GRAB)
        hx, hy = arc(HORN_DESK, MOUTH, k, 90)
        p["horn"] = ("air", (hx, hy, lerp(0.0, HORN_ROT, ease(k))), 0.0)
        hand_r = (hx + 26, hy + 12)
    if HORN_ON <= t < OFF[0]:
        e = 0.0
        if BLOW[0] <= t < BLOW[1] + 0.25:
            e = ease(clamp((t - BLOW[0]) / 0.14)) * (1 - ease(clamp((t - BLOW[1]) / 0.25)))
        p["horn"] = ("mouth", (MOUTH[0], MOUTH[1], HORN_ROT), e)
        hand_r = (MOUTH[0] + 26, MOUTH[1] + 12)
    # the inhale before midnight
    if INHALE <= t < M:
        p["kind"] = "shock" if p["horn"][0] != "mouth" else "wide"
        k = (t - INHALE) / (M - INHALE)
        p["bob"] = -14 * ease(k)
        p["squash"] = 1 + 0.04 * ease(k)
    # midnight: blow, then both arms up and shout
    if M <= t < S1:
        p["kind"] = "proud"
        p["look"] = (0, 0)
        p["bob"] = -10 - 10 * abs(math.sin((t - M) * 7))
        hand_l = (FX - 228, TOP - 140 + 18 * math.sin((t - M) * 14))
        if t >= SHOUT - 0.12:
            p["kind"] = "shock"
            k = ease(clamp((t - SHOUT + 0.12) / 0.2))
            up = (FX + 232, TOP - 140 + 18 * math.sin((t - M) * 14 + 1.5))
            hand_r = lerp2((MOUTH[0] + 26, MOUTH[1] + 12), up, k)
            p["horn"] = ("hand", (hand_r[0] - 4, hand_r[1] - 18, -1.3 * k + HORN_ROT * (1 - k)), 0.0)
    # 00:00:01: everything back on the desk in a blink, deadpan, back to work
    if t >= OFF[0]:
        p["kind"] = "deadpan"
        p["look"] = (0.55, 0.15)
        k = clamp((t - OFF[0]) / (OFF[1] - OFF[0]))
        if k < 1:
            hx = lerp(HAT_HEAD[0], HAT_DESK[0], 1 - (1 - k) ** 3)  # out to the side first, then down
            hy = lerp(HAT_HEAD[1], HAT_DESK[1], k ** 2)
            p["hat"] = ("air", (hx, hy, 0.14 * (1 - k)))
            ux, uy = (FX + 232, TOP - 140)
            bx, by = lerp2((ux - 4, uy - 18), HORN_DESK, ease(k))
            p["horn"] = ("air", (bx, by, -1.3 * (1 - k)), 0.0)
            hand_l = (hx - 100, hy - 25)
            hand_r = (bx + 26, by + 12)
        elif t < TYPE_AGAIN + 0.15:
            k2 = ease(clamp((t - OFF[1]) / 0.2))
            hand_l = lerp2((HAT_DESK[0] - 100, HAT_DESK[1] - 25), typing(-1, t), k2)
            hand_r = lerp2((HORN_DESK[0] + 26, HORN_DESK[1] + 12), typing(1, t), k2)
    if t < 0.08 or t >= TYPE_AGAIN:
        p["bob"] += 2.5 * math.sin(t * 11)  # little nods while he types
    p["hand_l"], p["hand_r"] = hand_l, hand_r
    return p


def blinking(t):
    for b in (1.9, 6.6, 7.9):
        if b <= t < b + 0.12:
            return 1.0
    return 0.0


# ---------------------------------------------------------------- drawing

def draw_world(c, t):
    c.save()
    c.translate(A.WX0, A.WY0)
    c.scale(1 / A.ROOM_SCALE, 1 / A.ROOM_SCALE)
    c.set_source_surface(room_surface(), 0, 0)
    c.paint()
    c.restore()
    fireworks(c, t)
    p = pose(t)
    monitor(c, t)
    P = A.needy(c, FX, FY, kind=p["kind"], look=p["look"], hand_l=p["hand_l"], hand_r=p["hand_r"], bob=p["bob"],
                blink=blinking(t), squash=p["squash"], shadow=False)
    hx, hy = P["head"]
    # monitor glow on the face
    if t < M or t >= S1:
        c.save()
        A.circle(c, hx, hy, P["r"])
        c.clip()
        g = cairo.RadialGradient(FX + 330, 1130, 50, FX + 330, 1130, 420)
        g.add_color_stop_rgba(0, 0.6, 0.8, 1.0, 0.22)
        g.add_color_stop_rgba(1, 0.6, 0.8, 1.0, 0)
        c.set_source(g)
        c.paint()
        c.restore()
    desk(c)
    keyboard(c)
    # arms over the desk edge: redraw the hands on top so they sit on the keys
    for side, hpos in ((-1, p["hand_l"]), (1, p["hand_r"])):
        if hpos[1] > DESK_Y - 20:
            sx, sy = P["shoulder_l"] if side < 0 else P["shoulder_r"]
            (ex, ey), (qx, qy) = max([A._ik(sx, sy, hpos[0], hpos[1], 125, 125, b) for b in (1, -1)],
                                     key=lambda q: side * q[0][0])
            c.save()
            c.rectangle(-2000, DESK_Y - 30, 5000, 400)
            c.clip()
            A.lin(c, [(sx, sy), (ex, ey), (qx, qy)], 9 * 0.95)
            A.circle(c, qx, qy, 11)
            A.rgb(c, A.INK)
            c.fill()
            c.restore()
    # hat
    hat = p["hat"]
    if hat[0] == "desk":
        santa_hat(c, HAT_DESK[0], HAT_DESK[1], HAT_S, 0.0)
    elif hat[0] == "air":
        santa_hat(c, hat[1][0], hat[1][1], HAT_S, hat[1][2])
    else:
        santa_hat(c, hx + 8, hy - P["r"] * 0.80, HAT_S, 0.14)
    horn = p["horn"]
    if horn[0] == "desk":
        blower(c, HORN_DESK[0], HORN_DESK[1], 0.9, 0.0, 0.0)
    elif horn[0] == "mouth":
        blower(c, hx + P["r"] * 0.06, hy + P["r"] * 0.46, 0.9, HORN_ROT, horn[2])
    else:
        blower(c, horn[1][0], horn[1][1], 0.9, horn[1][2], horn[2])
    # firework light on the room
    if M <= t < S1:
        for t0, x, y, i in BURSTS:
            k = t - t0
            if 0 <= k < 0.5:
                col = FIRE_COLS[i % len(FIRE_COLS)]
                c.rectangle(A.WX0, A.WY0, A.WX1 - A.WX0, A.WY1 - A.WY0)
                A.rgb(c, col, 0.07 * (1 - k / 0.5))
                c.fill()


def clock_text(t):
    s = SEC[0][1]
    for t0, txt in SEC:
        if t >= t0:
            s = txt
    return s


def draw_clock(c, t):
    txt = clock_text(t)
    midnight = M <= t < S1
    size = 92
    slot, cslot = size * 0.66, size * 0.34
    wtot = sum(cslot if ch == ":" else slot for ch in txt)
    t0 = max(t0 for t0, _ in SEC if t >= t0)
    sc = 1 + (0.25 if midnight and t0 == M else 0.08) * math.sin(math.pi * clamp((t - t0) / 0.22))
    c.save()
    c.translate(540, 150)
    c.scale(sc, sc)
    pw, ph = wtot + 76, 126
    A.rrect(c, -pw / 2, -ph / 2, pw, ph, ph / 2)
    A.rgb(c, (0.17, 0.08, 0.16), 0.92)
    c.fill()
    col = A.YELLOW if midnight else (1, 1, 1)
    if t >= M - 1.15 and t < M:
        col = (1, 0.42, 0.42)  # the last second goes red
    x = -wtot / 2
    A.font(c, size)
    for ch in txt:
        w = cslot if ch == ":" else slot
        ext = c.text_extents(ch)
        c.move_to(x + w / 2 - ext.x_advance / 2, size * 0.36)
        c.text_path(ch)
        A.rgb(c, col)
        c.fill()
        x += w
    c.restore()


def fit(c, txt, size, maxw):
    A.font(c, size)
    w = c.text_extents(txt).x_advance
    return size * min(1.0, maxw / w)


def draw_title(c, t):
    if t < M:
        sc = pop(t, -0.2, 0.26, 0.08)
        c.save()
        c.translate(540, 360)
        c.scale(sc, sc)
        text_shadowed(c, "ME ON", 0, -24, 64, (1, 1, 1), outline=6, shadow=9)
        text_shadowed(c, "NEW YEAR'S EVE", 0, 84, fit(c, "NEW YEAR'S EVE", 104, 960), A.YELLOW, outline=7, shadow=10)
        c.restore()
    elif t < S1:
        k1 = pop(t, M, 0.28, 0.2)
        c.save()
        c.translate(540, 305)
        c.scale(k1, k1)
        text_shadowed(c, "HAPPY NEW YEAR!", 0, 0, fit(c, "HAPPY NEW YEAR!", 92, 980), A.YELLOW, outline=7, shadow=10)
        c.restore()
        k2 = pop(t, M + 0.12, 0.3, 0.22)
        c.save()
        c.translate(540, 455)
        c.rotate(-0.04 * math.sin((t - M) * 6))
        c.scale(k2, k2)
        text_shadowed(c, YEAR, 0, 0, 150, (1, 1, 1), outline=9, shadow=12)
        c.restore()


SUBS = [(l, L[l]["start"], min(L[l]["end"], M - 0.17), L[l]["text"]) for l in ("three", "two", "one")] + \
       [("ok", L["ok"]["start"], L["ok"]["end"], L["ok"]["text"])]


def draw_subtitle(c, t):
    for l, t0, t1, txt in SUBS:
        if t0 - 0.02 <= t < t1 + 0.15:
            sc = 1 + 0.12 * (1 - clamp((t - t0) / 0.1))
            c.save()
            c.translate(540, 1470)
            c.scale(sc, sc)
            text_shadowed(c, txt, 0, 0, 74, (1, 1, 1), outline=6, shadow=8)
            c.restore()
            return txt


def frame(t):
    cx, cy, z = shots(t)
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(s)
    dx, dy = shake(t)
    c.save()
    c.translate(W / 2 + dx, H / 2 + dy)
    c.scale(z, z)
    c.translate(-cx, -cy)
    draw_world(c, t)
    c.restore()
    c.set_source_surface(vignette(), 0, 0)
    c.paint()
    if M <= t < S1:
        A.confetti(c, t, M - 0.15, n=110)
    draw_title(c, t)
    draw_clock(c, t)
    draw_subtitle(c, t)
    s.flush()
    return s


def to_png(s, fn):
    s.write_to_png(fn)


def still(ts):
    os.makedirs(os.path.join(BUILD, "stills"), exist_ok=True)
    for t in ts:
        fn = os.path.join(BUILD, "stills", f"t{t:05.2f}.png")
        frame(t).write_to_png(fn)
        print(fn)


def sheet(ts=None):
    from PIL import Image
    ts = ts or [0.0, 0.3, 0.55, 0.9, 1.3, 1.6, 2.0, 2.6, 3.2, 3.4, 3.6, 3.9, 4.3, 4.8, 5.4, 5.75, 5.85, 6.1, 6.6,
                7.3, 8.0, 8.55]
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
