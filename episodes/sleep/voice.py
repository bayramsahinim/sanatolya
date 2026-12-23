"""How to Sleep Short narration: Gemini TTS takes that hold one or two lines each (Fenrir; the girlfriend is Leda), tightened, sped to the reference rate (~4 words/s), word-timed.

usage: python -m episodes.sleep.voice
Writes build/sleep/voice.wav and timing.json (line + word times from Whisper).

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
from episodes.sleep.script import GIRL, LINES, TAKES as TK

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TAKES = os.path.join(ROOT, "assets", "audio", "tts_sleep")  # v1_<line>.wav, gemini-3.8-flash-tts, Fenrir
MODEL, VOICE = "gemini-3.8-flash-tts", "Fenrir"
BUILD = os.path.join(ROOT, "build", "sleep")
LEAD_IN = 0.08
MAX_PAUSE = 0.22
TARGET_WPS = 4.0  # reference average 3.9
MAX_TEMPO = 1.36  # the fallback model drawls: its slow lines are brought up to a natural pace, never past it
TAIL = 0.05
NUM = {"one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6", "awe": "aww", "aw": "aww", "oh": "aww", "ah": "aww", "ok": "okay"}


_M = {}


def _whisper(a):
    from faster_whisper import WhisperModel
    from scipy.signal import resample_poly
    m = _M.setdefault(0, None) or _M.update({0: WhisperModel("small.en", device="cpu", compute_type="int8")}) or _M[0]
    segs, _ = m.transcribe(resample_poly(a, 2, 3).astype(np.float32), word_timestamps=True)
    return [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]


def _norm(w):
    w = re.sub(r"[^a-z0-9]", "", w.lower())
    return NUM.get(w, w)


def _tighten(a, sr, max_pause=None):
    hop = int(0.01 * sr)
    n = len(a) // hop
    db = 20 * np.log10(np.sqrt((a[: n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-9)
    silent = db < np.percentile(db, 95) - 30  # breaths count as pause too
    out, i, keep = [], 0, int((max_pause or MAX_PAUSE) / 0.01)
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


def _rms(x):
    x = x[np.abs(x) > 0.02]
    return float(np.sqrt((x ** 2).mean())) if len(x) else 1.0


def _lines(name, ids, voice, direction):
    """A take: synthesize (once), cut the spoken direction, split it into its lines at the pauses between them."""
    path = os.path.join(TAKES, f"v1_{name}.wav")
    fb = path.replace("v1_", "v1fb_")
    D = dict(LINES)
    if not os.path.exists(path) and os.path.exists(fb):
        path = fb
    if not os.path.exists(path):
        tts.synth(direction + " " + " ... ".join(D[l] for l in ids), path, MODEL, voice)
    a, sr = tts.read_wav(path), tts.SR
    words = _whisper(a)
    hyp = [_norm(x[0]) for x in words]
    print(name, " ".join(x[0] for x in words))
    out, k = {}, len(hyp)
    spans = []
    for l in reversed(ids):                                    # from the end: the direction is at the front
        ref = [_norm(x) for x in D[l].split()]
        best = max(range(0, k), key=lambda q: (difflib.SequenceMatcher(None, ref, hyp[q:min(k, q + len(ref))]).ratio(), q))
        e = min(k, best + len(ref)) - 1
        spans.append((l, words[best][1], words[e][2]))
        k = best
    spans.reverse()
    hop = int(0.01 * sr)
    db = np.array([20 * np.log10(np.sqrt(np.mean(a[i:i + hop] ** 2)) + 1e-9) for i in range(0, len(a) - hop, hop)])
    lim = np.percentile(db, 95) - 32
    for q, (l, s0, e0) in enumerate(spans):
        lo = spans[q - 1][2] if q else max(0, s0 - 0.3)        # widen to the silence around the line
        hi = spans[q + 1][1] if q + 1 < len(spans) else min(len(a) / sr, e0 + 0.45)
        i0, i1 = int(s0 * 100), min(len(db) - 1, int(e0 * 100))
        while i0 > lo * 100 and db[i0 - 1] > lim:
            i0 -= 1
        while i1 < hi * 100 - 1 and i1 < len(db) - 1 and db[i1:i1 + 10].max() > lim:   # over the gap before a final t / c
            i1 += 1
        for k9 in range(int(words[-1][1] * 100) if q + 1 == len(spans) else i1, i1):   # Gemini's burst at the end of a take
            if np.abs(a[k9 * hop:(k9 + 1) * hop]).max() > 0.88 and k9 * hop > len(a) - 0.3 * sr:
                i1 = k9 - 3
                break
        print("   ", l, "words", round(s0, 2), round(e0, 2), "cut", i0 / 100, i1 / 100, "of", round(len(a) / sr, 2))
        x = a[max(0, i0 - 3) * hop:(i1 + 2) * hop].copy()
        fo = int(0.03 * sr)
        x[-fo:] *= np.linspace(1, 0, fo)
        x[:fo // 3] *= np.linspace(0, 1, fo // 3)
        out[l] = _tighten(x, sr, PACE[l][1])
        if l in PIECES:                                        # the splitter lost "One": cut this line by hand, sleepy numbers and all
            q = []
            for a0, b0, g0 in PIECES[l]:
                y = a[int(a0 * sr):int(b0 * sr)].copy()
                y[:240] *= np.linspace(0, 1, 240)
                y[-720:] *= np.linspace(1, 0, 720)
                q += [y, np.zeros(int(g0 * sr), np.float32)]
            out[l] = np.concatenate(q)
    return out


# per line: (target words/s, longest pause kept, silence after it: the reaction shots live there)
PACE = {"hook": (3.2, .12, .22), "s1": (3.4, .16, .35), "rest": (3.5, .1, .3), "what": (2.6, .16, .95), "s2": (3.4, .12, .2), "cnt": (2.5, .26, .3),
        "s3": (3.4, .1, .75), "fin": (1.9, .3, .65), "not": (3.3, .2, .75), "s4": (3.1, .12, .95), "morn": (3.4, .3, .35), "baby": (2.8, .2, .35),
        "come": (3.4, .25, 1.35), "only": (3.2, .1, .75), "end": (3.8, .16, .15), "awake": (2.6, .15, 1.2)}

PIECES = {"cnt": [(3.2, 4.68, .08), (5.68, 7.38, .08), (8.52, 9.98, .5), (11.0, 11.5, .28), (11.6, 12.56, 0)]}  # take seconds, pause after
SLOW = {"hook": 0.95}  # the title must be understood at the first go


def build():
    sr = tts.SR
    os.makedirs(BUILD, exist_ok=True)
    clips = {}
    for t in TK:
        clips.update(_lines(*t))
    parts, spans, pos = [], {}, LEAD_IN
    for l, t in LINES:
        wps, pause, gap = PACE[l]
        x, n = clips[l], len(t.split())
        tempo = SLOW.get(l) or min(MAX_TEMPO, max(1.0, (len(x) / sr) / (n / wps)))
        raw, sped = os.path.join(BUILD, f"vl_{l}.wav"), os.path.join(BUILD, f"vl_{l}_sped.wav")
        tts.write_wav(raw, x.astype(np.float32))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", f"atempo={tempo}", "-ar", str(sr), sped], check=True)
        x = tts.read_wav(sped)
        hop = int(0.02 * sr)
        r = np.sqrt((x[: len(x) // hop * hop].reshape(-1, hop) ** 2).mean(1))
        x = x / (np.percentile(r, 90) + 1e-9) * 0.12
        print(f"  {l:8s} {len(x) / sr:5.2f}s tempo {tempo:.3f}")
        parts += [x, np.zeros(int(gap * sr), np.float32)]
        spans[l] = (pos, pos + len(x) / sr)
        pos += len(x) / sr + int(gap * sr) / sr
    a = np.concatenate([np.zeros(int(LEAD_IN * sr), np.float32)] + parts)
    a = a / (np.abs(a).max() + 1e-9) * 0.7
    tts.write_wav(os.path.join(BUILD, "voice.wav"), a)
    total = len(a) / sr
    disp = [(l, w) for l, t in LINES for w in t.split()]
    ref = [(_norm(w), k) for k, (_, w) in enumerate(disp)]
    hyp = []                                                   # word times: Whisper clip by clip, so nothing drifts over a gap
    for l, _ in LINES:
        s0, e0 = spans[l]
        for w, s, e in _whisper(np.concatenate([np.zeros(sr // 4, np.float32), a[int(s0 * sr):int(e0 * sr)], np.zeros(sr // 2, np.float32)])):
            hyp.append((_norm(w), s + s0 - .25, e + s0 - .25))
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
        n = len(t.split())
        ws = [(disp[k + i][1], round(t_of[k + i][0], 3)) for i in range(n)]
        # Whisper smears words into the pauses: keep every word inside its own line's clip
        lo, hi = spans[l][0] + 0.03, spans[l][1]
        ws = [(w_, round(min(max(t_, lo), hi - 0.05), 3)) for w_, t_ in ws]
        if l in PIECES:
            u, tm = spans[l][0], (spans[l][1] - spans[l][0]) / sum(b - a_ + g for a_, b, g in PIECES[l])
            for i_, (a_, b, g) in enumerate(PIECES[l]):
                ws[i_] = (ws[i_][0], round(u + .04 * tm, 3))
                u += (b - a_ + g) * tm
            z = ws[len(PIECES[l]) - 1][1]
            ws = [(w_, max(t_, z) if k_ >= len(PIECES[l]) else t_) for k_, (w_, t_) in enumerate(ws)]
        timing[l] = {"start": round(lo, 3), "end": round(hi - 0.04, 3), "words": ws}
        k += n
    json.dump({"duration": round(total, 3), "lines": timing}, open(os.path.join(BUILD, "timing.json"), "w"), indent=1)
    print(f"voice track {total:.2f}s, {len(known)}/{len(disp)} words matched")
    for l, v in timing.items():
        print(f"  {l:8s} {v['start']:6.2f}-{v['end']:6.2f}  " + " ".join(f"{w}@{s:.2f}" for w, s in v["words"]))


if __name__ == "__main__":
    build()
