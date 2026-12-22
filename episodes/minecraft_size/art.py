"""Props + Minecraft costume for Just Needy (our own drawings in the house sticker style).

Costumes (drawn over the normal Just Needy figure, head/body coordinates of jeans_pocket.art):
  "mc"        grass-block helmet
  "mc_pick"   helmet + the diamond pickaxe in the right hand (use the "hold" pose)
  "mc_armor"  helmet + pixel diamond chestplate + pickaxe (use the "hold" pose)
Official Minecraft item renders (assets/img/minecraft) are used for the held pickaxe only.
"""
import math
import os

import cairo
import numpy as np
from PIL import Image

from cinecode.core import circle, fs, hexc, line, rrect, src
from episodes.first_emoji import art as F
from episodes.jeans_pocket.art import HEAD_R, HEAD_Y, INK2, WHITE, _font, _body, draw_jn

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MC = os.path.join(ROOT, "assets", "img", "minecraft")
_SURF = {}


def sprite(name):
    """Cairo surface (premultiplied) of an RGBA PNG, cached."""
    if name in _SURF:
        return _SURF[name]
    im = Image.open(os.path.join(MC, name)).convert("RGBA")
    a = np.asarray(im, np.float32)
    al = a[..., 3:4] / 255
    pm = (a[..., :3] * al + 0.5).astype(np.uint8)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, im.width, im.height)
    arr = np.ndarray((im.height, s.get_stride() // 4, 4), np.uint8, s.get_data())[:, :im.width]
    arr[..., 0], arr[..., 1], arr[..., 2] = pm[..., 2], pm[..., 1], pm[..., 0]
    arr[..., 3] = a[..., 3].astype(np.uint8)
    s.mark_dirty()
    _SURF[name] = s
    return s


def _pixels(c, x0, y0, cols, rows, px, colour_at):
    for j in range(rows):
        for i in range(cols):
            col = colour_at(i, j)
            if col is None:
                continue
            c.rectangle(x0 + i * px, y0 + j * px, px + 0.6, px + 0.6)
            src(c, col)
            c.fill()


def _grass_helmet(c):
    """A grass block worn as a helmet: front face, right side and top in a 3/4 view."""
    r = HEAD_R
    x0, x1 = -r * 1.1, r * 1.1
    y0, y1 = HEAD_Y - r * 1.32, HEAD_Y - r * 0.42
    dx, dy = r * 0.42, -r * 0.34  # depth vector
    rng = np.random.default_rng(4)
    greens = [hexc("#5DA83A"), hexc("#4E9530"), hexc("#6DBB45"), hexc("#447F2A")]
    dirts = [hexc("#8A5A3A"), hexc("#7A4E31"), hexc("#9B6A47"), hexc("#6B4229")]
    cols, rows = 8, 3
    px = (x1 - x0) / cols
    drip = [1 if rng.random() < 0.55 else 0 for _ in range(cols)]
    # top face
    c.move_to(x0, y0)
    c.line_to(x0 + dx, y0 + dy)
    c.line_to(x1 + dx, y0 + dy)
    c.line_to(x1, y0)
    c.close_path()
    fs(c, greens[0], None, 0)
    for k in range(10):  # speckles on the top
        u, v = rng.random(), rng.random()
        cx, cy = x0 + u * (x1 - x0) + v * dx, y0 + v * dy
        c.rectangle(cx - 9, cy - 5, 18, 10)
        src(c, greens[1 + k % 3])
        c.fill()
    # right side face
    c.move_to(x1, y0)
    c.line_to(x1 + dx, y0 + dy)
    c.line_to(x1 + dx, y1 + dy)
    c.line_to(x1, y1)
    c.close_path()
    fs(c, dirts[3], None, 0)
    c.move_to(x1, y0)
    c.line_to(x1 + dx, y0 + dy)
    c.line_to(x1 + dx, y0 + dy + px * 0.9)
    c.line_to(x1, y0 + px * 0.9)
    c.close_path()
    fs(c, greens[3], None, 0)
    # front face, pixel texture

    def at(i, j):
        if j == 0 or (j == 1 and drip[i]):
            return greens[int(rng.integers(0, 3))]
        return dirts[int(rng.integers(0, 3))]
    _pixels(c, x0, y0, cols, rows, px, at)
    # ink outline of the whole cube
    c.move_to(x0, y1)
    c.line_to(x0, y0)
    c.line_to(x0 + dx, y0 + dy)
    c.line_to(x1 + dx, y0 + dy)
    c.line_to(x1 + dx, y1 + dy)
    c.line_to(x1, y1)
    c.close_path()
    fs(c, None, INK2, 7)
    line(c, [(x0, y0), (x1, y0), (x1 + dx, y0 + dy)], INK2, 5)
    line(c, [(x1, y0), (x1, y1)], INK2, 5)


def _pickaxe_hold(c):
    """Official diamond pickaxe render in the right hand of the 'hold' pose (hand at 176,-196)."""
    s = sprite("diamond_pickaxe.png")
    size = 230
    k = size / s.get_width()
    hx, hy = 176, -196
    c.save()
    c.translate(hx, hy)
    c.rotate(-0.25)
    c.scale(k, k)
    # the handle end sits at ~(0.12, 0.88) of the sprite; the hand grips a bit above it
    c.set_source_surface(s, -s.get_width() * 0.22, -s.get_height() * 0.78)
    c.get_source().set_filter(cairo.FILTER_NEAREST)
    c.paint()
    c.restore()
    circle(c, hx, hy, 19)  # mitten over the handle
    fs(c, WHITE, INK2, 5)


def _diamond_armor(c):
    """Pixel diamond chestplate over the hoodie."""
    c.save()
    _body(c)
    c.clip()
    cyan = [hexc("#4FD8D2"), hexc("#7DEDE6"), hexc("#2FB5B0"), hexc("#A8F6F0")]
    rng = np.random.default_rng(9)
    _pixels(c, -110, -230, 11, 9, 20, lambda i, j: cyan[int(rng.integers(0, 4))] if (i + j) % 3 else cyan[0])
    c.restore()
    _body(c)
    fs(c, None, INK2, 6)
    line(c, [(-30, -214), (0, -170), (30, -214)], hexc("#1E8E8A"), 7)  # neckline
    for s_ in (-1, 1):  # shoulder pads
        rrect(c, s_ * 66 - 30, -222, 60, 40, 10)
        fs(c, cyan[1], INK2, 5)
    circle(c, -84, -98, 19)  # left mitten stays in front of the plate
    fs(c, WHITE, INK2, 5)


# no grass-block helmet (looked like a silly hat): the pickaxe and the armour carry the theme
F.COSTUMES["mc"] = ()
F.COSTUMES["mc_pick"] = (_pickaxe_hold,)
F.COSTUMES["mc_armor"] = (_diamond_armor, _pickaxe_hold)


def mc_sticker(pose, look, costume="mc"):
    w, h = 760, 680
    return F.sticker(("mcjn", pose, look.key(), costume), w, h,
                     lambda c: (c.translate(-20, 80), F.draw_jn_costume(c, pose, look, costume)), border=12)


# ------------------------------------------------------------------ props
def draw_keycap(c, txt="W", size=360):
    """Chunky keyboard key, seen slightly from above."""
    h = size
    rrect(c, -h / 2, -h / 2 + 30, h, h, 46)
    fs(c, hexc("#9AA3B2"), INK2, 8)  # side / skirt
    rrect(c, -h / 2 + 26, -h / 2, h - 52, h - 70, 36)
    g = cairo.LinearGradient(0, -h / 2, 0, h / 2)
    g.add_color_stop_rgb(0, 0.98, 0.98, 1.0)
    g.add_color_stop_rgb(1, 0.82, 0.85, 0.9)
    c.set_source(g)
    c.fill_preserve()
    src(c, INK2)
    c.set_line_width(7)
    c.stroke()
    _font(c, h * 0.5)
    e = c.text_extents(txt)
    c.move_to(-e.x_advance / 2 - e.x_bearing * 0, -35 + e.height / 2)
    src(c, INK2)
    c.show_text(txt)


def draw_ruler(c, length=520):
    """Yellow tape measure strip reading 1 m."""
    rrect(c, -50, -length / 2, 100, length, 12)
    fs(c, hexc("#FFD23F"), INK2, 7)
    for k in range(21):
        y = -length / 2 + 20 + k * (length - 40) / 20
        L = 40 if k % 10 == 0 else 26 if k % 5 == 0 else 16
        line(c, [(-50, y), (-50 + L, y)], INK2, 4)
    c.save()
    c.rotate(-math.pi / 2)
    _font(c, 64)
    e = c.text_extents("1 m")
    c.move_to(-e.x_advance / 2, 34)
    src(c, INK2)
    c.show_text("1 m")
    c.restore()


def draw_you_are_here(c):
    """Red pin + pulse ring, marking a tiny spot."""
    for r_, a in ((60, 0.25), (38, 0.5)):
        circle(c, 0, 0, r_)
        src(c, (0.92, 0.15, 0.1, a))
        c.fill()
    circle(c, 0, 0, 16)
    fs(c, hexc("#E8241B"), INK2, 5)
    c.move_to(0, -30)
    c.curve_to(-60, -100, -55, -170, 0, -175)
    c.curve_to(55, -170, 60, -100, 0, -30)
    c.close_path()
    fs(c, hexc("#E8241B"), INK2, 7)
    circle(c, 0, -125, 22)
    fs(c, WHITE, INK2, 4)


def draw_world_grid(c, n=9, cell=96):
    """Countless worlds: a field of tiny grass blocks and Earths."""
    s = sprite("grass_block.png")
    e = sprite("earth.png")
    rng = np.random.default_rng(2)
    for j in range(n):
        for i in range(n):
            x = (i - (n - 1) / 2) * cell + rng.uniform(-8, 8)
            y = (j - (n - 1) / 2) * cell + rng.uniform(-8, 8)
            sp = s if (i + j) % 3 else e
            k = cell * 0.82 / sp.get_width()
            c.save()
            c.translate(x, y)
            c.rotate(rng.uniform(-0.25, 0.25))
            c.scale(k, k)
            c.set_source_surface(sp, -sp.get_width() / 2, -sp.get_height() / 2)
            c.paint()
            c.restore()


_CRACKS = [  # block-breaking style cracks, added stage by stage (pickaxe hits)
    [[(-40, -10), (-70, -50), (-110, -60)], [(-40, -10), (-20, 40), (-50, 80)]],
    [[(-40, -10), (30, -30), (80, -80), (130, -90)], [(30, -30), (60, 30), (120, 60)], [(-70, -50), (-60, -100)]],
    [[(-110, -60), (-180, -40), (-220, 10)], [(120, 60), (190, 40), (230, 90)], [(-50, 80), (-120, 100)],
     [(80, -80), (60, -110)], [(-20, 40), (40, 90), (30, 110)]],
]


def draw_like_button(c, liked=False, crack=0):
    """Our own big LIKE pill (thumb + word). `crack` 0-3 = pickaxe hits; `liked` = blue, filled."""
    rrect(c, -250, -110, 500, 220, 110)
    fs(c, hexc("#2F7BEA") if liked else WHITE, INK2, 9)
    c.save()
    c.translate(-150, 4)
    c.scale(0.55, 0.55)
    F.draw_thumbs_up(c)
    c.restore()
    _font(c, 100)
    txt = "LIKED" if liked else "LIKE"
    c.move_to(-25 if liked else -5, 40)
    c.text_path(txt)
    src(c, WHITE if liked else INK2)
    c.fill_preserve()
    c.set_line_width(5)
    src(c, INK2)
    c.stroke()
    for stage in _CRACKS[:crack]:
        for pts in stage:
            line(c, pts, INK2, 9)
            line(c, pts, hexc("#5B5F70"), 4)
