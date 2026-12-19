"""Voices for Kimse Bilmeyecek ep. 1: one Gemini TTS take per speaker group, split into lines with Whisper (Turkish),
then laid out on one dialogue timeline.

usage: python -m episodes.kimse_bilmeyecek.voice        -> build/kimse_bilmeyecek/lines/*.wav + timeline.json
The takes are cached in assets/audio/tts_kimse/ (committed, so re-renders spend no quota).
"""
import difflib
import json
import os
import re
import subprocess

import numpy as np

from cinecode import tts
from episodes.kimse_bilmeyecek.script import LINES, TAKES, VOICES

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TAKE_DIR = os.path.join(ROOT, "assets", "audio", "tts_kimse")
BUILD = os.path.join(ROOT, "build", "kimse_bilmeyecek")
MODEL = "gemini-3.8-flash-tts"
FALLBACK = ("gemini-3.1-flash-tts-preview", "gemini-2.5-pro-preview-tts")
SR = tts.SR
NAMES = {"ZEHRA": "Zehra", "NERMIN": "Nermin", "KENAN": "Kenan", "FIKRIYE": "Fikriye", "KAAN": "Kaan",
         "SELIN": "Selin", "NAZLI": "Nazlı"}
TEMPO = {k: 1.0 for k in ("ZEHRA_IC", "ZEHRA", "NERMIN", "KENAN", "FIKRIYE", "KAAN", "SELIN", "NAZLI")}  # no speed-ups
MAX_PAUSE = 0.32  # longest pause kept inside a line (drama breathes; the beats between lines are set in the script)
LEAD_IN = 0.25
TAKE_VER = {"zehra": "v2", "nermin": "v2", "selin": "v2", "fikriye": "v2"}  # v2: revised script (Dec 19)


def norm(w):
    w = w.replace("İ", "i").replace("I", "ı").lower()
    w = w.replace("â", "a").replace("î", "i").replace("û", "u")
    return re.sub(r"[^a-zçğıöşü0-9]", "", w)


def take_of(spk):
    s = "ZEHRA" if spk == "ZEHRA_IC" else spk
    return next(k for k, v in TAKES.items() if s in v["speakers"])


def take_text(name):
    spk = TAKES[name]["speakers"]
    lines = [(l, s, t) for l, s, t, _ in LINES if take_of(s) == name]
    body = "\n".join(t for _, _, t in lines)
    return TAKES[name]["direction"] + "\n\n" + body, None


def synth_take(name):
    path = os.path.join(TAKE_DIR, f"{name}_{TAKE_VER.get(name, 'v1')}.wav")
    text, speakers = take_text(name)
    if not os.path.exists(path):
        for model in (MODEL,) + FALLBACK:  # free-tier quotas are per model: a whole take stays on one model
            print(f"  synth {name} ({model}) ...")
            try:
                tts.synth(text, path, model, voice=VOICES[TAKES[name]["speakers"][0]])
                break
            except RuntimeError as e:
                if "quota" not in str(e):
                    raise
                print("   ", str(e)[:80])
        else:
            raise RuntimeError(f"no TTS quota left for {name}")
    return path


def whisper(a):
    from faster_whisper import WhisperModel
    from scipy.signal import resample_poly
    m = WhisperModel("small", device="cpu", compute_type="int8")
    segs, _ = m.transcribe(resample_poly(a, 2, 3).astype(np.float32), language="tr", word_timestamps=True,
                          vad_filter=True, vad_parameters=dict(min_silence_duration_ms=200))
    return [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]


def tighten(a, max_pause):
    hop = int(0.01 * SR)
    n = len(a) // hop
    db = 20 * np.log10(np.sqrt((a[: n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-9)
    silent = db < np.percentile(db, 95) - 32
    out, i, keep = [], 0, int(max_pause / 0.01)
    while i < n:
        if silent[i]:
            j = i
            while j < n and silent[j]:
                j += 1
            take = min(j - i, keep)
            out.append(a[i * hop:(i + take // 2) * hop])
            out.append(a[(j - (take - take // 2)) * hop:j * hop])
            i = j
        else:
            out.append(a[i * hop:(i + 1) * hop])
            i += 1
    return np.concatenate(out)


def onset_trim(x):
    """Start right at the voice onset and end right after the last sound, with short fades."""
    w5 = int(0.005 * SR)
    env = np.array([np.abs(x[i:i + w5]).max() for i in range(0, len(x) - w5, w5)])
    thr = 0.04 * env.max()
    on = int(np.argmax(env > thr))
    off = len(env) - int(np.argmax(env[::-1] > thr))
    x = x[max(0, on * w5 - int(0.02 * SR)): min(len(x), off * w5 + int(0.08 * SR))].copy()
    fi, fo = int(0.01 * SR), int(0.05 * SR)
    x[:fi] *= np.linspace(0, 1, fi)
    x[-fo:] *= np.linspace(1, 0, fo)
    return x


def cut_burst(x):
    """Gemini ends a take with a short loud noise burst: if the last 0.25 s hold a frame far above the speech level,
    cut at the quietest frame before it."""
    h = int(0.02 * SR)
    n = len(x) // h
    db = 20 * np.log10(np.sqrt((x[: n * h].reshape(n, h) ** 2).mean(1)) + 1e-9)
    body = np.percentile(db, 70)
    tail0 = max(0, n - int(0.25 / 0.02))
    loud = [i for i in range(tail0, n) if db[i] > body + 9]
    if not loud:
        return x
    j = loud[0]
    k = int(np.argmin(db[max(0, j - 15):j])) + max(0, j - 15)
    if db[k] > body - 8:  # no dip before it: that's speech (a stressed last syllable), not the burst
        return x
    return x[: k * h]


def split_take(name):
    a = tts.read_wav(synth_take(name))
    ww = whisper(a)
    hyp = [(norm(w), s, e) for w, s, e in ww if norm(w)]
    lines = [(l, s, t) for l, s, t, _ in LINES if take_of(s) == name]
    ref = [(norm(w), li) for li, (_, _, t) in enumerate(lines) for w in t.split() if norm(w)]
    sm = difflib.SequenceMatcher(a=[r[0] for r in ref], b=[h[0] for h in hyp], autojunk=False)
    hits = {}
    for blk in sm.get_matching_blocks():
        for q in range(blk.size):
            li = ref[blk.a + q][1]
            hits.setdefault(li, []).append(hyp[blk.b + q])
    out = {}
    for li, (l, s, t) in enumerate(lines):
        if li not in hits:
            raise RuntimeError(f"{name}: line {l!r} not found in the take: {[h[0] for h in hyp]}")
        h = hits[li]
        n_ref = sum(1 for r in ref if r[1] == li)
        t0, t1 = h[0][1], h[-1][2]
        # unmatched words at the edges (Whisper splits "Nazlı'nın" -> "Nazlı" + "'nın", "Kapıyı" -> "Kapı" + ...):
        # take every hypothesis word between the previous line's last match and the next line's first match
        first_ref = next(r for r in ref if r[1] == li)[0]
        if h[0][0] != first_ref:
            prev_end = hits[li - 1][-1][2] if li > 0 and li - 1 in hits else -1.0
            cand = [x for x in hyp if prev_end - 0.01 <= x[1] < h[0][1]]
            if cand:
                t0 = cand[0][1]
        last_ref = [r for r in ref if r[1] == li][-1][0]
        if h[-1][0] != last_ref:
            next_start = hits[li + 1][0][1] if li + 1 in hits else 1e9
            cand = [x for x in hyp if h[-1][2] - 0.01 <= x[1] and x[2] <= next_start + 0.01]
            if cand:
                t1 = cand[-1][2]
        # end at the first real silence after the last word (Gemini can add a loud noise burst after the take)
        hop = int(0.01 * SR)
        ref_db = 20 * np.log10(np.abs(a).max() + 1e-9)
        i, quiet = int(max(0, t1 - 0.05) * 100), 0
        while i < len(a) // hop and i < int((t1 + 0.35) * 100):
            fr = a[i * hop:(i + 1) * hop]
            quiet = quiet + 1 if 20 * np.log10(np.sqrt((fr ** 2).mean()) + 1e-9) < ref_db - 42 else 0
            if quiet >= 4:
                break
            i += 1
        x = a[int(max(0, t0 - 0.05) * SR): i * hop]  # 0.12 let the end of the previous line in ("a", "la")
        if li == len(lines) - 1:  # the burst only comes at the end of a take
            x = cut_burst(x)
        x = onset_trim(tighten(x, MAX_PAUSE))
        print(f"  {l:9s} {len(h)}/{n_ref} words  {t0:6.2f}-{t1:6.2f}  {len(x) / SR:4.2f}s")
        out[l] = x
    return out


def build():
    os.makedirs(os.path.join(BUILD, "lines"), exist_ok=True)
    clips = {}
    for name in TAKES:
        print(name)
        clips.update(split_take(name))
    t = LEAD_IN
    timeline = []
    for l, s, txt, gap in LINES:
        x = clips[l]
        raw, sped = os.path.join(BUILD, "lines", f"{l}_raw.wav"), os.path.join(BUILD, "lines", f"{l}.wav")
        tts.write_wav(raw, x)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", f"atempo={TEMPO[s]}", "-ar", str(SR), sped],
                       check=True)
        x = tts.read_wav(sped)
        # one speech level for every line (the drama's loud/quiet comes from the acting, not from gain)
        hop = int(0.02 * SR)
        r = np.sqrt((x[: len(x) // hop * hop].reshape(-1, hop) ** 2).mean(1))
        x = x / (np.percentile(r, 90) + 1e-9) * 0.12
        tts.write_wav(sped, np.clip(x, -1, 1))
        d = len(x) / SR
        timeline.append({"id": l, "speaker": s, "text": txt, "start": round(t, 3), "end": round(t + d, 3)})
        t += d + gap
    dur = round(t + 0.2, 3)
    words = word_times(timeline)
    json.dump({"duration": dur, "lines": timeline, "words": words},
              open(os.path.join(BUILD, "timeline.json"), "w"), indent=1, ensure_ascii=False)
    for e in timeline:
        print(f"  {e['start']:6.2f}-{e['end']:6.2f} {e['speaker']:9s} {e['text']}")
    print(f"total {dur:.2f}s")


def word_times(timeline):
    """Per-line word start times (Whisper on each finished line) for karaoke-free subtitles timing and lip sync."""
    out = {}
    for e in timeline:
        x = tts.read_wav(os.path.join(BUILD, "lines", f"{e['id']}.wav"))
        ww = whisper(x)
        out[e["id"]] = [(w, round(e["start"] + s, 3), round(e["start"] + en, 3)) for w, s, en in ww]
    return out


if __name__ == "__main__":
    build()
