"""Shot list + frame renderer for the glasses Short (1080x1920, 30 fps), built on the Owen & Mzee engine
(endless canvas, continuous camera, sticker drawings). All pictures are our own drawings (episodes/favorite_child/art.py).

The running joke: when the kid takes his glasses off, the WORLD goes blurry (background + everything else), while he
and the titles stay sharp. The background colour follows the emotion of each beat (script.EMOTION). No outro and no
fade: the last line ends and the video loops straight back to the hook.

usage: python -m episodes.favorite_child.render still 3.2 [5.0 ...]
       python -m episodes.favorite_child.render sheet
       python -m episodes.favorite_child.render video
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
from episodes.favorite_child import art as G

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUILD = os.path.join(ROOT, "build", "favorite_child")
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


def KID(mood="smile", pose="idle", glasses=True, look=(0.0, 0.0), crown=False, shake=0.0):
    return AS(("kid", mood, pose, glasses, look, crown, round(shake, 2)), 760, 820,
              lambda c: (c.translate(0, -10), G.draw_kid(c, mood, pose, glasses, look, shake, 0.0, False, crown)))


def KID_SHAKE(mood="panic", pose="idle", crown=False):
    def get(t):
        return KID(mood, pose, True, crown=crown, shake=round(math.sin(t * 47) * 0.8, 1))
    return get


def SIB(mood="annoyed", pose="idle", look=(0.0, 0.0), shake=0.0):
    return AS(("sib", mood, pose, look, round(shake, 2)), 760, 820,
              lambda c: (c.translate(0, -10), G.draw_sib(c, mood, pose, look, shake)))


def SIB_SHAKE(mood="guilty", pose="idle"):
    def get(t):
        return SIB(mood, pose, shake=round(math.sin(t * 43) * 0.7, 1))
    return get


def MOM(mood="sweet", shake=0.0):
    return AS(("mom", mood, round(shake, 2)), 760, 860, lambda c: (c.translate(0, 0), G.draw_mom(c, mood, shake)))


def MOM_SHAKE(mood="angry"):
    def get(t):
        return MOM(mood, round(math.sin(t * 53) * 0.9, 1))
    return get


VASE = AS("vase", 400, 560, G.draw_vase)
VASE_BR = AS("vase_br", 480, 520, lambda c: G.draw_vase(c, True))
HEART = AS("heart", 340, 300, lambda c: G.draw_heart(c, 120))
STEAM = AS("steam", 300, 320, lambda c: (c.translate(0, 70), G.draw_steam(c)))
MINI_BLINK = AS("mini_blink", 260, 300, lambda c: G.draw_mini(c, "sib", True))


def BREAK(t0):
    def get(t):
        return VASE_BR if t >= t0 else VASE
    return get


def PHONE(who):
    return AS(("phone", who), 460, 800, lambda c: G.draw_phone(c, who))


def PHONE_SWAP(t0):
    def get(t):
        return PHONE("josh" if t >= t0 else "baby")
    return get


def PHONE_LIST(off):
    off = round(off / 6) * 6  # quantized: a few dozen cached frames for the whole scroll
    return AS(("phone_list", off), 460, 800, lambda c: G.draw_phone_list(c, off))


def PHONE_SCROLL(t_list, t0, t1):
    """'My Baby' card -> (flip) the contact list, which flicks down, down, down... and lands on grey Josh."""
    end = G.phone_list_end()

    def get(t):
        if t < t_list:
            return PHONE("baby")
        u = prog(t, t0, t1)
        # a fast flick that keeps going, then a soft landing with a tiny bounce
        f = 1 - (1 - u) ** 1.7 + 0.025 * math.sin(math.pi * prog(t, t1 - 0.1, t1 + 0.14)) * (t > t1 - 0.1)
        return PHONE_LIST(end * min(f, 1.03))
    return get


def SIB_TWITCH(t0):
    """Josh, close up, deadpan... then one eye starts twitching."""
    def get(t):
        d = t - t0
        tw = d > 0.3 and int((d - 0.3) / 0.09) % 3 != 2
        return SIB("twitch" if tw else "deadpan")
    return get


def ALBUM(who):
    return AS(("album", who), 880, 640, lambda c: G.draw_album(c, "sib" if who == "empty" else who,
                                                                 0 if who == "empty" else 3))


ALBUM_COVER = AS("album_cover", 700, 640, G.draw_album_cover)
PAGE = AS("page", 420, 580, G.draw_page)
MINI_YOU = AS("mini_you", 260, 300, lambda c: G.draw_mini(c, "you"))
MINI_SIB = AS("mini_sib", 260, 300, lambda c: G.draw_mini(c, "sib"))


def ALBUM_STAGES(t_open, t_empty):
    """Closed cover -> opens on "album" -> your pages; from t_empty his (empty) pages."""
    def get(t):
        if t < t_open:
            return ALBUM_COVER
        return ALBUM("empty" if t >= t_empty else "you")
    return get


def COUNTER(t0, t1, n1=200, t_three=None):
    def get(t):
        sad = t_three is not None and t >= t_three
        n = 3 if sad else max(1, int(round(n1 * smooth(prog(t, t0, t1)))))
        return AS(("counter", n, sad), 480, 280, lambda c: G.draw_counter(c, n, sad))
    return get


def BADGE(n):
    return AS(("badge", n), 320, 320, lambda c: G.draw_badge(c, n))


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


# ------------------------------------------------------------------ emotion colours
TEAR = 0.4
_W = WD
T_ONE, T_TWO, T_THREE, T_END = S("one") - 0.1, S("two") - 0.1, S("three") - 0.1, S("end") - 0.1
T_AND = _W("hook", "and") - 0.06
T_VASE = _W("one", "vase")
T_MOM = _W("one", "mom") - 0.1
T_SPOON, T_WHO = S("spoon") - 0.1, _W("spoon", "WHO") - 0.06
T_SAVED, T_JUST, T_JOSH = _W("two", "saved") - 0.05, _W("josh", "Just") - 0.05, _W("josh", "Josh")
T_ALB, T_TWOH = _W("three", "family") - 0.05, _W("three", "Two")
T_BLINK, T_THREE_N, T_HES = S("blink") - 0.1, _W("blink", "Three"), _W("blink", "hes") - 0.06
GOLD_TOP, GOLD_BOT = (1.0, 0.85, 0.36), (0.96, 0.56, 0.16)
COLOR_SEGS = [(0.0, T_AND, GOLD_TOP, GOLD_BOT),                                # the favorite: royal gold, frame 0
              (T_AND, T_ONE, (0.66, 0.78, 0.55), (0.34, 0.5, 0.32)),            # sibling: jealous green
              (T_VASE - 0.05, T_MOM, (1.0, 0.42, 0.38), (0.78, 0.1, 0.14)),     # PANIC: red
              (T_MOM, T_SPOON, (1.0, 0.78, 0.88), (0.95, 0.46, 0.66)),          # sweet mom: pink
              (T_WHO, T_TWO, (0.86, 0.16, 0.12), (0.42, 0.02, 0.05)),           # WHO DID THIS: furious dark red
              (T_SAVED, T_JUST, (1.0, 0.86, 0.6), (1.0, 0.5, 0.7)),             # "My Baby": glowing pink-gold
              (T_JUST, T_THREE, (0.78, 0.8, 0.83), (0.5, 0.53, 0.58)),          # ...Josh.: flat grey
              (T_ALB, T_BLINK, (1.0, 0.8, 0.4), (0.98, 0.45, 0.15)),            # 200 photos: hype orange
              (T_BLINK, T_END, (0.72, 0.78, 0.9), (0.4, 0.46, 0.62)),           # three. blinking: cold blue-grey
              (T_END, DUR + 2, GOLD_TOP, GOLD_BOT)]                             # loop: back to frame 0's gold
BLUR_SEGS = []


def blur_r(t):
    return 0.0


FLASHES = []
EXTRA_SFX = []
MID = 1150
KX, KY, KS = 830, 1665, 0.72  # the small reaction face (bottom right)
HEARTS0 = ((165, 880, -0.25, 0.0), (915, 860, 0.25, 1.7))  # the two hearts of frame 0 (and of the last frame)


def hearts_path(br, ph, t_ref=0.0):
    return lambda t: {"rot": br + 0.1 * math.sin((t - t_ref) * 7 + ph),
                      "s": 0.5 * (1 + 0.06 * math.sin((t - t_ref) * 9 + ph))}


def build_items():
    it = []
    h, o, sp, tw, jo, th, bl, en = [(lambda wd, n=0, l=l: WD(l, wd, n)) for l in
                                    ("hook", "one", "spoon", "two", "josh", "three", "blink", "end")]

    def badge(n, t0, t1):
        it.append(It(BADGE(n), t0, t1, 112, 790, 0.5, -0.08, enter="pop", exit="pop", z=8, bob=0.0, sfx="ding",
                     path=lambda t: {"rot": -0.08 + 0.04 * math.sin(t * 3)}))
        it[-1].noshot = True

    # 1 HOOK: frame 0 = the crowned favorite + two hearts on royal gold; "...and your sibling KNOWS it" (green, glare)
    t_fav = h("favorite")
    words(it, [(0.03, "3 SIGNS..."), (h("secretly"), "YOU'RE SECRETLY..."), (t_fav, "THE FAVORITE|CHILD!")],
          T_AND, size=270)
    words(it, [(T_AND + 0.03, "AND YOUR SIBLING|KNOWS IT..."), ], T_ONE + 0.03, size=230, exit="pop")

    def hook_kid(t):
        return KID("proud", "point" if t >= t_fav else "idle", crown=True)
    it.append(It(hook_kid, 0.0, T_AND, 540, MID + 110, 1.5, enter="none", exit="none", z=3, bob=0.0,
                 path=lambda t: {"y": MID + 110 - 45 * math.sin(math.pi * prog(t, t_fav, t_fav + 0.26))},
                 sfx=None))
    for bx, by, br, ph in HEARTS0:
        it.append(It(HEART, 0.0, T_AND + 0.1, bx, by, 0.5, br, enter="none", exit="pop", z=5, bob=0.0,
                     path=hearts_path(br, ph)))
    it.append(It(SIB("annoyed", look=(-0.6, 0.0)), T_AND, T_ONE + 0.14, 540, MID + 110, 1.5, enter="snap",
                 exit="pop", z=3, sfx="pop"))
    it.append(It(KID("smug", crown=True), h("knows"), T_ONE + 0.1, KX - 620, KY, KS, enter="pop", exit="pop", z=6,
                 sfx="pop2"))
    # 2 #1: you break a vase (red panic) -> mom, all sweet (pink, hearts)
    badge(1, T_ONE + 0.1, T_TWO + 0.05)
    words(it, [(T_ONE + 0.08, "NUMBER|ONE!"), (o("You"), "YOU BREAK|A VASE..."), (o("and"), "AND MOM SAYS...")],
          o("Aww"), size=250)
    words(it, [(o("Aww"), "AWW..."), (o("accidents"), "ACCIDENTS HAPPEN,|SWEETIE!")], T_SPOON + 0.03, size=240,
          exit="pop", color="#FFFFFF", ink="#B0124A")
    it.append(It(BREAK(T_VASE), T_ONE + 0.1, T_MOM + 0.14, 520, MID + 50, 1.45, enter="snap", exit="pop", z=3,
                 sfx="pop", path=lambda t: {"rot": 0.22 * math.sin((t - T_ONE) * 9) * smooth(prog(t, T_ONE, T_VASE))
                                            * (t < T_VASE)}))
    it.append(It(KID_SHAKE("panic"), o("break"), T_MOM + 0.1, KX, KY, KS, enter="pop", exit="pop", z=6, sfx="pop3"))
    it[-1].sfx = "pop3"
    it.append(It(MOM("sweet"), T_MOM, T_SPOON + 0.14, 540, MID + 140, 1.45, enter="snap", exit="pop", z=3, sfx="pop",
                 path=lambda t: {"rot": 0.04 * math.sin(t * 5)}))
    pile(it, HEART, o("Aww") + 0.05, [(160, 900, -0.25), (920, 880, 0.25), (150, 1330, -0.1)], T_SPOON + 0.1,
         s=0.45, dt=0.12)
    it.append(It(KID("smug", crown=True), o("accidents"), T_SPOON + 0.1, KX, KY, KS, enter="pop", exit="pop", z=6,
                 sfx="sparkle"))
    # 3 your sibling breaks a SPOON? -> WHO DID THIS?! (furious red, shaking)
    words(it, [(T_SPOON + 0.03, "YOUR SIBLING|BREAKS A SPOON?")], T_WHO, size=230)
    words(it, [(T_WHO + 0.02, "WHO DID|THIS?!")], T_TWO + 0.03, size=300, exit="pop", color="#FFFFFF",
          ink="#5A0004")
    it.append(It(SIB_SHAKE("guilty", "spoon"), T_SPOON, T_WHO + 0.14, 540, MID + 110, 1.5, enter="snap", exit="pop",
                 z=3, sfx="pop"))
    it.append(It(MOM_SHAKE("angry"), T_WHO, T_TWO + 0.14, 540, MID + 150, 1.6, enter="snap", exit="pop", z=3,
                 sfx="pop"))
    pile(it, T("!!", 220, "#FFFFFF", "#5A0004"), T_WHO + 0.08, [(150, 1010, -0.25), (935, 990, 0.25)], T_TWO + 0.1,
         s=0.75, dt=0.06)
    it.append(It(SIB("shock"), T_WHO + 0.12, T_TWO + 0.1, KX - 620, KY, KS, enter="pop", exit="pop", z=6,
                 sfx="pop2"))
    # 4 #2: mom's phone: "My Baby" + 3 hearts (glowing pink-gold) -> scroll... "Josh." (flat grey)
    badge(2, T_TWO + 0.1, T_THREE + 0.05)
    words(it, [(T_TWO + 0.08, "NUMBER|TWO!"), (tw("Check"), "CHECK MOM'S|PHONE..."), (T_SAVED, "SAVED AS|MY BABY!")],
          jo("Your"), size=250)
    words(it, [(jo("Your") + 0.03, "YOUR SIBLING?"), (T_JUST, "JUST...")], T_JOSH - 0.02,
          size=260, exit="none", color="#FFFFFF", ink="#3C4250")
    words(it, [(T_JOSH - 0.02, "JOSH.")], T_THREE + 0.03, size=170, exit="pop", color="#A3A8B4", ink="#5A606A")
    t_list, t_scroll = T_JUST + 0.1, T_JUST + 0.16
    it.append(It(PHONE_SCROLL(t_list, t_scroll, T_JOSH - 0.12), T_TWO + 0.1, T_THREE + 0.14, 470, MID + 30, 1.32,
                 enter="snap", exit="pop", z=3, sfx="pop",
                 path=lambda t: {"sx": 1 - 0.85 * math.sin(math.pi * prog(t, T_JUST - 0.02, T_JUST + 0.22)),
                                 "a": 0.0 if t >= T_JOSH - 0.02 else 1.0}))
    for q in range(9):  # the flick: fast ticks that slow down as the list lands
        EXTRA_SFX.append(("tick", t_scroll + (T_JOSH - 0.12 - t_scroll) * (q / 9) ** 1.8))
    # "Josh." hard cut to his face, close: deadpan, a slow push in, one eye twitching... crickets
    it.append(It(SIB_TWITCH(T_JOSH), T_JOSH - 0.02, T_THREE + 0.14, 540, MID + 200, 2.0, enter="none", exit="pop",
                 z=4, bob=0.0, path=lambda t: {"s": 2.0 + 0.35 * smooth(prog(t, T_JOSH, T_THREE + 0.1))}))
    EXTRA_SFX.append(("crickets", T_JOSH + 0.3))
    hs = [tw("three"), tw("hearts"), tw("hearts") + 0.16]
    for k, (x, y, r) in enumerate([(890, 760, 0.25), (930, 1010, -0.1), (900, 1250, 0.2)]):
        it.append(It(HEART, hs[k], T_JUST, x, y, 0.45, r, enter="pop", exit="pop", z=5, sfx=f"pop{k + 1}"))
    it.append(It(KID("proud", crown=True), T_SAVED + 0.1, T_JUST, KX + 20, KY, KS, enter="pop", exit="none", z=6,
                 sfx="sparkle"))
    # 5 #3: the family album: 200 photos of you (hype orange, the counter runs) -> his page: three. one blinking.
    badge(3, T_THREE + 0.1, T_END + 0.05)
    words(it, [(T_THREE + 0.08, "NUMBER|THREE!"), (T_ALB, "THE FAMILY|ALBUM..."), (T_TWOH, "200 PHOTOS|OF YOU!")],
          T_BLINK, size=250)
    words(it, [(T_BLINK + 0.03, "YOUR SIBLING?"), (T_THREE_N, "THREE."), (bl("And"), "AND IN ONE..."),
               (T_HES + 0.03, "HE'S|BLINKING.")], T_END + 0.03, size=250, exit="pop", color="#FFFFFF", ink="#2E3A5C")
    AX, AY, AS_ = 540, MID + 60, 1.12  # the album
    t_open = th("album") - 0.02
    e3 = E("three")

    def album_path(t):
        sx = 1.0
        if t_open <= t < t_open + 0.3:  # the cover swings open
            sx = 0.25 + 0.75 * back_out(prog(t, t_open, t_open + 0.3), 1.6)
        if T_BLINK <= t < T_BLINK + 0.26:  # flip over to his pages
            sx = 1 - 0.85 * math.sin(math.pi * prog(t, T_BLINK, T_BLINK + 0.26))
        s_ = AS_ * (0.92 if t < t_open else 1.0)
        return {"sx": sx, "s": s_, "rot": 0.03 * math.sin(t * 6) * (t < t_open)}
    it.append(It(ALBUM_STAGES(t_open, T_BLINK + 0.13), T_THREE + 0.1, T_HES + 0.14, AX, AY, AS_, enter="snap",
                 exit="pop", z=3, sfx="sparkle", path=album_path))
    EXTRA_SFX.append(("pop2", t_open))  # the cover opens
    # pages flip like crazy while "two hundred photos" is said
    FLIP = 0.2
    PX = 228 * AS_ / 1.12

    def page_path(t):
        u = math.cos(math.pi * (((t - T_TWOH) % FLIP) / FLIP))
        return {"x": AX + PX * u, "sx": u if abs(u) > 0.02 else 0.02, "s": AS_ * 0.96}
    it.append(It(PAGE, T_TWOH, e3 - 0.02, AX + PX, AY, AS_ * 0.96, enter="none", exit="none", z=4, bob=0.0,
                 path=page_path))
    EXTRA_SFX.extend(("tick", T_TWOH + k * FLIP) for k in range(int((e3 - T_TWOH) / FLIP)))
    # ...and your photos burst out of the album and pile up all around it
    spots = [(150, 1000, -0.4), (935, 980, 0.35), (175, 1290, 0.25), (910, 1270, -0.3), (140, 1580, -0.15),
             (945, 1560, 0.3), (250, 1820, 0.2), (830, 1830, -0.25), (330, 720, -0.3), (750, 720, 0.28),
             (900, 760, -0.15)]
    n_ph = len(spots)
    for k, (tx, ty, tr) in enumerate(spots):
        st = T_TWOH + 0.05 + k * (e3 - T_TWOH - 0.05) / n_ph

        def ph_path(t, st=st, tx=tx, ty=ty, tr=tr):
            p = smooth(prog(t, st, st + 0.38))
            return {"x": lerp(AX, tx, p), "y": lerp(AY - 60, ty, p) - 330 * math.sin(math.pi * p),
                    "rot": tr + (1 - p) * 5.0 * (1 if k % 2 else -1), "s": 0.12 + 0.48 * p}
        it.append(It(MINI_YOU, st, T_BLINK + 0.25 + 0.025 * k, tx, ty, 0.6, tr, enter="none", exit="fall", z=5,
                     path=ph_path, sfx=f"pop{1 + k % 7}", eout=0.45))
    it.append(It(COUNTER(T_TWOH, e3, 200, T_THREE_N), T_TWOH, T_HES + 0.1, 540, 1670, 0.8, -0.04,
                 enter="pop", exit="pop", z=6, sfx="ding"))
    # his page: empty... then THREE photos drop in, one by one
    for k, (x, y) in enumerate([(-200, 0), (110, -140), (300, 140)]):
        it.append(It(MINI_BLINK if k == 2 else MINI_SIB, T_THREE_N + 0.02 + 0.12 * k, T_HES + 0.1,
                     AX + x * AS_, AY + y * AS_, 0.78 * AS_, (k - 1) * 0.06, enter="drop", exit="pop", z=5,
                     sfx=f"pop{3 - k}", ein=0.3))
    FLASHES.append(T_HES + 0.02)  # camera flash: the blinking photo
    EXTRA_SFX.append(("click", T_HES + 0.02))
    it.append(It(MINI_BLINK, T_HES, T_END + 0.14, 540, MID + 60, 2.3, -0.06, enter="snap", exit="pop", z=3,
                 sfx="pop"))
    it.append(It(KID("laugh", crown=True), T_HES + 0.12, T_END + 0.1, KX + 20, KY, KS, enter="pop", exit="pop", z=6,
                 sfx="pop3"))
    # 6 END: send this to your sibling (pointing, crowned) -> "not sorry" wink -> the last frame = frame 0
    t_say, t_not = en("say"), en("Not")
    words(it, [(en("So"), "SEND THIS TO|YOUR SIBLING..."), (t_say, "AND SAY SORRY..."), (t_not, "NOT SORRY!")],
          T_LAST - 0.12, size=240, exit="pop")

    def end_kid(t):
        if t < t_say:
            return KID("proud", "point", crown=True)
        if t < t_not + 0.45:
            return KID("wink", "idle", crown=True) if t >= t_not else KID("smug", "idle", crown=True)
        return KID("proud", "idle", crown=True)
    it.append(It(end_kid, T_END - 0.1, DUR + 1, 540, MID + 110, 1.5, enter="snap", exit="none", z=3, bob=0.0,
                 sfx="pop"))
    for bx, by, br, ph in HEARTS0:
        it.append(It(HEART, t_not + 0.05, DUR + 1, bx, by, 0.5, br, enter="pop", exit="none", z=5, bob=0.0,
                     path=hearts_path(br, ph, T_LAST)))
    it[-1].sfx = "sparkle"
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
# soft zoom punches on the stressed words, light shakes on the panic / fear beats
PUNCHES = [(0.12, 0.08), (_W("hook", "favorite"), 0.1), (_W("hook", "knows"), 0.06), (T_VASE, 0.12),
           (_W("one", "Aww"), 0.06), (_W("spoon", "spoon"), 0.05), (T_WHO + 0.06, 0.2), (T_SAVED + 0.05, 0.08),
           (T_TWOH, 0.1), (T_THREE_N, 0.08), (T_HES + 0.06, 0.14), (_W("end", "Not"), 0.1)]
SHAKES = [(T_VASE, 0.3, 10), (T_WHO + 0.04, 0.55, 18), (T_THREE_N, 0.3, 9)]
EXTRA_SFX.append(("shatter", T_VASE))  # the vase breaks (light ceramic shatter, no thud)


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

