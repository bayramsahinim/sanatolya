"""Shared audio mix for Kimse Bilmeyecek episodes 2+ (ep. 1 keeps its own mix.py, already published).

An episode calls build(R, score_fn, effects_fn, out) with its render module R (BUILD, DUR, TL, SHOTS, S, E):
  score_fn(n, cue) lays music cues with cue(name, src, t0, t1, db, fi, fo, hard_end) onto the timeline;
  effects_fn(n, fx) lays sound effects with fx.bed(...) / fx.hit(...) (levels relative to the voice).
Voice + music (ducked under speech) + effects -> -14 LUFS, true peak <= -1 dBTP, 48 kHz stereo; final() muxes.

Music: Kevin MacLeod (incompetech.com), CC BY 4.0 (credit in the caption). Effects: BigSoundBank, CC0.
"""
import os
import subprocess

import numpy as np
import soundfile as sf
from scipy import signal

from cinecode import audio as au
from cinecode import tts

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SR = au.SR
TARGET = -14.0
MUSIC_DIR = os.path.join(ROOT, "assets", "audio", "music_kimse")
SFX_DIR = os.path.join(ROOT, "assets", "audio", "sfx_kimse")
ROOM = {"ZEHRA_IC": "aecho=0.85:0.6:40|75:0.16|0.09",          # inner voice: close, a little room
        "NAZLI": "highpass=f=160,lowpass=f=6000,aecho=0.8:0.7:70|140|210:0.28|0.18|0.1"}   # a memory


def rms_db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)


def lufs(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return float(r[r.rindex("I:"):].split()[1]), float(r[r.rindex("Peak:"):].split()[1])


def _decode(path, start=0.0, dur=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", f"{start:.3f}"] if start else []) + \
          (["-t", f"{dur:.3f}"] if dur else []) + ["-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).astype(float)


def track(name, start, dur):
    x = _decode(os.path.join(MUSIC_DIR, f"{name}.mp3"), start, dur)
    return np.pad(x, (0, max(0, int(dur * SR) - len(x))))[: int(dur * SR)]


def rec(i, start=0.0, dur=None, hp=None, lp=None):
    """A real recording, mono at SR, cut to [start, start+dur]."""
    x = _decode(os.path.join(SFX_DIR, f"{i}.mp3"))
    x = x[int(start * SR): int((start + dur) * SR) if dur else None]
    if hp:
        x = au.hp(x, hp)
    if lp:
        x = au.lp(x, lp)
    return x


def fades(x, fi=0.01, fo=0.05):
    t = np.arange(len(x)) / SR
    return x * np.minimum(np.clip(t / max(fi, 1e-3), 0, 1), np.clip((len(x) / SR - t) / max(fo, 1e-3), 0, 1))


def calm_start(i, d, hop=1.0):
    """Start of the steadiest d-second stretch of a long ambience (no gust, thunder or passing boat)."""
    x = rec(i)
    h = int(hop * SR)
    e = np.array([20 * np.log10(np.sqrt(np.mean(x[k:k + h] ** 2)) + 1e-9) for k in range(0, len(x) - h, h)])
    w = int(np.ceil(d / hop))
    k = min(range(1, len(e) - w), key=lambda k: e[k:k + w].max() - e[k:k + w].min())
    return k * hop


def onsets(i, win=0.28):
    """The separate little hits in a recording of handled cutlery/plates/glasses, as short clips."""
    x = rec(i)
    h = int(0.01 * SR)
    e = np.array([np.abs(x[k:k + h]).max() for k in range(0, len(x) - h, h)])
    thr = np.percentile(e, 97) * 0.35
    out, last = [], -1e9
    for k in np.where(e > thr)[0]:
        if k - last > win * 100:
            c = x[max(0, k * h - int(0.005 * SR)): k * h + int(win * SR)]
            if len(c) > win * SR * 0.9:
                out.append(c)
            last = k
    return out


class FX:
    """Effects bus. Beds are set by RMS against the voice, one-shots by peak against the voice peaks."""

    def __init__(self, n, vdb, vpk):
        self.x, self.vdb, self.vpk = np.zeros(n), vdb, vpk

    def bed(self, x, t, db, fi=0.4, fo=0.6):
        x = fades(x, fi, fo)
        act = np.abs(x) > 1e-4
        au.add(self.x, x * 10 ** ((self.vdb + db - rms_db(x[act])) / 20), t)

    def hit(self, x, t, db, fo=0.08):
        x = fades(x, 0.004, fo)
        au.add(self.x, x * 10 ** ((self.vpk + db - 20 * np.log10(np.abs(x).max() + 1e-9)) / 20), t)

    def ambience(self, i, t0, t1, db, hp=None, lp=None, fi=0.5, fo=0.6):
        d = t1 - t0
        self.bed(rec(i, calm_start(i, d), d, hp=hp, lp=lp), t0, db, fi=fi, fo=fo)


def voice(R, n, room=None):
    """room: {line id: ffmpeg filter} for a place's acoustics on top of ROOM (e.g. the night corridor)."""
    v = np.zeros(n)
    room = room or {}
    for e in R.TL["lines"]:
        path = os.path.join(R.BUILD, "lines", f"{e['id']}.wav")
        af = room.get(e["id"]) or ROOM.get(e["speaker"])
        if af:
            fx_path = os.path.join(R.BUILD, "lines", f"{e['id']}_room.wav")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-af", af + ",apad=pad_dur=0.4",
                            fx_path], check=True)
            path = fx_path
        x = tts.read_wav(path)
        x = signal.resample_poly(x, SR // 24000, 1) if SR != 24000 else x
        au.add(v, x, e["start"])
    a, b = os.path.join(R.BUILD, "voice_raw.wav"), os.path.join(R.BUILD, "voice_polished.wav")
    sf.write(a, v.astype(np.float32), SR)
    chain = ("highpass=f=75,equalizer=f=250:t=q:w=1.0:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=2.5,"
             "acompressor=threshold=-24dB:ratio=2.5:attack=6:release=120:makeup=2")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a, "-af", chain, "-ar", str(SR), b], check=True)
    y = sf.read(b)[0]
    return np.pad(y, (0, max(0, n - len(y))))[:n]


def build(R, score_fn, effects_fn, dips=(), room=None):
    """dips: times where the music ducks hard for a moment (e.g. under a slammed phone)."""
    n = int(R.DUR * SR)
    v = voice(R, n, room)
    act = np.abs(v) > 0.02
    vdb = rms_db(v[act])
    m = np.zeros(n)

    def cue(name, src, t0, t1, db=0.0, fi=0.8, fo=1.2, hard_end=False):
        d = t1 - t0 + (0.0 if hard_end else fo)
        y = track(name, src, d)
        on = np.abs(y) > 1e-3
        y = y / (np.sqrt(np.mean(y[on] ** 2)) + 1e-9) * 0.1 * 10 ** (db / 20)
        t = np.arange(len(y)) / SR
        env = np.minimum(np.clip(t / max(fi, 1e-3), 0, 1),
                         np.clip((len(y) / SR - t) / (0.03 if hard_end else fo), 0, 1))
        au.add(m, y * env, t0)

    score_fn(n, cue)
    m *= 10 ** ((vdb - 9.0 - rms_db(m[m != 0])) / 20)
    env = au.envelope_follow(v, 0.03, 0.4)
    env = np.pad(env, (0, max(0, n - len(env))))[:n]
    duck = 1 - 0.4 * np.clip(env / (np.percentile(env[act[:len(env)]], 60) + 1e-9), 0, 1)
    t = np.arange(n) / SR
    for tg in dips:
        duck *= 1 - 0.55 * np.clip(np.minimum((t - tg) / 0.05 + 1, (tg + 0.9 - t) / 0.4 + 1), 0, 1)
    fade = np.clip((R.DUR - t) / 1.0, 0, 1)
    fx = FX(n, vdb, 20 * np.log10(np.percentile(np.abs(v[act]), 99.9)))
    effects_fn(n, fx)
    mus = m * duck * fade
    mix = v + mus + fx.x * fade
    raw, out = os.path.join(R.BUILD, "mix_raw.wav"), os.path.join(R.BUILD, "mix.wav")
    sf.write(raw, np.stack([mix, mix], 1).astype(np.float32), SR)
    gain = TARGET - lufs(raw)[0]
    for _ in range(3):
        af = (f"volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.84:attack=1:release=60:level=disabled,"
              "aresample=48000")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", af, "-ar", "48000", out], check=True)
        err = TARGET - lufs(out)[0]
        if abs(err) < 0.2:
            break
        gain += err
    i, tp = lufs(out)
    print(out, f"{i:.1f} LUFS, true peak {tp:.1f} dBTP")
    for name, x in (("music", mus), ("voice", v), ("fx", fx.x * fade)):
        sf.write(os.path.join(R.BUILD, f"stem_{name}.wav"), x.astype(np.float32), SR)
    return out


def final(R, out, video="video.mp4", copy=False, abr="192k"):
    """copy: keep the rendered H.264 stream as it is (no second generation), only mux the audio in."""
    os.makedirs(os.path.dirname(out), exist_ok=True)
    vcodec = ["-c:v", "copy"] if copy else ["-c:v", "libx264", "-preset", "slow", "-crf", "26", "-tune", "film",
                                            "-pix_fmt", "yuv420p"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(R.BUILD, video),
                    "-i", os.path.join(R.BUILD, "mix.wav"), "-map", "0:v", "-map", "1:a"] + vcodec +
                   ["-c:a", "aac", "-b:a", abr, "-ar", "48000", "-ac", "2", "-movflags", "+faststart", "-shortest",
                    out], check=True)
    print(out)
