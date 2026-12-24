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
FX = .3
DIRS = {"W_": "mc_taken", "T_": "mc_torch", "E_": "mc_enderman", "M_": "mc_makeup", "R_": "mc_rescue", "S_": "mc_sleep", "G_": "mc_ghast"}


@functools.lru_cache(None)
def get(name):
    """PREFIX_name[@from][:seconds][^speed]  (speed < 1 = deeper and slower)"""
    name, _, rate = name.partition("^")
    n, _, d = name.partition(":")
    n, _, skip = n.partition("@")
    x, sr = sf.read(os.path.join(SND, DIRS[n[:2]], n[2:] + ".ogg"), always_2d=True)
    x = x.mean(1)
    if sr != SR:
        g = np.gcd(sr, SR)
        x = resample_poly(x, SR // g, sr // g)
    if rate:
        x = np.interp(np.arange(0, len(x) - 1, float(rate)), np.arange(len(x)), x)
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
    """(sound, time, gain, pan -1..1). Layers: the place (birds, rain, lava), the bodies (steps, cloth, breath), the thing itself. Three places are empty
    on purpose: the grip lost, the lantern out, before the red eyes."""
    b, ev = B, []

    def step(t0, t1, dt, g, p=0, s="G_Grass_hit"):
        ev.extend((f"{s}{1 + (i * 3) % 4}", t, g * (1 if i % 2 else .75), p) for i, t in enumerate(np.arange(t0, t1, dt)))

    def paws(t0, t1, dt, g, p=0):
        ev.extend((f"W_Wolf_step{1 + i % 2}", t, g, p) for i, t in enumerate(np.arange(t0, t1, dt)))

    def heart(ts, g):
        ev.extend(("W_Warden_heartbeat1:.5", t, g, 0) for t in ts)

    def birds(ts, g):
        ev.extend((f"W_Parrot_idle{1 + i % 2}^{(1.0, 1.15, .92)[i % 3]}", t, g * (1, .7, .85)[i % 3], (-.7, .6, .2, -.3)[i % 4]) for i, t in enumerate(ts))
    # 1 hands. it all stops when they part
    ev += [("W_Nether_portal_ambient@1.0:1.68", 0, .6, .3), ("E_Enderman_scream2:1.2^.7", .0, .5, .3), ("G_Cloth_dig2", .22, .4, 0), ("T_Gravel_dig1", .45, .3, -.3), ("G_Cloth_dig3", 1.02, .7, 0), ("G_Cloth_dig1", 1.36, .6, 0), ("T_Player_breathe:.5", .75, .3, -.2)]
    heart((.12, .7, 1.2), .8)
    # 2 the house. every block lands on the beat
    birds((2.15, 2.4, 3.1, 4.2, 4.95, 6.3, 6.55, 7.7, 8.9, 9.15, 10.6, 11.3, 12.0), .16)
    p = b["place"]
    ev += [("G_Cloth_dig2", b["hands"] + .06, .22, 0), ("G_Wood_dig1", p + .25, .9, -.25), ("G_Wood_hit1", p + .75, .95, .25)]
    paws(b["carry"], b["build"], .11, .45, -.1)
    ev += [("W_Wolf_idle1", b["carry"] + .28, .4, 0)]
    t = b["build"]
    ev += [(("G_Wood_dig1", "G_Wood_hit1")[i % 2], t + .125 * i, (.6, .42)[i % 2], (-.5, .5, 0, .3, -.3)[i % 5]) for i in range(6)] + [("T_Wooden_Door_close5", t + .75, .5, 0)]
    t = b["paint"]
    ev += [("G_Item_Frame_add_item1", t + .3, .8, 0), ("G_Wood_hit1", t + .52, .4, 0), ("G_Cloth_dig2", t + .95, .16, .2), ("W_Wolf_idle3", t + 1.15, .3, .3)]
    # 3 the bow
    t = b["crown"]
    ev += [("W_Wolf_panting", t + .1, .26, 0), ("G_Cloth_dig2", t + .22, .3, .2), ("G_Cloth_dig3", t + .7, .35, 0)]
    t = b["tiltw"]
    ev += [("W_Cute_wolf_whine:.7^.9", t + .2, .32, 0), ("W_Wolf_idle2", t + .74, .45, 0)]
    t = b["back"]
    ev += [("G_Cloth_dig2", t + .42, .28, 0), ("G_Cloth_dig3", t + .87, .32, .1), ("W_Wolf_panting", t + 1.1, .24, 0)]
    # 4 a table. the small sounds leave one after the other
    t = b["table"]
    ev += [("G_Wood_hit1", t + .5, .3, -.3), ("W_Wolf_idle1", t + .3, .25, .2)]
    step(t + .7, t + 1.5, .24, .34, -.3)
    ev += [("W_Nether_portal_ambient@.5:1.1^.8", b["spark"] + .1, .3, .3), ("M_Amethyst_shimmer:.7^.7", b["spark"] + .24, .26, .3)]
    t = b["growl"]
    ev += [("W_Wolf_panting:.3", t, .4, 0), ("W_Angry_wolf_growl1^.9", t + .5, .75, 0)]
    t = b["lamp"]
    ev += [("W_Lantern_place1:.12^1.3", t + .25, .22, -.4), ("W_Lantern_place1:.12^1.1", t + .46, .26, -.4), ("T_Candle_extinguish1:.4", t + .74, .55, -.4)]
    # ---- nothing. then something that breathes
    t = b["eyes"]
    ev += [("E_Enderman_stare:1.2^.6", t + .36, .55, .2), ("W_Warden_nearby_close1:1.0^.8", t + .7, .5, .1), ("T_Player_breathe:.6", t + 1.05, .32, 0)]
    heart((t + .75, t + 1.25), .5)
    # 5 flowers
    t = b["drop"]
    step(t - .1, t + .24, .2, .4, -.1)
    ev += [("T_Player_breathe:.4^1.2", t + .34, .45, 0), ("G_Grass_hit4", t + .95, .4, 0)]
    ev += [("G_Grass_hit2", b["floor"] + .25, .6, 0), ("G_Cloth_dig2^1.2", b["floor"] + .3, .35, 0)]
    heart((t + .55, b["floor"] + .05), .8)
    step(b["floor"] + .42, b["snatch"], .14, .7)
    # 6 taken
    t = b["snatch"]
    ev += [("E_Enderman_scream2:1.2^.65", t, .75, .2), ("G_Cloth_dig1", t + .28, .9, 0), ("G_Wood_dig1", t + .34, .9, -.1), ("G_Wood_hit1", t + .5, .7, .3), ("W_Lantern_place1", t + .62, .5, -.3), ("G_Wood_hit1^.8", t + .7, .7, .4), ("W_Big_wolf_bark1", t + .6, .6, -.5), ("W_Nether_portal_ambient@.3:4.6", t + .2, .45, .3)]
    t = b["bite"]
    paws(t - .3, t + .1, .08, .6, -.2)
    ev += [("W_Angry_wolf_growl2", t + .02, .9, -.2), ("G_Successful_hit", t + .36, .8, .1), ("E_Enderman_hurt2^.6", t + .4, .7, .3), ("G_Strong_attack1^.8", t + .66, .7, 0), ("W_Wolf_whine", t + .72, .8, -.2), ("G_Grass_hit3", t + .95, .8, -.2)]
    step(b["run"] - .05, b["grab"] + .06, .15, .75)
    ev += [("W_Equip_generic1", b["run"] + .2, .2, 0), ("T_Player_breathe:.5^1.2", b["run"] + .3, .35, 0)]
    c = b["grab"] + .3
    ev += [("G_Cloth_dig1", c, 1.0, 0), ("T_Gravel_dig1", c + .05, .6, 0), ("W_Nether_portal_ambient@1.5:1.7", b["grab"] + .2, .5, .4)]
    ev += [("T_Gravel_dig1^" + str((1, .85, 1.1, .9)[i]), b["feet"] + .02 + .12 * i, .75, (-.2, .2)[i % 2]) for i in range(4)] + [("G_Grass_hit3^.8", b["feet"] + .3, .5, .2)]
    heart((b["her"] + .04, b["her"] + .36, b["slip"] + .0, b["slip"] + .4, b["apart"] + .1), .9)
    ev += [("T_Player_breathe:.45^1.3", b["her"] + .12, .5, 0), ("G_Cloth_dig3^.9", b["tear"] + .14, 1.0, .2), ("G_Cloth_dig1^1.2", b["tear"] + .2, .7, .2), ("G_Cloth_dig2", b["slip"] + .1, .5, 0), ("G_Cloth_dig3", b["apart"] + .06, .6, 0), ("G_Cloth_dig1", b["apart"] + .3, .7, 0)]
    # ---- gone: he falls, the frame dies, and nobody says anything
    g = b["gone"]
    ev += [("E_Teleport1^.7", g + .1, .35, 0), ("G_Grass_hit2^.8", g + .57, .7, 0), ("G_Cloth_dig2", g + 1.18, .22, 0)]
    # 7 rain
    r = b["rain"]
    ev += [(f"W_Rain{1 + i % 3}", r - .25 + 1.5 * i, .22 if i else .2, (-.35, .35, 0)[i % 3]) for i in range(4)] + [("W_Thunder1:4.5^.8", r + .1, .3, .3)]
    paws(r + .2, r + .95, .26, .26, -.3)
    t = b["find"]
    ev += [("W_Wolf_idle3^.8", t + .15, .3, 0), ("G_Cloth_dig2", t + .5, .4, 0)]
    paws(b["bring"], b["bring"] + .3, .14, .34, -.2)
    ev += [("T_Player_breathe:.7", b["bring"] + .12, .4, .2), ("G_Cloth_dig3", b["bring"] + .46, .4, 0), ("W_Wolf_whine^.85", b["hug"] + .05, .36, -.2), ("G_Cloth_dig1^.8", b["hug"] + .32, .4, 0), ("W_Cute_wolf_whine^.8", b["pic"] + .1, .2, .2), ("G_Cloth_dig2", b["fist"] + .42, .5, 0), ("T_Player_breathe:.6", b["fist"] + .78, .4, 0)]
    # 8 iron
    t = b["chest"]
    ev += [("M_Chest_open:.8", t + .02, .7, 0), ("W_Metal_hit1^1.4", t + .3, .3, .1), ("W_Furnace_fire_crackle1", t, .45, -.4)]
    t = b["anvil"]
    ev += [("W_Metal_hit1^.8", t + .25, 1.0, 0), ("W_Metal_hit1^.86", t + .5, 1.0, 0), ("W_Anvil_use:.5", t + .25, .4, .1)]
    ev += [("M_Equip_iron1", b["sword"] + .08, .9, -.2), ("W_Equip_iron2", b["plate"] + .1, 1.0, 0), ("W_Equip_chain1", b["plate"] + .22, .7, 0), ("G_Fire:1.4", b["sword"], .22, -.4)]
    t = b["helm"]
    ev += [("W_Metal_hit1^1.2", t + .22, .6, .2), ("W_Wolf_idle2", t + .48, .5, .2), ("W_Equip_chain1", t + .74, .6, .1), ("W_Equip_iron2", t + .92, .5, .1), ("W_Wolf_panting", t + 1.02, .3, .2)]
    ev += [("G_Cloth_dig3", b["tie"] + .14, .7, 0), ("G_Cloth_dig2", b["tie"] + .36, .5, 0)]
    # 9 the frame
    t = b["flint"]
    ev += [("W_Flint_and_steel_click", t + x, .85, .1) for x in (.18, .43, .68)] + [("W_Nether_portal_trigger@.8:1.6", t + .7, .8, .2), ("W_Nether_portal_ambient@.3:4.0", t + .9, .4, .1)]
    t = b["doubt"]
    ev += [("W_Ravager_roar1^.5", t + .0, .4, .2), ("T_Player_breathe:.6", t + .45, .45, 0), ("W_Equip_chain1", t + .18, .3, 0), ("W_Wolf_idle1", t + .78, .6, -.2)]
    heart((t + .2, t + .7, t + 1.1), .55)
    j = b["jump"]
    paws(j + .1, j + .32, .07, .7, 0)
    ev += [("W_Big_wolf_bark1:.4", j + .04, .7, 0), ("E_Teleport2^.8", j + .4, .5, .1)]
    step(j + .86, j + 1.12, .11, .8)
    ev += [("W_Equip_chain1", j + .95, .5, 0), ("G_Portal_teleportation:1.4", j + 1.2, .5, 0)]
    # 10 below
    t = b["vista"]
    ev += [("W_Nether_wastes_mood1:7.5", t, .45, 0), ("G_Lava:5.2", t, .35, -.4), ("G_Lava_pop", t + .5, .5, -.4), ("G_Lava_pop", t + 1.05, .4, .5), ("W_Equip_chain1", t + .3, .4, 0), ("G_Ghast_idle2:2.0^.7", t + .35, .26, .6)]
    t = b["bridge"]
    ev += [(f"G_Netherrack_step{1 + i % 4}", t + .13 * i, .8, (-.1, .1)[i % 2]) for i in range(10)] + [("W_Equip_chain1", t + .26 * i, .28, 0) for i in range(5)]
    ev += [(f"G_Netherrack_break{(1, 3)[i % 2]}^{(.8, .7, .9)[i % 3]}", t + .1 + .19 * i, .5 + .07 * i, (-.4, .4, .1)[i % 3]) for i in range(8)] + [("W_Big_wolf_bark1:.5", t + .6, .5, .3)]
    c = b["cross"] + .42
    ev += [("G_Netherrack_step1^.8", c, 1.0, 0), ("W_Equip_iron2", c + .02, .8, 0), ("G_Netherrack_break1^.6", c + .05, .6, .3)]
    t = b["sniff"]
    ev += [("W_Wolf_idle3", t + .1, .5, .1), ("W_Wolf_idle3^1.1", t + .28, .4, .1), ("W_Big_wolf_bark1:.35", t + .5, .8, .1), ("W_Big_wolf_bark1:.4^1.06", t + .66, .75, .1), ("G_Netherrack_step3", t + .72, .5, -.2)]
    ev += [("G_Cloth_dig2", b["scrap"] + .3, .6, 0), ("T_Player_breathe:.6", b["scrap"] + .6, .4, 0)]
    t = b["shadow"]
    ev += [("W_Ravager_step1^.6", t + .02, .9, 0), ("G_Netherrack_step2", t + .28, .5, .3), ("W_Ravager_step3^.55", t + .46, 1.0, 0), ("W_Wolf_whine:.4", t + .5, .5, .3)]
    # 11 how big it is
    t = b["reveal"]
    ev += [("G_Netherrack_break1^.6", t + .05, .8, -.4), ("G_Netherrack_break3^.6", t + .5, .7, .4), ("E_Enderman_stare:1.9^.45", t + .45, .9, 0), ("W_Warden_nearby_close1:1.6^.6", t + .7, .7, 0), ("W_Angry_wolf_growl1", t + .6, .4, .3)]
    t = b["she"]
    ev += [("G_Netherrack_step4^.6", t + .06, .6, 0), ("E_Enderman_idle3^.5", t + .1, .4, 0), ("T_Player_breathe:.6", t + .5, .5, .1)]
    t = b["hope"]
    ev += [("T_Player_breathe:.4", t + .04, .4, 0), ("M_Equip_iron1", t + .32, .9, -.2), ("W_Big_wolf_bark1:.5", t + .46, .7, .3)]
    ev += [("G_Cloth_dig2", b["no"] + .1, .4, .1), ("G_Cloth_dig3", b["no"] + .42, .4, .1), ("T_Player_breathe:.4^1.3", b["no"] + .2, .5, .1), ("G_Cloth_dig1", b["point"] + .14, .5, .1)]
    # 12 not him
    t = b["huh"]
    ev += [("W_Equip_chain1", t + .3, .4, 0), ("W_Angry_wolf_growl2^.8", t + .48, .9, .2), ("G_Netherrack_step1", t + .4, .35, .4)]
    t = b["fear"]
    ev += [("E_Enderman_hurt3^.45", t + .05, .7, 0), ("W_Ravager_step1^.55", t + .52, 1.0, -.2), ("G_Netherrack_break1^.6", t + .56, .7, .4), ("G_Netherrack_break3^.7", t + .72, .5, -.4)]
    # ---- nothing. his own heart
    t = b["turn"]
    ev += [("G_Netherrack_step2", t + .3, .5, 0), ("W_Equip_chain1", t + .34, .3, 0), ("T_Player_breathe:.7", t + .5, .4, 0)]
    heart((t + .2, t + .72), .6)
    t = b["roar"]
    ev += [("W_Warden_roar1@.2:1.0^.62", t - .08, 1.5, -.1), ("W_Ravager_roar1@.25:1.0^.6", t - .04, 1.1, .15), ("E_Enderman_scream4:1.0^.35", t, .8, 0)]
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
    w = int(.03 * SR)

    def hole(x, a, z, keep=0.0):
        """a real cut: out in 30 ms, back in 30 ms"""
        a, z = int(a * SR), min(n, int(z * SR))
        x[max(0, a - w):a] *= np.linspace(1, keep, a - max(0, a - w))[:, None]
        x[a:z] *= keep
        if z < n:
            x[z:z + w] *= np.linspace(keep, 1, w)[:, None]
    hole(m, 1.70, 1.985)
    hole(fx, 1.70, 1.985)                                                       # the grip lost, the first time
    hole(m, 15.0, 16.05, .1)                                                    # the lantern goes out
    hole(m, 24.95, 27.2)
    hole(fx, 24.97, 25.34)                                                      # the grip lost, the second time
    hole(m, B["red"] - .5, B["roar"] - .07, .12)                                # before the red eyes
    hole(m, B["black"] - .03, B["DUR"])
    hole(fx, B["black"] - .03, B["DUR"])                                        # the picture is cut off, so is the sound
    act = np.abs(m).max(1) > .004                                # ride the fader: quiet scenes must still be heard on a phone
    e = np.sqrt(np.convolve((m ** 2).mean(1)[::480], np.ones(180) / 180, "same") + 1e-9)
    ref = np.percentile(e, 80)
    ride = np.clip((ref / np.maximum(e, ref * .02)) ** .68, .75, 2.8)
    ride = np.where(e < ref * .01, 1.0, ride)
    m *= np.interp(np.arange(len(m)), np.arange(len(ride)) * 480, ride)[:, None]
    m *= 10 ** ((-19.5 - 20 * np.log10(np.sqrt((m[act] ** 2).mean()))) / 20)
    db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
    print("music over effects, dB per 5 s:", [round(db(m[i:i + 5 * SR]) - db(fx[i:i + 5 * SR] * FX)) for i in range(0, n, 5 * SR)])
    mix = m + fx * FX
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
