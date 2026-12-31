"""Sound for "My New Year". No music, and NO synthetic noise of any kind (owner, 31 Dec 2026: no TV-static hiss in
transitions, ever; real sound effects only). The TV host's countdown comes out of the TV across the room (tinny speaker + room). The fireworks are a real
recording (BigSoundBank 0831, CC0) and the on-screen bursts follow its bangs: heard through the window inside,
open outside (sub rumble filtered off), through the wall again back inside. The weak party blower is a real party
horn (BigSoundBank 1553, CC0). The neighbours' laughs are voices. Fade out with the picture.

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
from episodes.my_new_year import render as R
from episodes.my_new_year import sfx as SFX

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


def build_audio():
    n = int(R.DUR * SR)
    # the host comes out of the TV across the room: a small tinny speaker (no lows, no highs, a honky mid
    # bump), squashed like broadcast audio, then the room around it (a few short reflections)
    tv = load("voice_tv.wav", "highpass=f=380,highpass=f=380,lowpass=f=3400,lowpass=f=3400,"
                              "equalizer=f=1700:t=o:w=1.2:g=5,equalizer=f=700:t=o:w=1:g=-3,"
                              "acompressor=threshold=-24dB:ratio=6:attack=3:release=60:makeup=4,"
                              "aecho=0.85:0.75:17|33|52|80:0.30|0.20|0.12|0.07")
    out = load("voice_out.wav", "highpass=f=90,acompressor=threshold=-20dB:ratio=3:attack=5:release=90:makeup=2")
    fx = np.zeros(n)

    def add(x, t0, g):
        x = np.asarray(x, np.float64)
        au.add(fx, x / (np.abs(x).max() + 1e-9) * g, max(0.0, t0))

    add(au.get_sfx("hook_chime"), 0.0, 0.19)
    # the wall clock's alarm at 00:00: short pure-tone beeps on its blinks (a tone, no noise)
    bt = np.arange(int(0.075 * SR)) / SR
    beep = np.sin(2 * np.pi * 2600 * bt) * np.minimum(1, bt / 0.004) * np.minimum(1, (0.075 - bt) / 0.01)
    for k in range(4):
        add(beep, R.FLIP + k * 0.3, 0.12)
    # the real fireworks: A from midnight (through the window), B from the outside cut
    tt = np.arange(n) / SR
    fw = np.zeros(n)
    a = SFX.segment("0831", R.FW_A[0], R.FW_A[1] + 0.3)
    b = SFX.segment("0831", R.FW_B[0], R.FW_B[1])
    i0 = int(R.FLIP * SR)
    fw[i0:i0 + len(a)] += a[: n - i0] * np.minimum(1, np.arange(min(len(a), n - i0)) / (0.03 * SR))
    j0 = int(R.T_OUT * SR)
    m = min(len(b), n - j0)
    fw_b = np.zeros(n)
    fw_b[j0:j0 + m] = b[:m]
    k = int(0.03 * SR)
    win = np.ones(k) / k
    open_ = np.convolve(((tt >= R.T_OUT) & (tt < R.T_IN3)).astype(float), win, "same")
    inside_a = np.convolve((tt < R.T_OUT).astype(float), win, "same")
    fw = fw * inside_a + fw_b
    peak = np.abs(SFX.load("0831")).max()
    fw /= peak
    fw_open = au.hp(fw, 90) * open_
    fw_in = au.lp(au.hp(fw, 90), 2000) * (1 - open_)
    fx += fw_open * 0.55 + fw_in * 1.3
    # the sad blower: the short, weak real party horn
    add(SFX.load("1553"), R.GAG + 0.6, 0.32)
    mixd = tv / (np.abs(tv).max() + 1e-9) * 0.55 + out / (np.abs(out).max() + 1e-9) * 0.55 + fx * 0.6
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
