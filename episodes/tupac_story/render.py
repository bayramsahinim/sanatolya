"""Shot list + frame renderer for the godrap.tv Tupac Reel (built from the glasses Short (1080x1920, 30 fps), built on the Owen & Mzee engine
(endless canvas, continuous camera, sticker drawings). All pictures are our own drawings (episodes/tupac_story/art.py).

The running joke: when the kid takes his glasses off, the WORLD goes blurry (background + everything else), while he
and the titles stay sharp. The background colour follows the emotion of each beat (script.EMOTION). No outro and no
fade: the last line ends and the video loops straight back to the hook.

usage: python -m episodes.tupac_story.render still 3.2 [5.0 ...]
       python -m episodes.tupac_story.render sheet
       python -m episodes.tupac_story.render video
"""
import json
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageFilter
import cairo

from cinecode.core import back_out, ease_in, ease_io, ease_out, lerp, noise1, prog, smooth
from episodes.jeans_pocket import art as A
from episodes.tupac_story import art as G
from episodes.favorite_child.art import draw_stamp, draw_heart
from cinecode.core import fs

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUILD = os.path.join(ROOT, "build", "tupac_story")
W, H, FPS = 1080, 1920, 30
TM = json.load(open(os.path.join(BUILD, "timing.json")))
HOLD = 0.25  # no outro: a beat after "why." and the loop starts again
DUR = TM["duration"] + HOLD
T_LAST = (math.ceil(DUR * FPS) - 1) / FPS  # time of the very last frame
LOOP_X = 0.2  # the last 0.2 s melt into frame 0
LN = TM["lines"]


def S(l):
    return LN[l]["start"]


def E(l):
    return LN[l]["end"]


def WD(l, word, n=0):
    """Start time of the n-th spoken `word` (case/punctuation-insensitive) in line `l`."""
    key = lambda x: "".join(ch for ch in x.lower() if ch.isalnum())
    hits = [t for x, t in LN[l]["words"] if key(x) == key(word)]
    return hits[n]


SLIDES = {"slide_l": (-1300, 0), "slide_r": (1300, 0), "slide_u": (0, -2100), "slide_d": (0, 2100)}


class It:
    def __init__(self, st, t0, t1, x, y, s=1.0, rot=0.0, enter="pop", exit="pop", z=0, bob=1.0,
                 path=None, sfx=None, sfx_out=None, clip_y=None, ein=0.24, eout=0.16, side=1):
        self.st, self.t0, self.t1 = st, t0, t1
        self.x, self.y, self.s, self.rot = x, y, s, rot
        self.enter, self.exit, self.z, self.bob = enter, exit, z, bob
        self.path, self.clip_y, self.side = path, clip_y, side
        self.ein = 0.42 if enter == "tumble" and ein == 0.24 else ein
        self.eout = 0.4 if exit == "fall" and eout == 0.16 else eout
        default_in = {"pop": "pop", "slide_l": "whoosh", "slide_r": "whoosh", "slide_u": "whoosh",
                      "slide_d": "whoosh", "drop": "thud", "tumble": "whoosh", "none": None, "fade": None}
        self.sfx = sfx or None  # refs: ~0.3 sfx/s, only on chosen beats, so nothing is automatic
        self.sfx_out = sfx_out or None
        self.seed = abs(hash((round(t0, 2), x, y))) % 1000

    def state(self, t):
        if t < self.t0 or t >= self.t1:
            return None
        x, y, s, rot, a, sx, sy = self.x, self.y, self.s, self.rot, 1.0, 1.0, 1.0
        if self.path:
            d = self.path(t)
            x, y, s, rot = d.get("x", x), d.get("y", y), d.get("s", s), d.get("rot", rot)
            a = d.get("a", a)
            sx = d.get("sx", sx)
        ph = self.seed * 0.37
        push = 0.16 if id(self.st) in CREDITS else 0.05  # real photos: a clear slow zoom-in (Ken Burns)
        s *= 1.0 + push * self.bob * smooth(min(1.0, (t - self.t0) / 3.0))  # slow 'camera push' while on screen
        x += (t - self.t0) * 6 * self.bob * (1 if self.seed % 2 else -1)
        y += math.sin(t * 2.6 + ph) * 5 * self.bob
        rot += math.sin(t * 1.9 + ph) * 0.012 * self.bob
        if False:  # (Just Needy is not in this video)
            e = mouth_energy(t) if self.st.talk else 0.0
            y -= (6 + 26 * e) * abs(math.sin(2 * math.pi * 2.3 * t + ph))
            rot += (0.025 + 0.07 * e) * math.sin(2 * math.pi * 1.15 * t + ph)
            q = math.sin(2 * math.pi * 4.6 * t + ph) * (0.02 + 0.04 * e)
            sy, sx = sy * (1 + q), sx * (1 - 0.8 * q)
            for tp, _ in PUNCHES:  # jumps on the stressed words
                if 0 <= t - tp < 0.38 and t - self.t0 > 0.1:
                    uj = (t - tp) / 0.38
                    y -= 95 * math.sin(math.pi * min(1.0, uj / 0.8))
                    if uj > 0.8:
                        k = math.sin((uj - 0.8) / 0.2 * math.pi)
                        sy, sx = sy * (1 - 0.15 * k), sx * (1 + 0.12 * k)
        u = prog(t, self.t0, self.t0 + self.ein)
        if self.enter == "pop":
            s *= back_out(u, 2.2)
            rot += (1 - smooth(u)) * (0.3 if self.seed % 2 else -0.3)
        elif self.enter == "snap":  # hard cut in: starts near full size, so the swap has no gap and no overlap
            s *= 0.8 + 0.2 * back_out(u, 2.0)
        elif self.enter in SLIDES:
            k = 1 - back_out(u, 1.2)
            dx, dy = SLIDES[self.enter]
            x += dx * k
            y += dy * k
        elif self.enter == "tumble":
            # flies in spinning on an arc, lands with a squash
            uf = prog(t, self.t0, self.t0 + self.ein * 0.8)
            k = 1 - ease_out(uf)
            x += -self.side * 1100 * k
            y += -700 * math.sin(k * math.pi) * 0.9 + 300 * k
            rot += -self.side * 2 * math.pi * 1.25 * k
            land = prog(t, self.t0 + self.ein * 0.8, self.t0 + self.ein * 0.8 + 0.25)
            if 0 < land < 1:
                q = math.sin(land * math.pi) * (1 - land)
                sy, sx = 1 - 0.22 * q, 1 + 0.16 * q
        elif self.enter == "drop":
            ud = prog(t, self.t0, self.t0 + self.ein * 0.75)
            y -= (1 - ease_in(ud)) * 1500
            land = prog(t, self.t0 + self.ein * 0.75, self.t0 + self.ein * 0.75 + 0.22)
            if 0 < land < 1:
                q = math.sin(land * math.pi) * (1 - land)
                sy, sx = 1 - 0.25 * q, 1 + 0.18 * q
        elif self.enter == "fade":
            a *= smooth(u)
        if self.exit != "none" and self.t1 - self.eout < t:
            v = prog(t, self.t1 - self.eout, self.t1)
            if self.exit == "pop":
                s *= 1 - ease_in(v)
            elif self.exit in SLIDES:
                dx, dy = SLIDES[self.exit]
                x += dx * ease_in(v)
                y += dy * ease_in(v)
            elif self.exit == "fall":  # topples over and drops off the bottom
                rot += self.side * 1.5 * ease_in(min(1, v * 1.6))
                y += 1600 * ease_in(v)
            elif self.exit == "fade":
                a *= 1 - v
        if getattr(self, "shot", None) is not None:  # v7: every shot lives at its own spot on one big canvas
            dx, dy = canvas_off(self.shot, t)
            x, y = x + dx, y + dy
        return x, y, s, rot, a, sx, sy

    def draw(self, cx, t):
        stt = self.state(t)
        if stt is None:
            return
        x, y, s, rot, a, sx, sy = stt
        if abs(sx) < 0.004 or abs(sy) < 0.004:
            return
        st = self.st(t) if callable(self.st) else self.st
        if self.clip_y is not None:
            cx.save()
            cx.rectangle(0, 0, W, self.clip_y)
            cx.clip()
        A.place(cx, st, x, y, s, rot, a, sx, sy)
        if self.clip_y is not None:
            cx.restore()



# ------------------------------------------------------------------ stickers
def T(txt, size=150, color="#FFFFFF", ink="#14141C", tilt=0.0):
    return A.text_sticker(txt, size, color, ink, tilt)


CREDITS = {}  # all drawings are ours: no photo credits


def AS(key, w_, h_, fn):
    return A.sticker(("tp",) + (key if isinstance(key, tuple) else (key,)), w_, h_, fn)


def PAC(mood="defiant", outfit="jacket", pose="idle", head="bandana"):
    return AS(("pac", mood, outfit, pose, head), 860, 900,
              lambda c: (c.translate(0, -40), G.draw_pac(c, mood, outfit, pose, head)))


def PAC_CHAIR(mood="defiant"):
    return AS(("pac_chair", mood), 900, 1060, lambda c: (c.translate(0, -190), G.draw_pac_chair(c, mood)))


def TEEN(mood="smile", pose="idle"):
    return AS(("teen", mood, pose), 760, 860, lambda c: (c.translate(0, -60), G.draw_teen(c, mood, pose)))


def AFENI(mood="proud", pose="fist"):
    return AS(("afeni", mood, pose), 760, 860, lambda c: (c.translate(0, -80), G.draw_afeni(c, mood, pose)))


def CAL(month, day, year):
    return AS(("cal", month, day, year), 440, 540, lambda c: (c.translate(0, 16), G.draw_calendar(c, month, day, year)))


def STAMP(txt):
    return AS(("stamp", txt), 900, 300, lambda c: draw_stamp(c, txt))


def PIN(txt):
    return AS(("pin", txt), 360, 420, lambda c: (c.translate(0, -40), G.draw_pin(c, txt)))


def VINYL(label, col="#E8262B"):
    return AS(("vinyl", label, col), 540, 540, lambda c: G.draw_vinyl(c, label, col))


def STACK(n, label):
    return AS(("stack", n, label), 380, 600, lambda c: (c.translate(0, -60), G.draw_stack(c, n, label)))


def COUNT5(n):
    return AS(("count5", n), 700, 340, lambda c: G.draw_counter5(c, n))


def LIGHT(state):
    return AS(("light", state), 300, 860, lambda c: (c.translate(0, -70), G.draw_light(c, state)))


def NEON(on):
    return AS(("neon", on), 800, 440, lambda c: G.draw_neon(c, on))


def MONITOR(ph):
    return AS(("monitor", ph), 640, 440, lambda c: G.draw_monitor(c, ph))


def BULB(on=1.0):
    return AS(("bulb", on), 580, 620, lambda c: (c.translate(0, 60), G.draw_bulb(c, on)))


def AFENI_BARS(off):
    off = round(off / 50) * 50
    return AS(("afeni_bars", off), 760, 940, lambda c: G.draw_behind_bars(
        c, lambda c2: (c2.translate(0, -80), G.draw_afeni(c2, "fierce", "fist")), off, 0.95))


def PAC_CELL(mood, outfit, off):
    off = round(off / 50) * 50
    return AS(("pac_cell", mood, outfit, off), 860, 960, lambda c: G.draw_behind_bars(
        c, lambda c2: (c2.translate(0, -40), G.draw_pac(c2, mood, outfit, "idle", "bald" if outfit == "prison" else
                                                        "bandana")), off, 1.0))


def slide_in(t, t0, d=0.35):
    return -1150 * (1 - ease_out(prog(t, t0, t0 + d)))


COURT = AS("court", 840, 640, lambda c: (c.translate(0, 10), G.draw_court(c)))
REWIND = AS("rewind", 720, 400, G.draw_rewind)
BARS = AS("bars", 820, 960, G.draw_bars)
CHAIR_X = AS("chair_x", 460, 520, G.draw_chair_x)
PODIUM = AS("podium", 520, 420, lambda c: (c.translate(0, -75), G.draw_podium(c)))
GAVEL = AS("gavel", 380, 420, lambda c: (c.translate(0, -80), G.draw_gavel(c)))
BABY = AS("baby", 480, 520, lambda c: (c.translate(0, -60), G.draw_baby(c)))
BOXES = AS("boxes", 720, 520, G.draw_boxes)
SCHOOL = AS("school", 760, 560, lambda c: (c.translate(0, 20), G.draw_school(c)))
MASKS = AS("masks", 580, 440, G.draw_masks)
NOTEBOOK = AS("notebook", 540, 600, G.draw_notebook)
SHOES = AS("shoes", 340, 440, lambda c: (c.translate(0, 30), G.draw_ballet_shoes(c)))
PALM = AS("palm", 660, 820, lambda c: (c.translate(0, 40), G.draw_palm(c)))
CLAP = AS("clap", 540, 440, lambda c: (c.translate(0, -45), G.draw_clap(c)))
CAMERA = AS("camera", 380, 340, lambda c: (c.translate(0, 10), G.draw_camera(c)))
STUDIO = AS("studio", 500, 700, G.draw_studio)
CHART = AS("chart", 700, 700, G.draw_chart)
CASH = AS("cash", 640, 620, lambda c: (c.translate(0, 35), G.draw_cash(c)))
SIGN = AS("sign", 720, 480, lambda c: (c.translate(0, 85), G.draw_sign(c)))
DOUBLE = AS("double", 700, 720, lambda c: (c.translate(0, -15), G.draw_double(c)))
GLOBE = AS("globe", 560, 560, G.draw_globe)
CAR = AS("car", 1240, 340, lambda c: (c.translate(160, 10), G.draw_car(c)))
CANDLE = AS("candle", 480, 580, lambda c: (c.translate(0, -25), G.draw_candle(c)))
FRAME = AS("frame", 500, 620, lambda c: G.draw_frame(c, "smile"))
SUGE = AS("suge", 900, 820, lambda c: (c.translate(-30, -110), G.draw_suge(c)))
BLOCK = AS("block", 400, 160, G.draw_block)
HEART = AS("heart", 340, 300, lambda c: draw_heart(c, 120))
STAR = AS("star", 200, 200, lambda c: (G._star(c, 0, 0, 80), fs(c, G.GOLD, G.INK, 7)))


TOP_SAFE = 150  # Instagram: only a thin header at the top


def safe_y(st, sc, y):
    return max(y, TOP_SAFE + st[2] * sc * 1.08)


def title(it, t0, t1, txt, y=300, size=230, tilt=0.0, sfx="", **kw):
    if "|" in txt:  # two lines: a touch smaller, so they never reach the picture
        size = int(size * 0.88)
    st = T(txt, size, kw.get("color", "#E8262B"), kw.get("ink", "#3A0606"), tilt)
    sc = min(1.0, 960 / (2 * st[1]))
    it.append(It(st, t0 - 0.03, t1, 540, safe_y(st, sc, y), sc, enter=kw.get("enter", "pop"),
                 exit=kw.get("exit", "pop"), z=9, sfx=sfx, bob=0.6, ein=kw.get("ein", 0.24)))
    it[-1].txt = txt
    it[-1].sharp = True


def words(it, seq, t_end, y=300, size=250, enter="pop", **kw):
    """Each spoken phrase lands as a big title that replaces the previous one (hard swaps, no overlap)."""
    for k, (t0, txt) in enumerate(seq):
        t1 = seq[k + 1][0] if k + 1 < len(seq) else t_end
        title(it, t0 + (0.03 if k else 0), t1 + (0 if k + 1 < len(seq) else (-0.03 if kw.get("exit", "none") == "none" else 0.03)),
              txt, y=y, size=size,
              tilt=(-0.03, 0.025, -0.02, 0.03)[k % 4], enter=enter if k == 0 else "pop", ein=0.16,
              exit="none" if k + 1 < len(seq) else kw.get("exit", "none"),
              **{k_: v for k_, v in kw.items() if k_ not in ("exit", "ein")})


def pile(it, st, t0, spots, t1, dt=0.1, s=1.0, sfx="pop", exit="pop", z=5):
    for k, (x, y, r) in enumerate(spots):
        it.append(It(st, t0 + dt * k, t1, x, y, s, r, enter="pop", exit=exit, z=z,
                     sfx=f"pop{min(7, 1 + k)}" if sfx == "pop" else None))


def sharp(it):
    it[-1].sharp = True  # stays in focus while the world is blurry (glasses off)
    return it[-1]


# ------------------------------------------------------------------ emotion colours
TEAR = 0.4
_W = WD
T_END = S("end") - 0.1
MID = 1060  # main pictures sit between the titles (top) and Instagram's caption area (bottom ~1500+)
FLASHES = []
EXTRA_SFX = []
SHAKES = []


def blur_r(t):
    return 0.0


def rgb(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))


C = {  # (top, bottom) of each emotion sheet
    "blood": (rgb("#8E1418"), rgb("#2A0306")), "amber": (rgb("#D9822B"), rgb("#6B2E0E")),
    "gold": (rgb("#FFD45C"), rgb("#E07A14")), "teal": (rgb("#3E8FB0"), rgb("#12324A")),
    "pink": (rgb("#FF9EC4"), rgb("#B8487A")), "sunset": (rgb("#FF9A4D"), rgb("#7A2468")),
    "black": (rgb("#2E2E36"), rgb("#0A0A0E")), "steel": (rgb("#76808E"), rgb("#262A32")),
    "red": (rgb("#B0141C"), rgb("#33030A")), "purple": (rgb("#F2B33D"), rgb("#5A1E7A")),
    "night": (rgb("#3A1A66"), rgb("#07040F")), "grey": (rgb("#5C5E66"), rgb("#18181C")),
    "blue": (rgb("#2E4C9A"), rgb("#0A1230")),
}


def seg(t0, t1, k):
    return (t0, t1, C[k][0], C[k][1])


def T0(l, w, n=0, d=-0.05):
    return _W(l, w, n) + d


COLOR_SEGS = [seg(0.0, T0("mom", "Rewind"), "blood"),
              seg(T0("mom", "Rewind"), T0("born", "wins"), "amber"),
              seg(T0("born", "wins"), S("kid") - 0.1, "gold"),
              seg(S("kid") - 0.1, T0("kid", "Even"), "teal"),
              seg(T0("kid", "Even"), S("rise") - 0.1, "pink"),
              seg(S("rise") - 0.1, T0("rise", "Fame"), "sunset"),
              seg(T0("rise", "Fame"), S("shot") - 0.1, "gold"),
              seg(S("shot") - 0.1, T0("shot", "Five"), "black"),
              seg(T0("shot", "Five"), T0("shot", "He"), "blood"),
              seg(T0("shot", "He"), S("prison") - 0.1, "steel"),
              seg(S("prison") - 0.1, T0("prison", "his", 1), "steel"),
              seg(T0("prison", "his", 1), S("suge") - 0.1, "gold"),
              seg(S("suge") - 0.1, T0("suge", "Straight"), "red"),
              seg(T0("suge", "Straight"), S("eyez") - 0.1, "black"),
              seg(S("eyez") - 0.1, S("vegas") - 0.1, "purple"),
              seg(S("vegas") - 0.1, E("vegas") + 0.12, "night"),
              seg(E("vegas") + 0.12, S("legacy") - 0.1, "grey"),
              seg(S("legacy") - 0.1, T0("legacy", "jury"), "blue"),
              seg(T0("legacy", "jury"), T_END, "red"),
              seg(T_END, DUR + 2, "blood")]  # the loop: back to frame 0's sheet
BLUR_SEGS = []
TXT = dict(color="#FFFFFF", ink="#14141C")
GOLDT = dict(color="#FFD23F", ink="#3A1408")


def NX(l):
    return S(l) - 0.1


def build_items():
    it = []

    def main(st, t0, t1, x=540, y=MID, s=1.0, rot=0.0, enter="snap", exit="pop", sfx="pop", path=None, z=3,
             bob=1.0):
        it.append(It(st, t0, t1, x, y, s, rot, enter=enter, exit=exit, z=z, sfx=sfx, path=path, bob=bob))
        return it[-1]

    # 1 HOOK: frame 0 = Pac, chin up, bandana, on blood red. "five" -> the hit counter; "the next morning" -> the
    # courthouse, and he rolls in, bandaged, in a wheelchair.
    t_and = WD("hook", "and")
    words(it, [(0.03, "TUPAC GOT|SHOT 5 TIMES..."), (t_and, "...AND THE NEXT|MORNING?"),
               (WD("hook", "rolled"), "HE ROLLED|INTO COURT."), (WD("hook", "wheelchair") - 0.25, "IN A|WHEELCHAIR.")],
          NX("mom"), size=250, **TXT)
    main(PAC("defiant"), 0.0, t_and, 540, MID + 120, 1.45, enter="none", sfx=None, bob=0.0)
    t5 = WD("hook", "five")
    it.append(It(lambda t: COUNT5(min(5, 1 + int((t - t5) / 0.08))), t5, t_and, 540, 1500, 0.72, enter="pop",
                 exit="pop", z=5))
    for k in range(5):
        EXTRA_SFX.append((f"pop{k + 1}", t5 + 0.08 * k))
    FLASHES.extend([t5, t5 + 0.24])
    SHAKES.append((t5, 0.4, 12))
    main(COURT, t_and, NX("mom") + 0.04, 540, MID - 140, 0.85, sfx="pop")
    t_roll = WD("hook", "rolled")
    main(PAC_CHAIR("defiant"), t_and + 0.15, NX("mom") + 0.04, 540, MID + 270, 0.7, enter="none", sfx="swish", z=4,
         path=lambda t: {"x": 540 - 900 * (1 - ease_out(prog(t, t_and + 0.15, t_roll + 0.3))),
                         "rot": 0.03 * math.sin(t * 14) * (t < t_roll + 0.3)})
    for k, (x, y, r) in enumerate([(130, 760, -0.2), (950, 820, 0.2)]):
        it.append(It(CAMERA, WD("hook", "court") - 0.05 + 0.12 * k, NX("mom"), x, y, 0.5, r, enter="pop", exit="pop",
                     z=5, sfx=None))
        EXTRA_SFX.append(("click", WD("hook", "court") + 0.12 * k))
    FLASHES.append(WD("hook", "court") + 0.05)

    # 2 MOM: rewind to 1971: Afeni, a Black Panther, pregnant, facing hundreds of years; no lawyer: she defends herself
    t_rw = WD("mom", "Rewind")
    main(REWIND, t_rw - 0.05, WD("mom", "His"), 540, MID, 1.3, sfx=None,
         path=lambda t: {"rot": -0.6 * (1 - ease_out(prog(t, t_rw, t_rw + 0.5)))})
    EXTRA_SFX.append(("rewind", t_rw - 0.05))
    words(it, [(t_rw, "REWIND..."), (WD("mom", "Nineteen"), "1971."), (WD("mom", "His"), "HIS MOM,|AFENI..."),
               (WD("mom", "Black"), "A BLACK|PANTHER."), (WD("mom", "pregnant"), "PREGNANT..."),
               (WD("mom", "facing"), "FACING HUNDREDS|OF YEARS...")], WD("mom", "No"), size=250, **GOLDT)
    t_fc = WD("mom", "facing") + 0.1
    main(lambda t: AFENI("fierce", "fist") if t < t_fc else AFENI_BARS(slide_in(t, t_fc)),
         WD("mom", "His") - 0.05, WD("mom", "No"), 540, MID + 180, 1.08)
    EXTRA_SFX.append(("swish", t_fc))
    it.append(It(HEART, WD("mom", "pregnant"), WD("mom", "facing"), 540, MID + 520, 0.35, enter="pop", exit="pop", z=5,
                 sfx="sparkle"))
    words(it, [(WD("mom", "No"), "NO LAWYER..."), (WD("mom", "so"), "SO SHE DEFENDS|HERSELF.")], NX("born"), size=250,
          exit="pop", **TXT)
    main(CHAIR_X, WD("mom", "No") - 0.05, WD("mom", "so"), 540, MID, 1.3)
    main(AFENI("speak", "speak"), WD("mom", "so") - 0.05, WD("born", "wins") - 0.05, 540, MID + 20, 1.12)
    it.append(It(PODIUM, WD("mom", "so") + 0.1, WD("born", "wins") - 0.05, 540, MID + 400, 0.95, enter="slide_d",
                 exit="none", z=4, sfx="swish"))

    # 3 BORN: she WINS (gold) -> one month later -> Tupac is born
    t_win = WD("born", "wins")
    words(it, [(WD("born", "And"), "AND SHE..."), (t_win, "WINS!"), (WD("born", "One"), "ONE MONTH|LATER..."),
               (WD("born", "Tupac"), "TUPAC|IS BORN.")], NX("kid"), size=270, exit="pop", **GOLDT)
    main(AFENI("joy", "arms_up"), t_win - 0.05, WD("born", "One"), 540, MID + 130, 1.3, sfx="cheer")
    it.append(It(STAMP("NOT GUILTY"), t_win + 0.12, WD("born", "One"), 540, 1480, 0.72, -0.06, enter="drop",
                 exit="pop", z=5, sfx="ding"))
    SHAKES.append((t_win + 0.3, 0.25, 8))
    main(CAL("JUNE", "16", "1971"), WD("born", "One") - 0.05, WD("born", "Tupac") - 0.05, 540, MID + 30, 1.15,
         path=lambda t: {"rot": 0.05 * math.sin(t * 3)})
    main(BABY, WD("born", "Tupac") - 0.05, NX("kid") + 0.04, 540, MID + 40, 1.6, sfx="sparkle")
    for k, (x, y, r) in enumerate([(170, 830, -0.25), (910, 850, 0.25), (180, 1380, -0.1), (900, 1370, 0.15)]):
        it.append(It(HEART, WD("born", "Tupac") + 0.1 + 0.1 * k, NX("kid"), x, y, 0.38, r, enter="pop", exit="pop",
                     z=5, sfx=f"pop{k + 1}"))

    # 4 KID: broke, moving; Baltimore art school: acting, poetry... even ballet
    words(it, [(S("kid"), "BROKE..."), (WD("kid", "moving"), "MOVING AGAIN|AND AGAIN."),
               (WD("kid", "But"), "BUT IN|BALTIMORE..."), (WD("kid", "he"), "ART SCHOOL!"),
               (WD("kid", "Acting"), "ACTING."), (WD("kid", "Poetry"), "POETRY."), (WD("kid", "Even"), "EVEN|BALLET.")],
          NX("rise"), size=270, exit="pop", **TXT)
    main(BOXES, S("kid") - 0.1, WD("kid", "But"), 540, MID + 120, 1.25)
    for k, (wd, n, x, y, lab) in enumerate([("moving", 0, 250, 700, "NEW YORK"), ("again", 1, 830, 760, "MOVING..."),
                                             ("again", 1, 820, 1340, "AGAIN...")]):
        pass
    it.append(It(PIN("NEW YORK"), WD("kid", "moving"), WD("kid", "But"), 230, 720, 0.6, -0.1, enter="drop", exit="pop",
                 z=5, sfx="pop1"))
    it.append(It(PIN("HARLEM"), WD("kid", "again"), WD("kid", "But"), 850, 760, 0.6, 0.1, enter="drop", exit="pop",
                 z=5, sfx="pop3"))
    it.append(It(PIN("THE BRONX"), WD("kid", "again", 1), WD("kid", "But"), 840, 1380, 0.6, 0.08, enter="drop",
                 exit="pop", z=5, sfx="pop5"))
    main(PIN("BALTIMORE"), WD("kid", "But") - 0.05, WD("kid", "he") - 0.05, 540, MID, 1.5,
         path=lambda t: {"y": MID - 30 * abs(math.sin((t - WD("kid", "But")) * 6))})
    main(SCHOOL, WD("kid", "he") - 0.05, WD("kid", "Acting") - 0.05, 540, MID - 30, 1.2)
    it.append(It(TEEN("smile"), WD("kid", "art") , WD("kid", "Acting") - 0.05, 540, MID + 470, 0.6, enter="pop",
                 exit="pop", z=5, sfx="pop2"))
    main(MASKS, WD("kid", "Acting") - 0.05, WD("kid", "Poetry") - 0.05, 540, MID, 1.35,
         path=lambda t: {"rot": 0.08 * math.sin(t * 6)})
    main(NOTEBOOK, WD("kid", "Poetry") - 0.05, WD("kid", "Even") - 0.05, 540, MID, 1.25)
    t_bal = WD("kid", "Even")
    main(TEEN("smile", "ballet"), t_bal - 0.05, NX("rise") + 0.04, 540, MID + 230, 1.12, sfx="sparkle",
         path=lambda t: {"rot": 0.07 * math.sin((t - t_bal) * 7), "y": MID + 230 - 30 * abs(math.sin((t - t_bal) * 7))})
    it.append(It(SHOES, t_bal + 0.3, NX("rise"), 870, 1380, 0.6, 0.2, enter="pop", exit="pop", z=5, sfx="pop4"))

    # 5 RISE: California, backup dancer -> his own album, movies, FAME
    words(it, [(S("rise"), "CALIFORNIA."), (WD("rise", "starts"), "BACKUP|DANCER."),
               (WD("rise", "Then"), "THEN HIS|OWN ALBUM."), (WD("rise", "Movies"), "MOVIES."),
               (WD("rise", "Fame"), "FAME.")], NX("shot"), size=270, exit="pop", **GOLDT)
    main(PALM, S("rise") - 0.1, WD("rise", "starts") - 0.05, 540, MID + 20, 1.2,
         path=lambda t: {"rot": 0.04 * math.sin(t * 4)})
    t_dn = WD("rise", "starts")
    main(lambda t: PAC("smile", "tank", "arms_up" if int((t - t_dn) / 0.22) % 2 else "idle", "short"),
         t_dn - 0.05, WD("rise", "Then") - 0.05, 540, MID + 160, 1.25,
         path=lambda t: {"y": MID + 160 - 40 * abs(math.sin((t - t_dn) / 0.22 * math.pi))})
    t_alb = WD("rise", "Then")
    main(VINYL("2PACALYPSE|NOW"), t_alb - 0.05, WD("rise", "Movies") - 0.05, 540, MID + 40, 1.32,
         path=lambda t: {"rot": (t - t_alb) * 5})
    EXTRA_SFX.append(("scratch", WD("rise", "own")))
    main(CLAP, WD("rise", "Movies") - 0.05, WD("rise", "Fame") - 0.05, 540, MID, 1.4)
    t_fame = WD("rise", "Fame")
    main(PAC("sing", "tank", "mic"), t_fame - 0.05, NX("shot") + 0.04, 540, MID + 130, 1.4)
    for k, (x, y, r) in enumerate([(150, 700, -0.25), (930, 740, 0.25), (140, 1330, -0.1), (940, 1320, 0.1)]):
        it.append(It(CAMERA, t_fame + 0.05 + 0.09 * k, NX("shot"), x, y, 0.45, r, enter="pop", exit="pop", z=5))
        EXTRA_SFX.append(("click", t_fame + 0.05 + 0.09 * k))
    FLASHES.extend([t_fame + 0.1, t_fame + 0.3])

    # 6 SHOT: 1994, a New York studio. FIVE BULLETS (counter, red, shake, silence). He survives... in court next morning
    words(it, [(S("shot"), "1994."), (WD("shot", "A"), "A NEW YORK|STUDIO."), (WD("shot", "Five"), "FIVE|BULLETS."),
               (WD("shot", "He"), "HE SURVIVES..."), (WD("shot", "and"), "...AND THE NEXT|MORNING..."),
               (WD("shot", "hes"), "HE'S IN COURT.")], NX("prison"), size=260, exit="pop", **TXT)
    main(CAL("NOV", "30", "1994"), S("shot") - 0.1, WD("shot", "A") - 0.05, 540, MID + 30, 1.15)
    main(STUDIO, WD("shot", "A") - 0.05, WD("shot", "Five") - 0.05, 540, MID + 20, 1.2)
    t_five = WD("shot", "Five")
    main(lambda t: COUNT5(min(5, 1 + int((t - t_five) / 0.1))), t_five - 0.05, WD("shot", "He") - 0.05, 540, MID, 1.3,
         sfx=None)
    for k in range(5):
        EXTRA_SFX.append((f"pop{5 - k}", t_five + 0.1 * k))
    FLASHES.append(t_five)
    SHAKES.append((t_five, 0.5, 14))
    t_he = WD("shot", "He")
    main(lambda t: MONITOR(round(((t - t_he) * 0.9) % 1.0, 2)), t_he - 0.05, WD("shot", "and") - 0.05, 540, MID, 1.35,
         sfx="beep")
    EXTRA_SFX.append(("heartbeat", t_he + 0.1))
    t_crt = WD("shot", "and")
    main(COURT, t_crt - 0.05, NX("prison") + 0.04, 540, MID - 140, 0.85)
    it.append(It(PAC_CHAIR("defiant"), t_crt + 0.1, NX("prison"), 540, MID + 270, 0.7, enter="slide_l", exit="none",
                 z=4, sfx="swish"))

    # 7 PRISON: behind bars -> from his cell, his album hits #1 (gold) -> FIRST EVER
    t_cell = WD("prison", "But")
    words(it, [(S("prison"), "SENT TO|PRISON."), (t_cell, "BUT FROM|HIS CELL..."),
               (WD("prison", "his", 1), "HIS ALBUM|HITS #1!"), (WD("prison", "Nobody"), "NOBODY HAD|EVER DONE THAT.")],
          NX("suge"), size=250, exit="pop", **GOLDT)
    t_pr = S("prison")
    main(lambda t: PAC_CELL("sad" if t < t_cell else "up", "prison", slide_in(t, t_pr)), t_pr - 0.1,
         WD("prison", "his", 1) - 0.05, 540, MID + 190, 1.02)
    EXTRA_SFX.append(("swish", t_pr))
    t_one = WD("prison", "his", 1)
    main(CHART, t_one - 0.05, NX("suge") + 0.04, 540, MID + 30, 1.1, sfx="ding")
    EXTRA_SFX.append(("sparkle", WD("prison", "one")))
    it.append(It(STAMP("FIRST EVER"), WD("prison", "Nobody"), NX("suge"), 540, 1420, 0.78, -0.08, enter="drop",
                 exit="pop", z=5, sfx="ding"))
    SHAKES.append((WD("prison", "Nobody") + 0.18, 0.25, 8))

    # 8 SUGE: Suge Knight, $1.4 million -> Tupac walks out -> straight to Death Row
    t_out = WD("suge", "Tupac")
    words(it, [(WD("suge", "Suge"), "SUGE KNIGHT..."), (WD("suge", "puts"), "PUTS UP|$1.4 MILLION..."),
               (t_out, "TUPAC|WALKS OUT."), (WD("suge", "Straight"), "STRAIGHT TO|DEATH ROW.")], NX("eyez"),
          size=250, exit="pop", **TXT)
    main(SUGE, S("suge") - 0.1, WD("suge", "one") - 0.05, 540, MID + 120, 1.2,
         path=lambda t: {"rot": 0.03 * math.sin(t * 4)})
    main(CASH, WD("suge", "one") - 0.05, t_out - 0.05, 540, MID, 1.3, sfx="ding")
    EXTRA_SFX.append(("sparkle", WD("suge", "million")))
    main(lambda t: PAC_CELL("smirk", "jacket", -1150 * ease_in(prog(t, t_out + 0.1, t_out + 0.5))), t_out - 0.05,
         WD("suge", "Straight") - 0.05, 540, MID + 190, 1.02,
         path=lambda t: {"s": 1.02 + 0.12 * smooth(prog(t, t_out + 0.3, t_out + 1.0))})
    EXTRA_SFX.append(("swish", t_out + 0.1))
    main(SIGN, WD("suge", "Straight") - 0.05, NX("eyez") + 0.04, 540, MID + 40, 1.25,
         path=lambda t: {"rot": 0.06 * math.sin(t * 3)})

    # 9 EYEZ: the double album -> on top of the world
    t_top = WD("eyez", "Hes")
    words(it, [(S("eyez"), "ALL EYEZ|ON ME."), (WD("eyez", "Hip"), "HIP HOP'S FIRST|SOLO DOUBLE ALBUM."),
               (t_top, "ON TOP OF|THE WORLD.")], NX("vegas"), size=240, exit="pop", **GOLDT)
    main(DOUBLE, S("eyez") - 0.1, t_top - 0.05, 540, MID + 50, 1.12)
    EXTRA_SFX.append(("scratch", S("eyez") + 0.05))
    main(GLOBE, t_top - 0.05, NX("vegas") + 0.04, 540, MID + 330, 1.15,
         path=lambda t: {"rot": (t - t_top) * 0.6})
    it.append(It(PAC("smile", "jacket", "arms_up"), t_top + 0.05, NX("vegas"), 540, MID - 60, 0.95, enter="drop",
                 exit="none", z=4, sfx="cheer"))

    # 10 VEGAS: Sept 7, 1996 (night) -> neon -> the light turns RED -> a white Cadillac pulls up... (flash, silence)
    t_red = WD("vegas", "A")
    words(it, [(S("vegas"), "SEPT. 7,|1996."), (WD("vegas", "Las"), "LAS VEGAS."), (t_red, "A RED LIGHT..."),
               (WD("vegas", "A", 1), "A WHITE CADILLAC|PULLS UP...")], E("vegas") + 0.12, size=250, exit="none",
          **TXT)
    main(CAL("SEPT", "7", "1996"), S("vegas") - 0.1, WD("vegas", "Las") - 0.05, 540, MID + 30, 1.15)
    main(lambda t: NEON(1.0 if int(t * 5) % 2 else 0.0), WD("vegas", "Las") - 0.05, t_red - 0.05, 540, MID, 1.25)
    t_r = WD("vegas", "red")
    main(lambda t: LIGHT("green" if t < t_r - 0.3 else "yellow" if t < t_r else "red"), t_red - 0.05,
         WD("vegas", "A", 1) - 0.05, 540, MID + 20, 1.1, sfx=None)
    EXTRA_SFX.append(("click", t_r))
    t_car = WD("vegas", "A", 1)
    main(LIGHT("red"), t_car - 0.05, E("vegas") + 0.12, 860, MID - 200, 0.7, sfx=None, enter="none")
    it.append(It(CAR, t_car, E("vegas") + 0.12, 470, MID + 330, 0.95, enter="none", exit="none", z=4,
                 path=lambda t: {"x": 470 + 1300 * (1 - ease_out(prog(t, t_car, t_car + 0.9)))}))
    FLASHES.append(E("vegas") + 0.12)

    # 11 DEATH: six days later (the calendar runs 7 -> 13) -> gone (candle, portrait) -> he was 25
    t_six = S("death")
    words(it, [(t_six, "SIX DAYS|LATER..."), (WD("death", "Tupac"), "TUPAC|IS GONE."), (WD("death", "He"), "HE WAS 25.")],
          NX("legacy"), size=260, exit="pop", **TXT)
    main(lambda t: CAL("SEPT", str(min(13, 7 + int(max(0.0, t - t_six) / 0.08))), "1996"), E("vegas") + 0.12,
         WD("death", "Tupac") - 0.05, 540, MID, 1.3, sfx=None, enter="none")
    for k in range(6):
        EXTRA_SFX.append(("click", t_six + 0.08 * (k + 1)))
    main(FRAME, WD("death", "Tupac") - 0.05, NX("legacy") + 0.04, 540, MID - 40, 0.9, sfx=None,
         path=lambda t: {"s": 0.9 + 0.06 * smooth(prog(t, WD("death", "Tupac"), NX("legacy")))})
    it.append(It(lambda t: AS(("candle", round(math.sin(t * 9), 1)), 480, 580,
                              lambda c, f=round(math.sin(t * 9), 1): (c.translate(0, -25), G.draw_candle(c, f))),
                 WD("death", "Tupac") + 0.15, NX("legacy"), 540, MID + 430, 0.66, enter="pop", exit="none", z=4))

    # 12 LEGACY: he wasn't done: more albums after death (stack grows 1 -> 7) than alive (5); 30 years later: GUILTY
    t_more = WD("legacy", "More")
    t_al = WD("legacy", "alive")
    words(it, [(S("legacy"), "BUT HE|WASN'T DONE."), (t_more, "MORE ALBUMS|AFTER DEATH..."), (t_al, "...THAN ALIVE."),
               (WD("legacy", "thirty"), "30 YEARS|LATER..."), (WD("legacy", "jury"), "A JURY|CONVICTS A MAN.")],
          T_END + 0.03, size=250, exit="pop", **GOLDT)
    t_dn2 = S("legacy")
    main(VINYL("NEW|MUSIC", "#FFD23F"), t_dn2 - 0.1, t_more - 0.05, 540, MID, 1.45, sfx="sparkle",
         path=lambda t: {"rot": (t - t_dn2) * 4, "s": 1.45 * (1 + 0.05 * math.sin((t - t_dn2) * 9))})
    main(lambda t: STACK(max(1, min(7, 1 + int((t - t_more) / 0.16))), "AFTER"), t_more - 0.05,
         WD("legacy", "thirty") - 0.05, 810, MID + 40, 1.3)
    for k in range(6):
        EXTRA_SFX.append((f"pop{k + 1}", t_more + 0.16 * (k + 1)))
    it.append(It(STACK(5, "ALIVE"), t_al - 0.05, WD("legacy", "thirty") - 0.05, 270, MID + 40, 1.3, enter="pop",
                 exit="none", z=4, sfx="pop"))
    main(CAL("AUG", "31", "2026"), WD("legacy", "thirty") - 0.05, WD("legacy", "jury") - 0.05, 540, MID + 30, 1.15)
    t_j = WD("legacy", "jury")
    main(BLOCK, t_j - 0.05, T_END + 0.04, 470, MID + 260, 1.2, sfx=None)
    it.append(It(GAVEL, t_j, T_END, 640, MID + 20, 1.2, enter="pop", exit="pop", z=4,
                 path=lambda t: {"rot": -0.15 - 0.95 * ease_in(prog(t, t_j + 0.3, t_j + 0.5))}))
    EXTRA_SFX.append(("click", t_j + 0.5))
    it.append(It(STAMP("GUILTY"), WD("legacy", "convicted"), T_END, 540, 1420, 0.9, -0.07, enter="drop", exit="pop",
                 z=5, sfx="ding"))
    SHAKES.append((t_j + 0.5, 0.3, 10))

    # 13 END: back to him, frame 0's look: the quote; the bulb (spark) pops above; ends on frame 0 exactly
    words(it, [(T_END + 0.1, "HE ONCE SAID:"), (WD("end", "Im"), "\"I'M NOT GONNA|CHANGE THE WORLD...\""),
               (WD("end", "but"), "\"BUT I'LL SPARK|THE BRAIN THAT WILL.\"")], T_LAST - 0.12, size=210, exit="pop",
          **GOLDT)
    t_sp = WD("end", "spark")
    main(lambda t: PAC("calm" if t < T_LAST - 0.45 else "defiant"), T_END - 0.1, DUR + 1, 540, MID + 120, 1.45,
         enter="snap", exit="none", bob=0.0,  # a slow push in on the quote that eases back to frame 0's framing
         path=lambda t: {"s": 1.45 * (1 + 0.1 * math.sin(math.pi * smooth(prog(t, T_END, T_LAST - 0.25))))})
    it.append(It(BULB(1.0), t_sp - 0.05, T_LAST - 0.15, 850, 640, 0.42, 0.15, enter="pop", exit="pop", z=5,
                 sfx="sparkle", path=lambda t: {"rot": 0.15 + 0.06 * math.sin(t * 8)}))
    for k, (x, y) in enumerate([(160, 700), (930, 1000), (170, 1250)]):
        it.append(It(STAR, t_sp + 0.15 + 0.1 * k, T_LAST - 0.15, x, y, 0.45, enter="pop", exit="pop", z=5,
                     sfx=f"pop{k + 3}", path=lambda t, k=k: {"rot": t * (1.5 + k)}))

    for i in it:  # every face/picture stays crisp (no blur in this video)
        i.sharp = True

    # no empty frames between main pictures: the old one holds until the new one has popped in
    mains = sorted([i for i in it if i.z == 3], key=lambda i: i.t0)
    for a0 in mains:
        if a0.exit != "pop":
            continue
        nxt = [b2 for b2 in mains if b2 is not a0 and a0.t1 - 0.4 <= b2.t0 <= a0.t1 + 0.4]
        if nxt:
            b0 = min(nxt, key=lambda b2: b2.t0)
            a0.t1, a0.exit = b0.t0, "none"
            if b0.enter == "pop":
                b0.enter = "snap"
    # the endless canvas: every main picture is a shot at its own spot; the camera glides between them
    shots = []
    for m in sorted([i for i in it if i.z == 3], key=lambda i: i.t0):
        if m.t0 >= T_END - 0.2:
            break
        if not shots or m.t0 - shots[-1] > 0.15:
            shots.append(m.t0)
    shots.append(T_END - 0.1)
    SHOT_T[:] = shots
    for i in it:
        if i.z == 9 or getattr(i, "noshot", False):
            continue
        k = max(0, sum(1 for st in shots if st <= i.t0 + 0.05) - 1)
        i.shot = k
        if k + 1 < len(shots):
            nxt = shots[k + 1]
            if nxt - 0.5 <= i.t1 <= nxt + 0.6 and not getattr(i, "pop_out", False):
                i.t1, i.exit = nxt - PAN_LEAD + PAN + 0.05, "none"
        if i.z == 3 and k > 0 and abs(i.t0 - shots[k]) < 0.06:
            i.t0, i.enter = i.t0 - PAN_LEAD + 0.06, "pop"
    it.sort(key=lambda i: i.z)
    return it


WHIPS = []  # v7: the camera glides across the canvas instead
SHOT_T = []
PAN, PAN_LEAD = 0.34, 0.14
STEP_X, STEP_Y = 1300, 460


def canvas_spot(k):
    """Shot k's spot on the canvas: a winding path to the right, gently up and down."""
    return k * STEP_X, (STEP_Y if k % 2 else 0) - (STEP_Y if k % 4 == 3 else 0) * 2


def cam_pos(t):
    """Camera position on the canvas: holds on a shot, then glides (ease in-out) to the next one."""
    x, y = canvas_spot(0)
    for k in range(1, len(SHOT_T)):
        a0 = SHOT_T[k] - PAN_LEAD
        if t < a0:
            break
        u = smooth(prog(t, a0, a0 + PAN))
        nx, ny = canvas_spot(k)
        x, y = lerp(x, nx, u), lerp(y, ny, u)
    return x, y


def canvas_off(k, t):
    px, py = canvas_spot(k)
    cx_, cy_ = cam_pos(t)
    return px - cx_, py - cy_
WHIP = 0.13
ITEMS = build_items()


def whip(t):
    """Whip-pan between sections: the old shot flies out to the left, the new one flies in from the right."""
    for tw in WHIPS:
        if tw - WHIP <= t < tw:
            u = prog(t, tw - WHIP, tw)
            return -1250 * ease_in(u), -1250 * 2 * u / (WHIP * 30)
        if tw <= t < tw + WHIP:
            u = prog(t, tw, tw + WHIP)
            return 1250 * (1 - ease_out(u)), -1250 * 2 * (1 - u) / (WHIP * 30)
    return 0.0, 0.0


_W = WD
CUTS = sorted({S(l) for l in LN} | {round(i.t0, 2) for i in ITEMS if i.z == 3 and i.t0 > 0})

# soft zoom punches on the stressed words, light shakes on the hits
PUNCHES = [(0.12, 0.08), (_W("hook", "five"), 0.15), (_W("hook", "rolled"), 0.06), (_W("hook", "wheelchair"), 0.1),
           (_W("born", "wins"), 0.15), (_W("born", "Tupac"), 0.06), (_W("kid", "Even"), 0.1), (_W("rise", "Fame"), 0.12),
           (_W("shot", "Five"), 0.2), (_W("shot", "hes"), 0.06), (_W("prison", "one"), 0.12),
           (_W("suge", "million"), 0.08), (_W("suge", "Death"), 0.1), (_W("eyez", "top"), 0.1),
           (_W("vegas", "red"), 0.12), (_W("death", "gone"), 0.06), (_W("legacy", "alive"), 0.1),
           (_W("legacy", "jury"), 0.12), (_W("end", "spark"), 0.1)]


_GRID = None


CELL = 128  # reference grid: ~1/8 of the frame width, lines ~25 grey levels below the paper
DRIFT = (170, 230)  # px/s (refs: the paper never stops moving)


def grid():
    global _GRID
    if _GRID is None:
        n = 3600
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, n, n)
        c = cairo.Context(s)
        c.set_source_rgb(0.905, 0.925, 0.945)
        c.paint()
        for k in range(0, n, CELL // 4):
            major = k % CELL == 0
            c.set_source_rgba(0.70, 0.76, 0.84, 0.95 if major else 0.28)
            c.set_line_width(3.4 if major else 1.4)
            c.move_to(k, 0)
            c.line_to(k, n)
            c.move_to(0, k)
            c.line_to(n, k)
            c.stroke()
        _GRID = s
    return _GRID


def bg_angle(t):
    """The paper turns a little at every cut (Riggy-style 'camera' bumps)."""
    idx = sum(1 for c in CUTS if c <= t)
    base = [-0.62, 0.48, -0.3, 0.7, -0.5, 0.36, -0.72, 0.55, -0.4, 0.66, -0.58, 0.3, -0.68, 0.45, -0.35]
    a_now = base[idx % len(base)]
    a_prev = base[(idx - 1) % len(base)]
    tc = CUTS[idx - 1] if idx else 0
    k = ease_out(prog(t, tc, tc + 0.35))
    sway = 0.07 * math.sin(t * 0.9) + 0.03 * math.sin(t * 2.3)
    return (lerp(a_prev, a_now, k) if idx else a_now) + sway, idx


def draw_bg(cx, t):
    a, idx = bg_angle(t)
    cx.save()
    cx.translate(W / 2, H / 2)
    m = cairo.Matrix(1.0, 0.0, -0.18 * math.sin(a * 3), 0.82, 0, 0)  # mild skew = perspective feel
    cx.transform(m)
    cx.rotate(a)
    cx.scale(1.0 + 0.03 * math.sin(t * 0.35), 1.0 + 0.03 * math.sin(t * 0.35))  # slow camera breathing
    gx, gy = cam_pos(t)
    ux, uy = -gx * math.cos(-a) + gy * math.sin(-a), -gx * math.sin(-a) - gy * math.cos(-a)
    cx.translate(-1800 + (t * DRIFT[0] + ux / 0.9) % CELL, -1800 + (t * DRIFT[1] + uy / 0.82) % CELL)  # scrolls with the camera
    cx.set_source_surface(grid(), 0, 0)
    cx.paint()
    cx.restore()
    g = cairo.RadialGradient(W / 2, H / 2, 500, W / 2, H / 2, 1250)
    g.add_color_stop_rgba(0, 1, 1, 1, 0)
    g.add_color_stop_rgba(1, 0.55, 0.62, 0.72, 0.35)
    cx.set_source(g)
    cx.paint()


def _torn_edge(y, seed, n=28):
    """Jagged horizontal paper-tear line at height y."""
    pts = []
    for i in range(n + 1):
        x = -40 + i * (W + 80) / n
        pts.append((x, y + 26 * noise1(i * 0.9, seed) + 12 * noise1(i * 3.1, seed + 5)))
    return pts


def draw_color(cx, t, seg):
    t0, t1, top, bot = seg
    if not (t0 <= t < t1 + TEAR):
        return
    # entering: sheet slides down from the top; leaving: it is ripped away top-down
    if t < t0 + TEAR and t0 > 0:
        y_edge, keep_above = lerp(-60, H + 60, ease_out(prog(t, t0, t0 + TEAR))), True
    elif t >= t1:
        y_edge, keep_above = lerp(-60, H + 60, ease_in(prog(t, t1, t1 + TEAR))), False
    else:
        y_edge, keep_above = None, True
    seed = int(t0 * 10) % 97
    cx.save()
    if y_edge is not None:
        pts = _torn_edge(y_edge, seed)
        cx.move_to(-40, -100 if keep_above else H + 100)
        for p in pts:
            cx.line_to(*p)
        cx.line_to(W + 40, -100 if keep_above else H + 100)
        cx.close_path()
        cx.clip()
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *top)
    g.add_color_stop_rgb(1, *bot)
    cx.set_source(g)
    cx.paint()
    cx.save()  # faint grid on the coloured sheet
    a, _ = bg_angle(t)
    cx.translate(W / 2, H / 2)
    cx.rotate(a)
    gx, gy = cam_pos(t)
    cx.translate((t * DRIFT[0] - gx * math.cos(a) - gy * math.sin(a)) % CELL,
                 (t * DRIFT[1] + gx * math.sin(a) - gy * math.cos(a)) % CELL)
    for k in range(-1800, 1800, CELL):  # darker grid lines on the colour, as on the reference covers
        cx.move_to(k, -1800)
        cx.line_to(k, 1800)
        cx.move_to(-1800, k)
        cx.line_to(1800, k)
    cx.set_source_rgba(0.02, 0.05, 0.2, 0.2)
    cx.set_line_width(4)
    cx.stroke()
    cx.restore()
    cx.restore()
    if y_edge is not None:  # white fibrous torn edge + shadow
        pts = _torn_edge(y_edge, seed)
        for off, col, lw in ((10, (0.2, 0.25, 0.33, 0.25), 30), (0, (1, 1, 1, 1), 22), (0, (0.93, 0.94, 0.96, 1), 8)):
            cx.new_path()
            for i, (x, y) in enumerate(pts):
                (cx.move_to if i == 0 else cx.line_to)(x, y + off + (6 if keep_above else -6))
            cx.set_source_rgba(*col)
            cx.set_line_width(lw)
            cx.set_line_join(cairo.LINE_JOIN_ROUND)
            cx.stroke()



def camera(t):
    """v7: one continuous camera, never reset at a cut: a slow breathing zoom and sway, a little lean into each glide,
    soft zoom punches on the key words. The ending eases into a calm, still push."""
    z = 1.05 + 0.035 * math.sin(t * 0.7)
    rot = 0.018 * math.sin(t * 0.55)
    px, py = 0.0, 0.0
    for k in range(1, len(SHOT_T)):  # lean (tilt + slight zoom-out) while gliding to the next shot
        a0 = SHOT_T[k] - PAN_LEAD
        if a0 <= t < a0 + PAN:
            q = math.sin(math.pi * prog(t, a0, a0 + PAN))
            z *= 1 - 0.06 * q
            rot += (0.025 if k % 2 else -0.025) * q
    for tp, amp in PUNCHES:
        if tp - 0.08 <= t < tp + 0.45:  # smooth in and out, no snap
            u = (t - tp + 0.08) / 0.53
            z *= 1 + amp * 0.8 * math.sin(math.pi * u) ** 2
    return z, rot, px, py  # no calm ending: the video loops



def _blur(surf, r):
    """Gaussian blur of a cairo surface (half resolution for speed)."""
    surf.flush()
    im = Image.frombuffer("RGBA", (W, H), bytes(surf.get_data()), "raw", "RGBA", 0, 1)  # premultiplied BGRA bytes
    im = im.resize((W // 2, H // 2), Image.BILINEAR).filter(ImageFilter.GaussianBlur(r / 2)).resize((W, H),
                                                                                                   Image.BILINEAR)
    return cairo.ImageSurface.create_for_data(bytearray(im.tobytes()), cairo.FORMAT_ARGB32, W, H)


def frame(t):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cx = cairo.Context(s)
    draw_bg(cx, t)
    for seg in COLOR_SEGS:
        draw_color(cx, t, seg)
    r = blur_r(t)
    if r > 0.4:  # glasses off: the world (background + every picture that is not him) goes blurry
        _draw_items(cx, t, False)
        s = _blur(s, r)
        cx = cairo.Context(s)
        _draw_items(cx, t, True)
    else:
        _draw_items(cx, t, None)
    s.flush()
    for tf in FLASHES:  # camera flash: white burst, fast fade
        if tf <= t < tf + 0.3:
            cx = cairo.Context(s)
            cx.set_source_rgba(1, 1, 1, 0.85 * (1 - prog(t, tf, tf + 0.3)) ** 2)
            cx.paint()
            s.flush()
    if t > T_LAST - LOOP_X and t > 1.0:
        u = smooth(prog(t, T_LAST - LOOP_X, T_LAST))
        cx = cairo.Context(s)
        cx.set_source_surface(_first_frame(), 0, 0)
        cx.paint_with_alpha(u)
        s.flush()
    return s


_FIRST = []


def _first_frame():
    if not _FIRST:
        _FIRST.append(frame(0.0))
    return _FIRST[0]


def _draw_items(cx, t, want_sharp=None):
    cx.save()
    z, rot, px, py = camera(t)
    cx.translate(W / 2 + px, H / 2 + py)
    cx.rotate(rot)
    cx.scale(z, z)
    cx.translate(-W / 2, -H / 2)
    for t0, d, amp in SHAKES:
        if t0 <= t < t0 + d:
            k = (1 - (t - t0) / d) * amp
            cx.translate(k * noise1(t * 40, 21), k * noise1(t * 40, 22))
    for i in ITEMS:
        if want_sharp is None or bool(getattr(i, "sharp", False)) == want_sharp:
            i.draw(cx, t)
    cx.restore()


def sfx_events():
    ev = [(i.sfx, round(max(0.0, i.t0), 3)) for i in ITEMS if i.sfx]
    ev += [(i.sfx_out, round(i.t1 - i.eout, 3)) for i in ITEMS if i.sfx_out]
    ev += [(n, round(t, 3)) for n, t in EXTRA_SFX]
    return sorted(ev, key=lambda e: e[1])


def _render(n):
    return bytes(frame(n / FPS).get_data())


def video():
    from multiprocessing import Pool
    n = int(math.ceil(DUR * FPS))
    out = os.path.join(BUILD, "video_silent.mp4")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "16",
                          "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    with Pool(os.cpu_count()) as pool:
        for k, buf in enumerate(pool.imap(_render, range(n), chunksize=4)):
            p.stdin.write(buf)
            if k % 150 == 0:
                print(f"  frame {k}/{n}", flush=True)
    p.stdin.close()
    p.wait()
    json.dump(sfx_events(), open(os.path.join(BUILD, "sfx.json"), "w"), indent=0)
    print(out, n, "frames")




if __name__ == "__main__":
    if sys.argv[1] == "still":
        for a in sys.argv[2:]:
            frame(float(a)).write_to_png(os.path.join(BUILD, f"still_{float(a):05.2f}.png"))
    elif sys.argv[1] == "sheet":
        from PIL import Image
        ts = [x / 2 for x in range(int(DUR * 2))]
        tiles = []
        for t in ts:
            im = Image.frombuffer("RGBA", (W, H), bytes(frame(t).get_data()), "raw", "BGRA", 0, 1)
            tiles.append(im.convert("RGB").resize((216, 384)))
        cols = 10
        rows = (len(tiles) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * 216, rows * 384), "black")
        for k, im in enumerate(tiles):
            sheet.paste(im, ((k % cols) * 216, (k // cols) * 384))
        sheet.save(os.path.join(BUILD, "sheet.jpg"), quality=85)
    elif sys.argv[1] == "video":
        video()

