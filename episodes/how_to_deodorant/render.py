"""Shot list + frame renderer for "How to Apply Deodorant" (1080x1920, 30 fps), in the grammar of our
"How to Answer a Phone Call": the title at the top on the first frame, a small yellow-on-plum "STEP N" badge, white
subtitles under the middle, the object in a big close-up over the blurred room (as the phone was), quick punch-in
cuts between framings, "CONGRATULATIONS!" with confetti and the TO DO note ticked at the end.

Every beat is keyed to a narration word (build/how_to_deodorant/timing.json).

usage: python -m episodes.how_to_deodorant.render still 0 2.9 6.3 [...]
       python -m episodes.how_to_deodorant.render sheet
       python -m episodes.how_to_deodorant.render video
"""
import json
import math
import os
import subprocess
import sys

import cairo
import numpy as np
from PIL import Image, ImageFilter

from episodes.how_to_deodorant import art as A
from episodes.how_to_deodorant.script import LINES, STEP

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUILD = os.path.join(ROOT, "build", "how_to_deodorant")
W, H, FPS = 1080, 1920, 30
TM = json.load(open(os.path.join(BUILD, "timing.json")))
DUR = TM["duration"]
L = TM["lines"]


def S(l):
    return L[l]["start"]


def E(l):
    return L[l]["end"]


def WT(l, i):
    return L[l]["words"][i][1]


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def ramp(t, t0, d):
    return ease((t - t0) / d) if d > 0 else float(t >= t0)


def pop(t, t0, d=0.28, amp=0.18):
    """0 -> overshoot -> 1 scale for a pop-in."""
    k = clamp((t - t0) / d)
    if k <= 0:
        return 1e-3
    if k >= 1:
        return 1.0
    return max(1e-3, ease(k * 2) * (1 + amp * math.sin(k * math.pi)))


def lerp(a, b, k):
    return a + (b - a) * k


def lerp2(p, q, k):
    if p is None or q is None:
        return q if k >= 0.5 else p
    return (lerp(p[0], q[0], k), lerp(p[1], q[1], k))


FX, FY = A.FEET
P0 = A.body_points(FX, FY)
TOP = P0["top"]
APL, APR = P0["armpit_l"], P0["armpit_r"]
UP_L = (FX - 225, TOP - 150)
UP_R = (FX + 225, TOP - 150)
HOLD_R = (FX + 250, TOP + 150)       # holding the deodorant out, like the phone in the reference
CHEST = (FX + 10, TOP + 175)

# ------------------------------------------------------------------ timeline
T_INS1 = S("one") - 0.05                 # close-up of the deodorant (steps 1, 2, "not that much")
T_INS1_END = E("much") + 0.42
T_INS2 = S("eight") - 0.05               # close-up: cap back on
T_INS2_END = S("end") - 0.12
CAP_OFF = WT("one", 5) - 0.05
TWIST = (WT("two", 2), WT("two", 8) + 0.2)
CLICKS = [WT("two", 2) + 0.12, WT("two", 4) + 0.05, WT("two", 6) + 0.02]
STICK_OUT = WT("two", 7) - 0.05
TOO_MUCH = S("much") - 0.1
RETRACT = E("much") + 0.02
RAISE1 = WT("three", 2) - 0.08
SWIPES1 = [WT("four", 2), WT("four", 4), WT("four", 5) + 0.12]
LOWER1 = WT("five", 2) - 0.05
RAISE_WRONG = WT("six", 2) - 0.05
WRONG = WT("other", 1) - 0.04
SWAP = WT("other", 2) - 0.25
RAISE2 = WT("other", 2) + 0.05
SWIPES2 = [WT("seven", 2), WT("seven", 4), WT("seven", 5) + 0.12]
FLY_GONE = SWIPES2[-1] + 0.25
CAP_ON = WT("eight", 6) + 0.02
CONGRATS = S("end")
TICK = S("end") + 0.25
ACCEPT = WT("end", 2)


def shots(t):
    """(kind, camera cx, cy, zoom, cut time) for time t. kind: room / insert."""
    seq = [
        (0.0, "room", (560, 1190, 1.0), (560, 1170, 1.06)),
        (T_INS1, "insert", (FX + 40, 1050, 1.7), (FX + 40, 1040, 1.78)),
        (T_INS1_END, "room", (FX - 10, 1150, 1.38), (FX - 30, 1120, 1.45)),
        (S("four") - 0.05, "room", (FX - 70, 1190, 1.72), (FX - 70, 1180, 1.8)),
        (S("five") - 0.05, "room", (FX + 10, 1190, 1.22), (FX + 10, 1180, 1.28)),
        (S("six") - 0.05, "room", (FX - 20, 1120, 1.42), (FX - 20, 1100, 1.5)),
        (S("seven") - 0.05, "room", (FX + 60, 1190, 1.72), (FX + 60, 1180, 1.8)),
        (T_INS2, "insert", (FX + 40, 1050, 1.7), (FX + 40, 1040, 1.78)),
        (T_INS2_END, "room", (540, 1215, 1.08), (540, 1195, 1.13)),
    ]
    for i, (t0, kind, a, b) in enumerate(seq):
        t1 = seq[i + 1][0] if i + 1 < len(seq) else DUR
        if t < t1:
            k = clamp((t - t0) / max(0.1, t1 - t0))
            cx, cy, z = (lerp(a[j], b[j], ease(k)) for j in range(3))
            # punch-in on the cut
            z *= 1 + 0.07 * (1 - ease((t - t0) / 0.16))
            return kind, cx, cy, z, t0
    return "room", 540, 1195, 1.13, seq[-1][0]


def shake(t):
    dx = dy = 0.0
    for t0, amp in ((TOO_MUCH + 0.08, 22), (WRONG, 10), (CAP_ON, 8)):
        k = t - t0
        if 0 <= k < 0.4:
            d = amp * (1 - k / 0.4)
            dx += d * math.sin(k * 70)
            dy += d * math.cos(k * 53)
    return dx, dy


def blinking(t):
    for b in (0.9, 3.4, 8.9, 12.2, 16.3, 19.2, 22.6):
        if 0 <= t - b < 0.12:
            return 1.0
    return 0.0


def pose(t):
    """Just Needy's pose: face, hand targets, prop hand, stink levels, fly."""
    hand_l, hand_r = None, HOLD_R
    deo_hand = "r"
    deo_rot = 0.0
    kind = "disgust"
    look = (0.3, -0.2)
    if t >= T_INS1_END:
        kind, look = "neutral", (0, 0)
        hand_r = lerp2(HOLD_R, (FX + 175, TOP + 120), ramp(t, T_INS1_END, 0.25))
    # step 3: raise the left arm
    k_up1 = ramp(t, RAISE1, 0.22) * (1 - ramp(t, LOWER1, 0.25))
    hand_l = lerp2((FX - 160, TOP + 270), UP_L, k_up1) if k_up1 > 0 else None
    if RAISE1 <= t < LOWER1:
        kind = "focus"
    # step 4: three swipes on the left armpit with the right hand
    sw = SWIPES1
    if sw[0] - 0.3 <= t < LOWER1 + 0.1:
        reach = ramp(t, sw[0] - 0.3, 0.22) * (1 - ramp(t, sw[-1] + 0.35, 0.25))
        osc = 0.0
        for s0 in sw:
            k = (t - s0) / 0.22
            if 0 <= k < 1:
                osc = math.sin(k * math.pi * 2) * 1.0
        tgt = (APL[0] + 58, APL[1] + 6 + osc * 34)
        hand_r = lerp2((FX + 175, TOP + 120), tgt, reach)
        deo_rot = -math.pi / 2 * reach
    if t >= LOWER1:
        kind = "smile" if t < RAISE_WRONG else kind
    # step 6: raises the SAME (left) arm again, proudly
    k_wrong = ramp(t, RAISE_WRONG, 0.22) * (1 - ramp(t, SWAP - 0.05, 0.2))
    if t >= RAISE_WRONG:
        hand_l = lerp2((FX - 160, TOP + 270), UP_L, k_wrong) if k_wrong > 0 else None
        kind = "smug" if t < WRONG else "oops"
        look = (0, 0) if t < WRONG else (0.4, 0.1)
    # "The OTHER arm.": hands meet at the chest, the deodorant changes hands, right arm goes up
    if t >= SWAP - 0.2:
        m = ramp(t, SWAP - 0.2, 0.15) * (1 - ramp(t, SWAP + 0.1, 0.15))
        hand_r = lerp2((FX + 175, TOP + 120), CHEST, m)
        if m > 0:
            hand_l = lerp2(hand_l or (FX - 160, TOP + 270), (CHEST[0] - 20, CHEST[1] + 5), m)
        if t >= SWAP:
            deo_hand = "l"
    if t >= RAISE2:
        k_up2 = ramp(t, RAISE2, 0.22)
        hand_r = lerp2((FX + 160, TOP + 270), UP_R, k_up2)
        hand_l = (FX - 165, TOP + 140)
        kind = "focus"
        look = (0, 0)
        sw = SWIPES2
        reach = ramp(t, sw[0] - 0.3, 0.22) * (1 - ramp(t, sw[-1] + 0.35, 0.25))
        osc = 0.0
        for s0 in sw:
            k = (t - s0) / 0.22
            if 0 <= k < 1:
                osc = math.sin(k * math.pi * 2)
        tgt = (APR[0] - 58, APR[1] + 6 + osc * 34)
        hand_l = lerp2((FX - 165, TOP + 140), tgt, reach)
        deo_rot = math.pi / 2 * reach
    if t >= T_INS2_END - 0.3:
        # the end: arms up, proud, deodorant high in the right hand
        k = ramp(t, T_INS2_END - 0.3, 0.25)  # settles while the close-up is still on screen
        hand_r = lerp2((FX + 165, TOP + 140), (FX + 205, TOP - 175), k)
        hand_l = lerp2((FX - 165, TOP + 140), (FX - 215, TOP - 150), k)
        deo_hand = "r"
        deo_rot = 0.0
        kind = "proud" if t < ACCEPT else "smug"
        look = (0, 0)
    # stink
    st_l = 1.0 - ramp(t, SWIPES1[0], SWIPES1[-1] - SWIPES1[0] + 0.3)
    st_r = 1.0 - ramp(t, SWIPES2[0], SWIPES2[-1] - SWIPES2[0] + 0.3)
    big_l = 1.0 + 0.6 * (ramp(t, RAISE1, 0.2) if t < SWIPES1[0] else 0)
    return dict(kind=kind, look=look, hand_l=hand_l, hand_r=hand_r, deo_hand=deo_hand, deo_rot=deo_rot,
                st_l=st_l * big_l, st_r=st_r, blink=blinking(t))


def fly_pos(t):
    hx, hy = P0["head"]
    a = t * 2.1
    x = hx + 30 + math.cos(a) * 240 + math.sin(t * 7.3) * 14
    y = hy - 215 + math.sin(a * 1.3) * 55 + math.cos(t * 9.1) * 10
    if t > FLY_GONE:
        k = t - FLY_GONE
        x += k * 900 + math.sin(k * 20) * 30
        y -= k * 700
    return x, y


# ------------------------------------------------------------------ drawing
_ROOM = None
_ROOM_SURF = None
_NOTES = {}
_KEEP = []  # numpy buffers behind cairo surfaces


def room_surface():
    global _ROOM, _ROOM_SURF
    if _ROOM_SURF is None:
        cache = os.path.join(BUILD, "room.npy")
        if os.path.exists(cache):
            _ROOM = np.load(cache)
        else:
            _ROOM = A.render_room()
            np.save(cache, _ROOM)
        h, w = _ROOM.shape[:2]
        bgra = np.empty((h, w, 4), np.uint8)
        bgra[:, :, 0] = _ROOM[:, :, 2]
        bgra[:, :, 1] = _ROOM[:, :, 1]
        bgra[:, :, 2] = _ROOM[:, :, 0]
        bgra[:, :, 3] = 255
        _ROOM_SURF = cairo.ImageSurface.create_for_data(memoryview(bgra), cairo.FORMAT_RGB24, w, h)
        _KEEP.append(bgra)
    return _ROOM_SURF


def pil_to_surface(im):
    a = np.asarray(im.convert("RGBA")).astype(np.float32)
    al = a[:, :, 3:4] / 255.0
    pre = np.concatenate([a[:, :, :3] * al, a[:, :, 3:4]], 2).astype(np.uint8)
    bgra = pre[:, :, [2, 1, 0, 3]].copy()
    s = cairo.ImageSurface.create_for_data(memoryview(bgra), cairo.FORMAT_ARGB32, bgra.shape[1], bgra.shape[0])
    _KEEP.append(bgra)
    return s


def note_surface(checked):
    key = round(checked, 2)
    if key not in _NOTES:
        _NOTES[key] = pil_to_surface(A.todo_note(key))
    return _NOTES[key]


def draw_world(c, t):
    c.save()
    c.translate(A.WX0, A.WY0)
    c.scale(1 / A.ROOM_SCALE, 1 / A.ROOM_SCALE)
    c.set_source_surface(room_surface(), 0, 0)
    c.get_source().set_filter(cairo.FILTER_GOOD)
    c.paint()
    c.restore()
    # the TO DO note
    ck = ramp(t, TICK, 0.35)
    c.save()
    c.translate(*A.NOTE_POS)
    c.scale(0.5, 0.5)
    c.set_source_surface(note_surface(ck), 0, 0)
    c.paint()
    c.restore()
    p = pose(t)
    bob = math.sin(t * 2.6) * 4
    rot = p["deo_rot"]

    def deo(c, x, y, s):
        A.deodorant(c, x, y, 0.62 * s, rot=rot, stick=0.03)

    P = A.needy(c, FX, FY, kind=p["kind"], look=p["look"], hand_l=p["hand_l"], hand_r=p["hand_r"], bob=bob,
                blink=p["blink"], prop_r=deo if p["deo_hand"] == "r" else None,
                prop_l=deo if p["deo_hand"] == "l" else None)
    # stink lines beside the armpits (outside the head)
    A.stink(c, FX - 122, P["top"] + 135, 1.0 * max(1, p["st_l"]) ** 0.5, t, clamp(p["st_l"]), seed=1, side=-1, drift=80)
    A.stink(c, FX + 122, P["top"] + 135, 1.0, t + 0.4, clamp(p["st_r"]), seed=2, side=1, drift=80)
    # sparkles on each swipe
    for sw, ap in ((SWIPES1, APL), (SWIPES2, APR)):
        for i, s0 in enumerate(sw):
            k = (t - s0 - 0.08) / 0.45
            if 0 <= k < 1:
                for j in range(3):
                    ang = j * 2.1 + i
                    A.sparkle(c, ap[0] + math.cos(ang) * (40 + k * 60), ap[1] - 20 + math.sin(ang) * (30 + k * 50),
                              22 * (1 - k), 1 - k)
    # the wrong arm: a red X next to it
    if WRONG <= t < SWAP + 0.1:
        sc = max(1e-3, pop(t, WRONG, 0.22) * (1 - ramp(t, SWAP - 0.05, 0.12)))
        x, y = UP_L[0] - 95, UP_L[1] + 30
        c.save()
        c.translate(x, y)
        c.scale(sc, sc)
        A.circle(c, 0, 0, 62)
        A.fill_stroke(c, (0.92, 0.18, 0.18), 7)
        A.lin(c, [(-26, -26), (26, 26)], 15, (1, 1, 1))
        A.lin(c, [(26, -26), (-26, 26)], 15, (1, 1, 1))
        c.restore()
        # sweat drop
        hx, hy = P["head"]
        dy = (t - WRONG) * 60
        c.new_path()
        sx, sy, r = hx + P["r"] * 0.78, hy - P["r"] * 0.45 + dy, 20
        c.move_to(sx, sy - r)
        c.curve_to(sx + r * 0.7, sy - r * 0.1, sx + r * 0.6, sy + r * 0.7, sx, sy + r * 0.7)
        c.curve_to(sx - r * 0.6, sy + r * 0.7, sx - r * 0.7, sy - r * 0.1, sx, sy - r)
        A.fill_stroke(c, (0.4, 0.75, 1.0), 3.5)
    # the fly
    if t < FLY_GONE + 1.2:
        fx, fy = fly_pos(t)
        A.fly(c, fx, fy, 1.6, t)
    # end sparkles around him
    if t >= ACCEPT - 0.1:
        k = t - ACCEPT + 0.1
        for j in range(5):
            ph = (k * 1.1 + j / 5) % 1
            ang = j * 1.26
            A.sparkle(c, FX + math.cos(ang) * 300, TOP + 60 + math.sin(ang) * 260,
                      26 * math.sin(math.pi * ph), math.sin(math.pi * ph), (1, 0.93, 0.5))


def draw_insert(c, t):
    """The big deodorant close-up (screen coords), over the blurred room."""
    first = t < T_INS1_END
    cx, cy, s = 540, 1050, 2.4
    if first:
        cap = 0.0
        cap_rot = 0.0
        cap_dx = 0.0
        k = clamp((t - CAP_OFF) / 0.5)
        if k > 0:
            # off and away to the upper right, clear of the STEP badge
            cap = ease(min(1, k * 2)) * 0.6 + k * k * 2.4
            cap_dx = k * 700 / s
            cap_rot = k * 1.6
        dial = 0.0
        if t >= TWIST[0]:
            dial = (min(t, TWIST[1]) - TWIST[0]) * 1.6
        stick = 0.03 + 0.10 * ramp(t, STICK_OUT, 0.25)
        if t >= TOO_MUCH:
            ko = clamp((t - TOO_MUCH) / 0.16)
            wob = math.sin((t - TOO_MUCH) * 30) * 0.03 * (1 - clamp((t - TOO_MUCH) / 0.8))
            stick = lerp(stick, 0.47, ease(ko)) + wob
            if t >= RETRACT:
                stick = lerp(0.47, 0.12, ramp(t, RETRACT, 0.3))
                dial = (TWIST[1] - TWIST[0]) * 1.6 - (t - RETRACT) * 2.5
        A.deodorant(c, cx, cy, s, cap=min(cap, 3.2), stick=stick, cap_rot=cap_rot, dial=dial, cap_dx=cap_dx)
        # the twisting hand + "click"
        if TWIST[0] - 0.15 <= t < TWIST[1] + 0.2:
            a = (t - TWIST[0]) * 9
            hx = cx + math.sin(a) * 60
            A.circle(c, hx, cy + 112 * s * 0.85 + 30, 30)
            A.rgb(c, A.INK)
            c.fill()
            A.lin(c, [(hx, cy + 112 * s * 0.85 + 30), (cx + 430, cy + 250)], 18)
        for t0 in CLICKS + [RETRACT + 0.05, RETRACT + 0.2]:
            k = (t - t0) / 0.45
            if 0 <= k < 1:
                sc = pop(t, t0, 0.18)
                c.save()
                c.translate(cx - 230, cy + 190 - k * 30)
                c.scale(sc, sc)
                A.font(c, 46)
                ext = c.text_extents("click")
                c.move_to(-ext.x_advance / 2, 0)
                c.text_path("click")
                A.rgb(c, A.INK, 1 - k)
                c.set_line_width(10)
                c.stroke_preserve()
                A.rgb(c, (1, 1, 1), 1 - k)
                c.fill()
                c.restore()
    else:
        # the cap comes in from the right in an arc and lands on "on"
        k = clamp((t - (CAP_ON - 0.6)) / 0.6)
        cap = 0.35 * math.sin(math.pi * min(1.0, 0.5 + 0.5 * ease(k))) if k < 1 else 0.0
        cap_dx = (1 - ease(k)) * 460 / s
        if t >= CAP_ON:
            cap = -0.02 * math.sin((t - CAP_ON) * 30) * max(0, 1 - (t - CAP_ON) * 3)
        A.deodorant(c, cx, cy, s, cap=cap, stick=0.12, cap_rot=(1 - ease(k)) * 0.6, cap_dx=cap_dx)
        if 0 <= t - CAP_ON < 0.5:
            kk = (t - CAP_ON) / 0.5
            for j in range(4):
                ang = -math.pi / 2 + (j - 1.5) * 0.6
                A.sparkle(c, cx + math.cos(ang) * (150 + kk * 80), cy - 260 + math.sin(ang) * (80 + kk * 60),
                          30 * (1 - kk), 1 - kk)


def text_shadowed(c, s, x, y, size, col, weight="ExtraBold", anchor="c", outline=0.0, shadow=8):
    A.font(c, size, weight)
    ext = c.text_extents(s)
    dx = {"c": -ext.x_advance / 2, "l": 0, "r": -ext.x_advance}[anchor]
    for k, a in ((shadow, 0.35), (shadow * 0.5, 0.35)):
        c.move_to(x + dx + k * 0.3, y + k)
        c.text_path(s)
        A.rgb(c, (0.08, 0.04, 0.02), a)
        c.fill()
    c.move_to(x + dx, y)
    c.text_path(s)
    if outline:
        A.rgb(c, (0.08, 0.04, 0.02))
        c.set_line_width(outline)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.stroke_preserve()
    A.rgb(c, col)
    c.fill()
    return ext.x_advance


TITLE_IN = (0.0, WT("hook", 2) - 0.02, WT("hook", 3) - 0.02)  # HOW TO / APPLY / DEODORANT


def draw_title(c, t):
    if t >= T_INS1:
        return
    for i, (txt, size, col, y) in enumerate((("HOW TO", 76, (1, 1, 1), 205), ("APPLY", 150, A.YELLOW, 345),
                                              ("DEODORANT", 108, A.YELLOW, 465))):
        # the lines drop in one by one with the voice: HOW TO on the opening "ting", APPLY and DEODORANT on their word
        t0 = TITLE_IN[i]
        if t < t0:
            continue
        sc = pop(t, t0, 0.24, 0.05)
        dy = (1 - ramp(t, t0, 0.2)) * 36  # rises from below, into empty space
        c.save()
        c.translate(0, dy)
        c.translate(540, y)
        c.scale(sc, sc)
        text_shadowed(c, txt, 0, 0, size, col, shadow=10)
        c.restore()


def draw_badge(c, t):
    if t >= T_INS2_END:
        return
    n = None
    for l, _ in LINES:
        if l in STEP and S(l) - 0.06 <= t:
            n = STEP[l]
    if n is None:
        return
    t0 = min(S(l) for l, v in STEP.items() if v == n) - 0.06
    sc = pop(t, t0, 0.25)
    label = f"STEP {n}"
    c.save()
    c.translate(540, 150)
    c.scale(sc, sc)
    A.font(c, 56)
    ext = c.text_extents(label)
    w, h = ext.x_advance + 64, 92
    A.rrect(c, -w / 2, -h / 2, w, h, h / 2)
    A.rgb(c, (0.17, 0.11, 0.22), 0.92)
    c.fill()
    c.move_to(-ext.x_advance / 2, 20)
    A.rgb(c, A.YELLOW)
    c.show_text(label)
    c.restore()


def draw_congrats(c, t):
    if t < CONGRATS:
        return
    sc = pop(t, CONGRATS, 0.3, amp=0.06)
    c.save()
    c.translate(540, 230)
    c.scale(sc, sc)
    text_shadowed(c, "CONGRATULATIONS!", 0, 0, 80, A.YELLOW, shadow=10)
    c.restore()


def _chunks():
    out = []
    for l, _ in LINES:
        ws = L[l]["words"]
        cur = []
        for w, tw in ws:
            cur.append((w, tw))
            txt = " ".join(x for x, _ in cur)
            if len(cur) >= 3 or len(txt) >= 16 or w.endswith((".", ":", "!", "?")):
                out.append([l, cur])
                cur = []
        if cur:
            out.append([l, cur])
    res = []
    for i, (l, ws) in enumerate(out):
        t0 = ws[0][1]
        if i + 1 < len(out):
            nxt = out[i + 1][1][0][1]
            t1 = nxt if out[i + 1][0] == l else min(nxt, E(l) + 0.35)
        else:
            t1 = DUR
        res.append((t0, t1, " ".join(w for w, _ in ws)))
    return res


CHUNKS = _chunks()


def draw_subtitle(c, t):
    for t0, t1, txt in CHUNKS:
        if t0 - 0.02 <= t < t1:
            sc = 1 + 0.08 * (1 - clamp((t - t0) / 0.1))
            c.save()
            c.translate(540, 1430)
            c.scale(sc, sc)
            text_shadowed(c, txt, 0, 0, 66, (1, 1, 1), outline=5, shadow=7)
            c.restore()
            return txt


_VIG = None


def vignette():
    global _VIG
    if _VIG is None:
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        c = cairo.Context(s)
        g = cairo.RadialGradient(540, 900, 300, 540, 960, 1250)
        g.add_color_stop_rgba(0, 0, 0, 0, 0)
        g.add_color_stop_rgba(1, 0, 0, 0, 0.42)
        c.set_source(g)
        c.paint()
        _VIG = s
    return _VIG


def frame(t):
    kind, cx, cy, z, t_cut = shots(t)
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(s)
    dx, dy = shake(t)
    c.save()
    c.translate(W / 2 + dx, H / 2 + dy)
    c.scale(z, z)
    c.translate(-cx, -cy)
    draw_world(c, t)
    c.restore()
    if kind == "insert":
        s.flush()
        arr = np.ndarray((H, W, 4), np.uint8, s.get_data(), strides=(s.get_stride(), 4, 1))
        im = Image.fromarray(arr[:, :, [2, 1, 0]].copy()).filter(ImageFilter.GaussianBlur(12))
        b = (np.asarray(im).astype(np.float32) * 0.72).astype(np.uint8)
        arr[:, :, 0], arr[:, :, 1], arr[:, :, 2] = b[:, :, 2], b[:, :, 1], b[:, :, 0]
        s.mark_dirty()
        c.save()
        c.translate(dx, dy)
        k = pop(t, t_cut, 0.22)
        c.translate(540, 1050)
        c.scale(k, k)
        c.translate(-540, -1050)
        draw_insert(c, t)
        c.restore()
    c.set_source_surface(vignette(), 0, 0)
    c.paint()
    confetti_t = CONGRATS
    if t >= confetti_t:
        A.confetti(c, t, confetti_t)
    draw_title(c, t)
    draw_badge(c, t)
    draw_congrats(c, t)
    draw_subtitle(c, t)
    s.flush()
    return s


def still(ts):
    os.makedirs(os.path.join(BUILD, "stills"), exist_ok=True)
    for t in ts:
        fn = os.path.join(BUILD, "stills", f"t{t:05.2f}.png")
        frame(t).write_to_png(fn)
        print(fn)


def sheet():
    ts = [0.0, 1.0, 2.0, 3.0, 4.5, 5.7, 6.3, 7.6, 8.4, 9.6, 10.3, 11.9, 13.8, 15.2, 15.5, 16.2, 17.2, 18.2, 19.3,
          19.9, 20.7, 21.2, 22.0, 23.4]
    ims = []
    for t in ts:
        s = frame(t)
        arr = np.ndarray((H, W, 4), np.uint8, s.get_data(), strides=(s.get_stride(), 4, 1))[:, :, [2, 1, 0]]
        ims.append(Image.fromarray(arr.copy()).resize((270, 480)))
    cols = 8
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
        s = frame(i / FPS)
        p.stdin.write(bytes(s.get_data()))
        if i % 60 == 0:
            print(f"  frame {i}/{n}", flush=True)
    p.stdin.close()
    p.wait()
    print(out)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "sheet"
    if cmd == "still":
        still([float(x) for x in sys.argv[2:]])
    elif cmd == "sheet":
        sheet()
    else:
        video()
