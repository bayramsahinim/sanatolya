"""Narration: one Kokoro take per line, lifted to a younger cartoon-host register, then laid out.

usage: python -m episodes.first_emoji.voice
Writes build/first_emoji/voice.wav and timing.json (line + estimated word times).

Kokoro am_fenrir (the most animated local voice: F0 sd 46 Hz vs 24-31 for the others) is pitched
up ~3 semitones with formants preserved (rubberband), 128 -> ~152 Hz median, into the 150-190 Hz
range of the reference narrator. Gemini TTS can replace this when its quota allows.
"""
import json
import os
import subprocess

import numpy as np

from cinecode import align, tts
from episodes.ancestry_en.voice import KOKORO_DIR, _kokoro
from episodes.first_emoji.script import DEFAULT_GAP, GAP_AFTER, LEAD_IN, LINES, TAIL
from episodes.jeans_pocket.voice import squeeze, trim, word_times

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "assets", "audio", "tts_emoji")
BUILD = os.path.join(ROOT, "build", "first_emoji")

VOICE = "am_fenrir"
PITCH = 1.19
BASE_SPEED = 1.16
LINE_SPEED = {"hook": 1.0, "thought": 1.1, "nope": 0.95, "puck": 1.02, "names": 0.92, "monday": 0.95,
              "flex": 1.08, "nocopy": 1.0, "ahead": 1.02, "smiley": 1.1, "japan": 1.1, "name": 1.1, "end": 1.05}
SAY = {"1881": "eighteen eighty-one", "1982": "nineteen eighty-two", "Puck": "Puck"}


def synth_line(l, text, k=None):
    txt = text
    for a, b in SAY.items():
        txt = txt.replace(a, b)
    sp = round(BASE_SPEED * LINE_SPEED.get(l, 1.0), 3)
    h = tts.text_hash(txt, VOICE, str(sp), str(PITCH))
    p = os.path.join(OUT, f"kokoro_{l}_{h}.wav")
    if not os.path.exists(p):
        os.makedirs(OUT, exist_ok=True)
        a, sr = (k or _kokoro()).create(txt, voice=VOICE, speed=sp, lang="en-us")
        assert sr == tts.SR
        raw = p + ".raw.wav"
        tts.write_wav(raw, a.astype(np.float32))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af",
                        f"rubberband=pitch={PITCH}:formant=preserved", "-ar", str(tts.SR), p], check=True)
        os.remove(raw)
    return tts.read_wav(p)


def spoken_word_times(text, c, start):
    """word_times on the words as spoken (years spelled out), folded back onto the display words."""
    disp = text.replace("...", " ").split()
    spoken, owner = [], []
    for i, w in enumerate(disp):
        sw = w
        for a, b in SAY.items():
            sw = sw.replace(a, b)
        for part in sw.replace("-", " ").split():
            spoken.append(part)
            owner.append(i)
    wt = word_times(" ".join(spoken), c, start)
    out = {}
    for (_, t), i in zip(wt, owner):
        out.setdefault(i, t)
    return [(w, out[i]) for i, w in enumerate(disp)]


def build():
    clips = {}
    k = _kokoro()
    for l, text, note in LINES:
        clips[l] = squeeze(trim(synth_line(l, text, k)), keep=0.18)
    for l, c in clips.items():  # level-match active speech
        db = align.envelope_db(c)
        act = db > np.percentile(db, 95) - 20
        fr = c[: len(db) * align.HOP].reshape(len(db), align.HOP)[act]
        clips[l] = c * (10 ** (-20 / 20) / np.sqrt((fr ** 2).mean() + 1e-12))
    t, timing, parts = LEAD_IN, {}, []
    for l, text, _ in LINES:
        c = clips[l]
        d = len(c) / tts.SR
        timing[l] = {"start": round(t, 3), "end": round(t + d, 3), "words": spoken_word_times(text, c, t)}
        parts.append((t, c))
        t += d + DEFAULT_GAP + GAP_AFTER.get(l, 0.0)
    total = t - DEFAULT_GAP + TAIL
    buf = np.zeros(int(total * tts.SR) + 1, np.float32)
    for st, c in parts:
        a = int(st * tts.SR)
        buf[a:a + len(c)] += c[: len(buf) - a]
    os.makedirs(BUILD, exist_ok=True)
    tts.write_wav(os.path.join(BUILD, "voice.wav"), buf)
    json.dump({"duration": round(total, 3), "lines": timing}, open(os.path.join(BUILD, "timing.json"), "w"), indent=1)
    print(f"voice track {total:.2f}s")
    for l, v in timing.items():
        print(f"  {l:8s} {v['start']:6.2f}-{v['end']:6.2f}  " + " ".join(f"{w}@{s:.2f}" for w, s in v["words"]))


if __name__ == "__main__":
    build()
