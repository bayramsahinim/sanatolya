"""Mix a dubbed soundtrack: every part's own sound design and music with the dubbed voice, joined like the English
episode and loudness-normalised the same way. The picture is untouched (on-screen text stays English).

    python -m episodes.zeus.dub.mix es [de ...]

Writes output/zeus/dub/zeus_<lang>.m4a (an extra YouTube audio track) and zeus_<lang>.srt (subtitles).
"""
import concurrent.futures as cf
import importlib
import json
import os
import pathlib
import subprocess
import sys

DIR = pathlib.Path(__file__).parent
OUT = pathlib.Path("output/zeus/dub")


def part_mix(lang, part):
    import soundfile as sf
    from cinecode import audio as A
    os.environ["ZEUS_DUB"] = lang
    wav = OUT / lang / f"{part}.wav"
    wav.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(wav), importlib.import_module(f"episodes.zeus.{part}").build_audio(), A.SR)
    return part


def srt(lang, offs):
    from episodes.zeus.assemble import stamp
    T = json.loads((DIR / "timing.json").read_text())
    tr = json.loads((DIR / f"{lang}.json").read_text())
    cues = []
    for part, off in offs:
        rows = T.get(part, [])
        for i, r in enumerate(rows):
            nxt = rows[i + 1]["start"] if i + 1 < len(rows) else r["end"] + 0.8
            cues.append((off + r["start"], off + min(nxt - 0.05, max(r["end"], r["start"] + 1.2)), tr[part][r["id"]]))
    (OUT / f"zeus_{lang}.srt").write_text(
        "".join(f"{i + 1}\n{stamp(a)} --> {stamp(b)}\n{t}\n\n" for i, (a, b, t) in enumerate(cues)))


def mix(lang):
    from episodes.zeus.assemble import PARTS, part_path, soundtrack, loudnorm_filter, duration
    todo = [p for p in PARTS if p != "endscreen"]
    with cf.ProcessPoolExecutor(3) as ex:
        for p in ex.map(part_mix, [lang] * len(todo), todo):
            print(lang, p, "mixed")
    paths = [part_path(p) for p in PARTS]
    wavs = [OUT / lang / f"{p}.wav" if p != "endscreen" else part_path(p).with_suffix(".wav") for p in PARTS]
    raw = OUT / f"zeus_{lang}_raw.wav"
    soundtrack(paths, raw, wavs)
    m4a = OUT / f"zeus_{lang}.m4a"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(raw), "-af", loudnorm_filter(raw), "-ar", "48000",
                    "-c:a", "aac", "-b:a", "160k", "-metadata", f"language={lang}", str(m4a)], check=True)
    raw.unlink()
    offs, t = [], 0.0
    for p, path in zip(PARTS, paths):
        offs.append((p, t))
        t += duration(path)
    srt(lang, offs)
    print(m4a, round(duration(m4a), 1), "s")


if __name__ == "__main__":
    for lang in sys.argv[1:]:
        mix(lang)
