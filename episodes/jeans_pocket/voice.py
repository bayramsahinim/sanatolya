"""Narration: one Kokoro take per line (cached) -> trimmed, level-matched, laid out on the timeline.

usage: python -m episodes.jeans_pocket.voice
Writes build/jeans_pocket/voice.wav and timing.json (line + estimated word times).
"""
import json
import os

import numpy as np

from cinecode import align, tts
from episodes.ancestry_en.voice import _kokoro
from episodes.jeans_pocket.script import DEFAULT_GAP, GAP_AFTER, LEAD_IN, LINES, TAIL

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "assets", "audio", "tts_jeans")
BUILD = os.path.join(ROOT, "build", "jeans_pocket")

# Channel voice for vertical shorts: Kokoro-82M am_fenrir (same as the ancestry short), rendered
# locally per line: no API quota, identical voice every line. Per-line speed carries the delivery.
VOICE = "am_fenrir"
BASE_SPEED = 1.18
LINE_SPEED = {"hook": 1.0, "coins": 1.08, "picks": 1.08, "annoy": 1.0, "nothing": 1.08, "1800s": 0.98,
              "cowboys": 1.05, "watches": 1.0, "smash": 1.03, "tiny": 0.97, "nobody": 0.93, "never": 0.95,
              "solved": 0.9, "phone": 1.12, "cta": 1.08}
SAY = {"1800s": "eighteen hundreds", "NOTHING": "nothing"}


def synth_line(l, text, k=None):
    txt = text
    for a, b in SAY.items():
        txt = txt.replace(a, b)
    sp = round(BASE_SPEED * LINE_SPEED.get(l, 1.0), 3)
    p = os.path.join(OUT, f"kokoro_{l}_{tts.text_hash(txt, VOICE, str(sp))}.wav")
    if not os.path.exists(p):
        a, sr = (k or _kokoro()).create(txt, voice=VOICE, speed=sp, lang="en-us")
        assert sr == tts.SR
        tts.write_wav(p, a.astype(np.float32))
    return tts.read_wav(p)


def trim(c, rel=35):
    db = align.envelope_db(c)
    v = np.where(db > np.percentile(db, 95) - rel)[0]
    return c[max(0, v[0] * align.HOP - 600): min(len(c), (v[-1] + 1) * align.HOP + 1800)]


def squeeze(c, keep=0.22):
    pauses, _, _ = align.find_pauses(c, min_len=keep + 0.06, rel_db=32)
    out, last = [], 0
    for a, b in pauses:
        if a < 0.1 or b > len(c) / tts.SR - 0.1:
            continue
        h = int(keep / 2 * tts.SR)
        out.append(c[last:int(a * tts.SR) + h])
        last = int(b * tts.SR) - h
    out.append(c[last:])
    return np.concatenate(out)


def word_times(text, c, start):
    """Estimate word onsets: split speech into voiced runs, distribute words by syllables."""
    words = text.replace("...", " ").split()
    d = len(c) / tts.SR
    pauses, _, _ = align.find_pauses(c, min_len=0.09, rel_db=30)
    runs, last = [], 0.0
    for a, b in pauses:
        if a > last + 0.05:
            runs.append((last, a))
        last = b
    if d > last + 0.05:
        runs.append((last, d))
    runs = runs or [(0.0, d)]
    syl = [max(1, align.syllables(w)) for w in words]
    total_speech = sum(b - a for a, b in runs)
    tot = sum(syl)
    out, acc = [], 0
    for w, s in zip(words, syl):
        target = acc / tot * total_speech   # speech-time position of this word
        x = target
        for a, b in runs:
            if x <= b - a:
                out.append((w, round(start + a + x, 3)))
                break
            x -= b - a
        else:
            out.append((w, round(start + runs[-1][1], 3)))
        acc += s
    return out


def build():
    clips = {}
    k = _kokoro()
    for l, text, note in LINES:
        clips[l] = squeeze(trim(synth_line(l, text, k)))
    for l, c in clips.items():  # level-match active speech
        db = align.envelope_db(c)
        act = db > np.percentile(db, 95) - 20
        fr = c[: len(db) * align.HOP].reshape(len(db), align.HOP)[act]
        clips[l] = c * (10 ** (-20 / 20) / np.sqrt((fr ** 2).mean() + 1e-12))
    t, timing, parts = LEAD_IN, {}, []
    for l, text, _ in LINES:
        c = clips[l]
        d = len(c) / tts.SR
        timing[l] = {"start": round(t, 3), "end": round(t + d, 3), "words": word_times(text, c, t)}
        parts.append((t, c))
        t += d + DEFAULT_GAP + GAP_AFTER.get(l, 0.0)
    total = t + TAIL
    buf = np.zeros(int(total * tts.SR) + 1, np.float32)
    for st, c in parts:
        a = int(st * tts.SR)
        buf[a:a + len(c)] += c
    os.makedirs(BUILD, exist_ok=True)
    tts.write_wav(os.path.join(BUILD, "voice.wav"), buf)
    json.dump({"duration": round(total, 3), "lines": timing}, open(os.path.join(BUILD, "timing.json"), "w"), indent=1)
    print(f"voice track {total:.2f}s")
    for l, v in timing.items():
        print(f"  {l:8s} {v['start']:6.2f}-{v['end']:6.2f}  " + " ".join(f"{w}@{s:.2f}" for w, s in v["words"]))


if __name__ == "__main__":
    build()
