"""Shot list + frame renderer for the first-emoji short (1080x1920, 30 fps).

Every beat is keyed to a narration word (build/first_emoji/timing.json), so re-recording
the voice re-times the whole picture. Items enter/exit with pop, slide or drop moves and
carry their own sound effect, which mix.py reads from build/first_emoji/sfx.json.

usage: python -m episodes.first_emoji.render still 3.2 [5.0 ...]   # PNG stills
       python -m episodes.first_emoji.render video                 # silent render
"""
import json
import math
import os
import subprocess
import sys

import cairo

from cinecode.core import back_out, clamp, ease_in, ease_io, ease_out, lerp, noise1, prog, smooth
from episodes.ancestry_en.people import Expr
from episodes.first_emoji import art as F
from episodes.jeans_pocket import art as A

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUILD = os.path.join(ROOT, "build", "first_emoji")
W, H, FPS = 1080, 1920, 30
TM = json.load(open(os.path.join(BUILD, "timing.json")))
DUR = TM["duration"]
LN = TM["lines"]


def S(l):
    return LN[l]["start"]


def E(l):
    return LN[l]["end"]


def w(l, i):
    return LN[l]["words"][i][1]


# ------------------------------------------------------------------ items
# ------------------------------------------------------------------ lip flap from the voice track
def _mouth_track():
    import numpy as np
    from cinecode import tts
    v = tts.read_wav(os.path.join(BUILD, "voice.wav"))
    hop = tts.SR // FPS
    n = len(v) // hop + 2
    v = np.pad(v, (0, n * hop - len(v)))
    rms = np.sqrt((v[: n * hop].reshape(n, hop) ** 2).mean(axis=1) + 1e-12)
    ref = np.percentile(rms[rms > 1e-3], 90)
    lv = rms / ref
    out = np.where(lv > 0.55, 2, np.where(lv > 0.16, 1, 0))
    # flap: never hold a wide mouth longer than 3 frames, close briefly between syllables
    for i in range(3, n):
        if out[i] == 2 and out[i - 1] == 2 and out[i - 2] == 2 and out[i - 3] == 2:
            out[i] = 1
    return out


MOUTH = _mouth_track()


def mouth_at(t):
    i = int(t * FPS)
    return int(MOUTH[i]) if 0 <= i < len(MOUTH) else 0


def JN(pose, look, costume="none", talk=True):
    """Just Needy sticker (optionally in costume) that lip-flaps with the narration."""
    cache = {}

    def get(t):
        m = mouth_at(t) if talk else 0
        if m not in cache:
            cache[m] = F.jn_sticker(pose, look.talking(m) if m else look, costume)
        return cache[m]
    return get


# ------------------------------------------------------------------ items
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
        self.sfx = default_in.get(enter) if sfx is None else (sfx or None)
        self.sfx_out = sfx_out if sfx_out is not None else ("slide_down" if exit == "fall" else None)
        self.seed = abs(hash((round(t0, 2), x, y))) % 1000

    def state(self, t):
        if t < self.t0 or t >= self.t1:
            return None
        x, y, s, rot, a, sx, sy = self.x, self.y, self.s, self.rot, 1.0, 1.0, 1.0
        if self.path:
            d = self.path(t)
            x, y, s, rot = d.get("x", x), d.get("y", y), d.get("s", s), d.get("rot", rot)
            a = d.get("a", a)
        ph = self.seed * 0.37
        y += math.sin(t * 2.6 + ph) * 5 * self.bob
        rot += math.sin(t * 1.9 + ph) * 0.012 * self.bob
        u = prog(t, self.t0, self.t0 + self.ein)
        if self.enter == "pop":
            s *= back_out(u, 2.2)
            rot += (1 - smooth(u)) * (0.3 if self.seed % 2 else -0.3)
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
        return x, y, s, rot, a, sx, sy

    def draw(self, cx, t):
        stt = self.state(t)
        if stt is None:
            return
        x, y, s, rot, a, sx, sy = stt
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


SCAN = os.path.join(ROOT, "assets", "img", "puck_1881_typographical_art.png")
FACE_BOX = {"joy": (22, 226, 98, 290), "mel": (130, 226, 206, 290), "ind": (232, 226, 324, 290),
            "ast": (352, 226, 436, 290)}
P_FULL = F.photo_sticker("full", SCAN, None, 760)
P_BLUR = F.photo_sticker("full", SCAN, None, 760, blur=10)
P_FACES = F.photo_sticker("faces", SCAN, (0, 222, 452, 318), 980)
P_HEAD = F.photo_sticker("head", SCAN, (88, 0, 372, 30), 700)
P_NOCOPY = F.photo_sticker("nocopy", SCAN, (268, 202, 400, 224), 640)
P_FACE = {k: F.photo_sticker("f_" + k, SCAN, b, 250, border=10, pad=14) for k, b in FACE_BOX.items()}

SMILEY = A.sticker("smiley", 320, 320, F.draw_smiley)
BREAD = A.sticker("bread", 480, 300, F.draw_bread)
MAG = A.sticker("mag", 360, 480, F.draw_magazine)
PC = A.sticker("pc", 480, 420, F.draw_computer)
FLIP = A.sticker("flip", 220, 620, F.draw_flip_phone)
PENCIL = A.sticker("pencil", 420, 320, F.draw_pencil)
TYPE = A.sticker("type", 200, 270, F.draw_type_block)
THUMB = A.sticker("thumb", 320, 320, F.draw_thumbs_up)
FLAG = A.sticker("flag", 320, 220, F.draw_flag_jp)
CAL = A.sticker("cal", 320, 360, F.draw_calendar)
NEQ = A.sticker("neq", 260, 280, F.draw_neq)
QMARK = A.sticker("qmark", 220, 320, F.draw_question)
PHONE = A.sticker("phone", 200, 380, A.draw_phone)
XMARK = A.sticker("x", 260, 260, A.draw_x)
CHECK = A.sticker("check", 300, 240, A.draw_check)
RING = A.sticker("ring", 240, 240, A.draw_ring, border=10)
ARROW = A.sticker("arrow", 280, 180, A.draw_arrow)
BURST = A.sticker("burst", 360, 360, A.draw_burst)
BURST_X = A.sticker("burst_x", 360, 360, lambda c: A.draw_burst(c, mark="!"))

L = A.Look
JB = 1.5
JY = 1640
JN_SHOCK = JN("shrug", L(Expr(look=(0.3, -0.5), mouth="o"), eyes="shock", tilt=-0.08, sweat=True))
JN_THINK = JN("think", L(Expr(look=(-0.4, -0.3), brows=0.4, mouth="flat")))
JN_NOPE = JN("shrug", L(Expr(look=(0, 0.2), mouth="flat"), eyes="squint", tilt=0.1))
JN_VIC_POINT = JN("point", L(Expr(look=(0.5, -0.5), brows=0.3, mouth="smile")), "victorian")
JN_VIC_HOLD = JN("hold", L(Expr(look=(0.6, -0.3), mouth="smile")), "victorian")
JN_VIC_FLEX = JN("angry", L(Expr(look=(0, -0.2), mouth="grin")), "victorian")
JN_VIC_SHOCK = JN("shrug", L(Expr(look=(-0.5, -0.4), mouth="o"), eyes="shock"), "victorian")
JN_VIC_CHEER = JN("angry", L(Expr(look=(0.2, -0.4), mouth="grin")), "victorian")
CLONE = {"joy": JN("wave", L(Expr(look=(0, -0.2), mouth="grin")), talk=False),
         "mel": JN("slump", L(Expr(look=(0, 0.3), mouth="frown"), eyes="tears", tilt=0.12), talk=False),
         "ind": JN("cross", L(Expr(look=(0, 0), mouth="flat"), eyes="squint"), talk=False),
         "ast": JN("shrug", L(Expr(look=(0, -0.4), mouth="o"), eyes="shock", tilt=-0.06), talk=False)}
JN_MONDAY = JN("cross", L(Expr(look=(0, 0), mouth="flat"), eyes="squint"))
JN_NERD = JN("think", L(Expr(look=(-0.5, -0.4), brows=0.3, mouth="flat")), "nerd")
JN_NERD_TILT = JN("shrug", L(Expr(look=(0, 0), mouth="smile"), tilt=1.25), "nerd")
JN_HOLD = JN("hold", L(Expr(look=(0.6, -0.3), mouth="smile")))
JN_SHRUG = JN("shrug", L(Expr(brows=0.5, mouth="smile"), tilt=0.12))
JN_COOL = JN("cross", L(Expr(mouth="grin"), sunglasses=True))
JN_WAVE = JN("wave", L(Expr(look=(-0.3, -0.3), mouth="smile")))

RED = dict(color="#FF4B3E", ink="#3A0505")
WHITE_T = dict(color="#FFFFFF", ink="#1E2630")


def words(it, line, specs, t_end, exit="pop"):
    """One title word (or short phrase) per spoken word, popping exactly on it."""
    for idx, txt, x, y, kw in specs:
        it.append(It(T(txt, kw.get("size", 150), kw.get("color", "#FFD23F"), kw.get("ink", "#3A1408"),
                       kw.get("tilt", 0.0)), w(line, idx) - 0.03, kw.get("t1", t_end), x, y, 1.0,
                     exit=kw.get("exit", exit), z=6, sfx=kw.get("sfx", "pop"), path=kw.get("path")))


def shake(x0, y0, amp=12, f=30, seed=3):
    return lambda t: {"x": x0 + amp * noise1(t * f, seed), "y": y0 + amp * 0.6 * noise1(t * f, seed + 1)}


# ------------------------------------------------------------------ background segments
# full-bleed colour beats (the reference opens on colour, rips to the grid paper, and uses a colour
# beat mid-video); each entry: (start, end, top colour, bottom colour). Rips take TEAR seconds.
TEAR = 0.38
T_OPEN = S("thought") - 0.12
T_YEL0, T_YEL1 = S("ahead") - 0.1, S("smiley") - 0.12
T_LOOP = w("end", 17) - 0.05
COLOR_SEGS = [(-1.0, T_OPEN, (0.16, 0.45, 0.95), (0.2, 0.86, 0.62)),
              (T_YEL0, T_YEL1, (1.0, 0.82, 0.18), (1.0, 0.55, 0.15)),
              (T_LOOP, DUR + 5, (0.16, 0.45, 0.95), (0.2, 0.86, 0.62))]


def build_items():
    it = []
    END = DUR + 1
    # S1 hook (blue) ---------------------------------------------------------
    t_end = T_OPEN + 0.05
    it.append(It(SMILEY, 0.0, t_end, 330, 760, 1.25, -0.08, z=3, sfx="pop",
                 path=lambda t: {"rot": -0.08 + 0.1 * math.sin(t * 5)}))
    words(it, "hook", [(1, "FIRST", 540, 210, dict(size=190, tilt=-0.04)),
                       (2, "EMOJI", 560, 390, dict(size=190, color="#FFE24A", tilt=0.03, sfx="boing")),
                       (4, "OLDER THAN...", 700, 1150, dict(size=100, **WHITE_T, tilt=0.05))], t_end)
    it.append(It(BREAD, w("hook", 6), t_end, 740, 1000, 1.05, 0.06, enter="drop", z=4, sfx="thud"))
    it.append(It(BURST_X, w("hook", 7) + 0.05, t_end, 900, 760, 0.55, z=5, sfx="boing"))
    it.append(It(JN_SHOCK, 0.05, t_end, 280, JY + 60, JB, enter="slide_l", z=4, bob=0.5))
    # S2 I thought... --------------------------------------------------------
    t_end = S("puck")
    it.append(It(JN_THINK, S("thought"), S("nope"), 800, JY, JB, enter="slide_r", exit="none", z=4))
    words(it, "thought", [(3, "I THOUGHT...", 540, 220, dict(size=130, **WHITE_T, t1=S("nope")))], S("nope"))
    it.append(It(PHONE, w("thought", 9) - 0.05, t_end, 330, 780, 1.1, -0.08, z=2, sfx="pop", exit="slide_l"))
    it.append(It(SMILEY, w("thought", 10), S("nope"), 330, 760, 0.42, z=3, sfx="ding",
                 path=lambda t: {"y": 760 - 8 * math.sin(t * 9)}))
    words(it, "thought", [(13, "90s?", 360, 1200, dict(size=210, color="#FF8FD8", ink="#3A0530", tilt=-0.06,
                                                         t1=t_end, exit="slide_l"))], t_end)
    # S3 but nope ------------------------------------------------------------
    t_n = w("nope", 1)
    it.append(It(XMARK, t_n - 0.03, t_end, 330, 780, 1.45, z=5, sfx="bonk"))
    it.append(It(T("NOPE!", 230, **RED, tilt=0.05), t_n, t_end, 560, 300, 1.0, z=6, sfx="boom"))
    it.append(It(JN_NOPE, S("nope"), t_end, 800, JY, JB, enter="none", exit="slide_r", z=4, bob=0,
                 path=lambda t: {"x": 800 + 26 * math.sin((t - t_n) * 30) * math.exp(-max(0, t - t_n) * 4)}))
    # S4 1881, Puck printed THIS --------------------------------------------
    t_end = S("faces")
    t_this = w("puck", 9)
    it.append(It(JN_VIC_POINT, S("puck"), S("names"), 240, JY + 50, JB, enter="tumble", exit="slide_l", z=4,
                 side=-1, sfx="whoosh"))
    it.append(It(T("1881", 290, "#F2C14E", "#4A2A05", -0.05), w("puck", 2), t_end, 640, 300, 1.0, enter="drop",
                 z=6, sfx="boom"))
    it.append(It(MAG, w("puck", 4), w("puck", 8), 690, 830, 1.15, 0.05, enter="slide_r", exit="pop", z=2,
                 sfx="whoosh"))
    it.append(It(T("PUCK", 120, **WHITE_T, tilt=0.05), w("puck", 7), w("puck", 8), 820, 520, 1.0, z=6, sfx="pop"))
    it.append(It(P_BLUR, w("puck", 8) - 0.02, t_this + 0.06, 560, 820, 1.25, z=2, exit="none", sfx="whoosh"))
    it.append(It(QMARK, w("puck", 8) + 0.05, t_this + 0.06, 560, 820, 1.1, z=3, sfx="boing"))
    it.append(It(P_FULL, t_this, t_end, 560, 820, 1.25, enter="none", exit="pop", z=2, sfx="sparkle"))
    it.append(It(BURST_X, t_this + 0.05, t_end, 980, 480, 0.5, z=5, sfx=""))
    # S5 four faces, nothing but punctuation --------------------------------
    t_end = S("names")
    it.append(It(P_FACES, S("faces"), t_end, 540, 760, 1.0, enter="slide_u", z=2))
    words(it, "faces", [(0, "4 FACES", 540, 330, dict(size=190, tilt=-0.04))], t_end)
    words(it, "faces", [(8, "PUNCTUATION!", 560, 1060, dict(size=120, **RED, tilt=0.04, sfx="boom"))], t_end)
    for k, (ch, x, y) in enumerate(((":", 150, 545), ("(", 390, 545), ("-", 680, 545), (".", 920, 545))):
        it.append(It(T(ch, 170, "#FFFFFF", "#1E2630", 0.2 * (k - 1.5)), w("faces", 6) + 0.12 * k, t_end, x, y,
                     1.0, enter="tumble", z=5, side=1 if x > 540 else -1, sfx="pop"))
    it.append(It(TYPE, w("faces", 8), t_end, 860, 1380, 0.9, 0.15, enter="drop", z=3, sfx="clank"))
    # S6 joy, melancholy, indifference, astonishment (four Just Needy clones) --
    t_end = S("monday")
    cell = {"joy": (250, 0), "mel": (750, 0), "ind": (250, 1), "ast": (750, 1)}
    labels = {"joy": "Joy", "mel": "Melancholy", "ind": "Indifference", "ast": "Astonishment"}
    for i, k in enumerate(("joy", "mel", "ind", "ast")):
        t0 = w("names", [0, 1, 2, 4][i]) - 0.04
        cx_, row = cell[k]
        fy, cy = 430 + row * 640, 800 + row * 640
        it.append(It(P_FACE[k], t0, t_end, cx_ - 70, fy, 1.05, (i - 1.5) * 0.06, z=3, sfx="pop"))
        it.append(It(F.quote_sticker(labels[k], 64, tilt=-0.05), t0 + 0.05, t_end, cx_ + 20, fy - 165, 1.0, z=5, sfx=""))
        if k == "ind":
            continue
        it.append(It(CLONE[k], t0, t_end, cx_ + 150, cy, 0.85, enter="drop", z=4, sfx="thud", ein=0.28))
    # indifference clone carries on into the Monday joke
    t_m = S("monday")
    x0, y0 = cell["ind"][0] + 150, 800 + 640
    it.append(It(CLONE["ind"], w("names", 2) - 0.04, S("flex"), x0, y0, 0.85, enter="drop", exit="slide_d",
                 z=4, ein=0.28, sfx="thud",
                 path=lambda t: {"x": lerp(x0, 540, ease_io(prog(t, t_m, t_m + 0.4))),
                                 "y": lerp(y0, JY - 40, ease_io(prog(t, t_m, t_m + 0.4))),
                                 "s": lerp(0.85, 1.7, ease_io(prog(t, t_m, t_m + 0.4)))}))
    words(it, "names", [(0, "STUDIES IN EMOTIONS", 540, 150, dict(size=90, **WHITE_T, t1=t_end))], t_end)
    # S7 just me on a Monday --------------------------------------------------
    t_end = S("flex")
    words(it, "monday", [(4, "JUST ME", 540, 240, dict(size=170, color="#B9C3CF", ink="#1E2630", tilt=-0.03))], t_end)
    it.append(It(CAL, w("monday", 7) - 0.05, t_end, 540, 720, 1.25, -0.06, enter="drop", z=3, sfx="thud"))
    # S8 printers out-drawing the cartoonists -------------------------------
    t_end = S("nocopy")
    it.append(It(P_HEAD, S("flex"), t_end, 540, 470, 1.0, -0.02, enter="slide_u", z=3))
    words(it, "flex", [(3, "FLEXING", 540, 240, dict(size=180, tilt=-0.04, sfx="boing"))], t_end)
    it.append(It(TYPE, w("flex", 6), t_end, 260, 830, 1.15, -0.08, enter="slide_l", z=3, sfx="clank"))
    words(it, "flex", [(6, "PRINTERS", 270, 1070, dict(size=95, color="#B8C2CC", ink="#1E2630")),
                       (8, "VS", 540, 820, dict(size=170, **RED, sfx="boom")),
                       (10, "ARTISTS", 820, 1070, dict(size=95, color="#FFC93C", ink="#3A2A05"))], t_end)
    it.append(It(PENCIL, w("flex", 10) - 0.05, t_end, 820, 830, 0.95, enter="slide_r", z=3, sfx="whoosh"))
    it.append(It(XMARK, E("flex") - 0.1, t_end, 820, 830, 0.95, z=5, sfx="bonk"))
    it.append(It(JN_VIC_FLEX, S("flex"), t_end, 540, JY + 40, JB, enter="slide_d", exit="slide_d", z=4, bob=0.2,
                 path=lambda t: {"y": JY + 40 - 30 * abs(math.sin(t * 6))}))
    # S9 'No copyright.' -----------------------------------------------------
    t_end = S("ahead")
    t_q = w("nocopy", 7)
    it.append(It(P_FULL, S("nocopy"), t_end, 540, 760, 1.15, enter="slide_u", z=2,
                 path=lambda t: {"y": lerp(760, 640, ease_io(prog(t, w("nocopy", 1), w("nocopy", 3))))}))
    it.append(It(ARROW, w("nocopy", 2), t_q, 900, 860, 0.8, math.pi / 2 + 0.3, enter="slide_r", z=4))
    it.append(It(P_NOCOPY, t_q - 0.04, t_end, 540, 1080, 1.25, -0.04, z=4, sfx="pop"))
    it.append(It(F.quote_sticker('"No copyright."', 130, tilt=-0.04), w("nocopy", 6), t_end, 540, 240, 1.0, z=6,
                 sfx="boom"))
    it.append(It(JN_VIC_SHOCK, w("nocopy", 7), t_end, 800, JY + 60, JB, enter="slide_r", exit="none", z=4))
    # S10 1881! way ahead of us (yellow) ------------------------------------
    t_end = T_YEL1 + 0.05
    words(it, "ahead", [(1, "1881!", 540, 300, dict(size=290, **RED, tilt=-0.05, sfx="boom")),
                        (6, "WAY AHEAD", 540, 520, dict(size=150, **WHITE_T, tilt=0.03))], t_end)
    it.append(It(JN_VIC_CHEER, S("ahead"), t_end, 380, 1520, 1.8, enter="none", exit="pop", z=4, bob=0,
                 path=lambda t: {"y": 1520 - 70 * abs(math.sin((t - S("ahead")) * 7))}))
    it.append(It(THUMB, w("ahead", 6), t_end, 830, 900, 1.05, 0.1, z=5, sfx="pop"))
    # S11 1982 :-) -------------------------------------------------------------
    t_end = S("japan")
    words(it, "smiley", [(1, "100 YEARS LATER", 540, 220, dict(size=105, **WHITE_T, t1=w("smiley", 5) - 0.05)),
                         (5, "1982", 540, 260, dict(size=250, color="#8FD0FF", ink="#082A4A", sfx="boom"))], t_end)
    it.append(It(PC, w("smiley", 7), t_end, 470, 860, 1.25, -0.03, enter="slide_u", z=2))
    t_side = w("smiley", 11)
    it.append(It(JN_NERD, S("smiley"), t_side, 800, JY, JB, enter="slide_r", exit="none", z=4))
    it.append(It(JN_NERD_TILT, t_side, t_end, 780, JY, JB, enter="none", exit="slide_r", z=4))
    it.append(It(T(":-)", 230, "#5CFF7A", "#0E1A12"), t_side - 0.05, t_end, 300, 1440, 1.0, z=5, sfx="pop",
                 path=lambda t: {"rot": (math.pi / 2) * ease_io(prog(t, t_side + 0.1, w("smiley", 12) + 0.2))}))
    it.append(It(T("SIDEWAYS?!", 120, "#FFFFFF", "#1E2630", -0.05), w("smiley", 12), t_end, 560, 470, 1.0, z=6))
    # S12 late 90s, Japanese phones -------------------------------------------
    t_end = S("name")
    words(it, "japan", [(3, "LATE 90s", 540, 220, dict(size=170, color="#FF8FD8", ink="#3A0530", tilt=-0.03))], t_end)
    it.append(It(FLAG, w("japan", 5), t_end, 300, 560, 0.95, -0.06, z=3, sfx="pop"))
    it.append(It(FLIP, w("japan", 6), t_end, 740, 950, 1.15, 0.08, enter="slide_u", z=2, sfx="beep2"))
    words(it, "japan", [(12, "EMOJI!", 320, 1180, dict(size=170, tilt=0.05, sfx="sparkle"))], t_end)
    it.append(It(JN_HOLD, S("japan"), t_end, 240, JY + 60, JB, enter="slide_l", exit="slide_d", z=4))
    # S13 emoji != emotion ------------------------------------------------------
    t_end = S("end")
    t_9 = w("name", 9)
    words(it, "name", [(2, "EMOJI", 540, 230, dict(size=180, color="#FFE24A"))], t_end)
    it.append(It(NEQ, w("name", 4), t_9, 540, 440, 0.75, z=5, sfx="bonk"))
    words(it, "name", [(8, "EMOTION", 540, 640, dict(size=160, **RED, t1=t_9))], t_9)
    it.append(It(F.quote_sticker("e = picture", 118), w("name", 12) - 0.05, t_end, 540, 520, 1.0, z=6, sfx="pop"))
    it.append(It(F.quote_sticker("moji = character", 118), w("name", 13), t_end, 540, 690, 1.0, z=6, sfx="pop"))
    it.append(It(SMILEY, w("name", 12), t_end, 220, 950, 0.6, z=3, sfx="ding"))
    it.append(It(T("A", 170, "#FFFFFF", "#1E2630", 0.1), w("name", 13), t_end, 860, 950, 1.0, z=3, sfx="pop"))
    it.append(It(JN_SHRUG, S("name"), t_end, 540, JY + 40, JB, enter="tumble", exit="slide_d", z=4, side=1))
    # S14 almost 150 years old -> now you know why I say... (loops to the hook)
    t_end = T_LOOP + 0.05
    it.append(It(P_FACES, S("end"), t_end, 540, 800, 0.95, enter="slide_u", z=2))
    words(it, "end", [(10, "~150", 540, 290, dict(size=280, color="#F2C14E", ink="#4A2A05", tilt=-0.04, sfx="boom")),
                      (11, "YEARS OLD", 540, 500, dict(size=150, **WHITE_T, tilt=0.03)),
                      (14, "NOW YOU KNOW", 540, 1110, dict(size=120, color="#7CE07C", ink="#0B3A12", sfx="tada"))],
          t_end)
    it.append(It(JN_COOL, S("end"), t_end, 540, JY + 60, JB, enter="slide_d", exit="pop", z=4))
    it.sort(key=lambda i: i.z)
    return it


ITEMS = build_items()
CUTS = sorted({S(l) for l in LN} | {w("puck", 9), w("monday", 0)})
EXTRA_SFX = [("rip", T_OPEN), ("rip", T_YEL0), ("rip", T_YEL1), ("rip", T_LOOP), ("scratch", S("nope") - 0.05),
             ("gasp", w("puck", 9) + 0.05), ("crickets", w("monday", 7) + 0.25), ("click", w("smiley", 8)),
             ("click", w("smiley", 8) + 0.09), ("click", w("smiley", 8) + 0.17), ("click", w("smiley", 8) + 0.3),
             ("beep2", w("japan", 7)), ("cheer", w("ahead", 1) + 0.15), ("wah", E("monday") - 0.25),
             ("whoosh", S("names")), ("thud", S("flex") + 0.3)]
SHAKES = [(w("puck", 2) + 0.18, 0.3, 14), (w("nope", 1), 0.3, 18), (w("nocopy", 6), 0.35, 16),
          (w("ahead", 1), 0.4, 20), (w("smiley", 5) + 0.15, 0.2, 10), (w("end", 10), 0.3, 14),
          (w("hook", 6) + 0.18, 0.25, 12)]


# ------------------------------------------------------------------ background
_GRID = None


def grid():
    global _GRID
    if _GRID is None:
        n = 3400
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, n, n)
        c = cairo.Context(s)
        c.set_source_rgb(0.885, 0.905, 0.94)
        c.paint()
        for k in range(0, n, 44):
            major = (k // 44) % 5 == 0
            c.set_source_rgba(0.62, 0.71, 0.82, 0.75 if major else 0.42)
            c.set_line_width(3.2 if major else 1.6)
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
    base = [-0.16, 0.12, -0.06, 0.18, -0.2, 0.08, -0.12, 0.15, -0.04, 0.2, -0.14, 0.06, -0.18, 0.1, -0.08]
    a_now = base[idx % len(base)]
    a_prev = base[(idx - 1) % len(base)]
    tc = CUTS[idx - 1] if idx else 0
    k = ease_out(prog(t, tc, tc + 0.35))
    return lerp(a_prev, a_now, k) if idx else a_now, idx


def draw_bg(cx, t):
    a, idx = bg_angle(t)
    cx.save()
    cx.translate(W / 2, H / 2)
    m = cairo.Matrix(1.0, 0.0, -0.18 * math.sin(a * 3), 0.82, 0, 0)  # mild skew = perspective feel
    cx.transform(m)
    cx.rotate(a)
    cx.translate(-1700 + (t * 14) % 44, -1700 + (t * 22) % 44)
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
    cx.rotate(a * 0.5)
    for k in range(-1400, 1400, 66):
        cx.move_to(k, -1400)
        cx.line_to(k, 1400)
        cx.move_to(-1400, k)
        cx.line_to(1400, k)
    cx.set_source_rgba(1, 1, 1, 0.14)
    cx.set_line_width(2.5)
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


def frame(t):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cx = cairo.Context(s)
    draw_bg(cx, t)
    for seg in COLOR_SEGS:
        draw_color(cx, t, seg)
    cx.save()
    for t0, d, amp in SHAKES:
        if t0 <= t < t0 + d:
            k = (1 - (t - t0) / d) * amp
            cx.translate(k * noise1(t * 40, 21), k * noise1(t * 40, 22))
    for i in ITEMS:
        i.draw(cx, t)
    cx.restore()
    s.flush()
    return s


def sfx_events():
    ev = []
    for i in ITEMS:
        if i.sfx and i.enter != "none" or (i.sfx and i.enter == "none"):
            ev.append((i.sfx, round(max(0.0, i.t0), 3)))
        if i.sfx_out:
            ev.append((i.sfx_out, round(i.t1 - i.eout, 3)))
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
