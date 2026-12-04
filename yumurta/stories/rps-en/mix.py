"""Voice + music + SFX for the rock-paper-scissors story -> audio/mix.wav (-14 LUFS is set at the final mux).
Measured on the reference (r11): the music sits ~14 dB under the voice, and there is roughly one small SFX per second.
Every cue is pinned to a word of voice/words.json, like the picture.
usage (repo root): python3 yumurta/stories/rps-en/mix.py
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


# ---- music: quirky for the face-off and the twins; suspense for the slips; quirky again for the science; warm payoff
music(.3, W('Write') - .2, 'quirky', .5)
music(W('Write') - .2, W("Christie's", 4) - .1, 'suspense', .45)
music(W("Christie's", 4) - .1, W('So', 2) - .1, 'quirky', .5)
music(W('So', 2) - .1, DUR, 'warm', .6)

# ---- the bell: the same short quiet "tin" at frame 0
add(sfx, bell(660, .6, k=.15), 0.0, .5)

# ---- SFX: soft, pinned to the picture (hook gets a few action sounds; no murmur, no dun)
for k, w in enumerate(('rock,', 'paper,', 'scissors...')): S('pop', W(w) - .02, .12 + .02 * k)   # the three icons
S('whoosh', W('millions.') - .25, .1)
S('swish', W('see,') - .1, .1)
S('sparkle', W('Cézanne') + .1, .1)
S('click', W("couldn't") + .1, .08)
S('boing', W('play.') - .05, .1)                       # the boss jumps up, fist in the air
S('scratch', W('Write') + .2, .1)                      # pen on a slip
S('ding', W('Winner') + .05, .1)
S('slide_down', W('shrugged.') - .05, .08)
S('beep2', W('asked') + .1, .08)                        # the phone call to the experts
for k in range(6): S('click', W('eleven-year-old') + .3 + k * .22, .05)   # little fist pumps at the desk
S('wah', W('obvious.') - .05, .07)
S('swish', W('Scissors', 2) - .05, .1)
S('scratch', W('wrote') + .05, .09)
S('scratch', W('wrote', 2) + .05, .09)
S('flap', W('paper', 4) - .05, .1)
S('tada', W("Christie's", 4) - .05, .12)
S('gasp', W('won.') + .25, .08)
S('click', W('Lucky?') + .1, .07)
S('swish', W('Scientists') - .1, .1)
for k in range(8): S('click', W('three') + k * .25, .045)                  # hands pumping in the lab
S('sparkle', W('hidden') + .05, .11)
S('pop', W('Winners') + .05, .09); S('pop', W('repeat') + .1, .09)
S('pop', W('Losers') + .05, .09); S('whoosh', W('switch...') + .05, .08); S('pop', W('beat') + .05, .1)
S('ding', W('secret') - .05, .1)
S('pop', W('lose,') + .05, .09); S('pop', W('beats', 2) + .15, .09)
S('pop', W('win,') + .05, .09); S('pop', W('beats', 3) + .15, .09)
S('swish', W('turned') - .1, .08)
S('cheer', W('you', 5) + .15, .07)
S('sparkle', W('you', 5) + .2, .1)
S('ding', W('Follow') + .3, .12)

mus_d = mus * 10 ** (-0 / 20)
env = A.envelope_follow(buf_v, .03, .4); env = env / (env.max() + 1e-9)
mus_d = mus * 10 ** (-9 * np.clip(env * 3, 0, 1) / 20)
mix = buf_v * 1.0 + mus_d * .2 + sfx * .5
mix = mix[:int(DUR * SR)]
mix *= .95 / np.abs(mix).max()
os.makedirs(os.path.join(D, 'audio'), exist_ok=True)
sf.write(os.path.join(D, 'audio', 'mix.wav'), np.stack([mix, mix], 1).astype(np.float32), SR)
print('mix', round(DUR, 2), 's')
