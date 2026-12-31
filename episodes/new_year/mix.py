"""Sound for "Me on New Year's Eve": no music, the voice and real recordings only (owner, 31 Dec 2026: no
synthetic noise, no static hiss, ever): real keyboard typing, a real party horn, real fireworks heard from far
off (the on-screen bursts follow its bangs) and a far-away crowd, then a hard cut to silence at 00:00:01 (the
joke). Tones only for the opening "ting", the hat's soft pop and the sparkle. Recordings: BigSoundBank, CC0.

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
from episodes.my_new_year import sfx as SFX
from episodes.new_year import render as R

SR = au.SR
BUILD = R.BUILD
OUT_DIR = os.path.join(R.ROOT, "output")
NAME = "Just_Needy_New_Years_Eve"
TARGET = -14.0
TYPING = ("1734", 4.7)   # BigSoundBank quick keyboard, a busy stretch


def typing(t0, t1, off=0.0):
    x = SFX.segment(TYPING[0], TYPING[1] + off, t1 - t0)
    f = int(0.02 * SR)
    x[:f] *= np.linspace(0, 1, f)
    x[-f:] *= np.linspace(1, 0, f)
    return x


def cues():
    c = [(au.get_sfx("hook_chime"), 0.0, 0.19)]          # the opening "ting" = the title
    c.append((typing(0.0, 0.18), 0.0, 0.10))
    c.append((au.get_sfx("pop"), R.HAT_ON - 0.03, 0.30))   # hat lands on the head
    horn = SFX.load("1554")
    on = int(np.argmax(np.abs(horn) > 0.05 * np.abs(horn).max()))
    horn = horn[on: on + int((R.BLOW[1] - R.BLOW[0] + 0.12) * SR)].copy()   # as long as the paper is out
    horn[-int(0.1 * SR):] *= np.linspace(1, 0, int(0.1 * SR))
    c.append((horn, R.BLOW[0], 0.55))                      # 00:00:00: real party horn
    c.append((au.get_sfx("sparkle"), R.M + 0.02, 0.30))
    c.append((typing(R.TYPE_AGAIN + 0.05, R.DUR - 0.1, 3.0), R.TYPE_AGAIN + 0.05, 0.10))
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
    # far-away real fireworks and a far crowd under midnight, cut dead at 00:00:01
    i0, i1 = int(R.M * SR), int(R.S1 * SR)
    fw = SFX.segment("0831", R.FW_SEG[0], (i1 - i0) / SR)
    fw = au.lp(au.hp(fw, 90), 3000) / (np.abs(SFX.load("0831")).max() + 1e-9) * 0.9
    crowd = SFX.segment("0812", 0.5, (i1 - i0) / SR)
    crowd = au.lp(au.hp(crowd, 200), 1800) / (np.abs(crowd).max() + 1e-9) * 0.08
    seg = fw + crowd
    seg *= np.minimum(1, np.arange(len(seg)) / (0.03 * SR))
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
