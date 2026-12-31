"""Gemini TTS client with on-disk caching (cache files are committed to the repo,
so re-rendering an episode never spends API quota)."""
import base64
import hashlib
import json
import os
import time
import urllib.error
import urllib.request

import numpy as np

API = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
SR = 24000


def _post(model, body, timeout=600):
    req = urllib.request.Request(
        API.format(model=model),
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json",
                 # proxy injects the real key
                 "x-goog-api-key": os.environ.get("GEMINI_API_KEY", "dummy")})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def _pcm_from_response(d):
    for p in d["candidates"][0]["content"]["parts"]:
        if "inlineData" in p:
            raw = base64.b64decode(p["inlineData"]["data"])
            return np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
    raise RuntimeError("no audio in response: %s" % json.dumps(d)[:500])


def synth(text, cache_path, model, voice=None, speakers=None, retries=4):
    """Return float32 mono @24k. `speakers` = {name: voice} for multi-speaker."""
    if os.path.exists(cache_path):
        return read_wav(cache_path)
    if speakers:
        speech = {"multiSpeakerVoiceConfig": {"speakerVoiceConfigs": [
            {"speaker": n, "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": v}}}
            for n, v in speakers.items()]}}
    else:
        speech = {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}
    body = {"contents": [{"parts": [{"text": text}]}],
            "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": speech}}
    last = None
    for i in range(retries):
        try:
            audio = _pcm_from_response(_post(model, body))
            write_wav(cache_path, audio)
            return audio
        except urllib.error.HTTPError as e:
            msg = e.read().decode()[:600]
            last = f"{e.code}: {msg}"
            if e.code == 429 and "per day" in msg and "per minute" not in msg:
                raise RuntimeError("daily quota exhausted: " + msg)
            if 400 <= e.code < 500 and e.code != 429:
                raise RuntimeError(f"request rejected ({e.code}): " + msg)
            time.sleep(35 * (i + 1))
        except Exception as e:  # network hiccup / bad payload
            last = repr(e)
            time.sleep(10 * (i + 1))
    raise RuntimeError(f"TTS failed after {retries} tries: {last}")


def write_wav(path, audio, sr=SR):
    import wave
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    pcm = (np.clip(audio, -1, 1) * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def read_wav(path):
    import wave
    with wave.open(path, "rb") as w:
        n = w.getnframes()
        ch = w.getnchannels()
        data = np.frombuffer(w.readframes(n), dtype="<i2").astype(np.float32) / 32768.0
    if ch > 1:
        data = data.reshape(-1, ch).mean(axis=1)
    return data


def text_hash(*parts):
    return hashlib.sha1("\n".join(parts).encode()).hexdigest()[:10]


def dehiss(a, sr, flat_max=0.6, floor_db=-50.0):
    """Cut the hiss burst Gemini TTS leaves at the edges of a take (owner, 31 Dec 2026: it sounded like TV static
    after every line). Walk in from each end past frames that are silent or noise-like (spectral flatness above
    `flat_max` in 500 Hz-12 kHz), then fade the new edges. Voiced sound has a low flatness, so words are kept."""
    import numpy as _np
    hop = int(0.01 * sr)
    n = len(a) // hop
    if n < 4:
        return a
    fr = _np.fft.rfftfreq(hop * 2, 1 / sr)
    band = (fr > 500) & (fr < min(12000, sr / 2 - 100))

    def noisy(i):
        s = a[max(0, i * hop - hop // 2): i * hop + hop + hop // 2]
        if len(s) < hop * 2:
            s = _np.pad(s, (0, hop * 2 - len(s)))
        s = s[: hop * 2]
        lvl = 20 * _np.log10(_np.sqrt((s ** 2).mean()) + 1e-9)
        if lvl < floor_db:
            return True
        S = _np.abs(_np.fft.rfft(s * _np.hanning(len(s))))[band] + 1e-12
        return _np.exp(_np.log(S).mean()) / S.mean() > flat_max

    i0, i1 = 0, n - 1
    while i0 < i1 and noisy(i0):
        i0 += 1
    while i1 > i0 and noisy(i1):
        i1 -= 1
    x = a[i0 * hop: (i1 + 1) * hop].copy()
    f = min(len(x) // 4, int(0.012 * sr))
    if f > 1:
        x[:f] *= _np.linspace(0, 1, f)
        x[-f:] *= _np.linspace(1, 0, f)
    return x
