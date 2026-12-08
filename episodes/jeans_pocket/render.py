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
class It:
    def __init__(self, st, t0, t1, x, y, s=1.0, rot=0.0, enter="pop", exit="pop", z=0, bob=1.0,
                 path=None, sfx=None, sfx_out=None, clip_y=None, ein=0.24, eout=0.16):
        self.st, self.t0, self.t1 = st, t0, t1
        self.x, self.y, self.s, self.rot = x, y, s, rot
        self.enter, self.exit, self.z, self.bob = enter, exit, z, bob
        self.path, self.clip_y, self.ein, self.eout = path, clip_y, ein, eout
        default_in = {"pop": "pop", "slide_l": "whoosh", "slide_r": "whoosh", "slide_u": "whoosh",
                      "slide_d": "whoosh", "drop": "thud", "none": None, "fade": None}
        self.sfx = default_in.get(enter) if sfx is None else (sfx or None)
        self.sfx_out = sfx_out
        self.seed = abs(hash((round(t0, 2), x, y))) % 1000

    def state(self, t):
        if t < self.t0 or t >= self.t1:
            return None
        x, y, s, rot, a, sx, sy = self.x, self.y, self.s, self.rot, 1.0, 1.0, 1.0
        if self.path:
            d = self.path(t)
            x, y, s, rot = d.get("x", x), d.get("y", y), d.get("s", s), d.get("rot", rot)
            a = d.get("a", a)
        # idle float
        ph = self.seed * 0.37
        y += math.sin(t * 2.6 + ph) * 5 * self.bob
        rot += math.sin(t * 1.9 + ph) * 0.012 * self.bob
        u = prog(t, self.t0, self.t0 + self.ein)
        if self.enter == "pop":
            s *= back_out(u, 2.2)
            rot += (1 - smooth(u)) * (0.3 if self.seed % 2 else -0.3)
        elif self.enter.startswith("slide"):
            k = 1 - back_out(u, 1.2)
            dx, dy = {"slide_l": (-1300, 0), "slide_r": (1300, 0), "slide_u": (0, -2100), "slide_d": (0, 2100)}[self.enter]
            x += dx * k
            y += dy * k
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
            elif self.exit.startswith("slide"):
                dx, dy = {"slide_l": (-1300, 0), "slide_r": (1300, 0), "slide_u": (0, -2100), "slide_d": (0, 2100)}[self.exit]
                x += dx * ease_in(v)
                y += dy * ease_in(v)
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


def clock_st(t):
    q = round(t * 15) / 15
    return A.sticker(("clock", q), 330, 330, lambda c: A.draw_watch(c, False, -q * 9.0, chain=False))


L = A.Look
JN_THINK = A.jn_sticker("think", L(Expr(look=(-0.4, -0.3), brows=0.4, mouth="flat")))
JN_SHRUG = A.jn_sticker("shrug", L(Expr(brows=0.5, mouth="smile"), tilt=0.12))
JN_SQUINT = A.jn_sticker("think", L(Expr(look=(0.5, 0.0), mouth="flat"), tilt=-0.1))
JN_ANGRY = A.jn_sticker("angry", L(Expr(mouth="grin"), angry=True))
JN_POINT = A.jn_sticker("point", L(Expr(look=(0.5, -0.5), brows=0.3, mouth="smile")))
JN_HOLD = A.jn_sticker("hold", L(Expr(look=(0.6, -0.2), mouth="smile")))
JN_SHRUG2 = A.jn_sticker("shrug", L(Expr(look=(0, 0.2), mouth="flat"), tilt=-0.12))
JN_COOL0 = A.jn_sticker("cross", L(Expr(mouth="smile")))
JN_COOL = A.jn_sticker("cross", L(Expr(mouth="grin"), sunglasses=True))
JN_SAD = A.jn_sticker("slump", L(Expr(look=(0.3, 0.7), mouth="flat"), sweat=True, tilt=0.18))


# ------------------------------------------------------------------ shot list
def jeans_zoom(t0, t1, cx_, cy_, s0, s1, pocket_at=None):
    """Jeans path: scale s0->s1 over [t0, t1]; if pocket_at, keep the tiny pocket heading there."""
    px, py = A.JEANS_POCKET

    def path(t):
        k = ease_io(prog(t, t0, t1))
        s = lerp(s0, s1, k)
        if pocket_at:
            tx, ty = pocket_at
            x0, y0 = cx_, cy_
            x1, y1 = tx - px * s1, ty - py * s1
            return {"x": lerp(x0, x1, k), "y": lerp(y0, y1, k), "s": s}
        return {"s": s}
    return path


def build_items():
    it = []
    END = DUR + 1
    # S1 hook --------------------------------------------------------------
    t_end = S("coins")
    zt = w("hook", 3)
    it.append(It(T("TINY|POCKET?", 160), -0.1, t_end, 540, 330, 1.0, -0.04, z=5, sfx="pop"))
    it.append(It(JEANS, -0.15, t_end, 540, 1050, 1.15, exit="slide_l", bob=0.4,
                 path=jeans_zoom(zt, zt + 0.5, 540, 1050, 1.15, 2.3, pocket_at=(470, 1000)), sfx="whoosh"))
    it.append(It(RING, w("hook", 4), t_end, 470, 1000, 1.05, z=3, sfx="pop"))
    it.append(It(ARROW, w("hook", 5), t_end, 790, 1000, 0.9, z=3, enter="slide_r",
                 path=lambda t: {"x": 790 + 18 * math.sin(t * 14)}))
    it.append(It(BURST, w("hook", 9), t_end, 860, 1560, 0.55, z=4, sfx="boing"))
    # S2/S3 guesses --------------------------------------------------------
    t_end = S("annoy")
    it.append(It(JN_SHRUG, S("coins"), t_end, 540, 1540, 0.78, enter="slide_d", exit="slide_d", z=2))
    it.append(It(COINS, S("coins") + 0.05, t_end, 300, 860, 1.05, exit="slide_l", sfx="pop"))
    it.append(It(T("COINS?", 120, "#FFE066"), w("coins", 5), t_end, 300, 560, 1.0, -0.06, exit="slide_l", sfx="ding"))
    it.append(It(PICK, w("picks", 3), t_end, 790, 880, 1.15, exit="slide_r", sfx="pop"))
    it.append(It(T("PICKS?", 120, "#FF9A5A"), w("picks", 5), t_end, 790, 560, 1.0, 0.06, exit="slide_r", sfx="pop"))
    # S4 annoy -------------------------------------------------------------
    t_end = S("nothing")
    it.append(It(JN_SQUINT, S("annoy"), t_end, 540, 1220, 1.25, z=2, sfx="pop"))
    it.append(It(T("TO ANNOY|YOU?!", 140, "#FF6A5A", "#3A0505"), w("annoy", 7), t_end, 540, 380, 1.0, 0.04, sfx="bonk"))
    # S5 nothing fits ------------------------------------------------------
    t_rage = w("nothing", 5) - 0.05
    t_end = S("1800s")
    px, py = A.JEANS_POCKET
    js = 2.8
    jx, jy = 540 - px * js - 60, 1060 - py * js
    it.append(It(JEANS, S("nothing"), t_rage, jx, jy, js, enter="slide_u", exit="none", bob=0.2))
    hit = w("nothing", 2)

    def phone_path(t):
        if t < hit:
            k = ease_in(prog(t, S("nothing") + 0.1, hit))
            return {"x": 480, "y": lerp(-300, 840, k), "rot": 0.05}
        k = prog(t, hit, hit + 0.75)
        return {"x": 480 + 700 * k, "y": 840 - 900 * k + 1500 * k * k, "rot": 0.05 + 7 * k}
    it.append(It(PHONE, S("nothing"), t_rage, 480, 800, 1.1, enter="none", exit="none", path=phone_path, sfx="whoosh"))
    it.append(It(T("NOTHING|FITS!", 130, "#FF4B3E", "#3A0505"), w("nothing", 1), t_rage, 540, 330, 1.0, -0.05,
                 exit="none", sfx="pop"))
    it.append(It(JN_ANGRY, t_rage, t_end, 540, 1220, 1.35, z=3, sfx="growl",
                 path=lambda t: {"x": 540 + 14 * noise1(t * 30, 3), "y": 1220 + 10 * noise1(t * 30, 4)}))
    it.append(It(T("NOTHING!", 190, "#FF4B3E", "#3A0505"), t_rage + 0.05, t_end, 540, 380, 1.0, 0.05, z=4,
                 path=lambda t: {"x": 540 + 12 * noise1(t * 35, 7), "rot": 0.05 + 0.03 * noise1(t * 20, 9)}, sfx="bonk"))
    # S6 1800s -------------------------------------------------------------
    t_end = S("cowboys")
    it.append(It(JN_POINT, S("1800s"), t_end, 330, 1450, 0.95, enter="slide_l", exit="slide_l"))
    it.append(It(clock_st, w("1800s", 3), t_end, 720, 950, 1.0, z=2, sfx="pop"))
    it.append(It(T("1800s", 250, "#F2C14E", "#4A2A05", -0.06), w("1800s", 10), t_end, 560, 400, 1.0, enter="drop",
                 z=4, sfx="thud"))
    # S7 cowboys & miners --------------------------------------------------
    t_end = S("watches")
    it.append(It(JN_HOLD, S("cowboys"), S("smash"), 330, 1420, 0.95, enter="slide_l", exit="slide_l", z=1))
    hx, hy = A.jn_head_offset(0.95)
    it.append(It(HAT, w("cowboys", 2), S("smash"), 330 + hx - 4, 1420 + hy - 62, 0.62, -0.08, enter="drop",
                 exit="slide_l", z=2, sfx="boing", ein=0.3))
    it.append(It(AXE, w("cowboys", 4), t_end, 800, 1250, 0.95, sfx="clank"))
    it.append(It(PHONE, w("cowboys", 7) - 0.1, t_end, 780, 640, 0.95, 0.1, sfx="pop"))
    it.append(It(XMARK, w("cowboys", 7) + 0.25, t_end, 780, 640, 1.2, z=3, sfx="bonk"))
    # S8 pocket watches ----------------------------------------------------
    t_end = S("smash")
    t0 = w("watches", 1)
    it.append(It(WATCH, t0, t_end, 720, 950, 1.05, enter="slide_r", exit="slide_r", sfx="whoosh",
                 path=lambda t: {"rot": 0.22 * math.sin((t - t0) * 6.0) * math.exp(-(t - t0) * 1.3)}))
    it.append(It(T("POCKET|WATCH!", 150, "#FFD23F"), w("watches", 3), t_end, 560, 400, 1.0, -0.04, sfx="ding"))
    # S9 smashed -----------------------------------------------------------
    t_end = S("tiny")
    t_in = w("smash", 3)
    it.append(It(JEANS, S("smash"), t_end, 540, 1180, 1.55, enter="slide_u", exit="slide_d", bob=0.3))
    big_pocket = (540 + 200 * 1.55, 1180 - 160 * 1.55)

    def watch_in(t):
        k = ease_io(prog(t, t_in - 0.25, t_in + 0.35))
        return {"x": lerp(300, big_pocket[0] - 30, k), "y": lerp(560, big_pocket[1] + 40, k),
                "s": lerp(0.55, 0.3, k), "a": 1 - prog(t, t_in + 0.25, t_in + 0.4)}
    it.append(It(WATCH_SMALL, S("smash") + 0.1, t_in + 0.4, 300, 560, 0.55, exit="none", path=watch_in, z=2,
                 sfx="whoosh"))
    t_crash = w("smash", 8)
    it.append(It(WATCH_CRACK, t_crash - 0.05, t_end, 540, 640, 0.95, -0.15, z=3, sfx="crash_wood",
                 path=lambda t: {"x": 540 + 16 * noise1(t * 30, 11) * (1 - prog(t, t_crash, t_crash + 0.6))}))
    it.append(It(T("CRUNCH!", 140, "#FF4B3E", "#3A0505", 0.08), t_crash + 0.1, t_end, 600, 300, 1.0, z=4, sfx="pop"))
    # S10 the tiny pocket --------------------------------------------------
    t_end = S("nobody")
    js = 2.2
    jx, jy = 540 - px * js + 70, 1150 - py * js
    it.append(It(JEANS_GLOW, S("tiny"), t_end, jx, jy, js, enter="slide_u", exit="slide_l", bob=0.2))
    pocket_scr = (jx + px * js, jy + py * js)
    it.append(It(RING, w("tiny", 4), w("tiny", 7), pocket_scr[0], pocket_scr[1], 1.0, z=3, sfx="pop"))
    t_drop0, t_land = w("tiny", 6), w("tiny", 9)
    clip_top = pocket_scr[1] - 80 * js / 2 + 6

    def into_pocket(t):
        k = ease_in(prog(t, t_drop0, t_land))
        return {"x": pocket_scr[0], "y": lerp(-250, clip_top + 10, k), "rot": 0.0}
    it.append(It(WATCH_SMALL, t_drop0, t_end, pocket_scr[0], 300, 0.42, enter="none", exit="slide_l",
                 path=into_pocket, clip_y=clip_top, z=2, sfx="slide_down"))
    it.append(It(CHECK, t_land, t_end, 820, 1500, 1.0, z=4, sfx="ding"))
    it.append(It(T("WATCH|POCKET!", 150, "#7CE07C", "#0B3A12"), t_land - 0.1, t_end, 540, 360, 1.0, -0.04, z=4,
                 sfx="tada"))
    # S11 nobody carries one -----------------------------------------------
    t_end = S("never")
    it.append(It(JN_SHRUG2, S("nobody"), t_end, 540, 1400, 1.05, enter="slide_d", exit="slide_d", z=1))
    it.append(It(WATCH_SMALL, w("nobody", 1), w("nobody", 5) + 0.35, 540, 700, 0.9, sfx="pop", sfx_out="poof"))
    it.append(It(XMARK, w("nobody", 4), w("nobody", 5) + 0.35, 540, 720, 1.15, z=3, sfx="bonk"))
    it.append(It(T("2026", 170, "#8FD0FF", "#082A4A", 0.05), w("nobody", 5), t_end, 540, 330, 1.0, sfx="pop"))
    # S12 the pocket never left --------------------------------------------
    t_end = S("solved")
    it.append(It(JEANS_GLOW, S("never"), t_end, 540, 1150, 1.4, exit="slide_d", sfx="pop"))
    it.append(It(T("STILL|HERE!", 160, "#FFD23F"), w("never", 3), t_end, 540, 360, 1.0, 0.05, sfx="sparkle"))
    # S13 mystery solved ---------------------------------------------------
    t_glass = w("solved", 1)
    t_end = S("phone")
    it.append(It(JN_COOL0, S("solved") - 0.05, t_glass + 0.18, 540, 1300, 1.2, exit="none", sfx="pop"))
    it.append(It(JN_COOL, t_glass + 0.18, t_end, 540, 1300, 1.2, enter="none", exit="none"))
    hx, hy = A.jn_head_offset(1.2)

    def glasses(t):
        k = ease_in(prog(t, t_glass - 0.25, t_glass + 0.18))
        return {"y": lerp(-100, 1300 + hy - 12, k)}
    it.append(It(SHADES, t_glass - 0.25, t_glass + 0.18, 540, 0, 0.74, enter="none", exit="none", path=glasses,
                 z=3, sfx="whoosh"))
    it.append(It(T("MYSTERY|SOLVED", 160, "#FFD23F"), S("solved") + 0.05, t_end, 540, 380, 1.0, -0.04, z=4,
                 sfx="tada"))
    # S14 ...but my phone --------------------------------------------------
    it.append(It(JN_SAD, S("phone"), END, 250, 1430, 0.95, enter="none", exit="none", z=3))
    js = 2.1
    jx, jy = 740 - px * js, 1120 - py * js
    it.append(It(JEANS, S("phone") - 0.02, END, jx, jy, js, enter="slide_r", exit="none", bob=0.0))
    ptop = jy + py * js - 80 * js / 2 + 6
    t_push = w("phone", 3)

    def squeeze_in(t):
        k = ease_in(prog(t, S("phone") + 0.1, t_push))
        y = lerp(-300, ptop - 95, k)
        if t > t_push:  # stuck: shoves and wiggles, never goes in
            q = t - t_push
            y += 22 * abs(math.sin(q * 11)) * math.exp(-q * 0.8)
            return {"x": jx + px * js + 6 * math.sin(q * 23), "y": y, "rot": 0.08 * math.sin(q * 17)}
        return {"x": jx + px * js, "y": y, "rot": 0.0}
    it.append(It(PHONE, S("phone") + 0.1, END, 740, 0, 0.62, enter="none", exit="none", path=squeeze_in,
                 clip_y=ptop + 12, z=2, sfx="whoosh"))
    it.append(It(T("...STILL|DOESN'T FIT", 115, "#B9C3CF", "#1E2630"), w("phone", 1), END, 540, 380, 1.0, 0.03,
                 sfx="pop"))
    it.sort(key=lambda i: i.z)
    return it


ITEMS = build_items()
CUTS = sorted({S(l) for l in LN} | {w("nothing", 5) - 0.05})
EXTRA_SFX = [("rewind", w("1800s", 6)), ("wah", E("phone") - 0.1), ("bonk", w("phone", 3)), ("bonk", w("phone", 5)), ("scratch", S("1800s") - 0.05),
             ("bonk", w("nothing", 2)), ("boing", w("nothing", 2) + 0.05), ("click", w("watches", 3))]
SHAKES = [(w("nothing", 5) - 0.05, 0.55, 22), (w("smash", 8) - 0.05, 0.45, 26), (w("1800s", 10) + 0.18, 0.25, 12)]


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
