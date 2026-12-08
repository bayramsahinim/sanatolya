"""Stereo ambience beds: the room a scene happens in (wind, rain, sea, a cave, a hall, a crowd, the deep earth).

Generated procedurally (filtered noise, random events) or looped from the sound library, every bed in stereo with
independent left/right content, so the sound has width and depth behind the narrator.

    track = ambience_track([("wind", t0, t1, -36), ("lib:cave_drips", t0, t1, -40)], n, sr)

The level is the bed's RMS in dBFS (speech sits at -18). Each bed fades in and out over `fade` seconds.
"""
import numpy as np
from scipy.signal import butter, sosfilt

SR_DEFAULT = 48000


def _sos(kind, f, sr, order=2):
    return butter(order, f, btype=kind, fs=sr, output="sos")


def _filt(x, kind, f, sr, order=2):
    return sosfilt(_sos(kind, f, sr, order), x)


def _lfo(n, sr, rate, rng, depth=1.0):
    """Smooth random 0..1 modulation with changes about every 1/rate s."""
    k = max(4, int(n / sr * rate) + 4)
    pts = rng.random(k)
    u = np.linspace(0, k - 3, n)
    i = np.floor(u).astype(int)
    f = u - i
    f = f * f * (3 - 2 * f)                     # smoothstep between random points: no corners
    x = pts[i] * (1 - f) + pts[i + 1] * f
    return 1 - depth + depth * x


def _brown(n, rng):
    x = np.cumsum(rng.standard_normal(n)) * 0.02
    return sosfilt(butter(1, 15, btype="highpass", fs=48000, output="sos"), x)


def _rms(x):
    return np.sqrt((x ** 2).mean()) + 1e-12


# ---------------------------------------------------------------- generators: (n, sr, rng) -> mono array
def wind(n, sr, rng, strength=1.0):
    w = rng.standard_normal(n)
    out = np.zeros(n)
    for lo, hi, g, rate in ((120, 380, 1.0, 0.25), (350, 900, 0.7, 0.35), (900, 2200, 0.35 * strength, 0.5)):
        out += _filt(w, "bandpass", (lo, hi), sr) * g * _lfo(n, sr, rate, rng, 0.85) ** 1.5
    return out * _lfo(n, sr, 0.12, rng, 0.6)


def rain(n, sr, rng):
    hiss = _filt(rng.standard_normal(n), "bandpass", (1800, 9000), sr) * _lfo(n, sr, 3.0, rng, 0.25)
    patter = _filt(rng.standard_normal(n), "bandpass", (300, 1200), sr) * 0.5
    drops = np.zeros(n)
    idx = rng.integers(0, n, int(n / sr * 60))
    drops[idx] = rng.uniform(0.3, 1.0, len(idx)) * rng.choice([-1, 1], len(idx))
    drops = _filt(drops, "bandpass", (2000, 6000), sr) * 6
    return hiss + patter + drops


def sea(n, sr, rng):
    t = np.arange(n) / sr
    swell = (0.5 + 0.5 * np.sin(2 * np.pi * t / 7.5 + rng.random() * 6)) ** 2 * _lfo(n, sr, 0.2, rng, 0.4)
    body = _filt(_brown(n, rng), "lowpass", 600, sr) * swell
    crest = _filt(rng.standard_normal(n), "bandpass", (1500, 7000), sr) * np.clip(np.gradient(swell) * sr * 2.5, 0, 1)
    return body / _rms(body) + crest / (_rms(crest) + 1e-9) * 0.35


def rumble(n, sr, rng):
    x = _filt(_brown(n, rng), "lowpass", 110, sr, 4)
    return x * _lfo(n, sr, 0.15, rng, 0.5)


def lava(n, sr, rng):
    out = rumble(n, sr, rng)
    out = out / _rms(out)
    bub = np.zeros(n)
    for t0 in np.cumsum(rng.exponential(0.35, int(n / sr / 0.35) + 5)):
        k = int(t0 * sr)
        if k >= n:
            break
        d = int(rng.uniform(0.05, 0.14) * sr)
        tt = np.arange(d) / sr
        f = rng.uniform(55, 170) * (1 + 2.5 * tt / tt[-1])
        b = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-tt * 30) * rng.uniform(0.3, 1)
        bub[k:k + d] += b[:n - k]
    return out + _filt(bub, "lowpass", 600, sr) * 5


def crickets(n, sr, rng):
    out = np.zeros(n)
    for v in range(3):
        f = rng.uniform(3900, 4700)
        period = rng.uniform(0.45, 0.9)
        g = rng.uniform(0.4, 1.0)
        t = rng.uniform(0, period)
        while t < n / sr:
            for p in range(rng.integers(2, 5)):
                k = int((t + p * 0.045) * sr)
                d = int(0.025 * sr)
                if k + d >= n:
                    break
                tt = np.arange(d) / sr
                out[k:k + d] += g * np.sin(2 * np.pi * f * tt) * np.sin(np.pi * tt / tt[-1]) ** 2
            t += period * rng.uniform(0.85, 1.15)
    return out + wind(n, sr, rng, 0.3) * 0.25


def birds(n, sr, rng):
    out = np.zeros(n)
    t = rng.uniform(0.5, 2.0)
    while t < n / sr:
        for c in range(rng.integers(2, 5)):
            d = int(rng.uniform(0.05, 0.14) * sr)
            k = int((t + c * rng.uniform(0.1, 0.2)) * sr)
            if k + d >= n:
                break
            tt = np.arange(d) / sr
            f0, f1 = rng.uniform(2400, 4200), rng.uniform(3000, 5500)
            f = f0 + (f1 - f0) * (tt / tt[-1]) ** rng.uniform(0.5, 2)
            out[k:k + d] += np.sin(2 * np.pi * np.cumsum(f) / sr) * np.sin(np.pi * tt / tt[-1]) * rng.uniform(.3, 1)
        t += rng.uniform(1.5, 4.5)
    return out + wind(n, sr, rng, 0.2) * 0.4


def room(n, sr, rng):
    """A large stone room: a dark, low air tone."""
    return _filt(rng.standard_normal(n), "bandpass", (60, 420), sr) * _lfo(n, sr, 0.1, rng, 0.3)


def air(n, sr, rng):
    """High, open air above the clouds (Olympus): a soft breathy band."""
    return _filt(rng.standard_normal(n), "bandpass", (500, 3500), sr) * _lfo(n, sr, 0.15, rng, 0.6) ** 2


def thunder_far(n, sr, rng):
    """Storm air with distant thunder rolling in every few seconds."""
    from cinecode import sfxlib, audio as A
    th = A.resample(sfxlib.load("thunder_clap"), sfxlib.SR, sr)
    th = _filt(th, "lowpass", 380, sr, 4)
    out = wind(n, sr, rng, 1.2) * 0.6 / _rms(wind(n, sr, rng)) * _rms(th) * 0.8
    t = rng.uniform(1, 4)
    while t < n / sr:
        k = int(t * sr)
        seg = th[: n - k] * rng.uniform(0.4, 1.0)
        out[k:k + len(seg)] += seg
        t += rng.uniform(6, 11)
    return out


GEN = {"wind": wind, "storm": lambda n, sr, rng: wind(n, sr, rng, 1.6), "rain": rain, "sea": sea, "rumble": rumble,
       "lava": lava, "crickets": crickets, "birds": birds, "room": room, "air": air, "thunder": thunder_far}

# library loops: the clip is looped with a different start in each channel (stereo width); some are filtered
LIB = {"crowd": ("crowd_shouting", ("lowpass", 900), 0.9), "fire": ("fire_crackle", None, 1.0),
       "drips": ("cave_drips", None, 1.0), "drums": ("war_drum_loop", None, 1.0), "bees": ("bees_buzzing", None, 1.0),
       "forge": ("hammer_anvil", ("lowpass", 2500), 1.0)}


def _loop(x, n, start):
    reps = int(np.ceil((n + start) / len(x))) + 1
    return np.tile(x, reps)[start:start + n]


def bed(kind, dur, sr=SR_DEFAULT, seed=0):
    """Stereo (n, 2) bed normalised to 0 dBFS RMS."""
    n = int(dur * sr)
    rng = np.random.default_rng(seed)
    if kind in GEN:
        ch = [GEN[kind](n, sr, np.random.default_rng(seed * 7 + c + 1)) for c in range(2)]
        if kind == "thunder":           # thunder is one event heard by both ears
            ch[1] = 0.7 * ch[0] + 0.3 * ch[1]
    else:
        from cinecode import sfxlib, audio as A
        name, flt, rate = LIB[kind]
        x = A.resample(sfxlib.load(name), sfxlib.SR, sr)
        if rate != 1.0:
            x = np.interp(np.arange(0, len(x) - 1, rate), np.arange(len(x)), x)
        if flt:
            x = _filt(x, flt[0], flt[1], sr, 2)
        ch = [_loop(x, n, int(rng.integers(0, len(x)))) for _ in range(2)]
    out = np.stack(ch, axis=1)
    return out / max(_rms(out), np.abs(out).max() / 12)    # sparse clips (drips) are held to a sane peak


def ambience_track(cues, n, sr=SR_DEFAULT, fade=1.2):
    """cues = [(kind, t0, t1, rms_db) or (kind, t0, t1, rms_db, fade)] -> stereo (n, 2)."""
    out = np.zeros((n, 2))
    for i, c in enumerate(cues):
        kind, t0, t1, lvl = c[:4]
        fd = c[4] if len(c) > 4 else fade
        k0, k1 = max(0, int(t0 * sr)), min(n, int(t1 * sr))
        if k1 - k0 < sr * 0.2:
            continue
        b = bed(kind, (k1 - k0) / sr + 0.01, sr, seed=i + 1)[: k1 - k0] * 10 ** (lvl / 20)
        f = min((k1 - k0) // 2, int(fd * sr))
        ramp = np.linspace(0, 1, f) ** 1.5
        b[:f] *= ramp[:, None]
        b[len(b) - f:] *= ramp[::-1, None]
        out[k0:k0 + len(b)] += b
    return out
