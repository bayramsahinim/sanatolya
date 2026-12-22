"""Soundtrack for the Ghast Short: the approved Minecraft Shorts voice chain (episodes/deep_freeze/mix.py) with
only the game's own sounds (assets/audio/mc_ghast, Minecraft Wiki) and a bouncy bed of our own played on real
note block samples. No explosion boom / thud / whoosh / paper rip / sad trombone (channel owner).

usage: python -m episodes.ghast_cat.mix audio | final
"""
import functools
import json
import os
import sys

import numpy as np

from cinecode import audio as au
from episodes.deep_freeze import mix as M
from episodes.ghast_cat.script import LINES

SR = M.SR
M.BUILD = os.path.join(M.ROOT, "build", "ghast_cat")
M.NAME = "Just_Needy_Ghast_Sleepy_Cat_Short"
M.LINES = LINES
M.MC_SND = os.path.join(M.ROOT, "assets", "audio", "mc_ghast")
M.FX_BUS = 1.0          # levels are set per event in render._sound_plan


@functools.lru_cache(None)
def note(inst, midi):
    """A note block sample at a pitch, by speed like the game does it (F#4 / F#2 at speed 1)."""
    base = 42 if inst == "bassattack" else 66
    x = M._mc(f"Note_block_{inst}.ogg")
    x = x / (np.abs(x).max() + 1e-9)
    x = x if inst in ("bd", "hat", "snare") else M._pitch(x, 2 ** ((midi - base) / 12))
    f = min(len(x), int(.02 * SR))
    x[-f:] *= np.linspace(1, 0, f)
    return x


def noteblock_bed(dur, bpm=140, root=62):
    """Our own tune: harp arpeggio, a hopping bass, a pling lead that changes every two bars, note block drums."""
    beat, buf = 60 / bpm, np.zeros(int((dur + 2) * SR))
    prog = [(0, 4, 7), (9, 12, 16), (5, 9, 12), (7, 11, 14)]
    leads = [(12, None, 16, 14, None, 12, 9, None), (7, None, 12, None, 16, 14, 12, None),
             (12, 14, 16, None, 19, None, 16, None), (14, None, 11, None, 14, 16, None, None)]
    for b in range(int(dur / (4 * beat)) + 1):
        ch, t0 = prog[b % 4], b * 4 * beat
        for k in range(8):
            au.add(buf, note("harp2", root + ch[(0, 1, 2, 1)[k % 4]]) * (.34 if k % 2 else .44), t0 + k * beat / 2)
            au.add(buf, note("hat", 0) * (.10 if k % 2 else .05), t0 + k * beat / 2)
            m = leads[b % 4][k]
            if m is not None and b % 8 > 1:
                au.add(buf, note("pling", root + m) * .26, t0 + k * beat / 2)
        for k, (o, g) in enumerate(((0, .7), (12, .4), (7, .55), (12, .4))):
            au.add(buf, note("bassattack", root - 24 + ch[0] % 12 + (o if o != 7 else 7)) * g, t0 + k * beat)
        for k in range(4):
            au.add(buf, note("bd" if k % 2 == 0 else "snare", 0) * (.5 if k % 2 == 0 else .22), t0 + k * beat)
    return buf[:int(dur * SR)]


def get(name):
    """name[:seconds]; plingN = note block N semitones over the root; bed = Nether air + lava."""
    n, _, d = name.partition(":")
    d = float(d) if d else None
    if n.startswith("pling"):
        return note("pling", 62 + 12 + int(n[5:]) - (12 if int(n[5:]) > 7 else 0))
    if n == "bed":
        a, b = M._mc("Nether_wastes_ambience.ogg", d + 1), M._mc("Lava.ogg")
        x = np.resize(b, len(a)) / np.abs(b).max() * .16 + a / np.abs(a).max() * .3
        f = int(.35 * SR)
        x = x[:int(d * SR)]
        x[:f] *= np.linspace(0, 1, f)
        x[-f:] *= np.linspace(1, 0, f)
        return x
    if n == "portal":             # the loud middle of the 9.5 s portal trip
        x = M._mc("Portal_teleportation.ogg")
        c = np.cumsum(np.abs(x))
        a = int(np.argmax(c[int(d * SR):] - c[:-int(d * SR)]))
        x, f = x[a:a + int(d * SR)].copy(), int(.3 * SR)
        x[:f] *= np.linspace(0, 1, f)
        x[-f:] *= np.linspace(1, 0, f)
        return x
    return M._mc(n + ".ogg", d)


def voice_dynamics(timing):
    """The pained OW, a lift on CAT, the MINUTES scream. Never below the normal level."""
    w = lambda l, word, n=0: M._wt(timing, l, word, n)
    L = timing["lines"]
    mins = w("rant", "MINUTES")
    return [(0, 3), (w("hook", "The") - 0.05, 3), (w("hook", "The") + 0.05, 0), (w("hook", "CAT") - 0.06, 0),
            (w("hook", "CAT"), 2), (L["hook"]["end"], 0), (L["rant"]["start"] - 0.1, 0), (L["rant"]["start"], 2),
            (mins - 0.08, 2), (mins, 7), (L["rant"]["end"] + 0.1, 7), (L["rant"]["end"] + 0.2, 0),
            (timing["duration"] + 1, 0)]


def music_dynamics(timing):
    """Silent under the OW, a gap for the CAT reveal, out for the "Listen." test so only the real cry is heard, a
    stop before the scream, a bigger return on the ballad."""
    w = lambda l, word, n=0: M._wt(timing, l, word, n)
    L = timing["lines"]
    m, mins, cat, bal = -60, w("rant", "MINUTES"), w("hook", "CAT"), w("proof", "Ballad")
    return [(0, m), (0.5, m), (0.7, 0), (cat - 0.3, 0), (cat - 0.22, m), (cat + 0.3, m), (cat + 0.42, 1),
            (L["mic"]["end"] - 0.45, 0), (L["mic"]["end"] - 0.1, m), (L["rant"]["start"] - 0.05, m),
            (L["rant"]["start"], 1), (mins - 0.3, 1), (mins - 0.22, m), (mins - 0.02, m), (mins, 3),
            (L["rant"]["end"] + 0.3, 3), (L["refuse"]["start"], 0), (bal - 0.12, 0), (bal, 4),
            (L["proof"]["end"] + 0.1, 4), (L["end"]["start"], 0), (timing["duration"] + 1, 0)]


M.voice_dynamics, M.music_dynamics, M.chiptune, M.get = voice_dynamics, music_dynamics, noteblock_bed, get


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
