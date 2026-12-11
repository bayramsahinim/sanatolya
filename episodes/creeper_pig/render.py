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
T_Y0, T_Y1 = w("know", 10) - 0.08, S("tall") - 0.1        # "back in 2009": retro teal sheet
T_S0, T_S1 = w("stare", 12) - 0.08, S("boom") - 0.1      # "walked around staring at you": creepy purple sheet
COLOR_SEGS = [(-1.0, T_OPEN, HOOK_TOP, HOOK_BOT),
              (T_Y0, T_Y1, (0.16, 0.62, 0.66), (0.05, 0.3, 0.4)),
              (T_S0, T_S1, (0.42, 0.22, 0.62), (0.14, 0.05, 0.26)),
              (T_R0, T_R1, (1.0, 0.55, 0.2), (0.88, 0.2, 0.14)),
              (T_LOOP, DUR + 5, HOOK_TOP, HOOK_BOT)]

T_FRAUD = w("hook", 4)
T_TIP = w("hook", 10)                    # "broken": the creeper tips over on its side...
T_PIG = w("hook", 11)                    # "pig": ...and it IS a pig
T_EXPL = w("boom", 10)                   # "exploded"
T_BLOWN = w("rant", 4)                   # "Blown up"
T_LIKED = w("end", 24)                   # "house": LIKE -> LIKED, the creeper goes poof

# v2 props: one NEW picture on (almost) every phrase, and things arrive one by one (pile-ups), like the
# rant beat (house -> diamond, diamond, diamond -> boom -> pig) that worked
STEVE = P("cr_steve", os.path.join(CRI, "steve.png"), 280)
TNT = P("cr_tnt", os.path.join(CRI, "tnt.png"), 240, border=12)
GUNPOWDER = P("cr_gunpowder", os.path.join(CRI, "gunpowder.png"), 170, border=10)
GRASS = P("cr_grass", os.path.join(CRI, "grass.png"), 260, border=12)
CONTROLLER = P("cr_controller", os.path.join(ROOT, "assets", "img", "cut", "controller.png"), 420)
EYES = {}


def eyes(lx, ly):
    k = (round(lx, 1), round(ly, 1))
    if k not in EYES:
        EYES[k] = A.sticker(("eyes",) + k, 740, 460, lambda c: C.draw_eyes(c, *k))
    return EYES[k]


CODE_OK = ["pig.height = 0.9", "pig.width = 1.6", "pig.legs = 4"]
CODE_BAD = ["pig.height = 1.6", "pig.width = 0.9", "pig.legs = 4"]


def code(rows, shown=3, hl=-1):
    return A.sticker(("code", tuple(rows), shown, hl), 900, 120 + 96 * 3, lambda c: C.draw_code(c, rows, hl, shown))


CHIP = A.sticker("chip_ai", 480, 480, C.draw_chip)
HEART = A.sticker("heart", 340, 300, C.draw_heart)
BUBBLE = A.sticker("bubble_expl", 700, 400, C.draw_bubble)
FRIEND = A.sticker("friend", 320, 480, C.draw_friend)
SPEED = A.sticker("speed", 380, 360, C.draw_speed)
SWEAT = A.sticker("sweat", 140, 170, C.draw_sweat)
TROPHY = A.sticker("trophy", 440, 420, C.draw_trophy)
ARROW = A.sticker("arrow", 300, 200, A.draw_arrow)
QMARK = A.sticker("qmark", 320, 320, F.draw_question)
ERROR = T("ERROR!", 130, "#FFFFFF", "#E21B1B", -0.12)
ZZZ = T("Zzz", 150, "#7FD3FF", "#111111", 0.15)
JN_POINT_L = JN("shrug", L(Expr(look=(-0.8, -0.2), mouth="grin"), eyes="squint", tilt=-0.12), "creeper")
JN_LAUGH = JN("shrug", L(Expr(look=(0.0, -0.2), mouth="grin"), eyes="squint", tilt=0.12), "creeper")


def flip_out(t0, d=0.16):
    return lambda t: {"sx": max(0.0, 1 - prog(t, t0, t0 + d))}


def flip_in(t0, d=0.16):
    return lambda t: {"sx": prog(t, t0, t0 + d)}


def pile(it, st, t0, spots, t1, dt=0.09, s=1.0, sfx="pop", exit="pop", z=5, step=1):
    """Pop copies in ONE BY ONE at `spots` [(x, y, rot)], with rising pop notes."""
    for k, (x, y, r) in enumerate(spots):
        it.append(It(st, t0 + dt * k, t1, x, y, s, r, enter="pop", exit=exit, z=z,
                     side=(-1, 1)[k % 2], sfx=f"pop{min(7, 1 + k * step)}" if sfx == "pop" else None))


def build_items():
    it = []
    h = lambda i: w("hook", i)
    # 1 HOOK -- every word is a big title, and the scene BUILDS: creeper drops, scary burst behind it, TNT,
    #    gunpowder; FRAUD stamp slams; JN laughs at it; the creeper glitches, tips over and turns into a pig.
    t_end = T_OPEN + 0.14
    words(it, [(-0.3, "THE"), (h(1), "CREEPER"), (h(2), "IS A"), (h(4), "FRAUD"), (h(5), "BECAUSE"),
               (h(7), "LITERALLY"), (h(8), "JUST A"), (T_TIP, "BROKEN"), (T_PIG, "PIG")], t_end, y=280, size=300)
    glitch = lambda t: (t >= h(7)) * (14 * math.sin(t * 70) + 10 * math.sin(t * 113))
    it.append(It(CREEPER, -0.15, T_PIG, 540, 1060, 1.6, -0.04, enter="drop", exit="none", z=4, ein=0.22,
                 path=lambda t: {"x": 540 + glitch(t) - 120 * ease_in(prog(t, T_TIP, T_TIP + 0.22)),
                                 "y": 1060 + 260 * ease_in(prog(t, T_TIP, T_TIP + 0.22)),
                                 "rot": -0.04 - (math.pi / 2 - 0.04) * ease_in(prog(t, T_TIP, T_TIP + 0.22))}))
    it.append(It(BURST, h(1) - 0.03, h(5), 540, 1000, 2.7, 0.0, enter="pop", exit="pop", z=2, sfx="whoosh"))
    it.append(It(TNT, 0.42, T_TIP, 210, 1500, 1.15, -0.25, enter="pop", exit="fall", z=5, sfx="pop2", side=-1))
    it.append(It(GUNPOWDER, h(2) - 0.03, T_TIP, 880, 1530, 1.2, 0.3, enter="pop", exit="fall", z=5, sfx="pop4"))
    it.append(It(STAMP, T_FRAUD - 0.02, h(8), 560, 1060, 1.4, -0.22, enter="none", exit="slide_r", z=6,
                 path=lambda t: {"s": 1.4 + 2.2 * (1 - ease_in(prog(t, T_FRAUD - 0.02, T_FRAUD + 0.1))),
                                 "a": prog(t, T_FRAUD - 0.02, T_FRAUD + 0.04)}))
    it.append(It(JN_SMUG, h(5) - 0.03, t_end, 820, 1640, 1.2, enter="slide_d", exit="slide_d", z=7, sfx="pop"))
    it.append(It(QMARK, h(7) - 0.03, T_TIP, 930, 1330, 0.6, 0.2, enter="pop", exit="pop", z=8, sfx="pop6"))
    it.append(It(ERROR, T_TIP + 0.05, T_PIG + 0.3, 350, 1520, 1.0, -0.12, enter="pop", exit="pop", z=8,
                 sfx="beep2"))
    it.append(It(PIG, T_PIG - 0.02, t_end, 520, 1180, 1.4, 0.04, enter="pop", exit="none", z=4, sfx="boing"))
    # 2 "yeah, I know, scariest thing in Minecraft" -> 2009 -> Notch types the pig -> height/width swap -----------
    k_ = lambda i: w("know", i)
    it.append(It(JN_EYEROLL, T_OPEN + 0.1, k_(6), 540, 1180, 1.75, enter="pop", exit="pop", z=4))
    words(it, [(k_(1), "YEAH,|I KNOW")], k_(6), y=330, size=260)
    it.append(It(CREEPER, k_(6) - 0.03, k_(10), 330, 960, 1.35, 0.05, enter="slide_u", exit="pop", z=3,
                 sfx="fuse", path=lambda t: {"s": 1.35 * (1 + 0.08 * prog(t, k_(7), k_(10)) * abs(math.sin(t * 26)))}))
    it.append(It(JN_SCARED, k_(7) - 0.03, k_(10), 800, 1420, 1.15, enter="slide_r", exit="slide_r", z=4))
    it.append(It(SWEAT, k_(8), k_(10), 930, 1080, 1.0, 0.2, enter="pop", exit="pop", z=6, sfx="pop5"))
    it.append(It(GRASS, k_(9) - 0.03, k_(10), 330, 1560, 1.1, 0.0, enter="drop", exit="pop", z=2, sfx="place"))
    words(it, [(k_(6), "SCARIEST"), (k_(9), "IN|MINECRAFT")], k_(10), y=330, size=320)
    it.append(It(CAL09, k_(11) - 0.03, k_(14), 540, 1050, 1.9, -0.05, enter="drop", exit="pop", z=3, sfx="thud"))
    words(it, [(k_(10), "BACK IN..."), (k_(13), "2009")], k_(14), y=330, size=360)
    it.append(It(PC, k_(14) - 0.03, k_(16) + 0.15, 540, 1100, 1.6, 0.04, enter="slide_l", exit="pop", z=3))
    # code window: the three lines type in one by one, then height <-> width swap
    t_sw = k_(22)

    def code_st(t):
        n = 1 + (t >= k_(17)) + (t >= k_(18))
        if t < t_sw:
            return code(CODE_OK, n)
        hl = 0 if t < k_(27) else 1
        return code(CODE_BAD, 3, hl if int(t * 8) % 2 == 0 or t > k_(27) + 0.4 else -1)
    it.append(It(code_st, k_(16) - 0.03, S("tall") + 0.02, 540, 960, 1.15, -0.03, enter="pop", exit="slide_l", z=4,
                 sfx="key", path=lambda t: {"x": 540 + 10 * math.sin(t * 60) * (t_sw <= t < t_sw + 0.3)}))
    words(it, [(k_(14), "NOTCH"), (k_(16), "CODING|A PIG"), (k_(21), "OOPS"), (k_(25), "HEIGHT"),
               (k_(27), "WIDTH")], S("tall") + 0.05, y=330, size=320)
    it.append(It(PIG, k_(18) - 0.03, S("tall"), 760, 1500, 0.62, -0.06, enter="pop", exit="none", z=5, sfx="pop3"))
    it.append(It(SWAP, t_sw - 0.03, t_sw + 0.7, 260, 1480, 0.85, 0.0, enter="pop", exit="pop", z=6, sfx="whoosh",
                 path=lambda t: {"rot": -5.0 * ease_out(prog(t, t_sw, t_sw + 0.7))}))
    it.append(It(BURST, k_(21) - 0.03, t_sw, 260, 1480, 0.9, 0.2, enter="pop", exit="pop", z=8, sfx="beep2"))
    # 3 cute pig lying down (hearts, Zzz) -> it stands UP -> the real 2009 failed model: tall, skinny, 4 tiny legs ---
    a_ = lambda i: w("tall", i)
    t_up = a_(9)
    t_fail = a_(12)
    PX, PY = 540, 1120
    it.append(It(PIG, S("tall"), t_fail, PX, PY, 1.3, 0.0, enter="none", exit="pop", z=4,
                 path=lambda t: {"x": lerp(760, PX, ease_io(prog(t, S("tall"), S("tall") + 0.3))),
                                 "y": lerp(1500, PY, ease_io(prog(t, S("tall"), S("tall") + 0.3))) - 80 * ease_out(prog(t, t_up, t_up + 0.35)),
                                 "s": lerp(0.62, 1.3, ease_io(prog(t, S("tall"), S("tall") + 0.3))),
                                 "rot": math.pi / 2 * back_out(prog(t, t_up, t_up + 0.35), 1.6)}))
    pile(it, HEART, a_(4) - 0.03, [(250, 760, -0.3), (830, 720, 0.25), (880, 1480, 0.15)], a_(7), dt=0.12, s=0.75)
    it.append(It(ZZZ, a_(7) - 0.03, t_up, 800, 800, 1.0, 0.15, enter="pop", exit="pop", z=6, sfx="pop6",
                 path=lambda t: {"y": 800 - 40 * (t - a_(7))}))
    it.append(It(QMARK, t_up + 0.15, t_fail, 860, 760, 0.8, 0.2, enter="pop", exit="pop", z=6, sfx="pop6"))
    words(it, [(a_(4), "CUTE"), (a_(7), "LYING|DOWN"), (a_(9), "...?")], t_fail, y=330, size=330)
    # the 2009 failed model: TALL (arrow up), SKINNY (squeezed), then zoom onto the 4 tiny legs, counted 1-2-3-4
    t_sk, t_legs = a_(13), a_(18)
    fz = lambda t: ease_io(prog(t, t_legs - 0.1, t_legs + 0.25))
    it.append(It(FAILED, t_fail - 0.03, S("stare"), 540, 1080, 2.0, 0.0, enter="pop", exit="pop", z=4, sfx="boing",
                 path=lambda t: {"sx": 1 - 0.22 * back_out(prog(t, t_sk, t_sk + 0.25), 2) * (1 - fz(t)),
                                 "s": lerp(2.0, 3.6, fz(t)), "y": lerp(1080, 330, fz(t))}))
    it.append(It(ARROW, t_fail + 0.05, t_sk, 180, 1000, 1.0, math.pi / 2, enter="pop", exit="pop", z=6, sfx="pop5"))
    it.append(It(ARROW, t_sk - 0.03, t_legs - 0.1, 170, 1080, 0.8, math.pi, enter="slide_l", exit="pop", z=6, sfx="swish"))
    it.append(It(ARROW, t_sk - 0.03, t_legs - 0.1, 900, 1080, 0.8, 0.0, enter="slide_r", exit="pop", z=6))
    words(it, [(t_fail, "TALL"), (t_sk, "SKINNY"), (t_legs, "4 TINY|LEGS")], S("stare") + 0.05, y=300, size=330)
    for k, (x, y) in enumerate([(200, 1620), (410, 1700), (670, 1700), (880, 1620)]):
        it.append(It(T(str(k + 1), 230, "#FFD23F"), a_(19) + 0.1 * k, S("stare"), x, y, 1.0, 0.0, enter="pop",
                     exit="pop", z=8, sfx=f"pop{k + 3}"))
    # 4 (purple sheet) same AI -> looks at the player -> walks around -> STARING AT YOU -> creepy -> kept it -----------
    s_ = lambda i: w("stare", i)
    it.append(It(FAILED, S("stare"), s_(8), 250, 1350, 0.95, -0.06, enter="pop", exit="pop", z=4))
    it.append(It(PIG, s_(1), s_(8), 830, 1450, 0.5, 0.05, enter="pop", exit="pop", z=4, sfx="pop2"))
    it.append(It(CHIP, s_(6) - 0.03, s_(8), 540, 950, 1.1, -0.05, enter="drop", exit="pop", z=5, sfx="thud"))
    words(it, [(s_(1), "SAME"), (s_(6), "AI")], s_(8), y=300, size=330)
    it.append(It(FAILED, s_(8) - 0.03, s_(12), 300, 1150, 1.5, 0.0, enter="slide_l", exit="slide_l", z=4))
    it.append(It(STEVE, s_(10) - 0.03, s_(12) + 0.1, 800, 1150, 1.15, 0.04, enter="slide_r", exit="slide_r", z=4,
                 sfx="whoosh"))
    it.append(It(lambda t: eyes(0.9, 0.0), s_(9), s_(12), 300, 760, 0.5, 0.0, enter="pop", exit="pop", z=6,
                 sfx="pop5"))
    words(it, [(s_(8), "LOOKS AT|THE PLAYER")], s_(12), y=300, size=280)
    walk = lambda t: prog(t, s_(12), s_(16))
    it.append(It(FAILED, s_(12), s_(16) + 0.05, 540, 1150, 1.4, 0.0, enter="none", exit="pop", z=4, bob=0,
                 path=lambda t: {"x": lerp(-150, 1230, walk(t)), "y": 1150 - 40 * abs(math.sin(t * 11)),
                                 "rot": 0.08 * math.sin(t * 11)}))
    words(it, [(s_(13), "WALKING|AROUND")], s_(16), y=300, size=300)
    look = lambda t: (math.sin(t * 7) * (t < s_(18)), 0.0)
    it.append(It(lambda t: eyes(*look(t)), s_(16) - 0.03, s_(19), 540, 1080, 1.35, 0.0, enter="pop", exit="pop",
                 z=5, sfx="boing"))
    words(it, [(s_(16), "STARING"), (s_(18), "AT YOU")], s_(19), y=300, size=330)
    it.append(It(JN_CREEPED, s_(19) - 0.03, s_(24), 540, 1300, 1.6, enter="slide_d", exit="slide_d", z=5,
                 path=lambda t: {"x": 540 + 6 * math.sin(t * 55)}))
    pile(it, SWEAT, s_(21), [(300, 900, -0.2), (800, 860, 0.2), (860, 1150, 0.1)], s_(24), dt=0.15, s=0.9, z=7, sfx=None)
    words(it, [(s_(19), "SO..."), (s_(22), "CREEPY")], s_(24), y=300, size=340)
    it.append(It(FAILED, s_(24) - 0.03, s_(29) + 0.32, 540, 1100, 1.9, 0.0, enter="pop", exit="none", z=4))
    it.append(It(CHECK, s_(25) + 0.05, s_(29), 820, 1450, 1.2, 0.0, enter="pop", exit="pop", z=6, sfx="ding"))
    it.append(It(CREEPER09, s_(29) - 0.03, S("boom") + 0.1, 540, 1100, 1.9, 0.0, enter="fade", exit="slide_r", z=5,
                 ein=0.3, sfx="sparkle"))
    words(it, [(s_(24), "KEPT IT"), (s_(29), "MONSTER")], S("boom") + 0.05, y=300, size=330)
    # 5 a friend: "what if it exploded?" -> BOOM, gunpowder everywhere -> the entire design meeting = one sticky ----
    b_ = lambda i: w("boom", i)
    it.append(It(FRIEND, b_(2) - 0.03, T_EXPL + 0.2, 250, 1450, 1.2, 0.05, enter="slide_l", exit="fall", z=5,
                 sfx="whoosh", side=-1))
    it.append(It(CREEPER09, b_(2) - 0.03, T_EXPL + 0.35, 790, 1250, 1.35, 0.0, enter="slide_r", exit="pop", z=4,
                 path=lambda t: {"s": 1.35 * (1 + 0.15 * prog(t, T_EXPL - 0.2, T_EXPL + 0.2) * abs(math.sin(t * 28)))}))
    it.append(It(BUBBLE, b_(4) - 0.03, T_EXPL + 0.2, 520, 780, 1.15, -0.04, enter="pop", exit="pop", z=7, sfx="pop3"))
    words(it, [(b_(2), "A FRIEND:")], b_(4), y=300, size=300)
    it.append(It(BURST, T_EXPL + 0.2, b_(13), 540, 1080, 2.4, 0.0, enter="pop", exit="pop", z=7))
    title(it, T_EXPL + 0.2, b_(13), "BOOM", y=1080, size=360, tilt=-0.06)
    for k in range(6):   # gunpowder blasts outward
        ang = -math.pi / 2 + (k - 2.5) * 0.75
        it.append(It(GUNPOWDER, T_EXPL + 0.22, b_(13), 540, 1080, 0.9, 0.0, enter="none", exit="pop", z=6,
                     path=lambda t, a=ang: {"x": 540 + 520 * math.cos(a) * ease_out(prog(t, T_EXPL + 0.22, T_EXPL + 0.6)),
                                            "y": 1080 + 640 * math.sin(a) * ease_out(prog(t, T_EXPL + 0.22, T_EXPL + 0.6)),
                                            "rot": 4 * (t - T_EXPL)}))
    it.append(It(STICKY, b_(13) - 0.03, S("rant") + 0.05, 540, 1150, 1.6, 0.05, enter="drop", exit="pop", z=4,
                 sfx="thud"))
    it.append(It(CHECK, b_(17) - 0.03, S("rant") + 0.05, 720, 1310, 1.0, 0.0, enter="pop", exit="pop", z=5,
                 sfx="ding"))
    words(it, [(b_(13), "THE ENTIRE"), (b_(15), "DESIGN|MEETING")], S("rant") + 0.05, y=320, size=300)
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
    # 7 best part (trophy) -> nightmare pig -> terrified (sweat) -> of CATS -> runs away (speed lines), JN laughs -------
    c_ = lambda i: w("cats", i)
    t_run = c_(13)
    t_end = S("end") + 0.05
    it.append(It(TROPHY, c_(2) - 0.03, c_(4), 540, 1080, 1.4, -0.05, enter="drop", exit="pop", z=5, sfx="tada"))
    words(it, [(c_(2), "BEST PART?"), (c_(5), "NIGHTMARE|PIG"), (c_(8), "SCARED"), (c_(10), "OF CATS"),
               (t_run, "RUN!")], t_end, y=300, size=300)
    shake = lambda t: 9 * math.sin(t * 50) * (t > c_(8))
    it.append(It(CREEPER, c_(4) - 0.03, t_end, 760, 1100, 1.45, 0.04, enter="slide_r", exit="none", z=4,
                 path=lambda t: {"x": 760 + shake(t) + 1500 * ease_in(prog(t, t_run, t_run + 0.45)),
                                 "rot": 0.04 + 0.25 * ease_in(prog(t, t_run, t_run + 0.45))}))
    it.append(It(PIG, c_(6) - 0.03, c_(8), 760, 560, 0.45, 0.1, enter="pop", exit="pop", z=5, sfx="pop4"))
    pile(it, SWEAT, c_(8), [(560, 760, -0.2), (980, 820, 0.2)], t_run, dt=0.12, s=0.9, z=6, sfx=None)
    it.append(It(CAT, c_(10) - 0.03, t_end, 330, 1330, 1.1, -0.03, enter="slide_l", exit="slide_l", z=5, sfx="pop"))
    it.append(It(SPEED, t_run, t_run + 0.6, 700, 1100, 1.2, 0.0, enter="pop", exit="fade", z=3, sfx="swish",
                 path=lambda t: {"x": 700 + 1000 * ease_in(prog(t, t_run + 0.05, t_run + 0.5))}))
    it.append(It(JN_LAUGH, c_(15) - 0.03, t_end, 790, 1620, 1.1, enter="slide_d", exit="slide_d", z=6,
                 path=lambda t: {"y": 1620 - 18 * abs(math.sin(t * 14))}))
    # 8 now you know: scariest monster in GAMING = a pig with a typo (the code again); like before it finds you ---------
    e_ = lambda i: w("end", i)
    it.append(It(JN_POINT_L, S("end"), e_(6), 540, 1250, 1.6, enter="pop", exit="pop", z=4))
    words(it, [(e_(2), "NOW YOU|KNOW")], e_(6), y=320, size=330)
    it.append(It(CREEPER, e_(6) - 0.03, e_(13), 540, 1050, 1.4, -0.03, enter="drop", exit="none", z=4, sfx="thud",
                 path=flip_out(e_(13) - 0.16)))
    it.append(It(CONTROLLER, e_(9) - 0.03, e_(13), 540, 1620, 0.85, 0.08, enter="pop", exit="pop", z=5, sfx="pop5"))
    words(it, [(e_(6), "SCARIEST|MONSTER"), (e_(9), "IN GAMING"), (e_(13), "= PIG"), (e_(16), "+ TYPO")], e_(17),
          y=300, size=330)
    it.append(It(PIG, e_(13), e_(17) + 0.05, 540, 1000, 1.15, 0.03, enter="none", exit="pop", z=4,
                 path=flip_in(e_(13))))
    it.append(It(code(CODE_BAD, 3, 0), e_(16) - 0.03, e_(17) + 0.05, 540, 1580, 0.75, 0.04, enter="pop", exit="pop",
                 z=6, sfx="key"))
    t_end = T_LOOP + 0.05
    it.append(It(lambda t: LIKED if t >= T_LIKED else LIKE[0], e_(18) - 0.03, t_end, 540, 950, 1.35, -0.03,
                 enter="drop", exit="pop", z=5, sfx="thud",
                 path=lambda t: {"s": 1.35 * (1 + 0.1 * back_out(prog(t, T_LIKED, T_LIKED + 0.25), 3) *
                                              (1 - prog(t, T_LIKED + 0.25, T_LIKED + 0.5)))}))
    words(it, [(e_(18), "HIT LIKE"), (e_(20), "BEFORE IT|FINDS YOU")], t_end, y=300, size=300)
    it.append(It(HOUSE, e_(20) - 0.03, T_LIKED + 0.12, 260, 1500, 0.6, -0.05, enter="pop", exit="pop", z=5,
                 sfx="pop3"))
    it.append(It(CREEPER, e_(21) - 0.03, T_LIKED + 0.12, 860, 1450, 1.0, 0.0, enter="slide_r", exit="pop", z=6,
                 sfx="fuse", path=lambda t: {"x": 860 - 160 * prog(t, e_(21), T_LIKED),
                                             "s": 1.0 + 0.1 * prog(t, e_(22), T_LIKED) * abs(math.sin(t * 30))}))
    it.append(It(JN_HAPPY, T_LIKED, t_end, 330, 1500, 1.15, enter="slide_l", exit="slide_d", z=6))
    it.sort(key=lambda i: i.z)
    return it


ITEMS = build_items()
_k, _a, _s, _b, _c, _e = (lambda i: w("know", i)), (lambda i: w("tall", i)), (lambda i: w("stare", i)), \
    (lambda i: w("boom", i)), (lambda i: w("cats", i)), (lambda i: w("end", i))
CUTS = sorted({S(l) for l in LN} | {w("hook", 4), T_TIP, T_PIG, _k(6), _k(10), _k(14), _k(16), _k(22), _a(9), _a(12),
                                    _a(18), _s(8), _s(12), _s(16), _s(19), _s(24), _s(29), _b(2), _b(13),
                                    _c(2), _c(4), _c(10), _e(6), _e(13), _e(18)})
EXTRA_SFX = [("whoosh", 0.0), ("thud", 0.03), ("thud", T_FRAUD + 0.08), ("scratch", T_TIP), ("thud", T_TIP + 0.22),
             ("rip", T_OPEN), ("rewind", _k(10)), ("key", _k(17)), ("boing", _a(9)),
             ("whoosh", _a(18) - 0.1), ("rip", T_S0), ("gasp", _s(22)), ("boom", T_EXPL + 0.2), ("rip", T_S1),
             ("rip", T_R0), ("boom", T_BLOWN), ("xp", T_LIKED), ("poof", T_LIKED + 0.05),
             ("rip", T_LOOP)]
PUNCHES = [(0.03, 0.06), (T_FRAUD + 0.08, 0.1), (T_TIP + 0.22, 0.06), (T_PIG, 0.08), (T_EXPL + 0.2, 0.1),
           (T_BLOWN, 0.1), (T_LIKED, 0.07), (_s(18), 0.08), (_a(12), 0.06), (_k(22), 0.05)]
SHAKES = [(0.03, 0.25, 22), (T_FRAUD + 0.08, 0.35, 26), (T_TIP + 0.22, 0.3, 18), (T_EXPL + 0.2, 0.6, 34),
          (S("rant"), 0.3, 16), (T_BLOWN, 0.6, 34), (w("cats", 10), 0.25, 12), (_a(12), 0.2, 12)]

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
