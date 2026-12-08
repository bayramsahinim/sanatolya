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
        s *= 1.0 + 0.05 * self.bob * min(1.0, (t - self.t0) / 3.0)  # slow 'camera push' while on screen
        x += (t - self.t0) * 6 * self.bob * (1 if self.seed % 2 else -1)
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
# Reference grammar (measured on 10 reference Shorts, 1 frame/s): ~1.8 elements per frame, the biggest
# ~70% of the frame width; host on screen in ~30-40% of frames; titles in ~40%; real photos in ~30%.
# Titles are red with a dark rim; intro words appear one at a time; the rest is mostly pictures.
def T(txt, size=150, color="#FF0000", ink="#111111", tilt=0.0):
    return A.text_sticker(txt, size, color, ink, tilt)


IMG = os.path.join(ROOT, "assets", "img")
SCAN = os.path.join(IMG, "puck_1881_typographical_art.png")
FACE_BOX = {"joy": (22, 226, 98, 290), "mel": (130, 226, 206, 290), "ind": (232, 226, 324, 290),
            "ast": (352, 226, 436, 290)}
P_FULL = F.photo_sticker("full", SCAN, None, 980)
P_BLUR = F.photo_sticker("full", SCAN, None, 980, blur=11)
P_FACES = F.photo_sticker("faces", SCAN, (0, 222, 452, 318), 1000)
P_NOCOPY = F.photo_sticker("nocopy", SCAN, (268, 202, 400, 224), 900)
P_FACE = {k: F.photo_sticker("f_" + k, SCAN, b, 230, border=10, pad=12) for k, b in FACE_BOX.items()}
PH_BREAD = F.photo_color("bread_cut", os.path.join(IMG, "cut", "bread.png"), 860)
PH_PHONE = F.photo_color("phone_cut", os.path.join(IMG, "cut", "smartphone.png"), 760)
PH_TYPE = F.photo_color("letterpress", os.path.join(IMG, "letterpress.jpg"), 640, box=(0, 120, 683, 900))
PH_PRESS = F.photo_color("press_cut", os.path.join(IMG, "cut", "press.png"), 700)
PH_JAPAN = F.photo_color("japan", os.path.join(IMG, "japan.jpg"), 880)

SMILEY = A.sticker("smiley", 320, 320, F.draw_smiley)
OLD_SMILEY = A.sticker("old_smiley", 360, 420, lambda c: (c.translate(0, -50), F.draw_old_smiley(c)))
PC = A.sticker("pc", 480, 420, F.draw_computer)
PC_BLANK = A.sticker("pc_blank", 480, 420, lambda c: F.draw_computer(c, ""))
FLIP = A.sticker("flip", 220, 620, F.draw_flip_phone)
PENCIL = A.sticker("pencil", 420, 320, F.draw_pencil)
THUMB = A.sticker("thumb", 320, 320, F.draw_thumbs_up)
CAL = A.sticker("cal", 320, 360, F.draw_calendar)
NEQ = A.sticker("neq", 260, 280, F.draw_neq)
QMARK = A.sticker("qmark", 220, 320, F.draw_question)
XMARK = A.sticker("x", 260, 260, A.draw_x)
BURST_X = A.sticker("burst_x", 360, 360, lambda c: A.draw_burst(c, mark="!"))

L = A.Look
JB = 1.9           # host scale when he has the frame to himself (~55% of the width, like the reference)
JY = 1560
JN_THINK = JN("think", L(Expr(look=(-0.4, -0.5), brows=0.4, mouth="flat")))
JN_VIC_FLEX = JN("angry", L(Expr(look=(0, -0.2), mouth="grin")), "victorian")
JN_VIC_CHEER = JN("angry", L(Expr(look=(0.2, -0.4), mouth="grin")), "victorian")
JN_VIC_WAVE = JN("wave", L(Expr(look=(-0.3, -0.3), mouth="smile")), "victorian")
CLONE = {"joy": JN("wave", L(Expr(look=(0, -0.2), mouth="grin")), talk=False),
         "mel": JN("slump", L(Expr(look=(0, 0.3), mouth="frown"), eyes="tears", tilt=0.12), talk=False),
         "ind": JN("cross", L(Expr(look=(0, 0), mouth="flat"), eyes="squint"), talk=False),
         "ast": JN("shrug", L(Expr(look=(0, -0.4), mouth="o"), eyes="shock", tilt=-0.06), talk=False)}
JN_MONDAY = JN("cross", L(Expr(look=(0, 0), mouth="flat"), eyes="squint"))
JN_NERD = JN("point", L(Expr(look=(0.5, -0.5), brows=0.3, mouth="smile")), "nerd")
JN_NERD_TILT = JN("shrug", L(Expr(look=(0, 0), mouth="smile"), tilt=1.25), "nerd")
JN_SHRUG = JN("shrug", L(Expr(brows=0.5, mouth="smile"), tilt=0.12))
JN_COOL = JN("cross", L(Expr(mouth="grin"), sunglasses=True))

RED = dict(color="#FF0000", ink="#111111")
QUOTE = "#E2231A"


def title(it, t0, t1, txt, y=250, size=190, tilt=0.0, sfx="pop", **kw):
    st = T(txt, size, kw.get("color", "#FF0000"), kw.get("ink", "#111111"), tilt)
    it.append(It(st, t0 - 0.03, t1, 540, y, min(1.0, 520 / st[1]), enter=kw.get("enter", "pop"), exit=kw.get("exit", "pop"), z=6, sfx=sfx, path=kw.get("path")))


# ------------------------------------------------------------------ background segments
TEAR = 0.38
T_OPEN = S("thought") - 0.12
T_YEL0, T_YEL1 = S("ahead") - 0.1, S("smiley") - 0.12
T_LOOP = w("end", 17) - 0.05
COLOR_SEGS = [(-1.0, T_OPEN, (0.16, 0.45, 0.95), (0.2, 0.86, 0.62)),
              (T_YEL0, T_YEL1, (1.0, 0.82, 0.18), (1.0, 0.55, 0.15)),
              (T_LOOP, DUR + 5, (0.16, 0.45, 0.95), (0.2, 0.86, 0.62))]


def build_items():
    it = []
    # 1 hook (colour): one title word at a time; emoji grows a beard on "older"; bread drops ----------
    t_end = T_OPEN + 0.05
    title(it, w("hook", 1), w("hook", 4), "FIRST EMOJI", y=270, size=260)
    title(it, w("hook", 4), w("hook", 6), "OLDER", y=270, size=300, sfx="boing")
    title(it, w("hook", 6), t_end, "THAN BREAD?!", y=270, size=260)
    t_old = w("hook", 4)
    it.append(It(SMILEY, -0.05, t_old, 540, 900, 2.3, enter="pop", exit="none", z=3, sfx="pop"))
    it.append(It(OLD_SMILEY, t_old, t_end, 540, 900, 2.0, enter="none", z=3, sfx="poof",
                 path=lambda t: {"x": lerp(540, 300, ease_io(prog(t, w("hook", 6) - 0.1, w("hook", 6) + 0.25))),
                                 "s": lerp(2.0, 1.35, ease_io(prog(t, w("hook", 6) - 0.1, w("hook", 6) + 0.25)))}))
    it.append(It(PH_BREAD, w("hook", 6), t_end, 700, 1330, 0.9, 0.06, enter="drop", z=4, sfx="thud"))
    # 2 "I always assumed... some phone company in the nineties" -------------------------------------
    t_end = S("puck")
    t_ph = w("thought", 9)
    it.append(It(JN_THINK, S("thought"), t_ph, 540, JY, JB, enter="slide_d", exit="slide_d", z=4))
    it.append(It(PH_PHONE, t_ph - 0.05, t_end, 540, 860, 1.0, -0.05, enter="slide_r", exit="slide_l", z=2))
    title(it, w("thought", 13), w("nope", 1), "90s", size=260, tilt=-0.05)
    # 3 but nope
    it.append(It(XMARK, w("nope", 1) - 0.03, t_end, 540, 860, 2.4, z=5, sfx="bonk"))
    # 4 1881 / a humor magazine / printed THIS (blurred, then revealed) ------------------------------
    t_this = w("puck", 9)
    it.append(It(T("1881", 330, **RED, tilt=-0.04), w("puck", 2), w("puck", 5), 540, 900, 1.0, enter="drop",
                 z=6, sfx="boom"))
    it.append(It(P_BLUR, w("puck", 5), t_this + 0.05, 540, 900, 1.0, enter="slide_u", exit="none", z=2))
    it.append(It(QMARK, w("puck", 7), t_this + 0.05, 540, 900, 1.3, z=3, sfx="boing"))
    it.append(It(T("PUCK", 150, tilt=0.04), w("puck", 7), t_this, 540, 300, 1.0, z=6, sfx="pop"))
    it.append(It(P_FULL, t_this, S("faces") + 0.25, 540, 900, 1.0, enter="none", exit="none", z=2, sfx="sparkle",
                 path=lambda t: {"s": lerp(1.0, 1.06, prog(t, t_this, S("faces")))}))
    # 5 four little faces ... nothing but punctuation -------------------------------------------------
    t_end = S("names")
    t_p = w("faces", 6)
    it.append(It(P_FACES, S("faces"), t_p, 540, 900, 1.02, enter="pop", z=3, sfx="pop"))
    title(it, w("faces", 0), t_p, "4 FACES", size=210)
    it.append(It(PH_TYPE, t_p, t_end, 540, 940, 1.0, 0.04, enter="slide_r", z=2, sfx="whoosh"))
    for k, (ch, x, y, r) in enumerate(((":", 250, 420, -0.2), ("(", 540, 380, 0.1), ("-", 830, 420, 0.25))):
        it.append(It(T(ch, 230, tilt=r), w("faces", 8) + 0.1 * k, t_end, x, y, 1.0, enter="tumble", z=5,
                     side=1 if x > 540 else -1, sfx="pop"))
    # 6 joy, melancholy, indifference, astonishment: four Just Needy clones --------------------------
    t_end = S("monday")
    cell = {"joy": (290, 660), "mel": (810, 660), "ind": (290, 1380), "ast": (810, 1380)}
    labels = {"joy": "Joy", "mel": "Melancholy", "ind": "Indifference", "ast": "Astonishment"}
    t_m = S("monday")
    for i, k in enumerate(("joy", "mel", "ind", "ast")):
        t0 = w("names", [0, 1, 2, 4][i]) - 0.04
        x, y = cell[k]
        it.append(It(P_FACE[k], t0, t_end, x - 140, y - 230, 0.85, (i - 1.5) * 0.08, z=5, sfx=""))
        it.append(It(F.quote_sticker(labels[k], 66, QUOTE, tilt=-0.04), t0 + 0.05, t_end, x, y + 270, 1.0, z=6,
                     sfx=""))
        if k == "ind":   # this one walks on into the Monday joke
            it.append(It(CLONE[k], t0, t_m + 0.4, x, y, 0.95, enter="drop", exit="none", z=4, ein=0.28, sfx="thud",
                         path=lambda t, x=x, y=y: {"x": lerp(x, 540, ease_io(prog(t, t_m, t_m + 0.4))),
                                                   "y": lerp(y, JY, ease_io(prog(t, t_m, t_m + 0.4))),
                                                   "s": lerp(0.95, JB, ease_io(prog(t, t_m, t_m + 0.4)))}))
        else:
            it.append(It(CLONE[k], t0, t_end, x, y, 0.95, enter="drop", z=4, ein=0.28, sfx="thud"))
    # 7 just me on a Monday --------------------------------------------------------------------------
    t_end = S("flex")
    it.append(It(JN_MONDAY, t_m + 0.4, t_end + 0.3, 540, JY, JB, enter="none", exit="slide_d", z=4))
    it.append(It(CAL, w("monday", 7) - 0.05, t_end + 0.45, 540, 560, 1.6, -0.06, enter="drop", z=3, sfx="thud"))
    # 8 flexing: printers vs cartoonists ---------------------------------------------------------------
    t_end = S("nocopy")
    t_pr, t_ca = w("flex", 6), w("flex", 9)
    it.append(It(JN_VIC_FLEX, S("flex") + 0.3, t_pr, 540, JY, JB, enter="slide_d", exit="slide_d", z=4, bob=0,
                 path=lambda t: {"y": JY - 40 * abs(math.sin(t * 7))}))
    title(it, w("flex", 3), t_pr, "FLEXING", size=200, sfx="boing")
    it.append(It(PH_PRESS, t_pr - 0.05, t_end, 540, 900, 1.15, -0.04, enter="slide_l", exit="slide_l", z=2,
                 sfx="clank"))
    it.append(It(PENCIL, t_ca, t_end, 800, 1420, 0.95, enter="slide_r", z=4, sfx="whoosh"))
    it.append(It(XMARK, w("flex", 11) - 0.05, t_end, 800, 1420, 1.0, z=5, sfx="bonk"))
    # 9 'No copyright.' ------------------------------------------------------------------------------
    t_end = S("ahead") - 0.05
    t_q = w("nocopy", 6)
    it.append(It(P_FULL, S("nocopy"), t_q, 540, 900, 1.0, enter="slide_u", exit="none", z=2,
                 path=lambda t: {"y": lerp(900, 760, ease_io(prog(t, w("nocopy", 1), w("nocopy", 3)))),
                                 "s": lerp(1.0, 1.08, ease_io(prog(t, w("nocopy", 1), w("nocopy", 3))))}))
    it.append(It(P_NOCOPY, t_q - 0.04, t_end, 540, 980, 1.0, -0.03, z=4, sfx="pop"))
    it.append(It(F.quote_sticker('"No copyright."', 140, QUOTE, tilt=-0.04), w("nocopy", 7), t_end, 540, 560, 1.0,
                 z=6, sfx="boom"))
    # 10 IN 1881! way ahead of us (yellow) -----------------------------------------------------------
    t_end = T_YEL1 + 0.05
    title(it, w("ahead", 1), t_end, "1881!", size=300, tilt=-0.05, sfx="boom")
    it.append(It(JN_VIC_CHEER, S("ahead"), t_end, 540, JY + 40, 2.05, enter="slide_d", exit="pop", z=4, bob=0,
                 path=lambda t: {"y": JY + 40 - 80 * abs(math.sin((t - S("ahead")) * 7))}))
    it.append(It(THUMB, w("ahead", 6), t_end, 840, 760, 1.15, 0.12, z=5, sfx="pop"))
    # 11 100 years later, 1982, a professor typed the first sideways smiley -------------------------
    t_end = S("japan")
    t_pf, t_sm = w("smiley", 7), w("smiley", 10)
    title(it, w("smiley", 1), w("smiley", 5), "100 YEARS LATER", size=120)
    it.append(It(T("1982", 330, **RED, tilt=-0.04), w("smiley", 5), t_pf, 540, 900, 1.0, enter="drop", z=6,
                 sfx="boom"))
    it.append(It(JN_NERD, t_pf, t_sm, 540, JY, JB, enter="slide_d", exit="slide_d", z=4))
    it.append(It(PC_BLANK, t_pf + 0.15, w("smiley", 8) + 0.2, 540, 700, 1.25, -0.03, enter="slide_u", exit="none",
                 z=2, sfx="whoosh"))
    it.append(It(PC, w("smiley", 8) + 0.2, t_sm, 540, 700, 1.25, -0.03, enter="none", exit="pop", z=2))
    t_rot = w("smiley", 11)
    it.append(It(T(":-)", 330, "#5CFF7A", "#0E1A12"), t_sm, t_end, 540, 820, 1.0, z=5, sfx="pop",
                 path=lambda t: {"rot": (math.pi / 2) * ease_io(prog(t, t_rot, t_rot + 0.5))}))
    it.append(It(JN_NERD_TILT, t_rot + 0.15, t_end, 760, JY + 60, 1.6, enter="slide_r", exit="slide_r", z=4))
    # 12 late nineties, Japanese phone companies, the first real emoji -------------------------------
    t_end = S("name")
    t_jp, t_em = w("japan", 5), w("japan", 9)
    title(it, w("japan", 3), t_jp, "LATE 90s", size=220)
    it.append(It(PH_JAPAN, t_jp, t_em, 540, 900, 1.0, 0.04, enter="slide_r", exit="slide_l", z=2, sfx="whoosh"))
    it.append(It(FLIP, t_em, t_end, 540, 980, 1.55, 0.06, enter="slide_u", z=2, sfx="beep2"))
    it.append(It(BURST_X, w("japan", 12), t_end, 830, 520, 0.6, z=5, sfx="sparkle"))
    # 13 emoji != emotion; e = picture, moji = character ---------------------------------------------
    t_end = S("end")
    t_e, t_j = w("name", 4), w("name", 9)
    it.append(It(JN_SHRUG, S("name"), t_e, 540, JY, JB, enter="slide_d", exit="slide_d", z=4))
    it.append(It(T("EMOJI", 200, "#FFD23F", "#3A1408"), t_e, t_end, 540, 420, 1.0, z=6, sfx="pop"))
    it.append(It(NEQ, w("name", 7), t_j, 540, 700, 1.1, z=5, sfx="bonk"))
    it.append(It(T("EMOTION", 190, tilt=0.03), w("name", 8), t_j, 540, 980, 1.0, z=6, sfx="pop"))
    it.append(It(SMILEY, w("name", 12), t_end, 300, 820, 0.9, z=3, sfx="ding"))
    it.append(It(F.quote_sticker("e = picture", 120, QUOTE), w("name", 12), t_end, 600, 1060, 1.0, z=6, sfx="pop"))
    it.append(It(T("A", 230, "#FFFFFF", "#1E2630", 0.1), w("name", 13), t_end, 800, 820, 1.0, z=3, sfx="pop"))
    it.append(It(F.quote_sticker("moji = character", 120, QUOTE), w("name", 13), t_end, 540, 1260, 1.0, z=6,
                 sfx="pop"))
    # 14 almost 150 years old -> and now you know why I say... (rips back to the hook's colour) -------
    t_end = T_LOOP + 0.05
    t_k = w("end", 13)
    it.append(It(P_FACES, S("end"), t_k, 540, 900, 1.0, enter="slide_u", z=2))
    title(it, w("end", 10), t_k, "~150 YEARS", size=170, tilt=-0.03, sfx="boom")
    it.append(It(JN_VIC_WAVE, S("end"), t_k, 540, JY + 80, 1.5, enter="slide_d", exit="slide_d", z=4))
    it.append(It(JN_COOL, t_k, t_end, 540, JY, JB, enter="pop", exit="pop", z=4))
    title(it, t_k + 0.1, t_end, "NOW YOU KNOW", size=150, color="#7CE07C", ink="#0B3A12", sfx="tada")
    it.sort(key=lambda i: i.z)
    return it


ITEMS = build_items()
CUTS = sorted({S(l) for l in LN} | {w("puck", 9), w("faces", 6), w("flex", 6), w("smiley", 7), w("japan", 5),
                                    w("japan", 9), w("end", 13)})
EXTRA_SFX = [("rip", T_OPEN), ("rip", T_YEL0), ("rip", T_YEL1), ("rip", T_LOOP), ("scratch", S("nope") - 0.05),
             ("gasp", w("puck", 9) + 0.05), ("crickets", w("monday", 7) + 0.25), ("click", w("smiley", 8)),
             ("click", w("smiley", 8) + 0.09), ("click", w("smiley", 8) + 0.17), ("click", w("smiley", 8) + 0.3),
             ("cheer", w("ahead", 1) + 0.15)]
SHAKES = [(w("puck", 2) + 0.18, 0.3, 14), (w("nope", 1), 0.3, 18), (w("nocopy", 7), 0.35, 16),
          (w("ahead", 1), 0.4, 20), (w("smiley", 5) + 0.18, 0.25, 12), (w("end", 10), 0.3, 14),
          (w("hook", 6) + 0.18, 0.25, 12)]

# ------------------------------------------------------------------ background
_GRID = None


CELL = 128  # reference grid: ~1/8 of the frame width, lines ~25 grey levels below the paper
DRIFT = (110, 160)  # px/s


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
    return lerp(a_prev, a_now, k) if idx else a_now, idx


def draw_bg(cx, t):
    a, idx = bg_angle(t)
    cx.save()
    cx.translate(W / 2, H / 2)
    m = cairo.Matrix(1.0, 0.0, -0.18 * math.sin(a * 3), 0.82, 0, 0)  # mild skew = perspective feel
    cx.transform(m)
    cx.rotate(a)
    cx.scale(1.0 + 0.03 * math.sin(t * 0.35), 1.0 + 0.03 * math.sin(t * 0.35))  # slow camera breathing
    cx.translate(-1800 + (t * DRIFT[0]) % CELL, -1800 + (t * DRIFT[1]) % CELL)  # constant drift, like the refs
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
    cx.translate((t * DRIFT[0]) % CELL, (t * DRIFT[1]) % CELL)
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
    """Reference-style restless camera: every shot slowly pushes in, drifts and turns a little, so the
    picture never freezes (refs: frame-to-frame change never drops near zero)."""
    idx = sum(1 for c in CUTS if c <= t)
    t0 = CUTS[idx - 1] if idx else 0.0
    t1 = CUTS[idx] if idx < len(CUTS) else DUR
    u = (t - t0) / max(0.5, t1 - t0)
    sg = 1 if idx % 2 else -1
    z = 1.0 + 0.09 * u
    rot = sg * (0.035 * u - 0.012)
    return z, rot, sg * 60 * (u - 0.5), -40 * (u - 0.5)


def frame(t):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cx = cairo.Context(s)
    draw_bg(cx, t)
    for seg in COLOR_SEGS:
        draw_color(cx, t, seg)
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
