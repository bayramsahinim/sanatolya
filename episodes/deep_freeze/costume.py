"""Just Needy in Minecraft gear for the Deep Freeze Short (no hats, per the channel rule).

Outfits (drawn over the normal figure; jeans_pocket.art body coordinates):
  "steve"    Steve-cyan pixel shirt (the hoodie recoloured + pixel texture)
  "leather"  brown pixel leather tunic (after "the fix? leather armor")
The diamond pickaxe (official render, assets/img/minecraft) sits in the viewer-right hand of any pose.
"""
import cairo
import numpy as np

from cinecode.core import fs, hexc
from episodes.first_emoji import art as F
from episodes.jeans_pocket import art as JP
from episodes.jeans_pocket.art import INK2, WHITE, _body
from episodes.minecraft_size import art as M

PAL = {"steve": [hexc("#14A5A8"), hexc("#0E8F92"), hexc("#25B9BB"), hexc("#0B7C7F")],
       "leather": [hexc("#9A5A30"), hexc("#86492A"), hexc("#A8683A"), hexc("#713C21")]}
SLEEVES = {"steve": {"JN_BLUE": hexc("#14A5A8"), "JN_BLUE_DK": hexc("#0B7C7F"), "JN_BLUE_LT": hexc("#3CC9CB")},
           "leather": {"JN_BLUE": hexc("#9A5A30"), "JN_BLUE_DK": hexc("#713C21"), "JN_BLUE_LT": hexc("#B97A4A")}}


def _shirt(outfit):
    def draw(c):
        c.save()
        _body(c)
        c.clip()
        rng = np.random.default_rng(5)
        cols = PAL[outfit]
        M._pixels(c, -120, -240, 12, 12, 20, lambda i, j: cols[int(rng.integers(0, 4))])
        if outfit == "leather":  # laced collar
            M._pixels(c, -10, -214, 1, 3, 20, lambda i, j: hexc("#4A2614"))
        c.restore()
        _body(c)
        fs(c, None, INK2, 6)
    return draw


def _pick(pose):
    hx, hy = JP.POSES[pose][1][1]
    rot = {"angry": -0.9, "slump": 1.2, "wave": -0.6}.get(pose, -0.25)

    def draw(c):
        s = M.sprite("diamond_pickaxe.png")
        k = 230 / s.get_width()
        c.save()
        c.translate(hx, hy)
        c.rotate(rot)
        c.scale(k, k)
        c.set_source_surface(s, -s.get_width() * 0.22, -s.get_height() * 0.78)
        c.get_source().set_filter(cairo.FILTER_NEAREST)
        c.paint()
        c.restore()
        F.circle(c, hx, hy, 19)  # mitten over the handle
        fs(c, WHITE, INK2, 5)
    return draw


def _draw(c, pose, look, outfit, pick):
    key = f"df_{outfit}_{pose}_{int(pick)}"
    if key not in F.COSTUMES:
        F.COSTUMES[key] = (_shirt(outfit),) + ((_pick(pose),) if pick else ())
    old = {k: getattr(JP, k) for k in SLEEVES[outfit]}
    try:
        for k, v in SLEEVES[outfit].items():
            setattr(JP, k, v)
        F.draw_jn_costume(c, pose, look, key)
    finally:
        for k, v in old.items():
            setattr(JP, k, v)


def jn_mc(pose, look, outfit="steve", pick=True):
    return F.sticker(("dfjn", pose, look.key(), outfit, pick), 640, 640,
                     lambda c: (c.translate(0, 60), _draw(c, pose, look, outfit, pick)), border=12)
