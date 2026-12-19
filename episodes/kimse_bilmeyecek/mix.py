"""Kimse Bilmeyecek ep. 1 audio: the voice lines on the timeline, a synthesized drama underscore (piano, strings,
music box in the flashback), light SFX (tea pour, rain, door latch, glass shatter, bracelet clink, clock) -> -14 LUFS.

User rules kept: the voice is never turned down and never pitch-shifted; no boom/thud/whoosh/rip.
v2 (Dec 19, GPT review the user forwarded): pour and rain -12 dB, no high pings/squeaks, softer bracelet metal,
no high tension strings, the glass on the cut, inner voice and the mother's memory with a little room, and one
deliberate music cut + silence before Nermin's reveal (the user's brief asked for it this time).

usage: python -m episodes.kimse_bilmeyecek.mix         -> build/kimse_bilmeyecek/mix.wav + output mp4
"""
import json
import os
import subprocess

import numpy as np
import soundfile as sf
from scipy import signal

from cinecode import audio as au
from cinecode import tts
from episodes.favorite_child.mix import sfx_shatter
from episodes.kimse_bilmeyecek import render as R

ROOT = R.ROOT
BUILD = R.BUILD
OUT = os.path.join(ROOT, "output", "Kimse_Bilmeyecek_1_Bolum.mp4")
SR = au.SR
TARGET = -14.0
mf = au.midi_f


# ------------------------------------------------------------------ instruments
def piano(m, d=3.0, vel=0.6):
    t = au.t_arr(d)
    f = mf(m)
    x = np.zeros_like(t)
    life = 1.6 * (220 / f) ** 0.35
    for n in range(1, 9):
        fn = n * f * np.sqrt(1 + 0.0004 * n * n)
        if fn > 9000:
            break
        a = (1 / n ** 1.15) * (0.55 + 0.45 * vel) ** (n - 1)
        for det in (0.0, 0.0007):
            x += a * np.sin(2 * np.pi * fn * (1 + det) * t) * np.exp(-t * (1 + 0.55 * n) / life)
    x *= np.clip(t / 0.004, 0, 1)
    h = au.bp(au.noise(0.03, int(m)), 900, 4000) * np.exp(-au.t_arr(0.03) * 150) * 0.04
    x[: len(h)] += h
    return au.fade(x * vel * 0.22, 0.002, 0.25)


def summ(*xs):
    n = max(len(x) for x in xs)
    return sum(np.pad(x, (0, n - len(x))) for x in xs)


def strings(ms, d, bright=0.35, att=0.8, rel=1.0):
    t = au.t_arr(d)
    x = np.zeros_like(t)
    for m in ms:
        for k, det in enumerate((-0.09, -0.03, 0.04, 0.1)):
            f = mf(m) * 2 ** (det / 12) * (1 + 0.0025 * np.sin(2 * np.pi * (4.6 + k * 0.3) * t + k))
            ph = np.cumsum(f) / SR
            x += 2 * (ph % 1) - 1
    x = au.lp(x, 500 + 2200 * bright, 2)
    e = np.minimum(np.clip(t / att, 0, 1), np.clip((d - t) / rel, 0, 1))
    return x * e * 0.05 / max(1, len(ms)) ** 0.5


def cello(m, d=0.26, vel=0.7):
    t = au.t_arr(d)
    f = mf(m)
    x = 2 * ((f * t) % 1) - 1 + 0.6 * (2 * ((f * 1.003 * t) % 1) - 1)
    x = au.lp(x, 700 + 600 * vel, 2)
    e = np.minimum(np.clip(t / 0.02, 0, 1), np.exp(-t * 6)) * np.clip((d - t) / 0.05, 0, 1)
    return x * e * vel * 0.12


def musicbox(m, d=1.6, vel=0.5):
    t = au.t_arr(d)
    f = mf(m)
    x = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t * 6)
         + 0.15 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 12))
    return au.fade(x * np.exp(-t * 2.2) * vel * 0.12, 0.001, 0.1)


def drone(m, d):
    t = au.t_arr(d)
    x = np.sin(2 * np.pi * mf(m) * t) + 0.4 * np.sin(2 * np.pi * mf(m + 12) * t + 0.3)
    x += au.lp(au.noise(d, 77), 220, 2) * 2.0
    e = np.minimum(np.clip(t / 1.5, 0, 1), np.clip((d - t) / 1.5, 0, 1))
    return x * e * 0.05


# ------------------------------------------------------------------ score
AM, F, C, G, E_, DM, BB = (57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62), (52, 56, 59), (50, 53, 57), (46, 50, 53)


def SH(p, n=0, card=None):
    """n-th shot of a panel (or a card) -> the shot dict."""
    return [s for s in R.SHOTS if (s["p"] == p and not card and not s.get("card")) or (card and s.get("card") == card)][n]


def cut_time():
    return R.E("tanima") + 0.05


def score(n):
    x = np.zeros(n)
    S, E = R.S, R.E

    def chord_bed(t0, t1, chords, step, bright=0.3, oct_=0, gain=1.0):
        t, k = t0, 0
        while t < t1 - 0.05:
            d = min(step, t1 - t) + 0.9
            au.add(x, strings([m + oct_ for m in chords[k % len(chords)]], d, bright, att=0.5, rel=0.9) * gain, t)
            t += step
            k += 1

    def arps(t0, t1, chords, beat, vel=0.32, up=12):
        t, k = t0, 0
        while t < t1 - 0.05:
            ch = chords[(k // 4) % len(chords)]
            pat = (ch[0] + up, ch[1] + up, ch[2] + up, ch[1] + up)
            au.add(x, piano(pat[k % 4], 2.2, vel * (1.0 if k % 4 == 0 else 0.8)), t)
            if k % 4 == 0:
                au.add(x, piano(ch[0] - 12, 3.0, vel * 0.9), t)
            t += beat
            k += 1

    # A: morning, the tea
    t_title = SH("8b", card="title")["t0"]
    chord_bed(0.0, t_title, [AM, F, C, E_], 2.4, 0.25)
    arps(0.0, t_title, [AM, F, C, E_], 0.6, 0.30)
    au.add(x, strings([45, 52, 57, 64], 2.2, 0.4, att=0.6, rel=1.2), t_title - 0.3)
    au.add(x, summ(piano(33, 4.0, 0.6), piano(45, 4.0, 0.45), piano(76, 3.0, 0.25)) * 0.7, t_title + 0.05)
    # B: 22 years ago: a soft music box, one octave lower than v1 (no high pings), over a low bed
    t_fb, t_now = SH("2a")["t0"], SH("2d")["t0"]
    chord_bed(t_fb, t_now, [AM, DM, AM, E_], 2.2, 0.18, -12, 1.4)
    mel = [69, 72, 71, 64, 65, 64, 62, 60, 59, 60, 64, 57]
    for k, m in enumerate(mel):
        tt = t_fb + 0.15 + k * 0.72
        if tt < t_now - 0.3:
            au.add(x, au.lp(musicbox(m, 1.8, 1.1), 2500), tt)
    # C: the accusation: dark pad + a cello ostinato that grows until the glass breaks (no high strings)
    t_glass = SH("4d")["t0"]
    chord_bed(t_now, t_glass + 1.0, [AM, DM, AM, E_], 2.5, 0.22, 0, 1.0)
    beat = 60 / 104 / 2
    t, k = S("bilezik") - 0.2, 0
    while t < t_glass - 0.02:
        u = (t - S("bilezik")) / (t_glass - S("bilezik"))
        root = 46 if t > S("kural") and (k // 8) % 2 else 45
        au.add(x, cello(root if k % 2 == 0 else root + 12, 0.26, 0.35 + 0.55 * u), t)
        t += beat
        k += 1
    au.add(x, strings([45, 46], t_glass - S("kural"), 0.35, att=0.8, rel=0.2) * 1.2, S("kural"))  # low, not shrill
    # D: hands, eyes, the kitchen: tender piano
    t_d = t_glass + 0.4
    chord_bed(t_d, S("yasiyor"), [F, C, G, AM], 2.6, 0.3, 0, 0.9)
    arps(t_d + 0.2, S("yasiyor"), [F, C, G, AM], 0.65, 0.26)
    t_e = SH("10c")["t0"]
    chord_bed(S("yasiyor") - 0.2, t_e + 0.4, [DM, E_], 2.2, 0.2, 0, 1.0)
    for k, m in enumerate((76, 74, 72, 71)):
        au.add(x, piano(m, 2.6, 0.28), S("yasiyor") + 0.4 + k * 1.05)
    # E: the bracelet on the table, the lie: low drone + a slow low piano pulse + low cello lines (no high tension)
    t_mem, t_bridge = SH("11d")["t0"], SH("10d")["t0"]
    au.add(x, drone(33, t_bridge - t_e + 1.0), t_e)
    t = t_e + 0.05
    while t < t_mem - 0.2:
        au.add(x, summ(piano(33, 2.0, 0.42), piano(45, 2.0, 0.22)), t)
        t += 1.6
    for k, m in enumerate((52, 50, 48)):
        au.add(x, strings([m], 1.8, 0.2, att=0.4, rel=0.8) * 1.3, S("kolundan") + k * 1.7)
    for k, m in enumerate((57, 60, 59, 52)):   # the mother's warning: the flashback music box, once, softly
        au.add(x, au.lp(musicbox(m, 1.8, 0.9), 2200), t_mem + 0.1 + k * 0.7)
    au.add(x, summ(piano(57, 3.0, 0.35), piano(60, 3.0, 0.28), piano(64, 3.0, 0.28)), S("ayse") - 0.05)
    chord_bed(S("korku") - 0.2, t_bridge + 0.3, [DM, E_], 1.6, 0.2, -12, 1.0)
    # F: night, the corridor: the morning theme alone, then dark pad and a faster ostinato... then a hard cut
    t_walk, t_cut = SH("12a")["t0"], cut_time()
    for k, m in enumerate((76, 74, 72, 71, 69)):
        au.add(x, piano(m, 2.6, 0.3), t_bridge + 0.2 + k * 0.62)
    chord_bed(t_bridge + 0.2, t_cut, [DM, BB, DM, E_], 2.0, 0.25, -12, 1.0)
    t, k = t_walk - 0.6, 0
    while t < t_cut - 0.05:
        u = (t - t_walk) / (t_cut - t_walk)
        au.add(x, cello(38 if k % 2 == 0 else 50, 0.2, 0.35 + 0.5 * max(0, u)), t)
        t += 60 / 120 / 2
        k += 1
    i = int(t_cut * SR)
    fo = int(0.03 * SR)
    x[i:i + fo] *= np.linspace(1, 0, fo)
    x[i + fo:] = 0
    # G: after the silence: a very low drone under Nermin; the hit on the cut to black; the end card theme
    t_back = R.S("kandir") - 0.2
    t_black, t_end = SH("12d", card="black")["t0"], SH("8d", card="end")["t0"]
    au.add(x, drone(33, t_black - t_back + 0.3) * 0.8, t_back)
    au.add(x, strings([45, 52, 57], t_black - R.S("kizi") + 0.2, 0.3, att=0.6, rel=0.15) * 1.3, R.S("kizi") - 0.3)
    au.add(x, summ(piano(21, 5.0, 0.9), piano(33, 5.0, 0.8), piano(40, 4.0, 0.5), piano(45, 4.0, 0.45)), t_black)
    au.add(x, strings([33, 45, 52, 57], 2.6, 0.35, att=0.05, rel=1.8) * 1.6, t_black)
    chord_bed(t_end, R.DUR, [AM, F, AM], 2.4, 0.18, 0, 0.8)
    for k, m in enumerate((76, 74, 72, 71, 69)):
        au.add(x, piano(m, 3.0, 0.3), t_end + 0.3 + k * 0.5)
    return x


# ------------------------------------------------------------------ sfx
def sfx_pour(d=1.9):
    t = au.t_arr(d)
    rng = np.random.default_rng(5)
    am = np.interp(t, np.linspace(0, d, int(d * 40)), rng.random(int(d * 40)))
    x = au.bp(au.noise(d, 61), 400, 2200) * (0.55 + 0.45 * am)
    e = np.minimum(np.clip(t / 0.12, 0, 1), np.clip((d - t) / 0.35, 0, 1))
    return x * e


def sfx_rain(d):
    """Soft steady rain, nothing above ~4.5 kHz and no droplet pings (v1's pings read as a squeak)."""
    t = au.t_arr(d)
    x = au.bp(au.noise(d, 71), 500, 4500) * 0.5 + au.lp(au.noise(d, 72), 400) * 0.4
    e = np.minimum(np.clip(t / 0.6, 0, 1), np.clip((d - t) / 0.4, 0, 1))
    return x * e


def sfx_latch():
    d = 0.2
    t = au.t_arr(d)
    x = au.bp(au.noise(d, 81), 1500, 5000) * np.exp(-t * 120)
    x += (np.sin(2 * np.pi * 1400 * t) + 0.5 * np.sin(2 * np.pi * 2150 * t)) * np.exp(-t * 45) * 0.2
    au.add(x, au.bp(au.noise(0.03, 82), 1500, 4500) * 0.5, 0.07)
    return au.hp(x, 400)


def sfx_metal(seed=0, d=0.45):
    """A small gold bangle touching wood/cloth: short, low-ish partials, quickly damped (v1 rang like a bell)."""
    t = au.t_arr(d)
    rng = np.random.default_rng(seed)
    x = np.zeros_like(t)
    for f, a in ((1320, 1.0), (2090, 0.6), (3170, 0.35)):
        f *= 1 + 0.03 * rng.standard_normal()
        x += a * np.sin(2 * np.pi * f * t) * np.exp(-t * (14 + f / 300))
    tick = au.bp(au.noise(0.02, 90 + seed), 1500, 4000) * np.exp(-au.t_arr(0.02) * 200) * 0.3
    x[: len(tick)] += tick
    return x * 0.3


def sfx_slide():
    d = 0.3
    t = au.t_arr(d)
    return au.bp(au.noise(d, 93), 1200, 3500) * np.sin(np.pi * t / d) * 0.25


def sfx_porcelain(seed=0):
    d = 0.3
    t = au.t_arr(d)
    f = 2400 + 300 * seed
    return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.3 * t)) * np.exp(-t * 30) * 0.2


def sfx_step(seed=0, heel=False):
    d = 0.12
    t = au.t_arr(d)
    if heel:
        x = au.bp(au.noise(d, 100 + seed), 900, 3500) * np.exp(-t * 70) + np.sin(2 * np.pi * 420 * t) * np.exp(-t * 60) * 0.3
    else:
        x = au.bp(au.noise(d, 120 + seed), 250, 1500) * np.exp(-t * 45)
    return x


def sfx_tick():
    d = 0.04
    t = au.t_arr(d)
    return au.bp(au.noise(d, 91), 1500, 4000) * np.exp(-t * 220) * 0.6


def effects(n):
    fx = np.zeros(n)
    tea = SH("1c")
    au.add(fx, sfx_pour(tea["t1"] - tea["t0"] - 0.1) * 0.04, tea["t0"] + 0.05)        # v1 0.16: -12 dB
    wide = SH("13d")["t0"]
    for k, dt in enumerate((0.3, 1.1)):
        au.add(fx, sfx_porcelain(k) * 0.08, wide + dt)
    t0, t1 = SH("2a")["t0"], SH("2d")["t0"]
    au.add(fx, sfx_rain(t1 - t0 + 0.3) * 0.025, t0)                                  # v1 0.1: -12 dB
    au.add(fx, sfx_rain(t1 - SH("2b")["t0"]) * 0.02, SH("2b")["t0"])
    au.add(fx, sfx_latch() * 0.3, SH("2c")["t1"] - 0.35)
    au.add(fx, sfx_metal(1) * 0.12, SH("3b")["t0"] + 0.15)                            # the bangle on the tray
    pull = SH("10b")["t0"]
    au.add(fx, sfx_slide(), pull + 0.05)
    au.add(fx, sfx_metal(2) * 0.12, pull + 0.3)
    au.add(fx, sfx_shatter() * 0.5, SH("4d")["t0"])                                  # exactly on the cut
    drop = SH("10c")["t0"]
    for k, (dt, g) in enumerate(((0.12, 0.2), (0.26, 0.1), (0.36, 0.05))):            # dropped on the cloth
        au.add(fx, sfx_metal(3 + k) * g, drop + dt)
    au.add(fx, sfx_metal(7) * 0.08, SH("10d")["t0"] + 0.35)                           # she takes it back
    w = SH("13b")
    t = w["t0"] + 0.15
    while t < w["t1"]:
        au.add(fx, sfx_step(int(t * 10) % 5) * 0.12, t)
        t += 0.62
    w = SH("12a")
    t = w["t0"] + 0.1
    while t < w["t1"]:
        au.add(fx, sfx_step(int(t * 10) % 5, heel=True) * 0.16, t)
        t += 0.58
    t = SH("13b")["t0"]
    while t < SH("12d", card="black")["t0"] - 0.1:
        au.add(fx, sfx_tick() * 0.1, t)
        t += 1.0
    return fx


# ------------------------------------------------------------------ mix
ROOM = {"ZEHRA_IC": "aecho=0.85:0.6:40|75:0.16|0.09",          # inner voice: close, a little room
        "NAZLI": "highpass=f=160,lowpass=f=6000,aecho=0.8:0.7:70|140|210:0.28|0.18|0.1"}   # a memory


def voice(n):
    v = np.zeros(n)
    for e in R.TL["lines"]:
        path = os.path.join(BUILD, "lines", f"{e['id']}.wav")
        if e["speaker"] in ROOM:
            fx_path = os.path.join(BUILD, "lines", f"{e['id']}_room.wav")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-af", ROOM[e["speaker"]] + ",apad=pad_dur=0.4",
                            fx_path], check=True)
            path = fx_path
        x = tts.read_wav(path)
        x = signal.resample_poly(x, SR // 24000, 1) if SR != 24000 else x
        au.add(v, x, e["start"])
    a, b = os.path.join(BUILD, "voice_raw.wav"), os.path.join(BUILD, "voice_polished.wav")
    sf.write(a, v.astype(np.float32), SR)
    chain = ("highpass=f=75,equalizer=f=250:t=q:w=1.0:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=2.5,"
             "acompressor=threshold=-24dB:ratio=2.5:attack=6:release=120:makeup=2")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a, "-af", chain, "-ar", str(SR), b], check=True)
    y = sf.read(b)[0]
    return np.pad(y, (0, max(0, n - len(y))))[:n]


def rms_db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)


def lufs(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    i = float(r[r.rindex("I:"):].split()[1])
    tp = float(r[r.rindex("Peak:"):].split()[1])
    return i, tp


def build():
    n = int(R.DUR * SR)
    v = voice(n)
    act = np.abs(v) > 0.02
    vdb = rms_db(v[act])
    m = score(n)
    m *= 10 ** ((vdb - 9.0 - rms_db(m[m != 0])) / 20)
    env = au.envelope_follow(v, 0.03, 0.4)
    env = np.pad(env, (0, max(0, n - len(env))))[:n]
    duck = 1 - 0.4 * np.clip(env / (np.percentile(env[act[:len(env)]], 60) + 1e-9), 0, 1)
    t = np.arange(n) / SR
    tg = SH("4d")["t0"]
    dip = 1 - 0.55 * np.clip(np.minimum((t - tg) / 0.05 + 1, (tg + 0.9 - t) / 0.4 + 1), 0, 1)
    fade = np.clip((R.DUR - t) / 1.0, 0, 1)
    fx = effects(n)
    fx *= 10 ** ((vdb - 12.0 - rms_db(fx[np.abs(fx) > 1e-4])) / 20)
    mus = m * duck * dip * fade
    mix = v + mus + fx * fade
    raw = os.path.join(BUILD, "mix_raw.wav")
    out = os.path.join(BUILD, "mix.wav")
    sf.write(raw, np.stack([mix, mix], 1).astype(np.float32), SR)
    gain = TARGET - lufs(raw)[0]
    for _ in range(3):
        af = (f"volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.84:attack=1:release=60:level=disabled,"
              "aresample=48000")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", af, "-ar", "48000", out], check=True)
        err = TARGET - lufs(out)[0]
        if abs(err) < 0.2:
            break
        gain += err
    i, tp = lufs(out)
    print(out, f"{i:.1f} LUFS, true peak {tp:.1f} dBTP")
    sf.write(os.path.join(BUILD, "stem_music.wav"), mus.astype(np.float32), SR)
    sf.write(os.path.join(BUILD, "stem_voice.wav"), v.astype(np.float32), SR)
    sf.write(os.path.join(BUILD, "stem_fx.wav"), (fx * fade).astype(np.float32), SR)
    return out


def final():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(BUILD, "video.mp4"),
                    "-i", os.path.join(BUILD, "mix.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                    "-preset", "slow", "-crf", "24", "-tune", "film", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", "-shortest", OUT],
                   check=True)
    print(OUT)


if __name__ == "__main__":
    import sys
    build()
    if "nomux" not in sys.argv:
        final()
