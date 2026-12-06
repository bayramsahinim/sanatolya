"""Narration: one Gemini TTS request per line (cached) -> trimmed, level-matched clips -> timed voice track.

usage: python -m episodes.lambs_silence.voice      # synthesize missing lines + build/lambs_silence/{voice.wav,timing.json}
"""
import json
import os

import numpy as np

from cinecode import align, tts
from episodes.lambs_silence.script import BITES, CAPTION, DEFAULT_GAP, GAP_AFTER, LEAD_IN, LINES, TAIL, TEXT

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "assets", "audio", "tts_lambs")
BUILD = os.path.join(ROOT, "build", "lambs_silence")
MODEL = "gemini-2.5-flash-preview-tts"
# film-essay series voice: lower and calmer than the bright Just Needy narrator
VOICE = "Charon"
REL_DB = 30
# per-line trim (dB) after level matching
LINE_GAIN = {"end2": 2.5}   # its soft, breathy delivery loses ~3 dB in the voice polish chain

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


def _norm(w):
    return "".join(ch for ch in w.lower() if ch.isalnum())


def word_times(buf, timing):
    """Per-line caption word timings from a speech recogniser (faster-whisper, local), mapped onto the
    caption tokens; tokens it missed are interpolated between their matched neighbours."""
    import difflib
    from faster_whisper import WhisperModel
    from scipy import signal
    a16 = signal.resample_poly(buf, 2, 3).astype(np.float32)
    model = WhisperModel("small.en", device="cpu", compute_type="int8")
    out = {}
    for l, _, _ in LINES:
        s, e = timing[l]["start"], timing[l]["end"]
        seg = a16[int((s - 0.05) * 16000):int((e + 0.1) * 16000)]
        rec = [w for sg in model.transcribe(seg, word_timestamps=True, language="en")[0] for w in sg.words]
        rw = [(_norm(w.word), s - 0.05 + w.start, s - 0.05 + w.end) for w in rec]
        toks = [tk.replace("*", "") for ch in CAPTION[l].split("|") for tk in ch.split()]
        tn = [_norm(tk) for tk in toks]
        times = [None] * len(toks)
        sm = difflib.SequenceMatcher(a=tn, b=[r[0] for r in rw], autojunk=False)
        for blk in sm.get_matching_blocks():
            for k in range(blk.size):
                times[blk.a + k] = list(rw[blk.b + k][1:])
        # interpolate gaps (e.g. "15" vs "fifteen")
        known = [i for i, x in enumerate(times) if x]
        for i in range(len(times)):
            if times[i] is None:
                lo = max([k for k in known if k < i], default=None)
                hi = min([k for k in known if k > i], default=None)
                t0 = times[lo][1] if lo is not None else s
                t1 = times[hi][0] if hi is not None else e
                n = (hi if hi is not None else len(times)) - (lo if lo is not None else -1)
                j = i - (lo if lo is not None else -1)
                times[i] = [t0 + (t1 - t0) * (j - 1) / n, t0 + (t1 - t0) * j / n]
        for x in times:  # never before the line's real onset, never inverted
            x[0] = round(max(x[0], s), 3)
            x[1] = round(max(x[1], x[0] + 0.05), 3)
        miss = len(toks) - len(known)
        if miss:
            print(f"  {l}: {miss} caption word(s) interpolated")
        out[l] = times
    return out


def build():
    clips = {}
    raw = take_clips() if ENGINE == "takes" else {l: trim(tts.read_wav(line_path(l))) for l, _, _ in LINES}
    for l, _, _ in LINES:
        c = squeeze_pauses(raw[l])
        # level-match on active speech (frames within 25 dB of the line's loudest), same measure as QA
        fr = c[: len(c) // 240 * 240].reshape(-1, 240)
        r = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)
        act = r[r > r.max() - 25]
        level = 10 * np.log10((10 ** (act / 10)).mean())
        clips[l] = c * 10 ** ((-22 + LINE_GAIN.get(l, 0.0) - level) / 20)
    t = LEAD_IN
    timing, parts, bites = {}, [], {}
    for l, _, _ in LINES:
        c = clips[l]
        d = len(c) / tts.SR
        pauses, _, _ = align.find_pauses(c, min_len=0.12, rel_db=REL_DB)
        timing[l] = {"start": round(t, 3), "end": round(t + d, 3),
                     "pauses": [(round(a, 3), round(b, 3)) for a, b in pauses if 0.1 < a and b < d - 0.1]}
        parts.append((t, c))
        t += d + DEFAULT_GAP + GAP_AFTER.get(l, 0.0)
        for name, b in BITES.items():  # film moment with its own sound
            if b["after"] == l:
                t += b["lead"]
                bites[name] = round(t, 3)
                t += b["src"][1] - b["src"][0] + b["tail"]
    total = t + TAIL
    buf = np.zeros(int(total * tts.SR) + 1, np.float32)
    for st, c in parts:
        a = int(st * tts.SR)
        buf[a:a + len(c)] += c
    os.makedirs(BUILD, exist_ok=True)
    tts.write_wav(os.path.join(BUILD, "voice.wav"), buf)
    words = word_times(buf, timing)
    json.dump({"duration": round(total, 3), "lines": timing, "bites": bites, "words": words},
              open(os.path.join(BUILD, "timing.json"), "w"), indent=1)
    print(f"voice track {total:.2f}s")
    for l, v in timing.items():
        print(f"  {l:8s} {v['start']:6.2f}-{v['end']:6.2f}")
    return total


if __name__ == "__main__":
    synth_takes() if ENGINE == "takes" else synth_all()
    build()
