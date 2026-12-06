"""Character sheets for "Your Life as Zeus".

    python -m episodes.zeus.charsheet [out_dir]

Writes: sheet_1_main_cast.png, sheet_2_gods_monsters.png, sheet_3_zeus_expressions.png
"""
import pathlib
import sys

import cairo

from cinecode.chibi import (Chibi, Pose, INK, draw_baby, draw_goat, draw_typhon, draw_hundred_hander,
                            draw_cyclops, glow)
from cinecode.core import hexc
from episodes.zeus.cast import CAST, SHEET_POSES

W, H = 1920, 1080
FONT = "Montserrat ExtraBold"


def background(cr, title):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *hexc("#2a1550")[:3])
    g.add_color_stop_rgb(1, *hexc("#0f1a3d")[:3])
    cr.set_source(g)
    cr.paint()
    glow(cr, W / 2, H * 0.55, 900, hexc("#5a3fb0"), 0.35)
    cr.select_font_face(FONT)
    cr.set_font_size(40)
    cr.move_to(40, 62)
    cr.text_path(title)
    cr.set_source_rgb(*INK[:3])
    cr.set_line_width(8)
    cr.stroke_preserve()
    cr.set_source_rgb(1, 0.85, 0.3)
    cr.fill()


def floor(cr, x, y, w):
    cr.save()
    cr.translate(x, y)
    cr.scale(w, w * 0.18)
    cr.arc(0, 0, 1, 0, 6.2832)
    cr.restore()
    cr.set_source_rgba(0, 0, 0, 0.35)
    cr.fill()


def label(cr, x, y, name, sub=""):
    cr.select_font_face(FONT)
    for txt, size, col, dy in ((name, 26, (1, 1, 1), 0), (sub, 18, (0.75, 0.8, 1.0), 28)):
        if not txt:
            continue
        cr.set_font_size(size)
        ext = cr.text_extents(txt)
        cr.move_to(x - ext.x_advance / 2, y + dy)
        cr.text_path(txt)
        cr.set_source_rgb(*INK[:3])
        cr.set_line_width(6)
        cr.stroke_preserve()
        cr.set_source_rgb(*col)
        cr.fill()


def fig(cr, key, x, y, s, **kw):
    p = SHEET_POSES.get(key, Pose()).but(x=x, y=y, s=s, **kw)
    floor(cr, x, y, 110 * s)
    return Chibi(CAST[key]).draw(cr, p)


def sheet1(cr):
    background(cr, "YOUR LIFE AS ZEUS — MAIN CAST")
    base = 900
    # Zeus ages
    floor(cr, 150, base, 95)
    draw_baby(cr, 150, base, 0.85)
    label(cr, 150, base + 50, "ZEUS", "LVL 1 · baby")
    fig(cr, "zeus_child", 360, base, 1.0)
    label(cr, 360, base + 50, "ZEUS", "LVL 10 · Crete")
    fig(cr, "zeus_young", 600, base, 0.95)
    label(cr, 600, base + 50, "ZEUS", "LVL 50 · Titan war")
    fig(cr, "zeus_king", 860, base, 0.95)
    label(cr, 860, base + 50, "ZEUS", "LVL 99 · king")
    # family + allies
    fig(cr, "kronos", 1130, base, 0.92)
    label(cr, 1130, base + 50, "KRONOS", "father · titan king")
    fig(cr, "kronos_old", 1350, base, 0.95)
    label(cr, 1350, base + 50, "KRONOS", "final level")
    fig(cr, "rhea", 1520, base, 0.95)
    label(cr, 1520, base + 50, "RHEA", "mother")
    fig(cr, "metis", 1720, base, 0.95)
    label(cr, 1720, base + 50, "METIS", "friend · 1st wife")
    # Amalthea in the upper area
    floor(cr, 1640, 420, 140)
    draw_goat(cr, 1600, 420, 0.95)
    label(cr, 1640, 465, "AMALTHEA", "the goat who raised him")


def sheet2(cr):
    background(cr, "YOUR LIFE AS ZEUS — GODS & MONSTERS")
    base = 930
    for i, (key, name, sub) in enumerate((
            ("hera", "HERA", "queen · wife"), ("poseidon", "POSEIDON", "brother · sea"),
            ("hades", "HADES", "brother · underworld"), ("hermes", "HERMES", "son · thief"),
            ("athena", "ATHENA", "daughter of Metis"), ("prometheus", "PROMETHEUS", "fire thief"),
            ("thetis", "THETIS", "sea goddess"))):
        x = 140 + i * 205
        fig(cr, key, x, base, 0.85)
        label(cr, x, base + 45, name, sub)
    # monsters, top row
    floor(cr, 330, 500, 150)
    draw_typhon(cr, 330, 500, 0.6)
    label(cr, 330, 540, "TYPHON", "boss · LVL 6")
    floor(cr, 900, 500, 140)
    draw_hundred_hander(cr, 900, 500, 0.8)
    label(cr, 900, 540, "HUNDRED-HANDER", "freed from Tartarus")
    floor(cr, 1450, 500, 110)
    draw_cyclops(cr, 1450, 500, 0.95)
    label(cr, 1450, 540, "CYCLOPS", "smith of the thunderbolt")
    floor(cr, 1790, 500, 70)
    draw_goat(cr, 1755, 500, 0.55, broken_horn=True, star=True)
    label(cr, 1790, 540, "CAPELLA", "Amalthea as a star")


def sheet3(cr):
    background(cr, "EXPRESSIONS — ZEUS (KING) · ZEUS (CHILD) · KRONOS")
    rows = [("zeus_king", ["neutral", "happy", "angry", "furious", "shocked", "sad", "smug", "pain"], 1.55),
            ("zeus_child", ["happy", "grin", "scared", "sad", "shocked", "angry", "determined", "sleep"], 1.7),
            ("kronos", ["neutral", "smug", "angry", "furious", "shocked", "pain", "sad", "sly"], 1.35)]
    for r, (key, exprs, sc) in enumerate(rows):
        sp = CAST[key]
        for i, e in enumerate(exprs):
            cx_ = 130 + i * 237
            top = 95 + r * 330
            cr.save()
            cr.rectangle(cx_ - 112, top, 224, 280)
            cr.clip()
            g = cairo.LinearGradient(0, top, 0, top + 280)
            g.add_color_stop_rgba(0, 1, 1, 1, 0.06)
            g.add_color_stop_rgba(1, 1, 1, 1, 0.0)
            cr.set_source(g)
            cr.paint()
            # place the head centre ~55% down the cell
            fig_ = Chibi(sp)
            hip_y, sh_y, head_y = fig_._geo(Pose())
            y0 = top + 150 - head_y * sc
            fig_.draw(cr, Pose(x=cx_, y=y0, s=sc, expr=e, arm_l=(8, 5), arm_r=(8, 5)))
            cr.restore()
            label(cr, cx_, top + 310, e.upper())


def render(out_dir):
    out = pathlib.Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    paths = []
    for name, fn in (("sheet_1_main_cast", sheet1), ("sheet_2_gods_monsters", sheet2),
                     ("sheet_3_zeus_expressions", sheet3)):
        surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
        cr = cairo.Context(surf)
        fn(cr)
        p = out / f"{name}.png"
        surf.write_to_png(str(p))
        paths.append(p)
    return paths


if __name__ == "__main__":
    print(render(sys.argv[1] if len(sys.argv) > 1 else "output/zeus/characters"))
