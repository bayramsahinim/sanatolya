"""Trailer footage: graded 8:9 crops decoded once into raw BGRA frame stores, sampled (with
frame blending for slow motion) by the renderer.

The source is the official MGM trailer, kept out of git (assets/footage/ is ignored):
  assets/footage/silence_of_the_lambs_trailer.mp4  (1280x720, 29.97 fps)

usage: python -m episodes.lambs_silence.footage     # build/lambs_silence/clips/*.raw + index.json
"""
import json
import os
import subprocess

import cairo
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, "assets", "footage", "silence_of_the_lambs_trailer.mp4")
DIR = os.path.join(ROOT, "build", "lambs_silence", "clips")
SRC_FPS = 30000 / 1001
CW, CH = 640, 720           # 8:9 crop from the 1280x720 source (kept at native resolution)

# name: (source start s, source end s, crop centre x as a fraction of the 1280 px width)
CLIPS = {
    "stare":   (83.78, 87.62, 0.52),   # Lecter close-up, eyes to the lens (end of the trailer)
    "stare_b": (55.00, 55.70, 0.52),   # same set-up, earlier in the trailer
    "clarice": (39.30, 40.80, 0.50),   # Clarice at the cell
    "bars":    (65.10, 66.98, 0.38),   # Lecter behind bars, watching
    "lean":    (62.66, 63.96, 0.43),   # Lecter by the wall, smiling
    "reflect": (45.82, 46.92, 0.40),   # Clarice, Lecter reflected in the glass behind her
    "corridor": (28.80, 30.46, 0.50),  # walk down the cell block
    "still":   (43.80, 45.74, 0.47),   # Lecter standing perfectly still in his cell
    "clar_lens": (67.02, 68.24, 0.42),  # Clarice, almost straight into the lens
    "smile":   (77.70, 78.44, 0.50),   # Lecter, into the lens
    "silence": (80.70, 83.78, 0.35),   # the trailer's "silence" card, then black (its real silence)
    "fun":     (64.62, 68.25, 0.40),   # Lecter: "Oh, Clarice... more fun out of life" (original sound)
    "cell":    (53.05, 54.02, 0.45),   # Lecter standing behind the bars
    "clar_down": (61.00, 62.55, 0.50),  # Clarice, eyes down
    "dark":    (68.58, 69.50, 0.40),   # Clarice in the dark
    "glass":   (38.00, 39.12, 0.40),   # the empty glass cell
}

GRADE = ("eq=contrast=1.07:saturation=0.82:gamma=0.97,"
         "colorbalance=rs=-0.03:bs=0.04:rh=0.02:bh=-0.02,"
         "noise=alls=5:allf=t")


def build():
    os.makedirs(DIR, exist_ok=True)
    index = {}
    for name, (a, b, cxf) in CLIPS.items():
        x = int(round(min(max(cxf * 1280 - CW / 2, 0), 1280 - CW)))
        path = os.path.join(DIR, name + ".raw")
        vf = f"crop={CW}:{CH}:{x}:0,{GRADE},format=bgra"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-i", SRC, "-t", f"{b - a:.3f}",
                        "-vf", vf, "-f", "rawvideo", path], check=True)
        n = os.path.getsize(path) // (CW * CH * 4)
        index[name] = {"frames": n, "src": [a, b]}
        print(f"{name:10s} {n:3d} frames")
    json.dump(index, open(os.path.join(DIR, "index.json"), "w"), indent=1)


class Clip:
    def __init__(self, name):
        self.name = name
        self.n = json.load(open(os.path.join(DIR, "index.json")))[name]["frames"]
        self.mm = np.memmap(os.path.join(DIR, name + ".raw"), dtype=np.uint8, mode="r", shape=(self.n, CH, CW, 4))
        self.dur = self.n / SRC_FPS

    def surface(self, local_t):
        """Frame at source time local_t (s), blending neighbouring frames for slow motion."""
        f = min(max(local_t * SRC_FPS, 0.0), self.n - 1.0)
        i = int(f)
        k = f - i
        if k < 0.04 or i + 1 >= self.n:
            arr = np.array(self.mm[i])
        elif k > 0.96:
            arr = np.array(self.mm[i + 1])
        else:
            arr = (self.mm[i].astype(np.float32) * (1 - k) + self.mm[i + 1].astype(np.float32) * k).astype(np.uint8)
        arr[..., 3] = 255
        return cairo.ImageSurface.create_for_data(arr, cairo.FORMAT_ARGB32, CW, CH), arr


_CACHE = {}


def clip(name):
    if name not in _CACHE:
        _CACHE[name] = Clip(name)
    return _CACHE[name]


if __name__ == "__main__":
    build()
