"""Record a LEVEL's narration with the Charon voice and measure where each line sits in the take.

    python -m episodes.zeus.narrate level1 [--model gemini-3.8-flash-tts]

Writes assets/audio/tts_zeus/<level>_Charon.wav and <level>_Charon.json ({line id: [start, end]} in seconds).
Line boundaries are found among the take's pauses with a small dynamic programme: each boundary should
fall near where the syllable count predicts it, and longer pauses are preferred.
"""
import importlib
import json
import pathlib
import sys

import numpy as np

from cinecode import tts
from cinecode.align import find_pauses, syllables, envelope_db, HOP

STYLE = ("Read the following as an energetic YouTube storytelling narrator: fast, punchy, confident, "
         "warm and slightly dramatic, like telling a gripping story to a friend. Keep a brisk pace "
         "around 165 words per minute with short pauses only. Text:\n")
OUT = pathlib.Path("assets/audio/tts_zeus")
MODELS = ["gemini-3.8-flash-tts", "gemini-3.1-flash-tts-preview"]


def speech_bounds(audio, sr=tts.SR, rel_db=38):
    db = envelope_db(audio)
    on = np.where(db > np.percentile(db, 95) - rel_db)[0]
    return on[0] * HOP / sr, (on[-1] + 1) * HOP / sr


def boundaries(audio, lines, sr=tts.SR):
    s0, e0 = speech_bounds(audio)
    P = [p for p in find_pauses(audio, min_len=0.12, rel_db=34)[0] if s0 < p[0] and p[1] < e0]
    w = np.array([max(1, syllables(t)) for _, t in lines], float)
    cum = np.cumsum(w)[:-1] / w.sum()
    E = s0 + (e0 - s0) * cum
    n, m = len(E), len(P)
    if m < n:
        raise RuntimeError(f"only {m} pauses for {n} boundaries")
    mid = np.array([(a + b) / 2 for a, b in P])
    ln = np.array([b - a for a, b in P])
    span = e0 - s0

    def cost(k, j):
        return ((mid[j] - E[k]) / (span * 0.04)) ** 2 - 3.0 * min(ln[j], 0.8)
    INF = 1e18
    D = np.full((n, m), INF)
    B = np.zeros((n, m), int)
    for j in range(m):
        D[0, j] = cost(0, j)
    for k in range(1, n):
        best, arg = INF, -1
        for j in range(m):
            if j > 0 and D[k - 1, j - 1] < best:
                best, arg = D[k - 1, j - 1], j - 1
            if arg >= 0:
                D[k, j] = best + cost(k, j)
                B[k, j] = arg
    j = int(np.argmin(D[n - 1]))
    pick = [j]
    for k in range(n - 1, 0, -1):
        j = B[k, j]
        pick.append(j)
    pick = pick[::-1]
    spans, start = {}, s0
    for (k, (lid, _)), j in zip(enumerate(lines[:-1]), pick):
        spans[lid] = [round(start, 3), round(P[j][0], 3)]
        start = P[j][1]
    spans[lines[-1][0]] = [round(start, 3), round(e0, 3)]
    return spans, [(round(P[j][0], 2), round(ln[j], 2), round(E[k], 2)) for k, j in enumerate(pick)]


def _wav_b64(x, sr=tts.SR):
    import base64, io, wave
    b = io.BytesIO()
    with wave.open(b, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())
    return base64.b64encode(b.getvalue()).decode()


def _norm(w):
    import re
    return re.sub(r"[^a-z0-9]", "", w.lower())


def transcribe_align(audio, lines, sr=tts.SR, models=("gemini-3.5-flash", "gemini-2.5-flash", "gemini-3.8-flash", "gemini-flash-latest")):
    """Cut the take at every pause, have Gemini transcribe each piece, then match the words back to the
    script: each line ends at the end of the piece holding its last word."""
    import difflib, time
    s0, e0 = speech_bounds(audio)
    P = [p for p in find_pauses(audio, min_len=0.12, rel_db=34)[0] if s0 < p[0] and p[1] < e0]
    edges = [s0] + [x for p in P for x in p] + [e0]
    pieces = [(edges[2 * i], edges[2 * i + 1]) for i in range(len(edges) // 2)]
    parts = [{"text": f"There are {len(pieces)} short audio clips cut from one narration, in order. Transcribe "
                      "each clip exactly (English). Reply with ONLY a JSON array of strings, one per clip, in "
                      "order; use an empty string for a clip with no words."}]
    for i, (a, b) in enumerate(pieces):
        parts.append({"text": f"Clip {i + 1}:"})
        parts.append({"inlineData": {"mimeType": "audio/wav", "data": _wav_b64(audio[int(a * sr):int(b * sr)])}})
    body = {"contents": [{"parts": parts}], "generationConfig": {"responseMimeType": "application/json"}}
    for k in range(4):
        model = models[k % len(models)]
        try:
            d = tts._post(model, body)
            txt = "".join(p.get("text", "") for p in d["candidates"][0]["content"]["parts"])
            tr = json.loads(txt)
            if len(tr) == len(pieces):
                break
            print("got", len(tr), "transcripts for", len(pieces), "clips; retrying")
        except Exception as e:
            print("transcribe retry:", model, str(e)[:120])
            time.sleep(4)
    else:
        raise RuntimeError("transcription failed")
    tw, tpiece = [], []
    for i, t in enumerate(tr):
        for w in t.split():
            if _norm(w):
                tw.append(_norm(w))
                tpiece.append(i)
    sw, sline = [], []
    for li, (_, t) in enumerate(lines):
        for w in t.replace("...", " ").split():
            if _norm(w):
                sw.append(_norm(w))
                sline.append(li)
    sm = difflib.SequenceMatcher(None, sw, tw, autojunk=False)
    s2t = {}
    for a, b, n in sm.get_matching_blocks():
        for k in range(n):
            s2t[a + k] = b + k
    print(f"matched {len(s2t)}/{len(sw)} script words")
    spans, start_piece = {}, 0
    for li, (lid, _) in enumerate(lines):
        idx = [k for k in range(len(sw)) if sline[k] == li]
        last = max((s2t[k] for k in idx if k in s2t), default=None)
        end_piece = tpiece[last] if last is not None else start_piece
        end_piece = max(end_piece, start_piece)
        spans[lid] = [round(pieces[start_piece][0], 3), round(pieces[end_piece][1], 3)]
        start_piece = min(end_piece + 1, len(pieces) - 1)
    return spans, tr


def whisper_words(audio, sr=tts.SR):
    """Local ASR (faster-whisper base.en) word timings: [(word, start, end)]."""
    from faster_whisper import WhisperModel
    from scipy.signal import resample_poly
    a = resample_poly(np.asarray(audio, np.float32), 16000, sr).astype(np.float32)
    m = WhisperModel("base.en", device="cpu", compute_type="int8")
    segs, _ = m.transcribe(a, word_timestamps=True, language="en")
    return [(w.word.strip(), w.start, w.end) for sg in segs for w in sg.words]


def whisper_align(audio, lines, sr=tts.SR):
    """Match the ASR words to the script; each line runs from its first word to its last, and the cut between
    two lines moves into the pause between them when there is one. Also returns each word's start."""
    import difflib
    ww = whisper_words(audio, sr)
    tw = [_norm(w) for w, _, _ in ww]
    sw, sline = [], []
    for li, (_, t) in enumerate(lines):
        for w in t.replace("...", " ").replace("—", " ").split():
            if _norm(w):
                sw.append(_norm(w))
                sline.append(li)
    sm = difflib.SequenceMatcher(None, sw, tw, autojunk=False)
    st, en = [None] * len(sw), [None] * len(sw)
    for a, b, n in sm.get_matching_blocks():
        for k in range(n):
            st[a + k], en[a + k] = ww[b + k][1], ww[b + k][2]
    print(f"whisper matched {sum(x is not None for x in st)}/{len(sw)} script words")
    # fill gaps by interpolation between known neighbours
    known = [i for i in range(len(sw)) if st[i] is not None]
    for i in range(len(sw)):
        if st[i] is None:
            lo = max([k for k in known if k < i], default=None)
            hi = min([k for k in known if k > i], default=None)
            t0 = en[lo] if lo is not None else 0.0
            t1 = st[hi] if hi is not None else len(audio) / sr
            j0 = lo if lo is not None else -1
            j1 = hi if hi is not None else len(sw)
            f = (i - j0) / (j1 - j0)
            st[i] = t0 + (t1 - t0) * f
            en[i] = st[i] + 0.2
    P = find_pauses(audio, min_len=0.08, rel_db=34)[0]
    spans, words = [], {}
    for li, (lid, _) in enumerate(lines):
        idx = [k for k in range(len(sw)) if sline[k] == li]
        spans.append([max(0.0, st[idx[0]] - 0.06), en[idx[-1]] + 0.06])
        words["_w_" + lid] = [round(st[k], 3) for k in idx]
    for i in range(len(spans) - 1):
        e, s2 = spans[i][1], spans[i + 1][0]
        cand = [p for p in P if p[1] > e - 0.25 and p[0] < s2 + 0.25]
        if cand:
            p = max(cand, key=lambda q: q[1] - q[0])
            spans[i][1], spans[i + 1][0] = p[0], p[1]
        elif s2 < e:
            spans[i][1] = spans[i + 1][0] = (e + s2) / 2
    s0, e0 = speech_bounds(audio)
    spans[0][0] = min(spans[0][0], s0)
    spans[-1][1] = max(spans[-1][1], e0)
    out = {lid: [round(a, 3), round(b, 3)] for (lid, _), (a, b) in zip(lines, spans)}
    return out, words


def record(level, model=None):
    mod = importlib.import_module(f"episodes.zeus.{level}")
    lines = mod.LINES
    text = STYLE + "\n".join(t for _, t in lines)
    wav = OUT / f"{level}_Charon.wav"
    audio = None
    for mdl in ([model] if model else MODELS):
        try:
            audio = tts.synth(text, str(wav), mdl, voice="Charon")
            print("model:", mdl)
            break
        except RuntimeError as e:
            print(mdl, "failed:", str(e)[:200])
    if audio is None:
        raise SystemExit("no take")
    spans, wordt = whisper_align(audio, lines)
    picks = None
    (OUT / f"{level}_Charon.json").write_text(json.dumps({**spans, **wordt}) .replace('], "', '],\n "') + "\n")
    words = sum(len(t.split()) for _, t in lines)
    print(f"take {len(audio) / tts.SR:.1f}s, {words / (len(audio) / tts.SR) * 60:.0f} wpm")
    for (lid, t), (a, b) in zip(lines, spans.values()):
        print(f"{lid}  {a:6.2f}-{b:6.2f}  ({b - a:4.2f}s)  {t[:60]}")
    print("pieces:", picks)
    return wav, spans


if __name__ == "__main__":
    a = sys.argv[1:]
    record(a[0], a[a.index("--model") + 1] if "--model" in a else None)
