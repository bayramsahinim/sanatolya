"""Creeper-hoodie costume for Just Needy + props (our own drawings in the house sticker style).

Costumes (drawn over the normal Just Needy figure, head/body coordinates of jeans_pocket.art):
  "creeper"       green pixel hoodie with a creeper face on the chest
  "creeper_pick"  the same + the diamond pickaxe in the right hand (use the "hold" pose)
Official Minecraft renders (assets/img/creeper, assets/img/minecraft) come from the Minecraft Wiki.
"""
import os

import cairo
import numpy as np

from cinecode.core import fs, hexc, line, rrect, src
from episodes.first_emoji import art as F
from episodes.jeans_pocket.art import INK2, WHITE, _body, _font
from episodes.minecraft_size import art as M

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CR = os.path.join(ROOT, "assets", "img", "creeper")
GREENS = [hexc("#4FA34A"), hexc("#3E8A3A"), hexc("#68BF5C"), hexc("#2F6E2C"), hexc("#5AB252")]
FACE = ["........",
        ".XX..XX.",
        ".XX..XX.",
        "...XX...",
        "..XXXX..",
        "..XXXX..",
        "..X..X..",
        "........"]


def _creeper_hoodie(c):
    c.save()
    _body(c)
    c.clip()
    rng = np.random.default_rng(3)
    M._pixels(c, -120, -240, 12, 10, 20, lambda i, j: GREENS[int(rng.integers(0, 5))])
    px = 11
    M._pixels(c, -4 * px, -196, 8, 8, px, lambda i, j: hexc("#111111") if FACE[j][i] == "X" else None)
    c.restore()
    _body(c)
    fs(c, None, INK2, 6)


F.COSTUMES["creeper"] = (_creeper_hoodie,)
F.COSTUMES["creeper_pick"] = (_creeper_hoodie, M._pickaxe_hold)


_GREEN_HOODIE = {"JN_BLUE": hexc("#4FA34A"), "JN_BLUE_DK": hexc("#2F6E2C"), "JN_BLUE_LT": hexc("#7CCB6E")}


def _draw_green(c, pose, look, costume):
    """Draw Just Needy with the sleeves/hood recoloured creeper green, then the pixel hoodie on top."""
    from episodes.jeans_pocket import art as JP
    old = {k: getattr(JP, k) for k in _GREEN_HOODIE}
    try:
        for k, v in _GREEN_HOODIE.items():
            setattr(JP, k, v)
        F.draw_jn_costume(c, pose, look, costume)
    finally:
        for k, v in old.items():
            setattr(JP, k, v)


def jn_sticker(pose, look, costume="creeper"):
    w, h = 760, 680
    return F.sticker(("crjn", pose, look.key(), costume), w, h,
                     lambda c: (c.translate(-20, 80), _draw_green(c, pose, look, costume)), border=12)


def draw_stamp(c, txt="FRAUD"):
    """Red rubber-stamp imprint (rotated by the caller)."""
    rrect(c, -300, -95, 600, 190, 18)
    c.set_line_width(16)
    src(c, hexc("#E21B1B"))
    c.stroke()
    rrect(c, -272, -70, 544, 140, 10)
    c.set_line_width(6)
    c.stroke()
    _font(c, 120)
    ext = c.text_extents(txt)
    c.move_to(-ext.x_advance / 2, 44)
    c.text_path(txt)
    c.fill()


def draw_swap_arrows(c):
    """Two curved arrows chasing each other (height <-> width swap)."""
    import math
    for s_ in (1, -1):
        c.save()
        c.rotate(0 if s_ == 1 else math.pi)
        c.new_path()
        c.arc(0, 0, 120, math.pi * 1.1, math.pi * 1.85)
        c.set_line_width(26)
        src(c, INK2)
        c.stroke_preserve()
        c.set_line_width(16)
        src(c, hexc("#FFD23F"))
        c.stroke()
        a = math.pi * 1.85
        x, y = 120 * math.cos(a), 120 * math.sin(a)
        c.move_to(x + 34, y - 10)
        c.line_to(x - 14, y - 34)
        c.line_to(x - 4, y + 26)
        c.close_path()
        fs(c, hexc("#FFD23F"), INK2, 6)
        c.restore()


def draw_sticky(c, txt="EXPLODE?"):
    """Yellow sticky note: the whole 'design meeting'."""
    rrect(c, -170, -150, 340, 300, 8)
    fs(c, hexc("#FFE55C"), INK2, 7)
    _font(c, 64)
    ext = c.text_extents(txt)
    c.move_to(-ext.x_advance / 2, 0)
    c.text_path(txt)
    src(c, INK2)
    c.fill()


def draw_house(c):
    """Little Minecraft-style plank house with a dark roof (the one the creeper blows up)."""
    rng = np.random.default_rng(7)
    planks = [hexc("#B8925A"), hexc("#A7814C"), hexc("#C59E64"), hexc("#9C7744")]
    M._pixels(c, -200, -60, 10, 8, 40, lambda i, j: planks[int(rng.integers(0, 4))])
    c.rectangle(-200, -60, 400, 320)
    fs(c, None, INK2, 8)
    c.move_to(-240, -60)
    c.line_to(0, -250)
    c.line_to(240, -60)
    c.close_path()
    fs(c, hexc("#5A3A22"), INK2, 8)
    c.rectangle(-50, 120, 100, 140)                    # door
    fs(c, hexc("#6E4A2A"), INK2, 6)
    for x in (-150, 70):                               # windows
        c.rectangle(x, 0, 80, 80)
        fs(c, hexc("#A8DDF5"), INK2, 6)
        line(c, [(x + 40, 0), (x + 40, 80)], INK2, 4)
        line(c, [(x, 40), (x + 80, 40)], INK2, 4)


# ------------------------------------------------------------------ v2 props (one new picture per beat)
def draw_code(c, rows, hl=-1, shown=99):
    """Dark code window; `rows` are strings, `shown` = how many rows are typed in, `hl` = red highlight row."""
    import math
    w_, h_ = 860, 120 + 96 * len(rows)
    rrect(c, -w_ / 2, -h_ / 2, w_, h_, 26)
    fs(c, hexc("#1E2433"), INK2, 8)
    rrect(c, -w_ / 2, -h_ / 2, w_, 70, 26)
    src(c, hexc("#343C52"))
    c.fill()
    for k, col in enumerate(("#FF5F57", "#FEBC2E", "#28C840")):
        c.arc(-w_ / 2 + 48 + 40 * k, -h_ / 2 + 35, 13, 0, 2 * math.pi)
        src(c, hexc(col))
        c.fill()
    _font(c, 62)
    for k, r in enumerate(rows[:shown]):
        y = -h_ / 2 + 140 + 96 * k
        if k == hl:
            rrect(c, -w_ / 2 + 20, y - 66, w_ - 40, 88, 14)
            src(c, hexc("#E21B1B", 0.55))
            c.fill()
        x = -w_ / 2 + 50
        for part, col in _code_parts(r):
            c.move_to(x, y)
            src(c, hexc(col))
            c.show_text(part)
            x += c.text_extents(part).x_advance


def _code_parts(r):
    if "=" in r:
        a, b = r.split("=", 1)
        return [(a, "#9CDCFE"), ("=", "#FFFFFF"), (b, "#B5CEA8")]
    return [(r, "#C586C0")]


def draw_eyes(c, lx=0.0, ly=0.0):
    """Two huge staring cartoon eyes; (lx, ly) in -1..1 moves the pupils."""
    import math
    for s_ in (-1, 1):
        c.save()
        c.translate(s_ * 190, 0)
        c.scale(1.0, 1.25)
        c.arc(0, 0, 170, 0, 2 * math.pi)
        c.restore()
        fs(c, hexc("#FFFFFF"), INK2, 10)
        px, py = s_ * 190 + lx * 70, ly * 90
        c.arc(px, py, 88, 0, 2 * math.pi)
        src(c, INK2)
        c.fill()
        c.arc(px - 30, py - 34, 24, 0, 2 * math.pi)
        src(c, hexc("#FFFFFF"))
        c.fill()


def draw_chip(c, txt="AI"):
    """Microchip with a label (the pig's 'look at the player' brain)."""
    for k in range(5):
        o = -160 + k * 80
        for (x0, y0, x1, y1) in ((o, -230, o, -170), (o, 170, o, 230), (-230, o, -170, o), (170, o, 230, o)):
            line(c, [(x0, y0), (x1, y1)], INK2, 30)
            line(c, [(x0, y0), (x1, y1)], hexc("#C9D2DE"), 16)
    rrect(c, -180, -180, 360, 360, 30)
    fs(c, hexc("#2B3245"), INK2, 9)
    rrect(c, -120, -120, 240, 240, 16)
    fs(c, hexc("#3E4862"), hexc("#7CCB6E"), 6)
    _font(c, 150)
    e = c.text_extents(txt)
    c.move_to(-e.x_advance / 2, 52)
    src(c, hexc("#7CCB6E"))
    c.show_text(txt)


def draw_heart(c, r=150):
    import math
    c.move_to(0, r * 0.95)
    c.curve_to(-r * 1.5, -r * 0.1, -r * 0.75, -r * 1.25, 0, -r * 0.45)
    c.curve_to(r * 0.75, -r * 1.25, r * 1.5, -r * 0.1, 0, r * 0.95)
    c.close_path()
    fs(c, hexc("#FF4F7B"), INK2, 9)
    c.save()
    c.translate(-r * 0.45, -r * 0.4)
    c.rotate(-0.6)
    c.scale(1, 0.55)
    c.arc(0, 0, r * 0.22, 0, 2 * math.pi)
    c.restore()
    src(c, hexc("#FFFFFF", 0.8))
    c.fill()


def draw_bubble(c, txt="WHAT IF IT|EXPLODED?", tail=-1):
    """White speech bubble; tail points down-left (tail=-1) or down-right (+1)."""
    rows = txt.split("|")
    _font(c, 84)
    w_ = max(c.text_extents(r).x_advance for r in rows) + 120
    h_ = 100 * len(rows) + 70
    rrect(c, -w_ / 2, -h_ / 2, w_, h_, 60)
    c.move_to(tail * w_ * 0.18 - 40, h_ / 2 - 4)
    c.line_to(tail * w_ * 0.36, h_ / 2 + 110)
    c.line_to(tail * w_ * 0.18 + 50, h_ / 2 - 4)
    fs(c, hexc("#FFFFFF"), INK2, 9)
    rrect(c, -w_ / 2, -h_ / 2, w_, h_, 60)
    src(c, hexc("#FFFFFF"))
    c.fill()
    for k, r in enumerate(rows):
        e = c.text_extents(r)
        c.move_to(-e.x_advance / 2, -h_ / 2 + 110 + 100 * k)
        src(c, INK2)
        c.show_text(r)


def draw_friend(c, look=1.0):
    """Faceless 'friend' blob (a generic pal, not a real person): orange round head, tiny body."""
    import math
    rrect(c, -110, 40, 220, 230, 90)
    fs(c, hexc("#FF9A3D"), INK2, 9)
    c.arc(0, -70, 140, 0, 2 * math.pi)
    fs(c, hexc("#FFE0B8"), INK2, 9)
    for s_ in (-1, 1):
        c.arc(s_ * 48 + 22 * look, -90, 17, 0, 2 * math.pi)
        src(c, INK2)
        c.fill()
    c.new_path()
    c.arc(22 * look, -40, 52, 0.15 * math.pi, 0.85 * math.pi)
    c.set_line_width(9)
    src(c, INK2)
    c.stroke()


def draw_speed(c, n=5):
    """Motion lines (run away)."""
    for k in range(n):
        y = -160 + k * 80
        ln = 260 + 90 * (k % 2)
        line(c, [(-ln / 2, y), (ln / 2, y)], INK2, 22)
        line(c, [(-ln / 2, y), (ln / 2, y)], hexc("#FFFFFF"), 10)


def draw_sweat(c):
    import math
    c.move_to(0, -80)
    c.curve_to(60, 0, 60, 70, 0, 70)
    c.curve_to(-60, 70, -60, 0, 0, -80)
    fs(c, hexc("#7FD3FF"), INK2, 7)
    c.arc(-16, 30, 12, 0, 2 * math.pi)
    src(c, hexc("#FFFFFF"))
    c.fill()


def draw_trophy(c):
    """Gold cup for 'the best part'."""
    import math
    c.move_to(-150, -170)
    c.line_to(150, -170)
    c.curve_to(150, 20, 80, 90, 0, 90)
    c.curve_to(-80, 90, -150, 20, -150, -170)
    c.close_path()
    fs(c, hexc("#FFC531"), INK2, 9)
    for s_ in (-1, 1):
        c.new_path()
        c.arc(s_ * 160, -90, 60, -math.pi / 2, math.pi / 2) if s_ == 1 else c.arc_negative(-160, -90, 60, -math.pi / 2, math.pi / 2)
        c.set_line_width(26)
        src(c, INK2)
        c.stroke_preserve()
        c.set_line_width(14)
        src(c, hexc("#FFC531"))
        c.stroke()
    c.rectangle(-30, 90, 60, 70)
    fs(c, hexc("#E8A91C"), INK2, 8)
    rrect(c, -110, 160, 220, 60, 10)
    fs(c, hexc("#7A4A26"), INK2, 8)
    _font(c, 120)
    e = c.text_extents("1")
    c.move_to(-e.x_advance / 2, -10)
    src(c, hexc("#FFFFFF"))
    c.show_text("1")
