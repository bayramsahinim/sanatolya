"""Cold open (about 7 s): a fast trailer of the whole life, LVL 1 to LVL 99, before the hook starts.

    python -m episodes.zeus.teaser [out.mp4]

Cuts short moments out of the rendered parts (render them first), punches each in with a flash and a small
zoom, lays an XP bar across the bottom, and stamps LVL 1 on the baby and LVL 99 on the king. The parts'
own audio is dropped: the bed is the battle theme with a tick on every cut and a riser into the hook.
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
    m = importlib.import_module(f"episodes.zeus.{part}")
    d = getattr(m, "T0", None) or dict(m.SHOTS)
    return d[shot]


LINES = [("lv1", "Level one: your own father wants to eat you."),
         ("goat", "A goat raises you."),
         ("throw", "You make your father throw up your brothers and sisters."),
         ("war", "Ten years of war."),
         ("monster", "A monster as big as the sky."),
         ("axe", "An axe... to your head."),
         ("tied", "Your own family ties you up."),
         ("lv99", "Level ninety-nine: king of the gods."),
         ("door", "But one door... you swore you'd never open.")]

# (part, shot, seconds into the shot, clip length)
CLIPS = [("level1", "run", 0.3, 0.75),          # baby Zeus in the crib, moonlight
         ("level1", "gulp", 0.6, 0.45),          # Kronos swallows the stone
         ("level2", "goat", 0.8, 0.45),          # raised by a goat
         ("level3", "choke", 1.2, 0.45),         # father throws up
         ("level3", "family", 0.8, 0.45),        # the family, armed
         ("level4", "war", 3.0, 0.5),            # ten years of war
         ("level4", "bolt", 1.2, 0.45),          # the thunderbolt
         ("level6", "typhon", 4.2, 0.45),        # Typhon
         ("level6", "coils", 1.6, 0.45),         # crushed in the coils
         ("level7", "axe", 1.4, 0.45),           # the axe, Athena
         ("level8", "chain", 1.5, 0.45),         # Prometheus chained
         ("level9", "wake", 1.2, 0.45),          # tied up by your own family
         ("final", "door", 1.4, 0.5),            # the door of Tartarus opens
         ("final", "court", 2.6, 1.25)]          # LVL 99: the king and his children


def part_file(part):
    return OUT / part / f"{part}.mp4"


def clip_frames(part, t, dur):
    """Decoded BGRA frames of one moment of a rendered part."""
    n = int(round(dur * FPS))
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", str(part_file(part)), "-frames:v",
                        str(n), "-f", "rawvideo", "-pix_fmt", "bgra", "-"], capture_output=True, check=True)
    fr = np.frombuffer(r.stdout, np.uint8).reshape(-1, H, W, 4)
    return [fr[min(i, len(fr) - 1)] for i in range(n)]


def build():
    plan, t = [], 0.0
    for part, shot, dt, dur in CLIPS:
        plan.append((part, T0(part, shot) + dt, dur, t))
        t += dur
    return plan, t


def render(out):
    plan, total = build()
    out = pathlib.Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    silent = out.with_name(out.stem + "_v.mp4")
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s",
                          f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                          "-pix_fmt", "yuv420p", str(silent)], stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    for ci, (part, t_src, dur, t0) in enumerate(plan):
        frames = clip_frames(part, t_src, dur)
        for i, fr in enumerate(frames):
            T = t0 + i / FPS
            u = i / max(1, len(frames) - 1)
            src = cairo.ImageSurface.create_for_data(bytearray(fr.tobytes()), cairo.FORMAT_ARGB32, W, H)
            cr = cairo.Context(surf)
            z = 1.08 - 0.08 * ease_out(clamp(u * 1.6))          # punch in, settle
            cr.translate(W / 2, H / 2)
            cr.scale(z, z)
            cr.translate(-W / 2, -H / 2)
            cr.set_source_surface(src, 0, 0)
            cr.paint()
            cr.identity_matrix()
            if i < 3:                                         # flash on the cut
                cr.set_source_rgba(1, 1, 1, 0.55 * (1 - i / 3))
                cr.paint()
            # XP bar along the bottom
            hud.panel(cr, 360, H - 96, W - 720, 46, border=hud.CYAN, step=5, lw=4)
            cr.rectangle(372, H - 84, (W - 744) * clamp(T / total), 22)
            cr.set_source_rgba(*hud.GOLD[:3], 1)
            cr.fill()
            hud.pixel_text(cr, "XP", 330, H - 88, 5, hud.WHITE, align="right")
            if ci == 0:
                k = back_out(clamp(i / 6))
                hud.pixel_text(cr, "LVL 1", 120, 120, int(12 * k) or 1, hud.GOLD)
            if ci == len(plan) - 1:
                k = back_out(clamp(i / 6))
                hud.pixel_text(cr, "LVL 99", 120, 120, int(12 * k) or 1, hud.GOLD)
                hud.pixel_text(cr, "KING OF GODS", 126, 250, 5, hud.WHITE)
            surf.flush()
            p.stdin.write(bytes(surf.get_data()))
    # a short white-out into the hook
    for i in range(4):
        cr = cairo.Context(surf)
        cr.set_source_rgba(1, 1, 1, 0.3 + 0.2 * i)
        cr.paint()
        surf.flush()
        p.stdin.write(bytes(surf.get_data()))
    p.stdin.close()
    p.wait()
    end = total + 4 / FPS
    wav = out.with_suffix(".wav")
    import soundfile as sf
    sf.write(str(wav), audio(plan, end), A.SR)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(silent), "-i", str(wav), "-c:v", "copy",
                    "-af", "volume=3dB", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags",
                    "+faststart", str(out)], check=True)
    silent.unlink()
    return out


def audio(plan, end):
    m = K.Mix(end)
    for k, (_, _, _, t0) in enumerate(plan[1:], 1):
        m.retro("sfx_menu_move1", t0, -30)
    m.lib("whoosh_cinematic", 0.0, -26)
    m.retro("sfx_sounds_powerup3", plan[-1][3], -24)
    m.lib("whoosh_cinematic", end - 0.9, -24)
    bed = m._music("assets/audio/music/battle_dark_wizards.ogg", 100.0, -26)
    n = m.n
    t = np.arange(n) / m.sr
    g = np.clip(t / 0.15, 0, 1) * np.clip((end - t) / 0.35, 0, 1)
    out = bed[:n] * g[:, None] + m.sfx[:, None]
    return out / max(1.0, np.abs(out).max() / 0.89)


if __name__ == "__main__":
    print(render(sys.argv[1] if len(sys.argv) > 1 else "output/zeus/teaser/teaser.mp4"))
