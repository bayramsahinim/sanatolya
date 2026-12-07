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
# after "...tie you to your own bed." the tape rewinds through what we just saw, then "BEFORE ALL THAT..."
REW_LINE = "tied"
REW_SPIN = 1.0                                        # seconds of rewinding
REW_CARD = 1.0                                        # seconds of the title card
REW_TEXT = "BEFORE ALL THAT..."


def part_file(part):
    return OUT / part / f"{part}.mp4"


TTS = pathlib.Path("assets/audio/tts_zeus")
VOICE = TTS / "teaser_Charon.wav"


def narration():
    import json
    return K.Narration(LINES, lead=LEAD, measured=json.loads(VOICE.with_suffix(".json").read_text()),
                       pause_after={REW_LINE: REW_SPIN + REW_CARD + 0.15}, cap=3.0)


def rewind_window(N):
    t0 = round((N.V(REW_LINE, 1) + 0.2) * FPS) / FPS
    return t0, t0 + REW_SPIN, t0 + REW_SPIN + REW_CARD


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
    rw0, _, rw2 = rewind_window(N)
    plan = []
    for i, (k, w, part, shot, dt, rate) in enumerate(CUTS):
        t1 = starts[i + 1] if i + 1 < len(CUTS) else total
        if i + 1 < len(CUTS) and CUTS[i + 1][0] != k and t1 > rw0 and starts[i] < rw0:
            t1 = rw0                                     # this clip stops where the tape starts rewinding
        if starts[i] >= rw0 and i > 0 and plan[-1][4] + plan[-1][2] <= rw0 + 1e-6:
            starts[i] = rw2
        t0 = round(starts[i] * FPS) / FPS
        t1 = round(t1 * FPS) / FPS
        plan.append((part, T0(part, shot) + dt, t1 - t0, rate, t0))
    return plan, total, N


def one_frame(part, t):
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{max(0.0, t):.3f}", "-i", str(part_file(part)),
                        "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "bgra", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.uint8).reshape(H, W, 4)


def rewind_frames(plan, t_from, n):
    """The teaser so far, played backwards and speeding up, as n frames."""
    out = []
    for j in range(n):
        q = (j / max(1, n - 1)) ** 1.5
        tv = t_from - 0.05 - q * (t_from - 0.5)
        for part, t_src, dur, rate, t0 in plan:
            if t0 <= tv < t0 + dur:
                out.append(one_frame(part, t_src + (tv - t0) * rate))
                break
    return out


def vhs(cr, surf_src, T, j, n, rng):
    """A rewinding VHS picture: jitter, a torn tracking band, noise lines, scanlines, a cold cast, the ◀◀ sign."""
    dx = rng.uniform(-6, 6)
    cr.set_source_surface(surf_src, dx, 0)
    cr.paint()
    # a horizontal tracking band that slides up the picture, pulled sideways
    by = (H + 200) * (1 - (j * 0.13) % 1) - 100
    cr.save()
    cr.rectangle(0, by, W, 70)
    cr.clip()
    cr.set_source_surface(surf_src, dx + rng.uniform(40, 120), -rng.uniform(4, 20))
    cr.paint()
    cr.set_source_rgba(1, 1, 1, 0.18)
    cr.paint()
    cr.restore()
    cr.set_source_rgba(0.35, 0.45, 0.75, 0.22)          # cold tape colour
    cr.paint()
    for _ in range(14):                                   # white noise streaks
        y = rng.uniform(0, H)
        x = rng.uniform(-200, W)
        cr.rectangle(x, y, rng.uniform(80, 600), rng.uniform(1, 4))
        cr.set_source_rgba(1, 1, 1, rng.uniform(0.25, 0.7))
        cr.fill()
    for y in range(0, H, 4):                              # scanlines
        cr.rectangle(0, y, W, 1.5)
    cr.set_source_rgba(0, 0, 0, 0.22)
    cr.fill()
    # ◀◀ REWIND, blinking
    if (j // 6) % 2 == 0:
        for k in range(2):
            x = 120 + k * 56
            cr.move_to(x, 150)
            cr.line_to(x + 52, 120)
            cr.line_to(x + 52, 180)
            cr.close_path()
        cr.set_source_rgba(1, 1, 1, 0.95)
        cr.fill()
        hud.pixel_text(cr, "REWIND", 250, 126, 8, hud.WHITE)


def title_card(cr, i, n, rng):
    """Black, a little tape snow, and BEFORE ALL THAT... typed out."""
    cr.set_source_rgb(0.02, 0.02, 0.03)
    cr.paint()
    for _ in range(40):
        cr.rectangle(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(2, 30), 2)
        cr.set_source_rgba(1, 1, 1, rng.uniform(0.03, 0.12))
        cr.fill()
    rv = clamp(i / (n * 0.45))
    fade = clamp((n - 1 - i) / 4)
    hud.pixel_text(cr, REW_TEXT, W / 2, H / 2 - 40, 12, hud.WHITE, align="center", reveal=rv, alpha=fade)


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
    rw0, rw1, rw2 = rewind_window(N)
    rng = np.random.default_rng(7)
    for ci, (part, t_src, dur, rate, t0) in enumerate(plan):
        if abs(t0 - rw2) < 1e-6:                                    # the tape rewinds, then the title card
            spin = rewind_frames(plan[:ci], rw0, int(round((rw1 - rw0) * FPS)))
            for j, fr in enumerate(spin):
                src = cairo.ImageSurface.create_for_data(bytearray(fr.tobytes()), cairo.FORMAT_ARGB32, W, H)
                vhs(cairo.Context(surf), src, rw0 + j / FPS, j, len(spin), rng)
                surf.flush()
                p.stdin.write(bytes(surf.get_data()))
            nc = int(round((rw2 - rw1) * FPS))
            for i in range(nc):
                title_card(cairo.Context(surf), i, nc, rng)
                surf.flush()
                p.stdin.write(bytes(surf.get_data()))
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
    rw0, rw1, rw2 = rewind_window(N)
    m.lib("heavy_impact", rw1, -20, rate=1.4)                     # clunk: stop
    for i in range(len(REW_TEXT.replace(" ", ""))):              # typing the title
        m.retro("sfx_menu_move1", rw1 + 0.1 + i * (REW_CARD * 0.45) / len(REW_TEXT), -30)
    m.retro("sfx_sounds_powerup3", w("now", 2), -28)          # LVL 1
    m.lib("heartbeat", w("hungry", 0), -26, 2.4)
    m.lib("monster_roar_low", w("hungry", 4), -26)
    out = m.render("assets/audio/music/battle_dark_wizards.ogg", 100.0, N, voice=str(VOICE), base_db=-36,
                   end=end, dips=[(rw0 - 0.3, rw2, -14)])
    # the tape spins back: added after the mix, so the voice ducking does not swallow it
    tape = tape_rewind(rw1 - rw0)
    k = int(rw0 * A.SR)
    seg = tape / np.abs(tape).max() * 10 ** (-14 / 20)
    out[k:k + len(seg)] += seg[:len(out) - k, None]
    return out / max(1.0, np.abs(out).max() / 0.89)


def tape_rewind(dur, sr=A.SR):
    """A tape whirring backwards: band-limited hiss with a rising whine and a fast flutter."""
    n = int(dur * sr)
    t = np.arange(n) / sr
    rng = np.random.default_rng(3)
    hiss = np.convolve(rng.normal(0, 1, n), np.ones(6) / 6, mode="same")
    f = 500 + 1500 * (t / dur) ** 1.3
    whine = np.sin(2 * np.pi * np.cumsum(f) / sr) * 0.5
    flutter = 0.6 + 0.4 * np.sin(2 * np.pi * (8 + 30 * t / dur) * t)
    env = np.clip(t / 0.05, 0, 1) * np.clip((dur - t) / 0.04, 0, 1)
    return (hiss * 0.5 + whine) * flutter * env


if __name__ == "__main__":
    print(render(sys.argv[1] if len(sys.argv) > 1 else "output/zeus/teaser/teaser.mp4"))
