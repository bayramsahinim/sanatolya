"""Cover (Danno style, like the Owen v2 cover): one huge red title, the winking kid with glasses, two lightning bolts,
on the grid paper. 4 things only; key parts in y 420-1500 (safe under YouTube's crops, checked with covsim).

usage: python -m episodes.glasses_powers.cover   -> output/Just_Needy_Glasses_Superpowers_Short_cover.jpg
"""
import os

import cairo
from PIL import Image

from episodes.jeans_pocket import art as A
from episodes.earth_share.cover import _glow, W, H
from episodes.glasses_powers import render as R


def main():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    R.draw_bg(c, 0.0)
    R.draw_color(c, 0.5, R.COLOR_SEGS[0])  # the hook's electric blue
    _glow(c, 540, 1050, 600, (1.0, 0.9, 0.4), 0.35)
    A.place(c, R.KID("wink", "point", glow=True), 520, 1300, 1.2, 0.0)  # the glowing glasses, as in the hook
    A.place(c, R.BOLT, 150, 1120, 0.8, -0.2)
    A.place(c, R.BOLT, 968, 1240, 0.72, 0.2)
    A.place(c, R.T("3 SECRET|POWERS!", 190, "#E8262B", "#3A0606", -0.04), 540, 665, 1.0, 0.0)
    out = os.path.join(R.ROOT, "output", "Just_Needy_Glasses_Superpowers_Short_cover.jpg")
    Image.frombuffer("RGBA", (W, H), bytes(s.get_data()), "raw", "BGRA", 0, 1).convert("RGB").save(out, quality=92)
    print(out)


if __name__ == "__main__":
    main()
