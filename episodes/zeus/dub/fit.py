"""Lay a dubbed take onto the English timeline: every translated line starts where the English line starts, and is
sped up (pitch kept) when it would run into the next line.

    python -m episodes.zeus.dub.fit es [part ...]

Reads assets/audio/dub/<lang>/take/<part>.{wav,json}; writes assets/audio/dub/<lang>/<part>.wav (video time)
and prints every line that needed more than MAX_TEMPO (shorten those translations).
"""
import json
import pathlib
import subprocess
import sys
import tempfile

import numpy as np

from cinecode import tts
from cinecode.align import envelope_db, HOP
from episodes.zeus.assemble import PARTS

DIR = pathlib.Path(__file__).parent
SR = tts.SR
MAX_TEMPO = 1.22     # beyond this speech starts to sound rushed
EARLY = 0.3          # a line may start this much before its English start
GAP = 0.1            # least silence between two lines
TAIL = 1.0           # the last line may run this far past the English end


def trim(x, rel_db=40):
    db = envelope_db(x)
    on = np.where(db > np.percentile(db, 98) - rel_db)[0]
    if not len(on):
        return x
    a, b = max(0, on[0] * HOP - int(0.03 * SR)), min(len(x), (on[-1] + 1) * HOP + int(0.06 * SR))
    return x[a:b]


def stretch(x, tempo):
    if abs(tempo - 1) < 0.01:
        return x
    with tempfile.TemporaryDirectory() as d:
        i, o = f"{d}/i.wav", f"{d}/o.wav"
        tts.write_wav(i, x)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", i, "-af",
                        f"rubberband=tempo={tempo:.4f}:pitchq=quality:formant=preserved", o], check=True)
        return tts.read_wav(o)


def fit(lang, part):
    rows = json.loads((DIR / "timing.json").read_text())[part]
    base = pathlib.Path(f"assets/audio/dub/{lang}")
    take = tts.read_wav(str(base / "take" / f"{part}.wav"))
    spans = json.loads((base / "take" / f"{part}.json").read_text())
    out = np.zeros(int((rows[-1]["end"] + TAIL + 1) * SR))
    prev_end, report = 0.0, []
    for i, r in enumerate(rows):
        a, b = spans[r["id"]]
        seg = trim(take[int(a * SR):int(b * SR)])
        d = len(seg) / SR
        limit = rows[i + 1]["start"] - GAP if i + 1 < len(rows) else r["end"] + TAIL
        t0 = max(r["start"], prev_end + GAP)
        if t0 + d > limit:
            t0 = max(min(r["start"], limit - d), r["start"] - EARLY, prev_end + GAP)
        room = max(0.1, limit - t0)
        tempo = d / room if d > room else 1.0
        if tempo > MAX_TEMPO:
            report.append(f"  {part}.{r['id']}: needs x{tempo:.2f} ({d:.2f}s into {room:.2f}s) "
                          f"-> over by {d / MAX_TEMPO - room:.2f}s")
            tempo = MAX_TEMPO
        seg = stretch(seg, tempo)
        f = int(0.008 * SR)
        seg[:f] *= np.linspace(0, 1, f)
        seg[-f:] *= np.linspace(1, 0, f)
        k = int(t0 * SR)
        if k + len(seg) > len(out):
            out = np.concatenate([out, np.zeros(k + len(seg) - len(out))])
        out[k:k + len(seg)] += seg
        prev_end = t0 + len(seg) / SR
        if abs(t0 - r["start"]) > 0.35:
            report.append(f"  {part}.{r['id']}: starts {t0 - r['start']:+.2f}s off the English line")
    tts.write_wav(str(base / f"{part}.wav"), out)
    return report


if __name__ == "__main__":
    lang, parts = sys.argv[1], sys.argv[2:] or [p for p in PARTS if p != "endscreen"]
    rep = []
    for p in parts:
        rep += fit(lang, p)
    print(f"{lang}: {len(rep)} lines over x{MAX_TEMPO}")
    print("\n".join(rep))
