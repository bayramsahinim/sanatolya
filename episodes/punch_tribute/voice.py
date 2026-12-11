"""Punch tribute narration: one Gemini TTS take (voice Fenrir, gentle direction) of the whole script, pauses kept
longer and only a light speed-up (a calm, sad piece, not the ~4 words/s comedy pace), word-timed.

usage: python -m episodes.punch_tribute.voice
Writes build/punch_tribute/voice.wav and timing.json (line + word times from Whisper).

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
from episodes.punch_tribute.script import DIRECTION, LINES

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TAKE = os.path.join(ROOT, "assets", "audio", "tts_punch", "full_fenrir_v3.wav")  # gemini-3.8-flash-tts, Fenrir (v1 too sad, v2 too slow; v3 our style)
MODEL, VOICE = "gemini-3.8-flash-tts", "Fenrir"   # v1/v2 takes: gemini-3.8-flash-lite-tts (daily quota ran out)
BUILD = os.path.join(ROOT, "build", "punch_tribute")
LEAD_IN = 0.08
MAX_PAUSE = 0.2
TARGET_WPS = 4.0   # our Shorts pace (creeper runs at 4.0)
MAX_TEMPO = 1.15
TAIL = 0.05
OUTRO_TEXT = "Rest easy, Punch."
OUTRO_DIRECTION = ("Say this slowly and warmly, like a gentle goodbye at the end of a story, with a short natural "
                   "pause after 'Rest easy,':")
OUTRO_GAP = 0.5
END_BREATH = 0.3    # a short breath before "But on December 11th" (0.8 s felt like a stall)
END_TEMPO = 0.9     # the ending runs a little slower than the story
NUM = {"2025": "2025", "11th": "11th", "eleventh": "11th"}


def _whisper(a):
    from faster_whisper import WhisperModel
    from scipy.signal import resample_poly
    m = WhisperModel("small.en", device="cpu", compute_type="int8")
    segs, _ = m.transcribe(resample_poly(a, 2, 3).astype(np.float32), word_timestamps=True)
    return [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]


def _norm(w):
    w = re.sub(r"[^a-z0-9]", "", w.lower())
    return NUM.get(w, w)


def _tighten(a, sr):
    hop = int(0.01 * sr)
    n = len(a) // hop
    db = 20 * np.log10(np.sqrt((a[: n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-9)
    silent = db < np.percentile(db, 95) - 30  # breaths count as pause too
    out, i, keep = [], 0, int(MAX_PAUSE / 0.01)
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


def _take(path, text, direction, first2, last=None):
    """Read (or synthesize) a take, cut the spoken direction before `first2`, optionally end after `last`."""
    if not os.path.exists(path):
        tts.synth(direction + " " + text, path, MODEL, VOICE)
    a = tts.read_wav(path)
    sr = tts.SR
    words = _whisper(a)
    first = next(k for k in range(len(words) - 2) if [_norm(x[0]) for x in words[k:k + 2]] == first2)
    end = len(a)
    if last:  # the main take's final "and" is replaced by the CTA take
        k = max(i for i, x in enumerate(words) if _norm(x[0]) == last)
        end = min(len(a), int((words[k][2] + 0.06) * sr))
        # Gemini takes end in a full-scale noise burst that can start inside Whisper's last word: cut before it
        w10 = int(0.01 * sr)
        for i in range(int(words[k][1] * sr), end - w10, w10):
            if np.abs(a[i:i + w10]).max() > 0.9:
                end = max(int(words[k][1] * sr) + w10, i - w10)
                break
    a = a[int(max(0, words[first][1] - 0.05) * sr):end].copy()
    fo = int(0.03 * sr)
    a[-fo:] *= np.linspace(1, 0, fo)  # no click at the cut
    return _tighten(a, sr)


def _f0(x):
    import librosa
    f, _, _ = librosa.pyin(x.astype(np.float32), fmin=70, fmax=400, sr=tts.SR, frame_length=2048)
    f = f[~np.isnan(f)]
    return float(np.median(f)) if len(f) else 0.0


def _best_outro(main):
    sr = tts.SR
    ref = _f0(main[-int(6 * sr):])
    best = None
    for v in range(1, 4):
        path = os.path.join(os.path.dirname(TAKE), f"outro_slow_flash_v{v}.wav")
        o = _take(path, OUTRO_TEXT, OUTRO_DIRECTION, ["rest", "easy"], last="punch")
        d, f = len(o) / sr, _f0(o)
        score = abs(f - ref) / ref + 2 * max(0.0, 1.2 - d) + max(0.0, d - 2.0)  # pitch match; 1.2-2.0 s, not rushed
        print(f"  outro v{v}: {d:.2f}s F0 {f:.0f} Hz (main end {ref:.0f}) score {score:.3f}")
        if best is None or score < best[0]:
            best = (score, o, v)
    print(f"  -> outro v{best[2]}")
    return best[1]


def build():
    sr = tts.SR
    os.makedirs(os.path.dirname(TAKE), exist_ok=True)
    # one take; the spoken direction is cut before "The Creeper", and the take ends right after the last
    # "and" (Gemini takes end in a full-scale noise burst). No pitch processing (it sounded robotic).
    # the main take rushed "Rest easy, Punch." into 0.7 s and ran into Gemini's end-of-take noise burst, so it
    # ends after "beside him." and the goodbye is a separate, slow take (best of 3: long enough, pitch closest)
    main = _take(TAKE, " ".join(t for l, t in LINES if l != "outro"), DIRECTION, ["this", "tiny"], last="him")
    outro = _best_outro(main)
    a = np.concatenate([main, np.zeros(int(OUTRO_GAP * sr), np.float32), outro])
    os.makedirs(BUILD, exist_ok=True)
    raw, sped = os.path.join(BUILD, "voice_tight.wav"), os.path.join(BUILD, "voice_sped.wav")
    tts.write_wav(raw, a.astype(np.float32))
    n_words = sum(len(t.split()) for _, t in LINES)
    tempo = min(MAX_TEMPO, max(1.0, (len(a) / sr) / (n_words / TARGET_WPS)))
    print(f"tightened {len(a) / sr:.2f}s -> tempo {tempo:.3f}")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", f"atempo={tempo}", "-ar", str(sr), sped], check=True)
    a = tts.read_wav(sped)
    a = np.concatenate([np.zeros(int(LEAD_IN * sr), np.float32), a, np.zeros(int(TAIL * sr), np.float32)])
    a = a / (np.abs(a).max() + 1e-9) * 0.7
    timing = _align(a, sr)
    # our-style pace up to "bigger home", then a breath of silence (the music stops there) and a calmer,
    # slightly slower ending (atempo keeps the pitch)
    # cut in the quietest 20 ms between "home." and "But" (Whisper put "But" late once and the cut split the word)
    t_but = timing["end"]["start"]
    lo, hi, win = int((t_but - 0.45) * sr), int((t_but + 0.05) * sr), int(0.02 * sr)
    en = [np.sqrt(np.mean(a[k:k + win] ** 2)) for k in range(lo, hi - win, win // 2)]
    cut = lo + int(np.argmin(en)) * (win // 2) + win // 2
    tail_raw, tail_slow = os.path.join(BUILD, "voice_tail.wav"), os.path.join(BUILD, "voice_tail_slow.wav")
    tts.write_wav(tail_raw, a[cut:])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tail_raw, "-af", f"atempo={END_TEMPO}", "-ar", str(sr),
                    tail_slow], check=True)
    a = np.concatenate([a[:cut], np.zeros(int(END_BREATH * sr), np.float32), tts.read_wav(tail_slow)])
    timing = _align(a, sr)
    # Whisper glues "But" to the silence before it: take its onset from the audio (first 10 ms above -40 dB)
    k = int(cut + END_BREATH * sr)
    hop = int(0.01 * sr)
    while k < len(a) - hop and 20 * np.log10(np.sqrt(np.mean(a[k:k + hop] ** 2)) + 1e-9) < -40:
        k += hop
    t_on = round(k / sr, 3)
    timing["end"]["start"] = t_on
    timing["end"]["words"][0] = ["But", t_on]
    timing["help"]["end"] = min(timing["help"]["end"], round(cut / sr, 3))
    tm = json.load(open(os.path.join(BUILD, "timing.json")))
    tm["lines"] = timing
    json.dump(tm, open(os.path.join(BUILD, "timing.json"), "w"), indent=1)
    print(f"  'But' onset {t_on:.2f}s, 'home.' ends {cut / sr:.2f}s")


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
    return timing


if __name__ == "__main__":
    build()
