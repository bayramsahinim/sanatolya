"""Shot list + frame renderer for the Owen & Mzee short (1080x1920, 30 fps).

Real photos where they exist under a free licence (the real Mzee at Haller Park, hippo families, the Kenyan
ocean; sources: assets/img/owen/SOURCES.txt). Owen's own photos are copyrighted, so the scenes of the two
together are our drawings (episodes/owen_mzee/art.py). Beats are keyed to narration words
(build/owen_mzee/timing.json).

usage: python -m episodes.owen_mzee.render still 3.2 [5.0 ...]
       python -m episodes.owen_mzee.render sheet
       python -m episodes.owen_mzee.render video
"""
import json
import math
import os
import random
import subprocess
import sys

import numpy as np
from PIL import Image
import cairo

from cinecode.core import hexc, rrect, src
from cinecode.core import back_out, ease_in, ease_io, ease_out, lerp, noise1, prog, smooth
from episodes.ancestry_en.people import Expr
from episodes.first_emoji import art as F
from episodes.jeans_pocket import art as A
from episodes.astra_game import art as X  # star shape only
from episodes.owen_mzee import art as O
from cinecode.core import fs

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUILD = os.path.join(ROOT, "build", "owen_mzee")
W, H, FPS = 1080, 1920, 30
TM = json.load(open(os.path.join(BUILD, "timing.json")))
HOLD = 1.2  # the last picture stays a moment after "who you find."
DUR = TM["duration"] + HOLD
LN = TM["lines"]


def S(l):
    return LN[l]["start"]


def E(l):
    return LN[l]["end"]


def w(l, i):
    return LN[l]["words"][i][1]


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
        if getattr(self.st, "is_jn", False):  # Just Needy is never a statue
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


def T(txt, size=150, color="#FFD23F", ink="#3A1408", tilt=0.0):
    return A.text_sticker(txt, size, color, ink, tilt)


L = A.Look


# ------------------------------------------------------------------ stickers
IMG = os.path.join(ROOT, "assets", "img", "owen")  # sources + licences: assets/img/owen/SOURCES.txt


def PH(key, fname, width, border=14, box=None):
    """Real photo as a die-cut sticker."""
    return F.photo_color(("ow", key), os.path.join(IMG, fname), width=width, border=border, box=box)


MZEE_PH = PH("mzee", "cut/mzee_oval.png", 820)            # the real Mzee, Haller Park (B. Dupont, CC BY-SA 2.0)
MZEE_PH_S = PH("mzee_s", "cut/mzee_oval.png", 560)
FAMILY_PH = PH("family", "cut/family_oval.png", 900)       # hippo family in the water (P. Singh, CC BY-SA 4.0)
MOTHER_PH = PH("mother", "cut/mother_baby_oval.png", 860)              # mother + baby hippo (F. Wouters, CC BY 2.0)
MOTHER_PH_S = PH("mother_s", "cut/mother_baby_oval.png", 540)
BABY_PH = PH("baby", "cut/baby_on_adult.png", 880)                # baby resting on an adult (F. Wouters, CC BY 2.0)
HISS_PH = PH("hiss", "cut/aldabra_hiss.png", 600)                # an Aldabra tortoise, mouth open (N. Nagel, CC BY-SA 4.0)
FAMILY_PH_S = PH("family_s", "cut/family_oval.png", 640)
OWEN_REAL = PH("owen_real", "cut/owen_real_haller.png", 900)   # the real Owen (D. Urbanska)
OWEN_REAL_S = PH("owen_real_s", "cut/owen_real_haller.png", 600)
SWIM_PH = PH("swim", "cut/swim_oval.png", 900)       # hippo swimming, Haller Park
TORT_PH = PH("tort", "cut/haller_tortoise.png", 900)     # giant tortoise resting, Haller Park
PARK_PH = PH("park", "cut/haller_park.png", 860)        # Haller Park: hippo + buffalo
HIPPO_EAT = PH("hippo_eat", "cut/hippo_eating.png", 700)  # a hippo munching grass (F. Wouters, CC BY 2.0)
MZEE_HEAD = PH("mzee_head", "cut/mzee_head_oval.png", 760)  # close-up: Mzee's face
EXTRA_PH = {}
CREDITS = {id(MZEE_PH): "Photo: Bernard Dupont / CC BY-SA 2.0", id(MZEE_PH_S): "Photo: Bernard Dupont / CC BY-SA 2.0",
           id(FAMILY_PH): "Photo: Prabhmeet Singh / CC BY-SA 4.0",
           id(FAMILY_PH_S): "Photo: Prabhmeet Singh / CC BY-SA 4.0",
           id(MOTHER_PH): "Photo: Frank Wouters / CC BY 2.0", id(MOTHER_PH_S): "Photo: Frank Wouters / CC BY 2.0",
           id(OWEN_REAL): "Photo: Doreen Urbanska / CC BY-SA 4.0",
           id(OWEN_REAL_S): "Photo: Doreen Urbanska / CC BY-SA 4.0",
           id(SWIM_PH): "Photo: Inmotion Inc / CC BY-SA 4.0", id(TORT_PH): "Photo: Inmotion Inc / CC BY-SA 4.0",
           id(PARK_PH): "Photo: Inmotion Inc / CC BY-SA 4.0",
           id(MZEE_HEAD): "Photo: Bernard Dupont / CC BY-SA 2.0",
           id(HIPPO_EAT): "Photo: Frank Wouters / CC BY 2.0",
           id(BABY_PH): "Photo: Frank Wouters / CC BY 2.0", id(HISS_PH): "Photo: Norbert Nagel / CC BY-SA 4.0"}


def AS(key, w_, h_, fn):
    return A.sticker(("om",) + (key if isinstance(key, tuple) else (key,)), w_, h_, fn)


def OWEN(mood="happy", flip=1, **kw):
    return AS(("owen", mood, flip, tuple(sorted(kw.items()))), 620, 440,
              lambda c: (c.scale(0.95 * flip, 0.95), c.translate(-15, -10), O.draw_owen(c, mood, **kw)))


def MZEE(mood="calm", flip=1, **kw):
    return AS(("mzee", mood, flip, tuple(sorted(kw.items()))), 640, 420,
              lambda c: (c.scale(0.95 * flip, 0.95), c.translate(40, 0), O.draw_mzee(c, mood, **kw)))


def RUN_OWEN(t0):
    """Owen trotting (legs cycle)."""
    def get(t):
        ph = round(((t - t0) * 14) % (2 * math.pi), 1)
        return OWEN("happy", legs=ph)
    return get


def WALK_MZEE(t0, mood="grumpy"):
    def get(t):
        ph = round(((t - t0) * 6) % (2 * math.pi), 1)
        return MZEE(mood, legs=ph, look=(-0.8, 0.0))
    return get


def FOLLOW(t0):
    def get(t):
        ph = round(((t - t0) * 7) % (2 * math.pi), 1)
        return AS(("follow", ph), 960, 480, lambda c: O.draw_follow(c, ph))
    return get


SLEEP = AS("sleep", 960, 460, O.draw_sleep)
LICK = AS("lick", 960, 460, O.draw_lick)
GUARD = AS("guard", 960, 480, O.draw_guard)
SWIM = AS("swim", 960, 460, O.draw_swim)
EAT = AS("eat", 960, 440, O.draw_eat)
FLAG = AS("flag", 380, 260, O.draw_kenya_flag)
HEART = AS("heart", 260, 240, lambda c: O.draw_heart(c, 95))


def _broken(c):
    O.draw_heart(c, 95)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.move_to(-8, -70)
    for x, y in ((14, -30), (-12, 0), (12, 34), (-4, 70)):
        c.line_to(x, y)
    c.set_source_rgb(0.23, 0.04, 0.04)
    c.set_line_width(16)
    c.stroke_preserve()
    c.set_source_rgb(1, 1, 1)
    c.set_line_width(7)
    c.stroke()


def _qcard(c):
    rrect(c, -120, -150, 240, 300, 36)
    c.set_source_rgb(0.07, 0.07, 0.09)
    c.fill()
    A._font(c, 230)
    e = c.text_extents("?")
    c.move_to(-e.x_advance / 2, 80)
    c.set_source_rgb(1, 1, 1)
    c.show_text("?")


def _wave(c):
    c.move_to(-240, 70)
    for k in range(4):
        x0 = -240 + k * 120
        c.curve_to(x0 + 20, -60, x0 + 100, -70, x0 + 120, 10)
    c.line_to(240, 80)
    c.close_path()
    c.set_source_rgb(0.16, 0.55, 0.86)
    c.fill_preserve()
    c.set_source_rgb(0.05, 0.2, 0.4)
    c.set_line_width(10)
    c.stroke()
    c.set_source_rgb(1, 1, 1)
    c.set_line_width(9)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(4):
        x0 = -240 + k * 120
        c.move_to(x0 + 30, -20)
        c.curve_to(x0 + 50, -50, x0 + 85, -52, x0 + 100, -25)
        c.stroke()


BROKEN = AS("broken", 260, 240, _broken)
QCARD = AS("qcard", 300, 360, _qcard)
WAVE = AS("wave", 540, 220, _wave)
BANG = A.text_sticker("!", 260, "#E8262B", "#3A0606", 0.12)
NUM_2004 = A.text_sticker("2004", 300, "#FFD23F", "#3A1408", -0.05)


def _sign(c, txt, sub):
    rrect(c, -330, -120, 660, 210, 30)
    fs(c, hexc("#2E8B3A"), F.INK2, 9)
    rrect(c, -305, -98, 610, 166, 22)
    src(c, (1, 1, 1, 0.9))
    c.set_line_width(5)
    c.stroke()
    A._font(c, 78)
    src(c, (1, 1, 1))
    e = c.text_extents(txt)
    c.move_to(-e.x_advance / 2, -10)
    c.show_text(txt)
    A._font(c, 46)
    e = c.text_extents(sub)
    c.move_to(-e.x_advance / 2, 52)
    c.show_text(sub)
    for s in (-1, 1):  # posts
        rrect(c, s * 220 - 18, 90, 36, 130, 8)
        fs(c, hexc("#8A5A2B"), F.INK2, 7)


PARK = AS("park", 700, 380, lambda c: (c.translate(0, -50), _sign(c, "HALLER PARK", "MOMBASA, KENYA")))


def _ring(c):
    """Life ring (the rescue)."""
    c.new_path()
    c.arc(0, 0, 120, 0, 2 * math.pi)
    c.arc_negative(0, 0, 62, 2 * math.pi, 0)
    fs(c, hexc("#FFFFFF"), F.INK2, 9)
    for k in range(4):
        a0 = k * math.pi / 2 + math.pi / 8
        c.new_path()
        c.arc(0, 0, 120, a0, a0 + math.pi / 4)
        c.arc_negative(0, 0, 62, a0 + math.pi / 4, a0)
        c.close_path()
        fs(c, hexc("#E53935"), F.INK2, 6)


RING = AS("ring", 300, 300, _ring)


def _star_glow(c, r=70):
    g = cairo.RadialGradient(0, 0, 0, 0, 0, r * 1.6)
    g.add_color_stop_rgba(0, 1, 1, 0.8, 0.9)
    g.add_color_stop_rgba(1, 1, 0.9, 0.4, 0)
    c.set_source(g)
    c.arc(0, 0, r * 1.6, 0, 2 * math.pi)
    c.fill()
    X._star(c, 0, 0, r, hexc("#FFD23F"))


STAR = AS("star", 230, 230, _star_glow)


def _tag(txt, color="#FFFFFF", ink="#111111", size=80):
    return A.text_sticker(txt, size, color, ink, 0.0)


def _eq(c):
    A._font(c, 190)
    src(c, (1, 1, 1))
    c.move_to(-60, 65)
    c.text_path("=")
    c.set_line_width(14)
    src(c, F.INK2)
    c.stroke_preserve()
    src(c, (1, 1, 1))
    c.fill()


def _eq2(c):
    for y in (-38, 38):
        rrect(c, -95, y - 22, 190, 44, 18)
        fs(c, hexc("#FF0000"), hexc("#111111"), 8)


EQ = AS("eq2", 240, 200, _eq2)


def _mouth_track():
    import numpy as np
    from cinecode import tts
    v = tts.read_wav(os.path.join(BUILD, "voice.wav"))
    hop = tts.SR // FPS
    n = len(v) // hop + 2
    v = np.pad(v, (0, n * hop - len(v)))
    rms = np.sqrt((v[: n * hop].reshape(n, hop) ** 2).mean(axis=1) + 1e-12)
    if not (rms > 1e-3).any():  # preview timing (silent track): mouth closed
        return np.zeros(n, int)
    ref = np.percentile(rms[rms > 1e-3], 90)
    lv = rms / ref
    out = np.where(lv > 0.55, 2, np.where(lv > 0.16, 1, 0))
    for i in range(3, n):
        if out[i] == 2 and out[i - 1] == 2 and out[i - 2] == 2 and out[i - 3] == 2:
            out[i] = 1
    return out


MOUTH = _mouth_track()




def _beard(c):
    """Long grey 'waited 13 years' beard (no hats)."""
    y = F.HEAD_Y + F.HEAD_R * 0.32
    c.new_path()
    c.move_to(-F.HEAD_R * 0.62, y - 20)
    c.curve_to(-F.HEAD_R * 0.7, y + 60, -40, y + 170, 0, y + 200)
    c.curve_to(40, y + 170, F.HEAD_R * 0.7, y + 60, F.HEAD_R * 0.62, y - 20)
    c.curve_to(F.HEAD_R * 0.3, y + 10, -F.HEAD_R * 0.3, y + 10, -F.HEAD_R * 0.62, y - 20)
    c.close_path()
    F.fs(c, hexc("#D9D9D9"), F.INK2, 4)
    for k in (-1, 0, 1):
        c.move_to(k * 25, y + 40)
        c.curve_to(k * 30, y + 90, k * 20, y + 130, k * 10, y + 160)
    src(c, (0.6, 0.6, 0.6, 1))
    c.set_line_width(4)
    c.stroke()


F.COSTUMES["beard"] = (_beard,)
ALT_POSE = {"point": "shrug", "shrug": "point", "think": "point", "cross": "shrug", "angry": "shrug"}
_MS = None


def mouth_energy(t):
    """0..1: how much Just Needy is talking right now (smoothed mouth track)."""
    global _MS
    if _MS is None:
        import numpy as np
        m = np.asarray(MOUTH, float) / 2
        _MS = np.convolve(m, np.ones(7) / 7, mode="same")
    i = int(t * FPS)
    return float(_MS[i]) if 0 <= i < len(_MS) else 0.0


def JN(pose, look, talk=True, alt=True, costume="none"):
    """Just Needy, lip-flapping with the voice; while talking he gestures (swaps to a second pose on the beat)."""
    cache = {}
    p2 = ALT_POSE.get(pose, pose) if alt else pose

    def get(t):
        i = int(t * FPS)
        m = (int(MOUTH[i]) if 0 <= i < len(MOUTH) else 0) if talk else 0
        ps = p2 if (talk and mouth_energy(t) > 0.25 and int(t / 0.42) % 2) else pose
        if (m, ps) not in cache:
            lk = look.talking(m) if m else look
            cache[(m, ps)] = F.jn_sticker(ps, lk, costume) if costume != "none" else F.jn_sticker(ps, lk)
        return cache[(m, ps)]
    get.is_jn = True
    get.talk = talk
    return get


JN_HAPPY = JN("shrug", L(Expr(look=(0.0, -0.2), mouth="grin"), tilt=0.06))
JN_HOLD = JN("hold", L(Expr(look=(0.5, -0.3), mouth="grin")))
JN_SCREAM = JN("angry", L(Expr(look=(0.0, 0.0), mouth="o"), eyes="shock", sweat=True), talk=False)
JN_CALM = JN("wave", L(Expr(look=(0.3, -0.2), mouth="smile")))
JN_PROUD = JN("point", L(Expr(look=(0.6, -0.4), mouth="grin"), tilt=-0.05))
JN_LOVE = JN("shrug", L(Expr(look=(0.0, -0.5), brows=0.6, mouth="smile"), eyes="squint", tilt=0.1))
JN_GREEDY = JN("think", L(Expr(look=(0.6, -0.3), mouth="grin"), eyes="squint"))
JN_DEAD = JN("slump", L(Expr(look=(0.0, 0.3), mouth="flat"), eyes="squint"))
JN_SCARED = JN("shrug", L(Expr(look=(-0.6, 0.2), mouth="flat"), eyes="shock", sweat=True, tilt=0.1))
JN_TINY = JN("slump", L(Expr(look=(0.5, 0.4), mouth="o"), eyes="shock", sweat=True), talk=False)
JN_UP = JN("shrug", L(Expr(look=(0.0, -1.0), brows=0.8, mouth="o")))
JN_WOW = JN("shrug", L(Expr(look=(0.2, -0.8), brows=0.9, mouth="grin"), tilt=0.08))
JN_POINT = JN("point", L(Expr(look=(0.6, -0.3), mouth="smile")))
JN_RUN = JN("shrug", L(Expr(look=(0.7, 0.1), mouth="o"), eyes="shock", sweat=True, tilt=-0.12))


def _overlay(key, draw):
    """Full-frame overlay (no sticker border), placed at the frame centre."""
    sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1080, 1920)
    draw(cairo.Context(sf))
    return (sf, 540, 960, 1.0)


FLASH = _overlay("flash", lambda c: (c.set_source_rgba(1, 1, 1, 0.85), c.paint()))




TOP_SAFE = 200


def safe_y(st, sc, y):
    return max(y, TOP_SAFE + st[2] * sc * 1.08)


def title(it, t0, t1, txt, y=300, size=230, tilt=0.0, sfx="", **kw):
    st = T(txt, size, kw.get("color", "#FFD23F"), kw.get("ink", "#3A1408"), tilt)
    sc = min(1.0, 960 / (2 * st[1]))
    it.append(It(st, t0 - 0.03, t1, 540, safe_y(st, sc, y), sc, enter=kw.get("enter", "pop"),
                 exit=kw.get("exit", "pop"), z=9, sfx=sfx, bob=0.6, ein=kw.get("ein", 0.24)))
    it[-1].txt = txt


def words(it, seq, t_end, y=280, size=250, enter="pop", **kw):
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


def shake_x(t0, t1, amp=10, f=55):
    return lambda t: {"x_off": amp * math.sin(t * f) * (t0 <= t < t1)}



# ------------------------------------------------------------------ JN reactions
JN_CRY = lambda talk=True: JN("shrug", L(Expr(look=(0.2, 0.1), mouth="frown"), eyes="tears", tilt=-0.06), talk=talk)
JN_SHOCK = lambda talk=True: JN("shrug", L(Expr(look=(-0.3, -0.2), mouth="o"), eyes="shock", sweat=True), talk=talk)
JN_WORRY = lambda: JN("think", L(Expr(look=(-0.5, -0.2), mouth="frown"), eyes="shock", sweat=True))
JN_AWW = lambda: JN("shrug", L(Expr(look=(-0.5, -0.3), mouth="smile"), eyes="squint", tilt=-0.1))
JN_YAY = lambda: JN("shrug", L(Expr(look=(-0.2, -0.8), brows=0.9, mouth="grin"), tilt=0.08))
JN_LOL = lambda: JN("point", L(Expr(look=(-0.6, -0.2), mouth="grin"), eyes="squint", tilt=-0.08))
JN_PROUD = lambda: JN("cross", L(Expr(look=(-0.4, -0.3), mouth="grin")))
JN_TEARS_HAPPY = lambda: JN("shrug", L(Expr(look=(-0.3, -0.3), mouth="smile"), eyes="tears", tilt=0.06))


def it_jn(it, st, t0, t1, x=880, y=1610, s=0.7, enter="pop", exit="pop", sfx=None):
    it.append(It(st, t0, t1, x, y, s, enter=enter, exit=exit, z=8, sfx=sfx))


def pop_hearts(it, t0, t1, spots, s=0.45):
    for k, (x, y) in enumerate(spots):
        it.append(It(HEART, t0 + 0.07 * k, t1, x, y, s, (-0.2, 0.15, -0.1, 0.2, -0.15)[k % 5], enter="pop",
                     exit="pop", z=6, sfx=f"pop{min(7, k + 1)}"))


# ------------------------------------------------------------------ background segments
TEAR = 0.4
T_LOST, T_RESC, T_MEET, T_HISS = S("lost") - 0.1, S("rescue") - 0.1, S("meet") - 0.1, S("hiss") - 0.1
T_FOLL, T_TOG, T_WHY, T_END = S("follow") - 0.1, S("together") - 0.1, S("why") - 0.1, S("end") - 0.1
T_OCEAN = WD("lost", "in", 0) - 0.05
COLOR_SEGS = [(T_LOST, T_OCEAN, (0.22, 0.45, 0.75), (0.07, 0.18, 0.4)),       # lost: deep, worried blue
              (T_RESC, T_MEET, (0.55, 0.85, 0.55), (0.18, 0.55, 0.3)),         # rescue: relief green
              (T_FOLL, T_TOG, (1.0, 0.84, 0.35), (0.95, 0.58, 0.12)),          # follow: warm gold
              (T_TOG, T_WHY, (1.0, 0.72, 0.8), (0.9, 0.42, 0.6)),              # together: pink
              (T_END, DUR + 1, (1.0, 0.68, 0.42), (0.62, 0.3, 0.55))]          # ending: sunset
PHOTO_SEG = (T_OCEAN, T_RESC)  # the real Kenyan ocean (Malindi) behind "in the ocean"

MID = 1150


def build_items():
    """v3 (user, Dec 16): rebuilt mostly like the monkey (Punch) video: one-take narration, soft pops, no whips,
    no flashes, no hits; Just Needy as the main picture on three beats (like CRY. / ONE PROBLEM / AND SLOWLY...);
    titles in the monkey palette; a calm, fading ending."""
    it = []
    h, lo, re_, me, hi, fo, tg, wy, en = [(lambda wd, n=0, l=l: WD(l, wd, n)) for l in
                                          ("hook", "lost", "rescue", "meet", "hiss", "follow", "together", "why", "end")]
    # v8 (user: do what Danno does well): ONE big keyword per beat, red with a dark outline, on a white sticker
    NAVY = ORANGE = dict(color="#E8262B", ink="#3A0606")
    # 1 HOOK: real mother + baby photo -> Just Needy cries -> Owen looks around for a mom -> the real Mzee photo
    T_IN = 0.1
    t_lost, t_so, t_tort = h("lost"), h("so"), h("TORTOISE")
    hw = [(max(T_IN, t), "".join(ch for ch in w.upper() if ch.isalnum() or ch in "-'")) for w, t in LN["hook"]["words"]]
    hw = [(t, w) for t, w in hw if w and w != "TORTOISE"]
    hw = [(t, w + ("..." if w in ("FAMILY",) else "?" if w == "MOM" else "")) for t, w in hw]
    merged = []  # a word shorter than ~0.25 s joins the next one, so nothing flickers
    for k, (t, w) in enumerate(hw):
        if merged and merged[-1][2]:
            t0_, w0_, _ = merged.pop()
            t, w = t0_, w0_ + " " + w
        nxt = hw[k + 1][0] if k + 1 < len(hw) else t_tort
        merged.append((t, w, nxt - t < 0.25))
    hw = [(t, w) for t, w, _ in merged]
    words(it, [(t, w) for t, w in hw if t < t_tort - 0.05], t_tort - 0.05, size=300, **NAVY)
    words(it, [(t_tort - 0.05, "TORTOISE!")], T_LOST, size=300, exit="pop", color="#FF8A2B", ink="#3A1408")
    it.append(It(MOTHER_PH, T_IN, t_lost + 0.1, 540, MID, 1.0, 0.02, enter="pop", exit="none", z=3, sfx="pop"))
    it.append(It(OWEN("sad", look=(0.0, 0.5)), t_lost, t_so, 540, MID + 40, 1.3, enter="snap", exit="none", z=3,
                 sfx="pop"))
    it.append(It(BABY_PH, t_so, t_tort - 0.05, 540, MID, 1.0, 0.03, enter="snap", exit="none", z=3, sfx="pop"))
    it.append(It(BROKEN, t_lost + 0.35, t_so, 820, 720, 1.05, 0.2, enter="pop", exit="pop", z=5, sfx="pop3"))
    it.append(It(QCARD, h("new"), t_tort - 0.55, 870, 690, 0.75, 0.15, enter="pop", exit="pop", z=5, sfx="pop4"))
    it.append(It(MZEE_PH, t_tort - 0.05, T_LOST + 0.14, 540, MID, 1.0, -0.03, enter="snap", exit="pop", z=3,
                 sfx="ding"))
    pile(it, HEART, t_tort + 0.1, [(180, 1620, 0.15), (900, 1630, -0.2)],
         T_LOST + 0.1, s=0.45, dt=0.08)
    # 2 LOST (dusk blue): Kenya 2004 -> drifts away from his herd -> all alone -> the real Kenyan ocean
    t_ken, t_he, t_sep, t_and, t_in = lo("Kenya"), lo("He"), lo("separated"), lo("and"), lo("in")
    words(it, [(t_ken, "KENYA!"), (t_sep, "LOST!"), (t_and + 0.1, "ALONE..."), (t_in, "OCEAN!")],
          T_RESC + 0.03, size=220, exit="pop", **NAVY)
    it.append(It(NUM_2004, t_ken + 0.35, t_he, 540, 1480, 1.0, -0.04, enter="pop", exit="pop", z=5, sfx="pop5"))
    it.append(It(FLAG, t_ken, t_he, 540, MID - 140, 1.5, -0.05, enter="pop", exit="pop", z=3, sfx="pop"))
    it.append(It(FAMILY_PH_S, t_he, t_in - 0.05, 380, 880, 1.0, -0.04,
                 enter="pop", exit="pop", z=4, sfx="pop2"))
    it.append(It(OWEN("sad", flip=-1, look=(-0.6, 0.2)), t_he + 0.1, t_in, 620, 1380, 1.0, 0.0, enter="pop",
                 exit="none", z=5, sfx="pop3",
                 path=lambda t: {"x": lerp(600, 760, ease_io(prog(t, t_he, t_in))), "y": 1420}))
    it.append(It(OWEN("sad", look=(0.0, 0.6)), t_in, T_RESC + 0.14, 540, 1180, 1.0, enter="snap", exit="none", z=5,
                 sfx="splash", path=lambda t: {"y": 1180 + 24 * math.sin(t * 3.2), "rot": 0.08 * math.sin(t * 2.1)}))
    # 3 RESCUE (green): life ring -> "His name?" (Just Needy wonders) -> "OWEN!" (big, happy, stars)
    t_rng, t_just, t_his, t_owen = re_("Rangers"), re_("just"), re_("His"), re_("Owen")
    words(it, [(t_rng, "RANGERS!"), (t_just, "SAVED!"), (t_his, "NAME?")], t_owen, size=270, **NAVY)
    words(it, [(t_owen, "OWEN!")], T_MEET + 0.03, size=290, exit="pop", **ORANGE)
    it.append(It(RING, t_rng, t_his, 540, MID, 1.6, enter="tumble", exit="none", z=3, sfx="pop"))
    it.append(It(OWEN("o", look=(0.3, -0.4)), t_his, t_owen, 540, MID + 60, 1.3, enter="snap", exit="none", z=3,
                 sfx="pop"))
    it.append(It(QCARD, t_his + 0.15, t_owen, 830, 740, 0.85, 0.15, enter="pop", exit="pop", z=5, sfx="pop4"))
    it.append(It(OWEN_REAL, t_owen, T_MEET + 0.14, 540, MID, 1.0, -0.03, enter="snap", exit="pop", z=3, sfx="ding"))
    it.append(It(_tag("THE REAL OWEN", "#FFD23F", "#3A1408", 70), t_owen + 0.25, T_MEET + 0.1, 600, MID + 425, 1.0,
                 0.04, enter="pop", exit="pop", z=6, sfx="pop2"))
    for k in range(3):
        it.append(It(STAR, t_owen + 0.06 * k, T_MEET + 0.1, (150, 930, 160)[k], (780, 760, 1560)[k], 0.36,
                     enter="pop", exit="pop", z=6, sfx="sparkle" if k == 0 else None))
    # 4 MEET: park sign -> Owen runs in -> the real Mzee photo -> "100+ YEARS OLD"
    t_at, t_ran, t_mz, t_over = me("At"), me("ran"), me("Mzee"), me("over")
    words(it, [(t_at, "PARK!"), (t_ran, "RAN TO...")], t_mz, size=260, **NAVY)
    words(it, [(t_mz, "MZEE!")], t_over, size=290, **ORANGE)
    words(it, [(t_over, "100+ YEARS!")], T_HISS + 0.03, size=200, exit="pop", **NAVY)
    it.append(It(PARK_PH, t_at, t_ran, 540, MID - 80, 1.0, 0.03, enter="pop", exit="none", z=3, sfx="pop"))
    it.append(It(PARK, t_at + 0.2, t_ran, 540, MID + 380, 0.55, enter="pop", exit="none", z=6, sfx="pop2"))
    it.append(It(RUN_OWEN(t_ran), t_ran, t_mz, 540, MID + 40, 1.0, enter="none", exit="none", z=3, sfx="pop",
                 path=lambda t: {"x": lerp(-300, 540, ease_out(prog(t, t_ran, t_ran + 0.5))),
                                 "y": MID + 40 - 30 * abs(math.sin((t - t_ran) * 9))}))
    it.append(It(MZEE_PH, t_mz, T_HISS + 0.14, 540, MID, 1.0, 0.03, enter="snap", exit="pop", z=3, sfx="pop"))
    # 5 HISS: grumpy (drawn) Mzee -> HISSSS! (a real Aldabra tortoise, mouth open) -> he walks off, Owen alone
    t_and2, t_hissed, t_walk = hi("And"), hi("He"), hi("and", 1)
    words(it, [(t_and2, "MZEE?")], t_hissed, size=280, **NAVY)
    words(it, [(t_hissed, "HISSS!"), (t_walk, "BYE.")], T_FOLL + 0.03, size=280, exit="pop", **NAVY)
    it.append(It(MZEE_HEAD, t_and2, t_hissed, 540, MID, 1.0, 0.03, enter="pop", exit="none", z=3, sfx="pop"))
    it.append(It(HISS_PH, t_hissed, t_walk, 540, MID, 1.0, 0.03, enter="snap", exit="none", z=3, sfx="hiss"))
    for k_, (bx, by, br) in enumerate(((160, 690, -0.2), (930, 720, 0.2))):
        it.append(It(BANG, t_hissed + 0.1 + 0.08 * k_, t_walk, bx, by, 0.8, br, enter="pop", exit="pop", z=5,
                     path=lambda t, bx=bx: {"x": bx + 8 * math.sin(t * 50)}))
        it[-1].pop_out = True
    it.append(It(WALK_MZEE(t_walk), t_walk, T_FOLL + 0.14, 540, MID, 1.2, enter="none", exit="none", z=3,
                 path=lambda t: {"x": lerp(400, -450, ease_in(prog(t, t_walk, T_FOLL + 0.1)))}))
    it.append(It(OWEN("sad", flip=-1, look=(0.6, 0.2)), t_walk + 0.15, T_FOLL + 0.14, 800, 1500, 0.7, enter="pop",
                 exit="pop", z=4, sfx="pop2"))
    # 6 FOLLOW (warm yellow): didn't give up -> follows everywhere -> "in just days" (Just Needy, aww) ->
    #   INSEPARABLE (the two together + hearts)
    GOLD = dict(color="#E8262B", ink="#3A0606")
    t_but, t_fol, t_and3, t_they = fo("But"), fo("followed"), fo("and"), fo("they")
    words(it, [(t_but, "NEVER|QUIT!"), (t_fol, "FOLLOW!"), (t_and3, "DAYS|LATER..."),
               (t_they, "INSEPARABLE!")], T_TOG + 0.03, size=220, exit="pop", **GOLD)
    it.append(It(OWEN("angry", look=(0.6, -0.3)), t_but, t_fol, 540, MID, 1.3, enter="pop", exit="none", z=3,
                 sfx="pop"))
    it.append(It(FOLLOW(t_fol), t_fol, t_and3, 540, MID, 1.2, enter="snap", exit="none", z=3, sfx="pop",
                 path=lambda t: {"x": lerp(760, 360, prog(t, t_fol, t_and3))}))
    it.append(It(OWEN("love", look=(0.5, -0.2)), t_and3, t_they, 540, MID + 40, 1.3, enter="snap", exit="none", z=3,
                 sfx="pop"))
    it.append(It(AS("pair", 960, 480, lambda c: (c.save(), c.translate(-200, 40), c.scale(0.62, 0.62),
                                                  O.draw_owen(c, "love"), c.restore(), c.translate(230, 40),
                                                  c.scale(0.6, 0.6), O.draw_mzee(c, "happy", neck=0.3))),
                 t_they, T_TOG + 0.14, 540, MID + 20, 1.15, enter="snap", exit="pop", z=3, sfx="pop"))
    pile(it, HEART, t_they + 0.1, [(150, 760, -0.3), (930, 760, 0.25), (150, 1600, 0.2), (930, 1600, -0.2),
                                   (540, 1680, 0.05)], T_TOG + 0.1, s=0.45, dt=0.08)
    # 7 TOGETHER (pink): ate / swam / slept / LICK / bodyguard, a new picture on every phrase
    PINK = dict(color="#E8262B", ink="#3A0606")
    t_ate, t_swam, t_slept, t_owen2, t_guard = tg("ate"), tg("swam"), tg("slept"), tg("Owen"), tg("guarded")
    words(it, [(t_ate, "ATE!"), (t_swam, "SWAM!"), (t_slept, "SLEPT!"), (t_owen2 + 0.15, "LICK!"),
               (t_guard, "BODY|GUARD!")], T_WHY + 0.03, size=250, exit="pop", **PINK)
    # v6 (user: the drawings here looked the same): real munching hippo -> real swim -> real nap -> a zoom right into
    #   the LICK -> Owen drops in as the puffed-up bodyguard and bounces
    for st, a0, a1, fx in ((HIPPO_EAT, t_ate, t_swam, "munch"), (SWIM_PH, t_swam, t_slept, "splash"),
                           (TORT_PH, t_slept, t_owen2, "snore")):
        it.append(It(st, a0, a1, 770 if st is HIPPO_EAT else 540, MID, 1.0, 0.03 if st is SWIM_PH else -0.03,
                     enter="pop" if a0 == t_ate else "snap", exit="none", z=3, sfx=fx))
    t_lk = tg("licked")
    it.append(It(LICK, t_owen2, t_guard, 540, MID, 1.1, enter="snap", exit="none", z=3, sfx="pop",
                 path=lambda t: {"s": lerp(1.1, 1.7, smooth(prog(t, t_lk - 0.1, t_lk + 0.5))),
                                 "x": lerp(540, 420, smooth(prog(t, t_lk - 0.1, t_lk + 0.5)))}))
    it.append(It(A.sticker(("om", "slurp_fx"), 10, 10, lambda c: None), t_lk, t_lk + 0.1, 0, 0, z=0, sfx="slurp"))
    pile(it, HEART, t_lk + 0.35, [(150, 730, -0.3), (930, 730, 0.25), (900, 1660, -0.2)], t_guard, s=0.5, dt=0.1,
         sfx="pop")
    it.append(It(GUARD, t_guard, T_WHY + 0.14, 540, MID, 1.15, enter="none", exit="pop", z=3, sfx="pop",
                 path=lambda t: {"y": MID
                                 - 60 * abs(math.sin(max(0.0, t - t_guard - 0.25) * 7))
                                 * math.exp(-max(0.0, t - t_guard - 0.25) * 1.2)}))
    # 8 WHY: the real Mzee photo on top = the real mama hippo photo below
    t_keep, t_looked, t_mama = wy("The"), wy("looked"), wy("mama")
    words(it, [(t_keep, "SHELL..."), (t_mama - 0.1, "MAMA?!")], T_END + 0.03, size=240, exit="pop", **NAVY)
    it.append(It(MZEE_PH_S, t_keep, T_END + 0.14, 540, 960, 1.0, -0.03, enter="slide_l", exit="pop", z=3, bob=0.4,
                 sfx="pop"))
    it.append(It(EQ, t_looked, T_END + 0.1, 965, 1240, 0.6, enter="pop", exit="pop", z=6, sfx="pop"))
    it.append(It(MOTHER_PH_S, t_looked + 0.1, T_END + 0.14, 470, 1520, 1.0, 0.03, enter="slide_r", exit="pop", z=4, bob=0.4,
                 sfx="pop"))
    # 9 END (sunset): soft fades only, as in the monkey video
    t_some, t_its = en("Sometimes"), en("its")
    kw = dict(color="#FFFFFF", ink="#3B1740", enter="fade", ein=0.4)
    words(it, [(t_some, "FAMILY ISN'T|WHO YOU'RE|BORN WITH...")], t_its - 0.05, size=200, exit="fade", **kw)
    words(it, [(t_its, "IT'S WHO|YOU FIND.")], DUR + 1, size=230, exit="none", **kw)
    it.append(It(FAMILY_PH, t_some - 0.1, t_its, 540, MID, 0.95, -0.02, enter="fade", exit="fade", z=3, ein=0.6,
                 bob=0.4))
    it.append(It(MZEE_PH_S, t_its - 0.05, DUR + 1, 540, 950, 1.0, -0.04, enter="fade", exit="none", z=3, ein=0.5,
                 bob=0.4))
    it.append(It(OWEN_REAL_S, t_its + 0.15, DUR + 1, 540, 1450, 1.0, 0.04, enter="fade", exit="none", z=4, ein=0.5,
                 bob=0.4))
    it.append(It(HEART, t_its + 0.1, DUR + 1, 930, 1170, 0.5, 0.2, enter="fade", exit="none", z=4, ein=0.6, bob=0.5,
                 sfx="sparkle"))
    it.append(It(HEART, t_its + 0.4, DUR + 1, 150, 1170, 0.42, -0.2, enter="fade", exit="none", z=4, ein=0.6,
                 bob=0.5))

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
    # v7 (user: "üst üste biniyor, akıcı değil" -> the Danno/Riggy way): no cuts at all. Every main picture is a shot
    #   at its own spot on one endless canvas; the camera GLIDES from shot to shot and the grid paper scrolls with it,
    #   so nothing ever covers anything and the whole video is one continuous move.
    shots = []
    for m in sorted([i for i in it if i.z == 3], key=lambda i: i.t0):
        if m.t0 >= T_END - 0.2:
            break
        if not shots or m.t0 - shots[-1] > 0.15:
            shots.append(m.t0)
    shots.append(T_END - 0.1)
    SHOT_T[:] = shots
    for i in it:
        if i.z == 9:
            continue
        k = max(0, sum(1 for st in shots if st <= i.t0 + 0.05) - 1)
        i.shot = k
        if k + 1 < len(shots):
            nxt = shots[k + 1]
            if nxt - 0.5 <= i.t1 <= nxt + 0.6 and not getattr(i, "pop_out", False):  # it stays on the canvas and glides out of view with the camera
                i.t1, i.exit = nxt - PAN_LEAD + PAN + 0.05, "none"
        if i.z == 3 and k > 0 and abs(i.t0 - shots[k]) < 0.06 and i.t0 < T_END - 0.2:
            i.t0, i.enter = i.t0 - PAN_LEAD + 0.06, "pop"  # pops up as the camera arrives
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


CUTS = sorted({S(l) for l in LN} | {round(i.t0, 2) for i in ITEMS if i.z == 3 and i.t0 > 0})
_W = WD
YEAR_TICKS = []
# as in the monkey video: small zoom punches on a few words, a couple of light shakes, no hits or flashes
PUNCHES = [(0.12, 0.1), (_W("hook", "lost"), 0.07), (_W("hook", "so"), 0.06), (_W("hook", "TORTOISE"), 0.14),
           (_W("lost", "Kenya"), 0.06), (_W("lost", "separated"), 0.06), (_W("lost", "alone"), 0.06),
           (_W("lost", "ocean"), 0.1), (_W("rescue", "Rangers"), 0.06), (_W("rescue", "time"), 0.06),
           (_W("rescue", "Owen"), 0.12), (_W("meet", "ran"), 0.06), (_W("meet", "Mzee"), 0.1),
           (_W("meet", "100"), 0.06), (_W("hiss", "hissed"), 0.12), (_W("hiss", "walked"), 0.06),
           (_W("follow", "didnt"), 0.07), (_W("follow", "everywhere"), 0.07), (_W("follow", "inseparable"), 0.1),
           (_W("together", "ate"), 0.06), (_W("together", "swam"), 0.06), (_W("together", "slept"), 0.06),
           (_W("together", "licked"), 0.08), (_W("together", "guarded"), 0.08), (_W("why", "shell"), 0.06),
           (_W("why", "mama"), 0.1)]
SHAKES = [(_W("hiss", "hissed"), 0.3, 12), (_W("hook", "TORTOISE"), 0.25, 8)]
EXTRA_SFX = []  # user: no paper-tear / swish sounds at all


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
    if t >= T_END:
        k = smooth(prog(t, T_END, T_END + 0.8))
        z = lerp(z, 1.0 + 0.05 * prog(t, T_END, DUR), k)
        rot *= 1 - k
    return z, rot, px, py


def frame(t):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cx = cairo.Context(s)
    draw_bg(cx, t)
    for seg in COLOR_SEGS:
        draw_color(cx, t, seg)
    draw_photo(cx, t)
    wx, wv = whip(t)
    if wx:  # content layer, smeared along the motion (motion blur), then slid
        lay = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        _draw_items(cairo.Context(lay), t)
        acc = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        ac = cairo.Context(acc)
        ac.set_operator(cairo.OPERATOR_ADD)
        n = 16
        for k in range(n):
            ac.set_source_surface(lay, wx + wv * (k / (n - 1) - 0.5), 0)
            ac.paint_with_alpha(1.0 / n)
        cx.set_source_surface(acc, 0, 0)
        cx.paint()
    else:
        _draw_items(cx, t)
    s.flush()
    return s


def _draw_items(cx, t):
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
        i.draw(cx, t)
    cx.restore()
    cred = [CREDITS[id(i.st)] for i in ITEMS if id(i.st) in CREDITS and i.state(t)]
    if not cred and PHOTO_SEG[0] <= t < PHOTO_SEG[1]:
        cred = ["Photo: Otis 254 / CC BY-SA 4.0"]
    if cred:  # licence credit while a real photo is on screen (as in the monkey video)
        A._font(cx, 26)
        txt = " + ".join(dict.fromkeys(cred)) if len(set(cred)) < 3 else "Photos: CC BY / CC BY-SA (see description)"
        e_ = cx.text_extents(txt)
        from cinecode.core import rrect
        rrect(cx, W / 2 - e_.x_advance / 2 - 16, 1672, e_.x_advance + 32, 40, 20)
        cx.set_source_rgba(0, 0, 0, 0.4)
        cx.fill()
        cx.move_to(W / 2 - e_.x_advance / 2, 1700)
        cx.set_source_rgba(1, 1, 1, 0.85)
        cx.show_text(txt)
    if t > DUR - 0.6:  # soft fade to black at the very end
        cx.set_source_rgba(0, 0, 0, smooth(prog(t, DUR - 0.6, DUR)))
        cx.paint()


def sfx_events():
    ev = [(i.sfx, round(max(0.0, i.t0), 3)) for i in ITEMS if i.sfx]
    ev += [(i.sfx_out, round(i.t1 - i.eout, 3)) for i in ITEMS if i.sfx_out]
    ev += [(n, round(t, 3)) for n, t in EXTRA_SFX]
    for i in ITEMS:  # a key click for every typed letter of a visible chat box
        ty = getattr(i.st, "typing", None)
        if ty and ty[0] < 1e8:
            t0, dur, n_all = ty
            ev += [("key", round(t0 + dur * k / n_all, 3)) for k in range(n_all)
                   if i.t0 <= t0 + dur * k / n_all < i.t1]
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




_MW = None


def ocean():
    global _MW
    if _MW is None:
        im = Image.open(os.path.join(IMG, "malindi_bg.jpg")).convert("RGBA")
        a = np.asarray(im).copy()
        a[..., [0, 2]] = a[..., [2, 0]]
        _MW = cairo.ImageSurface.create_for_data(bytearray(a.tobytes()), cairo.FORMAT_ARGB32, 1080, 1920)
    return _MW


def draw_photo(cx, t):
    """The real Kenyan ocean (Malindi) as the background of "in the ocean" (torn in / ripped away)."""
    t0, t1 = PHOTO_SEG
    if not (t0 <= t < t1 + TEAR):
        return
    if t < t0 + TEAR:
        y_edge, keep_above = lerp(-60, H + 60, ease_out(prog(t, t0, t0 + TEAR))), True
    elif t >= t1:
        y_edge, keep_above = lerp(-60, H + 60, ease_in(prog(t, t1, t1 + TEAR))), False
    else:
        y_edge, keep_above = None, True
    cx.save()
    if y_edge is not None:
        pts = _torn_edge(y_edge, 11)
        cx.move_to(-40, -100 if keep_above else H + 100)
        for p in pts:
            cx.line_to(*p)
        cx.line_to(W + 40, -100 if keep_above else H + 100)
        cx.close_path()
        cx.clip()
    z = 1.0 + 0.06 * prog(t, t0, t1)
    cx.translate(W / 2, H / 2)
    cx.scale(z, z)
    cx.rotate(0.02 * math.sin(t * 0.5))
    cx.translate(-W / 2, -H / 2)
    cx.set_source_surface(ocean(), 0, 0)
    cx.paint()
    cx.restore()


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

