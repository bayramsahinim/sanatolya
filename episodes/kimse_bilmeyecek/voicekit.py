"""Shared voice pipeline for Kimse Bilmeyecek episodes 2+ (ep. 1 keeps its own voice.py, already published).

An episode passes a config module with: LINES, TAKES, VOICES, ACTING, EMO, TAKE_DIR, BUILD, MODEL, TAKE_VER, TAKE_MODEL,
TEMPO, HOOK_TEMPO, MAX_PAUSE, PAUSE_KEEP, LEAD_IN, LEVEL, EXTERNAL ({line id: wav path} for lines that come from
elsewhere, e.g. a recap line reused from the previous episode) and optionally LINE_TAKE (pick-up takes), HEAD_CUT and
REUSE (lines cut from other lines).

One Gemini TTS take per speaker group (cached in TAKE_DIR, committed, so re-renders spend no quota), split into lines
with Whisper (Turkish) and laid out on one dialogue timeline -> BUILD/lines/*.wav + BUILD/timeline.json.
"""
import difflib
import functools
import json
import os
import subprocess

import numpy as np

from cinecode import tts
from episodes.kimse_bilmeyecek.voice import cut_burst, level_db, norm, onset_trim, tighten

SR = tts.SR


@functools.lru_cache(None)
def _whisper_model():
    from faster_whisper import WhisperModel
    return WhisperModel("small", device="cpu", compute_type="int8")


def whisper(a, vad=True):
    from scipy.signal import resample_poly
    segs, _ = _whisper_model().transcribe(resample_poly(a, 2, 3).astype(np.float32), language="tr",
                                          word_timestamps=True, vad_filter=vad,
                                          vad_parameters=dict(min_silence_duration_ms=200) if vad else None)
    return [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]


def take_of(cfg, spk):
    s = "ZEHRA" if spk == "ZEHRA_IC" else spk
    return next(k for k, v in cfg.TAKES.items() if s in v["speakers"])


def line_take(cfg, l, spk):
    """LINE_TAKE ({line id: take name}) moves rewritten lines into a later pick-up take."""
    return getattr(cfg, "LINE_TAKE", {}).get(l) or take_of(cfg, spk)


def reuse(cfg):
    """REUSE ({line id: (source line id, first word index)}): a line cut from another line's audio, e.g. a cold open
    that plays a later moment of the episode first."""
    return getattr(cfg, "REUSE", {})


def take_lines(cfg, name):
    return [(l, s, t) for l, s, t, _ in cfg.LINES
            if l not in cfg.EXTERNAL and l not in reuse(cfg) and line_take(cfg, l, s) == name]


def cut_from_word(x, k):
    """x from its k-th word, cut at the quietest 10 ms just before it."""
    if k == 0:
        return x
    t = whisper(x)[k][1]
    h = int(0.01 * SR)
    lo, hi = int(max(0.0, t - 0.15) * 100), int(t * 100) + 2
    db = [np.sqrt((x[i * h:(i + 1) * h] ** 2).mean()) for i in range(lo, hi)]
    return onset_trim(x[(lo + int(np.argmin(db))) * h:])


def take_text(cfg, name):
    body = "\n".join(cfg.EMO.get(l, t) for l, _, t in take_lines(cfg, name))
    return cfg.TAKES[name]["direction"] + " " + cfg.ACTING + "\n\n" + body


def take_path(cfg, name):
    return os.path.join(cfg.TAKE_DIR, f"{name}_{cfg.TAKE_VER.get(name, 'v1')}.wav")


def synth_take(cfg, name):
    path = take_path(cfg, name)
    if not os.path.exists(path):
        model = cfg.TAKE_MODEL.get(name, cfg.MODEL)
        voice = cfg.VOICES[cfg.TAKES[name]["speakers"][0]]
        print(f"  synth {name} ({model}, {voice}) ...")
        os.makedirs(cfg.TAKE_DIR, exist_ok=True)
        tts.synth(take_text(cfg, name), path, model, voice=voice)
    return path


def split_take(cfg, name):
    """Cut one take into its lines: Whisper words aligned to the script, edges snapped to the real sound."""
    a = tts.read_wav(synth_take(cfg, name))
    lines = take_lines(cfg, name)
    ref = [(norm(w), li) for li, (_, _, t) in enumerate(lines) for w in t.split() if norm(w)]

    def align(vad):
        hyp = [(norm(w), s, e) for w, s, e in whisper(a, vad=vad) if norm(w)]
        sm = difflib.SequenceMatcher(a=[r[0] for r in ref], b=[h[0] for h in hyp], autojunk=False)
        hits = {}
        for blk in sm.get_matching_blocks():
            for q in range(blk.size):
                hits.setdefault(ref[blk.a + q][1], []).append(hyp[blk.b + q])
        return hyp, hits

    hyp, hits = align(True)
    if len(hits) < len(lines):   # the VAD can drop whole sentences of a quiet inner-voice take
        hyp, hits = align(False)
    hop = int(0.01 * SR)
    ref_db = 20 * np.log10(np.abs(a).max() + 1e-9)
    out = {}
    for li, (l, s, t) in enumerate(lines):
        if li not in hits:
            raise RuntimeError(f"{name}: line {l!r} not found in the take: {[h[0] for h in hyp]}")
        h = hits[li]
        t0, t1 = h[0][1], h[-1][2]
        # words Whisper split or spelled its own way at the edges: take every hypothesis word up to the neighbours
        first_ref = next(r for r in ref if r[1] == li)[0]
        if h[0][0] != first_ref:
            prev_end = hits[li - 1][-1][2] if li - 1 in hits else -1.0
            cand = [x for x in hyp if prev_end - 0.01 <= x[1] < h[0][1]]
            if cand:
                t0 = cand[0][1]
        last_ref = [r for r in ref if r[1] == li][-1][0]
        if h[-1][0] != last_ref:
            next_start = hits[li + 1][0][1] if li + 1 in hits else 1e9
            cand = [x for x in hyp if h[-1][2] - 0.01 <= x[1] and x[2] <= next_start + 0.01]
            if cand:
                t1 = cand[-1][2]
        # Whisper can place a first word late: step back to where the sound really begins (not into the last line)
        prev_end = hits[li - 1][-1][2] + 0.1 if li - 1 in hits else 0.0
        k, gap, first = int(t0 * 100), 0, None
        while k > max(prev_end * 100, t0 * 100 - 80) and gap < 25:
            fr = a[(k - 1) * hop:k * hop]
            loud = len(fr) > 0 and 20 * np.log10(np.sqrt((fr ** 2).mean()) + 1e-9) >= ref_db - 42
            gap = 0 if loud else gap + 1
            if loud:
                first = k - 1
            k -= 1
        if first is not None and first / 100 < t0:
            t0 = first / 100
        # end at the first real silence (120 ms: a stop consonant's closure is not the end of the line)
        i, quiet = int(max(0, t1 - 0.05) * 100), 0
        while i < len(a) // hop and i < int((t1 + 0.35) * 100):
            fr = a[i * hop:(i + 1) * hop]
            quiet = quiet + 1 if 20 * np.log10(np.sqrt((fr ** 2).mean()) + 1e-9) < ref_db - 42 else 0
            if quiet >= 12:
                break
            i += 1
        x = a[int(max(0, t0 - 0.05) * SR): i * hop]
        if li == len(lines) - 1:
            x = cut_burst(x)
        x = onset_trim(tighten(x, cfg.PAUSE_KEEP.get(name, cfg.MAX_PAUSE)))
        print(f"  {l:10s} {len(h)}/{sum(1 for r in ref if r[1] == li)} words  {t0:6.2f}-{t1:6.2f}  {len(x) / SR:4.2f}s")
        out[l] = x
    return out


def build(cfg):
    os.makedirs(os.path.join(cfg.BUILD, "lines"), exist_ok=True)
    clips, take_db = {}, {}
    for name in cfg.TAKES:
        print(name)
        got = split_take(cfg, name)
        clips.update(got)
        med = float(np.median([level_db(x) for x in got.values()]))
        take_db.update({l: med for l in got})
    # HEAD_CUT ({line id: first word index}): drop words of a line cut from the script that cling to the next one
    for l, k in getattr(cfg, "HEAD_CUT", {}).items():
        clips[l] = cut_from_word(clips[l], k)
    for l, (src, k) in reuse(cfg).items():
        clips[l], take_db[l] = cut_from_word(clips[src], k), take_db[src]
    for l, path in cfg.EXTERNAL.items():
        clips[l] = tts.read_wav(path)
        take_db[l] = level_db(clips[l])
    t = cfg.LEAD_IN
    timeline = []
    for l, s, txt, gap in cfg.LINES:
        x = clips[l]
        raw, sped = os.path.join(cfg.BUILD, "lines", f"{l}_raw.wav"), os.path.join(cfg.BUILD, "lines", f"{l}.wav")
        tts.write_wav(raw, x)
        tempo = 1.0 if l in cfg.EXTERNAL else cfg.HOOK_TEMPO if l == "hook" else cfg.TEMPO
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", f"atempo={tempo}", "-ar", str(SR), sped],
                       check=True)
        x = tts.read_wav(sped)
        # keep half of each line's loudness difference from its take (a shout stays louder), plus the mix intent
        rel = float(np.clip(0.5 * (level_db(clips[l]) - take_db[l]), -5, 5)) + cfg.LEVEL.get(l, 0.0)
        x = x / 10 ** (level_db(x) / 20) * 0.12 * 10 ** (rel / 20)
        tts.write_wav(sped, np.clip(x, -1, 1))
        d = len(x) / SR
        timeline.append({"id": l, "speaker": s, "text": txt, "start": round(t, 3), "end": round(t + d, 3)})
        t += d + (gap if gap >= 1.0 else gap * getattr(cfg, "GAP_SCALE", 0.55))  # tight cues; story beats (>= 1 s) stay
    dur = round(t + 0.2, 3)
    words = {}
    for e in timeline:
        x = tts.read_wav(os.path.join(cfg.BUILD, "lines", f"{e['id']}.wav"))
        ww = whisper(x)
        if len(ww) < 0.8 * len(e["text"].split()):  # the VAD dropped a sentence: listen to the whole clip
            ww2 = whisper(x, vad=False)
            ww = ww2 if len(ww2) > len(ww) else ww
        if ww and len(ww) < 0.8 * len(e["text"].split()):  # still short: transcribe what follows the last word
            t_end = ww[-1][2]
            tail = whisper(x[int(t_end * SR):], vad=False)
            ww = ww + [(w, s + t_end, en + t_end) for w, s, en in tail]
        words[e["id"]] = [(w, round(e["start"] + s, 3), round(e["start"] + en, 3)) for w, s, en in ww]
    json.dump({"duration": dur, "lines": timeline, "words": words},
              open(os.path.join(cfg.BUILD, "timeline.json"), "w"), indent=1, ensure_ascii=False)
    for e in timeline:
        print(f"  {e['start']:6.2f}-{e['end']:6.2f} {e['speaker']:9s} {e['text']}")
    print(f"total {dur:.2f}s")
