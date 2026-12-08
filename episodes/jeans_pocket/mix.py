"""Soundtrack for the jeans-pocket short: voice + bouncy music bed (ducked) + one SFX per visual beat.

usage: python -m episodes.jeans_pocket.mix audio    # build/jeans_pocket/mix.wav + SRT
       python -m episodes.jeans_pocket.mix final    # mux -> output/
"""
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf
from scipy import signal

from cinecode import audio as au
from cinecode import tts

from episodes.jeans_pocket.script import LINES

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUILD = os.path.join(ROOT, "build", "jeans_pocket")
OUT_DIR = os.path.join(ROOT, "output")
NAME = "Just_Needy_Tiny_Jeans_Pocket_Short"
SR = au.SR
SFX_GAIN = {"whoosh": 0.35, "pop": 0.55, "ding": 0.4, "thud": 0.6, "boing": 0.45, "bonk": 0.55, "growl": 0.35,
            "crash_wood": 0.6, "tada": 0.45, "wah": 0.5, "rewind": 0.35, "scratch": 0.4, "clank": 0.45,
            "slide_down": 0.4, "sparkle": 0.4, "poof": 0.45, "click": 0.4}


def polish_voice(x):
    a, b = os.path.join(BUILD, "voice_raw48.wav"), os.path.join(BUILD, "voice_polished.wav")
    sf.write(a, x.astype(np.float32), SR)
    chain = ("highpass=f=80,equalizer=f=250:t=q:w=1.0:g=-2,equalizer=f=3000:t=q:w=1.2:g=3,"
             "highshelf=f=7500:g=2.5,acompressor=threshold=-22dB:ratio=3:attack=5:release=120:makeup=3,"
             "alimiter=limit=0.9:attack=3:release=60:level=disabled")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a, "-af", chain, "-ar", str(SR), b], check=True)
    return sf.read(b)[0]


def build_audio():
    timing = json.load(open(os.path.join(BUILD, "timing.json")))
    n = int(timing["duration"] * SR)
    v = signal.resample_poly(tts.read_wav(os.path.join(BUILD, "voice.wav")), 2, 1)
    v = polish_voice(np.pad(v, (0, max(0, n - len(v))))[:n])
    music = au.track("quirky", timing["duration"] + 1)[:n]
    music = music / (np.abs(music).max() + 1e-9)
    fo = int(0.8 * SR)
    music[-fo:] *= np.linspace(1, 0, fo)
    env = au.envelope_follow(v, 0.02, 0.35)
    duck = 1 - 0.55 * np.clip(env / 0.2, 0, 1)
    fx = np.zeros(n)
    for name, t in json.load(open(os.path.join(BUILD, "sfx.json"))):
        if name in ("tada", "wah"):
            x = au.music_sting(name)
        else:
            x = au.get_sfx(name)
        x = x / (np.abs(x).max() + 1e-9) * SFX_GAIN.get(name, 0.4)
        au.add(fx, x, max(0.0, t - 0.02))
    mixd = v + music * 0.16 * duck + fx * 0.55
    raw = os.path.join(BUILD, "mix_raw.wav")
    sf.write(raw, mixd.astype(np.float32), SR)
    out = os.path.join(BUILD, "mix.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=9",
                    "-ar", "48000", out], check=True)
    print(out)


def srt():
    timing = json.load(open(os.path.join(BUILD, "timing.json")))["lines"]

    def ts(x):
        ms = int(round(max(0, x) * 1000))
        h, ms = divmod(ms, 3600000)
        m, ms = divmod(ms, 60000)
        s, ms = divmod(ms, 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
    os.makedirs(OUT_DIR, exist_ok=True)
    p = os.path.join(OUT_DIR, NAME + ".en.srt")
    with open(p, "w") as f:
        for i, (l, text, _) in enumerate(LINES, 1):
            f.write(f"{i}\n{ts(timing[l]['start'])} --> {ts(timing[l]['end'] + 0.1)}\n{text}\n\n")
    print(p)


def final():
    out = os.path.join(OUT_DIR, NAME + ".mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(BUILD, "video_silent.mp4"),
                    "-i", os.path.join(BUILD, "mix.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out], check=True)
    print(out)


if __name__ == "__main__":
    if sys.argv[1] == "audio":
        build_audio()
        srt()
    elif sys.argv[1] == "final":
        final()
