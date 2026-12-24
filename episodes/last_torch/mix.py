"""Sound of The Last Torch: the score (score.py) plus the game's own sounds, each on something seen. No boom, thud, whoosh, whisper.

usage: python -m episodes.last_torch.mix audio | final
"""
import functools
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
BUILD, SND = os.path.join(ROOT, "build", "last_torch"), os.path.join(ROOT, "assets", "audio")
NAME, SR, B = "Just_Needy_The_Last_Torch", 48000, json.load(open(os.path.join(HERE, "beats.json")))
DIRS = {"T_": "mc_torch", "E_": "mc_enderman", "M_": "mc_makeup", "R_": "mc_rescue", "S_": "mc_sleep", "G_": "mc_ghast"}


@functools.lru_cache(None)
def get(name):
    """PREFIX_name[@from][:seconds]"""
    n, _, d = name.partition(":")
    n, _, skip = n.partition("@")
    x, sr = sf.read(os.path.join(SND, DIRS[n[:2]], n[2:] + ".ogg"), always_2d=True)
    x = x.mean(1)
    if sr != SR:
        g = np.gcd(sr, SR)
        x = resample_poly(x, SR // g, sr // g)
    if skip:
        x = x[int(float(skip) * SR):]
    if d:
        x = x[:int(float(d) * SR)]
    x = x / (np.abs(x).max() + 1e-9)
    k = min(len(x) // 4, int(.05 * SR))
    x[-k:] *= np.linspace(1, 0, k)
    if skip:
        x[:k] *= np.linspace(0, 1, k)
    return x


def plan():
    """(sound, time, gain, pan -1..1)"""
    b, ev = B, []
    crk = lambda t0, t1, g, p=0: ev.extend((f"T_Campfire_crackle{1 + i % 3}", t, g, p) for i, t in enumerate(np.arange(t0, t1 - 1.2, 3.1)))
    step = lambda t0, t1, dt, g, p=0, s="G_Grass_hit": ev.extend((f"{s}{1 + i % 4}", t, g * (1 if i % 2 else .8), p) for i, t in enumerate(np.arange(t0, t1, dt)))
    ev += [("S_Zombie_idle1", 0, .6, -.5), ("T_Zombie_hurt1", .02, .5, -.5), ("T_Candle_extinguish1", .05, .35, -.4), ("G_Player_hurt1", .0, .001, 0), ("G_Grass_hit1", .3, .3, -.5), ("S_Zombie_idle2", .55, .5, .6), ("T_Zombie_hurt2", 1.0, .55, .5),
           ("T_Candle_extinguish2", 1.02, .35, .4), ("G_Strong_attack1", .95, .3, .3), ("S_Spider_idle1", 1.4, .3, .4), ("S_Skeleton_idle1", 1.7, .3, -.4)]
    crk(.1, 4.4, .16)
    step(b["over"] + .2, b["over"] + 1.4, .19, .16)
    ev += [("S_Zombie_idle3", b["over"] + .45, .5, -.3), ("S_Zombie_idle1", b["over"] + .75, .5, .4), ("T_Candle_extinguish1", b["over"] + .62, .3, 0), ("G_Fire", b["over"] + 1.3, .22, 0), ("T_Zombie_hurt1", b["over"] + 1.5, .4, .3), ("T_Skeleton_hurt1", b["over"] + 1.56, .3, -.4)]
    crk(b["stub"], b["baby"] + 1, .2)
    ev += [("T_Player_breathe", b["stub"] + .55, .3, 0), ("S_Skeleton_idle3", b["stub"] + .5, .18, -.5)]
    c = b["baby"]
    ev += [(f"G_Grass_hit{1 + i % 4}", c + .04 + .105 * i, .3, .5 - .06 * i) for i in range(6)] + [("G_Cloth_dig1", c + .8, .45, 0), ("G_Player_hurt1", c + .82, .32, 0), ("T_Creeper_hurt2", c + .9, .4, .3), ("T_Creeper_hurt4", c + 1.95, .22, .3), ("G_Pop", c + 2.06, .3, .2)]
    ev += [("G_Cloth_dig2", c + 1.6, .22, 0), ("T_Gravel_dig1", b["hear"] + .02, .5, .7), ("R_Pumpkin_carve1", b["hear"] + .2, .001, 0), ("T_Player_breathe:.5", b["hear"] + .36, .3, 0)]
    ev += [("S_Zombie_idle2", b["see"] + .7, .28, -.5), ("S_Spider_idle3", b["see"] + 1.1, .22, .5)]
    step(b["run"] + .02, b["skid"] + .3, .17, .5)
    step(b["run"] + .1, b["skid"], .115, .2, -.5)
    ev += [("S_Zombie_idle1", b["run"] + .25, .4, .5), ("S_Skeleton_idle1", b["run"] + .7, .35, .5), ("S_Spider_idle1", b["run"] + 1.1, .4, .5), ("S_Zombie_idle3", b["run"] + 1.4, .4, .5)]
    k = b["skid"]
    ev += [("T_Gravel_dig1", k + .06, .45, 0), ("T_Gravel_dig1", k + .22, .35, 0), ("T_Stone_dig1:.25", k + .48, .001, 0), ("G_Player_hurt2", k + .5, .4, 0), ("T_Gravel_dig1", k + .62, .4, .3), ("T_Gravel_dig1", k + .95, .2, .3), ("T_Creeper_hurt1", k + 1.0, .4, -.3), ("G_Cloth_dig3", k + .99, .4, -.2)]
    ev += [("S_Zombie_idle2", b["her1"] + .74, .6, .5), ("T_Player_breathe:.6", b["her1"] + .1, .25, 0), ("S_Skeleton_idle3", b["her1"] + 1.1, .4, -.4)]
    crk(b["him"], b["him"] + 2.7, .16, -.3)
    ev += [("S_Zombie_idle3", b["him"] + 1.0, .25, .5), ("T_Player_breathe", b["him"] + 1.75, .4, 0), ("G_Cloth_dig1", b["throw"] + .1, .35, 0), ("G_Cloth_dig3", b["throw"] + .62, .3, 0), ("G_Strong_attack3", b["throw"] + .78, .5, .1), ("G_Player_hurt2", b["throw"] + .78, .26, 0)]
    crk(b["throw"] + .85, b["catch"] + .3, .3)
    q = b["catch"] + .22
    ev += [("G_Grass_hit2", b["catch"] + .04, .4, 0), ("G_Wood_hit1", q, .7, 0), ("M_Amethyst_shimmer:.9", q + .02, .25, 0), ("G_Grass_hit4", b["catch"] + .45, .5, 0), ("T_Zombie_hurt1", q + .12, .5, -.5), ("T_Skeleton_hurt3", q + .2, .4, .5), ("T_Zombie_hurt2", q + .3, .45, .4), ("T_Candle_extinguish1", q + .1, .25, .3)]
    a = b["across"]
    ev += [("S_Zombie_idle1", a + .5, .28, -.5), ("S_Skeleton_idle1", a + 1.2, .25, .4), ("S_Zombie_idle3", a + 1.7, .35, -.2), ("G_Cloth_dig2", a + .8, .15, 0)]
    h = b["hug0"]
    ev += [("T_Creeper_hurt3", h + .1, .16, -.3), ("G_Cloth_dig1", h + .55, .4, 0), ("G_Grass_hit3", h + .8, .35, 0), ("S_Zombie_idle2", h + .9, .4, .5), ("S_Zombie_idle1", h + 1.5, .55, -.5), ("S_Zombie_idle3", h + 2.0, .6, .4)]
    step(h + .6, h + 2.4, .3, .16, .4)
    ev += [("T_Player_breathe", b["black"] + .12, .3, 0)]
    s = b["tear"]
    crk(s, s + 2, .22)
    ev += [("T_Player_breathe", s + .1, .45, 0), ("G_Cloth_dig2", s + 1.0, .25, 0)]
    g = b["light"]
    step(g + .02, g + .42, .18, .5)
    ev += [("G_Strong_attack3", g + .62, .35, 0), ("G_Wood_hit1", g + .72, .8, .2), ("G_Fire", g + .76, .5, .3)]
    f = b["fire"]
    ev += [("G_Fire", f, .7, .3), ("G_Fire", f + 1.1, .45, .3)] + [(m, f + .42 + .13 * i, .5, p) for i, (m, p) in enumerate((("T_Zombie_hurt1", -.3), ("T_Skeleton_hurt1", .4), ("T_Zombie_hurt2", .2), ("T_Zombie_death", -.4), ("T_Skeleton_hurt3", .5), ("T_Spider_death", -.1)))]
    ev += [("T_Candle_extinguish2", f + .95 + .12 * i, .22, (-.4, .3, 0, .5)[i]) for i in range(4)]
    step(f + .45, f + 1.2, .09, .22, .2)
    crk(f + .1, b["bridge"] + 2.4, .22, .4)
    p = b["peek"]
    ev += [("T_Creeper_hurt4", p + .88, .3, -.3), ("G_Pop", p + .9, .25, -.3), ("T_Player_breathe", p + 1.2, .4, 0), ("G_Cloth_dig3", p + 1.45, .25, 0)]
    r = b["bridge"]
    ev += [("G_Successful_hit", r + 1.6, .001, 0), ("T_Creeper_hurt2", b["look"] + .55, .3, .3)]
    u = b["hug"]
    step(u, u + .7, .16, .4, .5, "G_Netherrack_step")
    ev += [("G_Cloth_dig1", u + .7, .7, 0), ("G_Cloth_dig3", u + .86, .4, 0), ("T_Creeper_hurt3", u + 1.35, .25, -.4)] + [(f"G_Netherrack_step{1 + i % 4}", u + .3 + .15 * i, .16, -.5) for i in range(7)]
    d, cl = b["dawn"], b["click"]
    ev += [("M_Creeper_fuse:1.35", d + 2.05, .28, 0), ("G_Click", cl, 1.0, 0), ("G_Pop", cl + .05, .5, 0), ("G_Random_levelup:1.0", cl + .08, .28, 0), ("G_Pop", cl + .2, .25, .3)]
    return [e for e in ev if e[2] > .01]


def audio():
    n = int(B["DUR"] * SR)
    fx = np.zeros((n + 14 * SR, 2))
    for name, t, g, p in plan():
        x, i = get(name), max(0, int((t - .008) * SR))
        fx[i:i + len(x), 0] += x * g * min(1, 1 - p * .7)
        fx[i:i + len(x), 1] += x * g * min(1, 1 + p * .7)
    fx = fx[:n]
    m, _ = sf.read(os.path.join(BUILD, "score.wav"))
    m = np.pad(m, ((0, max(0, n - len(m))), (0, 0)))[:n]
    k0, k1 = int((B["black"] - .12) * SR), int((B["tear"] - .06) * SR)          # the black is silent: the reverb goes too
    w = int(.12 * SR)
    m[k0 - w:k0] *= np.linspace(1, 0, w)[:, None]
    m[k0:k1] = 0
    act = np.abs(m).max(1) > .004                                # ride the fader: quiet scenes must still be heard on a phone
    e = np.sqrt(np.convolve((m ** 2).mean(1)[::480], np.ones(90) / 90, "same") + 1e-9)
    ref = np.percentile(e, 80)
    ride = np.clip((ref / np.maximum(e, ref * .02)) ** .5, .85, 3.2)
    m *= np.interp(np.arange(len(m)), np.arange(len(ride)) * 480, ride)[:, None]
    m *= 10 ** ((-19.5 - 20 * np.log10(np.sqrt((m[act] ** 2).mean()))) / 20)
    mix = m + fx * .42
    k = int(.45 * SR)
    mix[-k:] *= np.linspace(1, 0, k)[:, None] ** 1.5
    raw, out = os.path.join(BUILD, "mix_raw.wav"), os.path.join(BUILD, "mix.wav")
    sf.write(raw, mix.astype(np.float32), SR, subtype="FLOAT")

    def lufs(p):
        r = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
        return float(r[r.rindex("I:"):].split()[1])
    gain = -15 - lufs(raw)
    for _ in range(4):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", f"volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.79:attack=2:release=90:level=disabled,aresample=48000", "-ar", "48000", out], check=True)
        err = -15 - lufs(out)
        if abs(err) < .2:
            break
        gain += err
    print(out, f"gain {gain:.1f} dB, {-15 - err:.1f} LUFS, {len(plan())} sounds")


def final():
    o = os.path.join(ROOT, "output", NAME + ".mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(BUILD, "video_silent.mp4"), "-i", os.path.join(BUILD, "mix.wav"), "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", o], check=True)
    print(o, os.path.getsize(o) // 1024 // 1024, "MB")


if __name__ == "__main__":
    audio() if sys.argv[1] == "audio" else final()
