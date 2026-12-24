"""Final compositing of One Last Throw (1080x1920, 30 fps): the picture stays clean, no text, no black at the end.

usage: node episodes/one_last_throw/world/render.mjs --workers=3 --worker=K      (K = 0..2, resumable)
       python -m episodes.one_last_throw.render video
"""
import json
import math
import os
import subprocess
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUILD = os.path.join(ROOT, "build", "one_last_throw")
W, H, FPS = 1080, 1920, 30
B = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "beats.json")))
DUR = B["DUR"]


def frame_img(t, world):
    return Image.open(world).convert("RGB")


def _render(n):
    return frame_img(n / FPS, os.path.join(BUILD, "world", f"f{n:05d}.jpg")).tobytes()


def video():
    from multiprocessing import Pool
    n = int(math.ceil(DUR * FPS))
    out = os.path.join(BUILD, "video_silent.mp4")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-maxrate", "9700k",
                          "-bufsize", "19400k", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-vf", "scale=out_color_matrix=bt709:out_range=tv", out], stdin=subprocess.PIPE)
    with Pool(3) as pool:
        for buf in pool.imap(_render, range(n), chunksize=4):
            p.stdin.write(buf)
    p.stdin.close()
    p.wait()
    print(out, n, "frames")


if __name__ == "__main__":
    video()
