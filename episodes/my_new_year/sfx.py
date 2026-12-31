"""Real recorded sound for the New Year videos (owner, 31 Dec 2026: "gerçek ses efektleri kullan"; no synthetic
noise beds ever again: no static, hiss, fake crowd or fake crackle).

Recordings: BigSoundBank (bigsoundbank.com) by Joseph Sardin, CC0 1.0 (see assets/audio/sfx_newyear/README.md).
The fireworks on screen go off on the onsets of the real recording, so picture and sound burst together.
"""
import json
import os
import subprocess

import numpy as np
import soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DIR = os.path.join(ROOT, "assets", "audio", "sfx_newyear")
CACHE = os.path.join(ROOT, "build", "sfx_newyear")
SR = 48000


def load(num):
    os.makedirs(CACHE, exist_ok=True)
    out = os.path.join(CACHE, f"{num}.wav")
    if not os.path.exists(out):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(DIR, f"{num}.mp3"), "-ac", "1", "-ar",
                        str(SR), out], check=True)
    return sf.read(out, dtype="float64")[0]


def segment(num, start, dur):
    x = load(num)
    return x[int(start * SR): int((start + dur) * SR)].copy()


def onsets(num, start, dur, jump=8.0, floor=-38.0, gap=0.18):
    """Times (s, from `start`) where the level jumps: the bangs of the fireworks recording."""
    cache = os.path.join(CACHE, f"onsets_{num}_{start}_{dur}.json")
    if os.path.exists(cache):
        return json.load(open(cache))
    x = segment(num, start, dur)
    hop = int(0.02 * SR)
    n = len(x) // hop
    db = 20 * np.log10(np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-9)
    base = np.array([db[max(0, i - 8): i].mean() if i else db[0] for i in range(n)])
    out, last = [], -9
    for i in range(1, n):
        if db[i] - base[i] > jump and db[i] > floor and i * 0.02 - last > gap:
            out.append(round(i * 0.02, 2))
            last = i * 0.02
    json.dump(out, open(cache, "w"))
    return out
