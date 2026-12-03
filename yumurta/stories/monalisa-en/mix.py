"""Voice + music + SFX for the Mona Lisa story -> audio/mix.wav (-14 LUFS is set at the final mux).
Measured on the reference (r11): the music sits ~14 dB under the voice, and there is roughly one small SFX per second.
Every cue is pinned to a word of voice/words.json, like the picture.
usage (repo root): python3 yumurta/stories/tall-en/mix.py
"""
import json, os, re, sys
import numpy as np
import soundfile as sf
sys.path.insert(0, os.getcwd())
from cinecode import audio as A

D = os.path.dirname(os.path.abspath(__file__))
SR = A.SR
WORDS = json.load(open(os.path.join(D, 'voice', 'words.json')))['words']
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())


def W(w, n=1):
    k = 0
    for x in WORDS:
        if norm(x['word']) == norm(w):
            k += 1
            if k == n:
                return x['start']
    raise KeyError(w)


def load(p):
    x, s = sf.read(p, always_2d=True)
    x = x.mean(1)
    return A.resample(x, s, SR) if s != SR else x


voice = load(os.path.join(D, 'voice', 'voice.wav'))
DUR = WORDS[-1]['end'] + 1.6
N = int(DUR * SR) + SR
buf_v = np.zeros(N); buf_v[:len(voice)] = voice[:N]
mus = np.zeros(N); sfx = np.zeros(N)


def add(buf, x, t, g=1.0):
    i0 = int(max(0, t) * SR); m = min(len(x), N - i0)
    if m > 0: buf[i0:i0 + m] += np.asarray(x[:m]) * g


def S(name, t, g=.6): add(sfx, A.get_sfx(name), t, g)


def noise(d, lo, hi, a=.01, r=.1, seed=1):
    n = int(d * SR); x = np.random.default_rng(seed).standard_normal(n)
    x = A.bp(x, lo, hi) if hasattr(A, 'bp') else x
    e = np.minimum(1, np.arange(n) / (a * SR + 1)) * np.minimum(1, (n - np.arange(n)) / (r * SR + 1))
    return x / (np.abs(x).max() + 1e-9) * e


def bell(f=660, d=4.5, bright=1.0, k=1.0):
    """A struck church bell ("tin"): hum, prime, minor third, fifth, nominal and upper partials, each with its own
    decay, a short metallic strike transient and a slow beat between paired partials. k scales every decay
    (k<1 = a short "tin" that dies fast); the last 40 % of d is faded out so nothing is cut."""
    tt = np.arange(int(d * SR)) / SR
    parts = [(.5, .5, 3.2), (1, 1, 2.4), (1.19, .55, 1.9), (1.5, .35, 1.5), (2, .7, 1.3), (2.51, .3 * bright, .8),
             (2.66, .25 * bright, .7), (3.01, .22 * bright, .6), (4.07, .15 * bright, .35), (5.2, .1 * bright, .2)]
    x = np.zeros_like(tt)
    for r, a, tau in parts:
        ph = np.random.default_rng(int(r * 100)).uniform(0, 6.28)
        x += a * np.sin(2 * np.pi * f * r * tt + ph) * np.exp(-tt / (tau * k)) * (1 + .12 * np.sin(2 * np.pi * (1.3 + r * .4) * tt))
    strike = noise(.04, 2000, 9000, .001, .03, 11)
    x[:len(strike)] += strike * .6
    x *= np.minimum(1, tt / .002) * np.clip((d - tt) / (.4 * d), 0, 1)
    return x / np.abs(x).max()


def kaching(seed=1):
    """A cash register "cha-ching": a soft drawer clunk, two bright bell strikes, a little coin jingle."""
    rng = np.random.default_rng(seed); d = .9; n = int(d * SR); tt = np.arange(n) / SR; x = np.zeros(n)
    cl = noise(.06, 150, 900, .002, .05, seed + 3); x[:len(cl)] += cl * .5
    for t0, f in ((.0, 2093.), (.11, 2637.)):
        i0 = int(t0 * SR); u = tt[:n - i0]
        b = sum(a * np.sin(2 * np.pi * f * r * u) * np.exp(-u / (tau)) for r, a, tau in ((1, 1, .22), (2.76, .35, .08), (5.4, .15, .04)))
        x[i0:] += b * (1 if t0 else .75)
    for k in range(9):
        i0 = int((.18 + rng.uniform(0, .35)) * SR); m = int(.05 * SR); u = np.arange(m) / SR
        if i0 + m < n: x[i0:i0 + m] += .18 * np.sin(2 * np.pi * rng.uniform(4000, 7500) * u) * np.exp(-u / .012)
    x *= np.clip((d - tt) / .3, 0, 1)
    return x / np.abs(x).max()


def music(a, b, name, g):
    xf = .25; a0 = max(0, a - xf); seg = A.track(name, b - a0 + xf); m = len(seg); env = np.ones(m); k = int(xf * SR)
    env[:k] = np.linspace(0, 1, k); env[-k:] = np.linspace(1, 0, k); add(mus, seg * env, a0, g)


# ---- music: suspense for the theft; quirky for the week of chaos; suspense into the twist; warm for the payoff
music(.3, W('Next') - .2, 'suspense', .45)
music(W('Next') - .2, W('Two') - .2, 'quirky', .5)
music(W('Two') - .2, W('Before') - .1, 'suspense', .5)
music(W('Before') - .1, DUR, 'warm', .6)

# ---- the bell: the same short quiet "tin" at frame 0
add(sfx, bell(660, .6, k=.15), 0.0, .5)

# ---- SFX: sparse and soft (~one every 3-4 s), key beats only, pinned to words
S('swish', .25, .14)
S('step', W('walks') + .3, .14)
S('click', W('helped') + .1, .16)
S('step', W('Every') + .2, .12)
S('ding', W('Empty') - .05, .2)
S('whoosh', W("wasn't") - .3, .15)
S('thud', W('shuts'), .2)
S('swish', W('face') - .1, .14)
S('swish', W('face') + .5, .1)
S('pop', W('Picasso'), .18)
S('click', W('reopens'), .16)
S('ding', W('Four', 2), .18)
S('whoosh', W('Two') - .2, .15)
S('thud', W('caught') + .05, .22)
S('scratch', W('But') - .05, .14)
S('whoosh', W('made') - .35, .12)
S('click', W('made') + .1, .2)
S('click', W('made') + .5, .14)
S('sparkle', W('superstar'), .18)
S('ding', W('Follow') + .3, .18)

# ---- v3: more presence (user: hook and overall felt thin), still soft and pinned to the picture
S('clank', .32, .12)                                   # painting comes off the hooks
for k, tt in enumerate((1.15, 1.6, 2.05, 2.5, 2.95, 3.4)):   # his walk out with her
    S('step', tt, .07 + .02 * (k % 2))
S('creak', W('reason') - .05, .12)                     # the door
S('sparkle', W('name.') - .05, .1)
S('clank', W('hooks,') + .05, .1)
S('swish', W('wraps') - .05, .13)
S('creak', W('door.') - .1, .1)
for k in range(4): S('step', W('walks') + .75 + k * .4, .06)
S('swish', W('Vincenzo') - .15, .1)
S('click', W('glass') + .05, .1)
S('gasp', W('Empty') + .1, .12)                        # the painter's jump
S('boing', W('shrug.') - .05, .08)
S('flap', W('newspapers') - .05, .12)
S('flap', W('everywhere.') + .1, .08)
for k in range(3): S('click', W('reopens') + .4 + k * .5, .07)
S('ooh', W('stare') - .05, .07)
S('cart', W('sell') - .05, .06)
for k in range(5): S('step_heavy', W('Florence,') + .3 + k * .22, .07)  # carabinieri run in
S('poof', W('caught') + .4, .12)
for k in range(5): S('click', W('made') + .9 + k * .35, .06 + .02 * (k % 2))  # flashbulbs
S('tada', W('disappearing.') - .1, .09)
# very quiet ambience: pigeons outside the Louvre, a far bell in Florence
S('coo', W('Louvre', 2) - .1, .06)
add(sfx, bell(523, 1.6, bright=.6, k=.5), W('dealer') - .2, .05)

mus_d = mus * 10 ** (-0 / 20)
env = A.envelope_follow(buf_v, .03, .4); env = env / (env.max() + 1e-9)
mus_d = mus * 10 ** (-9 * np.clip(env * 3, 0, 1) / 20)
mix = buf_v * 1.0 + mus_d * .2 + sfx * .5
mix = mix[:int(DUR * SR)]
mix *= .95 / np.abs(mix).max()
os.makedirs(os.path.join(D, 'audio'), exist_ok=True)
sf.write(os.path.join(D, 'audio', 'mix.wav'), np.stack([mix, mix], 1).astype(np.float32), SR)
print('mix', round(DUR, 2), 's')
