"""Sound of The Bread Thief: effects only. The user lays "Someone You Loved" (from 0:08.6 of the song) over it in the YouTube app; cues in MUSIC.md.
Only the game's own sounds and a few real CC0 dogs, breaths and falling rocks. Sparse: something is heard where something happens, nothing else.
Every paw comes from the animation (build/bread_thief/steps.json <- render.mjs --steps=1).

usage: python -m episodes.bread_thief.mix sfx | final [silent video] [output]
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
BUILD, NAME = os.path.join(ROOT, "build", "bread_thief"), "Just_Needy_The_Bread_Thief_NO_MUSIC"
B, FX = json.load(open(os.path.join(HERE, "beats.json"))), .50


def plan():
    """(sound, time, gain, pan -1..1)"""
    ev, b = [], B

    def feet(a, z, n, g, p0=0, p1=0, cut=(0, 99)):
        for s in json.load(open(os.path.join(BUILD, "steps.json"))):
            if s["n"] == n and abs(s["ta"] - a) < .02 and abs(s["tb"] - z) < .02:
                for i, h in enumerate(s["hits"]):
                    t, u = h[0], (h[0] - a) / (z - a)
                    if cut[0] <= t < cut[1]:
                        ev.append((f"W_Wolf_step{1 + i % 2}" if n == 4 else f"G_Grass_hit{1 + (i * 3) % 4}^.85", t, g * (.8 + .2 * (i % 3 == 0)), p0 + (p1 - p0) * u))
                return
        print("no steps", a, z, n)

    def add(t, *e):
        ev.extend((n, t + d, g, p) for d, n, g, p in e)

    def birds(ts, g):
        ev.extend((f"W_Parrot_idle{1 + i % 2}^{(1.0, 1.15, .92)[i % 3]}", t, g * (1, .7, .85)[i % 3], (-.7, .6, .2)[i % 3]) for i, t in enumerate(ts))

    def wag(t0, t1, g):
        ev.extend(("G_Cloth_dig2:.09^1.5", t, g, .25) for t in np.arange(t0, t1, .21))
    # 1 the paw, the hand, the tug of war. he says no
    birds((.3, 3.2, 6.3, 9.0), .08)
    add(b["beg"], (.10, "W_Wolf_panting:.4", .24, 0), (.42, "W_Wolf_step1", .4, .1), (.62, "G_Cloth_dig2^.75", .26, .1), (1.02, "G_Wood_hit1^.95", .36, .2), (1.26, "W_Eat1^.85", .42, 0), (1.40, "C_dog_whine1:.4^.85", .22, 0), (1.72, "G_Cloth_dig3^1.1", .34, 0), (2.06, "G_Cloth_dig3^1.2", .38, 0), (2.42, "G_Cloth_dig1^1.2", .5, .2))
    add(b["no"], (.12, "W_Wolf_step2", .36, -.2), (.42, "W_Wolf_step1", .4, -.2), (.54, "W_Wolf_step2^1.1", .34, -.2), (.66, "M_Villager_deny1", .44, .1), (.84, "W_Wolf_step1^1.1", .4, -.2), (1.16, "M_Villager_deny2^.95", .46, .1))
    add(b["sign"], (.03, "G_Wood_hit1^1.4", .30, .1), (.92, "G_Cloth_dig2^1.4", .14, -.2), (1.42, "C_dog_whine3:.5", .30, -.2))
    add(b["sad"], (.50, "C_dog_whine4:.6^.95", .28, 0), (1.22, "W_Wolf_idle1^1.2", .30, 0), (1.74, "G_Cloth_dig2^.8", .34, 0), (1.80, "W_Wolf_step1", .36, 0))
    # 2 it pulls him by the trousers, the loaf flies, it waits for him, he wonders
    for d in (.14, .50, .84):
        add(b["pull"], (d, "G_Cloth_dig1^1.15", .42, 0), (d + .10, "G_Grass_hit2^.85", .40, -.1))
    add(b["pull"], (.18, "M_Villager_deny1^1.1", .32, -.2), (1.04, "C_man_gasp:.4", .28, -.2), (1.52, "G_Grass_hit3^.8", .55, .1))
    feet(10.9, 11.92, 4, .46, 0, 0, (11.3, 12.0))
    add(b["come"], (.03, "G_Cloth_dig2^1.1", .3, .1), (.94, "W_Wolf_idle1^1.1", .36, .1), (1.10, "W_Wolf_step1", .4, .1), (1.34, "W_Wolf_step2", .4, .1))
    feet(12.74, 13.6, 4, .42, .1, .1, (12.7, 13.2))
    add(b["why"], (.06, "G_Cloth_dig3^1.5", .20, -.2), (.30, "G_Cloth_dig3^1.6", .18, -.2), (.46, "M_Villager_accept2^.82", .34, 0), (.84, "W_Lantern_place1", .42, .3))
    feet(14.0, 16.1, 2, .36, .2, .1, (14.5, 15.6))
    add(b["follow"], (.10, "W_Wolf_step1", .22, -.3), (.34, "W_Wolf_step2", .22, -.3), (.62, "W_Wolf_idle3^1.15", .24, -.3))
    # 3 the storm
    add(b["rain"], (.02, "W_Thunder1:4.0", .42, 0))
    feet(15.1, 17.8, 2, .34, .2, .1, (15.6, 17.2))
    feet(15.1, 17.8, 4, .36, -.2, -.1, (15.6, 17.2))
    add(b["hide"], (.30, "C_man_exhale:.5", .28, .3), (.62, "C_man_exhale:.4^1.1", .20, .3), (.82, "W_Wolf_step1", .30, -.4), (1.04, "W_Wolf_idle1^1.1", .26, -.4), (1.20, "M_Villager_accept2^.9", .24, .3))
    feet(18.35, 18.95, 4, .5, -.1, -.1, (18.85, 19))
    add(b["stream"], (.54, "G_Grass_hit3^.9", .5, -.1), (1.04, "G_Grass_hit1^.75", .55, .2), (1.06, "W_Lantern_place1^.9", .45, .2))
    # 4 the hole
    feet(19.9, 20.92, 4, .42, -.1, -.1, (20.5, 21))
    add(b["push"], (.78, "G_Cloth_dig2^.7", .4, .2), (.98, "G_Wood_hit1^.8", .34, .3), (1.75, "W_Wolf_idle1^1.1", .3, 0))
    feet(22.3, 23.85, 2, .4, .3, 0, (22.6, 23.9))
    add(b["peek"], (.12, "W_Lantern_place1", .4, .1), (1.5, "M_Villager_accept2^.88", .24, 0))
    add(b["hand"], (.24, "C_man_strain2:.4^.95", .34, .3), (.42, "G_Cloth_dig2^.8", .4, .2), (1.2, "G_Cloth_dig3^1.3", .3, .2))
    add(b["gasp"], (.05, "C_man_gasp:.6", .5, 0), (.22, "W_Equip_chain1^1.1", .3, .2))
    add(b["half"], (.26, "G_Cloth_dig2^1.2", .34, .2), (.80, "W_Wolf_idle3^1.1", .36, -.2), (1.45, "G_Cloth_dig2^.9", .3, 0), (1.60, "W_Wolf_idle1^1.15", .26, -.1))
    add(b["light"], (.05, "W_Equip_iron2^.9", .3, 0), (.12, "T_Cave5:1.6", .16, 0), (1.15, "W_Metal_hit1^1.3", .2, .1))
    add(b["steve"], (.2, "C_man_strain1:.45^1.05", .34, 0), (1.1, "C_man_shaky:1.0", .34, 0))
    # 5 the whole village (the chorus)
    for i, d in enumerate((.24, .79, 1.33)):
        add(b["dig"], (d, f"W_Metal_hit1^{(1.05, 1.18, 1.0)[i]}", .85, (.3, -.3, .3)[i]), (d + .02, "T_Gravel_dig1", .4, (.3, -.3, .3)[i]))
    add(b["heave"], (.02, "C_man_strain1:.5^.92", .45, -.1), (.8, "T_Gravel_dig1^.8", .6, .1), (.45, "C_dog_bark", .3, .3))
    ev.extend((f"G_Grass_hit{1 + i % 4}^1.2", b["heave"] + .05 + .147 * i, .3, .3) for i in range(8))
    add(b["break"], (.2, "C_rock_fall1:1.3", .42, 0), (.5, "T_Gravel_dig1^.75", .45, .2))
    add(b["face"], (.40, "C_man_gasp:.5^1.05", .3, 0))
    feet(37.5, 38.1, 4, .6, .5, .2, (37.8, 38.2))
    add(b["leap"], (.05, "C_dog_bark^1.05", .42, .4), (.68, "G_Cloth_dig1^.85", .65, 0), (.80, "G_Cloth_dig3", .35, 0), (1.05, "C_dog_whine4:.5", .32, .1), (1.3, "G_Cloth_dig2", .3, 0))
    add(b["hug"], (.32, "W_Wolf_panting:.8", .34, .2), (.55, "C_man_exhale@.1:.5^1.05", .24, -.1))
    wag(b["hug"], b["lift"], .12)
    add(b["lift"], (.02, "C_man_strain2:.4^.9", .4, .2), (.32, "T_Gravel_dig1^.8", .45, 0), (.75, "C_man_exhale:.35", .22, 0))
    # 6 sorry
    birds((42.1, 44.0, 47.0, 49.2, 50.4), .09)
    add(b["sorry"], (.36, "G_Wood_hit1^1.5", .4, -.1), (.38, "G_Cloth_dig3^1.35", .45, 0), (.72, "G_Cloth_dig2^1.4", .3, 0), (1.22, "G_Grass_hit2^.8", .5, .1), (1.95, "W_Wolf_idle1", .3, -.2))
    add(b["paw"], (.42, "G_Grass_hit1^.85", .5, 0), (.62, "W_Wolf_idle3^1.05", .4, .2), (1.40, "G_Cloth_dig2^1.1", .45, 0), (1.55, "M_Villager_accept1", .4, -.2), (1.5, "W_Wolf_panting:.6", .2, .2))
    add(b["split"], (.28, "W_Wolf_step1", .4, 0), (.52, "W_Eat2", .4, 0), (.98, "W_Eat1^.9", .6, .1), (1.0, "G_Cloth_dig3^1.3", .45, .1))
    feet(47.7, 48.74, 4, .5, -.4, 0, (48, 49))
    add(b["carry"], (1.12, "G_Cloth_dig2", .4, .2), (1.35, "W_Wolf_idle1^1.1", .3, -.1))
    add(b["last"], (.36, "G_Cloth_dig2^1.15", .3, .2), (.64, "W_Wolf_idle3^1.1", .32, -.1), (.98, "C_man_exhale@.1:.5^1.1", .2, .1), (1.28, "G_Wood_hit1^1.35", .5, -.5), (1.62, "G_Wood_hit1^1.42", .55, -.5), (1.85, "M_Villager_accept2", .28, -.4))
    wag(b["carry"] + .9, B["DUR"] - .3, .10)
    return sorted((e for e in ev if e[1] < B["DUR"]), key=lambda e: e[1])


def sfx():
    n = int(B["DUR"] * SR)
    fx, ev = np.zeros((n + 14 * SR, 2)), plan()
    for name, t, g, p in ev:
        x, i = get(name), max(0, int((t - .008) * SR))
        fx[i:i + len(x), 0] += x * g * min(1, 1 - p * .7)
        fx[i:i + len(x), 1] += x * g * min(1, 1 + p * .7)
    # rain: soft, only while it rains, closer when the camera is near the ground
    a, z, w = int((B["rain"] - .15) * SR), int((B["light"] + .1) * SR), int(.3 * SR)
    rain = np.concatenate([get(f"W_Rain{k}") for k in (1, 2, 3)])
    rain = np.resize(rain, z - a) * .13
    rain[:w] *= np.linspace(0, 1, w)
    rain[-w:] *= np.linspace(1, 0, w)
    fx[a:z] += rain[:, None]
    x = fx[:n] * FX
    x[-int(.35 * SR):] *= np.linspace(1, 0, int(.35 * SR))[:, None]
    db = lambda q: 20 * np.log10(np.sqrt((q ** 2).mean()) + 1e-9)
    print("dB per 2 s:", [round(db(x[i:i + SR * 2])) for i in range(0, n, SR * 2)])
    print("peak %.2f, %d sounds" % (np.abs(x).max(), len(ev)), "loudest", sorted(((round(float(np.abs(x[int(e[1] * SR):int((e[1] + .1) * SR)]).max()), 2), round(e[1], 2), e[0]) for e in ev), reverse=True)[:6])
    x = np.tanh(x / .79) * .79 if np.abs(x).max() > .79 else x
    sf.write(os.path.join(BUILD, "sfx.wav"), x.astype(np.float32), SR, subtype="PCM_24")


def final(video="", out=""):
    o = out or os.path.join(ROOT, "output", NAME + ".mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video or os.path.join(BUILD, "video_silent.mp4"), "-i", os.path.join(BUILD, "sfx.wav"), "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", o], check=True)
    print(o, round(os.path.getsize(o) / 1048576, 1), "MB")


if __name__ == "__main__":
    {"sfx": sfx, "final": final}[sys.argv[1]](*sys.argv[2:])
