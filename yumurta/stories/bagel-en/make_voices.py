"""Multi-voice narration: one TTS take per speaker, split per line, x1.12, joined in script order.
usage (repo root): python3 yumurta/stories/bagel-en/make_voices.py [model]"""
import json, os, sys, subprocess
import numpy as np, soundfile as sf
sys.path.insert(0, '.')
from cinecode import tts
D = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open('config/narrator_voice.json'))
model = sys.argv[1] if len(sys.argv) > 1 else CFG['model']
lines = [l.strip() for l in open(os.path.join(D, 'voice', 'script.txt')) if l.strip()]
SPK = {1: 'J', 10: 'Y', 12: 'D', 13: 'J', 16: 'Y', 18: 'J', 22: 'J'}
spk = [SPK.get(i, 'N') for i in range(len(lines))]
for i, l in enumerate(lines): print(i, spk[i], l[:60])
VOICE = {'N': CFG['voice'], 'J': 'Fenrir', 'D': 'Algenib', 'Y': 'Achird'}
NOTES = {
 'N': "Read the transcript as a gripping short story in a natural young American male voice, medium-fast, lightly sarcastic. "
      "The last question slow and thoughtful.",
 'J': "You are Jake, a laid-back young American guy talking to his best friend. Line 1 casual, asking a small favour. "
      "Line 2 a fake sad confession, a bit dramatic. Line 3 quiet, hurt and sincere, slow, with real pauses, not angry. "
      "Line 4 a short smug whisper on the phone, a little smile in the voice.",
 'D': "You are an older American dad, warm, greedy and over-friendly, sucking up to a rich young man. Gravelly, slow.",
 'Y': "You are a young American man. Line 1 a nervous excited whisper to your family. Line 2 fake calm and supportive, hiding panic.",
}
OUTD = 'assets/audio/tts_bagel'
pieces = {}
for s in 'NJDY':
    idx = [i for i in range(len(lines)) if spk[i] == s]
    txt = NOTES[s] + "\nLeave a clear pause of about one second between paragraphs.\nSpeak only the transcript below, nothing else.\n\n#### TRANSCRIPT\n" + "\n\n".join(lines[i].strip('"') for i in idx)
    p = f"{OUTD}/mv_{s}_{model}_{tts.text_hash(txt, VOICE[s], model)}.wav"
    a = tts.synth(txt, p, model, voice=VOICE[s])
    print(s, p, len(a) / tts.SR)
    W = json.load(open(p + '.words.json')) if os.path.exists(p + '.words.json') else None
    if W is None:
        subprocess.run([sys.executable, 'episodes/troy_en/words.py', p], check=True, capture_output=True)
        W = json.load(open(p + '.words.json'))
    t0 = 0.0
    if s != 'N':  # these takes read the director notes aloud: drop everything up to 'else.'
        k = max(n for n, w in enumerate(W) if w[2].lower().startswith('else'))
        t0 = (W[k][1] + W[k + 1][0]) / 2; W = W[k + 1:]
    if len(idx) == 1: pieces[idx[0]] = a[int(t0 * tts.SR):]; continue
    import re, difflib
    NUM = {'twenty': '20', 'thirty': '30', 'ten': '10', 'two': '2', 'hundred': '00'}
    nz = lambda w: NUM.get(re.sub(r"[^a-z0-9']", '', w.lower()), re.sub(r"[^a-z0-9']", '', w.lower()))
    st, owner = [], []
    for n, i in enumerate(idx):
        for w in lines[i].split(): st.append(nz(w)); owner.append(n)
    wt = [nz(w[2]) for w in W]
    m = {}
    for blk in difflib.SequenceMatcher(None, st, wt, autojunk=False).get_matching_blocks():
        for q in range(blk.size): m[blk.a + q] = blk.b + q
    b = [int(t0 * tts.SR)]
    for n in range(len(idx) - 1):
        last = max(q for q in range(len(st)) if owner[q] == n)
        cand = [q for q in m if q <= last]
        wi = m[max(cand)]
        # next line's first matched word
        nxt = min(q for q in m if q > last); wj = m[nxt]
        wi = max(wi, wj - 1 - (nxt - last - 1)) if False else wi
        b.append(int((W[wi][1] + W[wj][0]) / 2 * tts.SR) if wj == wi + 1 else int((W[wj - 1][1] + W[wj][0]) / 2 * tts.SR))
    b.append(len(a))
    for n, i in enumerate(idx): pieces[i] = a[b[n]:b[n + 1]]
def trim(x, SR=tts.SR, maxgap=.3):
    th = .02 * np.max(np.abs(x)); nz = np.where(np.abs(x) > th)[0]
    x = x[max(0, nz[0] - int(.03 * SR)): nz[-1] + int(.06 * SR)]
    # shorten long inner pauses to maxgap (20 ms crossfade)
    hop = int(.01 * SR); e = np.array([np.sqrt(np.mean(x[k:k + hop] ** 2)) for k in range(0, len(x) - hop, hop)])
    q = e < .02 * np.max(e); out = []; k = 0; last = 0
    while k < len(q):
        if q[k]:
            j = k
            while j < len(q) and q[j]: j += 1
            if (j - k) * .01 > maxgap + .05:
                a0 = (k + int(maxgap / 2 * 100)) * hop; b0 = (j - int(maxgap / 2 * 100)) * hop
                out.append(x[last:a0]); last = b0
            k = j
        else: k += 1
    out.append(x[last:])
    return np.concatenate(out)
GAP = {("N", "N"): .22}
out = []; prev = None
for i in range(len(lines)):
    x = trim(pieces[i])
    if prev is not None: out.append(np.zeros(int(GAP.get((prev, spk[i]), .3) * tts.SR), np.float32))
    out.append(x.astype(np.float32)); prev = spk[i]; print('  line', i, spk[i], round(len(x) / tts.SR / 1.12, 2))
raw = np.concatenate(out)
sf.write(f'{D}/voice/raw.wav', raw, tts.SR)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{D}/voice/raw.wav', '-af', 'atempo=1.12', f'{D}/voice/voice.wav'], check=True)
info = sf.info(f'{D}/voice/voice.wav'); print('voice.wav', info.duration)
json.dump(spk, open(f'{D}/voice/speakers.json', 'w'))
