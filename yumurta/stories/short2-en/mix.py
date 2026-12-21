"""Voice + music + SFX for the short-people sequel (short2-en) -> audio/mix.wav (-14 LUFS is set at the final mux).
Measured on the reference (r11): the music sits ~14 dB under the voice, and there is roughly one small SFX per second.
Every cue is pinned to a word of voice/words.json, like the picture.
usage (repo root): python3 yumurta/stories/short2-en/mix.py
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
DUR = np.ceil((WORDS[-1]['end'] + 1.0) * 30) / 30         # = the picture (ends on the subscribe button)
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
    env[:k] = np.linspace(0, 1, k); env[-k:] = np.linspace(1, 0, k); add(mus, seg * env, a0, g)# ---- music: the same quirky intro as short-en; quirky through the list; warm for the share
music(0.0, W('Send') - .1, 'quirky', 1.0)
music(W('Send') - .1, DUR + .3, 'warm', 1.0)

# ---- the bell: the same short quiet "tin" at frame 0
add(sfx, bell(660, .6, k=.15), 0.0, .5)


def buzz(d=.35, f=180):                               # the ticket printer: a short mechanical rattle
    n = int(d * SR); tt = np.arange(n) / SR
    x = np.sign(np.sin(2 * np.pi * f * tt)) * .4 + noise(d, 1500, 6000, .005, .03, 5) * .6
    return x * (.6 + .4 * np.sign(np.sin(2 * np.pi * 22 * tt))) * np.minimum(1, (d - tt) / .03)


# ---- 1. bunk beds: the hook bonk lands at 0.34 s (bed creak as he shoots up), the second after "and..."
S('creak', .0, .1)
S('bonk', .34, .5); S('boing', .38, .18)
S('creak', W('One') - .5, .08)                       # he lies back down
S('creak', W('bonk') - .28, .1)
S('bonk', W('bonk'), .6); S('thud', W('bonk') + .02, .2); S('boing', W('bonk') + .06, .2)
S('creak', W('Short', 2), .08)                       # she sits up
S('swish', W('Not') - .05, .16); S('scratch', W('scratch') + .05, .1)                       # the big lazy stretch
# ---- 2. hide and seek
S('whoosh', W('Two') - .12, .12)
S('swish', W('Tall', 2) - .05, .08)                  # the curtain
S('pop', W('out') + .1, .16)                          # spotted
S('click', W('fit') - .08, .1)                        # the lid lifts a crack
for k in range(4): S('step', W('basket') - .3 + k * .21, .1)   # the seeker's steps
S('thud', W('basket') + .08, .1)                      # the lid drops
add(sfx, A.get_sfx('heartbeat')[:int(.75 * SR)], W('Times') - .05, .1)   # holding her breath
S('tada', W('Zero') + .02, .16)                       # success
# ---- 3. kids' prices
S('whoosh', W('Three') - .12, .12)
S('flap', W('pay') - .05, .1)                         # the wallet opens
for k in range(3): S('step', W('Short', 4) - .55 + k * .2, .07)          # he steps aside, she walks up
S('clank', W('price') - .05, .14); S('ding', W('price') + .05, .16); S('wah', W('price') + .35, .1)    # the cash register
add(sfx, buzz(), W('ticket') - .1, .07)               # the ticket printer
S('sparkle', W('please') + .05, .1); S('gasp', W('One', 2) + .2, .06)
S('flap', W('And', 3) + .25, .07)                     # the moth out of the empty wallet
S('pop', W('popcorn') - .02, .14)
for k in range(3): S('chew', W('Send') + .2 + k * .45, .08)            # munching
# ---- the call to action: the subscribe button pops in, a hand taps it, its bell rings
S('pop', W('And', 4) - .08, .2)
S('click', W('subscribe') + .1, .25); S('ding', W('subscribe') + .14, .2); S('sparkle', W('subscribe') + .18, .1)

MG, SG = float(os.environ.get('MG', .2)), float(os.environ.get('SG', .5))
env = A.envelope_follow(buf_v, .03, .4); env = env / (env.max() + 1e-9)
mus_d = mus * 10 ** (-9 * np.clip(env * 3, 0, 1) / 20)
sfx_d = sfx * 10 ** (-3 * np.clip(env * 3, 0, 1) / 20)          # effects dip under the voice so they never cover a word
mix = buf_v * 1.0 + mus_d * MG + sfx_d * SG
mix = mix[:int(DUR * SR)]
mix *= .95 / np.abs(mix).max()
os.makedirs(os.path.join(D, 'audio'), exist_ok=True)
sf.write(os.path.join(D, 'audio', 'mix.wav'), np.stack([mix, mix], 1).astype(np.float32), SR)
print('mix', round(DUR, 2), 's')
