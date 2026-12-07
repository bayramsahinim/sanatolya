"""Cold open (about 28 s): "If you were born as Zeus..." -- the whole life in quick cuts, before the hook.

    python -m episodes.zeus.teaser [out.mp4]

Narrated ("If you were born as Zeus..."): every cut lands on a word of the Charon take. Moments are cut out of
the rendered parts (render them first) and punched in with a flash and a small zoom; LVL 1 is stamped on the
baby. The parts' own audio is dropped: the bed is the battle theme under the voice, with a few hits.
"""
import importlib
import math
import pathlib
import subprocess
import sys

import cairo
import numpy as np

from cinecode import hud, audio as A, levelkit as K
from cinecode.core import W, H, clamp, ease_out, back_out

FPS = 30
OUT = pathlib.Path("output/zeus")


def T0(part, shot):
    if shot == "T":
        return 0.0
    m = importlib.import_module(f"episodes.zeus.{part}")
    d = getattr(m, "T0", None) or dict(m.SHOTS)
    return d[shot]


LINES = [("born", "If you were born as Zeus... your own father would try to eat you."),
         ("goat", "A goat would raise you in a cave."),
         ("throw", "You'd make your father throw up your brothers and sisters... "
                   "then lock him in a pit at the bottom of the world."),
         ("wife", "You'd swallow your own wife. And your daughter would climb out of your head."),
         ("tied", "And the family you saved? One night, they'd tie you to your own bed."),
         ("now", "But right now? You're a newborn. You can't throw lightning. You can't even hold up your head."),
         ("hungry", "And your father... is hungry.")]

# (line, word index the cut lands on, part, shot, seconds into the shot, playback rate)
CUTS = [("born", 0, "hook", "E", 0.0, 1.0),           # the king with his thunderbolt
        ("born", 6, "hook", "B", 1.7, 1.0),           # ...your own father swallows his babies
        ("goat", 0, "level2", "T", 10.4, 1.0),        # Amalthea in the cave
        ("throw", 0, "level3", "choke", 1.2, 1.0),    # Kronos poisoned
        ("throw", 7, "level3", "family", 0.3, 1.0),   # brothers and sisters
        ("throw", 11, "level4", "fall", 1.0, 1.0),    # the doors of Tartarus slam
        ("wife", 0, "level7", "swallow", 0.0, 1.0),   # Metis, a drop of water
        ("wife", 5, "level7", "axe", 1.9, 1.0),       # the axe
        ("wife", 9, "level7", "athena", 0.6, 1.0),    # Athena climbs out
        ("tied", 0, "level9", "unrest", 1.0, 1.0),    # the family glares
        ("tied", 7, "level9", "wake", 0.5, 1.0),      # tied to the bed
        ("now", 0, "level1", "run", 0.0, 0.75),       # LVL 1: the baby in the crib
        ("now", 6, "level2", "T", 13.6, 1.0),         # a crying newborn
        ("hungry", 0, "hook", "C", 0.0, 1.0)]         # the hand reaches for you
LVL1 = 11                                             # the cut that gets the LVL 1 stamp
LEAD = 0.3
TAIL = 0.5


def part_file(part):
    return OUT / part / f"{part}.mp4"


TTS = pathlib.Path("assets/audio/tts_zeus")
VOICE = TTS / "teaser_Charon.wav"


def narration():
    import json
    return K.Narration(LINES, lead=LEAD, measured=json.loads(VOICE.with_suffix(".json").read_text()))


def V(k, i=0):
    """Video time of a line's start (i=0) or end (i=1), for the episode's subtitles."""
    return narration().V(k, i)


def clip_frames(part, t, dur, rate=1.0):
    """Decoded BGRA frames of one moment of a rendered part (rate < 1 plays it slower)."""
    n = int(round(dur * FPS))
    m = max(1, int(math.ceil(n * rate)) + 1)
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", str(part_file(part)), "-frames:v",
                        str(m), "-f", "rawvideo", "-pix_fmt", "bgra", "-"], capture_output=True, check=True)
    fr = np.frombuffer(r.stdout, np.uint8).reshape(-1, H, W, 4)
    return [fr[min(int(i * rate), len(fr) - 1)] for i in range(n)]


def build():
    """[(part, source time, duration, rate, video start)], total length."""
    N = narration()
    starts = [0.0 if i == 0 else N.word_t(k, w) - 0.04 for i, (k, w, *_rest) in enumerate(CUTS)]
    total = N.end() + TAIL
    plan = []
    for i, (k, w, part, shot, dt, rate) in enumerate(CUTS):
        t1 = starts[i + 1] if i + 1 < len(CUTS) else total
        t0 = round(starts[i] * FPS) / FPS
        t1 = round(t1 * FPS) / FPS
        plan.append((part, T0(part, shot) + dt, t1 - t0, rate, t0))
    return plan, total, N


def render(out):
    plan, total, N = build()
    out = pathlib.Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    silent = out.with_name(out.stem + "_v.mp4")
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s",
                          f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                          "-pix_fmt", "yuv420p", str(silent)], stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    nfade = 8
    for ci, (part, t_src, dur, rate, t0) in enumerate(plan):
        frames = clip_frames(part, t_src, dur, rate)
        last = ci == len(plan) - 1
        for i, fr in enumerate(frames):
            T = t0 + i / FPS
            u = i / max(1, len(frames) - 1)
            src = cairo.ImageSurface.create_for_data(bytearray(fr.tobytes()), cairo.FORMAT_ARGB32, W, H)
            cr = cairo.Context(surf)
            z = 1.06 - 0.06 * ease_out(clamp(u * 1.6)) + 0.04 * u      # punch in, then a slow push
            cr.translate(W / 2, H / 2)
            cr.scale(z, z)
            cr.translate(-W / 2, -H / 2)
            cr.set_source_surface(src, 0, 0)
            cr.paint()
            cr.identity_matrix()
            if i < 3 and ci > 0:                                    # flash on the cut
                cr.set_source_rgba(1, 1, 1, 0.35 * (1 - i / 3))
                cr.paint()
            if ci == LVL1:
                k = back_out(clamp(i / 6))
                hud.pixel_text(cr, "LVL 1", 120, 120, int(12 * k) or 1, hud.GOLD)
            if last and i >= len(frames) - nfade:                   # dip to black into the hook
                cr.set_source_rgba(0, 0, 0, (i - (len(frames) - nfade) + 1) / nfade)
                cr.paint()
            surf.flush()
            p.stdin.write(bytes(surf.get_data()))
    p.stdin.close()
    p.wait()
    wav = out.with_suffix(".wav")
    import soundfile as sf
    sf.write(str(wav), audio(plan, total, N), A.SR)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(silent), "-i", str(wav), "-c:v", "copy",
                    "-af", "volume=3dB", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags",
                    "+faststart", str(out)], check=True)
    silent.unlink()
    return out


def audio(plan, end, N):
    m = K.Mix(end)
    w = N.word_t
    for _, _, _, _, t0 in plan[1:]:
        m.lib("whoosh_cinematic", t0 - 0.15, -32)
    m.lib("heavy_impact", w("born", 0), -22)                  # cold open hit
    m.lib("heavy_impact", w("throw", 11) + 0.9, -22)          # Tartarus doors
    m.lib("cinematic_boom", w("throw", 11) + 0.95, -24)
    m.retro("sfx_sounds_powerup3", w("now", 2), -28)          # LVL 1
    m.lib("heartbeat", w("hungry", 0), -26, 2.4)
    m.lib("monster_roar_low", w("hungry", 4), -26)
    return m.render("assets/audio/music/battle_dark_wizards.ogg", 100.0, N, voice=str(VOICE), base_db=-36,
                    end=end)


if __name__ == "__main__":
    print(render(sys.argv[1] if len(sys.argv) > 1 else "output/zeus/teaser/teaser.mp4"))
