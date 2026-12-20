"""Kimse Bilmeyecek ep. 2 sound (shared mix: episodes/kimse_bilmeyecek/mixkit.py).

usage: python -m episodes.kimse_bilmeyecek_2.mix [nomux]
  -> build/kimse_bilmeyecek_2/mix.wav and output/Kimse_Bilmeyecek_2_Bolum.mp4
"""
import os
import sys

import numpy as np

from episodes.kimse_bilmeyecek import mixkit as M
from episodes.kimse_bilmeyecek_2 import render as R

OUT = os.path.join(R.ROOT, "output", "Kimse_Bilmeyecek_2_Bolum.mp4")
S, E = R.S, R.E


def SH(p, n=0, card=None):
    """n-th shot of a panel (or a card) -> the shot dict."""
    return [s for s in R.SHOTS if (s["p"] == p and not card and not s.get("card")) or
            (card and s.get("card") == card)][n]


T_CORR = SH("21a")["t0"]            # the cut from the hook into the corridor
T_WINDOW = SH("26c")["t0"]          # Nermin at the window with the photo: the music stops
T_SLAM = SH("27a", 1)["t0"]       # (the first 27a is the cold open)
T_BLACK, T_END = SH("28c", card="black")["t0"], SH("13a", card="end")["t0"]


def score(n, cue):
    """One cue per story beat, all Kevin MacLeod (the same pieces as ep. 1, so the series sounds like itself)."""
    cue("Satiate Strings", 0.0, 0.0, E("acilis2") + 0.15, db=-1, fi=0.05, hard_end=True)  # cold open: Selin's attack
    cue("Dark Times", 3.0, S("hook") - 0.1, T_CORR, db=-1, fi=0.05, hard_end=True)       # hook
    cue("Long Note Three", 154.15, T_CORR - 0.02, S("kovmam") + 0.6, db=-3, fi=0.01, fo=0.8)  # the cut into the corridor
    cue("Long Note Three", 3.0, S("kovmam") - 0.2, S("sustu"), db=-2, fi=1.0, fo=0.8)    # the threat in the corridor
    cue("Wounded", 0.0, S("sustu") - 0.2, S("kaniyor") - 0.3, db=-2, fi=0.8, fo=1.0)    # she is alive, hiding; the title
    cue("Heartbreaking", 0.0, S("kaniyor") - 0.5, S("demek") - 0.1, db=-4, fi=1.2, hard_end=True)  # the bandage
    cue("Dark Times", 40.0, S("demek") - 0.15, S("iskele") + 0.2, db=-6, fi=0.1, fo=0.8)  # Selin's photo
    cue("Immersed", 60.0, S("iskele") - 0.3, S("yaptirdim") + 0.5, db=-5, fi=1.2, fo=1.0)  # dawn on the jetty
    cue("Lost Time", 0.0, S("yaptirdim") - 0.2, T_WINDOW + 0.05, db=-2, fi=1.0, hard_end=True)  # the bracelet's story
    cue("Long Note Three", 154.15, T_WINDOW - 0.02, S("konu"), db=-4, fi=0.01, fo=1.0)   # she sees the window: words die
    cue("Wounded", 20.0, S("pencere") - 0.2, T_SLAM - 0.2, db=-3, fi=0.8, fo=0.4)        # she could not tell him
    cue("Satiate Strings", 0.0, T_SLAM - 0.05, S("kovmayiz") - 0.05, db=0, fi=0.1, hard_end=True)  # Selin's attack
    cue("Dark Times", 3.0, S("yaklassin") - 0.3, T_BLACK + 0.05, db=-3, fi=1.0, fo=0.2)  # the smile
    cue("Long Note Three", 154.15, T_BLACK - 0.02, T_END + 0.4, db=4, fi=0.01, fo=0.6)    # the hit on the black
    cue("Sad Trio", 0.0, T_END, R.DUR, db=1, fi=0.3, fo=0.8)                            # end card


def effects(n, fx):
    """Every scene has its own air, all quiet (ep. 1 lesson: ambience under the voice, never over it)."""
    # cold open: the dining room's sea through the glass and one light tea-glass rattle (nothing hard at second 0)
    fx.ambience("1448", 0.0, E("acilis2") + 0.2, -29, hp=60, lp=900, fi=0.05, fo=0.15)
    fx.hit(M.onsets("1201")[0], 0.25, -22, fo=0.12)
    # the corridor at night: crickets through the walls and the slow clock, as at the end of ep. 1
    t0, t1 = S("kovmam") - 0.3, SH("13a", card="title")["t0"]
    fx.ambience("1470", t0, t1, -32, lp=1200)
    tick = M.rec("1372", 0.0, 0.25)
    tick = tick[int(np.argmax(np.abs(tick)) - 0.01 * M.SR):][: int(0.12 * M.SR)]
    t = t0 + 0.4
    while t < SH("22d")["t0"] - 0.2:
        fx.hit(tick, t, -26, fo=0.05)
        t += 1.0
    # 22 years ago: the same rain as ep. 1, low, only this shot
    fb = SH("22b")
    fx.ambience("1019", fb["t0"], fb["t1"] + 0.3, -25, lp=6000, fi=0.3, fo=0.4)
    # the title: the yalı at night by the water
    ti = SH("13a", card="title")
    fx.ambience("1448", ti["t0"] - 0.2, ti["t1"] + 0.4, -27, hp=80, fi=0.4, fo=0.6)
    fx.ambience("1470", ti["t0"] - 0.2, ti["t1"] + 0.4, -27, fi=0.4, fo=0.6)
    # the kitchen at midnight: only the night outside, far (no running water: the user disliked it in ep. 1)
    fx.ambience("1470", ti["t1"], S("iskele") - 0.3, -33, lp=1500, fi=0.6, fo=0.6)
    # dawn on the jetty: small waves close, one far ferry horn with its echo over the water
    t0, t1 = SH("25a")["t0"], T_WINDOW + 0.3
    fx.ambience("1448", t0 - 0.2, t1, -25, hp=80, fi=0.8, fo=0.4)
    horn = M.rec("0262", 0.0, 4.0, lp=1100)
    horn = np.concatenate([horn, np.zeros(int(2.5 * M.SR))])
    horn = horn + 0.35 * np.roll(horn, int(0.23 * M.SR)) + 0.2 * np.roll(horn, int(0.51 * M.SR))
    fx.bed(horn, t0 + 0.6, -28, fi=0.4, fo=1.5)
    # Nermin at the window: the music stops; only the water stays, a little closer
    fx.ambience("1448", T_WINDOW, T_SLAM - 0.2, -27, hp=80, fi=0.2, fo=0.5)
    # the dining room: the sea through the windows; the phone hits the table and the tea glasses rattle
    fx.ambience("1448", T_SLAM - 0.1, T_BLACK, -28, hp=60, lp=900, fi=0.4, fo=0.3)
    bits = M.onsets("1201")
    fx.hit(bits[0], T_SLAM + 0.05, -14, fo=0.12)
    fx.hit(bits[min(2, len(bits) - 1)], T_SLAM + 0.13, -19, fo=0.12)
    # a tea glass set down on its saucer when Nermin answers
    fx.hit(bits[min(4, len(bits) - 1)], S("kovmayiz") - 0.25, -22, fo=0.1)


if __name__ == "__main__":
    M.build(R, score, effects, dips=(T_SLAM,))
    if "nomux" not in sys.argv:
        M.final(R, OUT)
