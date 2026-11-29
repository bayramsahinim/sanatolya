"""Voice + music + SFX for the long-form Ottoman history -> audio/mix.wav (-14 LUFS is set at the final mux).
Music ~14 dB under the voice, a bed per chapter; SFX sparse and soft (user: few effects, no crowd murmur, no "dun").
usage (repo root): python3 yumurta/stories/ottoman-en/mix.py"""
import json, os, re, sys
import numpy as np
import soundfile as sf
sys.path.insert(0, os.getcwd())
from cinecode import audio as A

D = os.path.dirname(os.path.abspath(__file__))
SR = A.SR
WORDS = json.load(open(os.path.join(D, 'voice', 'words.json')))['words']
CH = {c['n']: c['t'] for c in json.load(open(os.path.join(D, 'voice', 'chapters_t.json')))}
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())


def W(w, after=0.0, n=1):
    k = 0
    for x in WORDS:
        if x['start'] >= after and norm(x['word']) == norm(w):
            k += 1
            if k == n: return x['start']
    raise KeyError(w)


def load(p):
    x, s = sf.read(p, always_2d=True); x = x.mean(1)
    return A.resample(x, s, SR) if s != SR else x


voice = load(os.path.join(D, 'voice', 'voice.wav'))
DUR = WORDS[-1]['end'] + 2.2
N = int(DUR * SR) + SR
buf_v = np.zeros(N); buf_v[:len(voice)] = voice[:N]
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


def rumble(d, seed=1):
    n = int(d * SR); x = np.random.default_rng(seed).standard_normal(n)
    x = A.lp(x, 180); e = np.minimum(1, np.arange(n) / (.2 * SR)) * np.minimum(1, (n - np.arange(n)) / (.6 * SR))
    return x / (np.abs(x).max() + 1e-9) * e


def music(a, b, name, g):
    xf = 1.2; a0 = max(0, a - xf); seg = A.track(name, b - a0 + xf); m = len(seg); env = np.ones(m); k = int(xf * SR)
    env[:k] = np.linspace(0, 1, k); env[-k:] = np.linspace(1, 0, k); add(mus, seg * env, a0, g)


# ---- music: one bed per chapter (the chapter card is the seam)
plan = [(0, 'suspense'), (1, 'egypt'), (2, 'market'), (3, 'chase'), (4, 'chase'), (5, 'suspense'), (6, 'egypt'),
        (7, 'room'), (8, 'chase'), (9, 'market'), (10, 'suspense'), (11, 'warm')]
for i, (n, name) in enumerate(plan):
    a = CH[n] if n else .3
    b = CH[plan[i + 1][0]] + .4 if i + 1 < len(plan) else DUR
    if n == 8:                                   # Vienna (chase) -> the tulip party (festival) -> the revolt (suspense)
        t1, t2 = W('garden', a) - .5, W('poor', a) - .3
        music(a, t1, 'chase', .5); music(t1, t2, 'festival', .45); music(t2, b, 'suspense', .5); continue
    if n == 10:                                  # the deportations: a quiet bed, no beat
        t1, t2 = W('darkest', a) - .5, W('1918', a) - .5
        music(a, t1, 'suspense', .5); music(t1, t2, 'rain', .4); music(t2, b, 'suspense', .5); continue
    music(a, b, name, .5)

# ---- the bell at 0 s: very short and quiet
add(sfx, bell(660, .6, k=.15), 0.0, .5)

# ---- chapter cards: a soft swish
for n, t in CH.items():
    if n: S('swish', t + .02, .18)

# ---- key beats only
S('poof', W('earthquake') + .1, .2); add(sfx, rumble(2.4, 3), W('earthquake'), .25)
S('pop', W('Ottomans', W('twisted')), .18)
S('sparkle', W('Thunderbolt', 200), .18)
S('poof', W('shot', 300) - .05, .22)
S('whoosh', W('seventy') - .1, .16)
S('sparkle', W('Fatih'), .2)
S('pop', W('nineteen', 440), .16)
S('sparkle', W('Magnificent'), .18)
add(sfx, rumble(5.5, 5), W('charged') - .3, .22)
S('ding', W('Auspicious'), .16)
for k, w in enumerate(['cannons']): S('poof', W(w, 770) + .1, .22)
S('pop', W('pay', 790), .16)
S('swish', W('train', 940) - .1, .16)

env = A.envelope_follow(buf_v, .03, .4); env = env / (env.max() + 1e-9)
mus_d = mus * 10 ** (-6 * np.clip(env * 3, 0, 1) / 20)
mix = buf_v * 1.0 + mus_d * .2 + sfx * .5
mix = mix[:int(DUR * SR)]
mix *= .95 / np.abs(mix).max()
os.makedirs(os.path.join(D, 'audio'), exist_ok=True)
sf.write(os.path.join(D, 'audio', 'mix.wav'), np.stack([mix, mix], 1).astype(np.float32), SR)
print('mix', round(DUR, 2), 's')
