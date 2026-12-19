"""Characters of Kimse Bilmeyecek (cinematic flat style): one face rig with moods, mouth and blink states.

Head units: head ~272 wide, top -178, chin +176, eyes on y=0. Draw with draw_char(c, name, mood, mouth, blink).
"""
import math

import cairo

from episodes.kimse_bilmeyecek.style_test import (ellipse, fill, hexc, mix, neck, radial, soft, src, stroke,
                                                  torso_path)

# ------------------------------------------------------------------ moods
# eye open, brow rot (+ = inner end up = sad/fear), brow lift, mouth curve (+ smile), asym (smirk), look (dx, dy),
# lower-lid raise (cold squint), wet eyes
MOODS = {
    "neutral": dict(eye=1.0, brot=0.0, blift=0, curve=0.0, asym=0.0, look=(0, 0), squint=0, wet=False),
    "sad":     dict(eye=0.9, brot=0.22, blift=-2, curve=-0.5, asym=0.0, look=(0, 3), squint=0, wet=True),
    "soft":    dict(eye=0.88, brot=0.14, blift=0, curve=0.35, asym=0.0, look=(0, 2), squint=0.1, wet=True),
    "fear":    dict(eye=1.25, brot=0.26, blift=-10, curve=-0.4, asym=0.0, look=(0, 0), squint=0, wet=True),
    "shock":   dict(eye=1.32, brot=0.1, blift=-16, curve=-0.2, asym=0.0, look=(0, 0), squint=0, wet=False),
    "proud":   dict(eye=0.92, brot=-0.06, blift=0, curve=-0.15, asym=0.0, look=(0, -2), squint=0.15, wet=True),
    "lie":     dict(eye=0.85, brot=0.12, blift=0, curve=-0.2, asym=0.0, look=(-9, 3), squint=0.1, wet=False),
    "cold":    dict(eye=0.66, brot=-0.14, blift=5, curve=-0.25, asym=0.0, look=(0, 2), squint=0.3, wet=False),
    "smirk":   dict(eye=0.7, brot=-0.1, blift=3, curve=0.35, asym=0.55, look=(0, 1), squint=0.3, wet=False),
    "angry":   dict(eye=0.9, brot=-0.3, blift=8, curve=-0.6, asym=0.0, look=(0, 0), squint=0.2, wet=False),
    "menace":  dict(eye=0.6, brot=-0.2, blift=6, curve=0.2, asym=0.35, look=(0, 2), squint=0.35, wet=False),
    "smile":   dict(eye=0.82, brot=0.04, blift=-2, curve=0.8, asym=0.0, look=(0, 1), squint=0.3, wet=False),
    "longing": dict(eye=0.92, brot=0.2, blift=-3, curve=-0.3, asym=0.0, look=(11, 2), squint=0.05, wet=True),
    "hurt":    dict(eye=1.0, brot=0.2, blift=-4, curve=-0.45, asym=0.0, look=(0, 0), squint=0, wet=False),
    "side":    dict(eye=1.1, brot=0.2, blift=-6, curve=-0.35, asym=0.0, look=(12, 0), squint=0, wet=False),
}


# ------------------------------------------------------------------ face parts
def head_path(c, jaw=1.0, wide=1.0):
    c.move_to(0, -178)
    c.curve_to(96 * wide, -178, 136 * wide, -112, 136 * wide, -22)
    c.curve_to(136 * wide, 50, 116 * jaw, 108, 66 * jaw, 150)
    c.curve_to(38 * jaw, 176, -38 * jaw, 176, -66 * jaw, 150)
    c.curve_to(-116 * jaw, 108, -136 * wide, 50, -136 * wide, -22)
    c.curve_to(-136 * wide, -112, -96 * wide, -178, 0, -178)
    c.close_path()


def eye(c, x, side, m, P, blink=False):
    iris, lid = P["iris"], P["lid"]
    open_ = m["eye"] * P.get("eye_open", 1.0)
    w, h = 64, 30 * open_
    lx, ly = m["look"]
    c.save()
    c.translate(x, 0)
    ellipse(c, 0, -6, 52, 30)
    src(c, (0.45, 0.2, 0.18, 0.10))
    c.fill()
    if blink:
        c.move_to(-w / 2 - 2, 2)
        c.curve_to(-w / 4, 10, w / 4, 10, w / 2 + 2, 0)
        stroke(c, hexc(lid), 5)
        if P.get("lashes"):
            for k in range(4):
                xx = -w / 3 + k * w / 5
                c.move_to(xx, 8)
                c.line_to(xx - 3 * side, 15)
                stroke(c, hexc(lid), 2.5)
        c.restore()
        return
    sq = m["squint"] * 12
    c.move_to(-w / 2, 2)
    c.curve_to(-w / 4, -h, w / 4, -h, w / 2, -2)
    c.curve_to(w / 4, h * 0.75 - sq, -w / 4, h * 0.75 - sq, -w / 2, 2)
    c.close_path()
    c.save()
    c.clip_preserve()
    fill(c, hexc("#F6EEE6"))
    ix, iy = lx, 2 + ly
    ellipse(c, ix, iy, 19, 20)
    g = cairo.RadialGradient(ix, iy - 4, 2, ix, iy, 20)
    a, b = hexc(iris), mix(iris, "#000000", 0.45)
    g.add_color_stop_rgb(0, *[min(1, v * 1.35) for v in a[:3]])
    g.add_color_stop_rgb(1, *b[:3])
    c.set_source(g)
    c.fill()
    ellipse(c, ix, iy, 8, 8.5)
    fill(c, hexc("#120A08"))
    ellipse(c, ix - 6, iy - 7, 4.5, 4.5)
    fill(c, hexc("#FFFFFF", 0.95))
    ellipse(c, ix + 6, iy + 6, 2, 2)
    fill(c, hexc("#FFFFFF", 0.6))
    c.rectangle(-w, -h - 4, 2 * w, h * 0.55)
    fill(c, (0.3, 0.15, 0.12, 0.18))
    c.restore()
    c.new_path()
    c.move_to(-w / 2 - 2, 3)
    c.curve_to(-w / 4, -h - 1, w / 4, -h - 1, w / 2 + 2, -1)
    stroke(c, hexc(lid), 5.5 if P.get("lashes") else 4)
    if P.get("lashes"):
        c.move_to(side * (w / 2 - 2), -2)
        c.line_to(side * (w / 2 + 10), -8)
        stroke(c, hexc(lid), 4)
    c.move_to(-w / 2 + 6, -h - 4)
    c.curve_to(-w / 6, -h - 14, w / 6, -h - 14, w / 2 - 4, -h - 2)
    stroke(c, (0.45, 0.22, 0.18, 0.45), 2.5)
    c.move_to(-w / 2 + 8, 6 - sq * 0.3)
    c.curve_to(-w / 6, h * 0.8 - sq, w / 6, h * 0.8 - sq, w / 2 - 6, 3)
    stroke(c, (0.45, 0.22, 0.18, 0.5), 2)
    if P.get("bags"):
        c.move_to(-w / 2 + 10, h * 0.9 + 6)
        c.curve_to(-w / 6, h * 1.25 + 6, w / 6, h * 1.25 + 6, w / 2 - 8, h * 0.9 + 4)
        stroke(c, (0.45, 0.22, 0.18, 0.35), 2)
    if m["wet"]:
        c.move_to(-w / 4, h * 0.62 - sq * 0.5)
        c.curve_to(-w / 10, h * 0.74 - sq * 0.5, w / 10, h * 0.74 - sq * 0.5, w / 4, h * 0.6 - sq * 0.5)
        stroke(c, hexc("#FFFFFF", 0.75), 2.5)
    c.restore()


def brow(c, x, side, m, P):
    c.save()
    c.translate(x, -50 + P.get("brow_y", 0))
    c.rotate(m["brot"] * 1.5 * side)
    c.translate(0, m["blift"])
    s = side
    th = P.get("brow_th", 1.0)
    c.move_to(-34 * s, 6)
    c.curve_to(-20 * s, -8 * th, 14 * s, -12 * th, 38 * s, -2)
    c.curve_to(16 * s, -4 + 4 * (th - 1), -16 * s, 2 + 6 * (th - 1), -34 * s, 6 + 8 * th)
    c.close_path()
    fill(c, hexc(P["brow"]))
    c.restore()


def mouth(c, m, P, open_=0.0):
    """open_ 0..1 (lip sync). curve + smile, asym lifts the viewer's-right corner (smirk)."""
    lip = P["lip"]
    w = P.get("mouth_w", 32)
    cv, asym = m["curve"], m["asym"]
    ly = -cv * 7  # corner lift
    lc, rc = (-w, 2 + ly), (w, 2 + ly - asym * 10)
    o = open_ * 24
    c.save()
    c.translate(0, 104)
    # opening
    if o > 1.5:
        c.move_to(*lc)
        c.curve_to(-w * 0.5, -6, w * 0.5, -6, *rc)
        c.curve_to(w * 0.5, 4 + o * 1.2, -w * 0.5, 4 + o * 1.2, *lc)
        c.close_path()
        fill(c, hexc("#3A1416"))
        if open_ > 0.35:
            c.save()
            c.move_to(*lc)
            c.curve_to(-w * 0.5, -6, w * 0.5, -6, *rc)
            c.curve_to(w * 0.5, 4 + o * 1.2, -w * 0.5, 4 + o * 1.2, *lc)
            c.close_path()
            c.clip()
            c.rectangle(-w, -8, 2 * w, 8 + o * 0.28)
            fill(c, hexc("#F2ECE4"))
            c.restore()
    # upper lip
    c.move_to(*lc)
    c.curve_to(-w * 0.55, -10, -w * 0.2, -7, 0, -10)
    c.curve_to(w * 0.2, -7, w * 0.55, -10, *rc)
    c.curve_to(w * 0.45, -1, -w * 0.45, -1, *lc)
    fill(c, hexc(lip) if P.get("lips_full", True) else mix(lip, P["skin"], 0.55))
    # lower lip (drops with the jaw)
    c.move_to(lc[0] + 3, lc[1] + 1)
    c.curve_to(-w * 0.45, 16 + o, w * 0.45, 16 + o, rc[0] - 3, rc[1] + 1)
    c.curve_to(w * 0.4, 2 + o * 0.9, -w * 0.4, 2 + o * 0.9, lc[0] + 3, lc[1] + 1)
    fill(c, mix(lip, "#FFFFFF", 0.06) if P.get("lips_full", True) else mix(lip, P["skin"], 0.45))
    if o <= 1.5:
        c.move_to(*lc)
        c.curve_to(-w * 0.4, 5, w * 0.4, 5, *rc)
        stroke(c, mix(lip, "#000000", 0.45), 2.5)
    ellipse(c, 6, 10 + o, 8, 2.5)
    fill(c, hexc("#FFFFFF", 0.3 if P.get("lips_full", True) else 0.12))
    # corner dimples for smiles / smirks
    if cv > 0.3 or asym > 0.3:
        c.move_to(rc[0] + 4, rc[1] - 6)
        c.curve_to(rc[0] + 8, rc[1] - 2, rc[0] + 8, rc[1] + 4, rc[0] + 4, rc[1] + 8)
        stroke(c, hexc(P["shade"], 0.6), 2.5)
    c.restore()


def nose(c, P):
    sh = P["shade"]
    c.move_to(-4, 18)
    c.curve_to(4, 42, 14, 56, 12, 66)
    stroke(c, hexc(sh, 0.55), 3)
    c.move_to(-14 * P.get("nose_w", 1), 72)
    c.curve_to(-8, 78, 8, 78, 16 * P.get("nose_w", 1), 70)
    stroke(c, hexc(sh, 0.8), 3.5)
    ellipse(c, -2, 64, 7, 4)
    fill(c, hexc("#FFFFFF", 0.22))


def face_light(c, P, light):
    """light: (side, amount, rim colour). side +1 = light from viewer's left (shadow on the right)."""
    s, amount, rim = light
    jaw, wide = P.get("jaw", 1.0), P.get("wide", 1.0)
    sh = P["shade"]

    def shadow(k):
        k.move_to(58 * s, -220)
        k.curve_to(96 * s, -100, 52 * s, -10, 84 * s, 60)
        k.curve_to(100 * s, 110, 56 * s, 160, 30 * s, 220)
        k.line_to(240 * s, 220)
        k.line_to(240 * s, -220)
        k.close_path()
        src(k, hexc(sh, amount))
        k.fill()
        ellipse(k, 0, -150, 130, 34)
        src(k, hexc(sh, amount * 0.7))
        k.fill()
        for x in (-58, 58):
            ellipse(k, x, -14, 50, 24)
            src(k, hexc(sh, amount * 0.45))
            k.fill()
        ellipse(k, 8 * s, 76, 22, 8)
        ellipse(k, 0, 132, 28, 8)
        src(k, hexc(sh, amount * 0.8))
        k.fill()

    soft(c, shadow, 18, clip=lambda k: head_path(k, jaw, wide))

    def rimlight(k):
        k.save()
        head_path(k, jaw, wide)
        k.clip()
        k.rectangle(-240 if s > 0 else 0, -240, 240, 480)
        k.clip()
        head_path(k, jaw, wide)
        stroke(k, hexc(rim, 0.75), 16)
        k.restore()

    soft(c, rimlight, 6, clip=lambda k: head_path(k, jaw, wide))


def cheeks(c, P):
    col, a = P.get("blush", ("#E07A70", 0.3))
    for x in (-72, 72):
        c.set_source(radial(c, x, 58, 46, col, a, 0))
        c.arc(x, 58, 46, 0, 2 * math.pi)
        c.fill()


def ears(c, P):
    for s in (-1, 1):
        ellipse(c, 136 * s * P.get("wide", 1.0), 12, 18, 34)
        fill(c, hexc(P["skin"]))
        ellipse(c, 138 * s * P.get("wide", 1.0), 14, 8, 18)
        fill(c, hexc(P["shade"], 0.45))


# ------------------------------------------------------------------ hair & extras
def hair_zehra_back(c, P):
    ellipse(c, 0, -196, 74, 44)
    fill(c, hexc(P["hair"]))
    c.move_to(-148, 30)
    c.curve_to(-166, -230, 166, -230, 148, 30)
    c.close_path()
    fill(c, hexc(P["hair"]))


def hair_zehra_front(c, P, rim=True):
    hair, hi = P["hair"], P["hair_hi"]

    def side(k, s):
        k.move_to(0, -124)
        k.curve_to(-30 * s, -128, -70 * s, -122, -100 * s, -108)
        k.curve_to(-124 * s, -96, -132 * s, -72, -134 * s, -40)
        k.curve_to(-138 * s, -10, -128 * s, 6, -122 * s, 14)
        k.curve_to(-150 * s, 0, -158 * s, -40, -156 * s, -90)
        k.curve_to(-150 * s, -176, -80 * s, -216, 0, -210)
        k.close_path()

    for s_ in (-1, 1):
        side(c, s_)
        fill(c, hexc(hair))
    c.move_to(-30, -196)
    c.curve_to(-80, -186, -124, -160, -140, -110)
    stroke(c, hexc(hi, 0.9), 8)
    c.move_to(50, -194)
    c.curve_to(92, -180, 120, -160, 134, -120)
    stroke(c, hexc(hi, 0.5), 5)


def hair_long_back(c, P):  # young Nazlı / Selin: long hair behind the shoulders
    c.move_to(-150, -60)
    c.curve_to(-176, -240, 176, -240, 150, -60)
    c.curve_to(170, 80, 190, 260, 200, 420)
    c.line_to(-200, 420)
    c.curve_to(-190, 260, -170, 80, -150, -60)
    fill(c, hexc(P["hair"]))


def hair_long_front(c, P):
    hair, hi = P["hair"], P["hair_hi"]
    for s in (-1, 1):  # two curtains from a side part, hugging the face, down over the shoulders
        c.move_to(-16, -212)
        c.curve_to(-90 * s - 16 * (s < 0), -214, -158 * s, -150, -156 * s, -40)
        c.curve_to(-158 * s, 60, -172 * s, 160, -186 * s, 260)
        c.curve_to(-160 * s, 250, -146 * s, 200, -140 * s, 120)
        c.curve_to(-136 * s, 40, -136 * s, -40, -132 * s, -80)
        c.curve_to(-120 * s, -120, -70 * s, -140, -16 + (40 if s > 0 else 0), -132 + (s > 0) * 10)
        c.close_path()
        fill(c, hexc(hair))
    # side-swept fringe
    c.move_to(-16, -212)
    c.curve_to(40, -206, 110, -180, 134, -110)
    c.curve_to(90, -150, 40, -150, -16, -130)
    c.close_path()
    fill(c, hexc(hair))
    c.move_to(-40, -200)
    c.curve_to(-110, -190, -146, -130, -148, -60)
    stroke(c, hexc(hi, 0.85), 7)
    c.move_to(20, -200)
    c.curve_to(80, -192, 118, -160, 128, -120)
    stroke(c, hexc(hi, 0.6), 5)
    if P.get("highlights"):
        for s in (-1, 1):
            c.move_to(-150 * s, -120)
            c.curve_to(-160 * s, -20, -150 * s, 80, -170 * s, 200)
            stroke(c, hexc(P["highlights"], 0.55), 7)


def hair_nermin_back(c, P):
    ellipse(c, 10, -214, 72, 50)
    fill(c, hexc(P["hair"]))


def hair_nermin_front(c, P):
    hair, hi = P["hair"], P["hair_hi"]
    c.move_to(-138, -20)
    c.curve_to(-150, -170, -60, -218, 20, -206)
    c.curve_to(110, -196, 150, -120, 138, -20)
    c.curve_to(128, -62, 96, -104, 36, -118)
    c.curve_to(-30, -92, -110, -84, -138, -20)
    c.close_path()
    fill(c, hexc(hair))
    c.move_to(-110, -110)
    c.curve_to(-70, -170, 0, -190, 60, -170)
    stroke(c, hexc(hi, 0.9), 6)
    c.move_to(-40, -246)
    c.curve_to(-10, -268, 40, -266, 66, -240)
    stroke(c, hexc(hi, 0.8), 5)
    c.move_to(-20, -200)
    c.curve_to(-70, -180, -110, -130, -124, -70)
    stroke(c, hexc("#B8AFA8", 0.8), 5)


def hair_short_men(c, P, messy=False):
    hair, hi = P["hair"], P["hair_hi"]
    c.move_to(-140, -10)
    c.curve_to(-150, -150, -90, -222, 0, -220)
    c.curve_to(96, -222, 152, -150, 140, -10)
    c.curve_to(132, -80, 120, -120, 96, -130)
    if messy:  # wavy fringe falling on the forehead
        c.curve_to(70, -100, 40, -118, 20, -98)
        c.curve_to(0, -120, -30, -100, -50, -112)
        c.curve_to(-80, -100, -110, -120, -130, -80)
    else:  # neat side part
        c.curve_to(40, -150, -40, -150, -96, -128)
        c.curve_to(-120, -120, -132, -80, -140, -10)
    c.close_path()
    fill(c, hexc(hair))
    c.move_to(-60, -196)
    c.curve_to(-20, -206, 40, -206, 90, -186)
    stroke(c, hexc(hi, 0.8), 7)
    if not messy:
        c.move_to(-56, -206)
        c.curve_to(-60, -180, -70, -160, -84, -138)
        stroke(c, mix(hair, "#000000", 0.25), 3)


def mustache(c, P):
    c.move_to(-46, 92)
    c.curve_to(-30, 74, -8, 78, 0, 84)
    c.curve_to(8, 78, 30, 74, 46, 92)
    c.curve_to(30, 90, 10, 92, 0, 94)
    c.curve_to(-10, 92, -30, 90, -46, 92)
    fill(c, hexc(P["hair"]))
    c.move_to(-30, 82)
    c.curve_to(-18, 78, -8, 80, -2, 84)
    stroke(c, hexc(P["hair_hi"], 0.8), 2.5)


def stubble(c, P):
    def sh(k):
        k.move_to(-128, 30)
        k.curve_to(-120, 110, -70, 170, 0, 176)
        k.curve_to(70, 170, 120, 110, 128, 30)
        k.curve_to(100, 90, 60, 70, 0, 80)
        k.curve_to(-60, 70, -100, 90, -128, 30)
        src(k, hexc(P["hair"], 0.10))
        k.fill()
    soft(c, sh, 4, clip=lambda k: head_path(k, P.get("jaw", 1.0), P.get("wide", 1.0)))


def headscarf_back(c, P):
    c.move_to(-170, 60)
    c.curve_to(-200, -300, 200, -300, 170, 60)
    c.curve_to(180, 160, 150, 240, 100, 270)
    c.line_to(-100, 270)
    c.curve_to(-150, 240, -180, 160, -170, 60)
    fill(c, hexc(P["scarf"]))


def headscarf_front(c, P):
    sc, dk = P["scarf"], mix(P["scarf"], "#000000", 0.3)
    c.move_to(-152, 40)
    c.curve_to(-176, -300, 176, -300, 152, 40)
    c.curve_to(140, -40, 120, -116, 0, -126)
    c.curve_to(-120, -116, -140, -40, -150, 40)
    c.close_path()
    fill(c, hexc(sc))
    c.move_to(-120, -110)
    c.curve_to(-60, -140, 60, -140, 120, -110)
    stroke(c, dk, 3)
    # small flower print
    for x, y in ((-90, -170), (-20, -196), (60, -180), (110, -130), (-134, -80), (138, -30), (-142, 10)):
        for k in range(5):
            a = k * 2 * math.pi / 5
            ellipse(c, x + 7 * math.cos(a), y + 7 * math.sin(a), 4, 4)
            fill(c, hexc("#F2E6D8", 0.85))
        ellipse(c, x, y, 3, 3)
        fill(c, hexc("#D8A040"))
    # knot under the chin, loosely
    c.move_to(-60, 168)
    c.curve_to(-20, 196, 20, 196, 60, 168)
    stroke(c, hexc(sc), 16)


def pearls_ear(c, P):
    for s in (-1, 1):
        ellipse(c, 134 * s, 52, 10, 10)
        fill(c, hexc("#F4EFE6"))
        ellipse(c, 131 * s, 49, 3, 3)
        fill(c, hexc("#FFFFFF"))


def gold_stud(c, P):
    ellipse(c, 136, 44, 6, 6)
    fill(c, hexc("#E2B04A"))


def hoops(c, P):
    for s in (-1, 1):
        c.arc(136 * s, 64, 18, 0, 2 * math.pi)
        stroke(c, hexc("#E2B04A"), 4)


def age_lines(c, P):
    for s in (-1, 1):
        c.move_to(32 * s, 72)
        c.curve_to(48 * s, 90, 50 * s, 104, 44 * s, 122)
        stroke(c, hexc(P["shade"], 0.45), 2.5)
    c.move_to(-50, -96)
    c.curve_to(-20, -102, 20, -102, 50, -96)
    stroke(c, hexc(P["shade"], 0.3), 2)


def glasses(c, P):
    for s in (-1, 1):
        c.rectangle(58 * s - 40, -24, 80, 52)
        stroke(c, hexc("#5A4030", 0.9), 4)
    c.move_to(-18, -4)
    c.curve_to(-6, -12, 6, -12, 18, -4)
    stroke(c, hexc("#5A4030", 0.9), 4)
    for s in (-1, 1):
        c.move_to(58 * s - 30, -18)
        c.line_to(58 * s - 10, -18)
        stroke(c, hexc("#FFFFFF", 0.35), 3)


# ------------------------------------------------------------------ bodies (y > 100, shoulders at ~300)
def _shaded_torso(c, col, dcol, side=1):
    torso_path(c)
    fill(c, hexc(col))

    def sh(k):
        k.move_to(60 * side, 240)
        k.curve_to(120 * side, 400, 80 * side, 520, 140 * side, 700)
        k.line_to(480 * side, 700)
        k.line_to(480 * side, 240)
        src(k, hexc(dcol, 0.75))
        k.fill()

    soft(c, sh, 16, clip=torso_path)


def body_maid(c, P):
    _shaded_torso(c, P.get("dress", "#4E6378"), "#33445A", P["light"][0])
    for s in (-1, 1):
        for st in (fill, None):
            c.move_to(0, 262)
            c.curve_to(-50 * s, 240, -150 * s, 244, -168 * s, 272)
            c.curve_to(-164 * s, 330, -60 * s, 340, 0, 290)
            c.close_path()
            if st:
                fill(c, hexc("#F2EEE8"))
            else:
                stroke(c, hexc("#B9B2AA"), 2)
    c.move_to(0, 290)
    c.line_to(0, 680)
    stroke(c, hexc("#33445A"), 3)
    for y in (380, 450, 520):
        ellipse(c, 14, y, 7, 7)
        fill(c, hexc("#D9D3CA"))


def body_nermin(c, P):
    _shaded_torso(c, "#6E1626", "#45101A", P["light"][0])
    c.move_to(-122, 250)
    c.line_to(0, 400)
    c.line_to(122, 250)
    c.close_path()
    fill(c, hexc(P["skin"]))
    c.move_to(-122, 254)
    c.line_to(0, 400)
    c.line_to(122, 254)
    stroke(c, hexc("#45101A"), 4)
    for k in range(-9, 10):
        t = k / 9
        x, y = t * 96, 236 + 70 * (1 - t * t)
        ellipse(c, x, y, 10, 10)
        fill(c, hexc("#F3EEE4"))
        ellipse(c, x - 3, y - 3, 3, 3)
        fill(c, hexc("#FFFFFF"))
        ellipse(c, x + 2, y + 4, 6, 3)
        fill(c, hexc("#B8B0A6", 0.5))


def body_kenan(c, P):
    _shaded_torso(c, "#2A3142", "#161A24", P["light"][0])
    # white shirt V + lapels
    c.move_to(-110, 252)
    c.line_to(0, 430)
    c.line_to(110, 252)
    c.close_path()
    fill(c, hexc("#ECE8E0"))
    for s in (-1, 1):
        c.move_to(0, 430)
        c.line_to(-110 * s, 252)
        c.line_to(-190 * s, 270)
        c.line_to(-60 * s, 560)
        c.close_path()
        fill(c, hexc("#222838"))
        c.move_to(0, 430)
        c.line_to(-110 * s, 252)
        stroke(c, hexc("#10131A"), 3)
    # open collar, no tie (Sunday at home)
    for s in (-1, 1):
        c.move_to(0, 300)
        c.line_to(-70 * s, 246)
        c.line_to(-100 * s, 300)
        c.close_path()
        fill(c, hexc("#F6F3EE"))


def body_kaan(c, P):
    _shaded_torso(c, "#F1EEE8", "#B8B4AC", P["light"][0])
    c.move_to(-46, 252)
    c.line_to(0, 330)
    c.line_to(46, 252)
    c.close_path()
    fill(c, hexc(P["skin"]))
    for s in (-1, 1):
        c.move_to(0, 330)
        c.line_to(-46 * s, 252)
        c.line_to(-120 * s, 240)
        c.line_to(-90 * s, 320)
        c.close_path()
        fill(c, hexc("#FFFFFF"))
        c.move_to(0, 330)
        c.line_to(-46 * s, 252)
        stroke(c, hexc("#B8B4AC"), 3)
    for y in (380, 460, 540):
        ellipse(c, 0, y, 6, 6)
        fill(c, hexc("#D8D2C8"))


def body_selin(c, P):
    _shaded_torso(c, "#E8C9C4", "#B8948E", P["light"][0])
    c.move_to(-130, 256)
    c.curve_to(-60, 330, 60, 330, 130, 256)
    c.close_path()
    fill(c, hexc(P["skin"]))
    c.move_to(-110, 250)
    c.curve_to(-50, 316, 50, 316, 110, 250)
    stroke(c, hexc("#D9B04A"), 3)
    ellipse(c, 0, 312, 9, 12)
    fill(c, hexc("#E8C25A"))


def body_fikriye(c, P):
    _shaded_torso(c, "#5A3A52", "#3A2436", P["light"][0])
    rnd = 0
    for x in range(-400, 420, 70):
        for y in range(300, 680, 70):
            rnd += 1
            ellipse(c, x + (rnd % 3) * 10, y, 8, 8)
            fill(c, hexc("#C9A0B8", 0.6))
    # apron bib + straps
    c.move_to(-110, 380)
    c.line_to(110, 380)
    c.line_to(130, 690)
    c.line_to(-130, 690)
    c.close_path()
    fill(c, hexc("#EFEAE0"))
    for s in (-1, 1):
        c.move_to(100 * s, 382)
        c.line_to(70 * s, 262)
        stroke(c, hexc("#EFEAE0"), 18)


def body_nazli(c, P):
    body_maid(c, P)


# ------------------------------------------------------------------ cast
SKIN_A = ("#E7B28C", "#B9785A")
CAST = {
    "zehra": dict(skin="#E7B28C", shade="#B9785A", hair="#2E1C17", hair_hi="#6A4634", iris="#5A3A24", lid="#2A1814",
                  brow="#2A1A14", lip="#B8615A", lashes=True, back=hair_zehra_back, front=hair_zehra_front,
                  body=body_maid, extras=[gold_stud]),
    "nazli": dict(skin="#E7B28C", shade="#B9785A", hair="#2A1A14", hair_hi="#5A3A2C", iris="#5A3A24", lid="#2A1814",
                  brow="#2A1A14", lip="#B8615A", lashes=True, back=hair_long_back, front=hair_long_front,
                  body=body_nazli, extras=[]),
    "nermin": dict(skin="#EDC3A4", shade="#A86E5A", hair="#4A2216", hair_hi="#7A3E28", iris="#3C2A1E",
                   lid="#1A0E0C", brow="#3A1A12", lip="#8A1E2C", lashes=True, jaw=0.94, back=hair_nermin_back,
                   front=hair_nermin_front, body=body_nermin, extras=[pearls_ear, age_lines]),
    "kenan": dict(skin="#D49C7A", shade="#956048", hair="#B4AEA8", hair_hi="#E2DED8", iris="#3A2A20", lid="#2A1A14",
                  brow="#8E8880", brow_th=1.4, lip="#A8645A", lips_full=False, lashes=False, jaw=1.06, wide=1.03,
                  mouth_w=34, nose_w=1.2, bags=True, back=None, front=hair_short_men, body=body_kenan,
                  extras=[age_lines, mustache], blush=("#D07060", 0.18)),
    "kaan": dict(skin="#D9A27C", shade="#A06848", hair="#2A1C16", hair_hi="#5A3E2E", iris="#4A3020", lid="#1E140E",
                 brow="#221610", brow_th=1.35, lip="#B06A5E", lips_full=False, lashes=False, jaw=1.04, wide=1.02,
                 mouth_w=34, back=None, front=lambda c, P: hair_short_men(c, P, messy=True), body=body_kaan,
                 extras=[stubble], blush=("#D07060", 0.15)),
    "selin": dict(skin="#F0C8A8", shade="#B88068", hair="#6A4A30", hair_hi="#A07A50", highlights="#D8B878",
                  iris="#5A7A4A", lid="#1E1410", brow="#5A3E28", lip="#D86A78", lashes=True, jaw=0.95,
                  back=hair_long_back, front=hair_long_front, body=body_selin, extras=[hoops],
                  blush=("#F08080", 0.32)),
    "fikriye": dict(skin="#E0A07C", shade="#A46446", hair="#6A6460", hair_hi="#8A8480", iris="#4A3424",
                    lid="#2A1A14", brow="#6A5A50", lip="#A8645A", lips_full=False, lashes=False, jaw=1.08, wide=1.06,
                    scarf="#3E6A5A", bags=True, back=headscarf_back, front=headscarf_front, body=body_fikriye,
                    extras=[age_lines, glasses], blush=("#E07060", 0.3)),
}


def draw_char(c, name, mood="neutral", mouth_open=0.0, blink=False, light=(1, 0.42, "#FFE2B8"), body=True):
    P = dict(CAST[name])
    P["light"] = light
    m = MOODS[mood]
    jaw, wide = P.get("jaw", 1.0), P.get("wide", 1.0)
    if P.get("back"):
        P["back"](c, P)
    neck(c, P["skin"], P["shade"])
    if body:
        P["body"](c, P)
    ears(c, P)
    for e in P["extras"]:
        if e in (gold_stud, pearls_ear, hoops):
            e(c, P)
    head_path(c, jaw, wide)
    fill(c, hexc(P["skin"]))
    face_light(c, P, light)
    c.save()
    head_path(c, jaw, wide)
    c.clip()
    cheeks(c, P)
    c.restore()
    for e in P["extras"]:
        if e in (age_lines, stubble):
            e(c, P)
    for x, s in ((-58, -1), (58, 1)):
        eye(c, x, s, m, P, blink)
        brow(c, x, s, m, P)
    nose(c, P)
    if mustache in P["extras"]:
        mouth(c, m, P, mouth_open)
        mustache(c, P)
    else:
        mouth(c, m, P, mouth_open)
    if glasses in P["extras"]:
        glasses(c, P)
    if P.get("front"):
        P["front"](c, P)
