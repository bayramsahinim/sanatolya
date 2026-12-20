"""Kimse Bilmeyecek ep. 2, revision 2: sound (shared mix: episodes/kimse_bilmeyecek/mixkit.py).

usage: python -m episodes.kimse_bilmeyecek_2r.mix [nomux]
  -> build/kimse_bilmeyecek_2r/mix.wav, output/kimse_bilmeyecek_2r/Kimse_Bilmeyecek_Bolum_2_Final.mp4
     (and ..._Altyazisiz.mp4 when build/kimse_bilmeyecek_2r/video_nosub.mp4 exists)

Music: one mood per scene, every change a crossfade (no hard cut at the hook any more). Kevin MacLeod
(incompetech.com), CC BY 4.0. Effects: BigSoundBank (Joseph Sardin), CC0. Running water is left out on purpose
(the user disliked it in ep. 1).
"""
import os
import sys

import numpy as np

from episodes.kimse_bilmeyecek import mixkit as M
from episodes.kimse_bilmeyecek_2r import render as R

OUT_DIR = os.path.join(R.ROOT, "output", "kimse_bilmeyecek_2r")
OUT = os.path.join(OUT_DIR, "Kimse_Bilmeyecek_Bolum_2_Final.mp4")
OUT_NOSUB = os.path.join(OUT_DIR, "Kimse_Bilmeyecek_Bolum_2_Altyazisiz.mp4")
S, E = R.S, R.E


def SH(p, n=0, card=None):
    """n-th shot of a panel (with the given card, or none) -> the shot dict."""
    return [s for s in R.SHOTS if s["p"] == p and s.get("card") == card][n]


T_CORR = SH("12a")["t0"]            # the cut from the opening into the corridor
T_SHOCK = SH("22c")["t0"]           # her hand over her mouth
T_TITLE = SH("13a", card="title")
T_SELIN = SH("24d")["t0"]           # Selin at the door
T_SHUTTER = SH("24c", 3)["t0"]      # the photo (the flash frame)
T_JETTY = SH("25a")["t0"]
T_WINDOW = SH("26c")["t0"]          # Nermin at the window with the photo
T_SLAM = SH("27a")["t0"]
T_BLACK, T_END = SH("28c", card="black")["t0"], SH("13a", card="end")["t0"]

# the corridor's lines get a little of its hard, empty room (the inner voice keeps its own)
CORRIDOR = "aecho=0.8:0.55:26|51:0.12|0.07"
ROOM = {l: CORRIDOR for l in ("kovmam", "gozumun", "soylersem", "foto", "sustu")}


def score(n, cue):
    # opening: mystery and shock, crossfading into the corridor (no hard stop at 00:04)
    cue("Dark Times", 3.0, 0.0, T_CORR + 0.4, db=-3, fi=0.05, fo=1.4)
    # Nermin: psychological tension; it thins out when the mother is named and stops for the shock
    cue("Long Note Three", 3.0, T_CORR - 0.4, S("sustu") + 0.4, db=-2, fi=1.2, fo=1.4)
    # the past and the mother alive: sorrow and mystery, under the title
    cue("Wounded", 0.0, S("saklanmis") - 0.3, S("kaniyor") - 0.2, db=-3, fi=1.5, fo=1.2)
    # the kitchen: closeness; then silence, a heartbeat, the bandage
    cue("Heartbreaking", 0.0, S("kaniyor") - 0.6, E("soruyorum") + 0.2, db=-4, fi=1.2, fo=1.4)
    # Selin at the door: jealousy and threat
    cue("Dark Times", 40.0, T_SELIN - 0.15, T_JETTY + 0.6, db=-6, fi=0.4, fo=1.2)
    # the jetty: longing for the past, then cut by the window
    cue("Lost Time", 0.0, T_JETTY - 0.3, T_WINDOW, db=-3, fi=1.5, fo=0.25)
    cue("Long Note Three", 154.15, T_WINDOW - 0.02, S("ozur") + 0.6, db=-5, fi=0.01, fo=1.0)
    cue("Long Note Three", 3.0, S("nereden") - 0.3, T_SLAM - 0.1, db=-7, fi=1.0, fo=0.4)  # the question hangs
    # the final: Selin's attack, then Nermin's calm rising into the last line; silence after it
    cue("Satiate Strings", 0.0, T_SLAM - 0.05, S("biliyorum") - 0.1, db=-1, fi=0.1, fo=0.35)
    cue("Dark Times", 3.0, S("biliyorum") - 0.3, E("gec") + 0.15, db=-4, fi=0.8, fo=0.35)
    cue("Long Note Three", 3.0, S("gec") - 0.6, E("gec") + 0.15, db=-6, fi=1.2, fo=0.35)
    cue("Sad Trio", 0.0, T_END, R.DUR, db=-2, fi=0.4, fo=0.6)                            # end card


def heartbeat(fx, t0, t1, db):
    """The heartbeat recording, cut to whole beats, soft (no thud: low-passed, rounded attack)."""
    x = M.rec("0218", 0.0, 8.5, lp=900)
    fx.bed(x[: int((t1 - t0) * M.SR)], t0, db, fi=0.3, fo=0.5)


def effects(n, fx):
    # opening: a heartbeat under the line
    heartbeat(fx, 0.0, T_CORR + 0.2, -22)
    # the corridor: heels coming in the dark, crickets through the walls, the slow clock
    heels = M.rec("0166", 0.2, 3.6)
    fx.bed(heels, T_CORR - 0.2, -22, fi=0.6, fo=0.8)
    fx.ambience("1470", T_CORR, T_TITLE["t0"], -33, lp=1200)
    tick = M.rec("1372", 0.0, 0.25)
    tick = tick[int(np.argmax(np.abs(tick)) - 0.01 * M.SR):][: int(0.12 * M.SR)]
    t = T_CORR + 2.4
    while t < SH("22b")["t0"] - 0.2:
        fx.hit(tick, t, -28, fo=0.05)
        t += 1.0
    fb = SH("22b")
    fx.ambience("1019", fb["t0"], fb["t1"] + 0.3, -26, lp=6000, fi=0.3, fo=0.4)
    # the title: the yalı at night by the water
    fx.ambience("1448", T_TITLE["t0"] - 0.2, T_TITLE["t1"] + 0.4, -28, hp=80, fi=0.4, fo=0.6)
    # the bridge into the kitchen: one small glass breaking, the glass she cut her hand on
    fx.hit(M.rec("1122", 0.0, 1.3), S("kesik") - 0.25, -18, fo=0.4)
    # the kitchen at midnight: the night outside, far; the bandage; the heartbeat in the silence
    fx.ambience("1470", T_TITLE["t1"], T_JETTY - 0.3, -35, lp=1500, fi=0.6, fo=0.6)
    fx.bed(M.rec("0013", 0.0, 2.4, hp=300), SH("24b")["t0"] + 0.1, -26, fi=0.1, fo=0.4)
    heartbeat(fx, E("soruyorum") + 0.1, T_SHUTTER - 0.15, -21)
    fx.hit(M.rec("0307"), T_SHUTTER, -12, fo=0.08)
    # dawn on the jetty: small waves, a little wind, gulls far away, one ferry horn
    fx.ambience("1448", T_JETTY - 0.3, T_SLAM - 0.2, -25, hp=80, fi=0.8, fo=0.5)
    fx.ambience("0595", T_JETTY - 0.3, T_WINDOW + 0.3, -34, hp=150, fi=1.0, fo=0.4)
    fx.ambience("2573", T_JETTY - 0.3, T_WINDOW + 0.2, -33, hp=400, lp=6000, fi=1.0, fo=0.3)
    horn = M.rec("0262", 0.0, 4.0, lp=1100)
    horn = np.concatenate([horn, np.zeros(int(2.5 * M.SR))])
    horn = horn + 0.35 * np.roll(horn, int(0.23 * M.SR)) + 0.2 * np.roll(horn, int(0.51 * M.SR))
    fx.bed(horn, T_JETTY + 0.4, -29, fi=0.4, fo=1.5)
    # the dining room: the sea through the glass, cutlery, the phone on the table, the tea glasses
    fx.ambience("1448", T_SLAM - 0.1, T_BLACK, -30, hp=60, lp=900, fi=0.4, fo=0.3)
    fx.bed(M.rec("1174", 0.4, 4.0), T_SLAM + 0.6, -32, fi=0.3, fo=0.8)
    table = M.onsets("1184")
    fx.hit(table[0], T_SLAM + 0.02, -16, fo=0.1)
    bits = M.onsets("1201")
    fx.hit(bits[0], T_SLAM + 0.06, -15, fo=0.12)
    fx.hit(bits[min(2, len(bits) - 1)], T_SLAM + 0.14, -20, fo=0.12)
    fx.hit(bits[min(4, len(bits) - 1)], S("biliyorum") - 0.25, -23, fo=0.1)  # her glass back on its saucer


if __name__ == "__main__":
    M.build(R, score, effects, dips=(T_SLAM,), room=ROOM)
    if "nomux" not in sys.argv:
        M.final(R, OUT, copy=True, abr="256k")
        if os.path.exists(os.path.join(R.BUILD, "video_nosub.mp4")):
            M.final(R, OUT_NOSUB, video="video_nosub.mp4", copy=True, abr="256k")
