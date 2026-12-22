"""Shot list + frame renderer for the GTA-age short (1080x1920, 30 fps).

Every beat is keyed to a narration word (build/gta_age/timing.json), so re-recording
the voice re-times the whole picture. Items enter/exit with pop, slide or drop moves and
carry their own sound effect, which mix.py reads from build/gta_age/sfx.json.

usage: python -m episodes.gta_age.render still 3.2 [5.0 ...]   # PNG stills
       python -m episodes.gta_age.render video                 # silent render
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
from episodes.gta_age import art as G
from episodes.jeans_pocket import art as A

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUILD = os.path.join(ROOT, "build", "gta_age")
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
# Reference grammar: 1-2 big elements per beat (main one ~70-90% of the width), host on screen ~35%,
# 1-2 word titles ~40% of the time, real photos ~30% (cut out along the object; scenes stay rectangles).
def T(txt, size=150, color="#FF0000", ink="#111111", tilt=0.0):
    return A.text_sticker(txt, size, color, ink, tilt)


IMG = os.path.join(ROOT, "assets", "img")
CUT = os.path.join(IMG, "cut")
R6 = os.path.join(IMG, "gta6")  # official Rockstar screenshots: silent, brief, commentary
PH_BABY = F.photo_color("baby_pout_cut", os.path.join(CUT, "baby_pout.png"), 860)
LOGO5 = F.photo_color("logo_gta5", os.path.join(R6, "logo_gta5.png"), 960, border=12)
LOGO6 = F.photo_color("logo_gta6", os.path.join(R6, "logo_gta6.png"), 720, border=14)
PH_CREW = F.photo_color("gta5_crew", os.path.join(R6, "gta5_crew.png"), 900)
ESRB_M = F.photo_color("esrb_m", os.path.join(R6, "esrb_m.png"), 420, border=14)
PEGI18 = F.photo_color("pegi_18", os.path.join(R6, "pegi_18.png"), 420, border=14)
PH_SKY = F.photo_color("gta_skyline", os.path.join(R6, "skyline.jpg"), 960)
CALC = A.sticker("calc", 380, 540, G.draw_calculator)
PH_CTRL = F.photo_color("ctrl_cut", os.path.join(CUT, "controller.png"), 820)
PH_CASH = F.photo_color("cash_cut", os.path.join(CUT, "cash.png"), 900)
PH_TROPHY = F.photo_color("trophy_cut", os.path.join(CUT, "trophy.png"), 520)
PH_CAKE = F.photo_color("cake", os.path.join(IMG, "cake.jpg"), 900, box=(0, 40, 1024, 600))
PH_OLD = F.photo_color("baby_old", os.path.join(CUT, "baby_old.png"), 560)  # the baby, aged by the wait
PH_DUO = F.photo_color("gta_duo_cut", os.path.join(CUT, "gta_duo.png"), 980)
PH_CAR = F.photo_color("gta_car_cut", os.path.join(CUT, "gta_car.png"), 960)
PH_DOG = F.photo_color("gta_dog_cut", os.path.join(CUT, "gta_dog.png"), 760)
PH_SIGN = F.photo_color("gta_sign", os.path.join(R6, "vice_sign.jpg"), 960)

AGE17 = A.sticker("age17", 340, 340, G.draw_age_sign)
AGE18 = A.sticker("age18", 340, 340, lambda c: G.draw_age_sign(c, "18"))
CAL13 = A.sticker("cal13", 340, 400, G.draw_cal_year)
CAL26 = A.sticker("cal26", 340, 400, lambda c: G.draw_cal_year(c, "NOV", "2026", "#2F7BEA"))
CAL30 = A.sticker("cal30", 340, 400, lambda c: G.draw_cal_year(c, "SEP", "2030", "#22A35A"))
BACKPACK = A.sticker("backpack", 320, 400, G.draw_backpack)
CAP = A.sticker("cap", 460, 280, G.draw_grad_cap)
XMARK = A.sticker("x", 260, 260, A.draw_x)

L = A.Look
JB = 1.9
JY = 1560
JN_THINK = JN("think", L(Expr(look=(-0.4, -0.5), brows=0.4, mouth="flat")))
JN_HURT = JN("slump", L(Expr(look=(0, 0.2), brows=0.6, mouth="frown"), eyes="tears", tilt=0.1))
JN_SAD = JN("slump", L(Expr(look=(0, 0.3), mouth="frown"), eyes="tears", tilt=-0.08))
JN_RAGE = JN("angry", L(Expr(look=(0, -0.2), mouth="o"), angry=True, eyes="shock"))
JN_BEARD = JN("cross", L(Expr(look=(0, 0), mouth="flat"), eyes="squint"), "beard")
JN_SHRUG = JN("shrug", L(Expr(brows=0.5, mouth="smile"), tilt=0.12))


def title(it, t0, t1, txt, y=300, size=240, tilt=0.0, sfx="", **kw):
    st = T(txt, size, kw.get("color", "#FF0000"), kw.get("ink", "#111111"), tilt)
    it.append(It(st, t0 - 0.03, t1, 540, y, min(1.0, 980 / (2 * st[1])), enter=kw.get("enter", "pop"),
                 exit=kw.get("exit", "pop"), z=6, sfx=sfx, path=kw.get("path")))


# ------------------------------------------------------------------ background segments
TEAR = 0.38
HOOK_TOP, HOOK_BOT = (0.45, 0.18, 0.86), (1.0, 0.36, 0.58)
T_OPEN = S("math") - 0.12
T_Y0, T_Y1 = w("wait", 10) - 0.08, S("beard") - 0.1
T_G0, T_G1 = S("money") - 0.06, S("end") - 0.1
T_LOOP = w("end", 9) - 0.1
COLOR_SEGS = [(-1.0, T_OPEN, HOOK_TOP, HOOK_BOT),
              (T_Y0, T_Y1, (1.0, 0.84, 0.2), (1.0, 0.56, 0.16)),
              (T_G0, T_G1, (0.18, 0.78, 0.42), (0.1, 0.5, 0.36)),
              (T_LOOP, DUR + 5, HOOK_TOP, HOOK_BOT)]


def build_items():
    it = []
    # 1 hook: the baby, "BORN / GTA 5 / CAN'T BUY", then GTA 6 (Jason & Lucia) gets an X -------------------
    t_end = T_OPEN + 0.05
    it.append(It(PH_BABY, -0.6, w("hook", 11), 540, 1080, 1.0, -0.04, enter="none", exit="slide_l", z=3))
    title(it, w("hook", 1), w("hook", 4), "BORN", size=300)
    it.append(It(LOGO5, w("hook", 4) - 0.03, w("hook", 9), 540, 300, 1.0, -0.03, enter="pop", exit="pop", z=6))
    title(it, w("hook", 9), t_end, "CAN'T BUY", size=260, tilt=0.03)
    it.append(It(LOGO6, w("hook", 11) - 0.05, t_end, 540, 1150, 1.0, 0.03, enter="slide_u", z=3))
    it.append(It(XMARK, w("hook", 12), t_end, 760, 1360, 1.5, z=5, sfx="bonk"))
    # 2 the math: GTA 5 (old controller, Sep 2013) -> GTA 6 (car, Nov 2026) --------------------------------
    it.append(It(JN_THINK, S("math"), w("math", 9), 540, JY, JB, enter="slide_d", exit="none", z=4))
    it.append(It(CALC, S("math") + 0.05, w("math", 12), 540, 680, 1.35, -0.06, enter="drop", exit="slide_l", z=3,
                 sfx="thud"))
    title(it, S("math") + 0.05, w("math", 9), "THE MATH", y=230, size=260, tilt=0.03)
    title(it, w("math", 9), w("math", 12), "OUCH", y=230, size=300, tilt=-0.04)
    it.append(It(JN_HURT, w("math", 9), w("math", 12), 540, JY, JB, enter="none", exit="slide_d", z=4))
    t_b = w("math", 19) + 0.1
    it.append(It(PH_CREW, w("math", 12) - 0.05, t_b, 540, 720, 1.0, -0.04, enter="slide_r", exit="slide_l", z=3))
    it.append(It(LOGO5, w("math", 12) - 0.05, t_b, 540, 230, 0.85, 0.03, enter="pop", exit="slide_l", z=5))
    it.append(It(CAL13, w("math", 17) - 0.05, t_b, 540, 1380, 1.45, 0.05, enter="drop", exit="slide_l", z=4,
                 sfx="thud"))
    t_end = S("years") + 0.05
    it.append(It(LOGO6, w("math", 20) - 0.05, t_end, 540, 720, 1.05, 0.03, enter="slide_r", exit="slide_l", z=3,
                 sfx="whoosh"))
    it.append(It(CAL26, w("math", 26) - 0.05, t_end, 540, 1380, 1.45, -0.05, enter="drop", exit="slide_l", z=4,
                 sfx="thud"))
    # 3 thirteen years -> the baby is now in middle school ----------------------------------------------------
    t_bb = w("years", 6)
    title(it, w("years", 1), t_bb, "13 YEARS", y=520, size=300, tilt=-0.04, sfx="boom")
    it.append(It(PH_CAKE, w("years", 1), t_bb, 540, 1200, 1.0, 0.04, enter="slide_u", exit="slide_d", z=3))
    t_end = S("rating") + 0.05
    it.append(It(PH_BABY, t_bb - 0.05, t_end, 540, 1150, 1.0, -0.04, enter="pop", exit="slide_l", z=3))
    it.append(It(CAP, w("years", 16) - 0.05, t_end, 540, 830, 0.85, -0.12, enter="drop", exit="slide_l", z=5,
                 sfx="pop"))
    it.append(It(BACKPACK, w("years", 16) + 0.1, t_end, 870, 1420, 1.25, 0.14, enter="pop", exit="slide_l", z=5))
    title(it, w("years", 16), t_end, "MIDDLE SCHOOL", y=420, size=200, tilt=0.02)
    # 4 rated M -> 17+, stores won't sell it (the dog says no) ------------------------------------------------
    t_d = w("rating", 9)
    it.append(It(ESRB_M, w("rating", 4) - 0.03, t_d, 540, 1050, 1.5, -0.04, enter="pop", z=4, sfx="pop"))
    title(it, w("rating", 5), t_d, "MATURE", size=260)
    t_end = S("wait") + 0.05
    it.append(It(PH_DOG, t_d - 0.05, t_end, 540, 1150, 1.0, enter="slide_r", exit="slide_l", z=3, sfx="growl"))
    title(it, w("rating", 11), t_end, "NOPE.", size=300, tilt=-0.04)
    it.append(It(AGE17, w("rating", 11), t_end, 850, 640, 0.75, 0.15, z=5))
    # 5 four more years ... FOUR! (yellow) ----------------------------------------------------------------------
    t_f = w("wait", 10)
    it.append(It(JN_SAD, S("wait"), t_f, 540, JY, JB, enter="slide_d", exit="none", z=4))
    it.append(It(PH_BABY, S("wait"), w("wait", 7) - 0.05, 540, 690, 0.85, 0.04, enter="slide_r", exit="slide_l", z=3))
    title(it, S("wait"), w("wait", 7), "THAT KID", y=230, size=260, tilt=-0.03)
    it.append(It(CAL30, w("wait", 7) - 0.05, t_f, 540, 700, 1.55, -0.04, enter="drop", exit="pop", z=3,
                 sfx="thud"))
    title(it, w("wait", 7), t_f, "4 MORE YEARS", y=230, size=190)
    t_end = S("europe") + 0.1
    it.append(It(JN_RAGE, t_f - 0.02, t_end, 540, JY + 20, 2.2, enter="none", exit="slide_d", z=4, bob=0,
                 path=lambda t: {"x": 540 + 14 * math.sin(t * 60), "y": JY + 20 - 30 * abs(math.sin(t * 9))}))
    title(it, t_f, t_end, "FOUR!", y=560, size=380, tilt=-0.05, sfx="boom")
    # 6 Europe: 18 -> almost five -------------------------------------------------------------------------------
    t_5 = w("europe", 9)
    title(it, w("europe", 2), t_5, "EUROPE", size=280)
    it.append(It(PEGI18, w("europe", 5) - 0.03, t_5, 540, 1050, 1.5, 0.05, enter="drop", z=4, sfx="thud"))
    t_end = T_Y1 + 0.05
    title(it, t_5, t_end, "5 YEARS", y=900, size=340, tilt=0.04, sfx="pop")
    # 7 the rest of us waited so long I grew a beard (deadpan) -------------------------------------------------
    t_end = S("money") + 0.05
    title(it, w("beard", 5), w("beard", 12), "WAITED", size=260)
    it.append(It(JN_BEARD, S("beard") - 0.05, t_end, 540, JY, JB, enter="slide_d", exit="slide_d", z=4))
    it.append(It(PH_SKY, S("beard") - 0.05, w("beard", 12), 540, 760, 1.0, -0.04, enter="slide_r", exit="slide_l", z=3))
    it.append(It(PH_OLD, w("beard", 12) - 0.03, t_end, 540, 680, 1.0, 0.05, enter="pop", z=5, sfx="pop"))
    # 8 Rockstar says $3.79 billion on day one, biggest launch ever (green) ------------------------------------
    t_s = w("money", 8)
    it.append(It(PH_DUO, S("money") + 0.1, t_s, 540, 1150, 1.0, enter="slide_u", exit="slide_l", z=3))
    title(it, w("money", 2), t_s, "NOBODY", size=280)
    t_m = w("money", 13)
    it.append(It(PH_SIGN, t_s - 0.05, t_m, 540, 1000, 1.0, -0.04, enter="slide_r", exit="slide_l", z=3))
    title(it, t_s, t_m, "ROCKSTAR SAYS", size=180)
    t_w = w("money", 22)
    title(it, t_m, t_w, "$3.79 BILLION", y=360, size=220, tilt=-0.03, sfx="boom")
    it.append(It(PH_CASH, t_m - 0.03, t_w, 540, 1150, 1.0, 0.05, enter="drop", exit="pop", z=3, sfx="ding"))
    title(it, w("money", 20), t_w, "DAY ONE", y=760, size=170, tilt=0.05, color="#FFD23F")
    t_end = T_G1 + 0.05
    it.append(It(PH_TROPHY, t_w - 0.03, t_end, 540, 1150, 1.25, enter="pop", z=3, sfx="sparkle"))
    title(it, t_w, t_end, "BIGGEST EVER", y=380, size=220)
    # 9 sorry, class of 2013 ... now you know why -> rips back to the hook (loop) --------------------------------
    t_end = T_LOOP + 0.05
    it.append(It(JN_SHRUG, S("end"), t_end, 540, JY, JB, enter="slide_d", exit="none", z=4))
    it.append(It(CAP, w("end", 3) - 0.03, t_end, 540, 720, 1.4, -0.06, enter="drop", z=5))
    title(it, w("end", 3), t_end, "CLASS OF 2013", y=300, size=200)
    it.append(It(PH_BABY, T_LOOP + 0.05, DUR + 1, 540, 1080, 1.0, -0.04, enter="pop", exit="none", z=3))
    title(it, T_LOOP + 0.1, DUR + 1, "TOO YOUNG", y=300, size=300, tilt=-0.03, sfx="boom", exit="none")
    it.sort(key=lambda i: i.z)
    return it


ITEMS = build_items()
CUTS = sorted({S(l) for l in LN} | {w("math", 12), w("math", 20), w("years", 6), w("rating", 9), w("wait", 10),
                                    w("money", 8), w("money", 13), w("money", 22)})
EXTRA_SFX = [("rip", T_OPEN), ("rip", T_Y0), ("rip", T_G0), ("rip", T_LOOP)]
SHAKES = [(w("hook", 12), 0.3, 16), (w("years", 1) + 0.15, 0.3, 14), (w("wait", 10), 0.6, 26),
          (w("money", 13) + 0.15, 0.3, 16)]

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
