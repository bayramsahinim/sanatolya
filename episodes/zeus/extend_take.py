"""Append one new line to a LEVEL's recorded take, in the same voice and style, without re-recording the rest.

    python -m episodes.zeus.extend_take level6 cl

The line text comes from the level's LINES (it must be the last line there). The new line is synthesised on its
own (cached as <level>_<id>_Charon.wav), matched to the take's speech level, appended after a short pause, and
its span and word starts are added to <level>_Charon.json. The original take is kept as <level>_Charon_base.wav,
so running this again re-appends to the original instead of stacking.
"""
import ast
import json
import pathlib
import sys

import numpy as np

from cinecode import tts
from episodes.zeus.narrate import STYLE, OUT, MODELS, whisper_align, speech_bounds

GAP = 0.55


def rms_speech(x):
    a = np.abs(x)
    loud = x[a > a.max() * 0.05]
    return float(np.sqrt(np.mean(loud ** 2))) if len(loud) else 1e-6


def script_lines(level):
    """LINES read from the source (importing the level would need the new line's timing already)."""
    tree = ast.parse(pathlib.Path(f"episodes/zeus/{level}.py").read_text())
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "LINES" for t in node.targets):
            return ast.literal_eval(node.value)
    raise SystemExit("no LINES")


def extend(level, lid):
    lines = script_lines(level)
    text = dict(lines)[lid]
    assert lines[-1][0] == lid, "the new line must be the level's last line"
    wav = OUT / f"{level}_Charon.wav"
    base = OUT / f"{level}_Charon_base.wav"
    js = wav.with_suffix(".json")
    if not base.exists():
        base.write_bytes(wav.read_bytes())
        js.with_name(f"{level}_Charon_base.json").write_text(js.read_text())
    take = tts.read_wav(str(base))
    meta = json.loads(js.with_name(f"{level}_Charon_base.json").read_text())
    piece = None
    for mdl in MODELS[::-1]:                     # the preview model is the one the takes were made with
        try:
            piece = tts.synth(STYLE + text, str(OUT / f"{level}_{lid}_Charon.wav"), mdl, voice="Charon")
            break
        except RuntimeError as e:
            print(mdl, "failed:", str(e)[:200])
    if piece is None:
        raise SystemExit("no take")
    a, b = speech_bounds(piece)
    piece = piece[max(0, int((a - 0.05) * tts.SR)):int((b + 0.15) * tts.SR)]
    piece = piece * (rms_speech(take) / rms_speech(piece))
    spans, words = whisper_align(piece, [(lid, text)])
    # the model sometimes reads the style note aloud first: keep only from the line's first word
    cut = max(0.0, words["_w_" + lid][0] - 0.12)
    piece = piece[int(cut * tts.SR):]
    spans[lid] = [max(0.0, spans[lid][0] - cut), spans[lid][1] - cut]
    words["_w_" + lid] = [t - cut for t in words["_w_" + lid]]
    a, b = speech_bounds(take)
    t_off = b + GAP
    take = take[:int(b * tts.SR) + int(0.05 * tts.SR)]
    out = np.concatenate([take, np.zeros(int(t_off * tts.SR) - len(take)), piece]).astype(np.float32)
    tts.write_wav(str(wav), out)
    meta[lid] = [round(float(spans[lid][0]) + t_off, 3), round(float(spans[lid][1]) + t_off, 3)]
    meta["_w_" + lid] = [round(float(t) + t_off, 3) for t in words["_w_" + lid]]
    # the previous last line now ends where the take used to end (not at its very end)
    js.write_text(json.dumps(meta).replace('], "', '],\n "') + "\n")
    print(level, lid, meta[lid], f"take {len(out) / tts.SR:.1f}s")


if __name__ == "__main__":
    extend(sys.argv[1], sys.argv[2])
