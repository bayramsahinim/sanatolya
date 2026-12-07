"""Record a part's dubbed narration (one take, Charon voice, same style as the English) and find each line in it.

    python -m episodes.zeus.dub.record es [part ...]

Writes assets/audio/dub/<lang>/take/<part>.wav and <part>.json ({line id: [start, end]} in the take).
Lines are located with multilingual Whisper word timings matched back to the translated script.
"""
import difflib
import json
import pathlib
import re
import sys
import unicodedata

import numpy as np

from cinecode import tts
from episodes.zeus.narrate import speech_bounds, MODELS, STYLE
from cinecode.align import find_pauses
from episodes.zeus.assemble import PARTS

DIR = pathlib.Path(__file__).parent
LANGS = {"es": "Spanish", "pt": "Brazilian Portuguese", "de": "German", "fr": "French", "tr": "Turkish"}


def style(lang):
    # an inline bracketed direction: a spelled-out instruction gets read aloud (translated) in a foreign take
    return "[energetic, fast, punchy, warm, slightly dramatic YouTube storytelling narrator]\n"


def script(lang):
    return json.loads((DIR / f"{lang}.json").read_text())


def lines_of(lang, part):
    tr = script(lang).get(part, {})
    order = [r["id"] for r in json.loads((DIR / "timing.json").read_text())[part]]
    return [(k, tr[k]) for k in order]


def norm(w):
    w = unicodedata.normalize("NFKD", w.lower().replace("ı", "i"))
    w = "".join(c for c in w if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9ß]", "", w)


_WM = None


def whisper_words(audio, lang, sr=tts.SR):
    global _WM
    from faster_whisper import WhisperModel
    from scipy.signal import resample_poly
    if _WM is None:
        _WM = WhisperModel("small", device="cpu", compute_type="int8")
    a = resample_poly(np.asarray(audio, np.float32), 16000, sr).astype(np.float32)
    segs, _ = _WM.transcribe(a, word_timestamps=True, language=lang)
    return [(w.word.strip(), w.start, w.end) for sg in segs for w in sg.words]


def align(audio, lines, lang, sr=tts.SR):
    ww = whisper_words(audio, lang, sr)
    tw = [norm(w) for w, _, _ in ww]
    sw, sline = [], []
    for li, (_, t) in enumerate(lines):
        for w in re.split(r"[\s\-—…]+|\.\.\.", t):
            if norm(w):
                sw.append(norm(w))
                sline.append(li)
    sm = difflib.SequenceMatcher(None, sw, tw, autojunk=False)
    st, en = [None] * len(sw), [None] * len(sw)
    for a, b, n in sm.get_matching_blocks():
        for k in range(n):
            st[a + k], en[a + k] = ww[b + k][1], ww[b + k][2]
    matched = sum(x is not None for x in st)
    known = [i for i in range(len(sw)) if st[i] is not None]
    for i in range(len(sw)):
        if st[i] is None:
            lo = max([k for k in known if k < i], default=None)
            hi = min([k for k in known if k > i], default=None)
            t0 = en[lo] if lo is not None else 0.0
            t1 = st[hi] if hi is not None else len(audio) / sr
            j0 = lo if lo is not None else -1
            j1 = hi if hi is not None else len(sw)
            st[i] = t0 + (t1 - t0) * (i - j0) / (j1 - j0)
            en[i] = st[i] + 0.2
    P = find_pauses(audio, min_len=0.08, rel_db=34)[0]
    spans = []
    for li in range(len(lines)):
        idx = [k for k in range(len(sw)) if sline[k] == li]
        spans.append([max(0.0, st[idx[0]] - 0.06), en[idx[-1]] + 0.06])
    for i in range(len(spans) - 1):
        e, s2 = spans[i][1], spans[i + 1][0]
        cand = [p for p in P if p[1] > e - 0.25 and p[0] < s2 + 0.25]
        if cand:
            p = max(cand, key=lambda q: q[1] - q[0])
            spans[i][1], spans[i + 1][0] = p[0], p[1]
        elif s2 < e:
            spans[i][1] = spans[i + 1][0] = (e + s2) / 2
    s0, e0 = speech_bounds(audio)
    spans[0][0] = max(spans[0][0] - 0.1, s0)
    spans[-1][1] = max(spans[-1][1], e0)
    return {lid: [round(a, 3), round(b, 3)] for (lid, _), (a, b) in zip(lines, spans)}, matched, len(sw)


DUB_MODELS = MODELS + ["gemini-3.8-flash-lite-tts", "gemini-2.5-flash-preview-tts", "gemini-2.5-pro-preview-tts"]


def record(lang, parts, model=None):
    """One take for several parts (saves requests: the TTS quota is per request), cut back into one take per part."""
    parts = [p for p in parts if lines_of(lang, p)]
    if not parts:
        return
    lines = [(f"{p}:{k}", t) for p in parts for k, t in lines_of(lang, p)]
    out = pathlib.Path(f"assets/audio/dub/{lang}/take")
    out.mkdir(parents=True, exist_ok=True)
    wav = out / ("_".join(parts) + ".group.wav" if len(parts) > 1 else f"{parts[0]}.full.wav")
    for attempt in range(3):
        audio = None
        for mdl in ([model] if model else DUB_MODELS):
            try:
                audio = tts.synth(style(lang) + "\n".join(t for _, t in lines), str(wav), mdl, voice="Charon")
                print("model:", mdl)
                break
            except RuntimeError as e:
                print(mdl, "failed:", str(e)[:90].replace("\n", " "))
        if audio is None:
            raise SystemExit("no take")
        spans, m, nw = align(audio, lines, lang)
        lead_in = spans[lines[0][0]][0] - speech_bounds(audio)[0]
        if m >= 0.75 * nw and lead_in < 1.0:
            break
        print(f"bad take (matched {m}/{nw}, {lead_in:.1f}s before the first line); again")
        wav.unlink()
    print(f"{lang} {'+'.join(parts)}: take {len(audio) / tts.SR:.1f}s, whisper matched {m}/{nw} words")
    for p in parts:
        mine = {k.split(":", 1)[1]: v for k, v in spans.items() if k.startswith(p + ":")}
        a = max(0.0, min(v[0] for v in mine.values()) - 0.05)
        b = max(v[1] for v in mine.values()) + 0.05
        tts.write_wav(str(out / f"{p}.wav"), audio[int(a * tts.SR):int(b * tts.SR)])
        mine = {k: [round(x - a, 3), round(y - a, 3)] for k, (x, y) in mine.items()}
        (out / f"{p}.json").write_text(json.dumps(mine).replace('], "', '],\n "') + "\n")


if __name__ == "__main__":
    a = sys.argv[1:]
    model = a.pop(a.index("--model") + 1) if "--model" in a else None
    a = [x for x in a if x != "--model"]
    lang, groups = a[0], a[1:] or [p for p in PARTS if p != "endscreen"]
    for g in groups:                       # a group is parts joined by "+", e.g. level4+level5+level6
        record(lang, g.split("+"), model)
