"""Voice for "Me on New Year's Eve": five short Fenrir lines, each its own take (they sit on fixed clock beats),
trimmed and placed by render.py's timeline. Never pitch-shifted.

usage: python -m episodes.new_year.voice   -> build/new_year/voice.wav + timing.json
"""
import json
import os

import numpy as np

from cinecode import tts

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TAKES = os.path.join(ROOT, "assets", "audio", "tts_new_year")
BUILD = os.path.join(ROOT, "build", "new_year")
MODEL = os.environ.get("NY_MODEL", "gemini-3.8-flash-tts")
VOICE = "Fenrir"

# id, text, delivery, start time (s) on the clock beats: midnight at 3.35 s, 00:00:01 at 5.7 s
LINES = [
    ("three", "Three!", "Shout this one word fast and excited, a young man counting down to midnight in a rush:", 0.15),
    ("two", "Two!", "Shout this one word fast and excited, a young man counting down to midnight in a rush:", 1.15),
    ("one", "One!", "Shout this one word, very excited, a young man counting down to midnight, about to explode:", 2.28),
    ("hny", "HAPPY NEW YEAR!", "Scream this with huge joy, a young man celebrating midnight at the top of his lungs:", 3.95),
    ("ok", "Okay.", "Say this one word totally flat, bored and deadpan, the party is over, back to work:", 6.0),
]
DUR = 8.6


def _trim(a, sr):
    """The model reads the delivery note aloud first: keep only the last phrase (after the last pause >= 0.4 s)."""
    hop = int(0.01 * sr)
    n = len(a) // hop
    db = 20 * np.log10(np.sqrt((a[: n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-9)
    on = np.where(db > db.max() - 40)[0]
    gaps = np.where(np.diff(on) >= 40)[0]
    first = on[gaps[-1] + 1] if len(gaps) else on[0]
    i0, i1 = max(0, first - 2) * hop, min(n, on[-1] + 6) * hop
    x = a[i0:i1].copy()
    f = int(0.01 * sr)
    x[:f] *= np.linspace(0, 1, f)
    x[-3 * f:] *= np.linspace(1, 0, 3 * f)
    return x


def main():
    os.makedirs(TAKES, exist_ok=True)
    os.makedirs(BUILD, exist_ok=True)
    sr = tts.SR
    out = np.zeros(int(DUR * sr))
    timing = {"duration": DUR, "lines": {}}
    for lid, text, how, t0 in LINES:
        a = tts.synth(f"{how} {text}", os.path.join(TAKES, f"{lid}_v1.wav"), MODEL, VOICE)
        a = _trim(a, sr)
        a = tts.dehiss(a, sr)
        i = int(t0 * sr)
        out[i:i + len(a)] += a[: len(out) - i]
        timing["lines"][lid] = {"start": t0, "end": t0 + len(a) / sr, "text": text}
        print(f"{lid:6s} {t0:5.2f} -> {t0 + len(a) / sr:5.2f}  {text}")
    tts.write_wav(os.path.join(BUILD, "voice.wav"), out.astype(np.float32))
    json.dump(timing, open(os.path.join(BUILD, "timing.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
