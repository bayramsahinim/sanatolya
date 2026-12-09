"""Narration: one Gemini TTS take (voice Fenrir, ~170 Hz like the refs) of the whole script, tightened,
sped to the reference rate (~4 words/s), word-timed.

usage: python -m episodes.minecraft_size.voice
Writes build/minecraft_size/voice.wav and timing.json (line + word times from Whisper).

Steps: cut the spoken style direction off the front of the take (the model read it aloud),
shorten pauses to at most MAX_PAUSE, speed up by TEMPO with pitch kept (atempo), then
align Whisper word timestamps to the script words.
"""
import difflib
import json
import os
import re
import subprocess

import numpy as np

from cinecode import tts
from episodes.minecraft_size.script import LINES, SCRIPT, DIRECTION

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TAKE = os.path.join(ROOT, "assets", "audio", "tts_minecraft", "full_fenrir_v1.wav")  # gemini-3.8-flash-lite-tts, Fenrir
MODEL, VOICE = "gemini-3.8-flash-lite-tts", "Fenrir"
BUILD = os.path.join(ROOT, "build", "minecraft_size")
LEAD_IN = 0.08
MAX_PAUSE = 0.22
TARGET_WPS = 4.0  # reference average 3.9
MAX_TEMPO = 1.15
TAIL = 0.05
NUM = {"7": "seven", "1": "one", "30": "thirty", "60": "sixty", "36": "three point six", "510": "five hundred ten",
       "5": "five", "160": "a hundred and sixty", "18": "eighteen", "w": "w", "kids": "kids"}


def _whisper(a):
    from faster_whisper import WhisperModel
    from scipy.signal import resample_poly
    m = WhisperModel("small.en", device="cpu", compute_type="int8")
    segs, _ = m.transcribe(resample_poly(a, 2, 3).astype(np.float32), word_timestamps=True)
    return [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]


def _norm(w):
    w = re.sub(r"[^a-z0-9]", "", w.lower())
    return NUM.get(w, w)


def _tighten(a, sr):
    hop = int(0.01 * sr)
    n = len(a) // hop
    db = 20 * np.log10(np.sqrt((a[: n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-9)
    silent = db < np.percentile(db, 95) - 30  # breaths count as pause too
    out, i, keep = [], 0, int(MAX_PAUSE / 0.01)
    while i < n:
        if silent[i]:
            j = i
            while j < n and silent[j]:
                j += 1
            L = j - i
            take = L if L <= keep else keep
            out.append(a[i * hop:(i + take // 2) * hop])
            out.append(a[(j - (take - take // 2)) * hop:j * hop])
            i = j
        else:
            out.append(a[i * hop:(i + 1) * hop])
            i += 1
    return np.concatenate(out)


def build():
    if not os.path.exists(TAKE):
        tts.synth(DIRECTION + " " + SCRIPT, TAKE, MODEL, VOICE)
    a = tts.read_wav(TAKE)
    sr = tts.SR
    words = _whisper(a)
    first = next(k for k in range(len(words) - 2) if [_norm(x[0]) for x in words[k:k + 2]] == ["every", "single"])
    a = a[int(max(0, words[first][1] - 0.05) * sr):]
    a = _tighten(a, sr)
    os.makedirs(BUILD, exist_ok=True)
    raw, sped = os.path.join(BUILD, "voice_tight.wav"), os.path.join(BUILD, "voice_sped.wav")
    tts.write_wav(raw, a.astype(np.float32))
    n_words = sum(len(t.split()) for _, t in LINES)
    tempo = min(MAX_TEMPO, max(1.0, (len(a) / sr) / (n_words / TARGET_WPS)))
    print(f"tightened {len(a) / sr:.2f}s -> tempo {tempo:.3f}")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", f"atempo={tempo}", "-ar", str(sr), sped], check=True)
    a = tts.read_wav(sped)
    a = np.concatenate([np.zeros(int(LEAD_IN * sr), np.float32), a, np.zeros(int(TAIL * sr), np.float32)])
    a = a / (np.abs(a).max() + 1e-9) * 0.7
    tts.write_wav(os.path.join(BUILD, "voice.wav"), a)
    total = len(a) / sr
    # word timing: Whisper on the final track, aligned to the script words
    ww = _whisper(a)
    hyp = []
    for w, s, e in ww:
        for part in _norm(w).split():
            hyp.append((part, s, e))
    disp = [(l, w) for l, t in LINES for w in t.replace("...", " ").split()]
    ref = []
    for k, (_, w) in enumerate(disp):
        for part in _norm(w).split() or [""]:
            ref.append((part, k))
    sm = difflib.SequenceMatcher(a=[r[0] for r in ref], b=[h[0] for h in hyp], autojunk=False)
    t_of = {}
    for blk in sm.get_matching_blocks():
        for q in range(blk.size):
            k = ref[blk.a + q][1]
            t_of.setdefault(k, (hyp[blk.b + q][1], hyp[blk.b + q][2]))
    known = sorted(t_of)
    for k in range(len(disp)):  # interpolate unmatched words
        if k not in t_of:
            lo = max([j for j in known if j < k], default=None)
            hi = min([j for j in known if j > k], default=None)
            if lo is None:
                t_of[k] = (t_of[hi][0], t_of[hi][0])
            elif hi is None:
                t_of[k] = (t_of[lo][1], t_of[lo][1])
            else:
                f = (k - lo) / (hi - lo)
                x = t_of[lo][1] + f * (t_of[hi][0] - t_of[lo][1])
                t_of[k] = (x, x)
    timing, k = {}, 0
    for l, t in LINES:
        n = len(t.replace("...", " ").split())
        ws = [(disp[k + i][1], round(t_of[k + i][0], 3)) for i in range(n)]
        timing[l] = {"start": ws[0][1], "end": round(t_of[k + n - 1][1], 3), "words": ws}
        k += n
    json.dump({"duration": round(total, 3), "lines": timing}, open(os.path.join(BUILD, "timing.json"), "w"), indent=1)
    print(f"voice track {total:.2f}s, {len(known)}/{len(disp)} words matched")
    for l, v in timing.items():
        print(f"  {l:8s} {v['start']:6.2f}-{v['end']:6.2f}  " + " ".join(f"{w}@{s:.2f}" for w, s in v["words"]))


if __name__ == "__main__":
    build()
