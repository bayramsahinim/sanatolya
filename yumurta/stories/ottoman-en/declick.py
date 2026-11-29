"""Remove the clicks at the seams of voice/voice.wav (where TTS chunks and chapter pauses were joined) without moving
any sample: every run of digital silence gets 15 ms fades on its edges, and a sliver of sound shorter than 120 ms
standing alone between two silences (a click) is zeroed. usage (repo root): python3 yumurta/stories/ottoman-en/declick.py"""
import os, numpy as np, soundfile as sf
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'voice', 'voice.wav')
v, sr = sf.read(p, dtype='float32')
z = np.abs(v) < 1e-7
runs, i, n = [], 0, len(v)
while i < n:
    if z[i]:
        j = i
        while j < n and z[j]: j += 1
        if j - i > int(.08 * sr): runs.append((i, j))
        i = j
    else: i += 1
fixed = 0
for (a0, a1), (b0, b1) in zip(runs, runs[1:]):
    if b0 - a1 < int(.25 * sr): print("sliver", round(a1 / sr, 2), round((b0 - a1) / sr, 2)); v[a1:b0] = 0; fixed += 1
f = int(.015 * sr)
for a, b in runs:
    if a > f: v[a - f:a] *= np.linspace(1, 0, f)
    if b + f < n: v[b:b + f] *= np.linspace(0, 1, f)
sf.write(p, v, sr); print('runs', len(runs), 'slivers zeroed', fixed)
