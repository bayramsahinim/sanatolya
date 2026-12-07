"""Join every part of "Your Life as Zeus" into the full episode, with an .srt and the YouTube description.

    python -m episodes.zeus.assemble

Reads output/zeus/<part>/*.mp4 (rendered by each part's own module), writes output/zeus/zeus_full.mp4,
zeus_full.srt and DESCRIPTION.md.
"""
import importlib
import json
import pathlib
import re
import subprocess

OUT = pathlib.Path("output/zeus")
PARTS = ["teaser", "hook", "level1", "level2", "level3", "level4", "level5", "level6", "level7", "level8", "level9",
         "final", "endscreen"]
VIDEO = {}


def part_path(p):
    return OUT / p / VIDEO.get(p, f"{p}.mp4")


def duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path)],
                       capture_output=True, text=True, check=True)
    return float(json.loads(r.stdout)["format"]["duration"])


def stamp(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def cues(mod, off):
    """One cue per sentence-group of each line, timed across the line by word count."""
    out = []
    for k, text in mod.LINES:
        a, b = mod.V(k), mod.V(k, 1)
        if b - a < 0.05:
            continue
        parts = [s for s in re.split(r"(?<=[.!?])\s+", text) if s]
        groups, cur = [], ""
        for s in parts:
            if cur and len(cur) + len(s) > 80:
                groups.append(cur)
                cur = s
            else:
                cur = (cur + " " + s).strip()
        groups.append(cur)
        n = sum(len(g.split()) for g in groups)
        t = a
        for g in groups:
            d = (b - a) * len(g.split()) / n
            out.append((off + t, off + t + d, g))
            t += d
    return out


def chapters(offs):
    names = {"teaser": "Intro", "level1": "LEVEL 1 - The Stone in the Blanket",
             "level2": "LEVEL 2 - The Cave That Couldn't Cry", "level3": "LEVEL 3 - Bring Them Back Up",
             "level4": "LEVEL 4 - Ten Years of Thunder", "level5": "LEVEL 5 - Three Brothers, Three Lots",
             "level6": "LEVEL 6 - The Storm Beneath", "level7": "LEVEL 7 - The Wife Who Was Too Wise",
             "level8": "LEVEL 8 - The Thief of Fire", "level9": "LEVEL 9 - Chains on Olympus",
             "final": "FINAL - The Door to Tartarus"}
    lines = []
    for p, t in offs:
        if p in names:
            s = int(t)
            lines.append(f"{s // 60}:{s % 60:02d} {names[p]}")
    return lines


def soundtrack(paths, out):
    """Every part's own mix laid on one timeline. A part's .wav runs past its picture (its music fading out
    over K.OVER s), so at each join the outgoing music crossfades into the incoming one instead of stopping;
    a soft warp blip marks each chapter join."""
    import numpy as np
    import soundfile as sf
    from cinecode import audio as A, levelkit as K
    durs = [duration(p) for p in paths]
    total = sum(durs)
    mix = np.zeros((int((total + K.OVER + 1) * A.SR), 2))
    t = 0.0
    for p, path, d in zip(PARTS, paths, durs):
        x, sr = sf.read(str(path.with_suffix(".wav")), always_2d=True)
        if sr != A.SR:
            x = np.stack([A.resample(x[:, c], sr, A.SR) for c in range(x.shape[1])], axis=1)
        if x.shape[1] == 1:
            x = np.repeat(x, 2, axis=1)
        x = x * 10 ** (3 / 20)                          # the parts' mp4s carry +3 dB; keep the same balance
        k = int(round(t * A.SR))
        x = x[:len(mix) - k]
        mix[k:k + len(x)] += x
        t += d
    blip = A.lp(K.load_any("assets/audio/sfx_retro/sfx_movement_portal1.wav", A.SR), 5000)
    blip = blip / (np.abs(blip).max() + 1e-9) * 10 ** (-30 / 20)
    t = 0.0
    for p, d in zip(PARTS, durs):
        t += d
        if p in ("teaser", "final") or p == PARTS[-1]:
            continue
        k = int((t - 0.2) * A.SR)
        mix[k:k + len(blip)] += blip[:len(mix) - k, None]
    sf.write(str(out), mix[:int(total * A.SR)].astype(np.float32), A.SR)


def main():
    paths = [part_path(p) for p in PARTS]
    missing = [str(p) for p in paths if not p.exists()]
    if missing:
        raise SystemExit("missing: " + ", ".join(missing))
    lst = OUT / "concat.txt"
    lst.write_text("".join(f"file '{p.resolve()}'\n" for p in paths))
    full = OUT / "zeus_full.mp4"
    vid = OUT / "zeus_full_v.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-an", "-c:v", "copy", str(vid)], check=True)
    lst.unlink()
    wav = OUT / "zeus_full_raw.wav"
    soundtrack(paths, wav)
    # one loudness normalisation for the whole episode (two-pass, linear), so parts keep their relative levels
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(wav), "-af",
                        "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    js = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
    af = ("loudnorm=I=-14:TP=-1.5:LRA=11:linear=true:measured_I={input_i}:measured_TP={input_tp}:"
          "measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset}").format(**js)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(vid), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-af", af, "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "-movflags", "+faststart", str(full)], check=True)
    vid.unlink()
    wav.unlink()
    offs, t, srt = [], 0.0, []
    for p, path in zip(PARTS, paths):
        offs.append((p, t))
        if p != "endscreen":
            srt += cues(importlib.import_module(f"episodes.zeus.{p}"), t)
        t += duration(path)
    (OUT / "zeus_full.srt").write_text(
        "".join(f"{i + 1}\n{stamp(a)} --> {stamp(b)}\n{txt}\n\n" for i, (a, b, txt) in enumerate(srt)))
    print("total", round(t, 1), "s")
    print("\n".join(chapters(offs)))
    return full, offs


if __name__ == "__main__":
    main()
