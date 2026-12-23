"""Soundtrack of The Rescue, part 1: no voice, so the note blocks and the game's own sounds tell the story. The bed turns with every
trouble (a love song, a stumble, the chase, the rodeo, blind steps, a heartbeat, love again, panic, lift music for the frozen frame).

usage: python -m episodes.rescue.mix audio | final
"""
import functools
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

from cinecode import audio as au
from episodes.deep_freeze import mix as M
from episodes.ghast_cat import mix as G

SR, note = M.SR, G.note
M.BUILD = os.path.join(M.ROOT, "build", "rescue")
M.NAME = "Just_Needy_The_Rescue_Part_1"
M.MC_SND = os.path.join(M.ROOT, "assets", "audio", "mc_ghast")
B = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "beats.json")))
DIRS = {"E_": "mc_enderman", "M_": "mc_makeup", "R_": "mc_rescue", "S_": "mc_sleep"}
MAJ, MIN = [(0, 4, 7), (9, 12, 16), (5, 9, 12), (7, 11, 14)], [(0, 3, 7), (8, 12, 15), (5, 8, 12), (7, 11, 14)]


def seg(buf, t0, t1, bpm, ch, style, gain=1.0, root=62):
    """One feeling: style = run (driving 16ths), hop (the bouncy bed), soft (harp alone)."""
    beat, n = 60 / bpm, int((t1 - t0) * SR)
    x = np.zeros(n + 3 * SR)
    for b in range(int((t1 - t0) / (4 * beat)) + 1):
        c, s = ch[b % 4], b * 4 * beat
        for k in range(16 if style == "run" else 8):
            st = beat / (4 if style == "run" else 2)
            au.add(x, note("harp2", root + c[(0, 1, 2, 1)[k % 4]] + (12 if style == "soft" and k % 4 == 3 else 0)) * (.4 if k % 2 == 0 else .28), s + k * st)
            if style != "soft":
                au.add(x, note("hat", 0) * (.05 if k % 2 == 0 else .1), s + k * st)
        for k in range(4):
            if style == "soft":
                if k % 2 == 0:
                    au.add(x, note("bassattack", root - 24 + c[0] % 12) * .4, s + k * beat)
                continue
            au.add(x, note("bassattack", root - 24 + c[0] % 12 + (12 if k % 2 else 0)) * .6, s + k * beat)
            au.add(x, note("bd" if style == "run" or k % 2 == 0 else "snare", 0) * (.5 if k % 2 == 0 else .25), s + k * beat)
        if style == "hop":
            for k, m in enumerate(((12, None, 16, 14, None, 12, 9, None), (7, None, 12, None, 16, 14, 12, None))[b % 2]):
                if m is not None:
                    au.add(x, note("pling", root + m) * .24, s + k * beat / 2)
    x = x[:n]
    f = min(n // 3, int(.12 * SR))
    x[-f:] *= np.linspace(1, 0, f)
    au.add(buf, x * gain, t0)


def bed():
    buf, b = np.zeros(int((B["DUR"] + 3) * SR)), B
    for t0, t1, bpm, ch, st, g, root in [
            (0, b["eyes"] + .28, 116, MAJ, "hop", 1.25, 62), (b["hill"], b["run"] - .42, 100, MIN, "soft", 1.6, 62),
            (b["run"] - .42, b["hang"], 176, MIN, "run", 1.0, 62), (b["hang"] + .3, b["arrows"] + .8, 176, MIN, "run", .55, 63), (b["climb"], b["top"] + .32, 176, MAJ, "hop", .9, 65),
            (b["ring"], b["draw"] + .42, 168, MIN, "run", .8, 62), (b["pounce"] + .3, b["fly"] + .1, 188, MAJ, "run", 1.15, 64),
            (b["blind"], b["nose"], 92, MIN, "soft", 1.2, 57), (b["hands"], b["slip"] + .3, 108, MAJ, "soft", 1.9, 64),
            (b["portal"] + .45, b["swirl"], 188, MIN, "run", 1.15, 64), (b["out"], b["out"] + .5, 132, MAJ, "hop", .7, 67), (b["fall"], b["freeze"], 192, MIN, "run", 1.1, 66),
            (b["freeze"] + .12, b["click"] + .5, 120, MAJ, "soft", 1.5, 67)]:
        seg(buf, t0, t1, bpm, ch, st, g, root)
    return buf[:int(b["DUR"] * SR)]


@functools.lru_cache(None)
def get(name):
    """name[@from][:seconds]; see render._sound_plan for the prefixes."""
    n, _, d = name.partition(":")
    n, _, skip = n.partition("@")
    d = float(d) if d else None
    for p in ("pling", "harp"):
        if n.startswith(p):
            return note("harp2" if p == "harp" else p, 62 + int(n[len(p):]))
    n = f"../{DIRS[n[:2]]}/{n[2:]}" if n[:2] in DIRS else n
    x = M._mc(n + ".ogg", None if skip else d)
    if skip:                                       # from this second on, faded in and out
        x = x[int(float(skip) * SR):][:int(d * SR)].copy()
        k = int(.12 * SR)
        x[:k] *= np.linspace(0, 1, k)
        x[-k:] *= np.linspace(1, 0, k)
    return x


def audio():
    n = int(B["DUR"] * SR)
    fx, music = np.zeros(n + 6 * SR), au.lp(bed(), 9000)
    for name, t, g in json.load(open(os.path.join(M.BUILD, "sfx.json"))):
        x = get(name)
        au.add(fx, x / (np.abs(x).max() + 1e-9) * g, max(0.0, t - .012))
    fx, act = fx[:n], np.abs(music) > .01
    music *= 10 ** ((-21 - M.rms_db(music[act])) / 20)
    env = au.envelope_follow(fx, .01, .18)
    mix = music * (1 - .4 * np.clip(env / .4, 0, 1)) + fx * .8
    k = int(.3 * SR)
    mix[-k:] *= np.linspace(1, 0, k) ** 1.5
    raw, out = os.path.join(M.BUILD, "mix_raw.wav"), os.path.join(M.BUILD, "mix.wav")
    sf.write(raw, mix.astype(np.float32), SR)

    def lufs(p):
        r = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
        return float(r[r.rindex("I:"):].split()[1])
    gain = -15 - lufs(raw)
    for _ in range(4):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", f"volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.8:attack=1:release=60:level=disabled,aresample=48000", "-ar", "48000", out], check=True)
        err = -15 - lufs(out)
        if abs(err) < .2:
            break
        gain += err
    print(out, f"gain {gain:.1f} dB, {-15 - err:.1f} LUFS")


if __name__ == "__main__":
    audio() if sys.argv[1] == "audio" else M.final()
