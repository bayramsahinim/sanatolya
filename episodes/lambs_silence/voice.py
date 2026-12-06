"""Narration: one Gemini TTS request per line (cached) -> trimmed, level-matched clips -> timed voice track.

usage: python -m episodes.lambs_silence.voice      # synthesize missing lines + build/lambs_silence/{voice.wav,timing.json}
"""
import json
import os

import numpy as np

from cinecode import align, tts
from episodes.lambs_silence.script import DEFAULT_GAP, GAP_AFTER, LEAD_IN, LINES, TAIL, TEXT

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "assets", "audio", "tts_lambs")
BUILD = os.path.join(ROOT, "build", "lambs_silence")
MODEL = "gemini-2.5-flash-preview-tts"
# film-essay series voice: lower and calmer than the bright Just Needy narrator
VOICE = "Charon"
REL_DB = 30
# per-line trim (dB) after level matching: the quiet last line still has to read over the returning score
LINE_GAIN = {"end2": 1.5}

NOTES = ("A film-essay YouTube creator telling you something unsettling about a classic thriller, late at night. "
         "Voice: adult American male, low and calm, close to the microphone, intimate and controlled, "
         "with quiet tension underneath, as if letting you in on a secret. "
         "Conversational and natural, a real person, not a movie-trailer voice, not a documentary announcer, "
         "not theatrical, not whispering, no fake menace. Medium pace, tight like a well-edited YouTube Short; "
         "short words like 'Focused.' and 'Waiting.' are said plainly and slowly.\n"
         "Speak only the transcript below, nothing else.")
# a slightly different nudge for a few lines
LINE_NOTE = {
    "hook1": "Deliver this as an intriguing opening hook, quietly confident.",
    "hook2": "A small knowing beat after the first sentence.",
    "you": "Slow down on the last three words and let them land.",
    "dread": "Quiet and slow; let the last word hang.",
    "end2": "Quiet, with a faint smile in the voice.",
}


def line_text(l):
    n = NOTES + ("\n" + LINE_NOTE[l] if l in LINE_NOTE else "")
    return "### DIRECTOR'S NOTES\n" + n + "\n\n#### TRANSCRIPT\n" + TEXT[l]


def line_path(l):
    return os.path.join(OUT, f"{l}_{tts.text_hash(line_text(l), VOICE, MODEL)}.wav")


# Takes mode: the whole narration in two requests (consistent voice, fits a small daily quota);
# each take is split back into lines with cinecode.align.
ENGINE = "takes"
TAKE_MODELS = ["gemini-3.8-flash-tts", "gemini-3.1-flash-tts-preview", "gemini-3.8-flash-lite-tts"]
TAKES = [["hook1", "hook2", "blink", "stare", "hop", "yet"],
         ["first", "cam", "you", "silence", "dread", "end", "end2"]]


def take_text(i):
    return ("### DIRECTOR'S NOTES\n" + NOTES.replace("Speak only", "Leave a clear pause of about one second "
            "between paragraphs.\nSpeak only") + "\n\n#### TRANSCRIPT\n" + "\n\n".join(TEXT[l] for l in TAKES[i]))


def take_path(i, model):
    return os.path.join(OUT, f"take_{i:02d}_{tts.text_hash(take_text(i), VOICE, model)}.wav")


def find_take(i):
    for m in TAKE_MODELS:
        if os.path.exists(take_path(i, m)):
            return take_path(i, m)
    return None


def synth_takes():
    for i in range(len(TAKES)):
        if find_take(i):
            continue
        expect = sum(align.syllables(TEXT[l]) * 0.22 + 1.0 for l in TAKES[i])
        for m in TAKE_MODELS:
            p = take_path(i, m)
            try:
                for _ in range(2):
                    a = tts.synth(take_text(i), p, m, voice=VOICE)
                    d = len(a) / tts.SR
                    print(f"take {i} [{m}]: {d:.1f}s (expected ~{expect:.0f}s)", flush=True)
                    if d < expect * 1.6:
                        break
                    os.remove(p)
                if os.path.exists(p):
                    break
            except RuntimeError as e:
                print(f"take {i} [{m}] failed: {str(e)[:160]}", flush=True)
        if not find_take(i):
            raise RuntimeError(f"take {i}: no model could synthesize it")


def take_clips():
    clips = {}
    for i, ids in enumerate(TAKES):
        audio = tts.read_wav(find_take(i))
        segs = align.align(audio, [TEXT[l] for l in ids], rel_db=REL_DB)
        for l, (s, e) in zip(ids, segs):
            clips[l] = align.trim(audio, s, e, pre=0.05, post=0.15)
    return clips


def synth_all():
    for l, _, _ in LINES:
        p = line_path(l)
        if os.path.exists(p):
            continue
        expect = align.syllables(TEXT[l]) * 0.22 + 1.0
        for _ in range(3):
            a = tts.synth(line_text(l), p, MODEL, voice=VOICE)
            d = len(a) / tts.SR
            print(f"{l}: {d:.1f}s (expected ~{expect:.0f}s)", flush=True)
            if d < expect * 1.7:
                break
            os.remove(p)  # model ran on / repeated the transcript; ask again
        else:
            raise RuntimeError(f"line {l} keeps running long")


def trim(c):
    db = align.envelope_db(c)
    v = np.where(db > np.percentile(db, 95) - REL_DB)[0]
    return c[max(0, v[0] * align.HOP - 1200): min(len(c), (v[-1] + 1) * align.HOP + 3000)]


def squeeze_pauses(c, keep=0.42):
    """Shorten long internal pauses to `keep` seconds (keeps the deliberate beats, drops dead air)."""
    pauses, _, _ = align.find_pauses(c, min_len=keep + 0.08, rel_db=REL_DB)
    out, last = [], 0
    for a, b in pauses:
        if a < 0.1 or b > len(c) / tts.SR - 0.1:
            continue
        h = int(keep / 2 * tts.SR)
        out.append(c[last:int(a * tts.SR) + h])
        last = int(b * tts.SR) - h
    out.append(c[last:])
    return np.concatenate(out)


def build():
    clips = {}
    raw = take_clips() if ENGINE == "takes" else {l: trim(tts.read_wav(line_path(l))) for l, _, _ in LINES}
    for l, _, _ in LINES:
        c = squeeze_pauses(raw[l])
        db = align.envelope_db(c)
        act = db > np.percentile(db, 95) - 20
        frames = c[: len(db) * align.HOP].reshape(len(db), align.HOP)[act]
        rms = np.sqrt((frames ** 2).mean() + 1e-12)
        clips[l] = c * (10 ** ((-22 + LINE_GAIN.get(l, 0.0)) / 20) / rms)
    t = LEAD_IN
    timing, parts = {}, []
    for l, _, _ in LINES:
        c = clips[l]
        d = len(c) / tts.SR
        pauses, _, _ = align.find_pauses(c, min_len=0.12, rel_db=REL_DB)
        timing[l] = {"start": round(t, 3), "end": round(t + d, 3),
                     "pauses": [(round(a, 3), round(b, 3)) for a, b in pauses if 0.1 < a and b < d - 0.1]}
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
        print(f"  {l:8s} {v['start']:6.2f}-{v['end']:6.2f}")
    return total


if __name__ == "__main__":
    synth_takes() if ENGINE == "takes" else synth_all()
    build()
