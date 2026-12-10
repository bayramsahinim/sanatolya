"""Shot list + frame renderer for the Creeper-is-a-broken-pig short (1080x1920, 30 fps).

Every beat is keyed to a narration word (build/creeper_pig/timing.json), so re-recording
the voice re-times the whole picture. Items enter/exit with pop, slide or drop moves and
carry their own sound effect, which mix.py reads from build/creeper_pig/sfx.json.

usage: python -m episodes.creeper_pig.render still 3.2 [5.0 ...]   # PNG stills
       python -m episodes.creeper_pig.render video                 # silent render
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
from episodes.minecraft_size import art as M
from episodes.creeper_pig import art as C
from episodes.jeans_pocket import art as A

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUILD = os.path.join(ROOT, "build", "creeper_pig")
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
            lk = look.talking(m) if m else look
            cache[m] = C.jn_sticker(pose, lk, costume) if costume.startswith("creeper") else F.jn_sticker(pose, lk, costume)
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
            sx = d.get("sx", sx)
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
# Reference grammar: 1-2 big elements per beat, host on screen ~35%, short titles, real images ~30%.
# Titles lean on numbers so the dubbed versions stay readable.
def T(txt, size=150, color="#FF0000", ink="#111111", tilt=0.0):
    return A.text_sticker(txt, size, color, ink, tilt)


IMG = os.path.join(ROOT, "assets", "img", "minecraft")  # Mojang renders/screenshots (usage guidelines) + NASA


def P(key, path, width, box=None, border=16):
    return F.photo_color(key, path, width, box=box, border=border)


CRI = os.path.join(ROOT, "assets", "img", "creeper")      # Minecraft Wiki renders (usage guidelines)
MCI = os.path.join(ROOT, "assets", "img", "minecraft")
CREEPER = P("cr_creeper", os.path.join(MCI, "creeper.png"), 300)
CREEPER09 = P("cr_creeper09", os.path.join(CRI, "creeper_2009.png"), 300)
FAILED = P("cr_failed", os.path.join(CRI, "creeper_2009_failed_pig.png"), 300)
PIG = P("cr_pig", os.path.join(CRI, "pig.png"), 620)
CAT = P("cr_cat", os.path.join(CRI, "cat.png"), 700)
DIAMOND = P("cr_diamond", os.path.join(CRI, "diamond.png"), 220, border=12)
PH_PLAINS = P("mc_plains", os.path.join(MCI, "plains.jpg"), 960)

STAMP = A.sticker("stamp_fraud", 680, 260, C.draw_stamp)
SWAP = A.sticker("swap", 340, 340, C.draw_swap_arrows)
STICKY = A.sticker("sticky", 400, 360, C.draw_sticky)
CHECK = A.sticker("check", 260, 260, A.draw_check)
HOUSE = A.sticker("house", 560, 600, C.draw_house)
BURST = A.sticker("burst_boom", 420, 420, lambda c: A.draw_burst(c, 190, "!"))
CAL09 = A.sticker("cal_aug09", 340, 400, lambda c: G.draw_cal_year(c, "AUG", "2009", "#22A35A"))
PC = A.sticker("pc_pig", 500, 420, lambda c: F.draw_computer(c, "PIG"))
LIKE = [A.sticker(f"like{k}", 560, 280, lambda c, k=k: M.draw_like_button(c, crack=k)) for k in range(1)]
LIKED = A.sticker("liked", 560, 280, lambda c: M.draw_like_button(c, liked=True))

L = A.Look
JS = 1.35
JN_SMUG = JN("shrug", L(Expr(look=(0.4, -0.3), mouth="smile"), eyes="squint", tilt=0.1), "creeper")
JN_EYEROLL = JN("shrug", L(Expr(look=(0.2, -0.9), mouth="flat"), eyes="squint", tilt=0.1), "creeper")
JN_SCARED = JN("shrug", L(Expr(look=(0.6, -0.2), mouth="o"), eyes="shock", sweat=True, tilt=-0.08), "creeper")
JN_POINT = JN("hold", L(Expr(look=(-0.5, -0.3), mouth="smile")), "creeper_pick")
JN_CREEPED = JN("shrug", L(Expr(look=(-0.6, -0.1), mouth="flat"), eyes="shock", sweat=True, tilt=0.1), "creeper")
JN_RAGE = JN("angry", L(Expr(look=(0, -0.2), mouth="o"), angry=True, eyes="shock"), "creeper")
JN_HAPPY = JN("hold", L(Expr(look=(-0.4, -0.5), mouth="smile"), eyes="squint"), "creeper_pick")


TOP_SAFE = 200  # the camera push (x1.09), zoom punches (x1.1) and the pop overshoot must not lift a title out


def safe_y(st, sc, y):
    return max(y, TOP_SAFE + st[2] * sc * 1.12)


def title(it, t0, t1, txt, y=300, size=240, tilt=0.0, sfx="", **kw):
    st = T(txt, size, kw.get("color", "#FF0000"), kw.get("ink", "#111111"), tilt)
    sc = min(1.0, 980 / (2 * st[1]))
    it.append(It(st, t0 - 0.03, t1, 540, safe_y(st, sc, y), sc, enter=kw.get("enter", "pop"),
                 exit=kw.get("exit", "pop"), z=9, sfx=sfx, path=kw.get("path")))


def words(it, seq, t_end, y=250, size=300, enter="pop"):
    """Reference hook grammar: every spoken word lands as a big title that REPLACES the previous one."""
    for k, (t0, txt) in enumerate(seq):
        t1 = seq[k + 1][0] if k + 1 < len(seq) else t_end
        title(it, t0, t1 + 0.03, txt, y=y, size=size, tilt=(-0.04, 0.03, -0.02, 0.04)[k % 4], enter=enter,
              exit="none" if k + 1 < len(seq) else "pop")


# ------------------------------------------------------------------ background segments
TEAR = 0.38
HOOK_TOP, HOOK_BOT = (0.20, 0.27, 0.62), (0.05, 0.07, 0.22)     # Minecraft night (creepers spawn at night)
T_OPEN = S("know") - 0.12
T_R0, T_R1 = S("rant") - 0.08, S("cats") - 0.1
T_LOOP = w("end", 25) - 0.25   # last "and": tear back to the hook look (refs end on their hook look)
COLOR_SEGS = [(-1.0, T_OPEN, HOOK_TOP, HOOK_BOT),
              (T_R0, T_R1, (1.0, 0.55, 0.2), (0.88, 0.2, 0.14)),
              (T_LOOP, DUR + 5, HOOK_TOP, HOOK_BOT)]

T_FRAUD = w("hook", 4)
T_FLIP = w("hook", 10)                   # "broken": the creeper card flips over into a pig
T_EXPL = w("boom", 10)                   # "exploded"
T_BLOWN = w("rant", 4)                   # "Blown up"
T_LIKED = w("end", 24)                   # "house": LIKE -> LIKED, the creeper goes poof


def flip_out(t0, d=0.16):
    return lambda t: {"sx": max(0.0, 1 - prog(t, t0, t0 + d))}


def flip_in(t0, d=0.16):
    return lambda t: {"sx": prog(t, t0, t0 + d)}


def build_items():
    it = []
    h = lambda i: w("hook", i)
    # 1 HOOK: THE CREEPER / IS A / FRAUD (stamp slam) / BROKEN PIG (card flip) ------------------------------
    t_end = T_OPEN + 0.05
    words(it, [(-0.3, "THE CREEPER"), (h(2), "IS A"), (h(4), "FRAUD"), (h(10), "BROKEN|PIG")], t_end,
          y=260, size=300)
    it.append(It(CREEPER, -0.15, T_FLIP + 0.16, 540, 1040, 1.55, -0.04, enter="drop", exit="none", z=4,
                 ein=0.22, path=flip_out(T_FLIP)))
    it.append(It(STAMP, T_FRAUD - 0.02, T_FLIP + 0.16, 560, 1060, 1.4, -0.22, enter="none", exit="none", z=6,
                 path=lambda t: {"s": 1.4 + 2.2 * (1 - ease_in(prog(t, T_FRAUD - 0.02, T_FRAUD + 0.1))),
                                 "a": prog(t, T_FRAUD - 0.02, T_FRAUD + 0.04), **flip_out(T_FLIP)(t)}))
    it.append(It(PIG, T_FLIP + 0.16, t_end, 540, 1080, 1.35, 0.04, enter="none", exit="slide_l", z=4,
                 path=lambda t: {**flip_in(T_FLIP + 0.16)(t)}))
    it.append(It(JN_SMUG, h(5) - 0.03, t_end, 820, 1620, 1.15, enter="slide_d", exit="slide_d", z=7, sfx="pop"))
    # 2 "yeah, I know, scariest thing" -> 2009, Notch coding the pig -> mixed up height and width -----------
    k_ = lambda i: w("know", i)
    it.append(It(JN_EYEROLL, S("know"), k_(6), 540, 1180, 1.75, enter="pop", exit="pop", z=4))
    words(it, [(k_(1), "YEAH,|I KNOW")], k_(6), y=330, size=260)
    it.append(It(CREEPER, k_(6) - 0.03, k_(10), 360, 1000, 1.5, 0.05, enter="slide_u", exit="pop", z=3,
                 sfx="fuse"))
    it.append(It(JN_SCARED, k_(6), k_(10), 790, 1400, 1.2, enter="slide_r", exit="slide_r", z=4))
    words(it, [(k_(6), "SCARIEST")], k_(10), y=330, size=340)
    it.append(It(CAL09, k_(11) - 0.03, k_(14), 540, 1000, 1.9, -0.05, enter="drop", exit="pop", z=3, sfx="thud"))
    words(it, [(k_(13), "2009")], k_(14), y=330, size=380)

    # Notch coding the pig -> the pig moves to the centre and gets dimension labels -> HEIGHT and WIDTH swap
    t_mv = k_(19)
    it.append(It(PC, k_(14) - 0.03, t_mv + 0.1, 360, 1080, 1.45, 0.04, enter="slide_l", exit="slide_l", z=3))
    words(it, [(k_(14), "NOTCH"), (k_(16), "CODING|A PIG"), (k_(21), "OOPS")], S("tall") + 0.05, y=330, size=320)
    PX, PY, PS = 540, 1080, 1.3          # the pig's spot for the whole bug gag (shared with the next line)
    mv = lambda t: ease_io(prog(t, t_mv, t_mv + 0.35))
    it.append(It(PIG, k_(18) - 0.03, S("tall"), 860, 1200, 0.65, -0.06, enter="pop", exit="none", z=4, sfx="pop",
                 path=lambda t: {"x": lerp(860, PX, mv(t)), "y": lerp(1200, PY, mv(t)), "s": lerp(0.65, PS, mv(t)),
                                 "rot": lerp(-0.06, 0.0, mv(t))}))
    t_sw = k_(27) + 0.3
    t_end = w("tall", 9)
    sw = lambda t: ease_io(prog(t, t_sw, t_sw + 0.45))
    pos_w, pos_h = (PX, 1520, 0.0), (160, PY, -math.pi / 2)      # under the pig / standing at its side
    def slot(a_, b_):
        return lambda t: {"x": lerp(a_[0], b_[0], sw(t)), "y": lerp(a_[1], b_[1], sw(t)) - 140 * math.sin(math.pi * sw(t)),
                          "rot": lerp(a_[2], b_[2], sw(t))}
    it.append(It(T("HEIGHT", 150, "#2F7BEA"), k_(25) - 0.03, t_end, *pos_h[:2], 1.0, pos_h[2], enter="pop",
                 exit="pop", z=6, bob=0, sfx="pop", path=slot(pos_h, pos_w)))
    it.append(It(T("WIDTH", 150, "#2F7BEA"), k_(27) - 0.03, t_end, *pos_w[:2], 1.0, pos_w[2], enter="pop",
                 exit="pop", z=6, bob=0, path=slot(pos_w, pos_h)))
    it.append(It(SWAP, t_sw - 0.05, t_sw + 0.6, 330, 1330, 0.8, 0.0, enter="pop", exit="pop", z=7, sfx="whoosh",
                 path=lambda t: {"rot": -5.0 * ease_out(prog(t, t_sw, t_sw + 0.6))}))
    # 3 cute pig lying down -> it stands UP on its butt -> the real 2009 failed model --------------------------
    a_ = lambda i: w("tall", i)
    t_up = a_(9)
    t_fail = a_(12)
    it.append(It(PIG, S("tall"), t_fail, PX, PY, PS, 0.0, enter="none", exit="none", z=4,
                 path=lambda t: {"rot": math.pi / 2 * back_out(prog(t, t_up, t_up + 0.35), 1.6),
                                 "y": PY - 60 * ease_out(prog(t, t_up, t_up + 0.35))}))
    words(it, [(a_(4), "CUTE"), (a_(7), "LYING|DOWN"), (t_up, "...?")], t_fail, y=330, size=330)
    t_end = S("stare") + 0.05
    it.append(It(FAILED, t_fail - 0.03, w("stare", 29) + 0.32, 540, 1080, 2.0, 0.0, enter="pop", exit="none", z=4,
                 sfx="boing"))
    words(it, [(t_fail, "TALL"), (a_(13), "SKINNY"), (a_(18), "4 TINY|LEGS")], t_end, y=300, size=330)
    # 4 same AI that looks at the player -> staring at you -> creepy -> kept it as a monster ------------------
    s_ = lambda i: w("stare", i)
    t_end = S("boom") + 0.05
    words(it, [(s_(6), "SAME AI"), (s_(16), "STARING"), (s_(22), "CREEPY")], s_(25), y=300, size=330)
    it.append(It(JN_CREEPED, s_(13), s_(25), 850, 1530, 1.25, enter="slide_r", exit="slide_r", z=6))
    it.append(It(CREEPER09, s_(29) - 0.03, t_end, 540, 1080, 2.0, 0.0, enter="fade", exit="none", z=5, ein=0.3,
                 sfx="sparkle"))
    words(it, [(s_(25), "KEPT IT"), (s_(29), "MONSTER")], t_end, y=300, size=330)
    # 5 a friend: "make it explode" -> BOOM -> the entire design meeting = one sticky note ---------------------
    b_ = lambda i: w("boom", i)
    it.append(It(CREEPER09, S("boom") - 0.05, T_EXPL + 0.35, 540, 1080, 2.0, 0.0, enter="none", exit="pop", z=5,
                 path=lambda t: {"s": 2.0 * (1 + 0.12 * prog(t, b_(7), T_EXPL) * abs(math.sin(t * 28)))}))
    words(it, [(b_(2), "A FRIEND:"), (b_(7), '"Make It|Explode"')], T_EXPL + 0.35, y=300, size=280)
    it.append(It(BURST, T_EXPL + 0.2, b_(12), 540, 1080, 2.2, 0.0, enter="pop", exit="pop", z=7))
    title(it, T_EXPL + 0.2, b_(12), "BOOM", y=1080, size=360, tilt=-0.06)
    it.append(It(STICKY, b_(13) - 0.03, S("rant") + 0.05, 540, 1100, 1.6, 0.05, enter="drop", exit="pop", z=4,
                 sfx="thud"))
    it.append(It(CHECK, b_(17) - 0.03, S("rant") + 0.05, 720, 1260, 1.0, 0.0, enter="pop", exit="pop", z=5,
                 sfx="ding"))
    words(it, [(b_(15), "DESIGN|MEETING")], S("rant") + 0.05, y=300, size=300)
    # 6 RANT (red): MY HOUSE! MY DIAMONDS! BLOWN UP BY A PIG! -------------------------------------------------
    r_ = lambda i: w("rant", i)
    t_end = T_R1 + 0.05
    it.append(It(HOUSE, r_(0) - 0.03, T_BLOWN + 0.4, 540, 1050, 1.25, -0.04, enter="drop", exit="fall", z=4,
                 sfx="thud"))
    words(it, [(r_(0), "MY HOUSE!"), (r_(2), "MY|DIAMONDS!"), (T_BLOWN, "BLOWN UP"), (r_(6), "BY A PIG!")],
          t_end, y=300, size=320)
    for k, (x, y) in enumerate([(300, 1420), (540, 1480), (780, 1420)]):
        it.append(It(DIAMOND, r_(3) + 0.06 * k, T_BLOWN + 0.4, x, y, 1.45, (k - 1) * 0.2, enter="pop", exit="fall",
                     z=5, side=(-1, 1, 1)[k], sfx="pop" if k == 0 else None))
    it.append(It(BURST, T_BLOWN, T_BLOWN + 0.5, 540, 1150, 2.6, 0.0, enter="pop", exit="pop", z=6))
    it.append(It(PIG, r_(6) - 0.03, t_end, 540, 1020, 1.3, 0.08, enter="pop", exit="pop", z=4, sfx="boing"))
    it.append(It(JN_RAGE, r_(6), t_end, 540, 1620, 1.1, enter="slide_d", exit="slide_d", z=6, bob=0,
                 path=lambda t: {"x": 540 + 12 * math.sin(t * 60), "y": 1620 - 22 * abs(math.sin(t * 9))}))
    # 7 the best part: this nightmare pig is terrified of cats ------------------------------------------------
    c_ = lambda i: w("cats", i)
    t_run = c_(13)
    t_end = S("end") + 0.05
    words(it, [(c_(2), "BEST PART?"), (c_(5), "NIGHTMARE|PIG"), (c_(8), "SCARED|OF CATS"), (t_run, "RUN!")],
          t_end, y=300, size=300)
    it.append(It(CREEPER, c_(4) - 0.03, t_end, 760, 1100, 1.45, 0.04, enter="slide_r", exit="none", z=4,
                 path=lambda t: {"x": 760 + 9 * math.sin(t * 50) * (t > c_(10)) + 1500 * ease_in(prog(t, t_run, t_run + 0.45)),
                                 "rot": 0.04 + 0.25 * ease_in(prog(t, t_run, t_run + 0.45))}))
    it.append(It(CAT, c_(10) - 0.03, t_end, 330, 1330, 1.1, -0.03, enter="slide_l", exit="slide_l", z=5,
                 sfx="pop"))
    # 8 now you know: scariest monster = pig with a typo; hit like before it finds your house -> loop -----------
    e_ = lambda i: w("end", i)
    it.append(It(CREEPER, S("end"), e_(11), 540, 1100, 1.5, -0.03, enter="pop", exit="none", z=4,
                 path=flip_out(e_(11) - 0.16)))
    it.append(It(PIG, e_(11), e_(17), 540, 1120, 1.1, 0.03, enter="none", exit="pop", z=4,
                 path=flip_in(e_(11))))
    words(it, [(e_(2), "NOW YOU|KNOW"), (e_(13), "PIG"), (e_(16), "+ TYPO")], e_(17), y=300, size=330)
    t_end = T_LOOP + 0.05
    it.append(It(lambda t: LIKED if t >= T_LIKED else LIKE[0], e_(18) - 0.03, t_end, 540, 950, 1.35, -0.03,
                 enter="drop", exit="pop", z=5, sfx="thud",
                 path=lambda t: {"s": 1.35 * (1 + 0.1 * back_out(prog(t, T_LIKED, T_LIKED + 0.25), 3) *
                                              (1 - prog(t, T_LIKED + 0.25, T_LIKED + 0.5)))}))
    words(it, [(e_(18), "HIT LIKE"), (e_(20), "BEFORE IT|FINDS YOU")], t_end, y=300, size=300)
    it.append(It(CREEPER, e_(20) - 0.03, T_LIKED + 0.12, 860, 1450, 1.0, 0.0, enter="slide_r", exit="pop", z=6,
                 sfx="fuse", path=lambda t: {"s": 1.0 + 0.1 * prog(t, e_(22), T_LIKED) * abs(math.sin(t * 30))}))
    it.append(It(JN_HAPPY, T_LIKED, t_end, 330, 1500, 1.15, enter="slide_l", exit="slide_d", z=6))
    it.sort(key=lambda i: i.z)
    return it


ITEMS = build_items()
CUTS = sorted({S(l) for l in LN} | {w("hook", 4), w("hook", 10), w("know", 6), w("know", 11), w("know", 14),
                                    w("know", 25), w("tall", 9), w("tall", 12), w("stare", 16), w("stare", 29),
                                    w("boom", 13), w("cats", 10), w("end", 11), w("end", 18)})
EXTRA_SFX = [("whoosh", 0.0), ("thud", 0.03), ("thud", T_FRAUD + 0.08), ("slide_down", T_FLIP + 0.1),
             ("rip", T_OPEN), ("boing", w("tall", 9)), ("gasp", w("stare", 22)), ("boom", T_EXPL + 0.2),
             ("rip", T_R0), ("boom", T_BLOWN), ("whoosh", w("cats", 13)), ("xp", T_LIKED), ("poof", T_LIKED + 0.05),
             ("rip", T_LOOP)]
PUNCHES = [(0.03, 0.06), (T_FRAUD + 0.08, 0.1), (w("hook", 7), 0.05), (T_EXPL + 0.2, 0.1), (T_BLOWN, 0.1), (T_LIKED, 0.07),
           (w("stare", 16), 0.04)]
SHAKES = [(0.03, 0.25, 22), (T_FRAUD + 0.08, 0.35, 26), (T_EXPL + 0.2, 0.6, 34), (S("rant"), 0.3, 16),
          (T_BLOWN, 0.6, 34), (w("cats", 10), 0.25, 12)]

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
    for tp, amp in PUNCHES:  # snap zoom on the big hits (refs: zoom punch on reveals)
        if tp <= t < tp + 0.35:
            z *= 1 + amp * (1 - (t - tp) / 0.35) ** 2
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
