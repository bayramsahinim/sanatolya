"""Voice + music + SFX for the buff story -> audio/mix.wav (-14 LUFS is set at the final mux).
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


def music(a, b, name, g):
    xf = .25; a0 = max(0, a - xf); seg = A.track(name, b - a0 + xf); m = len(seg); env = np.ones(m); k = int(xf * SR)
    env[:k] = np.linspace(0, 1, k); env[-k:] = np.linspace(1, 0, k); add(mus, seg * env, a0, g)


IMP = .75

# ---- music: bouncy; it drops to suspense for the weakness; bouncy again for the sister; warm for the share
music(.3, W('But') - .05, 'quirky', .55)
music(W('But') - .05, W('And', 2) - .05, 'suspense', .5)
music(W('And', 2) - .05, W('Send') - .05, 'quirky', .5)
music(W('Send') - .05, DUR, 'warm', .6)

# ---- the bell: the same short quiet "tin" at frame 0
add(sfx, bell(660, .6, k=.15), 0.0, .5)

def shatter(seed=3):
    """Glass smashing: a hard thump, a bright noise burst and a shower of glassy tinkles."""
    R = np.random.default_rng(seed); d = 1.1; n = int(d * SR); tt = np.arange(n) / SR; x = np.zeros(n)
    x[:int(.12 * SR)] += np.sin(2 * np.pi * 90 * tt[:int(.12 * SR)]) * np.exp(-tt[:int(.12 * SR)] / .03) * .8
    x += A.bp(R.standard_normal(n) * np.exp(-tt / .06), 1500, 9000) * 1.2
    for k in range(38):
        t0 = abs(R.normal(0, .14)) + (k % 7) * .03; f = R.uniform(2200, 7800); i0 = int(t0 * SR); m = min(n - i0, int(.25 * SR))
        if m <= 0: continue
        u = np.arange(m) / SR; x[i0:i0 + m] += np.sin(2 * np.pi * f * u) * np.exp(-u / R.uniform(.02, .07)) * R.uniform(.15, .45) * np.exp(-t0 / .5)
    x *= np.clip((d - tt) / .2, 0, 1)
    return x / np.abs(x).max()


# ---- a soft swish on every cut (a picture on every phrase), then the beats
CUTS = [W('jar') - .05, W('and') - .05, W('Being') - .05, W('One') - .05, W('Every') - .05, W('ends') - .05, W('Pickles') - .05, W('Jam') - .05,
        W('Peanut') - .05, W("You're") - .05, W('Two') - .05, W('Your', 2) - .05, W('Guess') - .05, W('couch') - .2, W('One', 2) - .05, W('fridge') - .17,
        W('Other') - .05, W('Three') - .05, W('Someone') - .05, W('You') - .05, W('cross') - .05, W('He', 2) - .05, W('Quietly') - .05, W('But') - .05,
        W('A', 3) - .05, W("You're", 2) - .05, W('Screaming') - .05, W('And', 2) - .05, W('takes') - .05, W('Send') - .05]
for i, c in enumerate(CUTS): S('swish' if i % 2 else 'whoosh', c - .06, .07)
B = W('exploded')
S('creak', .15, .1); S('clank', .5, .1); S('creak', .95, .12)               # the lid strains
add(sfx, shatter(), B - .01, .8); S('splash', B + .05, .2); S('thud', B + .45, .12); S('thud', B + .7, .1)
S('boing', W('Being'), .14); S('ding', W('3'), .16)
S('tada', W('opener'), .12); S('creak', W('opener') - .1, .18)
S('step', W('building'), .1); S('step', W('building') + .25, .1); S('step', W('building') + .5, .1)
for w in ['Pickles', 'Jam', 'Peanut']: S('pop', W(w) + .25, .22)
S('ding', W('kitchen'), .16)
S('beep', W('Guess') + .05, .14); S('beep', W('Guess') + .45, .14); S('beep', W('call'), .14)
S('slide_up', W('hand') - .15, .16); S('thud', W('hand') + .05, .18)
S('slide_up', W('hand', 2) - .15, .16); S('thud', W('hand', 2) + .05, .2); S('cheer', W('hand', 2) + .2, .08)
S('step', W('cuts'), .1); S('step', W('line'), .1); S('gasp', W('store'), .1)
S('clank', W('arms'), .16); S('gulp', W('arms') + .35, .16)
for k in range(4): S('step', W('walks') + k * .25, .08)
S('crickets', W('Quietly'), .1)
S('slide_down', W('weakness'), .16)
S('heartbeat', W('tiny') - .1, .2)
S('boing', W('table') - .1, .16); S('gasp', W('Screaming') - .1, .18)
S('step', W('sister'), .08); S('step', W('sister') + .3, .08); S('creak', W('outside'), .16); S('tada', W('outside') + .3, .14)
S('ding', W('friend', 2) + .3, .2)

mus_d = mus * 10 ** (-0 / 20)
env = A.envelope_follow(buf_v, .03, .4); env = env / (env.max() + 1e-9)
mus_d = mus * 10 ** (-9 * np.clip(env * 3, 0, 1) / 20)
mix = buf_v * 1.0 + mus_d * .2 + sfx * .5
mix = mix[:int(DUR * SR)]
mix *= .95 / np.abs(mix).max()
os.makedirs(os.path.join(D, 'audio'), exist_ok=True)
sf.write(os.path.join(D, 'audio', 'mix.wav'), np.stack([mix, mix], 1).astype(np.float32), SR)
print('mix', round(DUR, 2), 's')
