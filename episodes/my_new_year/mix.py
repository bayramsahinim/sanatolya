"""Sound for "My New Year". No music. The TV host's countdown sounds like a TV (band-limited, a bit of room), a
TV crowd after "Happy New Year!". Inside after midnight the party outside is muffled through the wall; outside it
is open: the neighbours laughing, a cheer, firework crackle and soft mid "pok"s (no boom, no whoosh, no thud).
Back inside: the muffled party, a weak little blower, fade out.

usage: python -m episodes.my_new_year.mix audio   -> build/my_new_year/mix.wav
       python -m episodes.my_new_year.mix final   -> output/Just_Needy_My_New_Year.mp4 + .en.srt
"""
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

from cinecode import audio as au
from episodes.how_to_deodorant.mix import lufs
from episodes.new_year.mix import crackle, blower
from episodes.my_new_year import render as R

SR = au.SR
BUILD = R.BUILD
OUT_DIR = os.path.join(R.ROOT, "output")
NAME = "Just_Needy_My_New_Year"
TARGET = -14.0


def load(name, af):
    out = os.path.join(BUILD, name.replace(".wav", "_48k.wav"))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(BUILD, name), "-af", af, "-ar", str(SR),
                    "-ac", "1", out], check=True)
    x, _ = sf.read(out, dtype="float32")
    n = int(R.DUR * SR)
    return np.pad(x, (0, max(0, n - len(x))))[:n].astype(np.float64)


def pok(seed):
    """A firework far off: a short mid-frequency pop, nothing under 300 Hz."""
    d = 0.18
    t = au.t_arr(d)
    x = au.bp(au.noise(d, 700 + seed), 350, 2200) * np.exp(-t * 28)
    return au.norm(x, 0.9)


def weak_blower():
    """The sad little blow: a short, soft reed buzz that runs out of air."""
    x = blower(0.5)
    t = au.t_arr(0.5)
    x = x * np.exp(-t * 3.5) * np.linspace(1, 0.2, len(t))
    return au.norm(au.lp(x, 2200), 0.9)


def build_audio():
    n = int(R.DUR * SR)
    tv = load("voice_tv.wav", "highpass=f=260,lowpass=f=5200,acompressor=threshold=-22dB:ratio=4:attack=4:"
                              "release=80:makeup=3,aecho=0.8:0.6:24:0.18")
    out = load("voice_out.wav", "highpass=f=90,acompressor=threshold=-20dB:ratio=3:attack=5:release=90:makeup=2")
    fx = np.zeros(n)

    def add(x, t0, g):
        x = np.asarray(x, np.float64)
        au.add(fx, x / (np.abs(x).max() + 1e-9) * g, max(0.0, t0))

    add(au.get_sfx("hook_chime"), 0.0, 0.19)
    # TV crowd after "Happy New Year!" (through the TV), up to the outside cut
    ch = au.bp(np.asarray(au.sfx_cheer(3.0), np.float64), 300, 4500)
    add(ch[: int((R.T_IN2 - R.FLIP) * SR)] * np.minimum(1, np.arange(int((R.T_IN2 - R.FLIP) * SR)) / (0.15 * SR)),
        R.FLIP + 0.15, 0.10)
    # clock card
    add(au.get_sfx("pop"), R.T_CARD, 0.30)
    add(au.get_sfx("pop"), R.FLIP, 0.45)
    add(au.get_sfx("sparkle"), R.FLIP + 0.02, 0.30)
    # fireworks: muffled inside, open outside
    for t0, *_ in R.WIN_BURSTS:
        add(au.lp(pok(int(t0 * 10)), 900), t0, 0.10)
    for t0, *_ in R.SKY_BURSTS:
        if R.T_OUT <= t0 < R.T_IN3:
            add(pok(int(t0 * 10)), t0, 0.22)
            add(crackle(0.7, int(t0 * 13)), t0 + 0.12, 0.13)
    # the party outside: open outside, through the wall inside
    party = np.zeros(n)
    c4 = np.asarray(au.sfx_cheer(4.0), np.float64)
    seg = np.tile(c4, int(np.ceil(n / len(c4))))[:n]
    party += seg / (np.abs(seg).max() + 1e-9)
    tt = np.arange(n) / SR
    open_ = ((tt >= R.T_OUT) & (tt < R.T_IN3)).astype(float)
    muff = (((tt >= R.T_IN2) & (tt < R.T_OUT)) | (tt >= R.T_IN3)).astype(float)
    sm = int(0.04 * SR)
    k = np.ones(sm) / sm
    open_, muff = np.convolve(open_, k, "same"), np.convolve(muff, k, "same")
    fx += au.bp(party, 300, 5000) * open_ * 0.10 + au.lp(party, 700) * muff * 0.07
    # sparkler hiss outside
    hiss = au.bp(au.noise(R.T_IN3 - R.T_OUT, 77), 4000, 9000) * 0.012
    au.add(fx, hiss, R.T_OUT)
    # the sad blower
    add(weak_blower(), R.GAG + 0.6, 0.30)
    mixd = tv / (np.abs(tv).max() + 1e-9) * 0.62 + out / (np.abs(out).max() + 1e-9) * 0.55 + fx * 0.6
    # fade out with the picture
    f0, f1 = int(R.FADE[0] * SR), n
    mixd[f0:f1] *= np.linspace(1, 0, f1 - f0) ** 1.5
    raw = os.path.join(BUILD, "mix_raw.wav")
    path = os.path.join(BUILD, "mix.wav")
    sf.write(raw, mixd.astype(np.float32), SR)
    gain = TARGET - lufs(raw)[0]
    for _ in range(4):
        af = (f"volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.84:attack=1:release=60:level=disabled,"
              "aresample=48000")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", af, "-ar", "48000", path], check=True)
        i, tp = lufs(path)
        if abs(TARGET - i) < 0.2:
            break
        gain += TARGET - i
    print(path, f"{i:.1f} LUFS, true peak {tp:.1f} dBTP")


def srt():
    def ts(x):
        ms = int(round(max(0, x) * 1000))
        h, ms = divmod(ms, 3600000)
        m, ms = divmod(ms, 60000)
        s, ms = divmod(ms, 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
    p = os.path.join(OUT_DIR, NAME + ".en.srt")
    with open(p, "w") as f:
        for i, l in enumerate(("three", "two", "one", "hny", "laugh1", "woo"), 1):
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
