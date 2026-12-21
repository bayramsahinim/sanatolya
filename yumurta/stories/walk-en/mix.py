"""Voice + music + SFX for How to walk (walk-en) -> audio/mix.wav (-14 LUFS is set at the final mux).
The user (Dec 2026): the effects must be clearly audible and the music must fill the pauses. So every effect is
normalised to its own loudness first and then placed a set number of dB under the voice (DB), and the music sits about
14 dB under the voice. Every cue is pinned to a word of voice/words.json.
usage (repo root): python3 yumurta/stories/walk-en/mix.py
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
            if k == n: return x['start']
    raise KeyError(w)
def load(p):
    x, s = sf.read(p, always_2d=True); x = x.mean(1)
    return A.resample(x, s, SR) if s != SR else x
rms = lambda x: np.sqrt((x ** 2).mean()) + 1e-12
def loud(x):                                   # the loudest 50 ms of a sound (its "hit" level)
    h = int(.05 * SR); return max(rms(x[i:i + h]) for i in range(0, max(1, len(x) - h), h // 2))

voice = load(os.path.join(D, 'voice', 'voice.wav'))
DUR = np.ceil((WORDS[-1]['end'] + 1.0) * 30) / 30          # = the picture
N = int(DUR * SR) + SR
buf_v = np.zeros(N); buf_v[:len(voice)] = voice[:N]
VL = np.sqrt(np.mean(voice[np.abs(voice) > .02] ** 2))      # the voice's speech level
mus = np.zeros(N); sfx = np.zeros(N)
def add(buf, x, t, g=1.0):
    i0 = int(max(0, t) * SR); m = min(len(x), N - i0)
    if m > 0: buf[i0:i0 + m] += np.asarray(x[:m]) * g
def S(name, t, db=-8, cut=None):
    """an effect whose hit sits db under the voice's speech level"""
    x = A.get_sfx(name).astype(float)
    if cut: x = x[:int(cut * SR)] * np.minimum(1, (int(cut * SR) - np.arange(int(cut * SR))) / (.03 * SR))
    add(sfx, x * VL * 10 ** (db / 20) / loud(x), t)
def bell(f=660, d=.6, k=.15):
    tt = np.arange(int(d * SR)) / SR
    parts = [(.5, .5, 3.2), (1, 1, 2.4), (1.19, .55, 1.9), (1.5, .35, 1.5), (2, .7, 1.3), (2.51, .3, .8), (2.66, .25, .7), (3.01, .22, .6)]
    x = sum(a * np.sin(2 * np.pi * f * r * tt) * np.exp(-tt / (tau * k)) for r, a, tau in parts)
    x *= np.minimum(1, tt / .002) * np.clip((d - tt) / (.4 * d), 0, 1); return x / np.abs(x).max()
def music(a, b, name, g=1.0):
    xf = .25; a0 = max(0, a - xf); seg = A.track(name, b - a0 + xf); m = len(seg); env = np.ones(m); k = int(xf * SR)
    env[:k] = np.linspace(0, 1, k); env[-k:] = np.linspace(1, 0, k); add(mus, seg / rms(seg) * g, a0)

# ---- music: the quirky tutorial bed, then a warm, bright one for the congratulations
# (the quirky and festival loops have dead rests in them; a soft warm pad under them keeps the bed from ever dropping out)
music(0.0, W('Congratulations') - .1, 'quirky', .8); music(0.0, W('Congratulations') - .1, 'warm', .5)
music(W('Congratulations') - .1, DUR + .3, 'festival', .7); music(W('Congratulations') - .1, DUR + .3, 'warm', .6)
# ---- the bell: the same short quiet "tin" at frame 0
add(sfx, bell(), 0.0, VL * .5)

# ---- the hook: he wobbles, arms flailing, a nervous gulp
S('swish', .12, -14); S('swish', .7, -15); S('gulp', .95, -12)
# ---- Step 1. Left foot. / Step 2. Right foot.: a whoosh on each cut, the knee goes up (slide), the stomp lands
for n in (1, 2, 3): S('whoosh', W('Step', n) - .14, -16)
S('slide_up', W('Left') + .02, -14); S('step_heavy', W('Left') + .58, -7); S('thud', W('Left') + .6, -12)
S('slide_up', W('Right') + .02, -14); S('step_heavy', W('Right') + .5, -7); S('thud', W('Right') + .52, -12)
# ---- walking: a footstep on every plant (two steps a second)
for a, b in ((W('Keep') - .05, W('Congratulations') - .12), (W("You're") - .05, W('Send') - .25)):
    t = a + .25
    while t < b: S('step', t, -12); t += .5
# ---- Congratulations!: the fanfare, the confetti pop, the landing
S('tada', W('Congratulations') - .08, -6); S('pop', W('Congratulations') - .04, -10); S('thud', W('Congratulations') + .42, -14)
S('sparkle', W("You're") + .1, -18)
# ---- Send this...: the point and the wink
S('swish', W('Send') - .05, -14); S('click', W('Send') + .5, -16)
# ---- What should Kyle learn next?: the thought bubble pops up; Subscribe: the button pops, the tap, the bell
S('pop', W('Kyle') - .1, -11); S('boing', W('Kyle') + .05, -18)
S('pop', W('Subscribe') - .12, -9); S('click', W('Subscribe') + .45, -6); S('ding', W('Subscribe') + .47, -8); S('sparkle', W('Subscribe') + .5, -14)

env = A.envelope_follow(buf_v, .03, .4); env = env / (env.max() + 1e-9)
duck = np.clip(env * 3, 0, 1)
mus_d = mus * VL * 10 ** ((-10 - 6 * duck) / 20)          # ~14 dB under the voice while he talks, a little up in the pauses
sfx_d = sfx * 10 ** (-2 * duck / 20)
mix = buf_v + mus_d + sfx_d
mix = mix[:int(DUR * SR)]
mix *= .95 / np.abs(mix).max()
os.makedirs(os.path.join(D, 'audio'), exist_ok=True)
sf.write(os.path.join(D, 'audio', 'mix.wav'), np.stack([mix, mix], 1).astype(np.float32), SR)
print('mix', round(DUR, 2), 's')
