"""Drawings for "3 MORE Secret Advantages of Being Short", in the look of part 1 (measured from the part-1 video):
round white heads with a thick dark outline and a soft grey shade, thick black brows, brown hair caps (the short kid
has a little bun), tube bodies in flat colour (the tall guy blue, the short kid orange with a small pocket), thin
black stick arms and legs. Rooms are lit, cel-shaded, with depth: a gym wall (hook), a snowy schoolyard, a bus, a
cinema lobby.

All drawing is cairo; a person stands with feet at (x, y). Sizes are in px of the 1080x1920 frame at zoom 1.
"""
import math
import random

import cairo

INK = (0.07, 0.07, 0.09)
HEAD = (0.97, 0.97, 0.955)
HEAD_SH = (0.84, 0.84, 0.87)
HAIR = (0.50, 0.30, 0.17)
HAIR_LT = (0.62, 0.39, 0.23)
BLUE, BLUE_SH = (0.13, 0.30, 0.75), (0.09, 0.21, 0.56)
ORANGE, ORANGE_SH = (0.96, 0.64, 0.11), (0.85, 0.50, 0.06)
SKY = {"purple": (0.36, 0.25, 0.70), "grey": (0.45, 0.47, 0.52), "teal": (0.11, 0.52, 0.62), "red": (0.80, 0.20, 0.18),
       "green": (0.20, 0.55, 0.30)}
FONT = "Montserrat"


def rgb(c, col, a=1.0):
    c.set_source_rgba(col[0], col[1], col[2], a)


def circle(c, x, y, r):
    c.new_sub_path()
    c.arc(x, y, r, 0, 2 * math.pi)


def rrect(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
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


def fill_stroke(c, col, w, line=INK):
    rgb(c, col)
    c.fill_preserve()
    stroke(c, w, line)


def lin(c, pts, w, col=INK, a=1.0):
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    stroke(c, w, col, a)


def text(c, s, x, y, size, col=(1, 1, 1), anchor="c", outline=0.0, a=1.0):
    c.select_font_face("Montserrat ExtraBold")
    c.set_font_size(size)
    e = c.text_extents(s)
    dx = {"c": -e.x_advance / 2, "l": 0, "r": -e.x_advance}[anchor]
    c.move_to(x + dx, y)
    c.text_path(s)
    if outline:
        rgb(c, INK, a)
        c.set_line_width(outline)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.stroke_preserve()
    rgb(c, col, a)
    c.fill()
    return e.x_advance


# ------------------------------------------------------------------ faces
def face(c, r, kind, look=(0.0, 0.0), blink=0.0):
    """Face inside a head of radius r centred on (0, 0). kind: smug, happy, grin, worried, shocked, sleep, sad,
    sly, neutral."""
    lx, ly = look[0] * r * 0.08, look[1] * r * 0.06
    ex, ey = r * 0.33, -r * 0.05
    bw = r * 0.085
    c.save()
    c.translate(lx, ly)
    if kind in ("smug", "sly", "neutral"):
        # thick brows, half-closed lids with the pupil under them
        tilt = {"smug": 0.12, "sly": 0.2, "neutral": 0.0}[kind]
        for s in (-1, 1):
            lin(c, [(s * ex - r * 0.2, ey - r * 0.26 + s * tilt * r * 0.2), (s * ex + r * 0.2, ey - r * 0.3)], bw)
            c.save()
            c.translate(s * ex, ey)
            c.new_path()
            c.arc(0, 0, r * 0.11, 0, math.pi)
            rgb(c, INK)
            c.fill()
            lin(c, [(-r * 0.17, 0), (r * 0.17, 0)], bw * 0.85)
            c.restore()
        c.new_path()
        if kind == "neutral":
            lin(c, [(-r * 0.12, r * 0.36), (r * 0.12, r * 0.36)], bw * 0.7)
        else:
            c.move_to(-r * 0.16, r * 0.32)
            c.curve_to(-r * 0.05, r * 0.44, r * 0.12, r * 0.42, r * 0.2, r * 0.26)
            stroke(c, bw * 0.75)
    elif kind in ("happy", "grin"):
        for s in (-1, 1):
            lin(c, [(s * ex - r * 0.18, ey - r * 0.32), (s * ex + r * 0.16, ey - r * 0.36)], bw)
            c.new_path()
            c.arc(s * ex, ey + r * 0.04, r * 0.12, math.pi * 1.1, math.pi * 1.9)
            stroke(c, bw * 0.8)
        c.new_path()
        c.move_to(-r * 0.3, r * 0.2)
        c.curve_to(-r * 0.25, r * 0.62, r * 0.25, r * 0.62, r * 0.3, r * 0.2)
        c.close_path()
        rgb(c, (0.35, 0.05, 0.08))
        c.fill_preserve()
        c.save()
        c.clip_preserve()
        c.rectangle(-r * 0.32, r * 0.18, r * 0.64, r * 0.11)
        rgb(c, (1, 1, 1))
        c.fill()
        c.restore()
        stroke(c, bw * 0.7)
    elif kind in ("worried", "shocked"):
        big = 1.35 if kind == "shocked" else 1.0
        for s in (-1, 1):
            lin(c, [(s * ex - r * 0.18, ey - r * 0.34 - s * r * 0.05), (s * ex + r * 0.18, ey - r * 0.34 + s * r * 0.05)]
                if kind == "worried" else [(s * ex - r * 0.17, ey - r * 0.42), (s * ex + r * 0.17, ey - r * 0.44)], bw)
            circle(c, s * ex, ey, r * 0.15 * big)
            fill_stroke(c, (1, 1, 1), bw * 0.6)
            circle(c, s * ex + lx * 0.3, ey + r * 0.02, r * 0.06)
            rgb(c, INK)
            c.fill()
        c.new_path()
        if kind == "shocked":
            c.save()
            c.translate(0, r * 0.4)
            c.scale(1, 1.3)
            circle(c, 0, 0, r * 0.1)
            c.restore()
            rgb(c, (0.35, 0.05, 0.08))
            c.fill_preserve()
            stroke(c, bw * 0.6)
        else:
            c.move_to(-r * 0.16, r * 0.38)
            for k in range(4):
                c.curve_to(-r * 0.16 + (k + 0.25) * r * 0.08, r * 0.33, -r * 0.16 + (k + 0.75) * r * 0.08, r * 0.43,
                           -r * 0.16 + (k + 1) * r * 0.08, r * 0.38)
            stroke(c, bw * 0.6)
    elif kind == "sleep":
        for s in (-1, 1):
            c.new_path()
            c.arc(s * ex, ey - r * 0.02, r * 0.12, math.pi * 0.15, math.pi * 0.85)
            stroke(c, bw * 0.8)
        circle(c, 0, r * 0.38, r * 0.05)
        stroke(c, bw * 0.55)
    elif kind == "sad":
        for s in (-1, 1):
            lin(c, [(s * ex - r * 0.18, ey - r * 0.26), (s * ex + r * 0.16, ey - r * 0.38 if s < 0 else ey - r * 0.2)]
                if s < 0 else [(s * ex - r * 0.16, ey - r * 0.38), (s * ex + r * 0.18, ey - r * 0.26)], bw)
            c.new_path()
            c.arc(s * ex, ey + r * 0.02, r * 0.1, 0, math.pi)
            rgb(c, INK)
            c.fill()
            lin(c, [(s * ex - r * 0.15, ey + r * 0.02), (s * ex + r * 0.15, ey + r * 0.02)], bw * 0.7)
        c.new_path()
        c.move_to(-r * 0.15, r * 0.42)
        c.curve_to(-r * 0.05, r * 0.32, r * 0.05, r * 0.32, r * 0.15, r * 0.42)
        stroke(c, bw * 0.7)
    c.restore()


def sweat(c, x, y, s):
    c.new_path()
    c.move_to(x, y - s)
    c.curve_to(x + s * 0.7, y - s * 0.1, x + s * 0.6, y + s * 0.7, x, y + s * 0.7)
    c.curve_to(x - s * 0.6, y + s * 0.7, x - s * 0.7, y - s * 0.1, x, y - s)
    rgb(c, (0.35, 0.72, 0.98))
    c.fill_preserve()
    stroke(c, s * 0.12)


def head(c, x, y, r, kind, hair="cap", look=(0, 0), tilt=0.0, splat=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(tilt)
    lw = r * 0.075
    circle(c, 0, 0, r)
    rgb(c, HEAD)
    c.fill_preserve()
    c.save()
    c.clip()
    circle(c, -r * 0.22, -r * 0.2, r * 1.02)
    c.rectangle(-r * 2, -r * 2, r * 4, r * 4)
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    rgb(c, HEAD_SH, 0.9)
    c.fill()
    c.set_fill_rule(cairo.FILL_RULE_WINDING)
    c.restore()
    circle(c, 0, 0, r)
    stroke(c, lw)
    # hair cap over the top of the head
    c.new_path()
    c.arc(0, 0, r * 1.02, math.pi * 1.08, math.pi * 1.92)
    c.curve_to(r * 0.7, -r * 0.55, r * 0.2, -r * 0.72, -r * 0.1, -r * 0.62)
    c.curve_to(-r * 0.45, -r * 0.55, -r * 0.8, -r * 0.4, -r * 0.95, -r * 0.25)
    c.close_path()
    fill_stroke(c, HAIR, lw * 0.9)
    c.new_path()
    c.arc(0, 0, r * 0.9, math.pi * 1.25, math.pi * 1.5)
    stroke(c, lw * 0.6, HAIR_LT, 0.8)
    if hair == "bun":
        circle(c, r * 0.02, -r * 1.08, r * 0.24)
        fill_stroke(c, HAIR, lw * 0.85)
    face(c, r, kind, look)
    if splat:
        c.save()
        circle(c, 0, 0, r * 0.98)
        c.clip()
        rnd = random.Random(5)
        for k in range(14):
            a = rnd.uniform(0, 2 * math.pi)
            d = rnd.uniform(0, r * 0.55) * splat
            circle(c, math.cos(a) * d, math.sin(a) * d + r * 0.05, r * rnd.uniform(0.18, 0.36) * min(1, splat * 1.4))
            rgb(c, (1, 1, 1))
            c.fill()
        c.restore()
        for k in range(5):
            a = -0.4 + k * 0.5
            circle(c, math.cos(a) * r * 0.9 * (0.6 + 0.5 * splat), math.sin(a) * r * 0.9 * (0.6 + 0.5 * splat),
                   r * 0.09 * splat)
            fill_stroke(c, (1, 1, 1), lw * 0.4)
    c.restore()


def person(c, x, y, who="tall", kind="smug", look=(0, 0), pose="stand", arm=None, tilt=0.0, bob=0.0, splat=0.0,
           s=1.0, shadow=True, sweat_drop=False, arm_side=1, prop=None):
    """who: tall (blue, hair cap) or short (orange, bun).
    pose: stand (feet at x, y), cramped (sitting, side view, hips on the seat at x, y, knees up at his chin),
    lie (lying on his back across a seat, head to the left, hips at x, y on the seat, feet up).
    arm: None, 'point', 'wave', 'up', 'hold'."""
    tall = who == "tall"
    r = (112 if tall else 98) * s
    bw = (150 if tall else 132) * s
    bh = (360 if tall else 165) * s
    leg = (150 if tall else 62) * s
    col, sh = (BLUE, BLUE_SH) if tall else (ORANGE, ORANGE_SH)
    lw = 7.5 * s
    if shadow and pose == "stand":
        c.save()
        c.translate(x, y)
        c.scale(1, 0.22)
        circle(c, 0, 0, bw * 0.8)
        rgb(c, (0, 0, 0), 0.25)
        c.fill()
        c.restore()
    c.save()
    c.translate(x, y)
    hip = -leg + bob
    if pose == "lie":
        # legs (world coords): from the hips up to the feet resting high on the right
        for k, dy in enumerate((-0.2, 0.2)):
            hy = -bw / 2 + bw / 2 + dy * bw
            knee = (leg * 1.1 + k * 10 * s, hy - leg * 0.9)
            foot = (leg * 2.1 + k * 14 * s, hy - leg * 1.5 - k * 8 * s)
            lin(c, [(0, hy), knee, foot], lw)
            c.save()
            c.translate(*foot)
            c.rotate(-0.9)
            c.scale(1.6, 1)
            circle(c, 0, 0, 7 * s)
            rgb(c, INK)
            c.fill()
            c.restore()
        c.rotate(-math.pi / 2)
        hip = 0
    elif pose == "stand":
        for sx in (-0.22, 0.22):
            lin(c, [(sx * bw, hip), (sx * bw, -4 * s)], lw)
            c.save()
            c.translate(sx * bw + (8 if sx > 0 else -8) * s, -4 * s)
            c.scale(1.6, 1)
            circle(c, 0, 0, 7 * s)
            rgb(c, INK)
            c.fill()
            c.restore()
    elif pose == "cramped":
        hip = 0
    top = hip - bh
    rrect(c, -bw / 2, top, bw, bh + 6 * s, bw * 0.42)
    rgb(c, col)
    c.fill_preserve()
    c.save()
    c.clip_preserve()
    c.new_path()
    c.rectangle(bw * 0.18, top - 10, bw, bh + 30)
    rgb(c, sh, 0.55)
    c.fill()
    c.restore()
    stroke(c, lw)
    if not tall:
        rrect(c, -bw * 0.12, hip - bh * 0.42, bw * 0.2, bw * 0.2, 4 * s)
        stroke(c, 3.5 * s, sh)
    if pose == "cramped":
        # thighs up to the chin, shins straight down to the floor: knees in his face
        for k in range(2):
            hx = bw * (0.1 + 0.12 * k)
            knee = (bw * (0.72 + 0.08 * k), top + r * 0.05 - k * 10 * s)
            foot = (bw * (0.85 + 0.08 * k), leg * 1.6)
            lin(c, [(hx, -bw * 0.1), knee, foot], lw * 1.1)
            circle(c, knee[0], knee[1], 10 * s)
            rgb(c, INK)
            c.fill()
            c.save()
            c.translate(foot[0] + 8 * s, foot[1])
            c.scale(1.6, 1)
            circle(c, 0, 0, 7 * s)
            rgb(c, INK)
            c.fill()
            c.restore()
    sy = top + bh * 0.12
    for side in (-1, 1):
        a = arm if side == arm_side else None
        if a == "point":
            pts = [(side * bw * 0.45, sy), (side * bw * 0.9, sy - 20 * s), (side * bw * 1.35, sy - 40 * s)]
        elif a == "up":
            pts = [(side * bw * 0.45, sy), (side * bw * 0.7, sy - 90 * s), (side * bw * 0.75, sy - 170 * s)]
        elif a == "wave":
            pts = [(side * bw * 0.45, sy), (side * bw * 0.85, sy - 60 * s), (side * bw * 0.95, sy - 140 * s)]
        elif a == "hold":
            pts = [(side * bw * 0.45, sy), (side * bw * 0.85, sy + bh * 0.15), (side * bw * 1.05, sy - 10 * s)]
        elif pose == "cramped":
            pts = [(side * bw * 0.45, sy), (bw * 0.45 + side * 10 * s, sy + 40 * s), (bw * 0.7, top + r * 0.3)]
        elif pose == "lie" and side == 1:
            pts = [(bw * 0.45, sy), (bw * 0.75, top - r * 0.2), (bw * 0.25, top - r * 0.55)]
        elif pose == "lie":
            pts = [(-bw * 0.45, sy), (-bw * 0.75, top - r * 0.2), (-bw * 0.25, top - r * 0.55)]
        else:
            pts = [(side * bw * 0.45, sy), (side * bw * 0.62, sy + bh * 0.35), (side * bw * 0.66, sy + bh * 0.62)]
        lin(c, pts, lw * 0.85)
        circle(c, pts[-1][0], pts[-1][1], 6.5 * s)
        rgb(c, INK)
        c.fill()
        if a and prop:
            prop(c, pts[-1][0], pts[-1][1])
    hx, hy = 0, top - r * 0.82
    head(c, hx, hy, r, kind, "cap" if tall else "bun", look, tilt, splat)
    if sweat_drop:
        sweat(c, hx + r * 0.85, hy - r * 0.45, r * 0.22)
    if pose == "cramped":
        # the knees are in front of the chin
        for k in range(2):
            circle(c, bw * (0.72 + 0.08 * k), top + r * 0.05 - k * 10 * s, 10 * s)
            rgb(c, INK)
            c.fill()
    c.restore()


def snow_splat(c, x, y, r, k, seed=2):
    """A snowball burst at (x, y): a white lump with a blue shade, chunks flying out (k: 0..1 since the hit)."""
    rnd = random.Random(seed)
    grow = min(1.0, k * 5)
    c.new_path()
    n = 11
    for i in range(n + 1):
        a = i / n * 2 * math.pi
        rr = r * grow * (0.8 + 0.35 * ((i * 7919) % 5) / 4)
        px, py = x + math.cos(a) * rr, y + math.sin(a) * rr * 0.85
        if i == 0:
            c.move_to(px, py)
        else:
            c.line_to(px, py)
    c.close_path()
    rgb(c, (1, 1, 1))
    c.fill_preserve()
    stroke(c, r * 0.07, (0.45, 0.6, 0.85))
    circle(c, x + r * 0.2 * grow, y + r * 0.25 * grow, r * 0.45 * grow)
    rgb(c, (0.82, 0.89, 0.98))
    c.fill()
    for i in range(9):
        a = rnd.uniform(0, 2 * math.pi)
        d = r * (0.9 + k * 3.2) * rnd.uniform(0.7, 1.2)
        fall = k * k * r * 2.5
        circle(c, x + math.cos(a) * d, y + math.sin(a) * d + fall, r * rnd.uniform(0.1, 0.2) * max(0, 1 - k))
        rgb(c, (1, 1, 1))
        c.fill_preserve()
        stroke(c, r * 0.03, (0.45, 0.6, 0.85))


def dashed_box(c, x, y, w, h, col, label, a=1.0, size=44):
    c.save()
    c.set_dash([26, 16])
    c.rectangle(x, y, w, h)
    rgb(c, col, a)
    c.set_line_width(8)
    c.stroke()
    c.restore()
    c.rectangle(x, y, w, h)
    rgb(c, col, 0.12 * a)
    c.fill()
    c.select_font_face("Montserrat ExtraBold")
    c.set_font_size(size)
    e = c.text_extents(label)
    rrect(c, x, y - size * 1.45, e.x_advance + size * 0.8, size * 1.35, 10)
    rgb(c, col, a)
    c.fill()
    c.move_to(x + size * 0.4, y - size * 0.42)
    rgb(c, INK, a)
    c.show_text(label)


def pill(c, x, y, label, bg=(0.85, 0.15, 0.15), fg=(1, 1, 1), size=40, a=1.0, anchor="c"):
    c.select_font_face("Montserrat ExtraBold")
    c.set_font_size(size)
    e = c.text_extents(label)
    w, h = e.x_advance + size * 1.0, size * 1.5
    x0 = {"c": x - w / 2, "l": x, "r": x - w}[anchor]
    rrect(c, x0, y - h / 2, w, h, h / 2)
    rgb(c, bg, a)
    c.fill_preserve()
    stroke(c, 5, INK, a)
    c.move_to(x0 + size * 0.5, y + size * 0.36)
    rgb(c, fg, a)
    c.show_text(label)
    return x0, w


def head_pos(who, x, y, s=1.0, pose="stand"):
    """(x, y, r) of the head centre for a person drawn with person(c, x, y, who, pose=pose, s=s)."""
    tall = who == "tall"
    r, bh, leg = (112, 360, 150) if tall else (98, 165, 62)
    if pose == "stand":
        return x, y - (leg + bh + r * 0.82) * s, r * s
    if pose == "cramped":
        return x, y - (bh + r * 0.82) * s, r * s
    return x - (bh + r * 0.82) * s, y, r * s


# ------------------------------------------------------------------ props
def snowball(c, x, y, r, trail=None):
    if trail:
        tx, ty = trail
        g = cairo.LinearGradient(x, y, x - tx, y - ty)
        g.add_color_stop_rgba(0, 1, 1, 1, 0.7)
        g.add_color_stop_rgba(1, 1, 1, 1, 0)
        c.set_source(g)
        c.set_line_width(r * 1.6)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(x, y)
        c.line_to(x - tx, y - ty)
        c.stroke()
    circle(c, x, y, r)
    rgb(c, (0.99, 0.99, 1.0))
    c.fill_preserve()
    c.save()
    c.clip_preserve()
    circle(c, x - r * 0.3, y - r * 0.3, r * 1.05)
    c.rectangle(x - 3 * r, y - 3 * r, 6 * r, 6 * r)
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    rgb(c, (0.78, 0.84, 0.93))
    c.fill()
    c.set_fill_rule(cairo.FILL_RULE_WINDING)
    c.restore()
    stroke(c, r * 0.12)


def target(c, x, y, r, a=1.0):
    for k, col in enumerate([(0.9, 0.15, 0.15), (1, 1, 1), (0.9, 0.15, 0.15), (1, 1, 1), (0.9, 0.15, 0.15)]):
        circle(c, x, y, r * (1 - k * 0.2))
        rgb(c, col, a * 0.85)
        c.fill()
    circle(c, x, y, r)
    stroke(c, r * 0.04, INK, a)


def zzz(c, x, y, t, s=1.0):
    for k in range(3):
        ph = (t * 0.8 + k / 3) % 1
        text(c, "Z", x + ph * 70 * s + k * 8, y - ph * 160 * s, (34 + 22 * ph) * s, (1, 1, 1), outline=7 * s,
             a=min(1, 4 * ph) * (1 - ph))


def ticket(c, x, y, w, label, price, col, rot=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    h = w * 0.48
    rrect(c, -w / 2, -h / 2, w, h, 12)
    fill_stroke(c, col, 6)
    lin(c, [(w * 0.18, -h / 2 + 8), (w * 0.18, h / 2 - 8)], 4, INK, 0.5)
    text(c, label, -w * 0.15, -h * 0.02, w * 0.17, (1, 1, 1), outline=6)
    text(c, price, -w * 0.15, h * 0.33, w * 0.13, (1, 1, 1), outline=5)
    text(c, "ADMIT", w * 0.34, h * 0.08, w * 0.07, (1, 1, 1), outline=3)
    c.restore()


def sunglasses(c, x, y, r):
    for s in (-1, 1):
        rrect(c, x + s * r * 0.33 - r * 0.25, y - r * 0.16, r * 0.5, r * 0.3, r * 0.1)
        rgb(c, INK)
        c.fill()
        lin(c, [(x + s * r * 0.33 - r * 0.15, y - r * 0.1), (x + s * r * 0.33 - r * 0.05, y - r * 0.1)], r * 0.05,
            (1, 1, 1), 0.7)
    lin(c, [(x - r * 0.1, y - r * 0.05), (x + r * 0.1, y - r * 0.05)], r * 0.06)
    lin(c, [(x - r * 0.58, y - r * 0.08), (x - r * 0.95, y - r * 0.2)], r * 0.05)
    lin(c, [(x + r * 0.58, y - r * 0.08), (x + r * 0.95, y - r * 0.2)], r * 0.05)


# ------------------------------------------------------------------ rooms (each fills x 0..W, y 0..H at zoom 1)
W, H = 1080, 1920


def _grad(c, x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for p, col in stops:
        g.add_color_stop_rgb(p, *col)
    return g


def _floor_planks(c, y0, y1, col_a, col_b, n=9, x0=-1200, x1=2300):
    c.rectangle(x0, y0, x1 - x0, y1 - y0)
    c.set_source(_grad(c, 0, y0, 0, y1, [(0, col_a), (1, col_b)]))
    c.fill()
    # boards converge to a vanishing point above the room
    vx, vy = W / 2, y0 - 900
    for k in range(-n * 2, n * 3):
        bx = W / 2 + k * 150
        lin(c, [(vx + (bx - vx) * (y0 - vy) / (y1 - vy) * 0 + (bx - vx) * ((y0 - vy) / (y1 - vy)), y0), (bx, y1)],
            2.5, (0.35, 0.18, 0.06), 0.35)
    for j in range(1, 7):
        yy = y0 + (y1 - y0) * (j / 7) ** 1.6
        lin(c, [(x0, yy), (x1, yy)], 2, (0.35, 0.18, 0.06), 0.25)


def room_gym(c):
    """Hook: the height-check wall from part 1 (bricks above an orange rail, navy wainscot, wooden floor)."""
    c.rectangle(-1200, -400, 3500, 1500)
    c.set_source(_grad(c, 0, 0, 0, 1000, [(0, (0.80, 0.73, 0.60)), (1, (0.70, 0.62, 0.48))]))
    c.fill()
    for row in range(14):
        yy = -400 + row * 82
        off = 0 if row % 2 else 110
        lin(c, [(-1200, yy), (2300, yy)], 3, (0.55, 0.47, 0.35), 0.55)
        for k in range(-6, 16):
            xx = -1200 + off + k * 220
            lin(c, [(xx, yy), (xx, yy + 82)], 3, (0.55, 0.47, 0.35), 0.55)
    c.rectangle(-1200, 1000, 3500, 36)
    rgb(c, (0.93, 0.48, 0.12))
    c.fill()
    c.rectangle(-1200, 1036, 3500, 404)
    c.set_source(_grad(c, 0, 1036, 0, 1440, [(0, (0.10, 0.17, 0.40)), (1, (0.08, 0.13, 0.32))]))
    c.fill()
    for k in range(-6, 18):
        lin(c, [(-1200 + k * 200, 1060), (-1200 + k * 200, 1430)], 4, (0.06, 0.10, 0.26), 0.8)
    _floor_planks(c, 1440, 2600, (0.80, 0.50, 0.22), (0.92, 0.62, 0.30))
    # height board on the left
    rrect(c, 40, 640, 120, 800, 8)
    fill_stroke(c, (0.80, 0.55, 0.30), 5, (0.35, 0.2, 0.08))
    for k in range(40):
        yy = 660 + k * 19
        lin(c, [(70, yy), (110 if k % 5 == 0 else 92, yy)], 3, (0.3, 0.17, 0.06))


def snow_ground(c, y0):
    c.rectangle(-1500, y0, 4200, 2000)
    c.set_source(_grad(c, 0, y0, 0, y0 + 900, [(0, (0.86, 0.91, 0.98)), (1, (0.98, 0.99, 1.0))]))
    c.fill()
    for k, (x, w) in enumerate([(-300, 700), (420, 520), (900, 800), (1500, 600)]):
        c.new_path()
        c.move_to(x, y0 + 10)
        c.curve_to(x + w * 0.3, y0 - 70 - k * 8, x + w * 0.7, y0 - 60, x + w, y0 + 10)
        c.close_path()
        rgb(c, (0.93, 0.96, 1.0))
        c.fill()


def room_snow(c, t):
    """Point 1: a snowy schoolyard, afternoon, falling snow."""
    c.rectangle(-1500, -800, 4200, 2600)
    c.set_source(_grad(c, 0, -400, 0, 1300, [(0, (0.55, 0.68, 0.86)), (1, (0.86, 0.90, 0.96))]))
    c.fill()
    # the school far away
    c.rectangle(-500, 760, 2100, 520)
    rgb(c, (0.62, 0.42, 0.40))
    c.fill()
    for row in range(2):
        for k in range(14):
            rrect(c, -440 + k * 150, 820 + row * 210, 90, 120, 6)
            rgb(c, (0.85, 0.92, 1.0))
            c.fill()
    c.rectangle(-560, 720, 2220, 60)
    rgb(c, (0.92, 0.95, 1.0))
    c.fill()
    # fence
    for k in range(-10, 26):
        lin(c, [(-700 + k * 90, 1180), (-700 + k * 90, 1420)], 6, (0.35, 0.38, 0.45), 0.8)
    for yy in (1220, 1330):
        lin(c, [(-1200, yy), (2300, yy)], 5, (0.35, 0.38, 0.45), 0.8)
    snow_ground(c, 1420)


def snowfall(c, t, seed=3, n=70, x0=-200, x1=1300):
    rnd = random.Random(seed)
    for k in range(n):
        x = rnd.uniform(x0, x1) + math.sin(t * 1.3 + k) * 25
        sp = rnd.uniform(60, 140)
        y = (rnd.uniform(-200, 2000) + t * sp) % 2200 - 200
        r = rnd.uniform(4, 11)
        circle(c, x, y, r)
        rgb(c, (1, 1, 1), 0.85)
        c.fill()


def room_bus(c, t):
    """Point 2: inside a bus, side view: a row of windows with the street rushing by, seats, a yellow pole."""
    c.rectangle(-1500, -600, 4200, 3000)
    c.set_source(_grad(c, 0, 0, 0, 1500, [(0, (0.80, 0.82, 0.78)), (1, (0.66, 0.68, 0.64))]))
    c.fill()
    # ceiling and lights
    c.rectangle(-1500, -600, 4200, 700)
    rgb(c, (0.88, 0.88, 0.84))
    c.fill()
    for k in range(-3, 8):
        rrect(c, -300 + k * 420, 60, 260, 26, 13)
        rgb(c, (1, 0.98, 0.85))
        c.fill()
    # windows with the outside moving
    for k in range(-3, 8):
        wx = -330 + k * 420
        rrect(c, wx, 300, 360, 420, 26)
        c.save()
        c.clip_preserve()
        c.set_source(_grad(c, 0, 300, 0, 720, [(0, (0.55, 0.75, 0.95)), (1, (0.85, 0.92, 1.0))]))
        c.fill()
        off = (t * 900) % 600
        for j in range(-2, 4):
            bx = wx + j * 600 - off
            rgb(c, (0.40, 0.65, 0.40))
            circle(c, bx + 80, 640, 90)
            c.fill()
            c.rectangle(bx + 250, 470, 160, 260)
            rgb(c, (0.75, 0.55, 0.45))
            c.fill()
            for q in range(3):
                c.rectangle(bx + 270 + (q % 2) * 70, 500 + q * 60, 40, 36)
                rgb(c, (0.95, 0.95, 0.8))
                c.fill()
        c.restore()
        rrect(c, wx, 300, 360, 420, 26)
        stroke(c, 14, (0.45, 0.47, 0.45))
    # wall under the windows, floor
    c.rectangle(-1500, 740, 4200, 560)
    c.set_source(_grad(c, 0, 740, 0, 1300, [(0, (0.24, 0.30, 0.52)), (1, (0.18, 0.22, 0.40))]))
    c.fill()
    c.rectangle(-1500, 1300, 4200, 1400)
    c.set_source(_grad(c, 0, 1300, 0, 2200, [(0, (0.32, 0.32, 0.34)), (1, (0.42, 0.42, 0.44))]))
    c.fill()
    for k in range(-20, 40):
        lin(c, [(-1500 + k * 90, 1300), (-1500 + k * 90 - 300, 2700)], 3, (0.25, 0.25, 0.27), 0.5)


def seat(c, x, y, w=330):
    """A bus bench seat facing the camera; seat top at y."""
    rrect(c, x - w / 2, y - 330, w, 330, 40)
    fill_stroke(c, (0.15, 0.35, 0.72), 7)
    for k in range(5):
        lin(c, [(x - w / 2 + 30 + k * (w - 60) / 4, y - 300), (x - w / 2 + 30 + k * (w - 60) / 4, y - 40)], 4,
            (0.75, 0.35, 0.15), 0.6)
    rrect(c, x - w / 2 - 10, y - 20, w + 20, 80, 24)
    fill_stroke(c, (0.12, 0.30, 0.64), 7)
    for sx in (-0.35, 0.35):
        lin(c, [(x + sx * w, y + 60), (x + sx * w, y + 240)], 10, (0.3, 0.3, 0.32))


def pole(c, x):
    c.rectangle(x - 14, -600, 28, 2400)
    c.set_source(_grad(c, x - 14, 0, x + 14, 0, [(0, (0.85, 0.65, 0.05)), (0.4, (1.0, 0.88, 0.3)), (1, (0.75, 0.55, 0.0))]))
    c.fill()


def room_cinema(c, t):
    """Point 3: a cinema lobby at night: deep red walls, posters, the ticket booth with its price board."""
    c.rectangle(-1500, -600, 4200, 3000)
    c.set_source(_grad(c, 0, 0, 0, 1500, [(0, (0.30, 0.05, 0.08)), (1, (0.45, 0.08, 0.10))]))
    c.fill()
    # marquee bulbs
    for k in range(-10, 30):
        on = (k + int(t * 6)) % 3 != 0
        circle(c, -500 + k * 70, 120, 12)
        rgb(c, (1, 0.85, 0.4) if on else (0.5, 0.35, 0.2))
        c.fill()
    # posters
    for k, (col, lab) in enumerate([((0.15, 0.25, 0.55), "SPACE"), ((0.10, 0.45, 0.30), "JUNGLE"),
                                     ((0.55, 0.35, 0.10), "ROBOTS"), ((0.35, 0.12, 0.45), "GHOSTS")]):
        px = -620 + k * 560 + (900 if k >= 2 else 0)
        rrect(c, px, 300, 300, 440, 10)
        fill_stroke(c, col, 10, (0.85, 0.7, 0.3))
        text(c, lab, px + 150, 560, 52, (1, 0.9, 0.5), outline=6)
    # booth
    rrect(c, 220, 260, 640, 1060, 30)
    c.set_source(_grad(c, 220, 0, 860, 0, [(0, (0.55, 0.12, 0.10)), (1, (0.40, 0.08, 0.07))]))
    c.fill_preserve()
    stroke(c, 10, (0.85, 0.7, 0.3))
    # price board
    rrect(c, 270, 300, 540, 260, 16)
    fill_stroke(c, (0.08, 0.08, 0.10), 6, (0.85, 0.7, 0.3))
    text(c, "TICKETS", 540, 360, 50, (1, 0.85, 0.3))
    text(c, "ADULT", 300, 440, 46, (1, 1, 1), anchor="l")
    text(c, "$12", 780, 440, 46, (1, 1, 1), anchor="r")
    text(c, "KID", 300, 520, 46, (1, 1, 1), anchor="l")
    text(c, "$6", 780, 520, 46, (0.5, 1, 0.5), anchor="r")
    # window (the cashier sits behind it)
    rrect(c, 300, 620, 480, 420, 20)
    c.set_source(_grad(c, 0, 620, 0, 1040, [(0, (0.95, 0.88, 0.70)), (1, (0.85, 0.75, 0.55))]))
    c.fill()
    # counter
    c.rectangle(240, 1040, 600, 60)
    rgb(c, (0.85, 0.7, 0.3))
    c.fill()
    # carpet floor
    c.rectangle(-1500, 1320, 4200, 1400)
    c.set_source(_grad(c, 0, 1320, 0, 2300, [(0, (0.55, 0.06, 0.10)), (1, (0.72, 0.10, 0.14))]))
    c.fill()
    rnd = random.Random(9)
    for k in range(90):
        x, y = rnd.uniform(-1200, 2200), rnd.uniform(1340, 2600)
        circle(c, x, y, rnd.uniform(6, 14))
        rgb(c, (0.95, 0.75, 0.25), 0.35)
        c.fill()


def booth_glass(c):
    """The glass of the ticket window, drawn over the cashier."""
    rrect(c, 300, 620, 480, 420, 20)
    rgb(c, (0.8, 0.9, 1.0), 0.18)
    c.fill_preserve()
    stroke(c, 10, (0.85, 0.7, 0.3))
    lin(c, [(340, 660), (440, 760)], 10, (1, 1, 1), 0.35)
    rrect(c, 470, 990, 140, 50, 25)
    rgb(c, (0.1, 0.1, 0.1), 0.7)
    c.fill()


def bus_seat_side(c, x, y, w=300, facing=1):
    """A bus seat seen from the side: cushion top at y, backrest on the back side (facing: +1 = faces right)."""
    bx = x - facing * w / 2
    rrect(c, x - w / 2, y - 10, w, 70, 26)
    fill_stroke(c, (0.15, 0.35, 0.72), 7)
    rrect(c, bx - 40, y - 420, 80, 470, 36)
    fill_stroke(c, (0.13, 0.31, 0.66), 7)
    lin(c, [(x, y + 60), (x, y + 260)], 12, (0.3, 0.3, 0.32))
    lin(c, [(x - w * 0.35, y + 260), (x + w * 0.35, y + 260)], 12, (0.3, 0.3, 0.32))
