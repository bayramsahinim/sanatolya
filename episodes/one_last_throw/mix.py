"""Sound of One Last Throw: the score (score.py), the game's own sounds and a few real breaths and dogs (assets/audio/taken_cc0, CC0). No speech.
Every paw is taken from the animation itself (build/one_last_throw/steps.json <- render.mjs --steps=1). The helmet has ONE voice (iron()): the joke, the blow
at night and the rescue ring with the same metal. The music is cut at 40.0 and only comes back once we know who dropped the helmet.

usage: python -m episodes.one_last_throw.mix audio | final   (with score.py)
       python -m episodes.one_last_throw.mix sfx | nomusic     (effects only: the user lays a song over it; cues in MUSIC.md)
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
BUILD, NAME = os.path.join(ROOT, "build", "one_last_throw"), "Just_Needy_One_Last_Throw"
B, FX = json.load(open(os.path.join(HERE, "beats.json"))), .32
CLANG, FIRE = B["sun"] + 5.87, B["sun"] + 1.6


def plan():
    """(sound, time, gain, pan -1..1)"""
    ev, b = [], B

    def iron(t, g, p=0):
        ev.extend([("W_Metal_hit1", t, g, p), ("M_Equip_iron1", t + .01, g * .75, p)])

    def feet(a, z, g, p0, p1, cut=(0, 99), src=None):
        """the steps of one planned walk, as the picture has them"""
        for s in json.load(open(os.path.join(BUILD, "steps.json"))):
            if abs(s["ta"] - a) < .03 and abs(s["tb"] - z) < .03:
                for i, (t, k, _) in enumerate(s["hits"]):
                    if cut[0] <= t < cut[1]:
                        u = (t - a) / (z - a)
                        ev.append(((src or f"W_Wolf_step{1 + i % 2}") if s["n"] == 4 else f"G_Grass_hit{1 + (i * 3) % 4}^.85", t, g * (.8 + .2 * (i % 3 == 0)), p0 + (p1 - p0) * u))
                return

    def tail(t0, t1, g, dt=.19):
        ev.extend(("G_Cloth_dig2:.09^1.5", t, g, .25) for t in np.arange(t0, t1, dt))

    def birds(ts, g):
        ev.extend((f"W_Parrot_idle{1 + i % 2}^{(1.0, 1.15, .92)[i % 3]}", t, g * (1, .7, .85)[i % 3], (-.7, .6, .2, -.4)[i % 4]) for i, t in enumerate(ts))
    # 1 an ordinary morning
    birds((.25, 1.3, 2.5, 4.2, 5.6, 7.1, 8.7, 8.95, 10.5, 12.4), .13)
    for t in (.0, .07, .2, .27, .4, .47):
        ev.append((f"W_Wolf_step{1 + int(t * 100) % 2}", t, .55, .5 - t))
    ev += [("W_Wolf_step1", .74, .6, .1), ("G_Wood_hit1^1.25", 1.24, .5, -.1), ("G_Wood_hit1^1.4", 1.38, .22, -.1), ("G_Cloth_dig2^.9", 1.62, .26, .1), ("W_Wolf_panting:1.0", 1.95, .24, .1)]
    tail(1.75, 2.95, .11)
    ev += [("W_Wolf_idle3", 1.55, .3, .1), ("G_Cloth_dig3^.9", 2.95, .2, -.1)]
    # 2 the game
    t = b["pat"]
    ev += [("G_Cloth_dig2", t + .04, .34, 0), ("G_Cloth_dig2^1.1", t + .62, .28, 0), ("W_Wolf_idle1", t + .75, .24, .1)]
    r = b["throw1"] + .92
    ev += [("G_Wood_hit1^1.45", b["throw1"] + .02, .26, -.1), ("G_Cloth_dig3", r - .3, .34, -.2), ("G_Cloth_dig1^1.25", r - .02, .46, -.1), ("W_Wolf_idle2^1.1", r + .08, .3, .1)]
    d = b["find"]
    feet(r + .2, r + .95, .5, .1, .8, (r + .2, d))
    feet(d - .3, d + .62, .55, -.6, 0, (d, 99))
    ev += [("G_Wood_hit1^1.3", d + .14, .4, .5), ("G_Grass_hit2", d + .4, .35, 0), ("W_Wolf_idle3", d + .72, .34, .1), ("M_Equip_iron1", d + 1.2, .62, .3), ("W_Metal_hit1^1.2", d + 1.4, .2, .3)]
    d = b["gift"]
    feet(d - .25, d + .85, .4, .7, .2, (d, 99))
    ev += [("W_Equip_iron2^1.1", d + .35, .16, .3), ("W_Equip_iron2", d + .65, .15, .2), ("G_Cloth_dig2^.9", d + .9, .22, .3)]
    tail(d + .8, d + 1.35, .11)
    d = b["wear"]
    ev += [("W_Equip_iron2", d + .4, .3, 0)]
    iron(d + .74, .62)                                           # over the eyes
    ev += [("G_Cloth_dig2^1.3", d + .98, .2, 0), ("W_Wolf_idle1^1.15", d + 1.2, .36, .1)]
    for p in (.62, .96):                                         # pat, pat
        ev += [("W_Metal_hit1^1.45", b["laugh"] + p, .24, .1), ("G_Cloth_dig2^1.1", b["laugh"] + p, .3, .1)]
    ev += [("W_Wolf_panting:1.2", b["laugh"] + .1, .2, .2), ("M_Equip_iron1^1.05", b["lift"] + .1, .5, .1)]
    # 3 night
    t = b["night"]
    ev += [("C_wind_low@5:6.3^.7", t - .02, .42, 0), ("M_Equip_iron1", t + .66, .8, 0), ("W_Equip_chain1", t + .8, .3, 0), ("C_dog_growl1:1.0", t + .75, .34, .4)]
    ev += [("S_Zombie_idle3", b["two"] + .05, .66, .5), ("S_Zombie_idle1^.88", b["two"] + .6, .5, .7), ("C_dog_growl2:1.0", b["two"] + .15, .5, -.1)]
    feet(b["two"] - .4, b["two"] + 1.5, .4, .7, .4, (b["two"], b["first"]))
    feet(15.75, 16.67, .45, .5, .2, (16.25, 17))
    h = b["first"] + .52
    ev += [("C_man_strain1:.5", h - .1, .5, -.1), ("G_Strong_attack1", h, .62, .1), ("T_Zombie_hurt1", h + .03, .6, .2), ("G_Grass_hit2^.75", h + .47, .7, .4), ("G_Cloth_dig1^.8", h + .5, .45, .4), ("C_dog_bark", h + .02, .36, -.4), ("C_dog_bark^1.05", h + .32, .36, -.4)]
    t = b["leap"]
    ev += [("S_Zombie_idle2^1.12", t, .75, .4), ("C_dog_whine2:.4", t + .1, .4, -.4), ("G_Grass_hit3", t + .2, .6, -.2), ("G_Grass_hit1", t + .45, .6, 0)]
    k = b["knock"] + .14
    iron(k, 1.0)
    ev += [("G_Strong_attack1^.85", k, .5, 0), ("C_man_strain2:.45", k + .06, .45, -.1)]
    t = b["roll"]
    for x, g in ((.1, .5), (.32, .36), (.48, .24), (.66, .16), (.78, .1)):
        ev += [("W_Metal_hit1", t + x, g, -.1 + x * .5), (f"G_Grass_hit{1 + int(x * 10) % 4}", t + x, g * .8, 0)]
    # 4 the bite
    t = b["bite"]
    ev += [("S_Zombie_idle3^1.1", t, .6, .3), ("G_Successful_hit", t + .2, .5, 0), ("C_man_strain2@.1:.55^.95", t + .2, .62, -.1), ("G_Cloth_dig3", t + .42, .4, .1), ("C_man_strain1@.2:.45", t + .6, .45, -.1), ("G_Strong_attack1", t + .72, .6, .1), ("T_Zombie_hurt2", t + .76, .6, .3), ("G_Grass_hit2^.75", t + 1.12, .5, .6)]
    t = b["mark"]
    ev += [("W_Warden_heartbeat1:.5", t + x, .7, 0) for x in (.2, .85, 1.45, 1.95)] + [("C_wind_low@9:3.2^.7", t, .32, 0), ("C_man_shaky:1.0^.95", t + .95, .34, -.1), ("C_dog_whine1:.6", t + 1.35, .34, .5)]
    feet(22.7, 24, .42, -.2, -.7, (23.0, 24))
    ev += [("S_Zombie_idle1^1.1", 23.2, .26, -.6), ("G_Wood_hit1^1.3", 23.42, .38, .3), ("W_Wolf_idle3", 23.05, .24, .4)]
    feet(23.54, 24.05, .4, .4, .1, (23.5, 24.0))
    # 5 the wrist
    ev += [("C_wind_low@3:8.6^.8", 24.0, .22, 0), ("S_Zombie_idle1^.85", 24.1, .34, -.3), ("C_dog_whine3:.5", 24.95, .3, .2), ("W_Wolf_idle3", 26.1, .42, .2), ("W_Wolf_idle3^1.12", 26.42, .3, .2), ("G_Cloth_dig2^.75", 26.75, .28, -.2)]
    ev += [("C_man_shaky@.1:1.1^.9", 28.75, .3, 0), ("G_Cloth_dig2^.9", 30.95, .3, 0), ("W_Wolf_panting", 31.1, .2, .1)]
    tail(30.95, 31.95, .14, .17)
    # 6 first light
    birds((32.5, 33.4, 34.5, 36.6, 38.1, 39.0), .09)
    t = b["last"]
    r = t + 1.72
    ev += [("G_Cloth_dig2^.85", t + .15, .3, -.2), ("G_Wood_hit1^1.45", t + .34, .3, -.1), ("W_Wolf_idle1^1.1", t + .8, .3, .2), ("G_Cloth_dig3", r - .3, .34, -.2), ("G_Cloth_dig1^1.25", r - .02, .46, -.1)]
    feet(35.66, 36.37, .5, .1, .7, (35.6, 36.05))
    feet(35.85, 37.45, .36, .3, .8, (36.05, 37.5))
    ev += [("G_Wood_hit1^1.3", 36.82, .16, .7), ("G_Cloth_dig1^.8", 38.05, .36, -.1), ("G_Grass_hit1^.8", 38.45, .34, -.1), ("C_man_exhale^.88", 39.0, .3, 0)]
    # 7 no music. a small fire, and then, from far away, paws
    ev += [("C_wind_low@4:7.6^.9", 39.9, .3, 0), ("C_man_sniff^.88", 40.55, .26, 0), ("C_man_strain2:.3^.85", FIRE + .4, .22, 0), ("C_man_exhale^.85", 43.75, .2, 0)]
    birds((40.9,), .07)
    for i, x in enumerate(np.arange(CLANG - 2.55, CLANG - 1.42, .145)):
        ev.append((f"W_Wolf_step{1 + i % 2}", x, .08 + .03 * i, .8))
    for s in json.load(open(os.path.join(BUILD, "steps.json"))):
        if abs(s["ta"] - (CLANG - 1.5)) < .03:
            ev += [(f"W_Wolf_step{1 + i % 2}", t, .28 + .62 * (max(0, t - CLANG + 1.52) / 1.1) ** 1.4, .8 - .55 * (t - CLANG + 1.52)) for i, (t, _, _) in enumerate(s["hits"])]
    ev += [("G_Wood_hit1^.95", CLANG - .15, .5, .25)]
    iron(CLANG, 1.15)
    ev += [("C_man_gasp:.5^.92", CLANG + .5, .3, 0), ("W_Wolf_step1", CLANG + .42, .2, .3), ("W_Wolf_step2", CLANG + .55, .18, .3)]
    t = b["rim"]
    ev += [("G_Cloth_dig2^.9", t + .2, .28, -.2), ("W_Equip_iron2", t + .5, .44, 0), ("C_man_exhale:1.1", t + 1.0, .26, 0)]
    ev += [("W_Wolf_idle1", b["who"] + .55, .5, 0), ("W_Wolf_panting:1.3", b["who"] + .8, .24, 0)]
    tail(b["rim"] + .9, b["smile"] + .1, .16, .17)
    ev += [("C_man_exhale@.1:.9^1.1", b["smile"] + .8, .26, 0)]
    t = b["home"]
    ev += [("G_Wood_hit1^1.05", t + .1, .3, .3), ("G_Cloth_dig1^.85", t + .42, .6, 0), ("G_Cloth_dig3", t + .5, .4, 0), ("W_Equip_iron2^1.05", t + .46, .24, 0), ("W_Wolf_idle2", t + .75, .4, .1)]
    for p in (1.45, 1.83):                                       # pat, pat. again
        ev.append(("G_Cloth_dig2^1.05", t + p, .42, .05))
    ev += [("W_Wolf_panting:1.4", t + 1.1, .16, .1), ("C_wind_low@2:4.0^.9", t + .4, .16, 0)]
    birds((52.7, 53.6), .08)
    return sorted((e for e in ev if e[1] < B["DUR"]), key=lambda e: e[1])


def audio(music=True):
    n = int(B["DUR"] * SR)
    fx = np.zeros((n + 14 * SR, 2))
    for name, t, g, p in plan():
        x, i = get(name), max(0, int((t - .008) * SR))
        fx[i:i + len(x), 0] += x * g * min(1, 1 - p * .7)
        fx[i:i + len(x), 1] += x * g * min(1, 1 + p * .7)
    fx = fx[:n]
    x, a, z = get("G_Fire"), int((FIRE - .05) * SR), int(CLANG * SR)      # the fire: the game's own, looped without a seam; it grows, and dies the instant the iron touches
    w = int(.45 * SR)
    x = x[:int(1.75 * SR)].copy()
    x[:w] *= np.linspace(0, 1, w) ** .5
    x[-w:] *= np.linspace(1, 0, w) ** .5
    fire = np.zeros(z - a + 2 * len(x))
    for i in range(0, z - a, len(x) - w):
        fire[i:i + len(x)] += x
    fire = fire[:z - a] * np.linspace(.15, .42, z - a)
    fire[-240:] *= np.linspace(1, 0, 240)
    fx[a:z] += fire[:, None]
    m, _ = sf.read(os.path.join(BUILD, "score.wav"))
    m = np.pad(m, ((0, max(0, n - len(m))), (0, 0)))[:n]

    def hole(x, a, z, keep=0.0, out=.03, back=.03):
        a, z, o, w = int(a * SR), min(n, int(z * SR)), int(out * SR), int(back * SR)
        x[max(0, a - o):a] *= np.linspace(1, keep, a - max(0, a - o))[:, None]
        x[a:z] *= keep
        e = min(n, z + w)
        x[z:e] *= np.linspace(keep, 1, w)[:e - z, None]
    hole(m, 10.72, 11.5, 0, .03, .01)                            # over the eyes
    hole(m, 18.54, 19.98, 0, .02, .03)                           # the blow: only iron
    hole(m, 40.0, B["who"], 0, .05, .05)                         # the script: no music from 40 s on
    act = np.abs(m).max(1) > .004
    e = np.sqrt(np.convolve((m ** 2).mean(1)[::480], np.ones(180) / 180, "same") + 1e-9)
    ref = np.percentile(e, 80)                                   # ride the fader: the quiet parts must be heard on a phone
    ride = np.where(e < ref * .01, 1.0, np.clip((ref / np.maximum(e, ref * .02)) ** .6, .75, 2.4))
    m *= np.interp(np.arange(n), np.arange(len(ride)) * 480, ride)[:, None]
    m *= 10 ** ((-19.5 - 20 * np.log10(np.sqrt((m[act] ** 2).mean()))) / 20)
    db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
    print("music dB per 2.5 s:  ", [round(db(m[i:i + SR * 5 // 2])) for i in range(0, n, SR * 5 // 2)])
    print("effects dB per 2.5 s:", [round(db(fx[i:i + SR * 5 // 2] * FX)) for i in range(0, n, SR * 5 // 2)])
    mix = m + fx * FX
    if not music:                                                # the song is laid over it later: the effects keep the level they have in the full mix
        out = os.path.join(BUILD, "sfx.wav")
        x = fx * FX * 10 ** (2.7 / 20)
        x[-int(.35 * SR):] *= np.linspace(1, 0, int(.35 * SR))[:, None]
        print("peak", np.abs(x).max())
        x = np.tanh(x / .79) * .79 if np.abs(x).max() > .79 else x
        return sf.write(out, x.astype(np.float32), SR, subtype="PCM_24") or print(out)
    mix[-int(.35 * SR):] *= (np.linspace(1, 0, int(.35 * SR)) ** .7)[:, None]
    raw, out = os.path.join(BUILD, "mix_raw.wav"), os.path.join(BUILD, "mix.wav")
    sf.write(raw, mix.astype(np.float32), SR, subtype="FLOAT")

    def lufs(p):
        r = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
        return float(r[r.rindex("I:"):].split()[1])
    gain = -14 - lufs(raw)
    for _ in range(4):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", f"volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.79:attack=2:release=90:level=disabled,aresample=48000", "-ar", "48000", out], check=True)
        err = -14 - lufs(out)
        if abs(err) < .2:
            break
        gain += err
    print(out, f"gain {gain:.1f} dB, {-14 - err:.1f} LUFS, {len(plan())} sounds")


def final(wav="mix.wav", tag=""):
    o = os.path.join(ROOT, "output", NAME + tag + ".mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(BUILD, "video_silent.mp4"), "-i", os.path.join(BUILD, wav), "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", o], check=True)
    print(o, os.path.getsize(o) // 1024 // 1024, "MB")


if __name__ == "__main__":
    {"audio": audio, "final": final, "sfx": lambda: audio(False), "nomusic": lambda: final("sfx.wav", "_NO_MUSIC")}[sys.argv[1]]()
