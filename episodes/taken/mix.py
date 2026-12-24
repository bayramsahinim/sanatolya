"""Sound of Taken: the score (score.py) plus the game's own sounds, each on something seen, plus real breath, dogs, rain, rock and roars
(assets/audio/taken_cc0, all CC0). One breath per feeling, never the same one twice in a scene. No whoosh, no cartoon sounds.

usage: python -m episodes.taken.mix audio | final
"""
import functools
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, resample_poly, sosfiltfilt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
BUILD, SND = os.path.join(ROOT, "build", "taken"), os.path.join(ROOT, "assets", "audio")
NAME, SR, B = "Just_Needy_Taken_Part_1", 48000, json.load(open(os.path.join(HERE, "beats.json")))
FX = .3
DIRS = {"W_": "mc_taken", "T_": "mc_torch", "E_": "mc_enderman", "M_": "mc_makeup", "R_": "mc_rescue", "S_": "mc_sleep", "G_": "mc_ghast", "C_": "taken_cc0"}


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
    if n.startswith("C_"):                                       # recordings: even out by how loud they feel, not by their peak
        h = SR // 20
        e = np.sqrt((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1))
        x = np.tanh(x * .3 / (np.percentile(e, 90) + 1e-6) * .8) / .8
    k = min(len(x) // 4, int(.05 * SR))
    x[-k:] *= np.linspace(1, 0, k)
    if skip:
        x[:k] *= np.linspace(0, 1, k)
    return x


def plan():
    """(sound, time, gain, pan -1..1, inner). inner sounds are what he hears inside his own head: they stay clear when the world goes under."""
    b, ev = B, []

    def step(t0, t1, dt, g, p=0, s="G_Grass_hit"):
        ev.extend((f"{s}{1 + (i * 3) % 4}", t, g * (1 if i % 2 else .75), p) for i, t in enumerate(np.arange(t0, t1, dt)))

    def paws(t0, t1, dt, g, p=0):
        ev.extend((f"W_Wolf_step{1 + i % 2}", t, g, p) for i, t in enumerate(np.arange(t0, t1, dt)))

    def heart(ts, g):
        ev.extend(("W_Warden_heartbeat1:.5", t, g, 0, 1) for t in ts)

    def birds(ts, g):
        ev.extend((f"W_Parrot_idle{1 + i % 2}^{(1.0, 1.15, .92)[i % 3]}", t, g * (1, .7, .85)[i % 3], (-.7, .6, .2, -.3)[i % 4]) for i, t in enumerate(ts))
    # 1 hands. her breath stops, and so does everything else
    ev += [("W_Nether_portal_ambient@1.0:1.68", 0, .5, .3), ("C_wind_low@2:1.7^.8", 0, .5, 0), ("G_Cloth_dig2", .22, .35, 0), ("T_Gravel_dig1", .45, .25, -.3), ("G_Cloth_dig3", 1.02, .6, 0), ("G_Cloth_dig1", 1.36, .5, 0), ("C_girl_gasp", 1.6, .75, .1, 1)]
    heart((.12, .7, 1.2), .7)
    # 2 the house. every block lands on the beat
    birds((2.15, 2.4, 3.1, 4.2, 4.95, 6.3, 6.55, 7.7, 8.9, 9.15, 10.6, 11.3, 12.0), .15)
    p = b["place"]
    ev += [("G_Cloth_dig2", b["hands"] + .06, .2, 0), ("G_Wood_dig1", p + .25, .8, -.25), ("G_Wood_hit1", p + .75, .85, .25)]
    paws(b["carry"], b["build"], .11, .4, -.1)
    t = b["build"]
    ev += [(("G_Wood_dig1", "G_Wood_hit1")[i % 2], t + .125 * i, (.5, .36)[i % 2], (-.5, .5, 0, .3, -.3)[i % 5]) for i in range(6)] + [("T_Wooden_Door_close5", t + .75, .45, 0)]
    t = b["paint"]
    ev += [("G_Item_Frame_add_item1", t + .3, .7, 0), ("G_Wood_hit1", t + .52, .35, 0), ("W_Wolf_idle3", t + 1.15, .28, .3)]
    # 3 the bow
    t = b["crown"]
    ev += [("W_Wolf_panting", t + .1, .24, 0), ("G_Cloth_dig2", t + .22, .28, .2), ("G_Cloth_dig3", t + .7, .32, 0)]
    ev += [("W_Wolf_idle2", b["tiltw"] + .74, .4, 0)]
    t = b["back"]
    ev += [("G_Cloth_dig2", t + .42, .26, 0), ("G_Cloth_dig3", t + .87, .3, .1), ("W_Wolf_panting", t + 1.1, .2, 0)]
    # 4 a table. the small sounds leave one after the other
    t = b["table"]
    ev += [("G_Wood_hit1", t + .5, .28, -.3)]
    step(t + .7, t + 1.5, .24, .32, -.3)
    ev += [("W_Nether_portal_ambient@.5:1.1^.8", b["spark"] + .1, .26, .3), ("M_Amethyst_shimmer:.7^.7", b["spark"] + .24, .18, .3)]
    t = b["growl"]
    ev += [("W_Wolf_panting:.3", t, .35, 0), ("C_dog_growl1:1.1", t + .5, .4, 0)]
    t = b["lamp"]
    ev += [("W_Lantern_place1:.12^1.3", t + .25, .2, -.4), ("W_Lantern_place1:.12^1.1", t + .46, .24, -.4), ("T_Candle_extinguish1:.4", t + .74, .5, -.4)]
    # ---- nothing. then something that breathes
    t = b["eyes"]
    ev += [("C_wind_low@6:4.2^.6", t - .5, .55, 0), ("W_Nether_portal_ambient@.5:3.0^.6", t + .1, .22, .4), ("C_growl_low:2.0^.6", t + .4, .3, .2), ("C_girl_gasp_deep^1.06", t + 1.0, .3, .1)]
    heart((t + .75, t + 1.25), .5)
    # 5 flowers
    t = b["drop"]
    step(t - .1, t + .24, .2, .36, -.1)
    ev += [("C_man_gasp^.9", t + .32, .42, 0)]
    ev += [("G_Grass_hit2", b["floor"] + .25, .5, 0), ("G_Cloth_dig2^1.2", b["floor"] + .3, .3, 0)]
    heart((t + .55, b["floor"] + .05), .7)
    step(b["floor"] + .42, b["snatch"], .14, .65)
    # 6 taken
    t = b["snatch"]
    ev += [("C_growl_rough:1.4^.7", t - .02, .55, .2), ("G_Cloth_dig1", t + .28, .8, 0), ("G_Wood_dig1", t + .34, .8, -.1), ("G_Wood_hit1", t + .5, .6, .3), ("W_Lantern_place1", t + .62, .4, -.3), ("G_Wood_hit1^.8", t + .7, .6, .4), ("C_dog_bark", t + .56, .5, -.5), ("C_dog_bark^1.05", t + .82, .5, -.4), ("W_Nether_portal_ambient@.3:4.6", t + .2, .4, .3)]
    t = b["bite"]
    paws(t - .3, t + .1, .08, .5, -.2)
    ev += [("C_dog_growl1@.4:.75^1.1", t + .02, .6, -.2), ("G_Successful_hit", t + .36, .6, .1), ("C_growl_rough@1.2:.7^.62", t + .38, .5, .3), ("G_Strong_attack1^.8", t + .66, .5, 0), ("W_Wolf_hurt1", t + .72, .5, -.2), ("G_Grass_hit3", t + .95, .7, -.2)]
    step(b["run"] - .05, b["run"] + .3, .15, .7)
    ev += [("G_Grass_hit3^.85", b["run"] + .36, .7, -.1), ("C_man_run1@.35:.95", b["run"] + .02, .5, 0)]
    step(b["run"] + .46, b["grab"] + .06, .13, .75)
    c = b["grab"] + .3
    ev += [("G_Cloth_dig1", c, .9, 0), ("T_Gravel_dig1", c + .05, .5, 0), ("W_Nether_portal_ambient@1.5:3.1^.8", c, .42, .3, 1), ("C_wind_low@4:3.4^.7", c, .5, 0, 1)]
    ev += [("T_Gravel_dig1^" + str((1, .85, 1.1)[i]), b["feet"] + .02 + .13 * i, .8, (-.2, .2)[i % 2]) for i in range(3)]
    heart((c + .1, c + .66, c + 1.18, c + 1.66, b["her"] + .28, b["her"] + .72), 1.0)                                       # it slows down when she cries
    ev += [("C_man_strain1", c + .1, .5, -.15, 1), ("G_Cloth_dig3^.9", b["tear"] + .14, 1.0, .2), ("G_Cloth_dig1^1.2", b["tear"] + .2, .9, .2), ("C_man_strain2:.9", b["slip"] + .02, .36, -.15, 1), ("C_girl_relief^1.05", b["her"] + .1, .3, .15, 1), ("G_Cloth_dig2", b["apart"] + .1, .6, 0, 1), ("G_Cloth_dig3", b["apart"] + .36, .7, 0, 1)]
    # ---- the hands part: nothing. then the frame shuts
    g = b["gone"]
    ev += [("W_Beacon_deactivate:1.4^.55", g - .02, .8, 0), ("C_rock_fall1:.9^.5", g + .02, .6, 0), ("E_Teleport1:.5^.6", g + .08, .3, 0), ("G_Grass_hit2^.8", g + .57, .7, 0), ("G_Cloth_dig2", g + 1.0, .24, 0), ("C_man_exhale^.92", g + .82, .24, 0)]
    # 7 rain on the ground, on his jacket, all around
    r = b["rain"]
    ev += [(f"W_Rain{1 + i % 3}", r - .25 + 1.5 * i, .15, (-.35, .35, 0)[i % 3]) for i in range(4)] + [("C_rain_puddle:6.1", r - .1, .15, .3), ("C_rain_cloth:6.1", r - .1, .13, -.3), ("W_Thunder1:4.5^.8", r + .1, .26, .3)]
    paws(r + .2, r + .95, .26, .24, -.3)
    t = b["find"]
    ev += [("W_Wolf_idle3^.8", t + .15, .22, 0), ("G_Cloth_dig2", t + .5, .36, 0)]
    paws(b["bring"], b["bring"] + .3, .14, .3, -.2)
    ev += [("C_dog_whine3:.45^.95", b["bring"] + .1, .34, -.1), ("G_Cloth_dig3", b["bring"] + .46, .36, 0), ("G_Cloth_dig1^.8", b["hug"] + .3, .4, 0), ("C_man_shaky:1.3^.92", b["hug"] + .3, .24, .1), ("G_Cloth_dig2", b["fist"] + .42, .42, 0), ("C_man_sniff^.9", b["fist"] + .4, .3, 0)]
    # 8 iron
    t = b["chest"]
    ev += [("M_Chest_open:.8", t + .02, .6, 0), ("W_Metal_hit1^1.4", t + .3, .26, .1), ("W_Furnace_fire_crackle1", t, .35, -.4)]
    t = b["anvil"]
    ev += [("W_Metal_hit1^.8", t + .25, .9, 0), ("W_Metal_hit1^.86", t + .5, .9, 0)]
    ev += [("M_Equip_iron1", b["sword"] + .08, .8, -.2), ("W_Equip_iron2", b["plate"] + .1, .9, 0), ("W_Equip_chain1", b["plate"] + .22, .6, 0), ("G_Fire:1.4", b["sword"], .2, -.4)]
    t = b["helm"]
    ev += [("W_Metal_hit1^1.2", t + .22, .5, .2), ("W_Equip_chain1", t + .74, .5, .1), ("W_Equip_iron2", t + .92, .45, .1), ("W_Wolf_idle1", t + 1.02, .3, .2)]
    ev += [("G_Cloth_dig3", b["tie"] + .12, 1.0, 0, 1), ("G_Cloth_dig1^1.1", b["tie"] + .34, .8, 0, 1)]
    # 9 the frame
    t = b["flint"]
    ev += [("W_Flint_and_steel_click", t + x, .8, .1) for x in (.18, .43, .68)] + [("W_Nether_portal_trigger@.8:1.6", t + .7, .65, .2), ("W_Nether_portal_trigger@.8:1.6^.55", t + .7, .5, 0), ("W_Nether_portal_ambient@.3:4.0", t + .9, .36, .1)]
    t = b["doubt"]
    ev += [("C_growl_low:1.2^.55", t + .0, .26, .2), ("C_dog_whine2:.42", t + .16, .42, -.3), ("C_man_exhale^.9", t + .5, .3, 0, 1), ("W_Equip_chain1", t + .18, .26, 0)]
    paws(t + .58, t + .86, .13, .4, -.2)
    heart((t + .2, t + .7, t + 1.1), .5)
    j = b["jump"]
    paws(j + .1, j + .32, .07, .7, 0)
    ev += [("C_dog_bark^.98", j + .02, .45, 0), ("E_Teleport2^.8", j + .4, .4, .1)]
    step(j + .86, j + 1.12, .11, .8)
    ev += [("W_Equip_chain1", j + .95, .45, 0), ("G_Portal_teleportation:1.4", j + 1.2, .42, 0)]
    # 10 below: the lava under everything, wind in the cave, things far away
    t = b["vista"]
    ev += [("C_lava_bed:13.4", t, .22, 0), ("C_wind_low@5:14^.7", t, .3, 0), ("W_Nether_wastes_mood1:7.5", t, .34, 0), ("G_Lava:5.2", t, .26, -.4), ("W_Equip_chain1", t + .3, .35, 0), ("G_Ghast_idle2:2.0^.7", t + .35, .22, .6), ("C_growl_rough:1.6^.5", t + .6, .12, -.6)]
    ev += [("G_Lava_pop", t + x, g, p) for x, g, p in ((.5, .45, -.4), (1.05, .35, .5), (1.9, .4, -.6), (2.6, .35, .5), (4.4, .3, -.5), (5.3, .26, .6), (7.0, .24, -.4))]
    t = b["bridge"]
    ev += [(f"G_Netherrack_step{1 + i % 4}", t + .13 * i, .75, (-.1, .1)[i % 2]) for i in range(10)] + [("W_Equip_chain1", t + .26 * i, .24, 0) for i in range(5)]
    ev += [("C_rock_crack:1.3", t + .1, .6, .1), ("C_rock_crack@1.2:1.2^.8", t + .7, .55, -.2), ("C_rock_fall2:1.4^.8", t + .5, .4, -.3), ("C_rock_fall1:1.2^.7", b["side"] + .16, .5, .3), ("C_dog_bark", t + .56, .3, .3), ("C_man_run2:1.15", t + .06, .45, 0)]
    ev += [(f"G_Netherrack_break{(1, 3)[i % 2]}^{(.8, .7, .9)[i % 3]}", t + .2 + .24 * i, .4 + .06 * i, (-.4, .4, .1)[i % 3]) for i in range(6)]
    c = b["cross"] + .42
    ev += [("G_Netherrack_step1^.8", c, .9, 0), ("W_Equip_iron2", c + .02, .7, 0), ("G_Netherrack_break1^.6", c + .05, .5, .3), ("C_rock_fall2@.3:1.2^.6", c + .1, .3, -.2)]
    t = b["sniff"]
    ev += [("W_Wolf_idle3", t + .1, .42, .1), ("W_Wolf_idle3^1.1", t + .28, .34, .1), ("C_dog_bark^1.04", t + .5, .4, .1), ("G_Netherrack_step3", t + .72, .45, -.2)]
    ev += [("G_Cloth_dig2", b["scrap"] + .3, .6, 0), ("C_man_exhale", b["scrap"] + .72, .32, 0)]
    t = b["shadow"]
    ev += [("W_Ravager_step1^.6", t + .02, .8, 0), ("G_Netherrack_step2", t + .28, .5, .3), ("W_Ravager_step3^.55", t + .46, .9, 0)]
    # 11 how big it is
    t = b["reveal"]
    ev += [("C_rock_fall2^.6", t + .05, .6, -.4), ("G_Netherrack_break3^.6", t + .5, .6, .4), ("C_growl_low:2.2^.5", t + .4, .75, 0), ("W_Warden_nearby_close1:1.6^.6", t + .7, .6, 0), ("C_dog_growl1@.6:1.2", t + .6, .3, .3)]
    t = b["she"]
    ev += [("G_Netherrack_step4^.6", t + .06, .5, 0), ("C_girl_relief", t + .66, .5, .1)]
    t = b["hope"]
    ev += [("M_Equip_iron1", t + .32, .8, -.2)]
    # she stops breathing first
    ev += [("C_girl_gasp_deep", b["no"] + .42, .62, .1), ("G_Cloth_dig3", b["no"] + .66, .4, .1), ("G_Cloth_dig1", b["point"] + .14, .5, .1), ("C_wind_low@9:4.6^.5", b["no"] + .3, .4, 0)]
    ev += [("W_Ravager_step1^.5", b["point"] + .64, .95, .1), ("C_growl_low@.3:1.0^.5", b["point"] + .64, .6, 0), ("C_rock_fall1^.55", b["point"] + .8, .45, .4)]              # behind him
    # 12 not him
    t = b["huh"]
    ev += [("W_Equip_chain1", t + .22, .35, 0), ("C_dog_growl1@.2:.62", t - .02, .45, .2), ("C_dog_whine4:.45^.9", t + .72, .5, .2)]
    ev += [(f"W_Wolf_step{1 + i % 2}", t + .62 + .14 * i, .45, .2) for i in range(3)]
    t = b["fear"]
    ev += [("C_growl_low:.9^.75", t + .02, .55, 0), ("W_Ravager_step1^.55", t + .5, .9, -.2), ("C_rock_fall1^.6", t + .54, .5, .4)]
    # ---- 54.5-56.1 nothing. his breath, a chain, an ember
    t = b["turn"]
    ev += [("W_Equip_chain1", t + .22, .16, -.1, 1), ("G_Netherrack_step2", t + .5, .3, 0, 1), ("C_man_exhale:.6^.88", t + .1, .26, 0, 1), ("C_man_gasp^.88", b["face"] + .32, .42, 0, 1), ("C_wind_low@9:2.0^.5", t, .22, 0, 1)]
    t = b["roar"]
    ev += [("C_growl_low:2.6^.7", b["red"] - .1, .8, 0), ("C_roar_rise@.95:3^.85", t - .1, 1.3, 0), ("C_roar_long@.3:2.0^.72", t + .1, 1.2, -.15), ("W_Warden_roar1@.2:1.5^.6", t + .1, 1.2, .15), ("C_rock_fall2^.5", t + .35, .5, .4), ("W_Ravager_roar1@.25:1.0^.55", t + .45, 1.0, -.1)]
    ev = [(*e, 0) if len(e) == 4 else e for e in ev]
    return sorted((e for e in ev if e[2] > .01), key=lambda e: e[1])


def audio():
    n = int(B["DUR"] * SR)
    bus = np.zeros((2, n + 14 * SR, 2))
    for name, t, g, p, inner in plan():
        x, i = get(name), max(0, int((t - .008) * SR))
        bus[inner, i:i + len(x), 0] += x * g * min(1, 1 - p * .7)
        bus[inner, i:i + len(x), 1] += x * g * min(1, 1 + p * .7)
    fx, own = bus[0, :n], bus[1, :n]
    m, _ = sf.read(os.path.join(BUILD, "score.wav"))
    m = np.pad(m, ((0, max(0, n - len(m))), (0, 0)))[:n]
    T = np.arange(n) / SR

    def cave(x, t0):
        """the Nether answers: a dark two-second echo, made from filtered noise"""
        rng, k = np.random.default_rng(5), int(2.2 * SR)
        ir = rng.standard_normal((k, 2)) * np.exp(-np.arange(k) / SR * 3.1)[:, None]
        ir = sosfiltfilt(butter(2, [140, 2300], "band", fs=SR, output="sos"), ir, axis=0)
        ir[:int(.025 * SR)] = 0
        ir /= np.sqrt((ir ** 2).sum(0))
        y = x * (T >= t0)[:, None]
        return x + .3 * np.stack([fftconvolve(y[:, c], ir[:, c])[:n] for c in (0, 1)], 1)
    fx = cave(fx, B["vista"])
    # he has her hand: the world goes under water, only his heart, his breath and the pull are left
    a, z = B["grab"] + .36, B["apart"] + .5
    k = np.interp(T, [a - .1, a + .12, z - .02, z], [0, 1, 1, 0])[:, None]
    for x, dull, gain in ((m, 560, .4), (fx, 480, .36)):
        x += k * (sosfiltfilt(butter(2, dull, fs=SR, output="sos"), x, axis=0) * gain - x)
    w = int(.03 * SR)

    def hole(x, a, z, keep=0.0, back=.03, out=.03):
        """a real cut: out in 30 ms, back in 30 ms"""
        a, z, o, w = int(a * SR), min(n, int(z * SR)), int(out * SR), int(back * SR)
        x[max(0, a - o):a] *= np.linspace(1, keep, a - max(0, a - o))[:, None]
        x[a:z] *= keep
        if z < n:
            e = min(n, z + w)
            x[z:e] *= np.linspace(keep, 1, w)[:e - z, None]
    hole(m, 1.70, 1.985)
    hole(fx, 1.70, 1.985)                                                       # the grip lost, the first time: her breath is all there is
    own[int(1.985 * SR):int(2.1 * SR)] *= np.linspace(1, 0, int(2.1 * SR) - int(1.985 * SR))[:, None]
    hole(m, 14.52, 15.9, 0, .3, .12)                                            # the lantern flickers, the tune is not allowed to finish
    hole(m, B["apart"] + .5, 27.2)
    hole(fx, B["apart"] + .5, B["gone"] - .06)                                  # the grip lost, the second time
    hole(own, B["apart"] + .56, B["gone"] + .1)
    hole(m, B["pic"] + .02, B["fist"] - .02, 0, .1, .5)                         # the picture
    hole(fx, B["pic"] + .15, B["fist"] - .1, .4, .3, .3)
    hole(m, B["turn"], B["roar"] - .06, 0, .02, .05)                            # he turns round
    hole(fx, B["turn"] + .06, B["red"] - .1, .1, .1, .12)
    act = np.abs(m).max(1) > .004                                # ride the fader: quiet scenes must still be heard on a phone
    e = np.sqrt(np.convolve((m ** 2).mean(1)[::480], np.ones(180) / 180, "same") + 1e-9)
    ref = np.percentile(e, 80)
    ride = np.clip((ref / np.maximum(e, ref * .02)) ** .68, .75, 2.8)
    ride = np.where(e < ref * .01, 1.0, ride)
    m *= np.interp(np.arange(len(m)), np.arange(len(ride)) * 480, ride)[:, None]
    m *= 10 ** ((-19.5 - 20 * np.log10(np.sqrt((m[act] ** 2).mean()))) / 20)
    db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
    print("music over effects, dB per 5 s:", [round(db(m[i:i + 5 * SR]) - db((fx + own)[i:i + 5 * SR] * FX)) for i in range(0, n, 5 * SR)])
    mix = m + (fx + own) * FX
    v = np.interp(T, [0, B["roar"], B["roar"] + .5, B["DUR"]], [1, 1, 1.25, 1.6])[:, None]          # it only gets louder, and then the picture is cut
    mix = mix * v
    mix[-int(.012 * SR):] *= np.linspace(1, 0, int(.012 * SR))[:, None]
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


def final():
    o = os.path.join(ROOT, "output", NAME + ".mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(BUILD, "video_silent.mp4"), "-i", os.path.join(BUILD, "mix.wav"), "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", o], check=True)
    print(o, os.path.getsize(o) // 1024 // 1024, "MB")


if __name__ == "__main__":
    audio() if sys.argv[1] == "audio" else final()
