"""Seamless 36 s ambience bed for the campfire loop: fire, river, crickets, wind.

Noise beds are shaped in the frequency domain over exactly the loop length (so they
are circular), and every discrete event wraps modulo the loop: the file tiles with no
click or seam. The wind swells follow the same gust curve as the video.

    python -m episodes.campfire_loop.audio [OUT.wav]
"""
import sys

import numpy as np
from scipy.io import wavfile

from episodes.campfire_loop.render import T, TAU, cyc

SR = 48000
N = int(T * SR)
t = np.arange(N) / SR
u = t / T
rng = np.random.default_rng(21)


def shaped_noise(lo, hi, tilt=0.0, seed=0):
    """Circular band-limited noise; tilt < 0 darkens (e.g. -1 = brown-ish)."""
    r = np.random.default_rng(seed)
    X = np.fft.rfft(r.standard_normal(N))
    f = np.fft.rfftfreq(N, 1 / SR)
    g = np.where((f > lo) & (f < hi), 1.0, 0.0)
    g = np.convolve(g, np.hanning(401) / np.hanning(401).sum(), "same")  # soft band edges
    g *= np.maximum(f, 20) ** (tilt / 2)
    x = np.fft.irfft(X * g, N)
    return x / np.abs(x).max()


def place(buf, start, clip):
    idx = (start + np.arange(len(clip))) % N
    np.add.at(buf, idx, clip)


def pan(x, p):
    """Equal-power pan, p in [-1, 1]."""
    a = (p + 1) * np.pi / 4
    return np.stack([x * np.cos(a), x * np.sin(a)], 1)


def fire():
    bed = shaped_noise(40, 900, -1.0, 1)
    bed *= 0.55 + 0.25 * (0.5 + 0.5 * np.sin(TAU * cyc(0.17) * u + 0.6)) ** 2  # surges, as in the picture
    pops = np.zeros(N)
    n = int(T * 9)
    for _ in range(n):
        st = rng.integers(0, N)
        big = rng.random() < 0.08
        d = int(SR * rng.uniform(0.004, 0.02 if not big else 0.05))
        e = np.exp(-np.arange(d) / (d / 4))
        c = rng.standard_normal(d) * e
        c = np.diff(c, prepend=0)  # brighter, snappier
        place(pops, st, c * (rng.uniform(0.15, 0.5) if not big else rng.uniform(0.7, 1.0)))
    hiss = shaped_noise(2500, 9000, 0, 2) * 0.05
    return pan(bed * 0.35 + pops * 0.55 + hiss, -0.25)


def river():
    body = shaped_noise(120, 2500, -0.6, 3)
    fizz = shaped_noise(1500, 7000, 0, 4)
    mod = 0.85 + 0.15 * np.sin(TAU * cyc(0.07) * u) * np.sin(TAU * cyc(0.23) * u + 1)
    x = (body * 0.5 + fizz * 0.18) * mod
    return pan(x, 0.55) * 0.9 + pan(shaped_noise(120, 2500, -0.6, 5) * 0.25, 0.85)


def crickets():
    out = np.zeros((N, 2))
    for f0, rate, p, lvl in ((4300, 0.62, -0.6, 0.06), (4650, 0.81, 0.7, 0.045), (3950, 1.1, 0.2, 0.03)):
        x = np.zeros(N)
        k = cyc(1 / rate)  # whole number of chirps per loop
        for i in range(k):
            st = int((i + rng.uniform(-0.05, 0.05)) * N / k) % N
            for j in range(3):
                d = int(0.028 * SR)
                tt = np.arange(d) / SR
                place(x, st + int(j * 0.045 * SR), np.sin(TAU * f0 * tt) * np.sin(np.pi * tt / tt[-1]))
        out += pan(x * lvl, p)
    return out


def wind():
    gust = 0.55 + 0.45 * (0.5 + 0.5 * np.sin(TAU * cyc(1 / 12) * u + 1.0)) * (0.7 + 0.3 * np.sin(TAU * cyc(1 / 4.5) * u))
    x = shaped_noise(150, 900, -1.2, 6) * gust ** 2
    leaves = shaped_noise(2000, 6000, 0, 7) * gust ** 3 * 0.25
    return np.stack([x * 0.22 + leaves * 0.6, shaped_noise(150, 900, -1.2, 8) * gust ** 2 * 0.22 + leaves * 0.5], 1)


def main():
    dst = sys.argv[1] if len(sys.argv) > 1 else "output/campfire_ambience_loop_36s.wav"
    mix = fire() * 0.9 + river() * 0.55 + crickets() + wind() * 0.8
    mix *= 10 ** (-19.0 / 20) / np.sqrt((mix ** 2).mean())  # loudness before the limiter
    ceil = 10 ** (-1.0 / 20)
    mix = ceil * np.tanh(mix / ceil)  # soft-limit the crackle peaks (sample-wise: stays seamless)
    wavfile.write(dst, SR, (mix * 32767).astype(np.int16))
    print(dst, f"{N / SR:.1f}s", "seam jump", np.abs(mix[0] - mix[-1]).max())


if __name__ == "__main__":
    main()
