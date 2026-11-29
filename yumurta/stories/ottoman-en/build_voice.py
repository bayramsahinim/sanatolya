"""Join the TTS chunks into voice/voice.wav, time every script word (Whisper + sequence alignment, as in align.py of the
shorts) and open a pause before each chapter (the chapter card plays in it). Writes voice/voice.wav, voice/words.json,
voice/chapters_t.json ([{n, title, t}] with t = time the chapter card starts).
usage (repo root): python3 yumurta/stories/ottoman-en/build_voice.py"""
import difflib, glob, json, os, re, subprocess, sys
import numpy as np, soundfile as sf
D = os.path.dirname(os.path.abspath(__file__)); V = os.path.join(D, 'voice')
GAP_CHUNK, GAP_CHAPTER = .5, 1.6
chunks = []
for i in range(7):
    f = sorted(glob.glob(f'assets/audio/tts_ottoman/chunk{i:02d}_*.wav'), key=os.path.getmtime)[-1]
    a, sr = sf.read(f, dtype='float32'); chunks.append(a if a.ndim == 1 else a.mean(1))
raw = np.concatenate([np.concatenate([c, np.zeros(int(GAP_CHUNK * sr), 'float32')]) for c in chunks])
rawp = os.path.join(V, 'voice_raw.wav'); sf.write(rawp, raw, sr)
if not os.path.exists(rawp + '.words.json') or os.path.getmtime(rawp + '.words.json') < os.path.getmtime(rawp):
    subprocess.run([sys.executable, 'episodes/troy_en/words.py', rawp], check=True, capture_output=True)
ww = json.load(open(rawp + '.words.json'))
lines = [l for l in open(os.path.join(V, 'script.txt')).read().splitlines() if l.strip()]
script = ' '.join(lines).split()
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
a, b = [norm(x) for x in script], [norm(x[2]) for x in ww]
out = [None] * len(script)
for tag, i0, i1, j0, j1 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
    if tag == 'equal':
        for k in range(i1 - i0): out[i0 + k] = list(ww[j0 + k][:2])
    elif j1 > j0:
        s, e = ww[j0][0], ww[j1 - 1][1]; n = i1 - i0
        for k in range(n): out[i0 + k] = [s + (e - s) * k / n, s + (e - s) * (k + 1) / n]
for i in range(len(out)):
    if out[i] is None:
        p = out[i - 1][1] if i else 0
        nx = next((o[0] for o in out[i + 1:] if o), p + .2)
        out[i] = [p, min(nx, p + .15)]
# chapter starts (word index of each chapter's first word)
chaps = json.load(open(os.path.join(V, 'chapters.json')))
li, starts = 0, []
lw = [len(l.split()) for l in lines]
for n, title, cnt in chaps:
    starts.append((n, title, sum(lw[:li]))); li += cnt
# insert a pause before every chapter but the first: cut in the silence just before its first word
cuts = []
for n, title, wi in starts[1:]:
    t = (out[wi - 1][1] + out[wi][0]) / 2; cuts.append(t)
segs, prev, shift = [], 0, 0
for t in cuts:
    segs += [raw[int(prev * sr):int(t * sr)], np.zeros(int(GAP_CHAPTER * sr), 'float32')]; prev = t
segs.append(raw[int(prev * sr):])
voice = np.concatenate(segs)
def sh(t): return t + GAP_CHAPTER * sum(1 for c in cuts if t > c)
words = [{'word': w, 'start': round(sh(s), 3), 'end': round(sh(e), 3)} for w, (s, e) in zip(script, out)]
sf.write(os.path.join(V, 'voice.wav'), voice, sr)
json.dump({'words': words}, open(os.path.join(V, 'words.json'), 'w'))
ct = [{'n': n, 'title': title, 'w': wi, 't': round(words[wi]['start'] - (GAP_CHAPTER - .2 if n else 0), 3)} for n, title, wi in starts]
json.dump(ct, open(os.path.join(V, 'chapters_t.json'), 'w'), indent=1)
print(len(words), 'words; voice', round(len(voice) / sr, 1), 's')
for c in ct: print(c)
