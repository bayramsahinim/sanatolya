"""Soundtrack for the Enderman Short: the voice chain of the Minecraft Shorts, only the game's own sounds, and a note
block bed that turns with the narrator's feelings (panic, wonder, bounce, rage, silence, joy, guilt, love).

usage: python -m episodes.enderman_hi.mix audio | final
"""
import functools
import json
import os
import sys

import numpy as np

from cinecode import audio as au
from episodes.deep_freeze import mix as M
from episodes.enderman_hi.script import LINES
from episodes.ghast_cat import mix as G

SR = M.SR
M.BUILD = os.path.join(M.ROOT, "build", "enderman_hi")
M.NAME = "Just_Needy_Enderman_Says_Hi_Short"
M.LINES = LINES
M.HOOK_NEXT = "tip"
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
    SP, HY = W("nah", "SPECULATION", 1), W("hiya", "HIYA")
    for a, b, bpm, ch, st, g in [
            (0.9, W("hook", "Hes", 2) - .02, 168, MIN, "run", 1), (L["tip"]["start"], L["tip"]["end"] + .1, 132, MAJ, "hop", .9),
            (L["nah"]["start"], W("nah", "nah") - .12, 140, MAJ, "hop", 1), (SP, L["nah"]["end"] + .15, 176, MIN, "run", 1.5),
            (HY, L["hiya"]["end"] + .2, 160, MAJ, "hop", 1.5), (L["guilt"]["start"], L["guilt"]["end"] + .25, 84, MIN, "soft", 1.35),
            (L["end"]["start"], W("end", "So") - .05, 96, MAJ, "soft", 1.35), (W("end", "So"), W("end", "oh") - .1, 132, MAJ, "hop", .9)]:
        seg(buf, a, b, bpm, ch, st, g)
    return buf[:int(dur * SR)]


@functools.lru_cache(None)
def get(name):
    """name[@from][:seconds]; E_x / R_x = Enderman file / reversed, T_n = teleport, plingN / harpN = note N semitones up."""
    n, _, d = name.partition(":")
    n, _, skip = n.partition("@")
    d = float(d) if d else None
    if n.startswith("pling"):
        return note("pling", 62 + int(n[5:]))
    if n.startswith("harp"):
        return note("harp2", 62 + int(n[4:]))
    pre = {"E_": "../mc_enderman/Enderman_", "R_": "../mc_enderman/Enderman_", "T_": "../mc_enderman/Teleport"}.get(n[:2])
    x = M._mc((pre + n[2:] if pre else n) + ".ogg", None if skip else d)
    if skip:                                       # from this second on, faded in
        x = x[int(float(skip) * SR):][:int(d * SR)].copy()
        x[:int(.4 * SR)] *= np.linspace(0, 1, int(.4 * SR))
    if n[:2] == "R_":
        x = x[::-1].copy()
    if d and n == "E_stare":
        f = int(.3 * SR)
        x[-f:] *= np.linspace(1, 0, f)
    return x


def voice_dynamics(timing):
    """Lifts only: the scream, HI, the rage, HIYA, the last cry. Never below the normal level."""
    SP, HY, FL, HI = W("nah", "SPECULATION", 1), W("hiya", "HIYA"), W("guilt", "He"), W("hook", "HI")
    return [(0, 2), (W("hook", "right") - .1, 2), (W("hook", "right"), 0), (HI - .06, 0), (HI, 2), (L["hook"]["end"], 2), (L["tip"]["start"], 0),
            (SP - .08, 0), (SP, 5), (L["nah"]["end"] + .1, 4), (L["nah"]["end"] + .2, 0), (L["test"]["start"], 1), (HY - .06, 1), (HY, 4),
            (L["hiya"]["end"] + .1, 3), (L["guilt"]["start"], 1), (FL - .05, 1), (FL, 2.5), (L["guilt"]["end"] + .1, 2.5), (L["end"]["start"], 1), (timing["duration"] + 1, 1)]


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
