"""Shot list + frame renderer for the jeans-pocket short (1080x1920, 30 fps).

Every beat is keyed to a narration word (build/jeans_pocket/timing.json), so re-recording
the voice re-times the whole picture. Items enter/exit with pop, slide or drop moves and
carry their own sound effect, which mix.py reads from build/jeans_pocket/sfx.json.

usage: python -m episodes.jeans_pocket.render still 3.2 [5.0 ...]   # PNG stills
       python -m episodes.jeans_pocket.render video                 # silent render
"""
import json
import math
import os
import subprocess
import sys

import cairo

from cinecode.core import back_out, clamp, ease_in, ease_io, ease_out, lerp, noise1, prog, smooth
from episodes.ancestry_en.people import Expr
from episodes.jeans_pocket import art as A

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUILD = os.path.join(ROOT, "build", "jeans_pocket")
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


def JN(pose, look, talk=True):
    """Just Needy sticker that lip-flaps with the narration (he is the narrator)."""
    cache = {}

    def get(t):
        m = mouth_at(t) if talk else 0
        if m not in cache:
            cache[m] = A.jn_sticker(pose, look.talking(m) if m else look)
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


JEANS = A.sticker("jeans", 600, 680, A.draw_jeans)
JEANS_GLOW = A.sticker("jeans_glow", 600, 680, lambda c: A.draw_jeans(c, 1.0))
COINS = A.sticker("coins", 300, 240, A.draw_coins)
PICK = A.sticker("pick", 240, 260, A.draw_pick)
PHONE = A.sticker("phone", 200, 380, A.draw_phone)
WATCH = A.sticker("watch", 560, 560, A.draw_watch)
WATCH_SMALL = A.sticker("watch_nochain", 330, 420, lambda c: A.draw_watch(c, chain=False))
WATCH_CRACK = A.sticker("watch_cracked", 560, 560, lambda c: A.draw_watch(c, True))
HAT = A.sticker("hat", 340, 200, A.draw_hat)
AXE = A.sticker("axe", 360, 360, A.draw_pickaxe)
XMARK = A.sticker("x", 260, 260, A.draw_x)
CHECK = A.sticker("check", 300, 240, A.draw_check)
RING = A.sticker("ring", 240, 240, A.draw_ring, border=10)
ARROW = A.sticker("arrow", 280, 180, A.draw_arrow)
BURST = A.sticker("burst", 360, 360, A.draw_burst)
SHADES = A.sticker("shades", 240, 90, A.draw_sunglasses, border=9)
SUB = A.sticker("subscribe", 300, 96, A.draw_subscribe, border=10)


def clock_st(t):
    q = round(t * 15) / 15
    return A.sticker(("clock", q), 330, 330, lambda c: A.draw_watch(c, False, -q * 9.0, chain=False))


L = A.Look
JB = 1.5          # Just Needy's on-screen scale: ~870 px tall, cropped by the bottom edge like a host
JY = 1640          # sticker centre y for that scale (head around y=1300)
JN_THINK = JN("think", L(Expr(look=(-0.4, -0.3), brows=0.4, mouth="flat")))
JN_SHRUG = JN("shrug", L(Expr(brows=0.5, mouth="smile"), tilt=0.12))
JN_SQUINT = JN("think", L(Expr(look=(0.5, 0.0), mouth="flat"), tilt=-0.1, eyes="squint"))
JN_HOLD_SHOCK = JN("hold", L(Expr(look=(0.6, -0.6), mouth="o"), eyes="shock", sweat=True))
JN_ANGRY = JN("angry", L(Expr(mouth="grin"), angry=True))
JN_POINT = JN("point", L(Expr(look=(0.5, -0.5), brows=0.3, mouth="smile")))
JN_HOLD = JN("hold", L(Expr(look=(0.6, -0.2), mouth="smile")))
JN_SHOCK = JN("shrug", L(Expr(look=(0, -0.5), mouth="o"), eyes="shock", tilt=-0.08))
JN_POINT2 = JN("point", L(Expr(look=(-0.4, -0.6), brows=0.3, mouth="grin")))
JN_SHRUG2 = JN("shrug", L(Expr(look=(0, 0.2), mouth="flat"), tilt=-0.12, eyes="squint"))
JN_WAVE = JN("wave", L(Expr(look=(-0.5, -0.3), mouth="smile")))
JN_COOL0 = JN("cross", L(Expr(mouth="smile")))
JN_COOL = JN("cross", L(Expr(mouth="grin"), sunglasses=True))
JN_SAD = JN("slump", L(Expr(look=(0.5, 0.3), mouth="frown"), eyes="tears", tilt=0.15))
JN_CHEER = JN("angry", L(Expr(look=(0.4, -0.3), mouth="grin"), eyes="normal"))


# ------------------------------------------------------------------ shot list
def jeans_zoom(t0, t1, cx_, cy_, s0, s1, pocket_at=None):
    px, py = A.JEANS_POCKET

    def path(t):
        k = ease_io(prog(t, t0, t1))
        s = lerp(s0, s1, k)
        if pocket_at:
            tx, ty = pocket_at
            x1, y1 = tx - px * s1, ty - py * s1
            return {"x": lerp(cx_, x1, k), "y": lerp(cy_, y1, k), "s": s}
        return {"s": s}
    return path


def words(it, line, specs, t_end, exit="pop"):
    """One title word (or short phrase) per spoken word, popping exactly on it."""
    for idx, txt, x, y, kw in specs:
        it.append(It(T(txt, kw.get("size", 150), kw.get("color", "#FFD23F"), kw.get("ink", "#3A1408"),
                       kw.get("tilt", 0.0)), w(line, idx) - 0.03, kw.get("t1", t_end), x, y, 1.0,
                     exit=kw.get("exit", exit), z=6, sfx=kw.get("sfx", "pop"), path=kw.get("path")))


RED = dict(color="#FF4B3E", ink="#3A0505")


def build_items():
    it = []
    END = DUR + 1
    px, py = A.JEANS_POCKET
    # S1 hook --------------------------------------------------------------
    t_end = S("coins")
    zt = w("hook", 3)
    it.append(It(T("WHAT'S THIS", 110, "#FFFFFF", "#1E2630"), -0.1, w("hook", 3) - 0.05, 540, 230, 1.0, -0.04,
                 z=6, sfx="pop"))
    words(it, "hook", [(3, "TINY", 330, 200, dict(size=170, tilt=-0.06)),
                       (4, "POCKET?", 650, 350, dict(size=170, tilt=0.04, sfx="boom"))], t_end)
    it.append(It(JEANS, -0.15, t_end, 540, 860, 1.0, exit="slide_l", bob=0.4,
                 path=jeans_zoom(zt, zt + 0.5, 540, 860, 1.0, 2.0, pocket_at=(400, 820)), sfx="whoosh"))
    it.append(It(RING, w("hook", 4), t_end, 400, 820, 0.95, z=3, sfx="pop"))
    it.append(It(ARROW, w("hook", 5), t_end, 690, 820, 0.85, z=3, enter="slide_r",
                 path=lambda t: {"x": 690 + 18 * math.sin(t * 14)}))
    it.append(It(JN_THINK, 0.0, t_end, 800, JY, JB, enter="slide_r", exit="slide_d", z=4, bob=0.5))
    it.append(It(BURST, w("hook", 9), t_end, 620, 1180, 0.5, z=5, sfx="boing"))
    # S2/S3 guesses --------------------------------------------------------
    t_end = S("annoy")
    it.append(It(JN_SHRUG, S("coins"), t_end, 540, JY, JB, enter="tumble", exit="slide_d", z=4, side=-1, sfx="whoosh"))
    it.append(It(COINS, S("coins") + 0.05, t_end, 280, 780, 1.05, exit="slide_l", sfx="ding"))
    words(it, "coins", [(5, "COINS?", 280, 500, dict(size=130, color="#FFE066", tilt=-0.06, exit="slide_l"))], t_end)
    it.append(It(PICK, w("picks", 3), t_end, 790, 790, 1.15, exit="slide_r", sfx="pop"))
    words(it, "picks", [(5, "PICKS?", 790, 500, dict(size=130, color="#FF9A5A", tilt=0.06, exit="slide_r"))], t_end)
    # S4 annoy -------------------------------------------------------------
    t_end = S("nothing")
    it.append(It(JN_SQUINT, S("annoy"), t_end, 540, 1560, 1.75, z=4, sfx="pop", bob=0.3))
    words(it, "annoy", [(6, "TO ANNOY", 540, 260, dict(size=150, **RED, tilt=-0.04)),
                        (8, "YOU?!", 560, 430, dict(size=180, **RED, tilt=0.05, sfx="bonk"))], t_end)
    # S5 nothing fits ------------------------------------------------------
    t_rage = w("nothing", 5) - 0.05
    t_end = S("1800s")
    js = 2.5
    jx, jy = 600 - px * js, 860 - py * js
    it.append(It(JEANS, S("nothing"), t_rage, jx, jy, js, enter="slide_u", exit="none", bob=0.2))
    hit = w("nothing", 2)

    def phone_path(t):
        if t < hit:
            k = ease_in(prog(t, S("nothing") + 0.1, hit))
            return {"x": 600, "y": lerp(-300, 650, k), "rot": 0.05}
        k = prog(t, hit, hit + 0.75)
        return {"x": 600 + 700 * k, "y": 650 - 900 * k + 1500 * k * k, "rot": 0.05 + 7 * k}
    it.append(It(PHONE, S("nothing"), t_rage, 600, 650, 1.0, enter="none", exit="none", path=phone_path, sfx="whoosh"))
    it.append(It(JN_HOLD_SHOCK, S("nothing"), t_rage, 230, JY + 40, JB, enter="slide_l", exit="none", z=4))
    words(it, "nothing", [(1, "NOTHING", 600, 180, dict(size=150, **RED, exit="none", t1=t_rage)),
                          (2, "FITS!", 600, 330, dict(size=150, **RED, exit="none", t1=t_rage, sfx="bonk"))], t_end)
    it.append(It(JN_ANGRY, t_rage, t_end, 540, 1500, 1.95, z=4, sfx="growl", bob=0,
                 path=lambda t: {"x": 540 + 14 * noise1(t * 30, 3), "y": 1500 + 10 * noise1(t * 30, 4)}))
    it.append(It(T("NOTHING!", 200, **RED), t_rage + 0.03, t_end, 540, 330, 1.0, 0.05, z=6, sfx="boom",
                 path=lambda t: {"x": 540 + 12 * noise1(t * 35, 7), "rot": 0.05 + 0.03 * noise1(t * 20, 9)}))
    # S6 1800s -------------------------------------------------------------
    t_end = S("cowboys")
    it.append(It(JN_POINT, S("1800s"), t_end, 300, JY, JB, enter="tumble", exit="none", z=4, side=-1))
    it.append(It(clock_st, w("1800s", 3), t_end, 720, 860, 1.05, z=2, sfx="pop"))
    words(it, "1800s", [(2, "THE ANSWER...", 560, 300, dict(size=110, color="#FFFFFF", ink="#1E2630",
                                                            t1=w("1800s", 10) - 0.02))], t_end)
    it.append(It(T("1800s", 260, "#F2C14E", "#4A2A05", -0.06), w("1800s", 10), t_end, 580, 340, 1.0, enter="drop",
                 z=6, sfx="boom"))
    # S7 cowboys & miners / S8 watches (Just Needy stays, gets a hat) -------
    t_end = S("watches")
    t_s9 = S("smash")
    it.append(It(JN_HOLD, S("cowboys"), t_s9, 300, JY, JB, enter="none", exit="slide_l", z=4))
    hx, hy = A.jn_head_offset(JB)
    it.append(It(HAT, w("cowboys", 2), t_s9, 300 + hx - 6, JY + hy - A.HEAD_R * JB * 0.74, 1.12, -0.08, enter="drop",
                 exit="slide_l", z=5, sfx="boing", ein=0.3))
    words(it, "cowboys", [(2, "COWBOYS", 600, 220, dict(size=140, color="#E9A86A", ink="#3A1C05", tilt=-0.05)),
                          (4, "MINERS", 640, 370, dict(size=140, color="#B8C2CC", ink="#1E2630", tilt=0.04))], t_end)
    it.append(It(AXE, w("cowboys", 4), t_end, 830, 1080, 0.9, sfx="clank"))
    it.append(It(PHONE, w("cowboys", 7) - 0.1, t_end, 800, 680, 0.85, 0.1, sfx="pop"))
    it.append(It(XMARK, w("cowboys", 7) + 0.25, t_end, 800, 680, 1.1, z=3, sfx="bonk"))
    t0 = w("watches", 1)
    it.append(It(WATCH, t0, t_s9, 720, 900, 1.0, enter="slide_r", exit="slide_r", sfx="whoosh",
                 path=lambda t: {"rot": 0.22 * math.sin((t - t0) * 6.0) * math.exp(-(t - t0) * 1.3)}))
    words(it, "watches", [(2, "POCKET", 560, 230, dict(size=150, tilt=-0.04, t1=t_s9)),
                          (3, "WATCHES!", 580, 390, dict(size=150, tilt=0.03, t1=t_s9, sfx="ding"))], t_s9)
    # S9 smashed -----------------------------------------------------------
    t_end = S("tiny")
    t_in = w("smash", 3)
    it.append(It(JEANS, S("smash"), t_end, 540, 860, 1.35, enter="slide_u", exit="slide_d", bob=0.3))
    big_pocket = (540 + 200 * 1.35, 860 - 160 * 1.35)

    def watch_in(t):
        k = ease_io(prog(t, t_in - 0.25, t_in + 0.35))
        return {"x": lerp(250, big_pocket[0] - 30, k), "y": lerp(420, big_pocket[1] + 40, k),
                "s": lerp(0.55, 0.3, k), "a": 1 - prog(t, t_in + 0.25, t_in + 0.4)}
    it.append(It(WATCH_SMALL, S("smash") + 0.1, t_in + 0.4, 250, 420, 0.55, exit="none", path=watch_in, z=2,
                 sfx="whoosh"))
    words(it, "smash", [(4, "BIG POCKET", 540, 230, dict(size=130, color="#8FD0FF", ink="#082A4A",
                                                          t1=w("smash", 8) - 0.05))], t_end)
    t_crash = w("smash", 8)
    it.append(It(WATCH_CRACK, t_crash - 0.05, t_end, 560, 620, 0.9, -0.15, z=3, sfx="crash_wood",
                 path=lambda t: {"x": 560 + 16 * noise1(t * 30, 11) * (1 - prog(t, t_crash, t_crash + 0.6))}))
    it.append(It(T("CRUNCH!", 170, **RED, tilt=0.08), t_crash + 0.05, t_end, 560, 250, 1.0, z=6, sfx="boom"))
    it.append(It(JN_SHOCK, t_crash - 0.1, t_end, 820, JY + 60, JB, enter="slide_d", exit="slide_d", z=4))
    # S10 the tiny pocket --------------------------------------------------
    t_end = S("nobody")
    js = 2.1
    jx, jy = 600 - px * js, 900 - py * js
    it.append(It(JEANS_GLOW, S("tiny"), t_end, jx, jy, js, enter="slide_u", exit="slide_l", bob=0.2))
    pocket_scr = (jx + px * js, jy + py * js)
    it.append(It(RING, w("tiny", 4), w("tiny", 7), pocket_scr[0], pocket_scr[1], 0.95, z=3, sfx="pop"))
    t_drop0, t_land = w("tiny", 6), w("tiny", 9)
    clip_top = pocket_scr[1] - 80 * js / 2 + 6

    def into_pocket(t):
        k = ease_in(prog(t, t_drop0, t_land))
        return {"x": pocket_scr[0], "y": lerp(-250, clip_top + 10, k), "rot": 0.0}
    it.append(It(WATCH_SMALL, t_drop0, t_end, pocket_scr[0], 300, 0.4, enter="none", exit="slide_l",
                 path=into_pocket, clip_y=clip_top, z=2, sfx="slide_down"))
    words(it, "tiny", [(4, "TINY", 520, 190, dict(size=140, tilt=-0.05, t1=t_land - 0.12)),
                       (5, "POCKET", 600, 340, dict(size=140, tilt=0.04, t1=t_land - 0.12))], t_end)
    it.append(It(CHECK, t_land, t_end, 860, 1080, 0.9, z=5, sfx="ding"))
    it.append(It(T("WATCH|POCKET!", 160, "#7CE07C", "#0B3A12"), t_land - 0.05, t_end, 560, 320, 1.0, -0.04, z=6,
                 sfx="tada"))
    it.append(It(JN_POINT2, S("tiny") + 0.1, t_end, 230, JY + 40, JB, enter="slide_l", exit="slide_l", z=4))
    # S11 nobody carries one -----------------------------------------------
    t_end = S("never")
    it.append(It(JN_SHRUG2, S("nobody"), t_end, 540, JY - 20, 1.6, enter="tumble", exit="fall", z=4, side=1))
    it.append(It(WATCH_SMALL, w("nobody", 1), w("nobody", 5) + 0.35, 540, 680, 0.85, sfx="pop", sfx_out="poof"))
    it.append(It(XMARK, w("nobody", 4), w("nobody", 5) + 0.35, 540, 700, 1.1, z=3, sfx="bonk"))
    words(it, "nobody", [(0, "NOBODY", 540, 250, dict(size=170, color="#8FD0FF", ink="#082A4A",
                                                     t1=w("nobody", 5) - 0.02))], t_end)
    it.append(It(T("2026", 190, "#8FD0FF", "#082A4A", 0.05), w("nobody", 5), t_end, 540, 280, 1.0, z=6, sfx="pop"))
    # S12 the pocket never left --------------------------------------------
    t_end = S("solved")
    it.append(It(JEANS_GLOW, S("never"), t_end, 500, 850, 1.25, exit="slide_d", sfx="pop"))
    words(it, "never", [(3, "NEVER", 480, 200, dict(size=160, tilt=-0.05)),
                        (4, "LEFT!", 600, 370, dict(size=170, tilt=0.05, sfx="sparkle"))], t_end)
    it.append(It(JN_WAVE, S("never") + 0.05, t_end, 850, JY + 80, JB, enter="slide_r", exit="slide_d", z=4))
    # S13 mystery solved ---------------------------------------------------
    t_glass = w("solved", 1)
    t_end = S("phone")
    it.append(It(JN_COOL0, S("solved") - 0.05, t_glass + 0.18, 540, 1560, 1.8, exit="none", sfx="pop", bob=0.3))
    it.append(It(JN_COOL, t_glass + 0.18, t_end, 540, 1560, 1.8, enter="none", exit="fall", bob=0.3, side=-1,
                 eout=0.25))
    hx, hy = A.jn_head_offset(1.8)

    def glasses(t):
        k = ease_in(prog(t, t_glass - 0.25, t_glass + 0.18))
        return {"y": lerp(-100, 1560 + hy - 4 * 1.8, k)}
    it.append(It(SHADES, t_glass - 0.25, t_glass + 0.18, 540, 0, 0.74 * 1.8, enter="none", exit="none", path=glasses,
                 z=5, sfx="whoosh"))
    words(it, "solved", [(0, "MYSTERY", 540, 230, dict(size=170, tilt=-0.04)),
                         (1, "SOLVED!", 560, 410, dict(size=170, tilt=0.04, sfx="tada"))], t_end)
    # S14 ...but my phone / S15 the subscribe button fits ------------------
    t_cta = S("cta")
    it.append(It(JN_SAD, S("phone"), t_cta, 250, JY + 30, JB, enter="slide_l", exit="none", z=4))
    it.append(It(JN_CHEER, t_cta, END, 250, JY + 30, JB, enter="none", exit="none", z=4,
                 path=lambda t: {"y": JY + 30 - 60 * abs(math.sin((t - t_cta) * 7)) * (t > w("cta", 5))}))
    js = 2.1
    jx, jy = 760 - px * js, 1000 - py * js
    it.append(It(JEANS, S("phone") - 0.02, END, jx, jy, js, enter="slide_r", exit="none", bob=0.0))
    ptop = jy + py * js - 80 * js / 2 + 6
    t_push = w("phone", 3)

    def squeeze_in(t):
        if t > t_cta:  # gives up: flung away
            k = prog(t, t_cta, t_cta + 0.6)
            return {"x": jx + px * js + 600 * k, "y": ptop - 95 - 700 * k + 900 * k * k, "rot": 6 * k}
        k = ease_in(prog(t, S("phone") + 0.1, t_push))
        y = lerp(-300, ptop - 95, k)
        if t > t_push:  # stuck: shoves and wiggles, never goes in
            q = t - t_push
            y += 22 * abs(math.sin(q * 11)) * math.exp(-q * 0.8)
            return {"x": jx + px * js + 6 * math.sin(q * 23), "y": y, "rot": 0.08 * math.sin(q * 17)}
        return {"x": jx + px * js, "y": y, "rot": 0.0}
    it.append(It(PHONE, S("phone") + 0.1, END, 760, 0, 0.62, enter="none", exit="none", path=squeeze_in,
                 clip_y=ptop + 12, z=2, sfx="whoosh"))
    words(it, "phone", [(1, "...STILL", 520, 230, dict(size=140, color="#B9C3CF", ink="#1E2630", t1=t_cta)),
                        (3, "DOESN'T FIT", 560, 380, dict(size=130, color="#B9C3CF", ink="#1E2630", t1=t_cta,
                                                          sfx="bonk"))], t_cta)
    t_fit = w("cta", 5)

    def sub_in(t):
        k = ease_in(prog(t, w("cta", 3), t_fit))
        return {"x": jx + px * js, "y": lerp(-150, ptop + 18, k)}
    it.append(It(SUB, w("cta", 3), END, 760, 0, 0.55, enter="none", exit="none", path=sub_in, clip_y=ptop + 28,
                 z=2, sfx="slide_down"))
    it.append(It(T("IT FITS!", 190, "#7CE07C", "#0B3A12", -0.05), t_fit, END, 560, 320, 1.0, z=6, sfx="tada"))
    it.append(It(CHECK, t_fit + 0.08, END, 890, 700, 0.8, z=5, sfx="ding"))
    it.sort(key=lambda i: i.z)
    return it


ITEMS = build_items()
CUTS = sorted({S(l) for l in LN} | {w("nothing", 5) - 0.05})
EXTRA_SFX = [("rewind", w("1800s", 6)), ("scratch", S("1800s") - 0.05), ("bonk", w("nothing", 2)),
             ("boing", w("nothing", 2) + 0.05), ("click", w("watches", 3)), ("bonk", w("phone", 3)),
             ("bonk", w("phone", 5)), ("wah", E("phone") - 0.15), ("thud", S("coins") + 0.34),
             ("thud", S("1800s") + 0.34), ("thud", S("nobody") + 0.34), ("rip", S("tiny")), ("rip", S("never"))]
SHAKES = [(w("nothing", 5) - 0.05, 0.55, 22), (w("smash", 8) - 0.05, 0.45, 26), (w("1800s", 10) + 0.18, 0.25, 12),
          (w("hook", 4), 0.2, 10), (w("solved", 1) + 0.18, 0.2, 10)]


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


def frame(t):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cx = cairo.Context(s)
    draw_bg(cx, t)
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
