"""Kimse Bilmeyecek ep. 3: sound (shared mix: episodes/kimse_bilmeyecek/mixkit.py).

usage: python -m episodes.kimse_bilmeyecek_3.mix [nomux]
  -> build/kimse_bilmeyecek_3/mix.wav, output/kimse_bilmeyecek_3/Kimse_Bilmeyecek_Bolum_3_Final.mp4
     (and ..._Altyazisiz.mp4 when build/kimse_bilmeyecek_3/video_nosub.mp4 exists)

Music: one mood per scene, every change a crossfade. Kevin MacLeod (incompetech.com), CC BY 4.0. Effects:
BigSoundBank (Joseph Sardin), CC0; the phone tones are synthesized (soft sine, telephone band). No thuds, no
whooshes, no running water (the user's standing rules).
"""
import os
import sys

import numpy as np

from episodes.kimse_bilmeyecek import mixkit as M
from episodes.kimse_bilmeyecek_3 import render as R

OUT_DIR = os.path.join(R.ROOT, "output", "kimse_bilmeyecek_3")
OUT = os.path.join(OUT_DIR, "Kimse_Bilmeyecek_Bolum_3_Final.mp4")
OUT_NOSUB = os.path.join(OUT_DIR, "Kimse_Bilmeyecek_Bolum_3_Altyazisiz.mp4")
S, E = R.S, R.E


def SH(p, card=None):
    return [s for s in R.SHOTS if s["p"] == p and s.get("card") == card][0]


T_STUDY = SH("P06")["t0"]
T_DOOR_N = SH("P09")["t0"]        # Nermin behind the study door
T_KITCHEN = SH("P11")["t0"]
T_CEMETERY = SH("P14")["t0"]
T_ROOM = SH("P17")["t0"]
T_DOOR = SH("P21")["t0"]          # the door opens: Kenan, Nermin behind him
T_BLACK, T_END = SH("P22", card="black")["t0"], SH("13a", card="end")["t0"]

# the man on the phone is heard through the phone
ROOM = {"uyuyor": "highpass=f=380,lowpass=f=3300,equalizer=f=1500:t=q:w=1:g=3"}


def tone(f, on, off, n, sr=M.SR):
    """n soft sine beeps (telephone band, rounded edges)."""
    t = np.arange(int(on * sr)) / sr
    b = np.sin(2 * np.pi * f * t) * np.minimum(1, np.minimum(t / 0.015, (on - t) / 0.015))
    return np.concatenate([np.concatenate([b, np.zeros(int(off * sr))]) for _ in range(n)])


def score(n, cue):
    # hook and the call: mystery; it drops out when the stranger answers, comes back under her shock
    cue("Dark Times", 3.0, 0.0, S("uyuyor") + 0.1, db=-4, fi=0.05, fo=0.5)
    cue("Long Note Three", 3.0, E("uyuyor") + 0.6, T_STUDY + 0.6, db=-4, fi=1.0, fo=1.2)
    # the study: the old wound; Nermin at the door turns it into tension, into the kitchen
    cue("Lost Time", 0.0, T_STUDY - 0.3, T_DOOR_N + 0.3, db=-5, fi=1.2, fo=0.6)
    cue("Long Note Three", 154.15, T_DOOR_N - 0.05, E("anladim") + 0.4, db=-3, fi=0.4, fo=1.4)
    # the cemetery: grief turning into "she is alive"
    cue("Wounded", 0.0, T_CEMETERY - 0.3, T_ROOM + 0.3, db=-3, fi=1.2, fo=1.2)
    # Kaan's room: closeness and guilt; the door cuts it, the question hangs in near silence
    cue("Heartbreaking", 0.0, T_ROOM - 0.4, T_DOOR + 0.05, db=-4, fi=1.2, fo=0.25)
    cue("Long Note Three", 3.0, T_DOOR, E("nazli") + 0.2, db=-8, fi=0.3, fo=0.4)
    cue("Sad Trio", 0.0, T_END, R.DUR, db=-2, fi=0.4, fo=0.6)                       # end card


def effects(n, fx):
    # hook: the call ringing out (Turkish ringback 450 Hz), a soft heartbeat under it
    ring = tone(450, 1.0, 3.0, 2)
    fx.bed(ring, 0.25, -26, fi=0.02, fo=0.05)
    hb = M.rec("0218", 0.0, 8.5, lp=900)
    fx.bed(hb[: int(E("dinle") * M.SR)], 0.0, -24, fi=0.3, fo=0.6)
    # the attic: night insects far away; the line goes dead (busy tone) after the stranger's question
    fx.ambience("1470", 0.0, T_STUDY + 0.4, -36, lp=1200, fi=0.8, fo=0.6)
    fx.bed(tone(450, 0.25, 0.25, 4), E("uyuyor") + 0.35, -27, fi=0.01, fo=0.02)
    # the study: the clock, the drawer key, the night through the walls
    tick = M.rec("1372", 0.0, 0.25)
    tick = tick[int(np.argmax(np.abs(tick)) - 0.01 * M.SR):][: int(0.12 * M.SR)]
    t = T_STUDY + 0.3
    while t < T_KITCHEN - 0.4:
        fx.hit(tick, t, -30, fo=0.05)
        t += 1.0
    fx.hit(M.onsets("0357")[0], T_STUDY + 0.35, -24, fo=0.15)                       # the small brass key
    fx.ambience("1470", T_STUDY, T_KITCHEN, -38, lp=1000, fi=0.6, fo=0.6)
    hb2 = M.rec("0218", 0.0, 8.5, lp=900)
    fx.bed(hb2[: int((T_KITCHEN - T_DOOR_N) * M.SR)], T_DOOR_N, -25, fi=0.3, fo=0.5)  # Nermin's fear
    # the kitchen, morning: the sea through the window
    fx.ambience("1448", T_KITCHEN - 0.3, T_CEMETERY + 0.3, -32, hp=60, lp=900, fi=0.6, fo=0.6)
    # the cemetery: wind in the cypresses, gulls far off
    fx.ambience("0595", T_CEMETERY - 0.3, T_ROOM + 0.2, -27, hp=120, fi=1.0, fo=0.8)
    fx.ambience("2573", T_CEMETERY, T_ROOM, -37, hp=400, lp=6000, fi=1.2, fo=0.6)
    # Kaan's room: the night sea far below, the tea glass on the tray, cloth as he comes close
    fx.ambience("1448", T_ROOM - 0.3, T_BLACK, -36, hp=60, lp=800, fi=0.6, fo=0.3)
    bits = M.onsets("1201")
    fx.hit(bits[0], T_ROOM + 0.25, -26, fo=0.1)
    fx.bed(M.rec("0013", 0.0, 1.6, hp=300), S("yanlis") - 0.6, -30, fi=0.1, fo=0.4)
    fx.hit(bits[min(3, len(bits) - 1)], T_DOOR + 0.05, -22, fo=0.12)                 # the glass trembles


if __name__ == "__main__":
    M.build(R, score, effects, dips=(T_DOOR,), room=ROOM)
    if "nomux" not in sys.argv:
        os.makedirs(OUT_DIR, exist_ok=True)
        M.final(R, OUT, copy=True, abr="256k")
        if os.path.exists(os.path.join(R.BUILD, "video_nosub.mp4")):
            M.final(R, OUT_NOSUB, video="video_nosub.mp4", copy=True, abr="256k")
