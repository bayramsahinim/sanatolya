"""Shot list + frame renderer for the glasses Short (1080x1920, 30 fps), built on the Owen & Mzee engine
(endless canvas, continuous camera, sticker drawings). All pictures are our own drawings (episodes/glasses_powers/art.py).

The running joke: when the kid takes his glasses off, the WORLD goes blurry (background + everything else), while he
and the titles stay sharp. The background colour follows the emotion of each beat (script.EMOTION). No outro and no
fade: the last line ends and the video loops straight back to the hook.

usage: python -m episodes.glasses_powers.render still 3.2 [5.0 ...]
       python -m episodes.glasses_powers.render sheet
       python -m episodes.glasses_powers.render video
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
from episodes.glasses_powers import art as G

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUILD = os.path.join(ROOT, "build", "glasses_powers")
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


# ------------------------------------------------------------------ stickers
def T(txt, size=150, color="#FFD23F", ink="#3A1408", tilt=0.0):
    return A.text_sticker(txt, size, color, ink, tilt)


CREDITS = {}  # all drawings are ours: no photo credits


def AS(key, w_, h_, fn):
    return A.sticker(("gl",) + (key if isinstance(key, tuple) else (key,)), w_, h_, fn)


def KID(mood="smile", pose="idle", glasses=True, look=(0.0, 0.0), cloth=0.0, shake=0.0, glow=False):
    return AS(("kid", mood, pose, glasses, look, round(cloth, 1), round(shake, 2), glow), 760, 760,
              lambda c: (c.translate(0, -40), G.draw_kid(c, mood, pose, glasses, look, shake, cloth, glow)))


def KID_WIPE(t0, t_off, mood="smug"):
    """Smug with the glasses on, then (from t_off) rubbing them with the cloth (the cloth moves)."""
    def get(t):
        if t < t_off:
            return KID(mood, "idle", True, look=(0.5, -0.3))
        return KID(mood, "wipe", False, cloth=round(((t - t0) * 9) % (2 * math.pi), 1))
    return get


def KID_SHAKE(mood="scared", pose="cover"):
    def get(t):
        return KID(mood, pose, True, shake=round(math.sin(t * 47) * 0.8, 1))
    return get


def WAVER(t0):
    def get(t):
        ph = round(((t - t0) * 11) % (2 * math.pi), 1)
        return AS(("waver", ph), 760, 760, lambda c: (c.translate(0, -40), G.draw_waver(c, ph)))
    return get


TEACHER = AS("teacher", 900, 760, lambda c: (c.translate(60, -40), G.draw_teacher(c)))
MONSTER = AS("monster", 560, 600, G.draw_monster)
POTATO = AS("potato", 560, 520, G.draw_potato)
TV = AS("tv", 800, 700, lambda c: (c.translate(0, 60), G.draw_tv(c)))
POPCORN = AS("popcorn", 300, 360, G.draw_popcorn)
QBUB = AS("qbub", 400, 340, lambda c: G.draw_bubble(c, "?", tail=-1))
HEYBUB = AS("heybub", 460, 340, lambda c: G.draw_bubble(c, "HEY!!", 420, 220, tail=1))
BOLT = AS("bolt", 220, 320, G.draw_bolt)
STAMP = AS("stamp", 760, 300, lambda c: G.draw_stamp(c, "NOT GUILTY"))
GLASSES = AS("glasses", 320, 150, lambda c: G.draw_glasses(c, 0, 0, 1.0))


def BADGE(n):
    return AS(("badge", n), 320, 320, lambda c: G.draw_badge(c, n))


def WATCH(t0, dur):
    """Stopwatch counting 3, 2, 1 over `dur` seconds."""
    def get(t):
        n = max(1, 3 - int((t - t0) / (dur / 3)))
        return AS(("watch", n), 380, 480, lambda c: (c.translate(0, 30), G.draw_stopwatch(c, n)))
    return get


def MORPH(t0, d=0.35):
    """The movie monster turns into the potato (quick squash-swap at t0)."""
    def get(t):
        return POTATO if t >= t0 else MONSTER
    return get


TOP_SAFE = 200


def safe_y(st, sc, y):
    return max(y, TOP_SAFE + st[2] * sc * 1.08)


def title(it, t0, t1, txt, y=300, size=230, tilt=0.0, sfx="", **kw):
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


# ------------------------------------------------------------------ emotion colours + the blur (glasses off)
TEAR = 0.4
_W = WD
T_ONE, T_WIPE, T_TWO, T_POT = S("one") - 0.1, S("wipe") - 0.1, S("two") - 0.1, S("potato") - 0.1
T_THREE, T_LEGAL, T_END = S("three") - 0.1, S("legal") - 0.1, S("end") - 0.1
T_NO = _W("one", "and") - 0.05
T_HORROR = _W("two", "A") - 0.05
T_SOMEONE = _W("three", "Someone") - 0.05
COLOR_SEGS = [(0.0, T_ONE, (0.35, 0.58, 1.0), (0.14, 0.2, 0.62)),           # HOOK: electric blue, from frame 0
              (T_NO, T_WIPE, (1.0, 0.42, 0.38), (0.78, 0.1, 0.14)),          # PANIC: red alarm
              (T_WIPE, T_TWO, (1.0, 0.86, 0.42), (0.96, 0.62, 0.16)),        # smug + proud: gold
              (T_TWO, T_POT, (0.32, 0.2, 0.5), (0.1, 0.05, 0.2)),        # SCARED: dark night purple
              (T_POT, T_THREE, (0.62, 0.92, 0.62), (0.22, 0.66, 0.42)),      # relief + laughing: fresh green
              (T_SOMEONE, T_LEGAL, (1.0, 0.72, 0.82), (0.9, 0.4, 0.62)),     # cringe: awkward pink
              (T_LEGAL, T_END, (0.45, 0.86, 0.86), (0.1, 0.5, 0.6))]         # sly, cool: teal
COLOR_SEGS.append((_W("end", "now") - 0.05, DUR + 2, (0.35, 0.58, 1.0), (0.14, 0.2, 0.62)))  # loop: as frame 0
BLUR_SEGS = [(_W("wipe", "take"), _W("wipe", "Three") - 0.1, 9.0),
             (_W("potato", "take"), E("potato") + 0.1, 16.0),
             (_W("legal", "Take"), E("legal") + 0.05, 16.0)]


def blur_r(t):
    r = 0.0
    for a, b, m in BLUR_SEGS:
        if a <= t < b + 0.3:
            r = max(r, m * smooth(prog(t, a, a + 0.35)) * (1 - smooth(prog(t, b, b + 0.3))))
    return r


MID = 1150


def build_items():
    it = []
    h, o, wi, tw, po, th, le, en = [(lambda wd, n=0, l=l: WD(l, wd, n)) for l in
                                    ("hook", "one", "wipe", "two", "potato", "three", "legal", "end")]
    # 1 HOOK: from frame 0 the glasses GLOW, bolts crackle, electric blue; titles word by word
    t_sec, t_three = h("secretly"), h("three")
    words(it, [(0.03, "IF YOU"), (h("wear"), "WEAR"), (h("glasses"), "GLASSES..."), (t_sec, "SECRETLY...")],
          t_three, size=280)
    words(it, [(t_three, "3 SUPER|POWERS!")], T_ONE + 0.03, size=260, exit="pop")
    hops = [h("wear"), h("glasses")]
    it.append(It(KID("smile", look=(0.0, -0.2), glow=True), 0.0, t_sec, 540, MID + 110, 1.5, enter="none",
                 exit="none", z=3, path=lambda t: {"y": MID + 110 - sum(45 * math.sin(math.pi * prog(t, a, a + 0.26))
                                                                         for a in hops)}))
    sharp(it)
    it.append(It(KID("wink", "cool", glow=True), t_sec, T_ONE + 0.14, 540, MID + 110, 1.5, enter="snap", exit="pop",
                 z=3, sfx="sparkle"))
    sharp(it)
    for bx, by, br, ph in ((150, 900, -0.2, 0.0), (930, 880, 0.2, 1.7)):
        it.append(It(BOLT, 0.0, T_ONE + 0.1, bx, by, 0.7, br, enter="none", exit="pop", z=5,
                     path=lambda t, br=br, ph=ph: {"rot": br + 0.12 * math.sin(t * 13 + ph),
                                                   "s": 0.7 * (1 + 0.25 * math.exp(-max(0.0, t - t_three) * 6)
                                                               * (t >= t_three)) + 0.03 * math.sin(t * 21 + ph)}))
    # power badge: pinned in the top-left corner for the whole power (no separate badge shots = no dead air)
    def badge(n, t0, t1):
        it.append(It(BADGE(n), t0, t1, 112, 790, 0.5, -0.08, enter="pop", exit="pop", z=8, bob=0.0, sfx="ding",
                     path=lambda t: {"rot": -0.08 + 0.04 * math.sin(t * 3)}))
        it[-1].noshot = True
        sharp(it)
    # 2 #1: the teacher asks (?) -> NO IDEA! (panic, red, shake)
    t_teach, t_q, t_no = o("teacher"), o("question"), o("and")
    badge(1, T_ONE + 0.1, T_TWO + 0.05)
    words(it, [(T_ONE + 0.08, "NUMBER|ONE!"), (t_teach, "TEACHER...")], t_no, size=250)
    it.append(It(TEACHER, T_ONE + 0.1, t_no, 470, MID + 260, 1.0, 0.02, enter="snap", exit="none", z=3, sfx="pop"))
    it.append(It(QBUB, t_q, t_no, 800, 700, 0.8, 0.12, enter="pop", exit="pop", z=5, sfx="pop3"))
    words(it, [(t_no + 0.05, "NO IDEA!!")], T_WIPE + 0.03, size=280, exit="pop")
    it.append(It(KID_SHAKE("panic", "idle"), t_no, T_WIPE + 0.14, 540, MID + 110, 1.5, enter="snap", exit="pop", z=3,
                 sfx="pop"))
    sharp(it)
    pile(it, QBUB, o("NO") + 0.05, [(150, 1080, -0.25), (940, 860, 0.2)], T_WIPE + 0.05, s=0.5, dt=0.08)
    # 3 the wipe: slow + smug, the world goes soft (glasses off) -> stopwatch 3-2-1, proud
    t_slow, t_clean, t_3 = wi("slowly"), wi("clean"), wi("Three")
    words(it, [(t_slow, "SLOWLY..."), (t_clean, "CLEAN|THEM...")], t_3, size=250)
    words(it, [(t_3, "3 FREE|SECONDS!")], T_TWO + 0.03, size=250, exit="pop")
    it.append(It(KID_WIPE(T_WIPE, wi("take")), T_WIPE + 0.1, t_3, 540, MID + 110, 1.5, enter="snap", exit="none", z=3,
                 sfx="pop"))
    sharp(it)
    it.append(It(WATCH(t_3, T_TWO - t_3), t_3, T_TWO + 0.14, 470, MID - 20, 1.15, enter="snap", exit="pop", z=3,
                 sfx="tick"))
    it.append(It(KID("proud", "cool"), t_3 + 0.2, T_TWO + 0.1, 850, 1650, 0.72, enter="pop", exit="pop", z=5,
                 sfx="pop2"))
    sharp(it)
    # 4+5 #2: ONE shot: the horror movie on the TV; glasses off and we SEE the monster go blurry -> a potato
    t_hor, t_way = tw("horror"), tw("way")
    t_just, t_now, t_blur = po("Just"), po("Now"), po("blurry")
    badge(2, T_TWO + 0.1, T_THREE + 0.05)
    words(it, [(T_TWO + 0.08, "NUMBER|TWO!"), (t_hor, "HORROR|MOVIE..."), (t_way, "TOO|SCARY?!")], T_POT + 0.03,
          size=240, exit="pop", color="#FFFFFF", ink="#2A0E3A")
    words(it, [(t_just, "TAKE THEM|OFF!"), (t_now, "THE MONSTER..."), (t_blur, "BLURRY|POTATO!")], T_THREE + 0.03,
          size=250, exit="pop")
    TVY = MID - 70
    it.append(It(TV, T_TWO + 0.1, T_THREE + 0.14, 540, TVY, 0.95, enter="snap", exit="pop", z=3, sfx="pop"))
    it.append(It(MORPH(t_blur), T_TWO + 0.3, T_THREE + 0.14, 540, TVY + 27, 0.78, enter="pop", exit="pop", z=4,
                 sfx="pop2",
                 path=lambda t: {"s": 0.78 * (1 + 0.045 * math.sin(t * 9) * (t < t_just)),
                                 "sx": 1.0 + 0.25 * math.sin(math.pi * prog(t, t_blur - 0.12, t_blur + 0.12))}))
    KX, KY, KS = 790, 1655, 0.72
    it.append(It(KID_SHAKE("scared", "cover"), t_way, T_POT, KX, KY, KS, enter="pop", exit="none", z=6, sfx="pop3"))
    sharp(it)
    it.append(It(KID("relief", "hold"), T_POT, t_blur, KX, KY, KS, enter="snap", exit="none", z=6, sfx="pop"))
    sharp(it)
    it.append(It(KID("laugh", "hold"), t_blur, T_THREE + 0.1, KX, KY, KS, enter="snap", exit="pop", z=6, sfx="pop3"))
    sharp(it)
    it.append(It(POPCORN, t_way + 0.1, T_THREE + 0.1, 200, 1660, 0.62, -0.15, enter="pop", exit="pop", z=6,
                 path=lambda t: {"rot": -0.15 + 0.05 * math.sin(t * 40) * (t < T_POT)}))
    # 6 #3: the best one (hype, proud kid) -> someone waves at you (pink, cringe)
    t_best, t_some, t_wave = th("best"), th("Someone"), th("waving")
    badge(3, T_THREE + 0.1, T_END + 0.05)
    words(it, [(T_THREE + 0.08, "NUMBER|THREE..."), (t_best, "THE BEST|ONE!")], T_SOMEONE + 0.03, size=260)
    it.append(It(KID("proud", "point"), T_THREE + 0.1, T_SOMEONE + 0.14, 540, MID + 110, 1.5, enter="snap",
                 exit="pop", z=3, sfx="pop"))
    sharp(it)
    pile(it, BOLT, t_best + 0.05, [(150, 1010, -0.2), (950, 800, 0.25)], T_SOMEONE + 0.05, s=0.6, dt=0.08)
    it[-2].sfx = "sparkle"
    # 6+7 ONE shot: the waver, big; glasses off and HE goes blurry in front of us -> NOT GUILTY stamp on him
    words(it, [(t_some, "DON'T WANNA|TALK..."), (t_wave, "WAVING?!")], T_LEGAL - 0.1, size=240, exit="pop")
    t_leg, t_didnt = le("Legally"), le("didnt")
    words(it, [(T_LEGAL + 0.03, "TAKE THEM|OFF."), (t_leg, "LEGALLY..."), (t_didnt, "YOU DIDN'T|SEE THEM.")],
          T_END + 0.03, size=210, exit="pop")
    WX, WY = 620, MID - 90
    it.append(It(WAVER(t_some), T_SOMEONE + 0.05, T_END + 0.14, WX, WY, 1.0, enter="snap", exit="pop", z=3,
                 sfx="pop"))
    it.append(It(HEYBUB, t_wave, T_LEGAL + 0.1, 225, 1190, 0.62, -0.1, enter="pop", exit="pop", z=5, sfx="pop3"))
    it.append(It(KID("cringe", "idle", look=(-0.3, -0.2)), th("talk"), T_LEGAL, 250, 1655, 0.72,
                 enter="pop", exit="none", z=6, sfx="pop2"))
    sharp(it)
    it.append(It(KID("sly", "hold", look=(0.6, 0.0)), T_LEGAL, T_END + 0.1, 250, 1655, 0.72,
                 enter="snap", exit="pop", z=6, sfx="pop"))
    sharp(it)
    it.append(It(STAMP, t_leg + 0.15, T_END + 0.1, WX - 20, WY + 120, 0.85, -0.08, enter="pop", exit="pop", z=7,
                 sfx="ding"))
    sharp(it)
    # 8 END (grid again): wink, glasses on -> "now you know why" (no outro: the loop goes straight back to the hook)
    t_ign, t_now2 = en("ignored"), en("now")
    words(it, [(en("So"), "YOUR FRIEND|WITH GLASSES..."), (t_ign, "IGNORED|YOU?"), (t_now2, "NOW YOU|KNOW WHY!")],
          T_LAST - 0.12, size=240, exit="pop")
    it.append(It(KID("smile", "idle"), T_END - 0.1, t_ign, 540, MID + 110, 1.5, enter="snap", exit="none", z=3,
                 sfx="pop"))
    sharp(it)
    it.append(It(KID("sly", "hold", False), t_ign, t_now2, 460, MID + 110, 1.45, enter="snap", exit="none", z=3,
                 sfx="pop"))
    sharp(it)
    # the LAST frame = the FIRST frame (seamless loop): electric blue, the glowing kid at the same spot, same bolts
    t_know = en("know")

    def end_kid(t):
        if t_know <= t < t_know + 0.35:
            return KID("wink", "idle", glow=True)
        return KID("smile", look=(0.0, -0.2), glow=True)
    it.append(It(end_kid, t_now2, DUR + 1, 540, MID + 110, 1.5, enter="snap", exit="none", z=3, bob=0.0,
                 sfx="sparkle"))
    sharp(it)
    for bx, by, br, ph in ((150, 900, -0.2, 0.0), (930, 880, 0.2, 1.7)):
        it.append(It(BOLT, t_now2 + 0.08, DUR + 1, bx, by, 0.7, br, enter="pop", exit="none", z=5, bob=0.0,
                     path=lambda t, br=br, ph=ph: {"rot": br + 0.12 * math.sin((t - T_LAST) * 13 + ph),
                                                   "s": 0.7 + 0.03 * math.sin((t - T_LAST) * 21 + ph)}))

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
    # the endless canvas (Owen v7): every main picture is a shot at its own spot; the camera glides between them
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
# soft zoom punches on the stressed words, light shakes on the panic / fear beats
PUNCHES = [(0.12, 0.1), (_W("hook", "glasses"), 0.06), (_W("hook", "three"), 0.12), (_W("one", "teacher"), 0.05),
           (_W("one", "NO"), 0.16), (_W("wipe", "slowly"), 0.04), (_W("wipe", "Three"), 0.1),
           (_W("two", "scary"), 0.1), (_W("potato", "off"), 0.06), (_W("potato", "potato"), 0.12),
           (_W("three", "best"), 0.1), (_W("three", "waving"), 0.1), (_W("legal", "Legally"), 0.06),
           (_W("legal", "see"), 0.12), (_W("end", "ignored"), 0.06), (_W("end", "why"), 0.1)]
SHAKES = [(_W("one", "NO"), 0.35, 14), (_W("two", "scary"), 0.4, 10)]
_t3 = _W("wipe", "Three")
EXTRA_SFX = [("tick", _t3 + k * (T_TWO - _t3) / 3) for k in (1, 2)]  # the stopwatch ticks 3 -> 2 -> 1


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

