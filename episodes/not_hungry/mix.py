"""Sound of Dad's Not Hungry: effects only. The user lays "Fix You" (from 0:41 of the song) over it in the YouTube app; cues in MUSIC.md.
Only the game's own sounds and a few real CC0 breaths. Sparse: something is heard where something happens, nothing else.

usage: python -m episodes.not_hungry.mix sfx | final [silent video] [output]
"""
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

from episodes.taken.mix import SR, get

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
BUILD, NAME = os.path.join(ROOT, "build", "not_hungry"), "Just_Needy_Dads_Not_Hungry_NO_MUSIC"
B, FX = json.load(open(os.path.join(HERE, "beats.json"))), .50


def plan():
    """(sound, time, gain, pan -1..1)"""
    ev, b = [], B

    def add(t, *e):
        ev.extend((n, b[t] + d, g, p) for d, n, g, p in e)
    # 2 three empty bellies
    add("hungry", (.18, "G_Cloth_dig2^1.1", .18, -.2), (.55, "G_Cloth_dig3^1.3", .16, .2), (1.0, "C_girl_gasp_deep:.4^1.15", .16, 0))
    # 1 the arm
    add("give", (.05, "G_Cloth_dig1", .30, 0), (.34, "G_Cloth_dig3^.9", .28, .1), (.66, "C_man_strain1:.3", .32, 0), (.94, "G_Pop^.8", .66, .1), (1.02, "C_man_exhale:.6^.95", .30, 0))
    add("cook", (.02, "W_Furnace_fire_crackle1:3.1", .30, 0), (.34, "W_Equip_iron2^.9", .30, 0), (.62, "C_man_shaky:.6^1.05", .22, 0), (.88, "G_Cloth_dig2^.8", .22, 0), (1.82, "G_Pop^.9", .50, 0), (2.10, "C_man_sniff", .22, 0),
        (2.52, "G_Wood_hit1^1.3", .30, 0), (2.56, "G_Pop^1.2", .40, -.3), (2.62, "G_Pop^1.35", .40, .3))
    # a crunch as the teeth close, then quiet chewing
    for i, (c, bs) in enumerate(((0, (.36, 1.02)), (1.6, (.34, .86)), (2.85, (.36, .98)))):
        for k, d in enumerate(bs):
            add("eat", (c + d, f"W_Eat{1 + (i + k) % 3}^{(.95, 1.05, 1.18)[i]}", .56, 0), (c + d + .27, f"W_Eat{1 + (i + k + 1) % 3}^{(1.1, 1.2, 1.32)[i]}", .20, 0))
    for i, d in enumerate((.16, .50, .84)):
        add("plates", (d, f"G_Wood_hit1^{(1.25, 1.35, 1.45)[i]}", .38, (-.4, .4, -.1)[i]))
    add("full", (.10, "W_Eat1", .24, -.5), (.62, "G_Cloth_dig2^1.3", .20, .1), (1.02, "W_Eat2^1.1", .24, .5))
    # 3 the years
    add("grow", (.05, "W_Eat2", .28, -.4), (.92, "W_Eat3", .28, .4), (1.86, "G_Wood_hit1^1.3", .26, -.3))
    add("joke", (.12, "G_Cloth_dig3^1.2", .28, .3), (.42, "M_Villager_accept2^.85", .30, 0), (1.18, "M_Villager_accept1", .30, 0), (1.30, "G_Wood_hit1^1.5", .22, -.4), (1.62, "G_Wood_hit1^1.6", .22, .4))
    # 4 the night
    add("night", (.02, "W_Furnace_fire_crackle1:2.0", .22, .5), (.10, "W_Metal_hit1^.8", .24, .1), (.56, "W_Equip_iron2^1.2", .20, .1), (1.45, "C_man_exhale:.5", .22, .1))
    add("take", (.62, "C_man_strain2:.3", .28, .1), (1.0, "G_Pop^.75", .60, .1), (1.10, "C_girl_gasp:.4^1.05", .30, -.5))
    add("know", (1.62, "G_Wood_hit1^.9", .40, 0), (1.85, "C_girl_gasp_deep:.5^1.1", .26, 0))
    # 5 the brothers come, see it, and run
    for i in range(5):
        add("others", (.08 + .17 * i, f"G_Wood_hit1^{(1.5, 1.6, 1.45, 1.62, 1.5)[i]}", .09, (-.4, .3)[i % 2]))
    add("others", (.55, "G_Cloth_dig3^1.35", .20, .1), (1.18, "C_man_shaky:.7", .26, .3), (1.02, "C_girl_gasp:.4", .22, .2), (2.30, "C_girl_gasp_deep:.5^.95", .30, -.2))
    for i in range(9):
        add("hug", (.10 + .10 * i, f"G_Wood_hit1^{(1.3, 1.45, 1.36)[i % 3]}", .13 + .014 * i, (-.5, .2, -.2)[i % 3]))
    add("hug", (.40, "C_man_gasp:.4", .26, .1), (1.02, "G_Cloth_dig1^.8", .66, 0), (1.10, "G_Cloth_dig3^.9", .42, .2), (1.18, "G_Pop^.7", .26, .4), (1.55, "C_man_sob:.7", .32, 0))
    add("group", (.55, "C_man_sniff", .22, 0), (1.55, "C_man_exhale:.6", .22, 0))
    # 6 three pieces
    # the idea: two bright notes, nothing more
    add("idea", (.18, "G_Cloth_dig3^1.4", .18, .3), (1.05, "G_Cloth_dig2^1.5", .16, .4), (2.0, "G_Note_block_pling^1.0", .34, .3), (2.09, "G_Note_block_pling^1.5", .40, .3), (2.06, "C_girl_gasp:.35^1.12", .24, .3), (2.62, "G_Cloth_dig2^1.5", .16, .3))
    for i, d in enumerate((.55, 1.0, 1.4)):
        add("piece", (d, f"G_Pop^{(1.2, .95, 1.07)[i]}", .52, (0, -.4, .4)[i]))
    for i in range(3):
        add("piece", (1.98 + .06 * i, f"G_Pop^{(1.0, 1.12, 1.25)[i]}", .30, (-.4, .4, 0)[i]))
    for i, d in enumerate((.34, .74, 1.14, 1.54, 1.78, 2.02)):
        add("build", (d, f"G_Wood_hit1^{1.1 + .06 * i:.2f}", .40, .2), (d, f"G_Note_block_harp^{(1.0, 1.26, 1.5, 1.0, 1.26, 1.5)[i]}", .0, 0))
    add("fix", (.38, "M_Amethyst_shimmer", .34, .1), (.92, "G_Cloth_dig2^.9", .26, .2))
    # 7 the morning
    ev.extend((f"W_Parrot_idle{1 + i % 2}^{(1.0, 1.15, .92)[i % 3]}", t, .10, (-.7, .6, .2)[i % 3]) for i, t in enumerate((54.4, 55.6, 56.9)))
    add("wake", (.35, "C_man_exhale:.8^.9", .26, 0), (1.42, "C_man_gasp:.4", .28, 0))
    add("colors", (.3, "G_Cloth_dig2^1.4", .18, .2), (1.20, "G_Wood_hit1^1.5", .24, .1))
    add("theirs", (.45, "G_Cloth_dig3^1.4", .18, .1), (1.75, "C_man_sob:.5^1.1", .20, 0))
    add("last", (.62, "G_Wood_hit1^1.25", .50, 0), (.95, "M_Villager_accept1^1.15", .18, .4), (1.75, "G_Cloth_dig1", .30, 0), (2.3, "W_Eat1", .20, -.3))
    return sorted((e for e in ev if e[1] < B["DUR"] and e[2] > 0), key=lambda e: e[1])


def sfx():
    n = int(B["DUR"] * SR)
    fx, ev = np.zeros((n + 14 * SR, 2)), plan()
    for name, t, g, p in ev:
        x, i = get(name), max(0, int((t - .008) * SR))
        fx[i:i + len(x), 0] += x * g * min(1, 1 - p * .7)
        fx[i:i + len(x), 1] += x * g * min(1, 1 + p * .7)
    # the winter outside, very low, until the morning
    env = np.interp(np.arange(n) / SR, [0, .5, B["wake"] - 1, B["wake"]], [.03, .035, .03, 0])
    fx[:n] += (np.resize(get("C_wind_low"), n) * env)[:, None]
    x = fx[:n] * FX
    x[-int(.35 * SR):] *= np.linspace(1, 0, int(.35 * SR))[:, None]
    db = lambda q: 20 * np.log10(np.sqrt((q ** 2).mean()) + 1e-9)
    print("dB per 2 s:", [round(db(x[i:i + SR * 2])) for i in range(0, n, SR * 2)])
    print("peak %.2f, %d sounds" % (np.abs(x).max(), len(ev)))
    x = np.tanh(x / .79) * .79 if np.abs(x).max() > .79 else x
    sf.write(os.path.join(BUILD, "sfx.wav"), x.astype(np.float32), SR, subtype="PCM_24")


def final(video="", out=""):
    o = out or os.path.join(ROOT, "output", NAME + ".mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video or os.path.join(BUILD, "video_silent.mp4"), "-i", os.path.join(BUILD, "sfx.wav"), "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", o], check=True)
    print(o, round(os.path.getsize(o) / 1048576, 1), "MB")


if __name__ == "__main__":
    {"sfx": sfx, "final": final}[sys.argv[1]](*sys.argv[2:])
