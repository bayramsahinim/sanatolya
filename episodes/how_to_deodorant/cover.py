"""Instagram Reels cover for "How to Apply Deodorant" (1080x1920).

Reels show the cover 9:16, the profile grid crops it to the centre 3:4 (1080x1440, y 240-1680): the title, Just
Needy's face and the deodorant gag all stay inside that box (with a margin), so it fits whole in both places.
Same look as the video: the warm blurred room, the title in white + yellow, Just Needy shocked at the stick that
came out way too far, stink lines, the fly.

usage: python -m episodes.how_to_deodorant.cover   -> output/Just_Needy_How_To_Apply_Deodorant_cover.jpg (+ _grid_preview)
"""
import math
import os

import cairo
import numpy as np
from PIL import Image

from episodes.how_to_deodorant import art as A
from episodes.how_to_deodorant import render as R

W, H = 1080, 1920
SAFE = (0, 240, 1080, 1680)
OUT = os.path.join(R.ROOT, "output", "Just_Needy_How_To_Apply_Deodorant_cover.jpg")
PREVIEW = os.path.join(R.ROOT, "output", "Just_Needy_How_To_Apply_Deodorant_cover_grid_preview.jpg")


def draw():
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(s)
    FX, FY = A.FEET
    P = A.body_points(FX, FY)
    top = P["top"]
    z = 1.2
    cx, cy = FX + 70, top - 113
    c.save()
    c.translate(W / 2, H / 2)
    c.scale(z, z)
    c.translate(-cx, -cy)
    c.save()
    c.translate(A.WX0, A.WY0)
    c.scale(1 / A.ROOM_SCALE, 1 / A.ROOM_SCALE)
    c.set_source_surface(R.room_surface(), 0, 0)
    c.paint()
    c.restore()

    def deo(c, x, y, s):
        A.deodorant(c, x, y - 10, 0.85 * s, stick=0.42, rot=0.12)

    A.needy(c, FX, FY, kind="shock", look=(0.5, -0.4), hand_r=(FX + 215, top + 40), prop_r=deo,
            hand_l=(FX - 205, top + 175))
    A.stink(c, FX - 122, top + 135, 1.15, 0.35, 1.0, seed=1, side=-1, drift=80)
    A.fly(c, FX - 235, top - 120, 2.0, 0.37)
    c.restore()
    # light vignette (as in the video)
    c.set_source_surface(R.vignette(), 0, 0)
    c.paint()
    # title
    for txt, size, col, y in (("HOW TO", 96, (1, 1, 1), 370), ("APPLY", 200, A.YELLOW, 555),
                              ("DEODORANT", 138, A.YELLOW, 700)):
        R.text_shadowed(c, txt, W / 2, y, size, col, outline=8, shadow=12)
    # "TOO MUCH!" tag pointing at the stick (inside the safe box, clear of the title and the face)
    c.save()
    c.translate(870, 1360)
    c.rotate(-0.12)
    A.font(c, 50)
    label = "TOO MUCH!"
    ext = c.text_extents(label)
    w, h = ext.x_advance + 44, 82
    A.rrect(c, -w / 2, -h / 2, w, h, 20)
    A.fill_stroke(c, (0.92, 0.18, 0.18), 6)
    c.move_to(-ext.x_advance / 2, 18)
    A.rgb(c, (1, 1, 1))
    c.show_text(label)
    c.restore()
    s.flush()
    arr = np.ndarray((H, W, 4), np.uint8, s.get_data(), strides=(s.get_stride(), 4, 1))[:, :, [2, 1, 0]]
    return Image.fromarray(arr.copy())


def main():
    im = draw()
    im.save(OUT, quality=95)
    x0, y0, x1, y1 = SAFE
    im.crop((x0, y0, x1, y1)).save(PREVIEW, quality=90)
    print(OUT)
    print(PREVIEW)


if __name__ == "__main__":
    main()
