"""Glasses Short narration (copied from the Owen pipeline): ONE Gemini TTS take of the whole script, voice Fenrir,
tightened, lightly sped
(natural pace: the Astra Short at 1.25x felt rushed), word-timed.

usage: python -m episodes.tupac_story.voice   (fake: preview timing without audio)
Writes build/tupac_story/voice.wav and timing.json (line + word times from Whisper).

Steps: cut the spoken style direction off the front of the take (the model read it aloud),
shorten pauses to at most MAX_PAUSE, speed up by TEMPO with pitch kept (atempo), then
align Whisper word timestamps to the script words.
"""
import difflib
import json
import os
import re
import subprocess

import numpy as np

from cinecode import tts
from episodes.tupac_story.script import LINES

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TAKES = os.path.join(ROOT, "assets", "audio", "tts_tupac")  # full_fenrir_v1.wav, gemini-3.8-flash-tts, Fenrir
MODEL, VOICE = "gemini-3.8-flash-tts", "Algenib"  # gravelly: a rap-documentary narrator
BUILD = os.path.join(ROOT, "build", "tupac_story")
LEAD_IN = 0.08
MAX_PAUSE = 0.22
TARGET_WPS = 3.7
MAX_TEMPO = 1.18  # 1.12 gave 3.0 words/s (style guide: 3.3-4.7); Astra at 1.25 felt rushed
TAIL = 0.05
NUM = {"5": "five", "1971": "nineteen seventyone", "1994": "nineteen ninetyfour", "1996": "nineteen ninetysix",
       "25": "twentyfive", "14": "one point four", "7th": "seventh", "2pac": "tupac", "eyes": "eyez",
       "hiphops": "hip hops", "hiphop": "hip hop"}


def _whisper(a):
    from faster_whisper import WhisperModel
    from scipy.signal import resample_poly
    m = WhisperModel("small.en", device="cpu", compute_type="int8")
    segs, _ = m.transcribe(resample_poly(a, 2, 3).astype(np.float32), word_timestamps=True)
    return [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]


def _norm(w):
    w = re.sub(r"[^a-z0-9]", "", w.lower())
    return NUM.get(w, w)


def _tighten(a, sr, max_pause=None):
    hop = int(0.01 * sr)
    n = len(a) // hop
    db = 20 * np.log10(np.sqrt((a[: n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-9)
    silent = db < np.percentile(db, 95) - 30  # breaths count as pause too
    out, i, keep = [], 0, int((max_pause or MAX_PAUSE) / 0.01)
    while i < n:
        if silent[i]:
            j = i
            while j < n and silent[j]:
                j += 1
            L = j - i
            take = L if L <= keep else keep
            out.append(a[i * hop:(i + take // 2) * hop])
            out.append(a[(j - (take - take // 2)) * hop:j * hop])
            i = j
        else:
            out.append(a[i * hop:(i + 1) * hop])
            i += 1
    return np.concatenate(out)


def _rms(x):
    x = x[np.abs(x) > 0.02]
    return float(np.sqrt((x ** 2).mean())) if len(x) else 1.0


def _take(path, text, direction, max_pause, tail=0.06):
    """One line's take: synthesize (once), cut the spoken direction before the line's first words, end right after
    its last word (before Gemini's end-of-take noise burst), shorten long pauses."""
    if not os.path.exists(path):
        tts.synth(direction + " " + text, path, MODEL, VOICE)
    a = tts.read_wav(path)
    sr = tts.SR
    words = _whisper(a)
    ref = [_norm(x) for x in text.split()]
    hyp = [_norm(x[0]) for x in words]
    # the model sometimes reads the direction aloud, and directions quote bits of the line: take the LAST start
    # that still leaves room for the whole line
    first = max((k for k in range(len(hyp) - 1) if hyp[k:k + 2] == ref[:2] and len(hyp) - k >= 0.8 * len(ref)),
                default=None)
    if first is None:  # first word misheard: find words 2-3 and step back one word
        first = next(k for k in range(1, len(hyp) - 1) if hyp[k:k + 2] == ref[1:3]) - 1
    k = max(i for i, x in enumerate(hyp) if x == ref[-1])
    end = min(len(a), int((words[k][2] + tail) * sr))
    w10 = int(0.01 * sr)
    for i in range(int(words[k][1] * sr), end - w10, w10):
        if np.abs(a[i:i + w10]).max() > 0.97:
            end = max(int(words[k][1] * sr) + w10, i - w10)
            break
    a = a[int(max(0, words[first][1] - 0.04) * sr):end].copy()
    # whisper's word start can include the silence before it: start right at the voice onset
    w5 = int(0.005 * sr)
    env = np.array([np.abs(a[i:i + w5]).max() for i in range(0, min(len(a), sr) - w5, w5)])
    on = int(np.argmax(env > 0.05)) if (env > 0.05).any() else 0
    a = a[max(0, on * w5 - int(0.015 * sr)):]
    fo = int(0.03 * sr)
    a[-fo:] *= np.linspace(1, 0, fo)
    return _tighten(a, sr, max_pause)


# per line: (target words/s, longest pause kept, silence after the line)
TAKE_VER = {"hook": "v2"}  # v1 hook read the long direction aloud and came out slow
MAX_TEMPO_LINE = {"hook": 1.2}  # the hook bursts in fast (user rule); the story keeps a natural pace
PACE = {"hook": (3.6, 0.3, 0.15), "one": (3.8, 0.3, 0.12), "wipe": (3.2, 0.4, 0.12), "two": (3.8, 0.3, 0.12),
        "potato": (3.6, 0.3, 0.12), "three": (4.0, 0.3, 0.12), "legal": (3.0, 0.45, 0.15), "end": (3.6, 0.35, 0.0)}


def build():
    sr = tts.SR
    os.makedirs(TAKES, exist_ok=True)
    os.makedirs(BUILD, exist_ok=True)
    parts = []
    for l, t in LINES:
        wps, pause, gap = PACE[l]
        x = _take(os.path.join(TAKES, f"{TAKE_VER.get(l, 'v1')}_{l}.wav"), t, LINE_DIRECTION[l], pause, tail=0.12 if l == "end" else 0.06)
        n = len(t.split())
        tempo = min(MAX_TEMPO_LINE.get(l, MAX_TEMPO), max(1.0, (len(x) / sr) / (n / wps)))
        raw, sped = os.path.join(BUILD, f"vl_{l}.wav"), os.path.join(BUILD, f"vl_{l}_sped.wav")
        tts.write_wav(raw, x.astype(np.float32))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", f"atempo={tempo}", "-ar", str(sr), sped],
                       check=True)
        x = tts.read_wav(sped)
        # same speech level for every take (the designed loud/quiet moves are applied in the mix, after the
        # voice compressor); inside a take the natural dynamics (the whisper, the scream) stay
        hop = int(0.02 * sr)
        r = np.sqrt((x[: len(x) // hop * hop].reshape(-1, hop) ** 2).mean(1))
        x = x / (np.percentile(r, 90) + 1e-9) * 0.12
        print(f"  {l:8s} {len(x) / sr:5.2f}s tempo {tempo:.3f}")
        parts += [x, np.zeros(int(gap * sr), np.float32)]
    a = np.concatenate([np.zeros(int(LEAD_IN * sr), np.float32)] + parts + [np.zeros(int(TAIL * sr), np.float32)])
    a = a / (np.abs(a).max() + 1e-9) * 0.7
    _align(a, sr)


def _align(a, sr):
    tts.write_wav(os.path.join(BUILD, "voice.wav"), a)
    total = len(a) / sr
    # word timing: Whisper on the final track, aligned to the script words
    ww = _whisper(a)
    hyp = []
    for w, s, e in ww:
        for part in _norm(w).split():
            hyp.append((part, s, e))
    disp = [(l, w) for l, t in LINES for w in t.replace("...", " ").split()]
    ref = []
    for k, (_, w) in enumerate(disp):
        for part in _norm(w).split() or [""]:
            ref.append((part, k))
    sm = difflib.SequenceMatcher(a=[r[0] for r in ref], b=[h[0] for h in hyp], autojunk=False)
    t_of = {}
    for blk in sm.get_matching_blocks():
        for q in range(blk.size):
            k = ref[blk.a + q][1]
            t_of.setdefault(k, (hyp[blk.b + q][1], hyp[blk.b + q][2]))
    known = sorted(t_of)
    for k in range(len(disp)):  # interpolate unmatched words
        if k not in t_of:
            lo = max([j for j in known if j < k], default=None)
            hi = min([j for j in known if j > k], default=None)
            if lo is None:
                t_of[k] = (t_of[hi][0], t_of[hi][0])
            elif hi is None:
                t_of[k] = (t_of[lo][1], t_of[lo][1])
            else:
                f = (k - lo) / (hi - lo)
                x = t_of[lo][1] + f * (t_of[hi][0] - t_of[lo][1])
                t_of[k] = (x, x)
    # whisper smears words over the inserted silences: the paused words start at the first sound after their
    # silence (known exactly), and no word starts in silence
    hop = int(0.01 * sr)
    db = np.array([np.sqrt(np.mean(a[i * hop:(i + 1) * hop] ** 2)) for i in range(len(a) // hop)])
    loud = 20 * np.log10(db + 1e-9) > 20 * np.log10(db.max()) - 45
    k0 = 0
    for l, t in LINES:
        ws = t.replace("...", " ").split()
        for q, w in enumerate(ws):
            k = k0 + q
            if (l, _norm(w)) in ANCHORS and k in t_of:
                i = int(ANCHORS[(l, _norm(w))] * 100)
                while i < len(loud) - 1 and not loud[i]:
                    i += 1
                print(f"  anchor {w!r}: {t_of[k][0]:.2f} -> {i / 100:.2f}")
                t_of[k] = (i / 100, max(t_of[k][1], i / 100))
            elif k in t_of:
                s0, e0 = t_of[k]
                i = int(s0 * 100)
                while i < min(int(e0 * 100), len(loud) - 1) and not loud[i]:
                    i += 1
                if i / 100 - s0 > 0.015:
                    t_of[k] = (i / 100, max(e0, i / 100))
        k0 += len(ws)
    timing, k = {}, 0
    for l, t in LINES:
        n = len(t.replace("...", " ").split())
        ws = [(disp[k + i][1], round(t_of[k + i][0], 3)) for i in range(n)]
        timing[l] = {"start": ws[0][1], "end": round(t_of[k + n - 1][1], 3), "words": ws}
        k += n
    json.dump({"duration": round(total, 3), "lines": timing}, open(os.path.join(BUILD, "timing.json"), "w"), indent=1)
    print(f"voice track {total:.2f}s, {len(known)}/{len(disp)} words matched")
    for l, v in timing.items():
        print(f"  {l:8s} {v['start']:6.2f}-{v['end']:6.2f}  " + " ".join(f"{w}@{s:.2f}" for w, s in v["words"]))



FULL_TAKE = os.path.join(TAKES, os.environ.get("TP_TAKE", "full_algenib_v1.wav"))  # v2: louder panic on "NO idea"
FULL_TEMPO_MAX = 1.12  # 1.24 felt too fast here (user, favorite child)
FULL_WPS = 3.5


def build_full():
    """ONE take of the whole script (the monkey video's narration), pauses tightened, one tempo."""
    from episodes.punch_tribute import voice as PV
    from episodes.tupac_story.script import DIRECTION
    sr = tts.SR
    if not os.path.exists(FULL_TAKE):
        os.makedirs(TAKES, exist_ok=True)
        tts.synth(DIRECTION + " " + " ".join(t for _, t in LINES), FULL_TAKE, MODEL, VOICE)
    a = PV._take(FULL_TAKE, " ".join(t for _, t in LINES), DIRECTION, ["tupac", "got"], last="will")
    # the model may read the direction aloud first, and it quotes "Tupac got shot five times": start at the LAST one
    ww = _whisper(a)
    hyp = [_norm(x[0]) for x in ww]
    k = max(i for i in range(len(hyp) - 2) if hyp[i:i + 3] == ["tupac", "got", "shot"])
    a = a[max(0, int((ww[k][1] - 0.04) * sr)):]
    a = _tighten(a, sr, 0.28)  # room to breathe between the phrases
    os.makedirs(BUILD, exist_ok=True)
    raw, sped = os.path.join(BUILD, "voice_tight.wav"), os.path.join(BUILD, "voice_sped.wav")
    tts.write_wav(raw, a.astype(np.float32))
    n_words = sum(len(t.split()) for _, t in LINES)
    tempo = min(FULL_TEMPO_MAX, max(1.0, (len(a) / sr) / (n_words / FULL_WPS)))
    print(f"tightened {len(a) / sr:.2f}s -> tempo {tempo:.3f}")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", f"atempo={tempo}", "-ar", str(sr), sped], check=True)
    a = tts.read_wav(sped)
    a = _comic_pauses(a, sr)
    for key in ANCHORS:
        ANCHORS[key] += LEAD_IN
    a = np.concatenate([np.zeros(int(LEAD_IN * sr), np.float32), a, np.zeros(int(TAIL * sr), np.float32)])
    a = a / (np.abs(a).max() + 1e-9) * 0.7
    _align(a, sr)


# "Your sibling? Just... Josh." in its own take: totally flat, low and bored (in the full take "Josh" came out
# higher than "My Baby": 215 vs 138 Hz). No quote of the line in the direction (the model reads quotes aloud).
JOSH_TAKE = os.path.join(TAKES, "josh_v1.wav")
JOSH_DIRECTION = ("Same young YouTuber voice, full voice, never whispering. Say the next words completely flat, low, "
                  "slow and bored, a dry deadpan monotone with zero excitement, dropping the pitch at the end, with a "
                  "long pause before the last word:")


def _splice_josh(a, sr, tempo):
    from episodes.punch_tribute import voice as PV
    text = dict(LINES)["josh"]
    j = PV._take(JOSH_TAKE, text, JOSH_DIRECTION, ["your", "sibling"], last="josh")
    raw, sped = os.path.join(BUILD, "josh_tight.wav"), os.path.join(BUILD, "josh_sped.wav")
    tts.write_wav(raw, j.astype(np.float32))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", f"atempo={tempo}", "-ar", str(sr), sped],
                   check=True)
    j = _drop_breaths(tts.read_wav(sped), sr)
    ww, m, ref, owner = _match(a)
    idx = [i for i in range(len(ref)) if owner[i] == "josh" and i in m]
    k0, k1 = m[idx[0]], m[idx[-1]]
    s0, s1 = int((ww[k0][1] - 0.03) * sr), int((ww[k1][2] + 0.06) * sr)
    old = a[s0:s1]
    j = j * (np.sqrt(np.mean(old ** 2)) / (np.sqrt(np.mean(j ** 2)) + 1e-9))
    print(f"  josh line spliced: {len(old) / sr:.2f}s -> {len(j) / sr:.2f}s")
    return np.concatenate([a[:s0], j.astype(np.float32), a[s1:]])


def _drop_breaths(a, sr, below=12.0):
    """Mute quiet islands (breaths, clicks) that sit alone between words: a run of sound walled in by
    silence whose loudest 20 ms is far below the speech peaks."""
    hop = int(0.02 * sr)
    n = len(a) // hop
    db = np.array([20 * np.log10(np.sqrt(np.mean(a[i * hop:(i + 1) * hop] ** 2)) + 1e-9) for i in range(n)])
    peak, on = db.max(), db > db.max() - 40
    i = 0
    while i < n:
        if not on[i]:
            i += 1
            continue
        k = i
        while k < n and on[k]:
            k += 1
        if db[i:k].max() < peak - below and i > 1 and k < n - 1:
            a[i * hop:k * hop] = 0
            print(f"  breath muted {i * 0.02:.2f}-{k * 0.02:.2f}s ({db[i:k].max() - peak:.0f} dB)")
        i = k
    return a


def _match(a):
    ww = _whisper(a)
    hyp = [_norm(x[0]) for x in ww]
    ref, owner = [], []
    for l, t in LINES:
        for w in t.split():
            ref.append(_norm(w))
            owner.append(l)
    m = {}
    for blk in difflib.SequenceMatcher(None, ref, hyp, autojunk=False).get_matching_blocks():
        for jj in range(blk.size):
            m[blk.a + jj] = blk.b + jj
    return ww, m, ref, owner


# the deadpan beats need their pause (the comedy is in the timing): silence (s) wanted before these words
# (line, word, n-th occurrence of the word in that line)
COMIC_PAUSES = []


def _comic_pauses(a, sr):
    ww = _whisper(a)
    hyp = [_norm(x[0]) for x in ww]
    ref, owner = [], []
    for l, t in LINES:
        for w in t.split():
            ref.append(_norm(w))
            owner.append(l)
    m = {}
    for blk in difflib.SequenceMatcher(None, ref, hyp, autojunk=False).get_matching_blocks():
        for j in range(blk.size):
            m[blk.a + j] = blk.b + j
    cuts = []
    for l, w, want in COMIC_PAUSES:
        idx = next((i for i in range(len(ref)) if owner[i] == l and ref[i] == w and i in m), None)
        if idx is None or m[idx] == 0:
            print(f"  pause: {l}/{w} not found")
            continue
        k = m[idx]
        gap = ww[k][1] - ww[k - 1][2]
        if gap < want:
            # whisper's word ends are early (it cut "Jus|t"): put the silence in the quietest 20 ms between them
            lo, hi = int((ww[k - 1][2] - 0.05) * sr), int(max(ww[k][1] + 0.08, ww[k][2] - 0.15) * sr)
            hop = int(0.02 * sr)
            en = [np.mean(a[i:i + hop] ** 2) for i in range(lo, max(lo + hop, hi - hop), hop // 2)]
            at = (lo + int(np.argmin(en)) * (hop // 2) + hop // 2) / sr
            cuts.append((int(at * sr), int((want - max(gap, 0)) * sr), (l, w)))
            print(f"  pause before {w!r}: {gap:.2f} -> {want:.2f}s")
    out, prev, shift = [], 0, 0
    ANCHORS.clear()
    for at, n, key in sorted(cuts):
        out += [a[prev:at], np.zeros(n, np.float32)]
        prev, shift = at, shift + n
        ANCHORS[key] = (at + shift) / sr  # the paused word starts at the first sound after this point
    out.append(a[prev:])
    return np.concatenate(out)


ANCHORS = {}  # (line, word) -> time (s, before the lead-in) where its inserted silence ends


def fake():
    """Preview timing (no audio): words at each line's target pace, so the shots can be laid out before the
    real takes exist. Replaced by build() as soon as the voice is recorded."""
    os.makedirs(BUILD, exist_ok=True)
    t, timing = LEAD_IN, {}
    for l, txt in LINES:
        wps, pause, gap = PACE[l]
        ws = []
        for w in txt.split():
            ws.append((w, round(t, 3)))
            t += 1 / wps + (0.12 if w[-1] in ",.?!" else 0)
        timing[l] = {"start": ws[0][1], "end": round(t, 3), "words": ws}
        t += gap
    sr = tts.SR
    tts.write_wav(os.path.join(BUILD, "voice.wav"), np.zeros(int((t + TAIL) * sr), np.float32))
    json.dump({"duration": round(t + TAIL, 3), "lines": timing, "fake": True},
              open(os.path.join(BUILD, "timing.json"), "w"), indent=1)
    print(f"FAKE timing {t:.2f}s")


if __name__ == "__main__":
    import sys
    {"fake": fake}.get((sys.argv[1:] or ["full"])[0], build_full)()
