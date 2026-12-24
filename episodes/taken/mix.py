"""Sound of Taken: the score (score.py) plus the game's own sounds, each on something seen. No boom, thud, whoosh, whisper.

usage: python -m episodes.taken.mix audio | final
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
BUILD, SND = os.path.join(ROOT, "build", "taken"), os.path.join(ROOT, "assets", "audio")
NAME, SR, B = "Just_Needy_Taken_Part_1", 48000, json.load(open(os.path.join(HERE, "beats.json")))
DIRS = {"W_": "mc_taken", "T_": "mc_torch", "E_": "mc_enderman", "M_": "mc_makeup", "R_": "mc_rescue", "S_": "mc_sleep", "G_": "mc_ghast"}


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
    """(sound, time, gain, pan -1..1). Few sounds, each on something seen, none of them twice in a row."""
    b, ev = B, []

    def step(t0, t1, dt, g, p=0, s="G_Grass_hit"):
        ev.extend((f"{s}{1 + (i * 3) % 4}", t, g * (1 if i % 2 else .75), p) for i, t in enumerate(np.arange(t0, t1, dt)))

    def paws(t0, t1, dt, g, p=0):
        ev.extend((f"W_Wolf_step{1 + i % 2}", t, g, p) for i, t in enumerate(np.arange(t0, t1, dt)))
    # hands
    ev += [("W_Nether_portal_ambient@1.0:1.45", 0, .55, .3), ("E_Enderman_scream2:1.2", .06, .42, .3), ("G_Cloth_dig2", .3, .3, 0), ("G_Cloth_dig3", 1.02, .6, 0), ("E_Teleport1", 1.36, .4, .2)]
    t = b["gift"]
    ev += [("G_Cloth_dig2", t + .5, .2, 0), ("G_Pop", t + .96, .3, .1), ("S_Chicken_idle1", t + 1.5, .08, .6)]
    # morning, building
    d = b["dawn"]
    ev += [("G_Wood_hit1", d + 1.7, .16, -.3), ("W_Wolf_idle1", d + 2.0, .4, -.2), ("G_Wood_hit1", d + 2.65, .28, -.3)]
    paws(d + 1.6, d + 3.3, .16, .22, -.2)
    t = b["build"]
    ev += [(("G_Wood_dig1", "G_Wood_hit1", "G_Pop")[i % 3], t + .08 + .16 * i, (.3, .34, .16)[i % 3], (-.4, .4, 0, .3, -.3)[i % 5]) for i in range(13)] + [("W_Wolf_idle3", t + 1.15, .32, .4), ("M_Villager_accept1:.001", t, .001, 0)]
    # the door
    t = b["door"]
    ev += [("G_Wood_hit1", t + 1.32, .5, 0), ("G_Wood_hit1", t + 1.78, .7, 0), ("T_Wooden_Door_open4", t + 1.86, .4, 0), ("G_Wood_dig1", t + 2.2, .9, 0), ("W_Cute_wolf_whine", t + 2.95, .4, .2)]
    # the picture
    t = b["paint"]
    ev += [("G_Item_Frame_add_item1", t + .3, .7, 0), ("G_Pop", t + 1.5, .24, 0), ("W_Cute_wolf_bark1", t + 1.62, .4, 0)]
    # dinner, flowers
    t = b["table"]
    ev += [("W_Lantern_place1", t + .06, .3, .2), ("G_Pop", t + .82, .22, -.2)]
    step(t + 1.35, t + 2.3, .19, .22, -.4)
    t = b["field"]
    ev += [("G_Grass_hit1", t + .34, .4, -.2), ("G_Grass_hit3", t + .78, .4, -.2), ("W_Wolf_panting", t + .5, .24, .3), ("W_Nether_portal_ambient@.5:2.2", t + 1.55, .26, .5), ("E_Enderman_stare:1.4", t + 2.12, .26, .5)]
    t = b["growl"]
    ev += [("W_Angry_wolf_growl1", t + .02, .6, -.1), ("W_Wolf_growl2:.9", t + .95, .4, -.1)]
    # behind her
    t = b["wave"]
    ev += [("W_Nether_portal_ambient@.3:3.2", t, .34, .3), ("G_Pop", t + .12, .12, -.1), ("E_Enderman_idle3", t + .75, .34, .3)]
    t = b["drop"]
    ev += [("G_Grass_hit4", t + .9, .34, 0), ("W_Big_wolf_bark1", t + .56, .6, .2)]
    t = b["snatch"]
    ev += [("E_Enderman_scream2:1.2", t + .04, .5, .2), ("G_Cloth_dig1", t + .34, .8, 0), ("T_Candle_extinguish1", t + .74, .3, -.4), ("G_Wood_dig1", t + .8, .7, .2), ("G_Wood_hit1", t + .95, .4, .3)]
    ev += [("W_Nether_portal_ambient@.3:4.4", b["drag"] - .2, .4, .3), ("E_Enderman_scream1", b["drag"] + .1, .45, .3), ("W_Big_wolf_bark1", b["run"] + .1, .6, -.3), ("W_Big_wolf_bark1", b["run"] + .55, .5, -.2)]
    step(b["drag"] - .05, b["grab"], .17, .42)
    c = b["grab"] + .3
    ev += [("G_Cloth_dig1", c, .8, 0), ("T_Gravel_dig1", c + .06, .32, 0), ("W_Nether_portal_ambient@1.5:2.9", b["him"] - .2, .5, .4), ("T_Gravel_dig1", b["him"] + .45, .22, 0), ("E_Enderman_scream4", b["him"] + .5, .3, .5), ("G_Cloth_dig3", b["slip"] + .74, .7, 0)]
    # gone
    g = b["gone"]
    ev += [("E_Teleport1", g + .06, .7, 0), ("T_Candle_extinguish1", g + .3, .32, 0), ("G_Grass_hit2", g + .7, .6, 0), ("G_Player_hurt2", g + .72, .3, 0)]
    # rain
    r = b["rain"]
    ev += [(f"W_Rain{1 + i % 3}", r - .7 + 1.55 * i, .16 if i else .1, (-.3, .3, 0)[i % 3]) for i in range(5)]
    ev += [("G_Cloth_dig2", r + .28, .3, 0), ("G_Cloth_dig3", r + .9, .36, 0), ("G_Grass_hit2", r + 1.78, .4, 0)]
    paws(r + .95, r + 1.9, .27, .18, -.3)
    ev += [("W_Wolf_whine", r + 2.15, .45, -.2), ("W_Cute_wolf_whine", b["bow"] + 1.6, .4, .3), ("G_Cloth_dig1", b["fist"] + .5, .5, 0)]
    step(b["fist"] + 1.1, b["fist"] + 1.6, .3, .3)
    # iron
    ev += [("G_Fire:1.2", b["forge"] + .2, .24, -.3), ("W_Furnace_fire_crackle1", b["forge"] + .3, .5, -.3), ("W_Anvil_use:.6", b["anvil"] + .2, .5, 0), ("W_Metal_hit1", b["anvil"] + .7, .6, 0), ("M_Equip_iron1", b["sword"] + .3, .6, -.2),
           ("W_Equip_iron2", b["plate"] + .12, .9, 0), ("W_Equip_chain1", b["boots"] + .15, .8, 0)]
    h = b["helmet"]
    ev += [("W_Metal_hit1", h + .95, 1.0, 0), ("W_Lantern_place1", h + 1.16, .5, .1), ("W_Cute_wolf_bark1", b["tilt"] + .2, .5, .2), ("W_Wolf_panting", b["tilt"] + .55, .3, .2), ("G_Cloth_dig3", b["tie"] + .32, .6, 0)]
    step(b["walk"] + .1, b["flint"] - .1, .33, .34, -.1)
    ev += [("W_Equip_chain1", b["walk"] + .43 + .66 * i, .22, -.1) for i in range(2)] + [("W_Angry_wolf_growl2:1.0", b["walk"] + .3, .4, .4)]
    t = b["flint"]
    ev += [("W_Flint_and_steel_click", t + x, .7, .1) for x in (.2, .5, .8)] + [("W_Nether_portal_trigger@.2:2.6", t + .86, .5, .2), ("W_Lantern_place1", t + .92, .25, -.4)]
    j = b["jump"]
    step(j, j + .3, .1, .45)
    ev += [("G_Portal_teleportation:1.6", j + .5, .34, .2), ("W_Cute_wolf_whine", j + .76, .5, -.3), ("E_Teleport2", j + 1.36, .4, .1)]
    paws(j + 1.08, j + 1.32, .07, .4, 0)
    # below
    t = b["land"]
    ev += [("W_Nether_wastes_mood1:7.4", t, .4, 0), ("G_Lava_pop", b["vista"] + .5, .3, -.4), ("G_Lava_pop", b["vista"] + 1.4, .24, .4), ("W_Wolf_idle2", b["vista"] + 1.0, .3, .3), ("G_Netherrack_step1", t + .42, .8, 0), ("W_Equip_chain1", t + .44, .5, 0), ("G_Netherrack_step3", t + .95, .6, .3), ("W_Metal_hit1", t + .98, .7, .3), ("W_Wolf_shake:.5", t + 1.3, .4, .3)]
    t = b["scrap"]
    ev += [("G_Cloth_dig2", t + .62, .4, 0), ("W_Angry_wolf_growl1", t + .98, .6, .3)]
    t = b["reveal"]
    ev += [("G_Netherrack_break1", t + .12, .4, -.4), ("G_Netherrack_break3", t + .5, .35, .4), ("W_Big_wolf_bark1", t + .9, .4, .2), ("E_Enderman_stare", t + 1.5, .5, 0), ("W_Warden_nearby_close1:1.7", t + 1.6, .5, 0), ("G_Netherrack_break1", t + 2.0, .3, .4)]
    t = b["stand"]
    ev += [("M_Equip_iron1", t + .38, .6, .2), ("W_Big_wolf_bark1", t + .7, .6, -.3), ("W_Big_wolf_bark1", t + .96, .55, -.3)]
    t = b["she"]
    ev += [("G_Netherrack_step3", t + .2, .5, 0), ("G_Cloth_dig2", t + .5, .3, 0), ("G_Netherrack_break3", t + 1.15, .4, -.3), ("G_Netherrack_break1", t + 1.5, .5, .3), ("E_Enderman_scream3:.8", t + 1.3, .3, 0)]
    # the button
    t, p = b["black"], b["boop"]
    paws(t + .32, t + 1.15, .11, .5, -.2)
    ev += [("W_Wolf_panting", t + 1.15, .3, 0), ("W_Metal_hit1", p, .9, 0), ("G_Click", p + .01, .9, 0), ("G_Random_levelup:.9", p + .1, .24, 0), ("W_Wolf_idle1", p + .55, .6, 0)]
    return sorted((e for e in ev if e[2] > .01), key=lambda e: e[1])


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
    k0, w = int((B["black"] - .02) * SR), int(.05 * SR)                        # the picture is cut off, so is the music
    k1 = int((B["black"] + .3) * SR)
    m[k0 - w:k0] *= np.linspace(1, 0, w)[:, None]
    m[k0:k1] = 0
    m[k1:k1 + w] *= np.linspace(0, 1, w)[:, None]
    fx[k0 - w:k0] *= np.linspace(1, 0, w)[:, None]
    fx[k0:int((B["black"] + .25) * SR)] = 0
    act = np.abs(m).max(1) > .004                                # ride the fader: quiet scenes must still be heard on a phone
    e = np.sqrt(np.convolve((m ** 2).mean(1)[::480], np.ones(180) / 180, "same") + 1e-9)
    ref = np.percentile(e, 80)
    ride = np.clip((ref / np.maximum(e, ref * .02)) ** .55, .7, 2.6)
    m *= np.interp(np.arange(len(m)), np.arange(len(ride)) * 480, ride)[:, None]
    m *= 10 ** ((-19.5 - 20 * np.log10(np.sqrt((m[act] ** 2).mean()))) / 20)
    db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
    print("music over effects, dB per 5 s:", [round(db(m[i:i + 5 * SR]) - db(fx[i:i + 5 * SR] * .25)) for i in range(0, n, 5 * SR)])
    mix = m + fx * .25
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
