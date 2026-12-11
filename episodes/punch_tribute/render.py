"""Shot list + frame renderer for the Punch tribute short (1080x1920, 30 fps).

A gentle memorial: our own cartoon drawings (no photos), things still arrive one by one on the
narration words (build/punch_tribute/timing.json), but with soft moves, no camera shakes or zoom
punches, and only a few quiet sound effects (mix.py reads build/punch_tribute/sfx.json).
The last line plays on a warm sunset sheet and the picture holds for HOLD seconds after the voice.

usage: python -m episodes.punch_tribute.render still 3.2 [5.0 ...]
       python -m episodes.punch_tribute.render sheet
       python -m episodes.punch_tribute.render video
"""
import json
import math
import os
import subprocess
import sys

import cairo

from cinecode.core import back_out, ease_in, ease_out, lerp, noise1, prog, smooth
from episodes.ancestry_en.people import Expr
from episodes.first_emoji import art as F
from episodes.gta_age import art as G
from episodes.jeans_pocket import art as A
from episodes.creeper_pig import art as C
from episodes.punch_tribute import art as P

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUILD = os.path.join(ROOT, "build", "punch_tribute")
W, H, FPS = 1080, 1920, 30
TM = json.load(open(os.path.join(BUILD, "timing.json")))
HOLD = 1.0                       # quiet hold on the last picture after "Rest easy, Punch."
DUR = TM["duration"] + HOLD
LN = TM["lines"]


def S(l):
    return LN[l]["start"]


def E(l):
    return LN[l]["end"]


def w(l, i):
    return LN[l]["words"][i][1]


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
def T(txt, size=150, color="#FFD23F", ink="#3A1408", tilt=0.0):
    return A.text_sticker(txt, size, color, ink, tilt)


def ST(key, w_, h_, fn):
    return A.sticker(("pt",) + (key if isinstance(key, tuple) else (key,)), w_, h_, fn)


PUNCH = ST("punch", 760, 700, lambda c: P.draw_punch(c))
PUNCH_SAD = ST("punch_sad", 760, 700, lambda c: P.draw_punch(c, "sad", look=(0.3, -0.2)))
PUNCH_O = ST("punch_o", 760, 700, lambda c: P.draw_punch(c, "o", look=(0.5, -0.3)))
HUG = ST("hug", 760, 700, P.draw_punch_hug)
PLUSH = ST("plush", 760, 700, lambda c: P.plush(c, 0, 0))
DRAG = ST("drag", 900, 700, P.draw_drag)
BIG_L = ST("big_l", 760, 760, lambda c: P.draw_big_monkey(c))
BIG_R = ST("big_r", 760, 760, lambda c: P.draw_big_monkey(c, flip=-1))
MOM = ST("mom", 760, 700, P.draw_mom_away)
FRIENDS = ST("friends", 900, 700, P.draw_friends)
PHONE = ST("phone_photo", 760, 760, lambda c: P.draw_phone_post(
    c, (os.path.join(ROOT, "assets", "img", "punch", "p2.jpg"), (230, 120, 1100, 1080))))
HOME_S = ST("home_s", 900, 560, lambda c: P.draw_home(c, big=False))
HOME_B = ST("home_b", 900, 560, P.draw_home)
COINS = ST("coins", 760, 560, P.draw_coins_money)
FLOWER = ST("flower", 300, 420, P.draw_flower)
STAR = ST("star", 300, 300, P.draw_star)
SLEEP = ST("sleep", 760, 700, P.draw_sleep)
ZOO = ST("zoo", 760, 600, P.draw_zoo_sign)
HEART = A.sticker("heart", 340, 300, C.draw_heart)
FLAG = A.sticker("flag_jp", 420, 300, F.draw_flag_jp)
CAL_JUL = A.sticker("cal_jul25", 340, 400, lambda c: G.draw_cal_year(c, "JUL", "2025", "#E0533D"))
CAL_FEB = A.sticker("cal_feb26", 340, 400, lambda c: G.draw_cal_year(c, "FEB", "2026", "#E8507F"))
CAL_DEC = A.sticker("cal_dec26", 340, 400, lambda c: G.draw_cal_year(c, "DEC", "2026", "#6A4FB0"))
ARROW = A.sticker("arrow", 300, 200, A.draw_arrow)

# real photos of Punch: Daiei Onoguchi, CC BY-SA 4.0, Wikimedia Commons (assets/img/punch/SOURCE.txt)
PHI = os.path.join(ROOT, "assets", "img", "punch")


def PH(k, box, width):
    return F.photo_color("punch_" + k, os.path.join(PHI, k + ".jpg"), width, box=box, border=18)


PH9 = PH("p9", (250, 300, 1280, 1150), 900)    # kissing his plush
PH2 = PH("p2", (200, 150, 1150, 1300), 760)    # looking into the camera
PH8 = PH("p8", (100, 200, 1180, 900), 900)     # cuddling the plush
PH4 = PH("p4", (30, 380, 1220, 1200), 880)     # climbing on his orange mom
PH1 = PH("p1", (80, 380, 1250, 1380), 820)     # sitting with the plush
PH7 = PH("p7", (40, 320, 1100, 860), 920)      # asleep on the plush
PH3 = PH("p3", (0, 380, 1100, 1380), 860)      # sitting with the plush among branches
PH6 = PH("p6", (280, 560, 1180, 1260), 880)      # small Punch with his plush by the branches
PH5 = PH("p5", (60, 420, 1100, 1180), 900)     # climbing back onto the plush
CROWD = PH("crowd", (0, 0, 1280, 960), 900)    # the crowd at the zoo gate, 2026
GATE = PH("gate", (80, 300, 1280, 960), 900)   # Ichikawa City Zoo main gate (photo: 四葉亭四迷)
PHOTOS = {id(x) for x in (PH9, PH2, PH8, PH4, PH1, PH7, PH3, PH5, PH6, CROWD, GATE)}

L = A.Look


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
    for i in range(3, n):
        if out[i] == 2 and out[i - 1] == 2 and out[i - 2] == 2 and out[i - 3] == 2:
            out[i] = 1
    return out


MOUTH = _mouth_track()


def JN(pose, look, talk=True):
    """Just Needy (no costume) lip-flapping with the narration."""
    cache = {}

    def get(t):
        i = int(t * FPS)
        m = (int(MOUTH[i]) if 0 <= i < len(MOUTH) else 0) if talk else 0
        if m not in cache:
            cache[m] = F.jn_sticker(pose, look.talking(m) if m else look)
        return cache[m]
    return get


JN_CRY = JN("shrug", L(Expr(look=(0.2, 0.1), mouth="frown"), eyes="tears", tilt=-0.06))
JN_SHOCK = JN("shrug", L(Expr(look=(-0.3, -0.2), mouth="o"), eyes="shock", sweat=True, tilt=0.08))
JN_AWW = JN("shrug", L(Expr(look=(-0.5, -0.3), mouth="smile"), eyes="squint", tilt=-0.1))
JN_MAD = JN("angry", L(Expr(look=(0.4, -0.1), mouth="o"), angry=True, eyes="shock"))

TOP_SAFE = 200


def safe_y(st, sc, y):
    return max(y, TOP_SAFE + st[2] * sc * 1.08)


def title(it, t0, t1, txt, y=300, size=200, tilt=0.0, sfx="", **kw):
    st = T(txt, size, kw.get("color", "#FFD23F"), kw.get("ink", "#3A1408"), tilt)
    sc = min(1.0, 960 / (2 * st[1]))
    it.append(It(st, t0 - 0.03, t1, 540, safe_y(st, sc, y), sc, enter=kw.get("enter", "pop"),
                 exit=kw.get("exit", "pop"), z=9, sfx=sfx, bob=0.6, ein=kw.get("ein", 0.24)))
    it[-1].txt = txt


def words(it, seq, t_end, y=280, size=230, enter="pop", **kw):
    """Each spoken phrase lands as a big title that replaces the previous one."""
    for k, (t0, txt) in enumerate(seq):
        t1 = seq[k + 1][0] if k + 1 < len(seq) else t_end
        title(it, t0 + (0.03 if k else 0), t1 + (0 if k + 1 < len(seq) else (-0.03 if kw.get("exit", "none") == "none" else 0.03)),
              txt, y=y, size=size,
              tilt=(-0.03, 0.025, -0.02, 0.03)[k % 4], enter=enter if k == 0 else "snap",
              exit="none" if k + 1 < len(seq) else kw.get("exit", "none"), **{k_: v for k_, v in kw.items() if k_ != "exit"})


def pile(it, st, t0, spots, t1, dt=0.12, s=1.0, sfx="pop", exit="pop", z=5):
    for k, (x, y, r) in enumerate(spots):
        it.append(It(st, t0 + dt * k, t1, x, y, s, r, enter="pop", exit=exit, z=z,
                     sfx=f"pop{min(7, 1 + k)}" if sfx == "pop" else None))


# ------------------------------------------------------------------ background segments
TEAR = 0.45
T_OPEN = S("born") - 0.12
T_V0, T_V1 = S("viral") - 0.1, S("troop") - 0.12
T_H0, T_H1 = S("help") - 0.1, S("end") - 0.14
T_END = S("end") - 0.14
SUN_TOP, SUN_BOT = (1.0, 0.66, 0.38), (0.52, 0.26, 0.50)        # warm sunset for the goodbye
COLOR_SEGS = [(-1.0, T_OPEN, (0.42, 0.62, 0.86), (0.16, 0.26, 0.50)),     # soft dusk blue hook
              (T_V0, T_V1, (1.0, 0.62, 0.72), (0.86, 0.32, 0.50)),        # pink: the world fell in love
              (T_H0, T_H1, (0.98, 0.80, 0.36), (0.92, 0.52, 0.22)),       # warm yellow: the help
              (T_END, DUR + 5, SUN_TOP, SUN_BOT)]


def build_items():
    it = []
    h, b, p, v, tr, hp, e = (lambda i: w("hook", i)), (lambda i: w("born", i)), \
        (lambda i: w("plush", i)), (lambda i: w("viral", i)), (lambda i: w("troop", i)), \
        (lambda i: w("help", i)), (lambda i: w("end", i))
    hk_end = T_OPEN + 0.14
    MID = 1170          # the main picture sits here; titles stay above y ~650, small props only in free space
    # our style up to "bigger home": every phrase a big title, a new picture per phrase, things pile up one
    # by one, Just Needy reacts. The ending (sunset) stays calm.
    # 1 HOOK: real photo on frame 0 -> the internet (phone + hearts) -> Just Needy cries -> his face
    words(it, [(-0.3, "THIS TINY"), (h(2), "MONKEY"), (h(3), "MADE THE"), (h(5), "WHOLE|INTERNET"),
               (h(7), "CRY."), (h(8), "TWICE.")], b(0) - 0.03, color="#FFFFFF", ink="#1B2348", size=250,
          exit="none")
    it.append(It(PH9, -0.3, h(5), 540, MID, 1.0, enter="pop", exit="none", z=3, sfx="pop"))
    it.append(It(PHONE, h(5), h(7), 540, MID, 1.05, enter="snap", exit="none", z=3, sfx="whoosh"))
    pile(it, HEART, h(5) + 0.1, [(150, 980, -0.25), (930, 1040, 0.2), (160, 1450, 0.15), (920, 1480, -0.2)],
         h(7), s=0.5, dt=0.08, exit="none")
    it.append(It(JN_CRY, h(7), h(8), 540, MID + 60, 1.3, enter="snap", exit="none", z=3, sfx="pop"))
    it.append(It(PH2, h(8), hk_end, 540, MID, 1.0, enter="snap", exit="pop", z=3, sfx="pop"))
    # 2 BORN: Meet Punch -> zoo (gate photo) -> Tokyo flag -> July 2025 -> ONE PROBLEM -> mom walks away
    words(it, [(b(0), "MEET"), (b(1), "PUNCH!")], b(4), size=260, color="#FF8A2B")
    it.append(It(PH1, b(0), b(7), 540, MID, 1.0, enter="pop", exit="none", z=3, sfx="pop"))
    words(it, [(b(4), "BORN"), (b(7), "IN A ZOO"), (b(9), "NEAR TOKYO"), (b(11), "JULY 2025")], b(13), size=210)
    it.append(It(GATE, b(7), b(11), 540, MID, 1.0, enter="snap", exit="none", z=3, sfx="pop"))
    it.append(It(FLAG, b(9), b(11), 880, 740, 0.55, enter="pop", exit="pop", z=4, sfx="pop2"))
    it.append(It(CAL_JUL, b(11), b(13), 540, MID, 1.6, enter="snap", exit="none", z=3, sfx="ding"))
    words(it, [(b(13), "BUT..."), (b(16), "ONE PROBLEM")], b(18), size=240, color="#FF3B3B", ink="#2A0A0A")
    it.append(It(JN_SHOCK, b(13), b(18), 540, MID + 60, 1.35, enter="snap", exit="none", z=3, sfx="gasp"))
    title(it, b(18), p(2) - 0.02, "HIS MOM...", size=220, color="#FFFFFF", ink="#1B2348")
    it.append(It(MOM, b(19), p(1), 800, MID, 1.1, enter="pop", exit="slide_r", z=3, eout=0.35, sfx="pop"))
    it.append(It(PUNCH_SAD, b(18), p(3), 280, MID + 120, 0.95, enter="snap", exit="none", z=4))
    # 3 PLUSH: zookeepers -> the plush DROPS in -> "And Punch?" -> real hug photo + hearts pile
    words(it, [(p(2), "ZOOKEEPERS"), (p(6), "A STUFFED|ORANGUTAN")], p(8), size=200)
    it.append(It(PLUSH, p(3), p(8), 540, MID, 1.15, enter="snap", exit="none", z=3, sfx="thud"))
    title(it, p(8), p(10), "AND PUNCH?", size=250, color="#FF8A2B")
    it.append(It(PH6, p(8), p(11), 540, MID, 1.0, enter="snap", exit="none", z=3, sfx="pop"))
    words(it, [(p(11), "HUGGED IT"), (p(13), "LIKE HIS MOM")], T_V0 + 0.14, size=220, color="#FF8A2B")
    it.append(It(PH8, p(11), T_V0 + 0.14, 540, MID, 1.0, enter="snap", exit="pop", z=3, sfx="pop"))
    pile(it, HEART, p(13), [(150, 700, -0.3), (930, 700, 0.25), (150, 1650, 0.2), (930, 1650, -0.2)],
         T_V0 + 0.14, s=0.45)
    # 4 VIRAL (pink): February -> the internet lost it (crowd + hearts pile) -> dragging the toy everywhere
    title(it, v(1), v(3) - 0.02, "FEBRUARY", size=240, color="#FFFFFF", ink="#5A0F2E")
    it.append(It(CAL_FEB, v(0), v(3), 540, MID, 1.6, enter="pop", exit="none", z=3, sfx="ding"))
    words(it, [(v(3), "THE INTERNET"), (v(4), "LOST IT!")], v(6), size=230, color="#FFFFFF", ink="#5A0F2E")
    it.append(It(CROWD, v(3), v(6), 540, MID, 1.0, enter="snap", exit="none", z=3, sfx="cheer"))
    pile(it, HEART, v(4), [(150, 690, -0.3), (930, 690, 0.25), (150, 1650, 0.2), (930, 1650, -0.2),
                           (540, 1680, 0.05)], v(6), s=0.45, dt=0.08, exit="none")
    words(it, [(v(6), "THIS LITTLE GUY"), (v(10), "DRAGGING THAT|ORANGE TOY"), (v(14), "EVERYWHERE!")],
          T_V1 + 0.14, size=200, color="#FFFFFF", ink="#5A0F2E")
    d0, d1 = v(6), T_V1 + 0.3
    it.append(It(DRAG, d0, d1, 540, MID + 40, 1.35, enter="snap", exit="slide_l", z=3, sfx="whoosh",
                 eout=0.3, path=lambda t: {"x": lerp(700, 380, (t - d0) / (d1 - d0))}))
    # 5 TROOP: bigger monkeys pop in one by one -> not always nice -> every single time he ran back (photos)
    words(it, [(tr(1), "THE BIGGER|MONKEYS"), (tr(5), "NOT ALWAYS|NICE")], tr(9), size=200,
          color="#FFFFFF", ink="#1B2348")
    it.append(It(BIG_L, tr(1), tr(9), 260, 1000, 0.85, enter="pop", exit="none", z=3, sfx="pop1"))
    it.append(It(BIG_R, tr(2), tr(9), 820, 1000, 0.85, enter="pop", exit="none", z=3, sfx="pop2"))
    it.append(It(PUNCH_SAD, tr(5), tr(9), 540, 1560, 0.75, enter="pop", exit="none", z=4, sfx="pop3"))
    words(it, [(tr(9), "EVERY SINGLE|TIME"), (tr(13), "HE RAN BACK"), (tr(17), "TO HIS|ORANGE MOM")], tr(19),
          size=200)
    it.append(It(PH5, tr(9), tr(17), 540, MID, 1.0, enter="snap", exit="none", z=3, sfx="whoosh"))
    it.append(It(PH4, tr(17), tr(19), 540, MID, 1.0, enter="snap", exit="none", z=3, sfx="pop"))
    words(it, [(tr(19), "AND SLOWLY..."), (tr(22), "REAL FRIENDS!")], S("help") - 0.04, size=220, color="#FF8A2B")
    it.append(It(JN_AWW, tr(19), tr(22), 540, MID + 60, 1.3, enter="snap", exit="none", z=3, sfx="pop"))
    it.append(It(FRIENDS, tr(22), T_H0 + 0.14, 540, MID, 1.15, enter="snap", exit="pop", z=3, sfx="pop"))
    # 6 HELP (warm yellow): love (hearts pile around the photo) -> money -> bigger home
    words(it, [(hp(0), "PEOPLE SENT"), (hp(2), "SO MUCH LOVE")], hp(8), size=220, color="#FFFFFF", ink="#6B2A05")
    it.append(It(PH9, hp(0), hp(8), 540, MID, 0.9, enter="pop", exit="none", z=3, sfx="pop"))
    pile(it, HEART, hp(3), [(150, 690, -0.3), (930, 690, 0.25), (150, 1650, 0.2), (930, 1650, -0.2),
                            (540, 1690, 0.05)], hp(8), s=0.45, dt=0.09, exit="none")
    words(it, [(hp(8), "THE ZOO RAISED"), (hp(10), "$500,000+!")], hp(14), size=230, color="#FFFFFF",
          ink="#6B2A05")
    it.append(It(COINS, hp(8), hp(14), 540, MID - 40, 1.3, enter="snap", exit="none", z=3, sfx="xp"))
    pile(it, HEART, hp(10), [(200, 1560, -0.2), (880, 1560, 0.2)], hp(14), s=0.45, exit="none")
    words(it, [(hp(14), "AND A"), (hp(22), "BIGGER HOME!")], T_H1 + 0.14, size=230, color="#FFFFFF", ink="#6B2A05")
    it.append(It(HOME_S, hp(14), hp(22), 540, MID, 1.0, enter="snap", exit="none", z=3, sfx="pop"))
    it.append(It(HOME_B, hp(22), T_H1 + 0.14, 540, MID, 1.1, enter="snap", exit="pop", z=3, sfx="pop5"))
    # 7 END (sunset): soft fades only
    kw = dict(color="#FFFFFF", ink="#3B1740", enter="fade", ein=0.4)
    words(it, [(e(2), "DECEMBER 11")], e(4) - 0.05, size=220, **kw)
    it.append(It(CAL_DEC, e(1), e(4) - 0.1, 540, MID, 1.6, enter="fade", exit="fade", z=3, ein=0.4, eout=0.4,
                 bob=0.4))
    it.append(It(PH2, e(4) - 0.35, e(13) - 0.1, 540, MID + 60, 0.95, enter="fade", exit="fade", z=3, ein=0.5, eout=0.5,
                 bob=0.4))
    words(it, [(e(9), "JUST ONE|YEAR OLD")], e(13) - 0.1, size=210, exit="fade", **kw)
    words(it, [(e(16), "BESIDE HIM")], S("outro") - 0.3, size=210, exit="fade", **kw)
    it.append(It(PH7, e(13) - 0.35, DUR + 1, 540, MID, 1.0, enter="fade", exit="none", z=3, ein=0.7, bob=0.3))
    it.append(It(STAR, e(15), DUR + 1, 900, 770, 0.6, enter="fade", exit="none", z=4, ein=0.8, bob=0.5,
                 sfx="sparkle"))
    it.append(It(FLOWER, e(21), DUR + 1, 180, 1600, 0.6, -0.15, enter="fade", exit="none", z=4, ein=0.6,
                 bob=0.3))
    title(it, S("outro"), DUR + 1, "REST EASY,|PUNCH.", y=330, size=230, exit="none", **kw)
    # no empty frames between main pictures: the old one holds (hard cut) until the new one has popped in
    mains = sorted([i for i in it if i.z == 3], key=lambda i: i.t0)
    for a_ in mains:
        if a_.exit != "pop":
            continue
        nxt = [b_ for b_ in mains if b_ is not a_ and a_.t1 - 0.4 <= b_.t0 <= a_.t1 + 0.4]
        if nxt:
            b0 = min(nxt, key=lambda b_: b_.t0)
            a_.t1, a_.exit = b0.t0, "none"
            if b0.enter == "pop":
                b0.enter = "snap"
    it.sort(key=lambda i: i.z)
    return it


ITEMS = build_items()
CUTS = sorted({S(l) for l in LN} | {round(i.t0, 2) for i in ITEMS if i.z == 3 and i.t0 > 0})
T_STORY_END = E("help") + 0.15     # the music stops after "bigger home."; calm from here
PUNCHES = [(0.03, 0.06), (w("born", 1), 0.06), (w("born", 16), 0.1), (w("viral", 4), 0.08),
           (w("troop", 1), 0.05), (w("help", 10), 0.08), (w("help", 22), 0.06)]
SHAKES = [(w("born", 16), 0.3, 16), (w("viral", 4), 0.3, 12), (w("plush", 3) + 0.2, 0.25, 12)]
EXTRA_SFX = [("rip", T_OPEN), ("rip", T_V0), ("rip", T_V1), ("rip", T_H0), ("swish", T_H1)]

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
    """Story part: our restless camera (push, drift, turn per shot, zoom punches). Ending: calm."""
    idx = sum(1 for c in CUTS if c <= t)
    t0 = CUTS[idx - 1] if idx else 0.0
    t1 = CUTS[idx] if idx < len(CUTS) else DUR
    u = (t - t0) / max(0.5, t1 - t0)
    sg = 1 if idx % 2 else -1
    if t >= T_END:
        return 1.0 + 0.04 * u, sg * (0.015 * u - 0.005), sg * 25 * (u - 0.5), -15 * (u - 0.5)
    z = 1.0 + 0.09 * u
    for tp, amp in PUNCHES:
        if tp <= t < tp + 0.35:
            z *= 1 + amp * (1 - (t - tp) / 0.35) ** 2
    return z, sg * (0.035 * u - 0.012), sg * 60 * (u - 0.5), -40 * (u - 0.5)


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
    if any(id(i.st) in PHOTOS and i.state(t) for i in ITEMS):  # CC BY-SA credit while a photo is on screen
        A._font(cx, 26)
        txt = "Photos: Daiei Onoguchi / CC BY-SA 4.0"
        e_ = cx.text_extents(txt)
        from cinecode.core import rrect
        rrect(cx, W / 2 - e_.x_advance / 2 - 16, 1672, e_.x_advance + 32, 40, 20)
        cx.set_source_rgba(0, 0, 0, 0.4)
        cx.fill()
        cx.move_to(W / 2 - e_.x_advance / 2, 1700)
        cx.set_source_rgba(1, 1, 1, 0.85)
        cx.show_text(txt)
    if t > DUR - 0.6:  # soft fade to black at the very end
        cx.set_source_rgba(0, 0, 0, smooth(prog(t, DUR - 0.6, DUR)))
        cx.paint()
    s.flush()
    return s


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
