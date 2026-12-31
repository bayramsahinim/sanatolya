"""Sound for "How to Apply Deodorant": like our "How to Answer a Phone Call" there is NO music (its gaps measure
about -60 dBFS), only the voice and one small effect per gag, keyed to the same beats as the picture
(render.py). No whoosh, boom, thud, stone, rip or sad trombone. Loudness -14 LUFS (the reference: -14.6),
true peak under -1 dBTP.

usage: python -m episodes.how_to_deodorant.mix audio   -> build/how_to_deodorant/mix.wav
       python -m episodes.how_to_deodorant.mix final   -> output/Just_Needy_How_To_Apply_Deodorant.mp4 + .en.srt
"""
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

from cinecode import audio as au
from episodes.how_to_deodorant import render as R
from episodes.how_to_deodorant.script import LINES

SR = au.SR
BUILD = R.BUILD
OUT_DIR = os.path.join(R.ROOT, "output")
NAME = "Just_Needy_How_To_Apply_Deodorant"
TARGET = -14.0


def buzz(d=1.5, f=230, gain=1.0, fall=False):
    """A fly: buzzy saw tone with a fast wobble; fall=True flies away (pitch and level drop)."""
    t = au.t_arr(d)
    ff = f * (1 + 0.04 * np.sin(2 * np.pi * 6.5 * t)) * (np.linspace(1, 0.75, len(t)) if fall else 1)
    ph = 2 * np.pi * np.cumsum(ff) / SR
    x = sum(np.sin(k * ph) / k for k in range(1, 12))
    x = au.bp(x * (1 + 0.5 * np.sin(2 * np.pi * 21 * t)), 300, 4000)
    env = np.minimum(1, t / 0.08) * np.minimum(1, (d - t) / 0.25)
    if fall:
        env *= np.linspace(1, 0.1, len(t))
    return au.norm(x * env, 0.8) * gain


def rub(d=0.17, seed=0):
    """One soft swipe of the stick (a dry little rub)."""
    t = au.t_arr(d)
    x = au.bp(au.noise(d, 40 + seed), 1500, 6000) * np.sin(np.pi * t / d) ** 1.5
    return au.norm(x, 0.8)


def tick():
    d = 0.05
    t = au.t_arr(d)
    return au.norm(au.bp(au.noise(d, 99), 2500, 8000) * np.exp(-t * 120), 0.9)


def cues():
    """(sound, time, peak level)."""
    c = []
    c.append((buzz(1.45), 0.0, 0.16))                          # the fly on the opening frames
    c.append((au.get_sfx("hook_chime"), 0.0, 0.19))            # the soft opening "ting" (channel rule) = HOW TO
    for t0 in R.TITLE_IN[1:]:
        c.append((tick(), t0, 0.16))                           # APPLY / DEODORANT drop in: quiet ticks
    for l in ("one", "two", "three", "four", "five", "six", "seven", "eight"):
        c.append((tick(), R.S(l) - 0.06, 0.35))                # STEP badge
    c.append((au.get_sfx("pop"), R.T_INS1, 0.35))              # into the close-up
    c.append((au.get_sfx("pop"), R.CAP_OFF, 0.7))              # cap off
    for t0 in R.CLICKS:
        c.append((au.get_sfx("click"), t0, 0.55))
    c.append((au.get_sfx("slide_up"), R.STICK_OUT, 0.18))
    c.append((au.get_sfx("boing"), R.TOO_MUCH + 0.04, 0.55))   # NOT THAT MUCH
    c.append((au.get_sfx("slide_up"), R.TOO_MUCH, 0.35))
    c.append((au.get_sfx("slide_down"), R.RETRACT, 0.3))
    for t0 in (R.RETRACT + 0.05, R.RETRACT + 0.2):
        c.append((au.get_sfx("click"), t0, 0.45))
    for i, t0 in enumerate(R.SWIPES1 + R.SWIPES2):
        c.append((rub(seed=i), t0, 0.32))
    c.append((au.get_sfx("sparkle"), R.SWIPES1[-1] + 0.2, 0.3))
    c.append((au.get_sfx("beep2"), R.WRONG, 0.4))              # the wrong arm
    c.append((au.get_sfx("sparkle"), R.SWIPES2[-1] + 0.2, 0.3))
    c.append((buzz(0.9, fall=True), R.FLY_GONE, 0.14))         # the fly gives up
    c.append((au.get_sfx("click"), R.CAP_ON, 0.7))             # cap back on
    c.append((au.get_sfx("pop"), R.CAP_ON + 0.01, 0.4))
    c.append((au.sfx_ta_da(), R.CONGRATS, 0.5))
    c.append((tick(), R.TICK + 0.2, 0.5))                      # the TO DO tick
    c.append((au.get_sfx("ding"), R.ACCEPT + 0.25, 0.3))
    return c


def lufs(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    i = float(r[r.rindex("I:"):].split()[1])
    tp = float(r[r.rindex("Peak:"):].split()[1])
    return i, tp


def build_audio():
    vpath = os.path.join(BUILD, "voice_48k.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(BUILD, "voice.wav"), "-af",
                    "highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=90:makeup=2",
                    "-ar", str(SR), "-ac", "1", vpath], check=True)
    v, _ = sf.read(vpath, dtype="float32")
    n = int(R.DUR * SR) + SR // 10
    v = np.pad(v, (0, max(0, n - len(v))))[:n]
    fx = np.zeros(n)
    for x, t0, g in cues():
        x = np.asarray(x, np.float64)
        x = x / (np.abs(x).max() + 1e-9) * g
        au.add(fx, x, max(0.0, t0))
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
        for i, (l, text) in enumerate(LINES, 1):
            f.write(f"{i}\n{ts(R.S(l))} --> {ts(R.E(l) + 0.1)}\n{text}\n\n")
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
