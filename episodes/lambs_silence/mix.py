"""Tension score (procedural), heartbeat, voice/music mix, English SRT, final mux.

The score practises what the script says: it cuts to near-silence on "when the music drops away"
and only comes back for the ending.

usage: python -m episodes.lambs_silence.mix audio     # build/lambs_silence/mix.wav + output SRT
       python -m episodes.lambs_silence.mix final     # mux with build/lambs_silence/video_silent.mp4
"""
import os
import re
import subprocess
import sys

import numpy as np
import soundfile as sf
from scipy import signal

from cinecode import tts
from episodes.lambs_silence import footage
from episodes.lambs_silence.render import BUILD, CAPS, DUR, ROOT, S, E, bite_span, word_t
from episodes.lambs_silence.script import BITES

SR = 48000
OUT_DIR = os.path.join(ROOT, "output")
NAME = "Silence_of_the_Lambs_Why_Lecters_Stare_Works_EN"


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def tarr(d):
    return np.arange(int(d * SR)) / SR


def lowpass(x, f, order=2):
    b, a = signal.butter(order, f / (SR / 2))
    return signal.lfilter(b, a, x)


def drone(d):
    """Low D pedal with a slowly beating minor second above: unresolved, uneasy."""
    t = tarr(d)
    x = np.zeros_like(t)
    for m, g in ((38, 1.0), (45, 0.45), (50, 0.35), (51, 0.12)):     # D2, A2, D3, Eb3
        f = hz(m)
        for det in (-0.004, 0.0, 0.005):
            for k in range(1, 6):
                x += g * np.sin(2 * np.pi * f * (1 + det) * k * t + k * 0.7) / k ** 1.4
    x = lowpass(x, 900)
    lfo = 0.75 + 0.25 * np.sin(2 * np.pi * 0.11 * t)
    return x * lfo * 0.03


def glass(d):
    """High, thin, trembling tone (like a finger on a wine glass)."""
    t = tarr(d)
    trem = 0.6 + 0.4 * np.sin(2 * np.pi * 5.2 * t)
    x = np.sin(2 * np.pi * hz(86) * t) + 0.3 * np.sin(2 * np.pi * hz(86) * 2.01 * t)
    return x * trem * 0.006


def thump():
    t = tarr(0.45)
    f = 48 + 40 * np.exp(-t * 35)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 11)
    return x * 0.5


def heartbeat(buf, t0, t1, bpm=58, vol=1.0):
    beat = 60 / bpm
    t = t0
    while t < t1:
        add(buf, thump() * vol, t)
        add(buf, thump() * 0.6 * vol, t + 0.22 * beat)
        t += beat


def hit(d=3.0):
    """Low boom with a soft noise tail, for the big beats."""
    t = tarr(d)
    f = 34 + 50 * np.exp(-t * 9)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.6)
    n = lowpass(np.random.default_rng(2).standard_normal(len(t)), 600) * np.exp(-t * 2.2) * 0.25
    return (x + n) * 0.32


def riser(d=1.2):
    t = tarr(d)
    n = np.random.default_rng(4).standard_normal(len(t))
    b, a = signal.butter(2, [600 / (SR / 2), 4000 / (SR / 2)], btype="band")
    return signal.lfilter(b, a, n) * (t / d) ** 2.5 * 0.05


def add(buf, x, t):
    i = int(t * SR)
    if i < 0:
        x, i = x[-i:], 0
    if i >= len(buf):
        return
    j = min(len(buf), i + len(x))
    buf[i:j] += x[: j - i]


def reverb(x, secs=3.0, mix=0.35):
    n = int(secs * SR)
    ir = np.random.default_rng(1).standard_normal(n) * np.exp(-np.arange(n) / SR * 6.6 / secs)
    ir = lowpass(ir, 4000, 1)
    ir /= np.sqrt((ir ** 2).sum())
    return x * (1 - mix) + signal.fftconvolve(x, ir)[: len(x)] * mix * 1.4


def ramp(n, t0, t1, v0, v1):
    """Gain curve: v0 before t0, v1 after t1, linear between."""
    tt = np.arange(n) / SR
    return np.interp(tt, [t0, t1], [v0, v1])


def score(total):
    n = int(total * SR)
    mus = np.zeros(n)
    mus += drone(total)
    gl = np.zeros(n)
    gl += glass(total)
    # the glass tone creeps in for the stare and the camera section
    gl *= ramp(n, S("stare"), E("stare"), 0.3, 1.0) * ramp(n, S("hop"), S("yet"), 1.0, 0.4) * ramp(n, S("cam"), S("you"), 1.0, 1.6)
    mus += gl
    sfx = np.zeros(n)
    heartbeat(sfx, S("hook2") - 0.1, S("blink") - 0.15, vol=0.9)
    heartbeat(sfx, S("dread") - 0.15, S("end"), vol=1.0)
    add(sfx, hit(), 0.0)
    add(sfx, riser(1.2), word_t("you", "you.") - 1.2)
    add(sfx, hit() * 0.8, word_t("you", "you.") - 0.02)
    add(sfx, hit() * 0.7, word_t("first", "standing") - 0.3)
    add(sfx, hit() * 0.7, S("end2") - 0.05)
    mus = reverb(mus)
    sfx = reverb(sfx, 2.0, 0.25)
    # the music drops away (hard, with a 60 ms release), and returns quietly for the ending
    t_drop = word_t("silence", "drops") + 0.05
    g = ramp(n, t_drop, t_drop + 0.06, 1.0, 0.0) + ramp(n, S("end") - 0.2, S("end") + 1.2, 0.0, 0.9)
    mus *= np.clip(g, 0, 1)
    sfx[int(t_drop * SR):int((S("dread") - 0.2) * SR)] *= 0.0
    # build a little through the middle
    mus *= ramp(n, S("first"), S("you"), 0.85, 1.15)
    fi = int(0.05 * SR)
    mus[:fi] *= np.linspace(0, 1, fi)
    return mus, sfx


def room_tone(n):
    x = np.random.default_rng(9).standard_normal(n)
    return lowpass(x, 1200, 1) * 0.0025


def polish_voice(x):
    a = os.path.join(BUILD, "voice_raw48.wav")
    b = os.path.join(BUILD, "voice_polished.wav")
    sf.write(a, x.astype(np.float32), SR)
    chain = ("highpass=f=70,equalizer=f=180:t=q:w=1.0:g=1.5,equalizer=f=3000:t=q:w=1.2:g=2.0,"
             "highshelf=f=8000:g=1.5,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=140:makeup=2,"
             "alimiter=limit=0.89:attack=3:release=60:level=disabled")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a, "-af", chain, "-ar", str(SR), b], check=True)
    y, _ = sf.read(b)
    return y


def envelope(x, hop=240, att=0.03, rel=0.35):
    m = np.abs(x[: len(x) // hop * hop]).reshape(-1, hop).max(axis=1)
    ah, rh = np.exp(-hop / (att * SR)), np.exp(-hop / (rel * SR))
    out, v = np.zeros_like(m), 0.0
    for i, s in enumerate(m):
        v = ah * v + (1 - ah) * s if s > v else rh * v + (1 - rh) * s
        out[i] = v
    e = np.repeat(out, hop)
    return np.pad(e, (0, len(x) - len(e)))


# film moments keep the trailer's own balance (one gain for all of them, so its silence stays silent);
# Lecter's whispered "Thank you, Clarice" is lifted so it reads on a phone speaker
BITE_GAIN_DB = 4.8   # puts the "fun" dialogue ~2 dB under the narration
BITE_LIFT = {"thanks": [(83.10, 85.45, 9.0)]}


def film_audio(n):
    """The trailer's own sound for each film bite, placed on the timeline and level-set."""
    out = np.zeros(n)
    for name, b in BITES.items():
        a, e = b["src"]
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-t", f"{e - a:.3f}", "-i", footage.SRC, "-vn",
                              "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
        x = np.frombuffer(raw, np.float32).astype(np.float64)
        x *= 10 ** (BITE_GAIN_DB / 20)
        for s0, s1, g in BITE_LIFT.get(name, []):  # lift a quiet line, with 150 ms ramps
            env = np.interp(np.arange(len(x)) / SR + a, [s0 - 0.15, s0, s1, s1 + 0.15], [1, 10 ** (g / 20), 10 ** (g / 20), 1])
            x *= env
        f = int(0.04 * SR)
        x[:f] *= np.linspace(0, 1, f)
        x[-f:] *= np.linspace(1, 0, f)
        add(out, x, bite_span(name)[0])
    return out


def build_audio():
    n = int(DUR * SR)
    voice = signal.resample_poly(tts.read_wav(os.path.join(BUILD, "voice.wav")), 2, 1)
    voice = np.pad(voice, (0, max(0, n - len(voice))))[:n]
    voice = polish_voice(voice)[:n]
    mus, sfx = score(DUR)
    mus = mus / (np.abs(mus).max() + 1e-9) * 0.5
    film = film_audio(n)
    duck = 1 - 0.45 * np.clip(envelope(voice) / 0.25, 0, 1)
    f0, f1 = bite_span("fun")   # the trailer clip brings its own music: our score steps back
    duck *= 1 - 0.8 * np.clip(ramp(n, f0 - 0.3, f0, 0, 1) - ramp(n, f1, f1 + 0.4, 0, 1), 0, 1)
    mixd = voice + film + mus * 0.42 * duck + sfx * 0.55 + room_tone(n)
    raw = os.path.join(BUILD, "mix_raw.wav")
    sf.write(raw, mixd.astype(np.float32), SR)
    out = os.path.join(BUILD, "mix.wav")
    # loudness: measure, apply one static gain to -14 LUFS, catch the peaks with a limiter
    # (single-pass loudnorm undershoots here because of the deliberate near-silent stretch)
    st = subprocess.run(["ffmpeg", "-hide_banner", "-i", raw, "-af", "ebur128", "-f", "null", "-"],
                        capture_output=True, text=True).stderr
    lufs = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", st)[-1])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af",
                    f"volume={-14.0 - lufs:.2f}dB,alimiter=limit=0.82:attack=2:release=80:level=disabled",
                    "-ar", "48000", out], check=True)
    print(out)


def srt():
    def ts(x):
        x = max(0, x)
        h, r = divmod(x, 3600)
        m, s = divmod(r, 60)
        ms = min(999, int(round((s - int(s)) * 1000)))
        return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{ms:03d}"
    os.makedirs(OUT_DIR, exist_ok=True)
    p = os.path.join(OUT_DIR, NAME + ".en.srt")
    cues = CAPS.srt_cues()
    with open(p, "w") as f:
        for i, (a, b, txt) in enumerate(cues, 1):
            f.write(f"{i}\n{ts(a)} --> {ts(b)}\n{txt}\n\n")
    print(p, len(cues), "cues")


def final():
    v = os.path.join(BUILD, "video_silent.mp4")
    a = os.path.join(BUILD, "mix.wav")
    out = os.path.join(OUT_DIR, NAME + ".mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-i", a, "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                    "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", "-shortest", out], check=True)
    print(out)


if __name__ == "__main__":
    if sys.argv[1] == "audio":
        build_audio()
        srt()
    elif sys.argv[1] == "final":
        final()
