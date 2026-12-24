"""Final compositing of The Last Torch (1080x1920, 30 fps): the picture stays clean, the only text in it is the subscribe button at the end.

usage: node episodes/last_torch/world/render.mjs --workers=3 --worker=K      (K = 0..2, resumable)
       python -m episodes.last_torch.render video
"""
import functools
import json
import math
import os
import subprocess
import sys

import cairo
from PIL import Image

from cinecode.core import back_out, prog

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUILD = os.path.join(ROOT, "build", "last_torch")
W, H, FPS = 1080, 1920, 30
B = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "beats.json")))
DUR = B["DUR"]
SUB_ON, SUB_CLICK, SUB_OFF, SUB_Y = B["dawn"] + 2.45, B["click"], DUR + 1, 1500


@functools.lru_cache(None)
def button(px=8, bw=76, bh=20):
    """The game's own menu button (bevelled pixels, hard text shadow), in subscribe red."""
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, bw * px, bh * px)
    c = cairo.Context(surf)

    def rect(x, y, w_, h_, col):
        c.set_source_rgb(*col)
        c.rectangle(x * px, y * px, w_ * px, h_ * px)
        c.fill()
    c.set_antialias(cairo.ANTIALIAS_NONE)
    rect(0, 0, bw, bh, (0.03, 0.02, 0.02))
    for y in range(1, bh - 1):
        for x in range(1, bw - 1):
            v = 1 + 0.07 * (((x * 7919 + y * 104729 + x * y * 31) % 17) / 8 - 1)
            rect(x, y, 1, 1, (0.74 * v, 0.13 * v, 0.12 * v))
    rect(1, 1, bw - 2, 1, (1.0, 0.45, 0.42))
    rect(1, 1, 1, bh - 3, (1.0, 0.45, 0.42))
    rect(1, bh - 3, bw - 2, 2, (0.40, 0.05, 0.05))
    c.set_antialias(cairo.ANTIALIAS_DEFAULT)
    c.select_font_face("Jersey 10", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(136)
    tw = c.text_extents("Subscribe").x_advance
    for d, col in ((px, (0.22, 0.03, 0.03)), (0, (1, 1, 1))):
        c.move_to(bw * px / 2 - tw / 2 + d, bh * px / 2 + 36 + d)
        c.set_source_rgb(*col)
        c.show_text("Subscribe")
    return surf


def draw_subscribe(cx, t):
    t0 = SUB_ON - 0.03
    if t < t0 or t >= SUB_OFF:
        return
    press = 1 - 0.12 * math.sin(math.pi * prog(t, SUB_CLICK - 0.08, SUB_CLICK + 0.14))
    k = back_out(prog(t, t0, t0 + 0.24), 2.0) * (1 + 0.025 * math.sin(t * 8)) * press
    if k > 0.01:
        cx.save()
        cx.translate(W / 2, SUB_Y)
        cx.scale(k, k)
        b = button()
        cx.set_source_surface(b, -b.get_width() / 2, -b.get_height() / 2)
        cx.paint()
        cx.restore()



def frame_img(t, world):
    im = Image.open(world).convert("RGB")
    if t < SUB_ON - .04:
        return im
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    draw_subscribe(cairo.Context(s), t)
    s.flush()
    ov = Image.frombuffer("RGBa", (W, H), bytes(s.get_data()), "raw", "BGRa", 0, 1).convert("RGBA")
    k = 1 - prog(t, DUR - .3, DUR - .03)                       # leaves with the picture
    ov.putalpha(ov.getchannel("A").point(lambda v: int(v * k)))
    im.paste(ov, (0, 0), ov)
    return im


def _render(n):
    return frame_img(n / FPS, os.path.join(BUILD, "world", f"f{n:05d}.jpg")).tobytes()


def video():
    from multiprocessing import Pool
    n = int(math.ceil(DUR * FPS))
    out = os.path.join(BUILD, "video_silent.mp4")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-maxrate", "14M",
                          "-bufsize", "28M", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-vf", "scale=out_color_matrix=bt709:out_range=tv", out], stdin=subprocess.PIPE)
    with Pool(3) as pool:
        for buf in pool.imap(_render, range(n), chunksize=4):
            p.stdin.write(buf)
    p.stdin.close()
    p.wait()
    print(out, n, "frames")


if __name__ == "__main__":
    video()
