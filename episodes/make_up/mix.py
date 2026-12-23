"""Soundtrack for the How to Make Up Short: the voice chain of the Minecraft Shorts, only the game's own sounds, and a note
block bed that turns with the narrator's feelings (confidence, dead silence, panic, hope, triumph, love, silence, chase, loneliness).

usage: python -m episodes.make_up.mix audio | final
"""
import functools
import json
import os
import sys

import numpy as np

from cinecode import audio as au
from episodes.deep_freeze import mix as M
from episodes.make_up.script import LINES
from episodes.ghast_cat import mix as G

SR = M.SR
M.BUILD = os.path.join(M.ROOT, "build", "make_up")
M.NAME = "Just_Needy_How_To_Make_Up_Short"
M.LINES = LINES
M.HOOK_NEXT = "s1"
note = G.note
TM = json.load(open(os.path.join(M.BUILD, "timing.json")))
W = lambda l, word, n=0: M._wt(TM, l, word, n)
L = TM["lines"]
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


def bed(dur, **_):
    buf = np.zeros(int((dur + 2) * SR))
    PAN, RUN, OUT = W("s2", "Panic") - .06, W("s6", "RUN") - .06, W("end", "Its") - .1
    for a, b, bpm, ch, st, g in [
            (.95, L["s1"]["end"] + .1, 132, MAJ, "hop", 1), (L["s2"]["start"], PAN - .1, 132, MAJ, "hop", .9), (PAN, L["s3"]["start"] - .08, 184, MIN, "run", 1.5),
            (L["s3"]["start"], L["s3"]["end"] + .4, 96, MAJ, "soft", 1.3), (W("s4", "Step"), L["s4"]["end"] + .3, 148, MAJ, "hop", 1.15), (L["aww"]["start"], L["aww"]["end"] + .15, 112, MAJ, "soft", 1.5),
            (L["s5"]["start"], L["s5"]["end"] + .2, 92, MIN, "soft", 1.3), (L["oops"]["start"], L["oops"]["end"] + .3, 112, MAJ, "soft", 1.2),
            (RUN, L["con"]["start"] - .12, 184, MIN, "run", 1.7), (L["con"]["start"], L["con"]["end"] + .3, 88, MIN, "soft", 1.3), (L["end"]["start"], OUT, 120, MAJ, "hop", .8)]:
        seg(buf, a, b, bpm, ch, st, g)
    return buf[:int(dur * SR)]


@functools.lru_cache(None)
def get(name):
    """name[@from][:seconds]; M_x = assets/audio/mc_makeup, plingN / harpN = note N semitones up."""
    n, _, d = name.partition(":")
    n, _, skip = n.partition("@")
    d = float(d) if d else None
    if n.startswith("pling"):
        return note("pling", 62 + int(n[5:]))
    if n.startswith("harp"):
        return note("harp2", 62 + int(n[4:]))
    x = M._mc(("../mc_makeup/" + n[2:] if n.startswith("M_") else n) + ".ogg", None if skip else d)
    if skip:                                       # from this second on, faded in
        x = x[int(float(skip) * SR):][:int(d * SR)].copy()
        x[:int(.4 * SR)] *= np.linspace(0, 1, int(.4 * SR))
    return x


def voice_dynamics(timing):
    """Lifts only: the title, the panic, the diamond, the run. Never below the normal level."""
    P, D, R = W("s2", "Panic"), W("s4", "DIAMOND"), W("s6", "RUN")
    out = [(0, 1), (L["s1"]["start"], 0), (P - .06, 0), (P, 4), (L["s2"]["end"] + .1, 4), (L["s3"]["start"], .5), (D - .06, .5), (D, 3), (L["s4"]["end"] + .1, 3), (L["aww"]["start"], 1), (L["oops"]["start"], 1),
           (R - .06, 1), (R, 5), (L["s6"]["end"] + .1, 5), (L["con"]["start"], 1), (timing["duration"] + 1, 1)]
    return out


M.MC_SND = os.path.join(M.ROOT, "assets", "audio", "mc_ghast")
M.FX_BUS = 1.0
M.voice_dynamics, M.music_dynamics, M.chiptune, M.get = voice_dynamics, lambda t: [(0, 0), (t["duration"] + 1, 0)], bed, get


def plan():
    """The builder reads [name, time] and a gain table by name, so give every event its own key."""
    p = os.path.join(M.BUILD, "sfx.json")
    ev = [e for e in json.load(open(p)) if len(e) == 3]
    if ev:
        json.dump(ev, open(os.path.join(M.BUILD, "sfx_plan.json"), "w"), indent=0)
    ev = json.load(open(os.path.join(M.BUILD, "sfx_plan.json")))
    keyed = []
    for k, (n, t, g) in enumerate(ev):
        M.SFX_GAIN[f"{k}|{n}"] = g
        keyed.append([f"{k}|{n}", t])
    json.dump(keyed, open(p, "w"), indent=0)
    M.get = lambda key: get(key.split("|", 1)[1])


if __name__ == "__main__":
    if sys.argv[1] == "audio":
        plan()
        M.build_audio()
        M.srt()
    elif sys.argv[1] == "final":
        M.final()
