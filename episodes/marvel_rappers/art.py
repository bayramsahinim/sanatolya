"""'If rappers were Marvel characters': our own cartoon caricatures (sticker style), each in a costume that is only
INSPIRED by the hero (colours, claws, a patch, a shield...): no exact suits, no logos, no studio artwork. The names are
plain text. Everything is centred on (0, 0); a bust spans about x -300..300, y -260..440.
"""
import math

import cairo

from cinecode.core import ellipse, fs, hexc, line, rrect, src
from episodes.jeans_pocket.art import INK2, WHITE, _font
from episodes.favorite_child.art import circle
from episodes.tupac_story.art import _txt, _star, draw_pac_head

INK = INK2
GOLD, RED = hexc("#FFD23F"), hexc("#E8262B")
METAL, METAL_LT = hexc("#C9CED8"), hexc("#EEF1F6")


# ================================================================== faces
def _eyes(c, mood, sk):
    for sx in (-1, 1):
        x, y = sx * 64, -28
        if mood in ("calm", "laugh"):
            c.new_path()
            if mood == "calm":  # heavy, sleepy, very relaxed lids
                ellipse(c, x, y, 30, 20)
                fs(c, WHITE, INK, 7)
                circle(c, x, y + 6, 12)
                fs(c, hexc("#3A2216"), None, 0)
                c.save()
                ellipse(c, x, y, 30, 20)
                c.clip()
                c.rectangle(x - 34, y - 24, 68, 28)
                src(c, sk)
                c.fill()
                c.restore()
                line(c, [(x - 30, y + 4), (x + 30, y + 4)], INK, 7)
            else:
                c.arc(x, y + 8, 24, math.pi * 1.15, math.pi * 1.85)
                src(c, INK)
                c.set_line_width(9)
                c.set_line_cap(cairo.LINE_CAP_ROUND)
                c.stroke()
            continue
        rx, ry = (31, 34) if mood == "shock" else (31, 24)
        ellipse(c, x, y, rx, ry)
        fs(c, WHITE, INK, 7)
        circle(c, x, y + 2, 15 if mood != "shock" else 10)
        fs(c, hexc("#3A2216"), None, 0)
        circle(c, x, y + 2, 7 if mood != "shock" else 5)
        fs(c, INK, None, 0)
        circle(c, x + 5, y - 4, 4)
        fs(c, WHITE, None, 0)
        lid = {"serious": 0.42, "smirk": 0.42, "angry": 0.35, "cool": 0.45}.get(mood, 0.0)
        if lid:
            c.save()
            ellipse(c, x, y, rx, ry)
            c.clip()
            c.rectangle(x - rx - 2, y - ry - 2, 2 * rx + 4, 2 * ry * lid + 2)
            src(c, sk)
            c.fill()
            c.restore()
            yy = y - ry + 2 * ry * lid
            if mood == "angry":
                line(c, [(x - rx, yy - sx * 0), (x + rx, yy + (8 if sx < 0 else -8) * -1)], INK, 7)
            else:
                line(c, [(x - rx, yy), (x + rx, yy)], INK, 7)


def _brows(c, mood, col=None):
    sh = {"serious": (8, 0), "smirk": (10, -14), "angry": (22, -10), "shock": (-26, -20), "laugh": (-10, -8),
          "calm": (0, 4), "cool": (6, 0), "smile": (-6, -4)}
    yi, yo = sh.get(mood, (-6, -4))
    for sx in (-1, 1):
        a, b = yi, yo
        if mood == "smirk" and sx == 1:
            a, b = -14, -20
        c.move_to(sx * 24, -82 + a)
        c.curve_to(sx * 50, -94 + a, sx * 80, -94 + b, sx * 104, -80 + b)
        src(c, col or INK)
        c.set_line_width(17)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.stroke()


def _mouth(c, mood, grill=False):
    y = 82
    src(c, INK)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.new_path()
    if mood in ("laugh", "smile", "shock"):
        if mood == "shock":
            ellipse(c, 0, y + 14, 30, 38)
            fs(c, hexc("#5A1E22"), INK, 8)
            return
        c.move_to(-58, y - 6)
        c.curve_to(-30, y + 56, 30, y + 56, 58, y - 6)
        c.close_path()
        fs(c, hexc("#5A1E22"), INK, 8)
        c.save()
        c.move_to(-58, y - 6)
        c.curve_to(-30, y + 56, 30, y + 56, 58, y - 6)
        c.close_path()
        c.clip()
        c.rectangle(-62, y - 10, 124, 22)
        src(c, GOLD if grill else WHITE)
        c.fill()
        if grill:
            for k in range(-2, 3):
                line(c, [(k * 22, y - 8), (k * 22, y + 12)], hexc("#B8860B"), 3)
        c.restore()
    elif mood in ("smirk", "cool"):
        c.move_to(-40, y + 10)
        c.curve_to(-10, y + 18, 20, y + 10, 46, y - 6)
        c.set_line_width(10)
        c.stroke()
    elif mood == "angry":
        c.move_to(-42, y + 12)
        c.curve_to(-14, y - 2, 14, y - 2, 42, y + 12)
        c.set_line_width(10)
        c.stroke()
    else:
        c.move_to(-38, y + 8)
        c.curve_to(-12, y + 14, 12, y + 14, 38, y + 8)
        c.set_line_width(10)
        c.stroke()


def _beard(c, kind, col):
    if kind == "none":
        return
    if kind in ("full", "grey"):
        c.move_to(-150, 0)
        c.curve_to(-150, 120, -90, 196, 0, 200)
        c.curve_to(90, 196, 150, 120, 150, 0)
        c.curve_to(120, 60, 80, 50, 50, 50)
        c.curve_to(20, 130, -20, 130, -50, 50)
        c.curve_to(-80, 50, -120, 60, -150, 0)
        c.close_path()
        fs(c, col, INK, 8)
        if kind == "grey":  # Dre's grey chin streak
            ellipse(c, 0, 168, 40, 20)
            src(c, hexc("#B8B8C0"))
            c.fill()
        c.move_to(-60, 54)  # moustache
        c.curve_to(-30, 36, 30, 36, 60, 54)
        c.curve_to(30, 46, -30, 46, -60, 54)
        src(c, col)
        c.set_line_width(16)
        c.stroke()
    elif kind == "short":  # a tight, lined-up short beard
        c.move_to(-146, 10)
        c.curve_to(-140, 120, -80, 172, 0, 176)
        c.curve_to(80, 172, 140, 120, 146, 10)
        c.curve_to(130, 80, 90, 130, 0, 134)
        c.curve_to(-90, 130, -130, 80, -146, 10)
        c.close_path()
        fs(c, col, INK, 6)
        c.move_to(-56, 56)
        c.curve_to(-30, 40, 30, 40, 56, 56)
        src(c, col)
        c.set_line_width(14)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.stroke()
    elif kind == "goatee":
        c.move_to(-34, 140)
        c.curve_to(-20, 176, 20, 176, 34, 140)
        c.curve_to(14, 152, -14, 152, -34, 140)
        c.close_path()
        src(c, col)
        c.fill()
        c.move_to(-56, 56)
        c.curve_to(-30, 42, 30, 42, 56, 56)
        src(c, col)
        c.set_line_width(12)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.stroke()
    elif kind == "stubble":
        for k in range(40):
            a = math.pi * (0.1 + 0.8 * (k * 0.618 % 1))
            r = 120 + 40 * ((k * 0.37) % 1)
            circle(c, r * math.cos(a), 20 + r * math.sin(a) * 0.9, 3)
            src(c, col)
            c.fill()


def _hair_back(c, kind, col):
    """Hair that hangs behind the head (drawn before the face)."""
    if kind == "dreads":
        for k in range(-6, 7):
            x = k * 28
            if abs(k) < 3:
                continue
            c.move_to(x, -120)
            c.curve_to(x * 1.3, 0, x * 1.4, 140, x * 1.35, 300)
            src(c, INK)
            c.set_line_width(36)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.stroke_preserve()
            src(c, col)
            c.set_line_width(22)
            c.stroke()
    elif kind == "braids":
        for sx in (-1, 1):
            for k in range(3):
                x = sx * (130 + k * 22)
                c.move_to(x, -60)
                c.line_to(x + sx * 10, 330)
                src(c, INK)
                c.set_line_width(28)
                c.set_line_cap(cairo.LINE_CAP_ROUND)
                c.stroke_preserve()
                src(c, col)
                c.set_line_width(16)
                c.stroke()
    elif kind == "big_dreads":  # Busta: thick locs up and out
        for k in range(9):
            a = math.pi * (1.05 + 0.9 * k / 8)
            c.move_to(70 * math.cos(a), -120 + 70 * math.sin(a))
            c.line_to(260 * math.cos(a), -110 + 230 * math.sin(a))
            src(c, INK)
            c.set_line_width(52)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.stroke_preserve()
            src(c, col)
            c.set_line_width(36)
            c.stroke()


def _hair_top(c, kind, col):
    if kind in ("bald", "none"):
        c.new_path()
        c.arc(-40, -150, 50, math.pi * 1.1, math.pi * 1.5)
        src(c, (1, 1, 1, 0.25))
        c.set_line_width(12)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.stroke()
        return
    if kind in ("buzz", "dreads", "braids", "twists", "big_dreads"):
        c.move_to(-152, -40)
        c.curve_to(-164, -176, -80, -214, 0, -214)
        c.curve_to(80, -214, 164, -176, 152, -40)
        c.curve_to(140, -110, 90, -126, 0, -122)
        c.curve_to(-90, -126, -140, -110, -152, -40)
        c.close_path()
        fs(c, col, INK, 9)
        if kind == "braids":  # cornrows
            for k in range(-3, 4):
                c.move_to(k * 34, -122)
                c.curve_to(k * 40, -170, k * 36, -200, k * 30, -212)
                src(c, INK)
                c.set_line_width(5)
                c.stroke()
        if kind == "twists":
            for k in range(14):
                x = -130 + k * 20
                circle(c, x, -150 - 40 * math.sin((k + 1) / 15 * math.pi), 16)
                fs(c, col, INK, 5)
    if kind == "blond":  # Eminem: short bleached buzz
        c.move_to(-150, -60)
        c.curve_to(-160, -176, -80, -208, 0, -208)
        c.curve_to(80, -208, 160, -176, 150, -60)
        c.curve_to(130, -120, 90, -132, 0, -130)
        c.curve_to(-90, -132, -130, -120, -150, -60)
        c.close_path()
        fs(c, col, INK, 8)


def draw_face(c, p):
    """p: skin, hair, hair_col, beard, beard_col, mood, extras (shades, eyepatch, headphones, tattoos, grill)."""
    sk = hexc(p["skin"])
    ex = p.get("extras", ())
    _hair_back(c, p.get("hair", "buzz"), hexc(p.get("hair_col", "#1C1C24")))
    for sx in (-1, 1):
        ellipse(c, sx * 158, 14, 28, 40)
        fs(c, sk, INK, 9)
    c.move_to(-150, -20)
    c.curve_to(-160, -160, -80, -200, 0, -200)
    c.curve_to(80, -200, 160, -160, 150, -20)
    c.curve_to(150, 90, 100, 170, 0, 174)
    c.curve_to(-100, 170, -150, 90, -150, -20)
    c.close_path()
    fs(c, sk, INK, 10)
    ellipse(c, 0, 22, 22, 14)
    src(c, hexc(p.get("nose", "#00000022"), 0.25))
    c.fill()
    _beard(c, p.get("beard", "none"), hexc(p.get("beard_col", "#1C1C24")))
    _hair_top(c, p.get("hair", "buzz"), hexc(p.get("hair_col", "#1C1C24")))
    mood = p.get("mood", "smirk")
    _eyes(c, mood, sk)
    _brows(c, mood, hexc(p.get("brow_col", "#1C1C24")))
    _mouth(c, mood, "grill" in ex)
    if "tattoos" in ex:  # Wayne-style face tattoos: teardrops + a star
        for k, (x, y) in enumerate(((-70, 18), (-46, 24))):
            c.move_to(x, y)
            c.curve_to(x + 8, y + 12, x + 4, y + 22, x, y + 22)
            c.curve_to(x - 4, y + 22, x - 8, y + 12, x, y)
            fs(c, hexc("#1C2A3A"), None, 0)
        _star(c, 96, -110, 18)
        fs(c, hexc("#1C2A3A"), None, 0)
    if "shades" in ex:
        for sx in (-1, 1):
            c.move_to(sx * 14, -54)
            c.line_to(sx * 112, -58)
            c.curve_to(sx * 116, -4, sx * 72, 14, sx * 42, 6)
            c.curve_to(sx * 18, -2, sx * 10, -26, sx * 14, -54)
            c.close_path()
            fs(c, hexc("#121318"), INK, 6)
            line(c, [(sx * 34, -40), (sx * 62, -42)], hexc("#FFFFFF", 0.5), 6)
        line(c, [(-16, -50), (16, -50)], hexc("#121318"), 10)
    if "eyepatch" in ex:
        line(c, [(-160, -80), (160, -10)], INK, 12)
        ellipse(c, 64, -28, 46, 38)
        fs(c, hexc("#121318"), INK, 6)
    if "headphones" in ex:
        c.new_path()
        c.arc(0, -40, 178, math.pi * 1.05, math.pi * 1.95)
        src(c, INK)
        c.set_line_width(34)
        c.stroke_preserve()
        src(c, RED)
        c.set_line_width(20)
        c.stroke()
        for sx in (-1, 1):
            rrect(c, sx * 168 - 34, -40, 68, 110, 30)
            fs(c, RED, INK, 8)
            circle(c, sx * 168, 15, 18)
            fs(c, WHITE, INK, 4)


# ================================================================== costumes (hero-inspired, not copies)
def _torso(c, col, w=225):
    c.move_to(-w, 440)
    c.curve_to(-w - 5, 290, -w + 45, 196, -96, 180)
    c.line_to(96, 180)
    c.curve_to(w - 45, 196, w + 5, 290, w, 440)
    c.close_path()
    fs(c, col, INK, 10)


def _arm(c, pts, col, lw=62):
    line(c, pts, INK, lw + 18)
    line(c, pts, col, lw)


def _fist(c, x, y, sk, r=40):
    rrect(c, x - r, y - r * 0.9, 2 * r, 1.8 * r, r * 0.5)
    fs(c, sk, INK, 8)
    for k in range(3):
        line(c, [(x - r * 0.6 + k * r * 0.6, y - r * 0.9), (x - r * 0.6 + k * r * 0.6, y - r * 0.4)], INK, 5)


def _claws(c, x, y, ang=-math.pi / 2, n=3, length=230):
    for k in range(n):
        dx = (k - (n - 1) / 2) * 26
        bx, by = x + dx * math.cos(ang + math.pi / 2), y + dx * math.sin(ang + math.pi / 2)
        ex, ey = bx + length * math.cos(ang), by + length * math.sin(ang)
        c.move_to(bx - 9 * math.cos(ang + math.pi / 2), by - 9 * math.sin(ang + math.pi / 2))
        c.line_to(ex, ey)
        c.line_to(bx + 9 * math.cos(ang + math.pi / 2), by + 9 * math.sin(ang + math.pi / 2))
        c.close_path()
        fs(c, METAL, INK, 6)
        line(c, [(bx, by), (bx + 0.8 * (ex - bx), by + 0.8 * (ey - by))], METAL_LT, 4)


def costume_wolverine(c, sk):
    """Claws out: both fists up, three metal claws each; a yellow vest with black side stripes over a dark tee."""
    _arm(c, [(-170, 250), (-280, 120), (-250, -20)], sk)
    _arm(c, [(170, 250), (280, 120), (250, -20)], sk)
    _torso(c, hexc("#2A3A66"))
    c.move_to(-150, 440)
    c.line_to(-130, 200)
    c.line_to(-60, 186)
    c.line_to(-20, 440)
    c.close_path()
    fs(c, hexc("#F5C518"), INK, 8)
    c.move_to(150, 440)
    c.line_to(130, 200)
    c.line_to(60, 186)
    c.line_to(20, 440)
    c.close_path()
    fs(c, hexc("#F5C518"), INK, 8)
    for sx in (-1, 1):
        for k in range(3):
            y = 260 + k * 55
            c.move_to(sx * 140, y)
            c.line_to(sx * 100, y + 18)
            c.line_to(sx * 138, y + 30)
            c.close_path()
            fs(c, INK, None, 0)


def costume_wolverine_front(c, sk):
    for sx in (-1, 1):
        _claws(c, sx * 250, -60, -math.pi / 2 + sx * 0.15)
        _fist(c, sx * 250, -30, sk, 44)


def costume_panther(c, sk):
    """Black suit with silver tribal lines and a silver necklace; arms crossed on the chest (the salute)."""
    _torso(c, hexc("#16161E"))
    for k in range(4):
        y = 230 + k * 50
        c.move_to(-160, y)
        for q in range(9):
            c.line_to(-160 + q * 40, y + (14 if q % 2 else 0))
        src(c, hexc("#8E96A6"))
        c.set_line_width(5)
        c.stroke()
    for k in range(11):  # the necklace of silver teeth
        a = math.pi * (0.12 + 0.76 * k / 10)
        x, y = 105 * math.cos(a), 186 + 60 * math.sin(a)
        c.move_to(x - 9, y)
        c.line_to(x, y + 26)
        c.line_to(x + 9, y)
        c.close_path()
        fs(c, METAL, INK, 3)


def costume_panther_front(c, sk):
    _arm(c, [(-170, 250), (60, 120)], hexc("#16161E"), 66)
    _arm(c, [(170, 250), (-60, 120)], hexc("#16161E"), 66)
    _fist(c, 60, 110, hexc("#16161E"), 40)
    _fist(c, -60, 110, hexc("#16161E"), 40)


def costume_venom(c, sk):
    """Grey hoodie, half his body taken over by black symbiote goo (with white vein)."""
    _arm(c, [(-170, 250), (-210, 420)], hexc("#7A808C"))
    _arm(c, [(170, 250), (210, 420)], hexc("#121218"))
    _torso(c, hexc("#7A808C"))
    c.move_to(0, 180)
    c.curve_to(40, 260, -20, 340, 30, 440)
    c.line_to(230, 440)
    c.curve_to(230, 290, 180, 196, 96, 180)
    c.close_path()
    fs(c, hexc("#121218"), INK, 8)
    c.move_to(80, 250)
    c.curve_to(120, 300, 90, 360, 140, 420)
    src(c, (1, 1, 1, 0.6))
    c.set_line_width(5)
    c.stroke()
    for sx, y in ((-1, 210), (-1, 230)):  # hood strings
        line(c, [(-40 + 80 * (y == 230), y), (-36 + 80 * (y == 230), y + 70)], WHITE, 7)


def venom_face(c):
    """The symbiote creeping over the right half of the face: a white eye shape + teeth."""
    c.save()
    c.move_to(10, -210)
    c.curve_to(60, -120, -10, -40, 30, 40)
    c.curve_to(0, 110, 40, 150, 20, 190)
    c.line_to(200, 190)
    c.line_to(200, -210)
    c.close_path()
    c.clip()
    c.move_to(-150, -20)
    c.curve_to(-160, -160, -80, -200, 0, -200)
    c.curve_to(80, -200, 160, -160, 150, -20)
    c.curve_to(150, 90, 100, 170, 0, 174)
    c.curve_to(-100, 170, -150, 90, -150, -20)
    c.close_path()
    fs(c, hexc("#121218"), INK, 10)
    c.move_to(30, -60)  # the white eye
    c.curve_to(80, -90, 140, -70, 140, -20)
    c.curve_to(110, -30, 70, -20, 30, -60)
    fs(c, WHITE, INK, 5)
    c.move_to(30, 70)  # grin with teeth
    c.curve_to(70, 120, 120, 110, 150, 60)
    c.curve_to(110, 80, 70, 84, 30, 70)
    fs(c, WHITE, INK, 5)
    for k in range(6):
        x = 40 + k * 18
        line(c, [(x, 72 + k * 2), (x + 4, 100 - abs(k - 3) * 4)], INK, 3)
    c.restore()
    c.move_to(10, -210)
    c.curve_to(60, -120, -10, -40, 30, 40)
    c.curve_to(0, 110, 40, 150, 20, 190)
    src(c, INK)
    c.set_line_width(8)
    c.stroke()


def costume_fury(c, sk):
    """Long black leather coat with a high collar."""
    _arm(c, [(-180, 250), (-220, 420)], hexc("#1A1A22"))
    _arm(c, [(180, 250), (220, 420)], hexc("#1A1A22"))
    _torso(c, hexc("#1A1A22"), 240)
    for sx in (-1, 1):
        c.move_to(sx * 60, 180)
        c.line_to(sx * 150, 120)
        c.line_to(sx * 170, 260)
        c.line_to(sx * 40, 440)
        c.close_path()
        fs(c, hexc("#2A2A34"), INK, 8)
    c.move_to(-40, 190)
    c.line_to(0, 300)
    c.line_to(40, 190)
    c.close_path()
    fs(c, hexc("#3A3A44"), INK, 6)


def costume_ironman(c, sk):
    """Red and gold armour plates, a glowing round light in the chest."""
    _arm(c, [(-170, 250), (-215, 420)], hexc("#B3121A"))
    _arm(c, [(170, 250), (215, 420)], hexc("#B3121A"))
    _torso(c, hexc("#B3121A"))
    for sx in (-1, 1):
        c.move_to(sx * 30, 200)
        c.line_to(sx * 150, 230)
        c.line_to(sx * 140, 330)
        c.line_to(sx * 40, 340)
        c.close_path()
        fs(c, hexc("#E0A10E"), INK, 7)
    circle(c, 0, 300, 60)
    src(c, hexc("#9FF0FF", 0.45))
    c.fill()
    circle(c, 0, 300, 38)
    fs(c, hexc("#DFFBFF"), INK, 7)
    circle(c, 0, 300, 20)
    fs(c, hexc("#7FE0F5"), None, 0)


def costume_cap(c, sk):
    """Blue suit with a white star, a round red-white-blue shield on his arm."""
    _arm(c, [(-170, 250), (-215, 420)], hexc("#1F4FA8"))
    _torso(c, hexc("#1F4FA8"))
    _star(c, 0, 300, 70)
    fs(c, WHITE, INK, 7)
    for k in range(4):
        rrect(c, 110, 380 - k * 0, 0, 0, 0)


def costume_cap_front(c, sk):
    c.save()
    c.translate(220, 300)
    for k, col in enumerate(("#C4161C", "#F4F4F0", "#C4161C", "#1F4FA8")):
        circle(c, 0, 0, 170 - k * 40)
        fs(c, hexc(col), INK, 7)
    _star(c, 0, 0, 42)
    fs(c, WHITE, INK, 4)
    c.restore()


def costume_deadpool(c, sk):
    """Red suit with black side panels, a red mask pushed up on the forehead, two sword handles over the shoulders."""
    for sx in (-1, 1):
        line(c, [(sx * 60, 200), (sx * 230, -200)], INK, 30)
        line(c, [(sx * 60, 200), (sx * 230, -200)], hexc("#3A3A44"), 16)
        rrect(c, sx * 230 - 22, -240, 44, 60, 10)
        fs(c, hexc("#8E96A6"), INK, 6)
    _arm(c, [(-170, 250), (-215, 420)], hexc("#B3121A"))
    _arm(c, [(170, 250), (215, 420)], hexc("#B3121A"))
    _torso(c, hexc("#B3121A"))
    for sx in (-1, 1):
        c.move_to(sx * 225, 440)
        c.curve_to(sx * 225, 320, sx * 190, 240, sx * 140, 210)
        c.line_to(sx * 110, 440)
        c.close_path()
        fs(c, hexc("#1A1A22"), INK, 7)
    line(c, [(-150, 330), (150, 330)], INK, 24)


def deadpool_mask_up(c):
    """The rolled-up mask on top of the head (face fully visible)."""
    c.move_to(-158, -120)
    c.curve_to(-160, -230, 160, -230, 158, -120)
    c.curve_to(100, -150, -100, -150, -158, -120)
    c.close_path()
    fs(c, hexc("#B3121A"), INK, 9)
    for sx in (-1, 1):
        ellipse(c, sx * 60, -180, 36, 16, sx * 0.2)
        fs(c, WHITE, INK, 5)


def costume_quick(c, sk):
    """Blue running suit with white lightning stripes; speed lines behind."""
    for k in range(7):
        y = -150 + k * 80
        line(c, [(-420, y), (-260, y)], hexc("#BFE6FF", 0.9), 10)
    _arm(c, [(-170, 250), (-215, 420)], hexc("#2E6FD8"))
    _arm(c, [(170, 250), (215, 420)], hexc("#2E6FD8"))
    _torso(c, hexc("#2E6FD8"))
    c.move_to(-40, 190)
    c.line_to(30, 280)
    c.line_to(-20, 290)
    c.line_to(50, 440)
    c.line_to(-10, 320)
    c.line_to(40, 310)
    c.line_to(-30, 190)
    c.close_path()
    fs(c, WHITE, INK, 6)


def costume_groot(c, sk):
    """Bark-textured sleeves and chest, a few leaves sprouting from his shoulders."""
    bark = hexc("#8B5A2B")
    _arm(c, [(-170, 250), (-215, 420)], bark)
    _arm(c, [(170, 250), (215, 420)], bark)
    _torso(c, bark)
    for k in range(9):
        x = -170 + k * 42
        c.move_to(x, 200 + (k % 2) * 30)
        c.curve_to(x + 14, 280, x - 10, 360, x + 8, 440)
        src(c, hexc("#6A4320"))
        c.set_line_width(7)
        c.stroke()
    for sx, ang in ((-1, -0.6), (1, 0.5), (1, -0.2)):
        c.save()
        c.translate(sx * 160, 200)
        c.rotate(ang)
        c.move_to(0, 0)
        c.curve_to(30, -40, 70, -40, 90, -10)
        c.curve_to(60, 10, 30, 10, 0, 0)
        c.close_path()
        fs(c, hexc("#4FB34F"), INK, 6)
        c.restore()


def leaves_in_hair(c):
    for (x, y, a) in ((-110, -170, -0.6), (40, -205, 0.1), (120, -150, 0.7)):
        c.save()
        c.translate(x, y)
        c.rotate(a)
        c.move_to(0, 0)
        c.curve_to(14, -30, 44, -36, 60, -10)
        c.curve_to(40, 6, 18, 6, 0, 0)
        c.close_path()
        fs(c, hexc("#4FB34F"), INK, 5)
        c.restore()


COSTUMES = {"wolverine": costume_wolverine, "panther": costume_panther, "venom": costume_venom,
            "fury": costume_fury, "ironman": costume_ironman, "cap": costume_cap, "deadpool": costume_deadpool,
            "quick": costume_quick, "groot": costume_groot}


def draw_hero(c, p):
    """A rapper bust in a hero-inspired costume. p = face spec + 'costume'."""
    cos = p["costume"]
    sk = hexc(p["skin"])
    COSTUMES[cos](c, sk)
    rrect(c, -48, 118, 96, 86, 20)
    fs(c, sk, INK, 9)
    if cos == "fury":  # coat collar up behind the neck
        for sx in (-1, 1):
            c.move_to(sx * 40, 210)
            c.line_to(sx * 120, 90)
            c.line_to(sx * 150, 180)
            c.close_path()
            fs(c, hexc("#2A2A34"), INK, 7)
    c.save()
    c.translate(0, -20)
    if p.get("pac"):
        draw_pac_head(c, p.get("mood", "defiant"), "bandana")
    else:
        draw_face(c, p)
    if cos == "venom":
        venom_face(c)
    if cos == "deadpool":
        deadpool_mask_up(c)
    if cos == "groot":
        leaves_in_hair(c)
    c.restore()
    if cos == "wolverine":
        costume_wolverine_front(c, sk)
    elif cos == "panther":
        costume_panther_front(c, sk)
    elif cos == "cap":
        costume_cap_front(c, sk)


def draw_mystery(c):
    """A dark silhouette with a big question mark (Drake? you tell us)."""
    _torso(c, hexc("#2A2A34"))
    rrect(c, -48, 118, 96, 86, 20)
    fs(c, hexc("#2A2A34"), INK, 9)
    c.save()
    c.translate(0, -20)
    c.move_to(-150, -20)
    c.curve_to(-160, -160, -80, -200, 0, -200)
    c.curve_to(80, -200, 160, -160, 150, -20)
    c.curve_to(150, 90, 100, 170, 0, 174)
    c.curve_to(-100, 170, -150, 90, -150, -20)
    c.close_path()
    fs(c, hexc("#2A2A34"), INK, 10)
    _txt(c, "?", 260, 0, 90, hexc("#FFD23F"), INK, 14)
    c.restore()
