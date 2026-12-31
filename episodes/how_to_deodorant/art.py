"""Drawings for "How to Apply Deodorant", in the look of our "How to Answer a Phone Call" video (pixel-checked
against its frames): a warm lit room seen slightly out of focus (stone wall, dark ceiling band, window with sky and
a green hill on the left, navy sofa, wooden floor, round brown rug, the yellow TO DO note), and Just Needy as the
owner drew him: a round white head with a thick black outline and a lavender shade on the left, tall black oval
eyes, thin brows, a thin smile line, the blue hoodie (hood rolled round the neck, drawstrings, white V of the neck),
short sleeve caps, black stick arms and legs, little black shoes.

World units: px of the 1080x1920 frame at camera zoom 1; Just Needy stands with his feet at FEET.
"""
import math
import random

import cairo
import numpy as np
from PIL import Image, ImageFilter

INK = (0.04, 0.04, 0.06)
HEAD = (0.985, 0.98, 0.995)
HEAD_SH = (0.86, 0.84, 0.94)
HOOD = (0.02, 0.40, 0.97)
HOOD_SH = (0.02, 0.29, 0.78)
HOOD_LT = (0.25, 0.56, 1.0)
YELLOW = (1.0, 0.83, 0.22)
GREEN_STINK = (0.55, 0.78, 0.22)
FEET = (420.0, 1790.0)

# world box of the pre-rendered room (camera never leaves it)
WX0, WY0, WX1, WY1 = -520, -320, 1600, 2240
ROOM_SCALE = 2


def rgb(c, col, a=1.0):
    c.set_source_rgba(col[0], col[1], col[2], a)


def circle(c, x, y, r):
    c.new_sub_path()
    c.arc(x, y, r, 0, 2 * math.pi)


def ellipse(c, x, y, rx, ry):
    c.save()
    c.translate(x, y)
    c.scale(rx, ry)
    c.new_sub_path()
    c.arc(0, 0, 1, 0, 2 * math.pi)
    c.restore()


def rrect(c, x, y, w, h, r):
    r = max(0.1, min(r, w / 2, h / 2))
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    c.close_path()


def stroke(c, w, col=INK, a=1.0):
    rgb(c, col, a)
    c.set_line_width(w)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.stroke()


def fill_stroke(c, col, w, line=INK, a=1.0):
    rgb(c, col, a)
    c.fill_preserve()
    stroke(c, w, line, a)


def lin(c, pts, w, col=INK, a=1.0):
    c.new_path()
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    stroke(c, w, col, a)


def grad(x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for p, col in stops:
        g.add_color_stop_rgba(p, *(list(col) + [1.0])[:4]) if len(col) == 3 else g.add_color_stop_rgba(p, *col)
    return g


def font(c, size, weight="ExtraBold"):
    c.select_font_face("Poppins ExtraBold" if weight == "ExtraBold" else "Poppins",
                       cairo.FONT_SLANT_NORMAL,
                       cairo.FONT_WEIGHT_NORMAL if weight == "ExtraBold" else cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size)


# ------------------------------------------------------------------ the room
NIGHT = False  # the New Year video: dark sky in the window


def _night_window(c, wx, wy, ww, wh):
    """Night sky: stars, a small moon, dark rooftops on the hill."""
    rnd = random.Random(9)
    for _ in range(40):
        circle(c, wx + rnd.uniform(0, ww), wy + rnd.uniform(0, wh * 0.6), rnd.uniform(1.5, 3.5))
        rgb(c, (1, 1, 0.9), rnd.uniform(0.4, 0.9))
        c.fill()
    circle(c, wx + ww * 0.78, wy + 70, 26)
    rgb(c, (1, 0.97, 0.85))
    c.fill()
    circle(c, wx + ww * 0.78 + 11, wy + 62, 22)
    rgb(c, (0.05, 0.07, 0.18))
    c.fill()
    c.new_path()
    c.move_to(wx - 20, wy + wh * 0.76)
    c.curve_to(wx + ww * 0.3, wy + wh * 0.62, wx + ww * 0.7, wy + wh * 0.68, wx + ww + 30, wy + wh * 0.74)
    c.line_to(wx + ww + 30, wy + wh + 10)
    c.line_to(wx - 20, wy + wh + 10)
    c.close_path()
    rgb(c, (0.05, 0.08, 0.10))
    c.fill()
    for x0, w0, h0 in ((10, 60, 70), (95, 50, 95), (190, 70, 60)):
        c.rectangle(wx + x0, wy + wh - h0, w0, h0)
        rgb(c, (0.03, 0.04, 0.07))
        c.fill()
        c.rectangle(wx + x0 + w0 * 0.35, wy + wh - h0 + 18, 12, 14)
        rgb(c, (1, 0.8, 0.35), 0.9)
        c.fill()


def _room_vector(c, t=0.0):
    W0, H0 = WX1 - WX0, WY1 - WY0
    # ceiling band
    c.rectangle(WX0, WY0, W0, 560 - WY0)
    c.set_source(grad(0, WY0, 0, 560, [(0, (0.22, 0.14, 0.08)), (1, (0.33, 0.21, 0.12))]))
    c.fill()
    # wall: warm stone, lighter in the middle where the lamp hits it
    c.rectangle(WX0, 540, W0, 900)
    c.set_source(grad(0, 540, 0, 1440, [(0, (0.47, 0.36, 0.24)), (0.5, (0.56, 0.44, 0.30)), (1, (0.50, 0.39, 0.27))]))
    c.fill()
    rnd = random.Random(4)
    for row in range(16):
        y = 548 + row * 56
        off = rnd.uniform(0, 90)
        x = WX0 - off
        while x < WX1:
            w = rnd.uniform(70, 150)
            sh = rnd.uniform(-0.05, 0.05)
            rrect(c, x + 4, y + 4, w - 8, 48, 10)
            rgb(c, (0.53 + sh, 0.42 + sh, 0.28 + sh * 0.8))
            c.fill_preserve()
            stroke(c, 3, (0.38, 0.28, 0.18), 0.45)
            x += w
    # ceiling edge (lit lip)
    c.rectangle(WX0, 540, W0, 14)
    rgb(c, (0.62, 0.50, 0.35))
    c.fill()
    # window (left)
    wx, wy, ww, wh = -40, 740, 290, 360
    rrect(c, wx - 22, wy - 22, ww + 44, wh + 44, 6)
    rgb(c, (0.62, 0.50, 0.38))
    c.fill()
    c.rectangle(wx, wy, ww, wh)
    sky = [(0, (0.03, 0.05, 0.14)), (1, (0.10, 0.12, 0.30))] if NIGHT else [(0, (0.26, 0.58, 0.92)), (1, (0.62, 0.82, 0.98))]
    c.set_source(grad(0, wy, 0, wy + wh, sky))
    c.fill()
    c.save()
    c.rectangle(wx, wy, ww, wh)
    c.clip()
    if NIGHT:
        _night_window(c, wx, wy, ww, wh)
        c.restore()
        c.rectangle(wx + ww / 2 - 9, wy, 18, wh)
        rgb(c, (0.62, 0.50, 0.38))
        c.fill()
        return _room_rest(c, t)
    c.new_path()
    c.move_to(wx - 20, wy + wh * 0.72)
    c.curve_to(wx + ww * 0.3, wy + wh * 0.55, wx + ww * 0.7, wy + wh * 0.62, wx + ww + 30, wy + wh * 0.7)
    c.line_to(wx + ww + 30, wy + wh + 10)
    c.line_to(wx - 20, wy + wh + 10)
    c.close_path()
    rgb(c, (0.36, 0.68, 0.30))
    c.fill()
    for cx_, cy_, r_ in [(wx + 60, wy + 70, 28), (wx + 95, wy + 62, 34), (wx + 130, wy + 72, 26)]:
        circle(c, cx_, cy_, r_)
        rgb(c, (1, 1, 1), 0.85)
        c.fill()
    c.restore()
    for k in range(1, 2):
        c.rectangle(wx + ww * k / 2 - 9, wy, 18, wh)
        rgb(c, (0.62, 0.50, 0.38))
        c.fill()
    _room_rest(c, t)


def _room_rest(c, t=0.0):
    W0, H0 = WX1 - WX0, WY1 - WY0
    rnd = random.Random(4)
    wx, wy, ww, wh = -40, 740, 290, 360
    c.rectangle(wx, wy + wh / 2 - 9, ww, 18)
    rgb(c, (0.62, 0.50, 0.38))
    c.fill()
    # skirting board
    c.rectangle(WX0, 1420, W0, 46)
    rgb(c, (0.36, 0.24, 0.15))
    c.fill()
    # floor: wooden planks running away from us
    c.rectangle(WX0, 1460, W0, WY1 - 1460)
    c.set_source(grad(0, 1460, 0, WY1, [(0, (0.45, 0.23, 0.12)), (0.5, (0.58, 0.31, 0.16)), (1, (0.52, 0.27, 0.13))]))
    c.fill()
    rnd = random.Random(7)
    for j in range(18):
        y = 1466 + (j ** 1.35) * 14
        lin(c, [(WX0, y), (WX1, y)], 3, (0.30, 0.14, 0.06), 0.55)
        x = WX0 + rnd.uniform(0, 300)
        while x < WX1:
            lin(c, [(x, y), (x, y + 10 + j * 2.2)], 3, (0.30, 0.14, 0.06), 0.45)
            x += rnd.uniform(260, 520)
    # sofa (left, navy)
    sx, sy = -480, 1150
    rrect(c, sx, sy, 700, 260, 40)
    fill_stroke(c, (0.09, 0.15, 0.33), 6, (0.05, 0.08, 0.18))
    rrect(c, sx - 10, sy + 200, 740, 210, 36)
    fill_stroke(c, (0.11, 0.18, 0.39), 6, (0.05, 0.08, 0.18))
    rrect(c, sx + 600, sy + 120, 150, 300, 40)
    fill_stroke(c, (0.10, 0.16, 0.36), 6, (0.05, 0.08, 0.18))
    for k in range(2):
        rrect(c, sx + 30 + k * 290, sy + 30, 270, 170, 30)
        rgb(c, (0.12, 0.20, 0.42))
        c.fill()
    # plant (right corner)
    px, py = 1330, 1430
    rrect(c, px - 70, py - 150, 140, 160, 18)
    fill_stroke(c, (0.80, 0.45, 0.25), 6, (0.4, 0.2, 0.1))
    for k in range(7):
        a = -math.pi / 2 + (k - 3) * 0.32
        c.new_path()
        c.move_to(px, py - 150)
        c.curve_to(px + math.cos(a) * 120, py - 150 + math.sin(a) * 160, px + math.cos(a) * 200,
                   py - 150 + math.sin(a) * 260, px + math.cos(a) * 230, py - 150 + math.sin(a) * 330)
        stroke(c, 34, (0.20, 0.52, 0.25))
    # rug under Just Needy
    ellipse(c, FEET[0], FEET[1] - 10, 520, 120)
    rgb(c, (0.50, 0.30, 0.20))
    c.fill()
    ellipse(c, FEET[0], FEET[1] - 10, 470, 100)
    stroke(c, 5, (0.60, 0.38, 0.26), 0.8)


def render_room(blur=5.0):
    """The room as an RGB numpy image at ROOM_SCALE x, slightly out of focus, warm light in the middle."""
    W, H = (WX1 - WX0) * ROOM_SCALE, (WY1 - WY0) * ROOM_SCALE
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(s)
    c.scale(ROOM_SCALE, ROOM_SCALE)
    c.translate(-WX0, -WY0)
    _room_vector(c)
    # lamp light pool + darker corners
    g = cairo.RadialGradient(FEET[0] + 60, 1050, 60, FEET[0] + 60, 1050, 1300)
    g.add_color_stop_rgba(0, 1.0, 0.85, 0.6, 0.20)
    g.add_color_stop_rgba(0.55, 0, 0, 0, 0.0)
    g.add_color_stop_rgba(1, 0, 0, 0, 0.45)
    c.rectangle(WX0, WY0, WX1 - WX0, WY1 - WY0)
    c.set_source(g)
    c.fill()
    arr = np.ndarray((H, W, 4), np.uint8, s.get_data(), strides=(s.get_stride(), 4, 1))[:, :, :3][:, :, ::-1]
    im = Image.fromarray(arr.copy()).filter(ImageFilter.GaussianBlur(blur * ROOM_SCALE))
    return np.asarray(im)


def todo_note(checked=0.0, label="SMELL OKAY"):
    """The yellow TO DO note as an RGBA PIL image (soft, like the room); checked 0..1 draws the tick."""
    w, h = 300, 190
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w * 2, h * 2)
    c = cairo.Context(s)
    c.scale(2, 2)
    rrect(c, 6, 6, w - 12, h - 12, 6)
    rgb(c, (0.84, 0.66, 0.22))
    c.fill()
    font(c, 36)
    rgb(c, (0.28, 0.20, 0.08))
    c.move_to(w / 2 - c.text_extents("TO DO").x_advance / 2, 66)
    c.show_text("TO DO")
    rrect(c, 26, 96, 44, 44, 4)
    stroke(c, 5, (0.28, 0.20, 0.08))
    font(c, 28)
    c.move_to(84, 130)
    c.show_text(label)
    if checked > 0:
        pts = [(28, 116), (46, 136), (82, 82)]
        L1 = math.dist(pts[0], pts[1])
        L2 = math.dist(pts[1], pts[2])
        d = checked * (L1 + L2)
        c.new_path()
        c.move_to(*pts[0])
        if d <= L1:
            q = d / L1
            c.line_to(pts[0][0] + (pts[1][0] - pts[0][0]) * q, pts[0][1] + (pts[1][1] - pts[0][1]) * q)
        else:
            q = (d - L1) / L2
            c.line_to(*pts[1])
            c.line_to(pts[1][0] + (pts[2][0] - pts[1][0]) * q, pts[1][1] + (pts[2][1] - pts[1][1]) * q)
        stroke(c, 9, (0.08, 0.45, 0.12))
    arr = np.ndarray((h * 2, w * 2, 4), np.uint8, s.get_data(), strides=(s.get_stride(), 4, 1))
    im = Image.fromarray(arr[:, :, [2, 1, 0, 3]].copy(), "RGBA").filter(ImageFilter.GaussianBlur(2.2))
    return im


NOTE_POS = (700, 880)  # world top-left of the TO DO note


# ------------------------------------------------------------------ Just Needy
def _ik(sx, sy, hx, hy, l1, l2, bend):
    """Two-bone IK: elbow for a shoulder at (sx, sy) reaching the hand target (hx, hy); bend +1/-1 picks the side."""
    dx, dy = hx - sx, hy - sy
    d = max(1e-3, min(math.hypot(dx, dy), l1 + l2 - 1e-3))
    a = math.atan2(dy, dx)
    cos_b = (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)
    b = math.acos(max(-1.0, min(1.0, cos_b)))
    ea = a + bend * b
    ex, ey = sx + math.cos(ea) * l1, sy + math.sin(ea) * l1
    ux, uy = dx / math.hypot(dx, dy) if (dx or dy) else 0, dy / math.hypot(dx, dy) if (dx or dy) else 1
    return (ex, ey), (sx + ux * d, sy + uy * d)


GEOM = dict(r=148, body_w=300, body_h=375, leg=285, upper=125, lower=125, lw=9)


OUTFIT = "tube"  # "tube": plain blue body as in the phone-call video (owner, Dec 2026: no hoodie); "hoodie"
TUBE = dict(leg=320, body_h=380, w_top=214, w_bot=192)


def body_points(x, y, s=1.0, bob=0.0):
    """Key points of Just Needy standing with feet at (x, y)."""
    g = GEOM
    if OUTFIT == "tube":
        hip = y - TUBE["leg"] * s + bob
        top = hip - TUBE["body_h"] * s
        hw = TUBE["w_top"] / 2 * s
        return dict(hip=hip, top=top,
                    shoulder_l=(x - hw + 6 * s, top + 118 * s), shoulder_r=(x + hw - 6 * s, top + 118 * s),
                    armpit_l=(x - hw - 4 * s, top + 138 * s), armpit_r=(x + hw + 4 * s, top + 138 * s),
                    head=(x, top - 58 * s), r=g["r"] * s)
    hip = y - g["leg"] * s + bob
    top = hip - g["body_h"] * s
    return dict(
        hip=hip, top=top,
        shoulder_l=(x - 154 * s, top + 168 * s),
        shoulder_r=(x + 154 * s, top + 168 * s),
        armpit_l=(x - 160 * s, top + 188 * s),
        armpit_r=(x + 160 * s, top + 188 * s),
        head=(x, top - 88 * s),
        r=g["r"] * s,
    )


def face(c, r, kind="neutral", look=(0.0, 0.0), blink=0.0):
    """Face of Just Needy in a head of radius r centred on (0, 0). kind: neutral, smile, smug, wide, shock, angry,
    focus, oops, proud, deadpan, disgust, tired, tired_open."""
    lx, ly = look[0] * r * 0.10, look[1] * r * 0.08
    ex, ey = r * 0.25, -r * 0.04
    ew, eh = r * 0.12, r * 0.33
    bw = r * 0.045
    if kind in ("wide", "shock"):
        eh *= 1.15
        ew *= 1.12
    c.save()
    c.translate(lx, ly)
    # brows
    brow = {
        "neutral": ((-0.02, 0.0), (0.02, 0.0)), "smile": ((-0.02, 0.0), (0.02, 0.0)),
        "smug": ((0.0, 0.05), (0.0, -0.06)), "wide": ((0.0, -0.1), (0.0, -0.1)), "shock": ((0.0, -0.14), (0.0, -0.14)),
        "angry": ((0.1, 0.0), (-0.1, 0.0)), "focus": ((0.07, 0.02), (-0.07, 0.02)), "oops": ((-0.08, -0.04), (0.08, -0.04)),
        "proud": ((0.0, -0.04), (0.0, -0.04)), "deadpan": ((0.0, 0.04), (0.0, 0.04)), "disgust": ((0.08, 0.03), (-0.02, -0.05)),
        "tired": ((0.05, 0.08), (0.05, 0.08)), "tired_open": ((0.04, 0.02), (0.04, 0.02)),
    }[kind]
    for side, (tilt, lift) in zip((-1, 1), brow):
        bx, by = side * ex, ey - r * 0.5 + lift * r
        c.new_path()
        c.move_to(bx - r * 0.15, by + r * 0.04 + side * tilt * r * -1)
        c.curve_to(bx - r * 0.07, by - r * 0.05, bx + r * 0.05, by - r * 0.05, bx + r * 0.15, by + r * 0.02 + side * tilt * r)
        stroke(c, bw)
    # eyes
    closed = kind in ("smile", "proud") or blink > 0.5
    for side in (-1, 1):
        x0, y0 = side * ex, ey
        if closed:
            c.new_path()
            c.arc(x0, y0 + eh * 0.25, ew * 1.3, math.pi * 1.15, math.pi * 1.85)
            stroke(c, bw * 1.1)
        elif kind in ("tired", "tired_open"):
            # worn out: puffy reddish bags, heavy lids half way down (a little higher when "open")
            lid = 0.02 if kind == "tired" else -0.38
            c.save()
            c.rectangle(x0 - ew * 3, y0 + eh * 0.25, ew * 6, eh * 3)
            c.clip()
            ellipse(c, x0, y0 + eh * 0.28, ew * 1.75, eh * 0.98)
            c.set_source_rgba(0.86, 0.42, 0.52, 0.50 if kind == "tired" else 0.62)
            c.fill()
            c.restore()
            c.new_path()
            c.move_to(x0 - ew * 1.6, y0 + eh * 1.0)
            c.curve_to(x0 - ew * 0.6, y0 + eh * 1.32, x0 + ew * 0.6, y0 + eh * 1.32, x0 + ew * 1.6, y0 + eh * 1.0)
            stroke(c, bw * 0.6)
            c.save()
            ellipse(c, x0, y0, ew, eh)
            c.clip()
            c.rectangle(x0 - ew * 2, y0 + eh * lid, ew * 4, eh * 2)
            rgb(c, INK)
            c.fill()
            c.restore()
            c.new_path()
            c.move_to(x0 - side * ew * 1.7, y0 + eh * (lid - 0.08))
            c.curve_to(x0 - side * ew * 0.5, y0 + eh * (lid - 0.16), x0 + side * ew * 0.6, y0 + eh * (lid - 0.1),
                       x0 + side * ew * 1.7, y0 + eh * (lid + 0.14))   # the outer end droops
            stroke(c, bw * 1.05)
        elif kind in ("smug", "deadpan"):
            c.save()
            ellipse(c, x0, y0, ew, eh)
            c.clip()
            c.rectangle(x0 - ew * 2, y0 - eh * 0.1, ew * 4, eh * 2)
            rgb(c, INK)
            c.fill()
            c.restore()
            lin(c, [(x0 - ew * 1.6, y0 - eh * 0.1), (x0 + ew * 1.6, y0 - eh * 0.1)], bw * 0.9)
        elif kind == "angry" or kind == "focus":
            c.save()
            ellipse(c, x0, y0, ew, eh * 0.85)
            c.clip()
            c.new_path()
            c.move_to(x0 - ew * 2, y0 - eh * (0.2 if side < 0 else 0.6))
            c.line_to(x0 + ew * 2, y0 - eh * (0.6 if side < 0 else 0.2))
            c.line_to(x0 + ew * 2, y0 + eh * 2)
            c.line_to(x0 - ew * 2, y0 + eh * 2)
            c.close_path()
            rgb(c, INK)
            c.fill()
            c.restore()
        else:
            ellipse(c, x0, y0, ew, eh)
            rgb(c, INK)
            c.fill()
    # mouth
    c.new_path()
    if kind in ("neutral", "focus"):
        c.move_to(-r * 0.12, r * 0.42)
        c.curve_to(-r * 0.04, r * 0.46, r * 0.06, r * 0.46, r * 0.14, r * 0.40)
        stroke(c, bw)
    elif kind in ("smile", "proud", "smug"):
        c.move_to(-r * 0.3, r * 0.34)
        c.curve_to(-r * 0.15, r * 0.52, r * 0.15, r * 0.52, r * 0.32, r * 0.38)
        stroke(c, bw)
    elif kind == "deadpan":
        lin(c, [(-r * 0.12, r * 0.44), (r * 0.12, r * 0.44)], bw)
    elif kind in ("tired", "tired_open"):
        c.move_to(-r * 0.15, r * 0.50)
        c.curve_to(-r * 0.06, r * 0.43, r * 0.06, r * 0.43, r * 0.15, r * 0.50)
        stroke(c, bw)
    elif kind in ("wide", "shock"):
        mr = r * (0.09 if kind == "wide" else 0.13)
        ellipse(c, 0, r * 0.46, mr, mr * 1.25)
        rgb(c, (0.35, 0.03, 0.06))
        c.fill_preserve()
        stroke(c, bw * 0.8)
    elif kind == "angry":
        c.move_to(-r * 0.14, r * 0.48)
        c.curve_to(-r * 0.05, r * 0.40, r * 0.05, r * 0.40, r * 0.14, r * 0.48)
        stroke(c, bw)
    elif kind == "oops":
        c.move_to(-r * 0.18, r * 0.44)
        for k in range(4):
            x = -r * 0.18 + (k + 1) * r * 0.09
            c.line_to(x - r * 0.045, r * (0.40 if k % 2 == 0 else 0.48))
        c.line_to(r * 0.18, r * 0.44)
        stroke(c, bw * 0.9)
    elif kind == "disgust":
        c.move_to(-r * 0.16, r * 0.46)
        c.curve_to(-r * 0.06, r * 0.38, r * 0.04, r * 0.52, r * 0.16, r * 0.42)
        stroke(c, bw)
    c.restore()


def head(c, x, y, r, kind="neutral", look=(0, 0), tilt=0.0, blink=0.0, squash=1.0):
    c.save()
    c.translate(x, y)
    c.rotate(tilt)
    c.scale(1.0 / math.sqrt(squash), math.sqrt(squash))
    lw = r * 0.06
    circle(c, 0, 0, r)
    rgb(c, HEAD_SH)
    c.fill()
    # lit part: a circle shifted right/down leaves the lavender crescent on the left
    c.save()
    circle(c, 0, 0, r)
    c.clip()
    circle(c, r * 0.17, r * 0.05, r * 0.97)
    rgb(c, HEAD)
    c.fill()
    c.restore()
    circle(c, 0, 0, r)
    stroke(c, lw)
    face(c, r, kind, look, blink)
    c.restore()


def _shoe(c, x, y, s, side):
    c.save()
    c.translate(x + side * 9 * s, y)
    ellipse(c, 0, 0, 22 * s, 11 * s)
    rgb(c, INK)
    c.fill()
    c.restore()


def _hoodie_path(c, x, top, hip, s):
    """Bell-shaped hoodie: narrow at the neck, sloping round shoulders, almost straight sides, rounded hem."""
    hw = 132 * s
    c.new_path()
    c.move_to(x - 90 * s, top + 60 * s)
    c.curve_to(x - 142 * s, top + 62 * s, x - 164 * s, top + 100 * s, x - 164 * s, top + 175 * s)
    c.curve_to(x - 164 * s, top + 250 * s, x - hw - 6 * s, hip - 90 * s, x - hw, hip - 26 * s)
    c.curve_to(x - hw + 2 * s, hip - 4 * s, x - hw + 14 * s, hip, x - hw + 30 * s, hip)
    c.line_to(x + hw - 30 * s, hip)
    c.curve_to(x + hw - 14 * s, hip, x + hw - 2 * s, hip - 4 * s, x + hw, hip - 26 * s)
    c.curve_to(x + hw + 6 * s, hip - 90 * s, x + 164 * s, top + 250 * s, x + 164 * s, top + 175 * s)
    c.curve_to(x + 164 * s, top + 100 * s, x + 142 * s, top + 62 * s, x + 90 * s, top + 60 * s)
    c.close_path()


HX = 0.8  # hood width relative to the drawn curves


def _hood_curves(c, x, top, s, side):
    """Outline of one side of the hood roll: from the V out along the collar, round the puffy shoulder lump and
    back in behind the head."""
    c.move_to(x + side * 6 * HX * s, top + 96 * s)
    c.curve_to(x + side * 50 * HX * s, top + 120 * s, x + side * 110 * HX * s, top + 132 * s, x + side * 152 * HX * s, top + 126 * s)
    c.curve_to(x + side * 190 * HX * s, top + 118 * s, x + side * 196 * HX * s, top + 64 * s, x + side * 168 * HX * s, top + 40 * s)
    c.curve_to(x + side * 150 * HX * s, top + 20 * s, x + side * 112 * HX * s, top + 8 * s, x + side * 70 * HX * s, top + 6 * s)


def _hood_path(c, x, top, s, side):
    c.new_path()
    _hood_curves(c, x, top, s, side)
    c.close_path()  # the closing edge runs down along the V, so the white neck shows between the two sides


def needy(c, x, y, s=1.0, kind="neutral", look=(0, 0), hand_l=None, hand_r=None, bob=0.0, tilt=0.0, blink=0.0,
          prop_r=None, prop_l=None, shadow=True, squash=1.0, legs=True, head_on=True, bends=None):
    """Just Needy standing, feet at (x, y), drawn after the owner's character sheet: hood rolled thick round the
    neck behind the head, white V of the neck under the chin, drawstrings, rounded shoulders, ribbed hem, darker
    blue folds; stick arms come out of the hoodie's sides (as in the phone-call video).
    hand_l / hand_r: hand target points (world) or None for a relaxed arm.
    prop_r / prop_l: callables prop(c, hand_x, hand_y, s) drawn in that hand (over the arm)."""
    g = GEOM
    P = body_points(x, y, s, bob)
    lw = g["lw"] * s
    if shadow:
        c.save()
        c.translate(x, y)
        c.scale(1, 0.2)
        rg = cairo.RadialGradient(0, 0, 0, 0, 0, 200 * s)
        rg.add_color_stop_rgba(0, 0, 0, 0, 0.45)
        rg.add_color_stop_rgba(1, 0, 0, 0, 0)
        c.set_source(rg)
        circle(c, 0, 0, 200 * s)
        c.fill()
        c.restore()
    top, hip = P["top"], P["hip"]
    # legs
    for side in ((-1, 1) if legs else ()):
        lx = x + side * 44 * s
        lin(c, [(lx, hip - 10 * s), (lx, y - 6 * s)], lw)
        _shoe(c, lx, y - 6 * s, s, side)
    if OUTFIT == "tube":
        _tube_body(c, x, top, hip, s, lw)
    else:
        _hoodie_parts(c, x, top, hip, s, lw)
    # head (over the body)
    hx, hy = P["head"]
    if head_on:
        head(c, hx, hy, P["r"], kind, look, tilt, blink, squash)
    _arms(c, P, x, s, lw, hand_l, hand_r, prop_l, prop_r, bends)
    return P


def _tube_body(c, x, top, hip, s, lw):
    """The plain blue body of the phone-call video: a soft tube, a little narrower at the hem, shaded on the
    right, a soft highlight on the left."""
    wt, wb = TUBE["w_top"] / 2 * s, TUBE["w_bot"] / 2 * s
    rt, rb = 70 * s, 40 * s
    c.new_path()
    c.move_to(x - wt, top + rt)
    c.curve_to(x - wt, top + rt * 0.3, x - wt + rt * 0.3, top, x - wt + rt, top)
    c.line_to(x + wt - rt, top)
    c.curve_to(x + wt - rt * 0.3, top, x + wt, top + rt * 0.3, x + wt, top + rt)
    c.curve_to(x + wt + 4 * s, hip - 200 * s, x + wb + 2 * s, hip - 80 * s, x + wb, hip - rb)
    c.curve_to(x + wb, hip - rb * 0.3, x + wb - rb * 0.3, hip, x + wb - rb, hip)
    c.line_to(x - wb + rb, hip)
    c.curve_to(x - wb + rb * 0.3, hip, x - wb, hip - rb * 0.3, x - wb, hip - rb)
    c.curve_to(x - wb - 2 * s, hip - 80 * s, x - wt - 4 * s, hip - 200 * s, x - wt, top + rt)
    c.close_path()
    path = c.copy_path()
    rgb(c, HOOD)
    c.fill_preserve()
    c.save()
    c.clip()
    c.new_path()
    ellipse(c, x - 52 * s, top + 160 * s, 150 * s, 330 * s)
    c.rectangle(x - 400 * s, top - 200 * s, 800 * s, 900 * s)
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    rgb(c, HOOD_SH, 0.6)
    c.fill()
    c.set_fill_rule(cairo.FILL_RULE_WINDING)
    c.new_path()
    c.move_to(x - wt + 30 * s, top + 150 * s)
    c.curve_to(x - wt + 22 * s, top + 220 * s, x - wt + 24 * s, hip - 110 * s, x - wb + 34 * s, hip - 50 * s)
    stroke(c, 14 * s, HOOD_LT, 0.45)
    c.restore()
    c.new_path()
    c.append_path(path)
    stroke(c, lw)


def _hoodie_parts(c, x, top, hip, s, lw):
    # body
    _hoodie_path(c, x, top, hip, s)
    rgb(c, HOOD)
    c.fill_preserve()
    c.save()
    c.clip()
    # shade: the right side and the ribbed hem
    ellipse(c, x - 70 * s, top + 120 * s, 190 * s, 330 * s)
    c.rectangle(x - 400 * s, top - 200 * s, 800 * s, 900 * s)
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    rgb(c, HOOD_SH, 0.55)
    c.fill()
    c.set_fill_rule(cairo.FILL_RULE_WINDING)
    c.rectangle(x - 200 * s, hip - 34 * s, 400 * s, 40 * s)
    rgb(c, HOOD_SH, 0.75)
    c.fill()
    for k in range(-7, 8):
        lin(c, [(x + k * 18 * s, hip - 30 * s), (x + k * 18 * s, hip - 4 * s)], 2.5 * s, (0.01, 0.2, 0.6), 0.6)
    c.restore()
    lin(c, [(x - 132 * s, hip - 34 * s), (x + 132 * s, hip - 34 * s)], 4 * s, INK, 0.8)
    _hoodie_path(c, x, top, hip, s)
    stroke(c, lw)
    # fold strokes on the chest sides (as on the owner's drawing)
    for side in (-1, 1):
        c.new_path()
        c.move_to(x + side * 112 * s, top + 120 * s)
        c.curve_to(x + side * 86 * s, top + 180 * s, x + side * 82 * s, top + 230 * s, x + side * 88 * s, top + 280 * s)
        stroke(c, 6 * s, (0.01, 0.24, 0.66), 0.9)
    # white neck in the V (mostly under the chin)
    c.new_path()
    c.move_to(x - 70 * s, top + 6 * s)
    c.line_to(x, top + 100 * s)
    c.line_to(x + 70 * s, top + 6 * s)
    c.close_path()
    rgb(c, HEAD)
    c.fill()
    # hood roll on both shoulders, with its dark folds
    for side in (-1, 1):
        _hood_path(c, x, top, s, side)
        rgb(c, HOOD)
        c.fill_preserve()
        c.save()
        c.clip()
        c.new_path()
        c.move_to(x + side * 70 * HX * s, top + 92 * s)
        c.curve_to(x + side * 105 * HX * s, top + 70 * s, x + side * 140 * HX * s, top + 64 * s, x + side * 166 * HX * s, top + 74 * s)
        stroke(c, 12 * s, HOOD_SH, 0.9)
        c.new_path()
        c.move_to(x + side * 112 * HX * s, top + 28 * s)
        c.curve_to(x + side * 140 * HX * s, top + 30 * s, x + side * 160 * HX * s, top + 40 * s, x + side * 170 * HX * s, top + 56 * s)
        stroke(c, 9 * s, HOOD_LT, 0.45)
        c.restore()
        c.new_path()
        _hood_curves(c, x, top, s, side)
        stroke(c, lw * 1.15)
    # V edges
    lin(c, [(x - 70 * s, top + 6 * s), (x, top + 100 * s), (x + 70 * s, top + 6 * s)], lw * 0.9)
    # drawstrings
    for side in (-1, 1):
        sx = x + side * 34 * s
        for w_, col in ((16 * s, INK), (8 * s, HOOD_LT)):
            c.new_path()
            c.move_to(sx, top + 92 * s)
            c.line_to(sx + side * 4 * s, top + 205 * s)
            stroke(c, w_, col)
        circle(c, sx + side * 4 * s, top + 211 * s, 10 * s)
        fill_stroke(c, HOOD_LT, 4 * s)


def _arms(c, P, x, s, lw, hand_l, hand_r, prop_l, prop_r, bends=None):
    g = GEOM
    # arms: black sticks out of the hoodie's sides
    hands = {}
    for side, tgt, prop in ((-1, hand_l, prop_l), (1, hand_r, prop_r)):
        sx, sy = P["shoulder_l"] if side < 0 else P["shoulder_r"]
        if tgt is None:
            tgt = (sx + side * 36 * s, sy + 220 * s)
        # elbow always bends outward, away from the face and the body
        cands = [_ik(sx, sy, tgt[0], tgt[1], g["upper"] * s, g["lower"] * s, bend) for bend in (1, -1)]
        (ex, ey), (hx2, hy2) = max(cands, key=lambda q: side * q[0][0])
        if bends and side in bends:  # a pose that needs the elbow the other way (lying down)
            (ex, ey), (hx2, hy2) = cands[0] if bends[side] > 0 else cands[1]
        lin(c, [(sx, sy), (ex, ey), (hx2, hy2)], lw * 0.95)
        circle(c, hx2, hy2, 11 * s)
        rgb(c, INK)
        c.fill()
        hands[side] = (hx2, hy2)
        if prop:
            prop(c, hx2, hy2, s)
    P["hands"] = hands


# ------------------------------------------------------------------ props
MINT = (0.16, 0.78, 0.66)
MINT_SH = (0.08, 0.58, 0.50)


def deodorant(c, x, y, s=1.0, cap=0.0, stick=0.15, rot=0.0, cap_rot=0.0, dial=0.0, cap_dx=0.0):
    """The deodorant: mint body, white label 'FRESH', white stick, mint cap.
    (x, y) is the centre of the body; cap 0 = on, 1 = lifted away (cap_off distance); stick 0..1 how far the
    white stick sticks out (1 = 'not that much!' = very long); dial: turns of the bottom dial (stripes move)."""
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    w, h = 84, 170
    lw = 6
    # stick (behind the cap)
    st_h = 10 + stick * 520
    rrect(c, -w * 0.40, -h / 2 - st_h, w * 0.80, st_h + 20, 22)
    fill_stroke(c, (0.97, 0.97, 0.99), lw)
    # body
    rrect(c, -w / 2, -h / 2, w, h, 22)
    rgb(c, MINT)
    c.fill_preserve()
    c.save()
    c.clip_preserve()
    c.new_path()
    c.rectangle(w * 0.18, -h, w, h * 2)
    rgb(c, MINT_SH, 0.6)
    c.fill()
    c.restore()
    stroke(c, lw)
    rrect(c, -w * 0.32, -h * 0.22, w * 0.64, h * 0.34, 8)
    fill_stroke(c, (1, 1, 1), 4)
    font(c, 15)
    rgb(c, MINT_SH)
    c.move_to(-c.text_extents("FRESH").x_advance / 2, h * 0.02)
    c.show_text("FRESH")
    # bottom dial
    rrect(c, -w * 0.36, h / 2 - 6, w * 0.72, 34, 10)
    fill_stroke(c, MINT_SH, lw)
    c.save()
    rrect(c, -w * 0.36, h / 2 - 6, w * 0.72, 34, 10)
    c.clip()
    for k in range(-3, 5):
        xx = ((k * 16 + dial * 64) % 128) - 64
        lin(c, [(xx, h / 2 - 4), (xx, h / 2 + 26)], 4, INK, 0.6)
    c.restore()
    # cap
    if cap < 1.0 or True:
        cy = -h / 2 - cap * 260
        c.save()
        c.translate(cap_dx, cy)
        c.rotate(cap_rot)
        rrect(c, -w / 2 - 4, -78, w + 8, 92, 24)
        rgb(c, MINT)
        c.fill_preserve()
        stroke(c, lw)
        lin(c, [(-w / 2 + 6, -10), (w / 2 - 6, -10)], 4, MINT_SH)
        c.restore()
    c.restore()


def stink(c, x, y, s, t, a=1.0, seed=0, side=1, drift=0.0):
    """Green wavy stink lines rising from (x, y), drifting outward by `drift` px over their height."""
    if a <= 0.01:
        return
    for k in range(3):
        ph = (t * 0.9 + k / 3 + seed * 0.17) % 1.0
        al = a * math.sin(math.pi * ph)
        bx = x + side * (k - 1) * 26 * s
        c.new_path()
        for i in range(12):
            q = i / 11
            yy = y - (ph * 90 + q * 120) * s
            xx = bx + math.sin(q * 6 + t * 7 + k) * 14 * s + side * (ph * 0.4 + q * 0.6) * drift * s
            if i == 0:
                c.move_to(xx, yy)
            else:
                c.line_to(xx, yy)
        stroke(c, 11 * s, GREEN_STINK, min(1.0, al * 1.15))


def fly(c, x, y, s, t, a=1.0):
    if a <= 0.01:
        return
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    wing = 0.6 + 0.4 * math.sin(t * 90)
    for side in (-1, 1):
        ellipse(c, side * 12, -12, 13, 9 * wing)
        rgb(c, (0.85, 0.92, 1.0), 0.75 * a)
        c.fill_preserve()
        stroke(c, 2.5, INK, 0.7 * a)
    ellipse(c, 0, 0, 12, 9)
    rgb(c, INK, a)
    c.fill()
    circle(c, 9, -3, 6)
    rgb(c, (0.6, 0.05, 0.05), a)
    c.fill()
    c.restore()


def sparkle(c, x, y, r, a=1.0, col=(1, 1, 1)):
    if a <= 0.01 or r <= 0.5:
        return
    c.new_path()
    for k in range(8):
        ang = k * math.pi / 4
        rr = r if k % 2 == 0 else r * 0.28
        px, py = x + math.cos(ang) * rr, y + math.sin(ang) * rr
        c.line_to(px, py)
    c.close_path()
    rgb(c, col, a)
    c.fill()


def confetti(c, t, t0, seed=11, n=90):
    if t < t0:
        return
    rnd = random.Random(seed)
    k = t - t0
    cols = [(1, 0.83, 0.22), (0.2, 0.6, 1.0), (1, 0.35, 0.35), (0.35, 0.85, 0.45), (1, 1, 1)]
    for i in range(n):
        x0 = rnd.uniform(-60, 1140)
        vy = rnd.uniform(260, 520)
        y = -40 - rnd.uniform(0, 500) + k * vy
        x = x0 + math.sin(k * rnd.uniform(2, 5) + i) * 30
        c.save()
        c.translate(x, y)
        c.rotate(k * rnd.uniform(-8, 8) + i)
        c.rectangle(-9, -5, 18, 10)
        rgb(c, cols[i % len(cols)])
        c.fill()
        c.restore()
