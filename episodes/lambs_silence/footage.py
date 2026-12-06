"""Trailer footage: each shot decoded once into raw BGRA frame stores that the renderer samples.

Picture quality: the trailer is a 1280x720 web encode at ~480 kbit/s, so nothing is upscaled. Every
shot is used full-width (16:9 in a vertical frame, slightly downscaled), cleaned up (light temporal
denoise for the compression noise, Lanczos scaling, mild sharpening) and motion-interpolated to 60 fps
so slow motion plays real in-between frames instead of blended double images. A blurred, darkened
9:16 copy of the same shot fills the vertical frame behind it.

The source is the official MGM trailer, kept out of git (assets/footage/ is ignored):
  assets/footage/silence_of_the_lambs_trailer.mp4  (1280x720, 29.97 fps, letterboxed to 1280x692)

usage: python -m episodes.lambs_silence.footage     # build/lambs_silence/clips/*.raw + index.json
"""
import json
import os
import subprocess
from concurrent.futures import ThreadPoolExecutor

import cairo
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, "assets", "footage", "silence_of_the_lambs_trailer.mp4")
DIR = os.path.join(ROOT, "build", "lambs_silence", "clips")
STORE_FPS = 60                  # interpolated: one stored frame per output frame = half speed
CW, CH = 1152, 622              # picture store: 1280x692 active area -> 0.9x (room for a gentle push-in)
BW, BH = 216, 384               # background store (blurred 9:16)

# name: (source start s, source end s, centre x of the subject as a fraction of the width; frames the blurred background)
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

CLEAN = "crop=1280:692:0:14,hqdn3d=1.5:1.5:6:6"
GRADE = "eq=contrast=1.05:saturation=0.9,colorbalance=bs=0.03:bh=-0.02"
INTERP = f"minterpolate=fps={STORE_FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1"


def _extract(name):
    a, b, cxf = CLIPS[name]
    bx = int(round(min(max(cxf * 1280 - 389 / 2, 0), 1280 - 389)))
    common = ["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-i", SRC, "-t", f"{b - a:.3f}"]
    main = os.path.join(DIR, name + ".raw")
    subprocess.run(common + ["-vf", f"{CLEAN},{INTERP},{GRADE},scale={CW}:{CH}:flags=lanczos,unsharp=5:5:0.45,format=bgra",
                             "-f", "rawvideo", main], check=True)
    bg = os.path.join(DIR, name + "_bg.raw")
    subprocess.run(common + ["-vf", f"crop=389:692:{bx}:14,fps={STORE_FPS},scale={BW}:{BH},boxblur=12:2,"
                             "eq=brightness=-0.12:saturation=0.8,format=bgra", "-f", "rawvideo", bg], check=True)
    n = os.path.getsize(main) // (CW * CH * 4)
    nb = os.path.getsize(bg) // (BW * BH * 4)
    print(f"{name:10s} {n:3d} frames", flush=True)
    return name, {"frames": min(n, nb), "src": [a, b]}


def build():
    os.makedirs(DIR, exist_ok=True)
    with ThreadPoolExecutor(4) as ex:
        index = dict(ex.map(_extract, CLIPS))
    json.dump(index, open(os.path.join(DIR, "index.json"), "w"), indent=1)


def _surf(arr, w, h):
    arr = np.array(arr)
    arr[..., 3] = 255
    return cairo.ImageSurface.create_for_data(arr, cairo.FORMAT_ARGB32, w, h), arr


class Clip:
    def __init__(self, name):
        self.name = name
        self.n = json.load(open(os.path.join(DIR, "index.json")))[name]["frames"]
        self.mm = np.memmap(os.path.join(DIR, name + ".raw"), dtype=np.uint8, mode="r", shape=(self.n, CH, CW, 4))
        self.bg = np.memmap(os.path.join(DIR, name + "_bg.raw"), dtype=np.uint8, mode="r", shape=(self.n, BH, BW, 4))
        self.dur = self.n / STORE_FPS

    def surfaces(self, local_t):
        """(picture, background) surfaces at source time local_t (s), nearest interpolated frame."""
        i = int(round(min(max(local_t * STORE_FPS, 0.0), self.n - 1.0)))
        return _surf(self.mm[i], CW, CH), _surf(self.bg[i], BW, BH)


_CACHE = {}


def clip(name):
    if name not in _CACHE:
        _CACHE[name] = Clip(name)
    return _CACHE[name]


if __name__ == "__main__":
    build()
