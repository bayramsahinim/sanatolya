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
from episodes.kimse_bilmeyecek.script import ACTING, EMO, LINES, TAKES, VOICES

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TAKE_DIR = os.path.join(ROOT, "assets", "audio", "tts_kimse")
BUILD = os.path.join(ROOT, "build", "kimse_bilmeyecek")
MODEL = "gemini-2.5-flash-preview-tts"  # v3: every character on one model, with per-line acting cues
FALLBACK = ()
SR = tts.SR
NAMES = {"ZEHRA": "Zehra", "NERMIN": "Nermin", "KENAN": "Kenan", "FIKRIYE": "Fikriye", "KAAN": "Kaan",
         "SELIN": "Selin", "NAZLI": "Nazlı"}
# v3b (user: "dialogues too slow"): a light 8% tempo-up (atempo keeps the pitch), hook 12%
TEMPO = {k: 1.08 for k in ("ZEHRA_IC", "ZEHRA", "NERMIN", "KENAN", "FIKRIYE", "KAAN", "SELIN", "NAZLI")}
HOOK_TEMPO = 1.12
MAX_PAUSE = 0.2
PAUSE_KEEP = {"kenan": 0.55}  # his shocked "Bu bilezik... bu nereden çıktı?" needs its breath  # longest pause kept inside a line (drama breathes; the beats between lines are set in the script)
LEAD_IN = 0.25
TAKE_VER = {**{k: "v3" for k in TAKES}, "fikriye": "v4", "kaan": "v4", "zehra": "v5", "selin": "v5", "kenan": "v6"}  # v6: Kenan via AI Studio (Charon, acted)
# v5 (user: Zehra too whiny, story jumps): Zehra recast (Kore, proud), Selin gets a line; the only model left today
TAKE_MODEL = {"zehra": "gemini-3.1-flash-tts-preview", "selin": "gemini-3.1-flash-tts-preview"}
HOOK_FILE = "hook_whisper_v2.wav"  # v3: acted takes with per-line cues (v2: revised script)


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
    body = "\n".join(EMO.get(l, t) for l, _, t in lines)
    return TAKES[name]["direction"] + " " + ACTING + "\n\n" + body, None


def synth_take(name):
    path = os.path.join(TAKE_DIR, f"{name}_{TAKE_VER.get(name, 'v1')}.wav")
    text, speakers = take_text(name)
    if not os.path.exists(path):
        for model in ((TAKE_MODEL[name],) if name in TAKE_MODEL else (MODEL,) + FALLBACK):  # free-tier quotas are per model: a whole take stays on one model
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
        # v6: Whisper can place a line's first word late (Kenan's "Kızım" lost its start): step back to where the
        # sound really begins, never into the previous line
        prev_end = hits[li - 1][-1][2] + 0.1 if li > 0 and li - 1 in hits else 0.0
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
        i, quiet = int(max(0, t1 - 0.05) * 100), 0
        while i < len(a) // hop and i < int((t1 + 0.35) * 100):
            fr = a[i * hop:(i + 1) * hop]
            quiet = quiet + 1 if 20 * np.log10(np.sqrt((fr ** 2).mean()) + 1e-9) < ref_db - 42 else 0
            if quiet >= 12:  # 120 ms: a stop consonant's closure ("çıktı", "baktı") is not the end of the line
                break
            i += 1
        x = a[int(max(0, t0 - 0.05) * SR): i * hop]  # 0.12 let the end of the previous line in ("a", "la")
        if li == len(lines) - 1:  # the burst only comes at the end of a take
            x = cut_burst(x)
        x = onset_trim(tighten(x, PAUSE_KEEP.get(name, MAX_PAUSE)))
        print(f"  {l:9s} {len(h)}/{n_ref} words  {t0:6.2f}-{t1:6.2f}  {len(x) / SR:4.2f}s")
        out[l] = x
    return out


# mix intent on top of the acting: the shouts a bit up, the low menacing lines a bit down (never inaudible)
LEVEL = {"bilezik": 2.0, "kural": 3.0, "yeter": 3.0, "askim": 1.5, "gurur": 1.0,
         "korku": -1.5, "burada": -1.5, "tanima": -1.5, "kandir": -1.0, "tanidim": -1.5, "kizi": -2.0}
WHISPER_DB = 2.0  # v3b: the whisper was too quiet; a whisper has to sit a bit ABOVE speech level to read as loud


def level_db(x):
    hop = int(0.02 * SR)
    r = np.sqrt((x[: len(x) // hop * hop].reshape(-1, hop) ** 2).mean(1))
    return 20 * np.log10(np.percentile(r, 90) + 1e-9)


def build():
    os.makedirs(os.path.join(BUILD, "lines"), exist_ok=True)
    clips, take_db = {}, {}
    for name in TAKES:
        print(name)
        got = split_take(name)
        clips.update(got)
        lv = [level_db(x) for x in got.values()]
        for l in got:
            take_db[l] = float(np.median(lv))
    # the hook: a separate whispered take (same model and voice; in the long take it came out half-voiced)
    hw = tts.read_wav(os.path.join(TAKE_DIR, HOOK_FILE))
    clips["hook"] = onset_trim(tighten(cut_burst(hw), MAX_PAUSE))
    print(f"  hook      whisper take  {len(clips['hook']) / SR:4.2f}s")
    t = LEAD_IN
    timeline = []
    for l, s, txt, gap in LINES:
        x = clips[l]
        raw, sped = os.path.join(BUILD, "lines", f"{l}_raw.wav"), os.path.join(BUILD, "lines", f"{l}.wav")
        tts.write_wav(raw, x)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", f"atempo={HOOK_TEMPO if l == 'hook' else TEMPO[s]}", "-ar", str(SR), sped],
                       check=True)
        x = tts.read_wav(sped)
        # v3: keep half of each line's natural loudness difference from the rest of its take (a shout stays
        # louder, a whisper quieter), capped at +-5 dB; v2 levelled every line, which flattened the acting
        rel = WHISPER_DB if l == "hook" else float(np.clip(0.5 * (level_db(clips[l]) - take_db[l]), -5, 5))
        rel += LEVEL.get(l, 0.0)
        x = x / 10 ** (level_db(x) / 20) * 0.12 * 10 ** (rel / 20)
        print(f"  level {l:9s} {rel:+.1f} dB")
        tts.write_wav(sped, np.clip(x, -1, 1))
        d = len(x) / SR
        timeline.append({"id": l, "speaker": s, "text": txt, "start": round(t, 3), "end": round(t + d, 3)})
        t += d + (gap if gap >= 1.0 else gap * 0.55)  # v3b: tighter cues, the story beats (>=1 s) stay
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
