"""Voices for "My New Year": the TV host's countdown (Fenrir, the channel voice, filtered like a TV later in the
mix) and the two neighbours laughing outside (two other voices). Each line its own take, trimmed to the last
phrase (the model reads the delivery note aloud first) and placed on the picture's beats. Never pitch-shifted.

usage: python -m episodes.my_new_year.voice   -> build/my_new_year/voice_tv.wav, voice_out.wav + timing.json
"""
import json
import os

import numpy as np

from cinecode import tts
from episodes.new_year.voice import _trim

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TAKES = os.path.join(ROOT, "assets", "audio", "tts_my_new_year")
BUILD = os.path.join(ROOT, "build", "my_new_year")
MODEL = os.environ.get("NY_MODEL", "gemini-3.8-flash-tts")

# id, track, voice, text, delivery, start (s)
LINES = [
    ("three", "tv", "Fenrir", "Three!", "Shout this one word like a TV host counting down to midnight live on air:", 0.25),
    ("two", "tv", "Fenrir", "Two!", "Shout this one word like a TV host counting down to midnight live on air:", 1.12),
    ("one", "tv", "Fenrir", "One!", "Shout this one word like a TV host counting down to midnight live on air:", 2.18),
    ("hny", "tv", "Fenrir", "Happy New Year!", "Shout this with huge joy, a TV host live on air at midnight:", 3.05),
    ("laugh1", "out", "Puck", "Hahahaha! Hahaha!", "Laugh out loud, a young man laughing his head off at a party:", 6.25),
    ("laugh2", "out", "Charon", "Hahaha! Hahahaha!", "Laugh out loud, a man roaring with laughter at a party:", 6.75),
    ("woo", "out", "Puck", "Wooo! Happy New Year!", "Shout this with joy, a young man partying outside at midnight:", 8.15),
]
DUR = 15.5
# where the line itself starts in a take whose delivery note was read aloud with no clear pause (Whisper word times)
CUT_FROM = {"laugh1": 4.6, "laugh2": 6.75}


def _edges(a, sr):
    """Trim silence at both ends only (for laughs, which have pauses of their own)."""
    hop = int(0.01 * sr)
    n = len(a) // hop
    db = 20 * np.log10(np.sqrt((a[: n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-9)
    on = np.where(db > db.max() - 40)[0]
    x = a[max(0, on[0] - 2) * hop: min(n, on[-1] + 6) * hop].copy()
    f = int(0.01 * sr)
    x[:f] *= np.linspace(0, 1, f)
    x[-3 * f:] *= np.linspace(1, 0, 3 * f)
    return x


def main():
    os.makedirs(TAKES, exist_ok=True)
    sr = tts.SR
    tracks = {"tv": np.zeros(int(DUR * sr)), "out": np.zeros(int(DUR * sr))}
    timing = {"duration": DUR, "lines": {}}
    for lid, tr, voice, text, how, t0 in LINES:
        a = tts.synth(f"{how} {text}", os.path.join(TAKES, f"{lid}_{voice.lower()}_v1.wav"), MODEL, voice)
        if lid in CUT_FROM:
            a = a[int(CUT_FROM[lid] * sr):]
        a = _trim(a, sr) if lid not in CUT_FROM else _edges(a, sr)
        a = tts.dehiss(a, sr)
        i = int(t0 * sr)
        tracks[tr][i:i + len(a)] += a[: len(tracks[tr]) - i]
        timing["lines"][lid] = {"start": t0, "end": t0 + len(a) / sr, "text": text, "track": tr}
        print(f"{lid:7s} {t0:5.2f} -> {t0 + len(a) / sr:5.2f}  {text}")
    for tr, a in tracks.items():
        tts.write_wav(os.path.join(BUILD, f"voice_{tr}.wav"), a.astype(np.float32))
    json.dump(timing, open(os.path.join(BUILD, "timing.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
