"""End screen (20 s): Crete at night, Capella shining, Zeus waving; room for YouTube's end-screen elements.

    python -m episodes.zeus.endscreen [out.mp4] [--frames 3,10]

Two 16:9 slots (left and right) for "next video" elements and a circle for the subscribe button: YouTube
places its own clickable elements over them in the editor.
"""
import math
import sys

import numpy as np

from cinecode import hud, levelkit as K
from cinecode.chibi import Chibi, Pose, glow, set_clock, _sparkle
from cinecode.core import W, H, hexc, ease_out, back_out, clamp
from episodes.zeus.cast import CAST
from episodes.zeus.hook import MUSIC
from episodes.zeus.final import set_crete_night

END = 20.0
SLOTS = [(110, 300, 760, 428), (1050, 300, 760, 428)]     # x, y, w, h  (16:9)
SUB = (960, 860, 110)                                      # subscribe circle: cx, cy, r


def frame(cr, T):
    set_clock(T)
    set_crete_night(cr)
    tw = 0.85 + 0.15 * math.sin(T * 2.3)
    glow(cr, 1500, 150, 160, hexc("#cfe6ff"), 0.5 * tw)
    _sparkle(cr, 1500, 150, 26 * tw)
    # title
    a = clamp(T / 0.6)
    y = 70 + 40 * (1 - ease_out(a))
    hud.pixel_text(cr, "THANKS FOR PLAYING", W / 2, y + 40, 11, hud.GOLD, align="center")
    hud.pixel_text(cr, "CHOOSE YOUR NEXT LIFE", W / 2, y + 150, 5, hud.CYAN, align="center")
    # slots
    for i, (x, y0, w, h) in enumerate(SLOTS):
        u = back_out(clamp((T - 0.4 - 0.2 * i) / 0.5))
        if u <= 0:
            continue
        cr.save()
        cr.translate(x + w / 2, y0 + h / 2)
        cr.scale(u, u)
        cr.translate(-(x + w / 2), -(y0 + h / 2))
        hud.panel(cr, x - 16, y0 - 16, w + 32, h + 32, border=hud.MAGENTA if i == 0 else hud.CYAN, step=7)
        cr.rectangle(x, y0, w, h)
        cr.set_source_rgba(0, 0, 0, 0.55)
        cr.fill()
        hud.chip(cr, "NEXT LIFE" if i == 0 else "BONUS LEVEL", x + 20, y0 - 34, px=5,
                 bg=hud.MAGENTA if i == 0 else hud.CYAN, fg=hud.INK)
        cr.restore()
    # subscribe ring
    cx, cy, r = SUB
    u = back_out(clamp((T - 0.9) / 0.5))
    if u > 0:
        pulse = 1 + 0.04 * math.sin(T * 4)
        glow(cr, cx, cy, r * 1.6, hexc("#ff4d6d"), 0.35)
        cr.arc(cx, cy, r * u * pulse, 0, 2 * math.pi)
        cr.set_source_rgba(*hexc("#ff4d6d")[:3], 1)
        cr.set_line_width(10)
        cr.stroke()
        hud.pixel_text(cr, "SUBSCRIBE", cx, cy + r + 30, 5, hud.WHITE, align="center")
    # Zeus waves from the hill, his daughters beside him
    k = clamp((T - 0.3) / 0.8)
    wave = 30 * math.sin(T * 5)
    Chibi(CAST["zeus_king"]).draw(cr, Pose(x=640, y=1180 - 120 * ease_out(k), s=0.8, expr="happy",
                                           arm_l=(20, 15), arm_r=(150 + wave, -30), look=(0.3, 0)))
    Chibi(CAST["athena"]).draw(cr, Pose(x=1280, y=1180 - 110 * ease_out(clamp((T - 0.6) / 0.8)), s=0.75,
                                        expr="kind", arm_l=(150 - wave, -30), arm_r=(20, 15), look=(-0.3, 0)))


def build_audio():
    m = K.Mix(END)
    m.retro("sfx_sounds_fanfare1", 0.2, -20)
    m.retro("sfx_coin_double1", 0.9, -26)
    mus = m._music(MUSIC, 40.0, -24)
    n = m.n
    t = np.arange(n) / m.sr
    g = np.clip(t / 1.0, 0, 1) * np.clip((END - t) / 3.0, 0, 1)
    out = mus[:n] * g[:, None] + m.sfx[:, None]
    return out / max(1.0, np.abs(out).max() / 0.89)


if __name__ == "__main__":
    args = sys.argv[1:]
    fr = None
    if "--frames" in args:
        i = args.index("--frames")
        fr = [float(x) for x in args[i + 1].split(",")]
        args = args[:i] + args[i + 2:]
    print(K.render(args[0] if args else "output/zeus/endscreen/endscreen.mp4", frame, END, build_audio, fr,
                   prefix="end", voiced=False, wipe_out=False))
