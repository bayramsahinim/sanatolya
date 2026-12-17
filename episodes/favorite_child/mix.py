"""Soundtrack for the glasses Short (copied from the Owen & Mzee mix): voice + music that follows the story (piano in the hook, a worried minor
pad when he is lost, the bouncy pluck bed from the rescue on, the warm piano bed for the ending) + SFX.

Levels follow the reference Shorts: the music/SFX floor sits ~16 dB under the speech peaks
(measured: refs 13-17 dB, our earlier chiptune mix 12 dB).

usage: python -m episodes.favorite_child.mix audio    # build/favorite_child/mix.wav + SRT
       python -m episodes.favorite_child.mix final    # mux -> output/
"""
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf
from scipy import signal

from cinecode import audio as au
from cinecode import tts
from episodes.favorite_child.script import LINES
from episodes.punch_tribute.mix import playful_bed, soft_bed
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUILD = os.path.join(ROOT, "build", "favorite_child")
OUT_DIR = os.path.join(ROOT, "output")
NAME = "Just_Needy_Favorite_Child_Short"
HOLD = 0.25  # must match render.HOLD
SR = au.SR
MUSIC_DB = 13.0   # music RMS below active speech RMS (user: a bit louder, Dec 15)
FX_BUS = 0.7
RNG = np.random.default_rng(7)

# per-effect level (peak, before the bus gain); effects sit clearly but under the voice
SFX_GAIN = {"whoosh": 0.55, "pop": 0.6, "ding": 0.4, "thud": 0.45, "boing": 0.35, "bonk": 0.75, "growl": 0.5,
            "crash_wood": 0.8, "tada": 0.6, "wah": 0.65, "rewind": 0.45, "scratch": 0.6, "clank": 0.6,
            "slide_down": 0.3, "sparkle": 0.5, "poof": 0.6, "click": 0.5, "boom": 0.45, "rip": 0.7, "gasp": 0.5, "crickets": 0.45, "cheer": 0.45,
            "beep2": 0.4, "place": 0.6, "xp": 0.6, "fuse": 0.6, "swish": 0.3, "key": 1.0,
            "freeze": 0.6, "splat": 0.8, "crack": 0.75, "fall": 0.45, "punch": 0.8, "buzz": 0.45, "fire": 0.55,
            "tick": 0.5,
            **{f"pop{k}": 0.6 for k in range(1, 8)}}


# ------------------------------------------------------------------ extra sound effects
def sfx_boom():
    """Deep cinematic 'boom' hit: pitch-dropping sine + click + noisy tail, softly saturated."""
    d = 1.3
    t = au.t_arr(d)
    f = 38 + 95 * np.exp(-t * 9)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.6)
    click = au.hp(au.noise(0.02, 3), 1500) * np.linspace(1, 0, int(0.02 * SR))
    tail = au.lp(au.noise(d, 4), 400) * np.exp(-t * 5) * 0.4
    x = body + tail
    x[: len(click)] += click * 0.6
    return au.norm(np.tanh(x * 2.2), 0.9)


def sfx_rip():
    """Paper tear: crackly band-passed noise bursts."""
    d = 0.32
    n = int(d * SR)
    x = au.bp(au.noise(d, 9), 900, 6000)
    gate = (RNG.random(n // 120 + 1) > 0.45).repeat(120)[:n]
    env = np.minimum(1, np.linspace(0, 6, n)) * np.linspace(1, 0.2, n)
    return au.norm(x * gate * env, 0.8)


def _pitch(x, ratio):
    """Pitch (and speed) up by ratio, by resampling."""
    return signal.resample(x, max(16, int(len(x) / ratio)))


def sfx_place():
    """Block placed: a dull wooden 'tok' with a little grit (our own synthesis)."""
    d = 0.16
    t = au.t_arr(d)
    thump = np.sin(2 * np.pi * (95 + 140 * np.exp(-t * 60)) * t) * np.exp(-t * 32)
    knock = au.lp(au.noise(d, 21), 1100) * np.exp(-t * 45)
    grit = au.bp(au.noise(d, 22), 2200, 5200) * np.exp(-t * 70) * 0.35
    return au.norm(thump + 0.8 * knock + grit, 0.9)


def sfx_xp():
    """Experience-orb style chime: three quick bright bell notes going up."""
    out = np.zeros(int(0.55 * SR))
    for k, m in enumerate((88, 91, 96)):
        d = 0.4
        t = au.t_arr(d)
        f = au.midi_f(m)
        x = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2.01 * f * t)) * np.exp(-t * 9)
        au.add(out, x * (0.8 + 0.1 * k), 0.065 * k)
    return au.norm(out, 0.85)


def sfx_fuse():
    """Lit fuse hiss that swells, then cuts (the boom is a separate event)."""
    d = 1.15
    n = int(d * SR)
    x = au.hp(au.noise(d, 31), 2500)
    crackle = (RNG.random(n) > 0.997) * RNG.uniform(-1, 1, n)
    env = np.linspace(0.35, 1.0, n) ** 1.5
    env[-int(0.02 * SR):] *= np.linspace(1, 0, int(0.02 * SR))
    return au.norm((x * 0.8 + crackle) * env, 0.75)


def sfx_key():
    """Mechanical keyboard clack: plastic click + low thock."""
    d = 0.09
    t = au.t_arr(d)
    click = au.bp(au.noise(d, 41), 1800, 7000) * np.exp(-t * 90)
    thock = np.sin(2 * np.pi * 260 * t) * np.exp(-t * 55)
    return au.norm(click + 0.9 * thock, 0.9)


def sfx_crack():
    """Ice crack: a few sharp bright snaps."""
    out = np.zeros(int(0.3 * SR))
    for k, (dt, f) in enumerate(((0.0, 3500), (0.05, 2600), (0.11, 4200))):
        d = 0.06
        t = au.t_arr(d)
        x = au.hp(au.noise(d, 60 + k), f) * np.exp(-t * 90)
        au.add(out, x * (1 - 0.2 * k), dt)
    return au.norm(out, 0.9)


def sfx_splat():
    """Ice ball hitting a face: wet low thump + icy crunch."""
    d = 0.35
    t = au.t_arr(d)
    thump = np.sin(2 * np.pi * (70 + 120 * np.exp(-t * 40)) * t) * np.exp(-t * 14)
    crunch = au.bp(au.noise(d, 71), 1500, 6000) * np.exp(-t * 22) * 0.6
    return au.norm(thump + crunch, 0.9)


def sfx_punch():
    d = 0.22
    t = au.t_arr(d)
    body = np.sin(2 * np.pi * (90 + 160 * np.exp(-t * 50)) * t) * np.exp(-t * 20)
    snap = au.bp(au.noise(d, 81), 800, 4000) * np.exp(-t * 60) * 0.7
    return au.norm(body + snap, 0.9)


def sfx_buzz():
    """Wrong-answer buzzer."""
    d = 0.4
    t = au.t_arr(d)
    x = np.sign(np.sin(2 * np.pi * 110 * t)) * 0.6 + np.sign(np.sin(2 * np.pi * 116 * t)) * 0.4
    x = au.lp(x, 2500) * np.minimum(1, (d - t) * 20)
    return au.norm(x, 0.8)


def sfx_fire():
    """Fire whoosh with crackles."""
    d = 0.8
    n = int(d * SR)
    t = au.t_arr(d)
    roar = au.lp(au.noise(d, 91), 900) * np.minimum(1, t * 8) * np.exp(-t * 2)
    crackle = (RNG.random(n) > 0.996) * RNG.uniform(-1, 1, n)
    return au.norm(roar + 0.7 * au.hp(crackle, 2000), 0.85)


def sfx_tick():
    d = 0.05
    t = au.t_arr(d)
    return au.norm(au.bp(au.noise(d, 99), 2500, 8000) * np.exp(-t * 120), 0.9)


LOCAL = {"key": sfx_key, "boom": sfx_boom, "rip": sfx_rip, "place": sfx_place, "xp": sfx_xp, "fuse": sfx_fuse,
         "crack": sfx_crack, "splat": sfx_splat, "punch": sfx_punch, "buzz": sfx_buzz, "fire": sfx_fire,
         "tick": sfx_tick, "fall": lambda: au.get_sfx("slide_down")}
def sfx_slice():
    """Blade through the planet: a fast swoosh with a bright metallic ring."""
    d = 0.6
    t = au.t_arr(d)
    sw = au.sfx_whoosh(0.35, 600, 5000)
    ring = (np.sin(2 * np.pi * 3150 * t) + 0.5 * np.sin(2 * np.pi * 4720 * t)) * np.exp(-t * 7) * 0.35
    out = ring.copy()
    au.add(out, sw * 0.8, 0.0)
    return au.norm(out, 0.9)


def sfx_rumble():
    """Low rising earthquake rumble for the half second before the planet bursts."""
    d = 0.55
    t = au.t_arr(d)
    x = au.lp(au.noise(d, 131), 160) * (t / d) ** 1.5 + 0.4 * np.sin(2 * np.pi * 42 * t) * (t / d)
    return au.norm(x, 0.85)


def sfx_crawl():
    """Thousands of tiny legs: dense random clicky ticks that swell and fade (~1.3 s)."""
    d = 1.3
    n = int(d * SR)
    t = au.t_arr(d)
    ticks = (RNG.random(n) > 0.985) * RNG.uniform(0.3, 1, n)
    x = au.bp(ticks, 2500, 9000) + 0.25 * au.bp(au.noise(d, 111), 3000, 8000)
    env = np.minimum(1, t * 4) * np.minimum(1, (d - t) * 3)
    return au.norm(x * env, 0.8)


def sfx_chirp():
    """Little bird: three quick up-sweeping whistles."""
    out = np.zeros(int(0.5 * SR))
    for k in range(3):
        d = 0.09
        t = au.t_arr(d)
        f = 3200 + 1800 * (t / d) + 300 * np.sin(2 * np.pi * 60 * t)
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d)
        au.add(out, x * (1 - 0.15 * k), 0.12 * k)
    return au.norm(out, 0.8)


def sfx_coin():
    """Gold coin clink: inharmonic bell partials, fast decay."""
    d = 0.5
    t = au.t_arr(d)
    x = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * dk) for f, a, dk in
            ((2950, 1.0, 9), (4120, 0.6, 12), (6230, 0.35, 16), (8010, 0.2, 20)))
    return au.norm(x, 0.85)


def sfx_coins():
    """A cascade of coins piling up (~1 s)."""
    out = np.zeros(int(1.4 * SR))
    c = sfx_coin()
    for k in range(14):
        au.add(out, _pitch(c, 2 ** (RNG.uniform(-3, 4) / 12)) * RNG.uniform(0.4, 1.0), k * 0.065 + RNG.uniform(0, 0.03))
    return au.norm(out, 0.85)


def sfx_shimmer():
    """Starry shimmer: a soft rising cloud of high bell notes."""
    out = np.zeros(int(1.6 * SR))
    for k, m in enumerate((84, 88, 91, 96, 100, 103)):
        d = 0.9
        t = au.t_arr(d)
        x = np.sin(2 * np.pi * au.midi_f(m) * t) * np.exp(-t * 4) * np.minimum(1, t * 40)
        au.add(out, x * 0.6, 0.11 * k)
    return au.norm(out, 0.7)


def sfx_key():
    """One mechanical keyboard key: short bright tick + tiny body, a different key every time."""
    d = 0.06
    t = au.t_arr(d)
    f = RNG.uniform(1800, 3200)
    tick = au.bp(au.noise(d, int(RNG.integers(1 << 30))), f, f * 2.2) * np.exp(-t * 160)
    body = np.sin(2 * np.pi * RNG.uniform(180, 260) * t) * np.exp(-t * 90) * 0.5
    return au.norm(tick + body, RNG.uniform(0.6, 1.0))


def sfx_riser():
    """0.45 s rising whoosh into a hit (noise sweep up + pitch rise)."""
    d = 0.45
    t = au.t_arr(d)
    f = 200 * (1 + 12 * (t / d) ** 2)
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.3
    x = au.bp(au.noise(d, 211), 600, 7000) * (t / d) ** 2 + tone * (t / d) ** 2
    return au.norm(x, 0.8)


def sfx_impact():
    """Big game-arrival hit: sub drop + crunchy transient + short reverb-ish tail."""
    d = 1.0
    t = au.t_arr(d)
    f = 30 + 140 * np.exp(-t * 14)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.5)
    crunch = au.bp(au.noise(d, 223), 300, 5000) * np.exp(-t * 18)
    tail = au.lp(au.noise(d, 227), 1200) * np.exp(-t * 4) * 0.25
    return au.norm(np.tanh((sub + crunch * 0.8 + tail) * 2.5), 0.95)


def sfx_hiss():
    """Tortoise hiss: a sharp breathy burst that fades (~0.7 s)."""
    d = 0.7
    t = au.t_arr(d)
    x = au.bp(au.noise(d, 301), 2500, 9000) * np.minimum(1, t * 40) * np.exp(-t * 4)
    return au.norm(x, 0.9)


def sfx_slurp():
    """Big wet lick: a quick rising filtered-noise sweep with a smack."""
    d = 0.45
    t = au.t_arr(d)
    f = 300 + 2600 * (t / d)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.3 + au.bp(au.noise(d, 311), 500, 3500)
    x *= np.sin(np.pi * t / d) ** 0.7
    smack = au.bp(au.noise(0.05, 313), 1000, 6000) * np.exp(-au.t_arr(0.05) * 80)
    au.add(x, smack, d - 0.06)
    return au.norm(x, 0.85)


def sfx_snore():
    """One cute snore: low rumble in, little whistle out (~1.2 s)."""
    d = 1.2
    t = au.t_arr(d)
    inh = au.lp(au.noise(d, 321), 300) * (1 + np.sin(2 * np.pi * 28 * t)) * np.clip(np.sin(np.pi * t / 0.6), 0, 1) * (t < 0.6)
    wh = np.sin(2 * np.pi * (900 + 300 * (t - 0.7)) * t) * 0.25 * np.clip(np.sin(np.pi * (t - 0.7) / 0.45), 0, 1) * (t > 0.7)
    return au.norm(inh + wh, 0.8)


LOCAL.update({"hiss": sfx_hiss, "slurp": sfx_slurp, "snore": sfx_snore, "splash": lambda: au.sfx_splash(0.9),
              "munch": au.sfx_chew})
SFX_GAIN.update({"hiss": 0.7, "slurp": 0.6, "snore": 0.45, "splash": 0.5, "munch": 0.5, "fall": 0.35,
                 "sparkle": 0.45, "ding": 0.45})
LOCAL.update({"yeartick": lambda: sfx_key() * 0.8, "key": sfx_key, "riser": sfx_riser, "impact": sfx_impact, "slice": sfx_slice, "crawl": sfx_crawl, "chirp": sfx_chirp, "coin": sfx_coin, "coins": sfx_coins,
              "shimmer": sfx_shimmer, "rumble": sfx_rumble})
SFX_GAIN.update({"slice": 0.7, "crawl": 0.25, "rumble": 0.7, "chirp": 0.45, "coin": 0.45, "coins": 0.55, "shimmer": 0.4,
                 "boom": 0.9, "crack": 0.7, "key": 0.28, "yeartick": 0.22, "riser": 0.45, "impact": 1.0})


def sfx_shatter():
    """A ceramic vase breaking, light and bright (user: no thud/boom): a short crisp crack, then a cascade of small
    tinkling shards that fall and settle (~0.9 s). Everything below ~700 Hz is cut."""
    d = 0.95
    t = au.t_arr(d)
    rng = np.random.default_rng(7)
    x = au.bp(au.noise(d, 501), 2500, 9000) * np.exp(-t * 9) * 0.5          # the spray of pieces
    crack = au.bp(au.noise(0.05, 502), 1800, 8000) * np.exp(-au.t_arr(0.05) * 70)
    au.add(x, crack * 1.6, 0.0)
    for k in range(26):  # tinkles: denser and louder first, then single shards settling
        st = (rng.random() ** 1.8) * 0.8
        f = 2400 + rng.random() * 5200
        dd = 0.12
        tt = au.t_arr(dd)
        ping = (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * f * 1.51 * tt)) * np.exp(-tt * 38)
        au.add(x, ping * (0.5 * (1 - st)) * (0.6 + 0.4 * rng.random()), st)
    x = au.hp(x, 700) if hasattr(au, "hp") else x
    return au.norm(x, 0.8)


LOCAL["shatter"] = sfx_shatter


def sfx_crickets_short():
    """The awkward-silence crickets, cut to the pause after "Josh." (1 s, soft fade out)."""
    x = au.get_sfx("crickets")[: int(1.0 * au.SR)].copy()
    k = int(0.35 * au.SR)
    x[-k:] *= np.linspace(1, 0, k) ** 2
    return x


LOCAL["crickets"] = sfx_crickets_short
SFX_GAIN["shatter"] = 0.6

for _k in range(1, 8):  # seven pops climbing a major scale for the seven Earths
    LOCAL[f"pop{_k}"] = (lambda k: (lambda: _pitch(au.get_sfx("pop"), 2 ** ([0, 2, 4, 5, 7, 9, 11][k - 1] / 12))))(_k)


def get(name):
    if name in ("tada", "wah"):  # noqa
        return au.music_sting(name)
    if name in LOCAL:
        return LOCAL[name]()
    return au.get_sfx(name)


# ------------------------------------------------------------------ chiptune music bed
def _osc(kind, f, d, duty=0.5):
    t = au.t_arr(d)
    ph = (f * t) % 1.0
    if kind == "sq":
        return np.where(ph < duty, 1.0, -1.0)
    if kind == "tri":
        return 4 * np.abs(ph - 0.5) - 1
    return np.sin(2 * np.pi * ph)


def _note(kind, m, d, vol, duty=0.5, dec=6.0):
    x = _osc(kind, au.midi_f(m), d, duty)
    n = len(x)
    env = np.exp(-np.arange(n) / SR * dec)
    a = min(n, int(0.004 * SR))
    env[:a] *= np.linspace(0, 1, a)
    r = min(n, int(0.012 * SR))
    env[-r:] *= np.linspace(1, 0, r)
    return x * env * vol


def chiptune(dur, bpm=148, root=60):
    beat = 60 / bpm
    st = beat / 4
    prog = [(0, 4, 7), (7, 11, 14), (9, 12, 16), (5, 9, 12)]  # I V vi IV
    bar = 4 * beat
    buf = np.zeros(int((dur + 2) * SR))
    scale = [0, 2, 4, 7, 9, 12, 14, 16]
    rng = np.random.default_rng(3)
    motif = [int(rng.choice(scale)) for _ in range(8)]
    nb = int(dur / bar) + 2
    for b in range(nb):
        ch = prog[b % 4]
        t0 = b * bar
        for k in range(16):  # arpeggio 16ths
            m = root + ch[k % 3] + (12 if k % 6 == 5 else 0)
            au.add(buf, _note("sq", m, st * 0.9, 0.10, duty=0.25, dec=10), t0 + k * st)
        for k in range(8):  # bass 8ths, octave bounce
            m = root - 24 + ch[0] + (12 if k % 2 else 0)
            au.add(buf, _note("tri", m, beat / 2 * 0.95, 0.35, dec=3), t0 + k * beat / 2)
        for k, m in enumerate(motif):  # lead melody (repeats with variation every 2 bars)
            if (k + b) % 5 == 4:
                continue
            mm = root + 12 + m + (ch[0] if b % 2 else 0) % 12
            au.add(buf, _note("sq", mm, beat / 2 * 0.85, 0.11, duty=0.5, dec=4), t0 + k * beat / 2)
        for k in range(4):  # drums
            au.add(buf, au.kick() * 0.7, t0 + k * beat) if k % 2 == 0 else None
            if k % 2 == 1:
                sn = au.bp(au.noise(0.12, b * 4 + k), 1200, 7000) * np.exp(-np.arange(int(0.12 * SR)) / SR * 30)
                au.add(buf, sn * 0.5, t0 + k * beat)
        for k in range(8):
            hh = au.hp(au.noise(0.03, 100 + b * 8 + k), 7000) * np.exp(-np.arange(int(0.03 * SR)) / SR * 120)
            au.add(buf, hh * (0.25 if k % 2 else 0.15), t0 + k * beat / 2)
    return buf[: int(dur * SR)]


# ------------------------------------------------------------------ mix
def polish_voice(x):
    a, b = os.path.join(BUILD, "voice_raw48.wav"), os.path.join(BUILD, "voice_polished.wav")
    sf.write(a, x.astype(np.float32), SR)
    chain = ("highpass=f=80,equalizer=f=250:t=q:w=1.0:g=-2,equalizer=f=3000:t=q:w=1.2:g=3.5,"
             "highshelf=f=7500:g=3,acompressor=threshold=-22dB:ratio=3.5:attack=4:release=100:makeup=3,"
             "alimiter=limit=0.9:attack=3:release=60:level=disabled")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a, "-af", chain, "-ar", str(SR), b], check=True)
    return sf.read(b)[0]


def rms_db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)


# v3 (user, Dec 16: the stone-like hits were annoying): soft levels like the monkey video
SFX_GAIN.update({"pop": 0.55, "whoosh": 0.35, "swish": 0.25, "sparkle": 0.35, "ding": 0.4, "hiss": 0.45,
                 "slurp": 0.35, "snore": 0.35, "splash": 0.35, "munch": 0.35,
                 **{f"pop{k}": 0.55 for k in range(1, 8)}})
HOOK_GAIN = 10 ** (3.0 / 20)  # the hook a little louder, as in the monkey video
# -15 LUFS (YouTube only turns louder videos down) leaves the headroom the scream needs to stand out
TARGET = -14.0  # refs are far louder; YouTube plays everything at about -14


def _wt(timing, l, word, n=0):
    key = lambda x: "".join(ch for ch in x.lower() if ch.isalnum())
    return [t for x, t in timing["lines"][l]["words"] if key(x) == key(word)][n]


def _curve(n, pts):
    """Gain curve (linear) from (t, dB) breakpoints, straight dB ramps between them."""
    t = np.arange(n) / SR
    ts, ds = zip(*sorted(pts))
    return 10 ** (np.interp(t, ts, ds) / 20)


def voice_dynamics(timing):
    """User rule: the voice is NEVER turned down and never whispers. Only lift: the hook (below)."""
    return [(0, 0), (timing["duration"] + 2, 0)]


def music_dynamics(timing):
    """Hard stops right before the big moments so they land: TORTOISE (hook), He hissed. Never dipped otherwise."""
    w = lambda l, word, n=0: _wt(timing, l, word, n)
    m = -60
    pts = [(0, 0)]  # v3 (monkey style): no hard music stops
    return sorted(pts + [(timing["duration"] + 3, 0)])


def level_up(v, win=0.3, max_db=8.0):
    """Upward-only leveller (user rule: the voice never gets quieter)."""
    hop = int(0.01 * SR)
    m = len(v) // hop
    r = np.sqrt((v[: m * hop].reshape(m, hop) ** 2).mean(1) + 1e-12)
    k = max(1, int(win / 0.01))
    rs = np.sqrt(np.convolve(r ** 2, np.ones(k) / k, mode="same"))
    speech = rs > 0.02
    ref = np.median(rs[speech])
    g = np.where(speech, np.clip(ref / rs, 1.0, 10 ** (max_db / 20)), 1.0)
    g = np.convolve(g, np.ones(15) / 15, mode="same")
    g = np.repeat(g, hop)
    return np.pad(g, (0, len(v) - len(g)), constant_values=1.0)


def pad(dur, root=50):
    """Slow minor pad (worried mood): detuned saws, low-passed, long swells."""
    t = au.t_arr(dur)
    x = np.zeros(len(t))
    for m in (root, root + 3, root + 7, root + 12):
        for dt in (-0.08, 0.08):
            ph = (au.midi_f(m + dt) * t) % 1.0
            x += 2 * ph - 1
    x = au.lp(x, 700) + 0.6 * np.sin(2 * np.pi * au.midi_f(root - 12) * t)
    return x * (0.6 + 0.4 * np.sin(2 * np.pi * t / 2.2) ** 2)


def _xf(t, a, b, d=0.25):
    """0..1 window that is 1 between a and b, with d-second ramps."""
    return np.clip(np.minimum((t - a) / d + 1, (b - t) / d + 1), 0, 1)


def story_music(timing, n, ref_db):
    """The bouncy pluck bed under the whole video, no piano outro and no fade-out (the Short loops: the analysis of
    Dec 17 showed a third of the viewers leaving on the calm endings)."""
    x = playful_bed(n / SR + 1, bpm=118)[:n]
    x = np.pad(x, (0, n - len(x)))
    x *= 10 ** ((ref_db - 13.0 - rms_db(x[x != 0] if (x != 0).any() else x)) / 20)
    # the music acts with the voice (no stops): a dark pad under "WHO DID THIS?!", a deep dip for the deadpan
    # "...Josh." (the joke needs the room), a smaller one for "he's blinking"
    t = np.arange(n) / SR
    L = timing["lines"]
    key = lambda w: "".join(ch for ch in w.lower() if ch.isalnum())
    wt = lambda l, w: [x for ww, x in L[l]["words"] if key(ww) == key(w)][0]
    a, b = wt("spoon", "WHO") - 0.08, L["spoon"]["end"] + 0.15
    w = _xf(t, a, b, 0.12)
    sp = pad(n / SR, root=45)[:n]
    sp *= 10 ** ((ref_db - 11.0 - rms_db(sp[int(a * SR):int(b * SR)])) / 20)
    x = x * (1 - w) + sp * w
    g = 1 - 0.75 * _xf(t, wt("josh", "Just") - 0.05, L["three"]["start"] - 0.05, 0.15)  # through the crickets
    g *= 1 - 0.5 * _xf(t, wt("blink", "hes") - 0.1, L["blink"]["end"] + 0.1, 0.12)
    x = x * g
    fo = int(0.04 * SR)
    x[-fo:] *= np.linspace(1, 0, fo)
    return x


def build_audio(voice=None, out=None):
    timing = json.load(open(os.path.join(BUILD, "timing.json")))
    n = int((timing["duration"] + HOLD) * SR)
    v = signal.resample_poly(tts.read_wav(voice or os.path.join(BUILD, "voice.wav")), 2, 1)
    v = polish_voice(np.pad(v, (0, max(0, n - len(v))))[:n])
    v = v * level_up(v, max_db=2.5)  # gentle: the leveller must not flatten the shout / sweet contrasts
    v = v * _curve(n, voice_dynamics(timing))
    # the shout stays a SHOUT after the compressor: "WHO DID THIS?!" lifted +4.5 dB (lift only, never down)
    tt = np.arange(n) / SR
    key = lambda w: "".join(ch for ch in w.lower() if ch.isalnum())
    who = [x for w, x in timing["lines"]["spoon"]["words"] if key(w) == "who"][0]
    v *= 1 + (10 ** (4.5 / 20) - 1) * _xf(tt, who - 0.03, timing["lines"]["spoon"]["end"] + 0.05, 0.05)
    # refs: the hook is ~2-3.5 dB louder than the body -> lift the voice until the first paper tear
    t_hook = timing["lines"]["one"]["start"] - 0.12
    g = np.ones(n)
    k0, k1 = int(t_hook * SR), int((t_hook + 0.25) * SR)
    g[:k0] = HOOK_GAIN
    g[k0:k1] = np.linspace(HOOK_GAIN, 1.0, k1 - k0)
    v *= g
    act = np.abs(v) > 0.03
    music = story_music(timing, n, rms_db(v[act]))
    env = au.envelope_follow(v, 0.02, 0.3)
    duck = 1 - 0.35 * np.clip(env / 0.2, 0, 1)
    fx = np.zeros(n)
    for name, t in json.load(open(os.path.join(BUILD, "sfx.json"))):
        x = get(name)
        x = x / (np.abs(x).max() + 1e-9) * SFX_GAIN.get(name, 0.5)
        au.add(fx, x, max(0.0, t - 0.02))
    music = music * _curve(n, music_dynamics(timing))
    mixd = v + music * duck + fx * FX_BUS
    raw = os.path.join(BUILD, "mix_raw.wav")
    out = out or os.path.join(BUILD, "mix.wav")
    sf.write(raw, mixd.astype(np.float32), SR)
    # loudness to -14 LUFS with a plain gain + peak limiter. (loudnorm fell back to its dynamic mode here and
    # flattened the louder hook and the hits, so it is not used.)
    def lufs(path):
        r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
        return float(r[r.rindex("I:"):].split()[1])
    gain = TARGET - lufs(raw)
    for _ in range(3):
        af = f"volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.85:attack=1:release=60:level=disabled,aresample=48000"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", af, "-ar", "48000", out], check=True)
        err = TARGET - lufs(out)
        if abs(err) < 0.2:
            break
        gain += err
    print(out)
    return out


def srt():
    timing = json.load(open(os.path.join(BUILD, "timing.json")))["lines"]

    def ts(x):
        ms = int(round(max(0, x) * 1000))
        h, ms = divmod(ms, 3600000)
        m, ms = divmod(ms, 60000)
        s, ms = divmod(ms, 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
    os.makedirs(OUT_DIR, exist_ok=True)
    p = os.path.join(OUT_DIR, NAME + ".en.srt")
    with open(p, "w") as f:
        for i, (l, text) in enumerate(LINES, 1):
            f.write(f"{i}\n{ts(timing[l]['start'])} --> {ts(timing[l]['end'] + 0.1)}\n{text}\n\n")
    print(p)


def final():
    out = os.path.join(OUT_DIR, NAME + ".mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(BUILD, "video_silent.mp4"),
                    "-i", os.path.join(BUILD, "mix.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out], check=True)
    print(out)


if __name__ == "__main__":
    if sys.argv[1] == "audio":
        build_audio()
        srt()
    elif sys.argv[1] == "final":
        final()
