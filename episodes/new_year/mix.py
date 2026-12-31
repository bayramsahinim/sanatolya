"""Sound for "Me on New Year's Eve": no music (like our How-to videos), the voice and a few soft effects: the
opening "ting", quiet typing, a soft pop when the hat lands, the party blower, sparkles, far-away firework crackle
and a small distant cheer at midnight, then a hard cut to silence at 00:00:01 (the joke). No boom, whoosh, thud.

usage: python -m episodes.new_year.mix audio   -> build/new_year/mix.wav
       python -m episodes.new_year.mix final   -> output/Just_Needy_New_Years_Eve.mp4 + .en.srt
"""
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

from cinecode import audio as au
from episodes.how_to_deodorant.mix import lufs
from episodes.new_year import render as R

SR = au.SR
BUILD = R.BUILD
OUT_DIR = os.path.join(R.ROOT, "output")
NAME = "Just_Needy_New_Years_Eve"
TARGET = -14.0


def key(seed):
    """One soft key press: a short low click, no hiss."""
    d = 0.04
    t = au.t_arr(d)
    x = au.bp(au.noise(d, 300 + seed), 900, 3200) * np.exp(-t * 160)
    return au.norm(x, 0.9)


def typing(t0, t1, seed=0):
    rnd = np.random.default_rng(seed)
    out = []
    t = t0
    while t < t1:
        out.append((key(int(rnd.integers(0, 50))), t, float(rnd.uniform(0.05, 0.09))))
        t += float(rnd.uniform(0.07, 0.15))
    return out


def blower(d=0.62):
    """Party blower: a nasal reed buzz that rises a little as the paper unrolls, then flutters out."""
    t = au.t_arr(d)
    f = 420 * (1 + 0.18 * np.minimum(1, t / 0.15)) * (1 + 0.012 * np.sin(2 * np.pi * 9 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(k * ph) / k ** 0.8 for k in range(1, 14))
    x = au.bp(x, 500, 3800) * (1 + 0.25 * np.sin(2 * np.pi * 31 * t))
    env = np.minimum(1, t / 0.025) * np.clip((d - t) / 0.12, 0, 1)
    return au.norm(x * env, 0.9)


def crackle(d=0.7, seed=0):
    """Far-away firework crackle: sparse soft pops, high-passed, no low end (no boom)."""
    rnd = np.random.default_rng(seed)
    n = int(d * SR)
    x = np.zeros(n)
    for _ in range(int(d * 45)):
        i = int(rnd.uniform(0, n - 400))
        x[i:i + 400] += au.noise(400 / SR, int(rnd.integers(0, 999))) * np.exp(-np.arange(400) / 60) * rnd.uniform(0.3, 1)
    x = au.hp(x, 1800)
    return au.norm(x * np.exp(-np.linspace(0, 2.5, n)), 0.9)


def cues():
    c = [(au.get_sfx("hook_chime"), 0.0, 0.19)]          # the opening "ting" = the title
    c += typing(0.0, 0.18, 1)
    c.append((au.get_sfx("pop"), R.HAT_ON - 0.03, 0.30))   # hat lands on the head
    c.append((blower(), R.BLOW[0], 0.62))                  # 00:00:00
    c.append((au.get_sfx("sparkle"), R.M + 0.02, 0.30))
    for t0, *_ in R.BURSTS:
        c.append((crackle(0.8, int(t0 * 10)), t0 + 0.05, 0.16))
    c += typing(R.TYPE_AGAIN + 0.05, R.DUR - 0.1, 2)
    return c


def build_audio():
    vpath = os.path.join(BUILD, "voice_48k.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(BUILD, "voice.wav"), "-af",
                    "highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=90:makeup=2",
                    "-ar", str(SR), "-ac", "1", vpath], check=True)
    v, _ = sf.read(vpath, dtype="float32")
    n = int(R.DUR * SR)
    v = np.pad(v, (0, max(0, n - len(v))))[:n]
    fx = np.zeros(n)
    for x, t0, g in cues():
        x = np.asarray(x, np.float64)
        x = x / (np.abs(x).max() + 1e-9) * g
        au.add(fx, x, max(0.0, t0))
    # a small distant cheer under midnight, cut dead at 00:00:01
    ch = au.sfx_cheer(3.0)
    ch = au.lp(np.asarray(ch, np.float64), 2500)
    i0, i1 = int(R.M * SR), int(R.S1 * SR)
    seg = ch[: i1 - i0] / (np.abs(ch).max() + 1e-9) * 0.13
    seg *= np.minimum(1, np.arange(len(seg)) / (0.1 * SR))
    fx[i0:i0 + len(seg)] += seg
    fx[i1:i1 + int(0.25 * SR)] *= 0  # 00:00:01: everything stops at once
    mixd = v / (np.abs(v).max() + 1e-9) * 0.8 + fx * 0.6
    raw = os.path.join(BUILD, "mix_raw.wav")
    out = os.path.join(BUILD, "mix.wav")
    sf.write(raw, mixd.astype(np.float32), SR)
    gain = TARGET - lufs(raw)[0]
    for _ in range(4):
        af = (f"volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.84:attack=1:release=60:level=disabled,"
              "aresample=48000")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", af, "-ar", "48000", out], check=True)
        i, tp = lufs(out)
        if abs(TARGET - i) < 0.2:
            break
        gain += TARGET - i
    print(out, f"{i:.1f} LUFS, true peak {tp:.1f} dBTP")


def srt():
    def ts(x):
        ms = int(round(max(0, x) * 1000))
        h, ms = divmod(ms, 3600000)
        m, ms = divmod(ms, 60000)
        s, ms = divmod(ms, 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
    p = os.path.join(OUT_DIR, NAME + ".en.srt")
    with open(p, "w") as f:
        for i, l in enumerate(("three", "two", "one", "hny", "ok"), 1):
            v = R.L[l]
            f.write(f"{i}\n{ts(v['start'])} --> {ts(v['end'] + 0.1)}\n{v['text']}\n\n")
    print(p)


def final():
    out = os.path.join(OUT_DIR, NAME + ".mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(BUILD, "video.mp4"),
                    "-i", os.path.join(BUILD, "mix.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out], check=True)
    srt()
    print(out)


if __name__ == "__main__":
    {"audio": build_audio, "final": final}[sys.argv[1]]()
