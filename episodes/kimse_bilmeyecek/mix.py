"""Kimse Bilmeyecek ep. 1 audio: the voice lines on the timeline, a synthesized drama underscore (piano, strings,
music box in the flashback), light SFX (tea pour, rain, door latch, glass shatter, bracelet clink, clock) -> -14 LUFS.

User rules kept: the voice is never turned down and never pitch-shifted; no boom/thud/whoosh/rip; the music never
stops (dips only).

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


def score(n):
    x = np.zeros(n)
    S, E, WI = R.S, R.E, R.WI
    sh = {k: s for k, s in enumerate(R.SHOTS)}
    T = lambda k: sh[k]["t0"]

    def chord_bed(t0, t1, chords, step, bright=0.3, oct_=0, gain=1.0):
        t = t0
        k = 0
        while t < t1 - 0.05:
            d = min(step, t1 - t) + 0.9
            au.add(x, strings([m + oct_ for m in chords[k % len(chords)]], d, bright, att=0.5, rel=0.9) * gain, t)
            t += step
            k += 1

    def arps(t0, t1, chords, step, beat, vel=0.32, up=12):
        t, k = t0, 0
        while t < t1 - 0.05:
            ch = chords[(k // 4) % len(chords)]
            pat = (ch[0] + up, ch[1] + up, ch[2] + up, ch[1] + up)
            au.add(x, piano(pat[k % 4], 2.2, vel * (1.0 if k % 4 == 0 else 0.8)), t)
            if k % 4 == 0:
                au.add(x, piano(ch[0] - 12, 3.0, vel * 0.9), t)
            t += beat
            k += 1

    # A: morning, the tea (0 -> title)
    t_title = T(4)
    chord_bed(0.0, t_title, [AM, F, C, E_], 2.4, 0.25)
    arps(0.0, t_title, [AM, F, C, E_], 2.4, 0.6, 0.30)
    # title: swell and one low note under the name
    au.add(x, strings([45, 52, 57, 64], 2.2, 0.45, att=0.6, rel=1.2) * 1.0, t_title - 0.3)
    au.add(x, summ(piano(33, 4.0, 0.75), piano(45, 4.0, 0.55), piano(76, 3.0, 0.35)) * 0.7, t_title + 0.05)
    # B: flashback, music box over a low pad (22 yıl önce)
    t_fb, t_now = T(5), T(8)
    chord_bed(t_fb, t_now, [AM, DM, AM, E_], 2.2, 0.18, -12, 1.4)
    mel = [81, 84, 83, 76, 77, 76, 74, 72, 71, 72, 76, 69]
    for k, m in enumerate(mel):
        tt = t_fb + 0.15 + k * 0.72
        if tt < t_now - 0.3:
            au.add(x, musicbox(m, 1.8, 1.1), tt)
    # C: the accusation: dark pad + a cello ostinato that grows until the glass breaks
    t_glass = T(17)
    chord_bed(t_now, t_glass + 1.0, [AM, DM, AM, E_], 2.5, 0.22, 0, 1.0)
    beat = 60 / 104 / 2
    t, k = R.S("bilezik") - 0.2, 0
    while t < t_glass - 0.02:
        u = (t - R.S("bilezik")) / (t_glass - R.S("bilezik"))
        root = 45 if (k // 16) % 2 == 0 else 46 if t > R.S("kural") else 45
        au.add(x, cello(root if k % 2 == 0 else root + 12, 0.26, 0.35 + 0.55 * u), t)
        t += beat
        k += 1
    au.add(x, strings([69, 70], t_glass - R.S("kural"), 0.55, att=1.2, rel=0.2) * 0.9, R.S("kural"))  # tremolo-ish
    # D: hands touch, kitchen: tender piano
    t_d, t_e = T(18), T(22)
    chord_bed(t_glass + 0.4, R.S("yasiyor"), [F, C, G, AM], 2.6, 0.3, 0, 0.9)
    arps(t_d + 0.2, R.S("yasiyor"), [F, C, G, AM], 2.6, 0.65, 0.26)
    chord_bed(R.S("yasiyor") - 0.2, t_e, [DM, E_], 2.2, 0.2, 0, 1.0)
    for k, m in enumerate((76, 74, 72, 71)):
        au.add(x, piano(m, 2.6, 0.3), R.S("yasiyor") + 0.4 + k * 1.05)
    # E: the bracelet / the lie: drone + slow low pulse + a thin dissonant line
    t_f = T(29)
    au.add(x, drone(33, t_f - t_e + 1.0), t_e)
    au.add(x, strings([81, 82], t_f - t_e, 0.5, att=2.0, rel=0.6) * 0.6, t_e)
    t = t_e + 0.05
    while t < t_f - 0.2:
        au.add(x, summ(piano(33, 2.0, 0.45), piano(45, 2.0, 0.25)), t)
        t += 1.6
    au.add(x, summ(piano(57, 3.0, 0.4), piano(60, 3.0, 0.3), piano(64, 3.0, 0.3)), R.S("ayse") - 0.05)
    # F: the corridor: dark pad, ostinato back and faster, a swell on "Nazlı'nın kızı"
    t_reveal = T(31)
    chord_bed(t_f, t_reveal, [DM, BB, DM, E_], 2.0, 0.25, -12, 1.0)
    t, k = t_f, 0
    while t < t_reveal - 0.02:
        u = (t - t_f) / (t_reveal - t_f)
        au.add(x, cello(38 if k % 2 == 0 else 50, 0.2, 0.35 + 0.5 * u), t)
        t += 60 / 120 / 2
        k += 1
    au.add(x, strings([45, 52, 57, 60, 64], 3.5, 0.5, att=0.15, rel=2.0) * 1.3, t_reveal - 0.05)
    au.add(x, summ(piano(33, 4.5, 0.8), piano(45, 4.5, 0.6), piano(57, 4.0, 0.4)), t_reveal - 0.02)
    # final thought + end card: the morning theme once more, alone, then the last chord
    t_fin, t_end = T(32), T(33)
    chord_bed(t_fin, R.DUR, [AM, F, AM], 2.4, 0.18, 0, 0.8)
    for k, m in enumerate((76, 74, 72, 71, 69)):
        au.add(x, piano(m, 3.0, 0.32), t_fin + 0.6 + k * 0.85)
    au.add(x, summ(piano(45, 4.0, 0.6), piano(64, 4.0, 0.35), piano(69, 4.0, 0.35), piano(72, 4.0, 0.35)), t_end + 0.1)
    return x


# ------------------------------------------------------------------ sfx
def sfx_pour(d=1.9):
    t = au.t_arr(d)
    rng = np.random.default_rng(5)
    am = np.interp(t, np.linspace(0, d, int(d * 40)), rng.random(int(d * 40)))
    x = au.bp(au.noise(d, 61), 500, 2600) * (0.55 + 0.45 * am)
    x += au.bp(au.noise(d, 62), 1800, 5000) * 0.3
    e = np.minimum(np.clip(t / 0.12, 0, 1), np.clip((d - t) / 0.35, 0, 1))
    return x * e


def sfx_rain(d):
    t = au.t_arr(d)
    x = au.bp(au.noise(d, 71), 700, 6000) * 0.5 + au.lp(au.noise(d, 72), 500) * 0.4
    rng = np.random.default_rng(73)
    for k in range(int(d * 14)):
        tt = rng.random() * d
        dd = 0.03
        au_t = au.t_arr(dd)
        au.add(x, np.sin(2 * np.pi * (2500 + 2500 * rng.random()) * au_t) * np.exp(-au_t * 140) * 0.25, tt)
    e = np.minimum(np.clip(t / 0.6, 0, 1), np.clip((d - t) / 0.4, 0, 1))
    return x * e


def sfx_latch():
    d = 0.2
    t = au.t_arr(d)
    x = au.bp(au.noise(d, 81), 1800, 7000) * np.exp(-t * 120)
    x += (np.sin(2 * np.pi * 2300 * t) + 0.5 * np.sin(2 * np.pi * 3550 * t)) * np.exp(-t * 40) * 0.25
    au.add(x, au.bp(au.noise(0.03, 82), 2000, 6000) * 0.6, 0.07)
    return au.hp(x, 600)


def sfx_clink(seed=0):
    d = 0.6
    t = au.t_arr(d)
    rng = np.random.default_rng(seed)
    x = np.zeros_like(t)
    for f in (2780, 4130, 6320, 8150):
        f *= 1 + 0.02 * rng.standard_normal()
        x += np.sin(2 * np.pi * f * t) * np.exp(-t * (6 + f / 900))
    return x * 0.3


def sfx_tick():
    d = 0.05
    t = au.t_arr(d)
    return au.hp(au.bp(au.noise(d, 91), 2000, 6000) * np.exp(-t * 200), 1500) * 0.6


def effects(n):
    fx = np.zeros(n)
    sh = R.SHOTS
    au.add(fx, sfx_pour(sh[1]["t1"] - sh[1]["t0"] - 0.1) * 0.16, sh[1]["t0"] + 0.05)
    au.add(fx, sfx_rain(sh[8]["t0"] - sh[5]["t0"] + 0.3) * 0.1, sh[5]["t0"])
    au.add(fx, sfx_rain(sh[8]["t0"] - sh[6]["t0"]) * 0.08, sh[6]["t0"])  # heavier outside
    au.add(fx, sfx_latch() * 0.35, sh[7]["t1"] - 0.35)
    au.add(fx, sfx_shatter() * 0.55, sh[17]["t0"] + 0.03)
    t = sh[22]["t0"] + 0.05
    for k, g in enumerate((0.3, 0.16, 0.08)):
        au.add(fx, sfx_clink(k) * g, t + (0, 0.17, 0.29)[k])
    au.add(fx, sfx_clink(5) * 0.18, sh[10]["t0"] + 0.1)  # the bracelet on her wrist
    t = sh[29]["t0"]
    while t < sh[31]["t0"] - 0.1:
        au.add(fx, sfx_tick() * 0.12, t)
        t += 1.0
    return fx


# ------------------------------------------------------------------ mix
def voice(n):
    v = np.zeros(n)
    for e in R.TL["lines"]:
        x = tts.read_wav(os.path.join(BUILD, "lines", f"{e['id']}.wav"))
        x = signal.resample_poly(x, SR // 24000, 1) if SR != 24000 else x
        au.add(v, x, e["start"])
    a, b = os.path.join(BUILD, "voice_raw.wav"), os.path.join(BUILD, "voice_polished.wav")
    sf.write(a, v.astype(np.float32), SR)
    chain = ("highpass=f=75,equalizer=f=250:t=q:w=1.0:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=2.5,"
             "acompressor=threshold=-24dB:ratio=2.5:attack=6:release=120:makeup=2,"
             "aecho=0.8:0.5:38|61:0.08|0.05")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a, "-af", chain, "-ar", str(SR), b], check=True)
    y = sf.read(b)[0]
    return np.pad(y, (0, max(0, n - len(y))))[:n]


def rms_db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)


def lufs(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return float(r[r.rindex("I:"):].split()[1])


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
    # dip (not stop) right after the glass breaks, so the shatter rings out
    t = np.arange(n) / SR
    tg = R.SHOTS[17]["t0"]
    dip = 1 - 0.55 * np.clip(np.minimum((t - tg) / 0.05 + 1, (tg + 0.9 - t) / 0.4 + 1), 0, 1)
    fade = np.clip((R.DUR - t) / 1.0, 0, 1)
    fx = effects(n)
    fx *= 10 ** ((vdb - 9.0 - rms_db(fx[np.abs(fx) > 1e-4])) / 20)
    mix = v + m * duck * dip * fade + fx * fade
    raw = os.path.join(BUILD, "mix_raw.wav")
    out = os.path.join(BUILD, "mix.wav")
    sf.write(raw, mix.astype(np.float32), SR)
    gain = TARGET - lufs(raw)
    for _ in range(3):
        af = f"volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.89:attack=1:release=60:level=disabled,aresample=48000"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", af, "-ar", "48000", out], check=True)
        err = TARGET - lufs(out)
        if abs(err) < 0.2:
            break
        gain += err
    print(out, f"{lufs(out):.1f} LUFS")
    # stems for checks
    sf.write(os.path.join(BUILD, "stem_music.wav"), (m * duck * dip * fade).astype(np.float32), SR)
    sf.write(os.path.join(BUILD, "stem_voice.wav"), v.astype(np.float32), SR)
    return out


def final():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(BUILD, "video.mp4"),
                    "-i", os.path.join(BUILD, "mix.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow",
                    "-crf", "27", "-tune", "film", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", OUT], check=True)
    print(OUT)


if __name__ == "__main__":
    import sys
    build()
    if "nomux" not in sys.argv:
        final()
