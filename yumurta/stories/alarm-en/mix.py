"""Music + SFX for "5 alarms and still waking up late" (no narration) -> audio/mix.wav (-14 LUFS is set at the final mux).
Beats follow the beat sheet T in story.js. SFX sparse and soft; the alarm melody is the content, so it is clear but gentle.
usage (repo root): python3 yumurta/stories/alarm-en/mix.py"""
import os, sys
import numpy as np
import soundfile as sf
sys.path.insert(0, os.getcwd())
from cinecode import audio as A

D = os.path.dirname(os.path.abspath(__file__))
SR = A.SR
T = dict(phoneIn=.45, toggles=[.75, 1.0, 1.25, 1.5, 1.75], lie=2.2, dim1=(3.3, 4.6), rings=[5.0, 6.1, 7.2, 8.2], dim2=(8.95, 10.2),
         ten=10.8, open=11.3, grab=12.1, shock=12.95, bolt=13.3, end=14.25)
DUR = T['end']
N = int(DUR * SR) + SR
mus = np.zeros(N); sfx = np.zeros(N)


def add(buf, x, t, g=1.0):
    i0 = int(max(0, t) * SR); m = min(len(x), N - i0)
    if m > 0: buf[i0:i0 + m] += np.asarray(x[:m]) * g


def S(name, t, g=.2): add(sfx, A.get_sfx(name), t, g)


def bell(f=660, d=.6, k=.15):
    tt = np.arange(int(d * SR)) / SR
    parts = [(.5, .5, 3.2), (1, 1, 2.4), (1.19, .55, 1.9), (1.5, .35, 1.5), (2, .7, 1.3), (2.51, .3, .8), (3.01, .22, .6)]
    x = np.zeros_like(tt)
    for r, a, tau in parts: x += a * np.sin(2 * np.pi * f * r * tt) * np.exp(-tt / (tau * k))
    x *= np.minimum(1, tt / .002) * np.clip((d - tt) / (.4 * d), 0, 1)
    return x / np.abs(x).max()


def music(a, b, name, g, xf=.3):
    a0 = max(0, a - xf); seg = A.track(name, b - a0 + xf); m = len(seg); env = np.ones(m); k = int(xf * SR)
    env[:k] = np.linspace(0, 1, k); env[-k:] = np.linspace(1, 0, k); add(mus, seg * env, a0, g)


def alarm(d=.8):
    """A phone alarm: a bright marimba-like four-note figure (C6 E6 G6 E6), each note a soft plucked bell."""
    x = np.zeros(int(d * SR))
    for i, m in enumerate([84, 88, 91, 88, 84, 88]):
        n = A.glock(m, .25); i0 = int(i * .12 * SR); k = min(len(n), len(x) - i0)
        if k > 0: x[i0:i0 + k] += n[:k]
    x *= np.clip((d - np.arange(len(x)) / SR) / .1, 0, 1)
    return x / (np.abs(x).max() + 1e-9)


# ---- music: a sleepy bed at night, a warm one at 10:00 that stops dead on the shock
music(.2, T['dim1'][1], 'room', .45)
music(T['ten'], T['shock'], 'warm', .5)

# ---- the bell at 0 s: very short and quiet
add(sfx, bell(660, .6, k=.15), 0.0, .5)

# ---- night: five soft taps on the toggles, the phone set down
for t in T['toggles']: S('click', t - .02, .12)
S('thud', T['lie'] + .35, .1)

# ---- morning: four alarms, each cut off by his slap
for r in T['rings']:
    add(sfx, alarm(.62), r, .32)
    S('click', r + .6, .16)

# ---- 10:00: a stretch, the phone, then the shock and the bolt
S('pop', T['grab'], .12)
add(sfx, A.sweep(90, 420, T['bolt'] - T['shock'], 'sine') * .6, T['shock'], .35)
S('gasp', T['shock'] - .05, .25)
S('whoosh', T['bolt'], .25)
S('thud', T['bolt'] + .55, .22)

mix = mus * .25 + sfx * .6
mix = mix[:int(DUR * SR)]
fade = np.ones(len(mix)); k = int(.15 * SR); fade[-k:] = np.linspace(1, 0, k); mix *= fade
mix *= .95 / np.abs(mix).max()
os.makedirs(os.path.join(D, 'audio'), exist_ok=True)
sf.write(os.path.join(D, 'audio', 'mix.wav'), np.stack([mix, mix], 1).astype(np.float32), SR)
print('mix', round(DUR, 2), 's')
