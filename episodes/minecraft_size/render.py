"""Shot list + frame renderer for the Minecraft-size short (1080x1920, 30 fps).

Every beat is keyed to a narration word (build/minecraft_size/timing.json), so re-recording
the voice re-times the whole picture. Items enter/exit with pop, slide or drop moves and
carry their own sound effect, which mix.py reads from build/minecraft_size/sfx.json.

usage: python -m episodes.minecraft_size.render still 3.2 [5.0 ...]   # PNG stills
       python -m episodes.minecraft_size.render video                 # silent render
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
from episodes.jeans_pocket import art as A

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUILD = os.path.join(ROOT, "build", "minecraft_size")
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
            cache[m] = M.mc_sticker(pose, lk, costume) if costume.startswith("mc") else F.jn_sticker(pose, lk, costume)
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
# Reference grammar: 1-2 big elements per beat, host on screen ~35%, short titles, real images ~30%.
# Titles lean on numbers so the dubbed versions stay readable.
def T(txt, size=150, color="#FF0000", ink="#111111", tilt=0.0):
    return A.text_sticker(txt, size, color, ink, tilt)


IMG = os.path.join(ROOT, "assets", "img", "minecraft")  # Mojang renders/screenshots (usage guidelines) + NASA


def P(key, name, width, box=None, border=16):
    return F.photo_color(key, os.path.join(IMG, name), width, box=box, border=border)


BLOCK = P("mc_block", "grass_block.png", 600)
BLOCK_S = P("mc_block_s", "grass_block.png", 300)
EARTH = P("mc_earth", "earth.png", 720)
EARTH_S = P("mc_earth_s", "earth.png", 230, border=10)
POTATO = P("mc_potato", "potato.png", 380)
SEEDS = P("mc_seeds", "wheat_seeds.png", 520)
CHICKEN = P("mc_chicken", "cooked_chicken.png", 420)
CREEPER = P("mc_creeper", "creeper.png", 300)
PH_PLAINS = P("mc_plains", "plains.jpg", 960)
PH_SQUARE = P("mc_square", "sunflower_plains.jpg", 860, box=(350, 0, 1250, 900))
PH_SUN = P("mc_sun", "sunflower_plains.jpg", 900)
PH_BORDER = P("mc_border", "world_border.jpg", 980)
PH_FAR = P("mc_far", "far_lands.jpg", 760)
PH_SQUARE2 = P("mc_square2", "plains.jpg", 900, box=(350, 0, 1250, 900))

KEY_W = A.sticker("key_w", 420, 440, M.draw_keycap)
RULER = A.sticker("ruler", 140, 560, M.draw_ruler)
PIN = A.sticker("pin", 160, 260, M.draw_you_are_here)
WORLDS = A.sticker("worlds", 900, 900, M.draw_world_grid)
CAL_DEC = A.sticker("cal_dec26", 340, 400, lambda c: G.draw_cal_year(c, "DEC", "2026", "#2F7BEA"))
CAL_MAY = A.sticker("cal_may27", 340, 400, lambda c: G.draw_cal_year(c, "MAY", "2027", "#22A35A"))

L = A.Look
JS = 1.4      # Minecraft Just Needy sticker scale (sticker 760x680 incl. helmet + pickaxe)
JY = 1530
JN_SMUG = JN("shrug", L(Expr(look=(0.3, -0.2), mouth="smile"), tilt=0.1), "mc")
JN_POINT = JN("hold", L(Expr(look=(0.4, -0.5), mouth="smile")), "mc_pick")
JN_WALK = JN("hold", L(Expr(look=(0.6, 0), mouth="smile")), "mc_pick")
JN_RAGE = JN("angry", L(Expr(look=(0, -0.2), mouth="o"), angry=True, eyes="shock"), "mc")
JN_SHOCK = JN("shrug", L(Expr(look=(0, -0.4), mouth="o"), eyes="shock", sweat=True), "mc")
JN_ARMOR = JN("hold", L(Expr(look=(-0.3, -0.3), mouth="flat"), eyes="squint", tilt=-0.06), "mc_armor")


TOP_SAFE = 200  # the camera push (x1.09), zoom punches (x1.1) and the pop overshoot must not lift a title out


def safe_y(st, sc, y):
    return max(y, TOP_SAFE + st[2] * sc * 1.12)


def title(it, t0, t1, txt, y=300, size=240, tilt=0.0, sfx="", **kw):
    st = T(txt, size, kw.get("color", "#FF0000"), kw.get("ink", "#111111"), tilt)
    sc = min(1.0, 980 / (2 * st[1]))
    it.append(It(st, t0 - 0.03, t1, 540, safe_y(st, sc, y), sc, enter=kw.get("enter", "pop"),
                 exit=kw.get("exit", "pop"), z=6, sfx=sfx, path=kw.get("path")))


# ------------------------------------------------------------------ background segments
TEAR = 0.38
HOOK_TOP, HOOK_BOT = (0.36, 0.68, 1.0), (0.42, 0.78, 0.36)   # sky -> grass
T_OPEN = S("ugly") - 0.12
T_R0, T_R1 = S("rant") - 0.06, S("seeds") - 0.1
T_G0, T_G1 = S("seeds") - 0.06, S("end") - 0.1
T_CTA = S("cta") - 0.1
T_LOOP = w("cta", 18) - 0.25   # last "and": tear back to the hook background (refs end on their hook look)
COLOR_SEGS = [(-1.0, T_OPEN, HOOK_TOP, HOOK_BOT),
              (T_R0, T_R1, (1.0, 0.55, 0.2), (0.88, 0.2, 0.14)),
              (T_G0, T_G1, (0.18, 0.78, 0.42), (0.1, 0.5, 0.36)),
              (T_LOOP, DUR + 5, HOOK_TOP, HOOK_BOT)]
EARTH_XY = [(165, 1330), (385, 1330), (605, 1330), (825, 1330), (275, 1560), (495, 1560), (715, 1560)]
T_BOOM = w("rant", 4) + 0.28   # the creeper goes off right after "W!"


ARROW = A.sticker("arrow", 300, 200, A.draw_arrow)
LIKE = [A.sticker(f"like{k}", 560, 280, lambda c, k=k: M.draw_like_button(c, crack=k)) for k in range(4)]
LIKED = A.sticker("liked", 560, 280, lambda c: M.draw_like_button(c, liked=True))
XMARK = A.sticker("xmark", 280, 280, A.draw_x)
JN_TIRED = JN("shrug", L(Expr(look=(0, 0.3), mouth="flat"), eyes="squint", sweat=True, tilt=-0.1), "mc")
JN_MINER = JN("hold", L(Expr(look=(0.2, -0.7), mouth="flat"), eyes="squint", tilt=0.08), "mc_pick")
JN_PROUD = JN("hold", L(Expr(look=(0.2, -0.6), mouth="smile"), eyes="squint"), "mc_pick")
JN_HOOK = JN("hold", L(Expr(look=(0.6, -0.6), mouth="smile")), "mc_pick")
JN_HOOK2 = JN("hold", L(Expr(look=(0.6, -0.5), mouth="o"), eyes="shock", sweat=True), "mc_pick")
JN_EYEROLL = JN("shrug", L(Expr(look=(0.2, -0.9), mouth="flat"), eyes="squint", tilt=0.1), "mc")
JN_TALL = JN("shrug", L(Expr(look=(-0.6, 0.1), mouth="smile")), "mc")


def words(it, seq, t_end, y=250, size=300, enter="pop"):
    """Reference hook grammar: every spoken word lands as a big title that REPLACES the previous one."""
    for k, (t0, txt) in enumerate(seq):
        t1 = seq[k + 1][0] if k + 1 < len(seq) else t_end
        title(it, t0, t1 + 0.03, txt, y=y, size=size, tilt=(-0.04, 0.03, -0.02, 0.04)[k % 4], enter=enter,
              exit="none" if k + 1 < len(seq) else "pop")


def counter(it, t0, t1, final, fmt, y=300, size=260, dur=0.55, color="#FF0000"):
    """Big number that rolls up from 0 to `final` (refs: numbers are the hero of the frame)."""
    big = T(fmt(final), size, color)
    sc = min(1.0, 980 / (2 * big[1]))
    it.append(It(lambda t: T(fmt(final * ease_out(prog(t, t0, t0 + dur))), size, color), t0 - 0.03, t1,
                 540, safe_y(big, sc, y), sc, enter="pop", exit="pop", z=6))


def build_items():
    it = []
    # 1 HOOK (0-3.7 s): every word lands as a big title; the block slams in on frame 0, JN pops in, seven Earths
    #   pop in fast (rising notes), the block PUNCHES bigger on "bigger", the Earths shrink on "Earth".
    t_end = T_OPEN + 0.05
    h = lambda i: w("hook", i)
    words(it, [(-0.3, "EVERY"), (h(2), "MINECRAFT"), (h(3), "WORLD"), (h(5), "7x"), (h(7), "BIGGER"),
               (h(8), "THAN"), (h(11), "EARTH")], t_end, y=250, size=330)
    t_big = h(7)
    it.append(It(BLOCK, -0.15, t_end, 320, 820, 0.85, -0.05, enter="drop", exit="slide_l", z=5, ein=0.22,
                 path=lambda t: {"s": 0.85 + 0.27 * back_out(prog(t, t_big, t_big + 0.22), 2.6),
                                 "x": 320 - 10 * ease_out(prog(t, t_big, t_big + 0.22))}))
    it.append(It(JN_HOOK, h(2) - 0.03, t_big, 420, 1490, 1.12, enter="slide_d", exit="none", z=6, sfx="pop"))
    it.append(It(JN_HOOK2, t_big, t_end, 420, 1490, 1.12, enter="none", exit="slide_d", z=6))
    exy = [(745, 540), (925, 555), (745, 735), (925, 750), (745, 930), (925, 945), (835, 1125)]
    t_e = h(11)
    for k, (x, y) in enumerate(exy):
        tk = h(5) + 0.095 * k
        it.append(It(EARTH_S, tk, t_end, x, y, 0.82, (k % 3 - 1) * 0.12, enter="pop", exit="slide_r", z=4,
                      sfx=f"pop{k + 1}", path=lambda t: {"s": 0.82 * (1 - 0.4 * ease_io(prog(t, t_e, t_e + 0.3)))}))
    # 2 "yes I know, blocky kids' game, potato graphics" -> 1 block = 1 m (next to JN) -> 30,000,000 border
    u = lambda i: w("ugly", i)
    it.append(It(JN_EYEROLL, S("ugly"), u(6), 540, 1150, 1.75, enter="pop", exit="pop", z=4))
    words(it, [(u(1), "YES,|I KNOW")], u(6), y=330, size=260)
    it.append(It(PH_PLAINS, u(6) - 0.03, u(11), 540, 960, 1.05, 0.03, enter="slide_r", exit="pop", z=3,
                 sfx="whoosh"))
    words(it, [(u(6), "BLOCKY"), (u(7), "KIDS'|GAME")], u(11), y=330, size=300)
    it.append(It(POTATO, u(11) - 0.03, u(13), 540, 1080, 1.75, 0.25, enter="pop", exit="pop", z=5, sfx="boing",
                 path=lambda t: {"rot": 0.25 + 0.15 * math.sin(t * 9)}))
    words(it, [(u(11), "POTATO|GRAPHICS")], u(13), y=330, size=300)
    it.append(It(BLOCK, u(15) - 0.05, u(19), 265, 1120, 0.82, -0.03, enter="drop", exit="slide_l", z=3,
                 sfx="place"))
    it.append(It(JN_TALL, u(15), u(19), 830, 1150, 1.15, enter="slide_r", exit="slide_r", z=4))
    it.append(It(RULER, u(17) - 0.05, u(19), 580, 1120, 1.1, 0.0, enter="pop", exit="pop", z=5))
    words(it, [(u(14), "1 BLOCK"), (u(17), "= 1 METER")], u(19), y=330, size=300)
    t_end = S("math") + 0.05
    it.append(It(PH_BORDER, u(21) - 0.05, t_end, 540, 1000, 1.08, -0.03, enter="slide_r", exit="slide_l", z=3,
                 sfx="whoosh"))
    words(it, [(u(21), "WORLD|BORDER")], u(24), y=330, size=280)
    counter(it, u(24), t_end, 30_000_000, lambda v: f"{int(v / 10000) * 10000:,}", y=330, size=280)
    it.append(It(PIN, u(29) - 0.03, t_end, 540, 930, 0.45, enter="drop", exit="pop", z=5))
    for k, (dx, dy, r) in enumerate([(-330, 0, 0.0), (330, 0, math.pi), (0, -280, math.pi / 2),
                                     (0, 280, -math.pi / 2)]):
        it.append(It(ARROW, u(31) + 0.08 * k, t_end, 540 + dx, 1000 + dy, 0.8, r, enter="pop", exit="pop", z=5,
                     bob=0, sfx="pop" if k == 0 else None))
    # 3 60M x 60M blocks = 3.6 billion km^2 vs Earth's 510 million (Earth shrinks on "only")
    m = lambda i: w("math", i)
    t_c = m(14)
    it.append(It(PH_SQUARE, S("math"), t_c, 540, 1050, 1.0, 0.04, enter="pop", exit="slide_l", z=3,
                 path=lambda t: {"s": 1.0 + 0.18 * ease_io(prog(t, m(8), m(8) + 0.5))}))
    words(it, [(m(2), "60M"), (m(4), "x 60M")], m(8), y=330, size=380)
    counter(it, m(8), t_c, 3.6, lambda v: f"{v:.1f}|BILLION KM²", y=360, size=270, dur=0.6)
    t_end = S("walk") + 0.05
    t_sh = m(21)
    it.append(It(EARTH, t_c - 0.05, t_end, 540, 1060, 1.0, 0.0, enter="slide_r", exit="slide_l", z=3,
                 sfx="whoosh", path=lambda t: {"s": 1.0 - 0.45 * ease_io(prog(t, t_sh, t_sh + 0.6))}))
    it.append(It(PH_SQUARE, t_sh, t_end, 540, 1060, 1.35, 0.02, enter="fade", exit="slide_l", z=2))
    words(it, [(m(15), "EARTH")], m(21), y=330, size=380)
    words(it, [(m(21), "ONLY|510 MILLION")], t_end, y=360, size=270)
    # 4 walk edge to edge: over five months, 160 dinners -------------------------------------------------------
    t_end = S("rant") + 0.05
    it.append(It(PH_SUN, S("walk"), w("walk", 15), 540, 640, 1.0, 0.03, enter="slide_r", exit="slide_l", z=3))
    it.append(It(JN_WALK, S("walk"), t_end, 540, JY - 60, JS * 1.08, enter="slide_l", exit="none", z=4, bob=0,
                 path=lambda t: {"x": 470 + 26 * (t - S("walk")), "y": JY - 60 - 26 * abs(math.sin(t * 8.5)),
                                 "rot": 0.05 * math.sin(t * 8.5)}))
    it.append(It(CAL_DEC, w("walk", 15) - 0.05, w("walk", 16), 540, 640, 1.6, -0.05, enter="drop", exit="slide_u",
                 z=3, sfx="thud"))
    it.append(It(CAL_MAY, w("walk", 16), w("walk", 17) + 0.1, 540, 640, 1.6, 0.05, enter="slide_d",
                 exit="slide_l", z=3))
    words(it, [(w("walk", 4), "EDGE TO|EDGE"), (w("walk", 9), "NO|STOPPING")], w("walk", 15), y=300, size=280)
    title(it, w("walk", 15), w("walk", 17) + 0.1, "5 MONTHS", y=230, size=300, tilt=-0.03)
    it.append(It(CHICKEN, w("walk", 21), t_end, 540, 660, 1.1, 0.12, enter="pop", exit="pop", z=3, sfx="ding"))
    words(it, [(w("walk", 19), "MOM:|DINNER!")], w("walk", 26), y=250, size=230)
    counter(it, w("walk", 26), t_end, 160, lambda v: f"x{int(v)}", y=250, size=360, dur=0.5)
    # 5 rant: FIVE MONTHS! OF HOLDING W! -> the creeper goes off ----------------------------------------------
    t_end = T_R1 + 0.05
    title(it, S("rant"), w("rant", 2), "5 MONTHS!", y=260, size=340, tilt=-0.05)
    it.append(It(KEY_W, S("rant"), t_end, 540, 780, 1.9, -0.06, enter="drop", exit="pop", z=3,
                 path=lambda t: {"s": 1.9 * (1 - 0.07 * (t > w("rant", 3)) * abs(math.sin(t * 22)))}))
    title(it, w("rant", 2), t_end, "HOLDING W", y=260, size=300, tilt=0.04)
    it.append(It(JN_RAGE, S("rant") - 0.02, t_end, 540, JY, JS * 1.1, enter="slide_d", exit="slide_d", z=4, bob=0,
                 path=lambda t: {"x": 540 + 12 * math.sin(t * 60), "y": JY - 24 * abs(math.sin(t * 9))}))
    it.append(It(CREEPER, w("rant", 1) - 0.05, T_BOOM, 900, 1220, 1.0, 0.05, enter="slide_r", exit="pop", z=5,
                 sfx="fuse", path=lambda t: {"s": 1.0 + 0.12 * max(0, t - w("rant", 3)) * abs(math.sin(t * 30))}))
    # 6 one world, every seed is different, 18 quintillion seeds (green) -------------------------------------
    t_s = w("seeds", 7)
    it.append(It(BLOCK, S("seeds") + 0.05, t_s, 540, 1000, 1.15, 0.04, enter="pop", exit="pop", z=3))
    words(it, [(S("seeds") + 0.05, "1 WORLD")], t_s, y=330, size=360)
    t_d = w("seeds", 10)
    it.append(It(SEEDS, t_s - 0.03, t_d, 540, 1000, 1.25, -0.06, enter="pop", exit="pop", z=3, sfx="pop"))
    words(it, [(t_s, "1 SEED")], t_d, y=330, size=360)
    t_q = w("seeds", 16)
    for k, (st, x, y, r) in enumerate([(PH_PLAINS, 540, 560, -0.07), (PH_FAR, 560, 940, 0.06),
                                       (PH_SUN, 520, 1330, -0.04)]):
        tk = w("seeds", 10 + k)
        it.append(It(st, tk - 0.03, t_q, x, y, 0.82, r, enter="pop", exit="slide_l", z=3 + k, sfx="place"))
    t_end = T_G1 + 0.05
    title(it, t_q, t_end, "18,446,744,073,709,551,616", y=820, size=130, tilt=-0.02, sfx="xp")
    words(it, [(w("seeds", 17), "18|QUINTILLION")], t_end, y=330, size=260)
    it.append(It(JN_SHOCK, t_q, t_end, 540, JY + 40, JS, enter="slide_d", exit="slide_d", z=4))
    # 7 you've seen one tiny corner of one out of 18 quintillion -> loop ---------------------------------------
    t_end = T_CTA
    it.append(It(JN_ARMOR, S("end"), w("end", 15), 540, JY, JS, enter="slide_d", exit="slide_d", z=4))
    t_w = w("end", 15)
    it.append(It(PH_SQUARE2, S("end"), t_w, 540, 880, 0.92, -0.03, enter="pop", exit="pop", z=3))
    words(it, [(w("end", 1), "NOPE.")], w("end", 9), y=230, size=340)
    it.append(It(PIN, w("end", 9) - 0.03, t_w, 330, 640, 0.55, enter="drop", exit="pop", z=5, sfx="pop"))
    words(it, [(w("end", 9), "YOU ARE|HERE")], t_w, y=260, size=260)
    it.append(It(WORLDS, t_w - 0.03, t_end, 540, 1060, 1.0, 0.03, enter="pop", exit="pop", z=3, sfx="sparkle"))
    words(it, [(t_w, "18|QUINTILLION")], t_end, y=330, size=260)
    # 8 CTA (ref LONGEST WORD: joking subscribe ask about the effort): JN mines the LIKE button like a block,
    #   it cracks in 3 hits and turns into LIKED; "not five months of holding W" -> the W key gets an X; "and" loops.
    c_ = lambda i: w("cta", i)
    it.append(It(JN_TIRED, S("cta") - 0.03, c_(6), 540, 1250, 1.7, enter="pop", exit="pop", z=4))
    words(it, [(S("cta"), "THIS TOOK|FOREVER")], c_(6), y=330, size=280)
    hits = [c_(9), c_(10) + 0.06, c_(11)]
    t_liked = c_(11) + 0.2
    t_end = T_LOOP + 0.05

    def like_st(t):
        if t >= t_liked:
            return LIKED
        return LIKE[sum(1 for h_ in hits if t >= h_)]
    it.append(It(like_st, c_(6) - 0.03, t_end, 540, 900, 1.35, -0.03, enter="drop", exit="pop", z=5,
                 path=lambda t: {"s": 1.35 * (1 + 0.1 * back_out(prog(t, t_liked, t_liked + 0.25), 3) *
                                              (1 - prog(t, t_liked + 0.25, t_liked + 0.5)))}))
    words(it, [(c_(6), "HIT LIKE"), (c_(10), "1 CLICK")], c_(12), y=330, size=320)

    def swing(t):  # pickaxe swing on every hit
        r = 0.0
        for h_ in hits:
            u_ = (t - h_ + 0.12) / 0.24
            if 0 <= u_ <= 1:
                r = 0.32 * math.sin(u_ * math.pi)
        return {"rot": -r, "y": 1500 - 40 * (r / 0.32)}
    it.append(It(JN_MINER, c_(6), t_liked, 540, 1500, 1.3, enter="slide_d", exit="none", z=6, bob=0, path=swing))
    it.append(It(JN_PROUD, t_liked, t_end, 540, 1500, 1.3, enter="none", exit="slide_d", z=6, bob=0))
    words(it, [(c_(12), "NOT|5 MONTHS")], t_end, y=330, size=280)
    it.append(It(KEY_W, c_(13) - 0.03, t_end, 845, 1290, 0.7, 0.08, enter="pop", exit="pop", z=7))
    it.append(It(XMARK, c_(16), t_end, 880, 1320, 0.62, 0.0, enter="pop", exit="pop", z=8))
    it.sort(key=lambda i: i.z)
    return it


ITEMS = build_items()
CUTS = sorted({S(l) for l in LN} | {w("hook", 5), w("ugly", 6), w("ugly", 21), w("ugly", 13), w("ugly", 19), w("math", 14), w("walk", 15), w("walk", 21),
                                    w("seeds", 7), w("seeds", 16), w("end", 15), w("cta", 6), w("cta", 12)})
EXTRA_SFX = [("whoosh", 0.0), ("thud", 0.03), ("rip", T_OPEN), ("rip", T_R0), ("rip", T_G0), ("boom", w("hook", 7)),
             ("slide_down", w("hook", 11)), ("ding", w("ugly", 24) + 0.55), ("ding", w("math", 8) + 0.55),
             ("boom", T_BOOM), ("slide_down", w("math", 21))] + [("key", w("rant", 3) + k * 0.11) for k in range(5)]
HITS = [w("cta", 9), w("cta", 10) + 0.06, w("cta", 11)]
T_LIKED = w("cta", 11) + 0.2
EXTRA_SFX += [("thud", w("cta", 6) + 0.15)] + [("place", h_) for h_ in HITS] + [
    ("xp", T_LIKED), ("sparkle", T_LIKED + 0.05), ("thud", w("cta", 16) + 0.05), ("rip", T_LOOP)]
PUNCHES = [(T_LIKED, 0.07), (0.03, 0.06), (w("hook", 5), 0.05), (w("hook", 7), 0.1), (w("ugly", 11), 0.05), (T_BOOM, 0.08)]
SHAKES = [(0.03, 0.25, 22), (w("hook", 7), 0.35, 26), (S("rant"), 0.35, 18), (T_BOOM, 0.7, 34), (w("seeds", 16), 0.3, 14)] + [(h_, 0.18, 12) for h_ in HITS]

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
