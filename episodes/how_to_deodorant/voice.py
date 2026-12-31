"""Narration for "How to Apply Deodorant": ONE energetic Fenrir take, split into lines by Whisper alignment,
laid back down with a beat after each step.

usage: python -m episodes.how_to_deodorant.voice    -> build/how_to_deodorant/voice.wav + timing.json
"""
import difflib
import json
import os
import re
import subprocess

import numpy as np

from cinecode import tts
from episodes.how_to_deodorant.script import LINES

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TAKES = os.path.join(ROOT, "assets", "audio", "tts_deodorant")
BUILD = os.path.join(ROOT, "build", "how_to_deodorant")
MODEL = os.environ.get("HD_MODEL", "gemini-3.8-flash-tts")
VOICE = os.environ.get("HD_VOICE", "Fenrir")
TAKE = os.path.join(TAKES, f"full_{VOICE.lower()}_v1.wav")
LEAD_IN = 0.08
TAIL = 1.2
TARGET_WPS = 3.0
MAX_TEMPO = 1.12
INNER_PAUSE = 0.22
# silence after each line: a beat after each step so the picture can do the step, short before the gags
GAP = {"hook": 0.45, "one": 0.45, "two": 0.2, "much": 0.5, "three": 0.4, "four": 0.65, "five": 0.4, "six": 0.25,
       "other": 0.45, "seven": 0.65, "eight": 0.55, "end": 0.0}
NUM = {}

DIRECTION = (
    "Read the text after the colon as the narrator of a funny step-by-step tutorial Short: a young man, bright, "
    "upbeat and full of energy, like a cheerful TV presenter teaching the easiest thing in the world as if it were "
    "very serious. Punchy and clear, a quick beat after each sentence. Shout the two short complaints in mock "
    "frustration, make the final congratulations big and celebratory, then say the very last words flat and "
    "deadpan:")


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
