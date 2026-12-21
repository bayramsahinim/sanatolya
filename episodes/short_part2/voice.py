"""Narration for "3 MORE Secret Advantages of Being Short", paced like part 1 (measured: 2.9 words/s, 0.45-0.7 s of
silence after every sentence, the joke lands in that pause).

ONE Gemini TTS take of the whole script (calm, confident, a little deadpan young male narrator), split into its
lines by Whisper word alignment, each line tightened inside, then laid back down with part 1's gaps.

usage: python -m episodes.short_part2.voice    -> build/short_part2/voice.wav + timing.json
"""
import difflib
import json
import os
import re
import subprocess

import numpy as np

from cinecode import tts
from episodes.short_part2.script import LINES

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TAKES = os.path.join(ROOT, "assets", "audio", "tts_short2")
BUILD = os.path.join(ROOT, "build", "short_part2")
MODEL = os.environ.get("S2_MODEL", "gemini-3.8-flash-tts")
VOICE = os.environ.get("S2_VOICE", "Orus")
TAKE = os.path.join(TAKES, f"full_{VOICE.lower()}_v1.wav")
LEAD_IN = 0.12
TAIL = 1.1             # part 1 ran 1.6 s past the last word (end sting); no outro card
TARGET_WPS = 3.0      # part 1: 2.9 (speech only, pauses included)
MAX_TEMPO = 1.15
INNER_PAUSE = 0.30    # longest pause kept inside a line ("..." beats)
# silence after each line (part 1: 0.45-0.7 s; longer after the number titles and before each punch)
GAP = {"hook": 0.6, "one": 0.5, "t1": 0.45, "s1": 0.3, "x1": 0.7, "two": 0.5, "t2": 0.45, "s2": 0.5, "x2": 0.7,
       "three": 0.5, "t3": 0.45, "s3": 0.5, "x3": 0.65, "end": 0.0}
NUM = {"3": "three", "12": "twelve", "25": "twentyfive", "twenty": "twenty", "its": "its"}

DIRECTION = (
    "Read this like the narrator of a funny, relatable YouTube Short: a young man, calm, confident and a little "
    "deadpan, clear and warm, full voice, never whispering, never shouting. Short sentences, each one a small joke: "
    "say the setup plainly, then let the punchline land dry and slow, with a tiny smile in the voice. Leave a clear "
    "pause after every sentence. Normal, relaxed pace, not rushed:")


def _whisper(a):
    from faster_whisper import WhisperModel
    from scipy.signal import resample_poly
    m = WhisperModel("small.en", device="cpu", compute_type="int8")
    segs, _ = m.transcribe(resample_poly(a, 2, 3).astype(np.float32), word_timestamps=True, vad_filter=False)
    return [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]


def _norm(w):
    w = re.sub(r"[^a-z0-9]", "", w.lower())
    return NUM.get(w, w)


def _tighten(a, sr, keep_s):
    hop = int(0.01 * sr)
    n = len(a) // hop
    db = 20 * np.log10(np.sqrt((a[: n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-9)
    silent = db < db.max() - 38
    out, i, keep = [], 0, int(keep_s / 0.01)
    while i < n:
        if silent[i]:
            j = i
            while j < n and silent[j]:
                j += 1
            take = min(j - i, keep)
            out += [a[i * hop:(i + take // 2) * hop], a[(j - (take - take // 2)) * hop:j * hop]]
            i = j
        else:
            out.append(a[i * hop:(i + 1) * hop])
            i += 1
    out.append(a[n * hop:])
    return np.concatenate(out)


def _lines_from_take(a, sr):
    words = _whisper(a)
    hyp = [(_norm(w), s, e) for w, s, e in words]
    ref = [(_norm(w), li) for li, (_, t) in enumerate(LINES) for w in t.replace("...", " ").split()]
    sm = difflib.SequenceMatcher(a=[r[0] for r in ref], b=[h[0] for h in hyp], autojunk=False)
    hits = {}
    for blk in sm.get_matching_blocks():
        for q in range(blk.size):
            hits.setdefault(ref[blk.a + q][1], []).append(hyp[blk.b + q])
    # the model may read the direction aloud: the script starts at the LAST "being short" before line 2
    out = []
    hop = int(0.01 * sr)
    env = np.array([np.sqrt(np.mean(a[i * hop:(i + 1) * hop] ** 2)) for i in range(len(a) // hop)])
    quiet = 20 * np.log10(env + 1e-9) < 20 * np.log10(env.max()) - 38
    for li, (l, t) in enumerate(LINES):
        if li not in hits:
            raise RuntimeError(f"line {l!r} not found: {[h[0] for h in hyp]}")
        h = hits[li]
        t0, t1 = h[0][1], h[-1][2]
        # snap: start back to the sound onset (not into the previous line), end forward to the first silence
        prev = hits[li - 1][-1][2] + 0.05 if li - 1 in hits else 0.0
        k = int(t0 * 100)
        while k - 1 > prev * 100 and not quiet[k - 1]:
            k -= 1
        s = k
        k = int(t1 * 100)
        nxt = hits[li + 1][0][1] - 0.03 if li + 1 in hits else len(a) / sr
        while k < len(quiet) - 1 and k < nxt * 100 and not quiet[k]:
            k += 1
        e = min(k + 4, int(nxt * 100))
        x = a[max(0, s - 2) * hop:e * hop].copy()
        x[-int(0.02 * sr):] *= np.linspace(1, 0, int(0.02 * sr))
        out.append(_tighten(x, sr, INNER_PAUSE))
    return out


def build():
    sr = tts.SR
    os.makedirs(BUILD, exist_ok=True)
    script = " ".join(t for _, t in LINES)
    a = tts.synth(DIRECTION + "\n\n" + script, TAKE, MODEL, VOICE)
    clips = _lines_from_take(a, sr)
    speech = sum(len(c) for c in clips) / sr
    n_words = sum(len(t.replace("...", " ").split()) for _, t in LINES)
    total_gaps = sum(GAP.values()) + LEAD_IN
    tempo = min(MAX_TEMPO, max(1.0, speech / max(1.0, n_words / TARGET_WPS - total_gaps)))
    print(f"speech {speech:.2f}s, {n_words} words, tempo {tempo:.3f}")
    parts, t, lines = [np.zeros(int(LEAD_IN * sr), np.float32)], LEAD_IN, {}
    for (l, txt), x in zip(LINES, clips):
        raw, sped = os.path.join(BUILD, f"l_{l}.wav"), os.path.join(BUILD, f"l_{l}_s.wav")
        tts.write_wav(raw, x.astype(np.float32))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", f"atempo={tempo}", "-ar", str(sr), sped],
                       check=True)
        x = tts.read_wav(sped)
        hop = int(0.02 * sr)
        r = np.sqrt((x[: len(x) // hop * hop].reshape(-1, hop) ** 2).mean(1))
        x = x / (np.percentile(r, 90) + 1e-9) * 0.12
        parts += [x, np.zeros(int(GAP[l] * sr), np.float32)]
        lines[l] = {"start": round(t, 3), "end": round(t + len(x) / sr, 3), "text": txt}
        t += len(x) / sr + GAP[l]
    parts.append(np.zeros(int(TAIL * sr), np.float32))
    v = np.concatenate(parts)
    v = v / (np.abs(v).max() + 1e-9) * 0.7
    tts.write_wav(os.path.join(BUILD, "voice.wav"), v)
    # word times inside each line (Whisper on the laid-down line)
    words = _whisper(v)
    for l, info in lines.items():
        ws = info["text"].replace("...", " ").split()
        hw = [(w, s, e) for w, s, e in words if info["start"] - 0.15 <= s < info["end"] + 0.05]
        sm = difflib.SequenceMatcher(a=[_norm(w) for w in ws], b=[_norm(w) for w, _, _ in hw], autojunk=False)
        at = {}
        for blk in sm.get_matching_blocks():
            for q in range(blk.size):
                at[blk.a + q] = max(info["start"], hw[blk.b + q][1])
        times, last = [], info["start"]
        for i, w in enumerate(ws):
            if i in at:
                last = at[i]
            else:  # unmatched: just after the previous word
                nxt = next((at[j] for j in range(i + 1, len(ws)) if j in at), info["end"])
                last = last + (nxt - last) / 2 if i else info["start"]
            times.append((w, round(last, 3)))
        info["words"] = times
    dur = round(len(v) / sr, 3)
    json.dump({"duration": dur, "tempo": tempo, "lines": lines}, open(os.path.join(BUILD, "timing.json"), "w"),
              indent=1)
    for l, info in lines.items():
        print(f"  {info['start']:6.2f}-{info['end']:6.2f} {l:6s} {info['text']}")
    print(f"total {dur:.2f}s")


if __name__ == "__main__":
    build()
