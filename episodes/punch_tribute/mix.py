"""Soundtrack for the Punch tribute: voice + a soft piano/pad bed (our own synthesis) + a few quiet SFX.

No chiptune, drums, booms or joke sounds. The bed is a warm major I-V-vi-IV progression: soft pad chords
and a gentle music-box/piano arpeggio, ducked under the voice, fading out over the last picture.

usage: python -m episodes.punch_tribute.mix audio    # build/punch_tribute/mix.wav + SRT
       python -m episodes.punch_tribute.mix final    # mux -> output/
"""
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf
from scipy import signal

from cinecode import audio as au
from cinecode import tts
from episodes.punch_tribute.script import LINES

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUILD = os.path.join(ROOT, "build", "punch_tribute")
OUT_DIR = os.path.join(ROOT, "output")
NAME = "Just_Needy_Punch_Tribute_Short"
SR = au.SR
HOLD = 1.0          # must match render.HOLD
MUSIC_DB = 16.0     # ending piano bed: RMS below active speech RMS (before ducking)
MUSIC_DB_STORY = 13.0  # the bouncy story bed sits a bit higher, as in our other Shorts
FX_BUS = 0.7
SFX_GAIN = {"pop": 0.55, "whoosh": 0.5, "swish": 0.4, "sparkle": 0.35, "ding": 0.4, "gasp": 0.5, "thud": 0.45,
            "cheer": 0.4, "xp": 0.5, "rip": 0.6, **{f"pop{k}": 0.55 for k in range(1, 8)}}


def _pitch(x, ratio):
    return signal.resample(x, max(16, int(len(x) / ratio)))


from episodes.creeper_pig.mix import sfx_rip, sfx_xp  # noqa: E402  (paper tear, coin chime)

LOCAL = {"rip": sfx_rip, "xp": sfx_xp}
for _k in range(1, 8):
    LOCAL[f"pop{_k}"] = (lambda k: (lambda: _pitch(au.get_sfx("pop"), 2 ** ([0, 2, 4, 5, 7, 9, 11][k - 1] / 12))))(_k)


def get(name):
    if name in LOCAL:
        return LOCAL[name]()
    return au.get_sfx(name)


# ------------------------------------------------------------------ soft music bed
def _piano(m, d, vol):
    t = au.t_arr(d)
    f = au.midi_f(m)
    x = sum(a * np.sin(2 * np.pi * f * h * t) * np.exp(-t * (2.2 + 1.6 * h)) for h, a in
            ((1, 1.0), (2, 0.35), (3, 0.12), (4, 0.05)))
    a = int(0.006 * SR)
    x[:a] *= np.linspace(0, 1, a)
    r = int(0.08 * SR)
    x[-r:] *= np.linspace(1, 0, r)
    return x * vol


def _pad(ms, d, vol):
    t = au.t_arr(d)
    x = np.zeros(len(t))
    for m in ms:
        f = au.midi_f(m)
        for det in (-0.12, 0.12):  # two slightly detuned sines per note = soft chorus
            x += np.sin(2 * np.pi * f * (1 + det / 100) * t) + 0.25 * np.sin(2 * np.pi * 2 * f * t)
    env = np.minimum(1, t / 0.9) * np.minimum(1, (d - t) / 0.9)
    return x * env * vol / len(ms)


def soft_bed(dur, bpm=78, root=60):
    beat = 60 / bpm
    bar = 4 * beat
    prog = [(0, 4, 7), (-5, -1, 2), (-3, 0, 4), (-7, -3, 0)]   # I V vi IV in C: warm and hopeful, not sad (v1 was minor)
    buf = np.zeros(int((dur + 4) * SR))
    nb = int(dur / bar) + 2
    for b in range(nb):
        ch = prog[b % 4]
        t0 = b * bar
        au.add(buf, _pad([root + n for n in ch] + [root - 12 + ch[0]], bar + 0.9, 0.22), t0)
        for k in range(8):  # gentle arpeggio in 8ths, up then down
            idx = [0, 1, 2, 3, 2, 1, 2, 1][k]
            m = root + 12 + (list(ch) + [ch[0] + 12])[idx]
            au.add(buf, _piano(m, beat * 1.6, 0.16 if k % 2 == 0 else 0.11), t0 + k * beat / 2)
        if b % 2 == 1:  # a soft high melody note every other bar
            au.add(buf, _piano(root + 24 + ch[2], bar, 0.08), t0 + beat * 2)
    x = au.lp(buf, 6000)
    # small room: a few quiet echoes
    out = x.copy()
    for dly, g in ((0.11, 0.25), (0.23, 0.16), (0.37, 0.1)):
        out[int(dly * SR):] += x[: len(x) - int(dly * SR)] * g
    return out[: int(dur * SR)]


def _pluck(m, d, vol, bright=1.0):
    """Marimba-ish pluck: sine + a little 4th harmonic, fast decay."""
    t = au.t_arr(d)
    f = au.midi_f(m)
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * 9) + 0.25 * bright * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 30)
    a = int(0.003 * SR)
    x[:a] *= np.linspace(0, 1, a)
    return x * vol


def playful_bed(dur, bpm=118, root=60):
    """Our story bed: bouncy plucked arpeggios, a round bass, soft kick + shaker (no chiptune here)."""
    beat = 60 / bpm
    bar = 4 * beat
    prog = [(0, 4, 7), (-5, -1, 2), (-3, 0, 4), (-7, -3, 0)]   # I V vi IV
    buf = np.zeros(int((dur + 2) * SR))
    rng = np.random.default_rng(5)
    for b in range(int(dur / bar) + 2):
        ch = prog[b % 4]
        t0 = b * bar
        for k in range(8):
            m = root + 12 + (list(ch) + [ch[0] + 12])[[0, 1, 2, 3, 2, 1, 3, 2][k]]
            au.add(buf, _pluck(m, beat * 0.9, 0.16 if k % 2 == 0 else 0.11), t0 + k * beat / 2)
        for k in (0, 1.5, 2, 3):  # bass
            au.add(buf, _pluck(root - 24 + ch[0] + 12 * (k == 1.5), beat * 1.2, 0.38, bright=0.2), t0 + k * beat)
        for k in range(4):
            if k % 2 == 0:
                au.add(buf, au.kick() * 0.35, t0 + k * beat)
            for q in range(2):  # shaker 8ths
                sh = au.hp(au.noise(0.05, int(rng.integers(0, 10 ** 6))), 6000) * np.exp(-np.arange(int(0.05 * SR)) / SR * 70)
                au.add(buf, sh * (0.22 if q else 0.12), t0 + k * beat + q * beat / 2)
        if b % 2 == 1:  # a little melody answer every other bar
            for k, d in enumerate((0, 2, 4)):
                au.add(buf, _pluck(root + 24 + ch[0] + [0, 2, 4][k], beat, 0.07), t0 + beat * (2 + k * 0.5))
    return au.lp(buf, 9000)[: int(dur * SR)]


# ------------------------------------------------------------------ mix
def polish_voice(x):
    a, b = os.path.join(BUILD, "voice_raw48.wav"), os.path.join(BUILD, "voice_polished.wav")
    sf.write(a, x.astype(np.float32), SR)
    chain = ("highpass=f=80,equalizer=f=250:t=q:w=1.0:g=-2,equalizer=f=3000:t=q:w=1.2:g=2.5,"
             "highshelf=f=7500:g=2,acompressor=threshold=-22dB:ratio=3:attack=6:release=120:makeup=3,"
             "alimiter=limit=0.9:attack=3:release=60:level=disabled")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a, "-af", chain, "-ar", str(SR), b], check=True)
    return sf.read(b)[0]


def rms_db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)


def lufs(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return float(r[r.rindex("I:"):].split()[1])


def build_audio():
    timing = json.load(open(os.path.join(BUILD, "timing.json")))
    n = int((timing["duration"] + HOLD) * SR)
    v = signal.resample_poly(tts.read_wav(os.path.join(BUILD, "voice.wav")), 2, 1)
    v = polish_voice(np.pad(v, (0, max(0, n - len(v))))[:n])
    act = np.abs(v) > 0.03
    L = timing["lines"]
    t_cut, t_soft = L["help"]["end"], L["help"]["end"] + 0.1
    # story: bouncy bed fades out after "bigger home." while the piano fades in (a hard cut + silence felt like a stall)
    story = playful_bed(n / SR + 1)[:n]
    story = np.pad(story, (0, n - len(story)))
    story *= 10 ** ((rms_db(v[act]) - MUSIC_DB_STORY - rms_db(story)) / 20)
    k0, k1 = int(t_cut * SR), int((t_cut + 0.6) * SR)
    story[k0:k1] *= np.linspace(1, 0, k1 - k0)
    story[k1:] = 0
    # ending: the soft piano bed comes in under the breath before "But on December 11th"
    soft = soft_bed(n / SR + 1)[:n]
    soft = np.pad(soft, (0, n - len(soft)))
    soft *= 10 ** ((rms_db(v[act]) - MUSIC_DB - rms_db(soft)) / 20)
    s0, s1 = int(t_soft * SR), int((t_soft + 0.8) * SR)
    soft[:s0] = 0
    soft[s0:s1] *= np.linspace(0, 1, s1 - s0)
    fo = int(2.0 * SR)  # fades out under the last picture
    soft[-fo:] *= np.linspace(1, 0, fo) ** 1.5
    music = story + soft
    # hook a bit louder than the body (as in our other Shorts)
    hb = int((L["born"]["start"] - 0.12) * SR)
    g = np.ones(n)
    g[:hb] = 10 ** (3.0 / 20)
    g[hb:hb + int(0.25 * SR)] = np.linspace(10 ** (3.0 / 20), 1, int(0.25 * SR))
    v = v * g
    env = au.envelope_follow(v, 0.03, 0.4)
    duck = 1 - 0.3 * np.clip(env / 0.2, 0, 1)
    fx = np.zeros(n)
    for name, t in json.load(open(os.path.join(BUILD, "sfx.json"))):
        x = get(name)
        x = x / (np.abs(x).max() + 1e-9) * SFX_GAIN.get(name, 0.3)
        au.add(fx, x, max(0.0, t - 0.02))
    mixd = v + music * duck + fx * FX_BUS
    raw = os.path.join(BUILD, "mix_raw.wav")
    out = os.path.join(BUILD, "mix.wav")
    sf.write(raw, mixd.astype(np.float32), SR)
    gain = -14.0 - lufs(raw)
    for _ in range(3):
        af = f"volume={gain:.2f}dB,alimiter=limit=0.7:attack=2:release=60:level=disabled"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", af, "-ar", "48000", out], check=True)
        err = -14.0 - lufs(out)
        if abs(err) < 0.2:
            break
        gain += err
    print(out)
    return out


def srt():
    timing = json.load(open(os.path.join(BUILD, "timing.json")))["lines"]

    def ts(x):
        ms = int(round(max(0, x) * 1000))
        h, ms = divmod(ms, 3600000)
        m, ms = divmod(ms, 60000)
        s, ms = divmod(ms, 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
    os.makedirs(OUT_DIR, exist_ok=True)
    p = os.path.join(OUT_DIR, NAME + ".en.srt")
    with open(p, "w") as f:
        for i, (l, text) in enumerate(LINES, 1):
            f.write(f"{i}\n{ts(timing[l]['start'])} --> {ts(timing[l]['end'] + 0.1)}\n{text}\n\n")
    print(p)


def final():
    out = os.path.join(OUT_DIR, NAME + ".mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(BUILD, "video_silent.mp4"),
                    "-i", os.path.join(BUILD, "mix.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out], check=True)
    print(out)


if __name__ == "__main__":
    if sys.argv[1] == "audio":
        build_audio()
        srt()
    elif sys.argv[1] == "final":
        final()
