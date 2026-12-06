"""Sound-effect library: cleaned, named clips in assets/audio/sfx_lib/ with an index (library.json).

    python -m cinecode.sfxlib ingest <file> <name> [--split] [--tags a,b] [--source text] [--license text]

Each clip: leading/trailing silence trimmed, 5 ms fade-in, 40 ms fade-out, peak -1 dBFS, 48 kHz stereo OGG.
--split cuts a file with several takes (separated by silence) into <name>_1, <name>_2, ...
Use `load(name)` in an episode to get a mono float array at 48 kHz.
"""
import json
import pathlib
import subprocess
import sys
import tempfile

import numpy as np
import soundfile as sf

LIB = pathlib.Path(__file__).resolve().parent.parent / "assets" / "audio" / "sfx_lib"
INDEX = LIB / "library.json"
SR = 48000


def _read_any(path):
    with tempfile.TemporaryDirectory() as td:
        wav = pathlib.Path(td) / "x.wav"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(path), "-ac", "2", "-ar", str(SR), str(wav)],
                       check=True)
        x, _ = sf.read(wav, always_2d=True)
    return x


def _env_db(x, hop=480):
    m = np.abs(x).max(axis=1)
    n = len(m) // hop
    return 20 * np.log10(m[: n * hop].reshape(n, hop).max(axis=1) + 1e-9), hop


def _takes(x, split, gate_db=-42, min_gap=0.25, min_len=0.12):
    db, hop = _env_db(x)
    on = db > max(gate_db, db.max() - 45)
    runs, i, n = [], 0, len(on)
    gap = int(min_gap * SR / hop)
    while i < n:
        if on[i]:
            j = i
            while j < n and (on[j] or on[j:j + gap].any()):
                j += 1
            runs.append((i * hop, min(len(x), j * hop)))
            i = j
        else:
            i += 1
    runs = [r for r in runs if (r[1] - r[0]) / SR >= min_len]
    if not runs:
        return [x]
    if not split:
        runs = [(runs[0][0], runs[-1][1])]
    out = []
    for a, b in runs:
        a = max(0, a - int(0.02 * SR))
        b = min(len(x), b + int(0.15 * SR))
        c = x[a:b].copy()
        fi, fo = int(0.005 * SR), min(int(0.04 * SR), len(c) // 4)
        c[:fi] *= np.linspace(0, 1, fi)[:, None]
        c[-fo:] *= np.linspace(1, 0, fo)[:, None]
        c *= 10 ** (-1 / 20) / (np.abs(c).max() + 1e-9)
        out.append(c)
    return out


def _index():
    return json.loads(INDEX.read_text()) if INDEX.exists() else {}


def ingest(path, name, split=False, tags=(), source="", license=""):
    LIB.mkdir(parents=True, exist_ok=True)
    idx = _index()
    clips = _takes(_read_any(path), split)
    names = [name] if len(clips) == 1 else [f"{name}_{i + 1}" for i in range(len(clips))]
    for nm, c in zip(names, clips):
        f = LIB / f"{nm}.ogg"
        sf.write(f, c, SR, format="OGG", subtype="VORBIS")
        idx[nm] = {"file": f.name, "seconds": round(len(c) / SR, 2), "tags": list(tags), "source": source,
                   "license": license}
    INDEX.write_text(json.dumps(dict(sorted(idx.items())), indent=1, ensure_ascii=False) + "\n")
    return names


def load(name, mono=True):
    meta = _index()[name]
    x, sr = sf.read(LIB / meta["file"], always_2d=True)
    return x.mean(axis=1) if mono else x


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "ingest":
        def opt(k, d=""):
            return a[a.index(k) + 1] if k in a else d
        print(ingest(a[1], a[2], split="--split" in a, tags=[t for t in opt("--tags").split(",") if t],
                     source=opt("--source"), license=opt("--license")))
