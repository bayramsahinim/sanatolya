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
