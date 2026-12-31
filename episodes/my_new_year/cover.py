"""Instagram Reels cover for "My New Year" (1080x1920).

Reels show the cover 9:16, the profile grid crops it to the centre 3:4 (1080x1440, y 240-1680): the title, the wall
clock at 00:00, the fireworks in the window and worn-out Just Needy on his phone all stay inside that box, so it
fits whole in both places. Same room, clock, sofa and pose as the video.

usage: python -m episodes.my_new_year.cover   -> output/Just_Needy_My_New_Year_cover.jpg (+ _cover_grid_preview.jpg)
"""
import os

import cairo
import numpy as np
from PIL import Image

from episodes.how_to_deodorant import art as A
from episodes.how_to_deodorant.render import text_shadowed, vignette
from episodes.my_new_year import render as R

W, H = 1080, 1920
SAFE = (0, 240, 1080, 1680)
OUT = os.path.join(R.ROOT, "output", "Just_Needy_My_New_Year_cover.jpg")
PREVIEW = os.path.join(R.ROOT, "output", "Just_Needy_My_New_Year_cover_grid_preview.jpg")
T = R.FLIP + 2.0   # after midnight, the clock steady on 00:00


def draw():
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(s)
    z, cx, cy = 1.12, -53.0, 1075.0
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
    # the blurred wall mirrored past the room's left edge, so the frame can leave room left of his head
    # (skips the image's darker outermost columns, which would show as a seam)
    c.save()
    c.rectangle(A.WX0 - 400, A.WY0, 403, A.WY1 - A.WY0)
    c.clip()
    c.translate(A.WX0 + 3, A.WY0)
    c.scale(-1 / A.ROOM_SCALE, 1 / A.ROOM_SCALE)
    c.set_source_surface(R.room_surface(), -3 * A.ROOM_SCALE * 2, 0)
    c.paint()
    c.restore()
    # fireworks going off in the window
    c.save()
    c.rectangle(-40, 740, 290, 360)
    c.clip()
    for x, y, rr, age, col in ((40, 830, 95, 0.45, 0), (190, 800, 80, 0.30, 2), (120, 950, 60, 0.6, 1),
                               (225, 1010, 45, 0.2, 3)):
        R.burst(c, x, y, rr, age, R.FIRE_COLS[col])
    c.restore()
    R.wall_clock(c, T)
    R.sofa(c)
    R.pillow(c)
    R.lying_needy(c, 0.3, (1.0, -0.1), "tired")
    R.tv(c, 0.3)
    c.restore()
    c.set_source_surface(vignette(), 0, 0)
    c.paint()
    text_shadowed(c, "MY NEW YEAR", W / 2, 420, 128, A.YELLOW, outline=8, shadow=12)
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
