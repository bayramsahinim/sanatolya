"""Final compositing of Taken (1080x1920, 30 fps): the picture stays clean, the only text comes after the cut to black, for less than half a second.

usage: node episodes/taken/world/render.mjs --workers=3 --worker=K      (K = 0..2, resumable)
       python -m episodes.taken.render video
"""
import json
import math
import os
import subprocess
import sys

import cairo
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUILD = os.path.join(ROOT, "build", "taken")
W, H, FPS = 1080, 1920, 30
B = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "beats.json")))
DUR = B["DUR"]


def draw_line(cx, t):
    """to be continued: small, at the bottom, like the captions of the other films"""
    k = 1 if t > B["black"] + .05 else 0
    if k <= 0:
        return
    cx.select_font_face("Jersey 10", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    cx.set_font_size(74)
    s = "to be continued"
    x = W / 2 - cx.text_extents(s).x_advance / 2
    for d, v in ((5, .2), (0, 1)):
        cx.move_to(x + d, 1556 + d)
        cx.set_source_rgba(v, v, v, k)
        cx.show_text(s)


def frame_img(t, world):
    im = Image.open(world).convert("RGB")
    if t < B["black"]:
        return im
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    draw_line(cairo.Context(s), t)
    s.flush()
    ov = Image.frombuffer("RGBa", (W, H), bytes(s.get_data()), "raw", "BGRa", 0, 1).convert("RGBA")
    im.paste(ov, (0, 0), ov)
    return im


def _render(n):
    return frame_img(n / FPS, os.path.join(BUILD, "world", f"f{n:05d}.jpg")).tobytes()


def video():
    from multiprocessing import Pool
    n = int(math.ceil(DUR * FPS))
    out = os.path.join(BUILD, "video_silent.mp4")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-maxrate", "13M",
                          "-bufsize", "26M", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-vf", "scale=out_color_matrix=bt709:out_range=tv", out], stdin=subprocess.PIPE)
    with Pool(3) as pool:
        for buf in pool.imap(_render, range(n), chunksize=4):
            p.stdin.write(buf)
    p.stdin.close()
    p.wait()
    print(out, n, "frames")


if __name__ == "__main__":
    video()
