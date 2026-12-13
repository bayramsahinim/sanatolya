"""Shot list + frame renderer for the Minecraft Deep Freeze short (1080x1920, 30 fps).

Our style: every phrase lands as a big title, a new picture on (almost) every phrase, things pile up one by
one, Just Needy reacts, and the last "and" loops back to the hook. All pictures are our own drawings
(episodes/deep_freeze/art.py). Every beat is keyed to a narration word (build/deep_freeze/timing.json).

usage: python -m episodes.deep_freeze.render still 3.2 [5.0 ...]
       python -m episodes.deep_freeze.render sheet
       python -m episodes.deep_freeze.render video
"""
import json
import math
import os
import subprocess
import sys

from PIL import Image
import cairo

from cinecode.core import back_out, ease_in, ease_io, ease_out, lerp, noise1, prog, smooth
from episodes.ancestry_en.people import Expr
from episodes.first_emoji import art as F
from episodes.gta_age import art as G
from episodes.jeans_pocket import art as A
from episodes.creeper_pig import art as C
from episodes.deep_freeze import art as D
from episodes.minecraft_size import art as M

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUILD = os.path.join(ROOT, "build", "deep_freeze")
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



# ------------------------------------------------------------------ stickers (our own drawings)
def T(txt, size=150, color="#FF0000", ink="#111111", tilt=0.0):
    return A.text_sticker(txt, size, color, ink, tilt)


def ST(key, w_, h_, fn):
    return A.sticker(("df",) + (key if isinstance(key, tuple) else (key,)), w_, h_, fn)


# real in-game images from the Minecraft Wiki (Mojang usage guidelines allow game visuals in videos)
IMG = os.path.join(ROOT, "assets", "img", "deepfreeze")


def MC(key, fname, width=None, height=None, pix=True, border=13, tile=1):
    """Game image as a die-cut sticker. Pixel art is upscaled with NEAREST so blocks stay crisp."""
    out = os.path.join(BUILD, "mc_" + key + ".png")
    im = Image.open(os.path.join(IMG, fname)).convert("RGBA")
    bb = im.getchannel("A").getbbox()
    if bb:
        im = im.crop(bb)
    if tile > 1:
        row = Image.new("RGBA", (im.width * tile, im.height), (0, 0, 0, 0))
        for i in range(tile):
            row.paste(im, (i * im.width, 0))
        im = row
    if width is None:
        width = int(height * im.width / im.height)
    if pix:
        f = max(1, math.ceil(width / im.width))
        im = im.resize((im.width * f, im.height * f), Image.NEAREST)
    im.save(out)
    return F.photo_color(("mc", key), out, width=width, border=border)


FROST = MC("frost", "Frostbite_JE1_BE1.png", 390)
FROST_BALL = MC("frost_ball", "Frostbite_with_Ice_Ball.png", 410)
ZOMBIE = MC("zombie", "Zombie_JE5_BE2.png", 380)
BALL = MC("ball", "Ice_Ball_JE1_BE1.png", 250)
FLAKE = MC("flake", "Freezing_JE1_BE1.png", 280)
BRITTLE = [MC("brittle%d" % k, "Brittle_Ice_age_%d_JE1_BE1.png" % k, 330) for k in range(4)]
POWDER = MC("powder", "Powder_Snow_JE1_BE1.png", 370)
ICICLES = MC("icicles", "Icicle_Cluster.png", 600, pix=False)
ICICLE = MC("icicle", "Icicle_item_JE1_BE1.png", height=330)
TORCH = MC("torch", "Torch_JE5.png", height=470)
TUNIC = MC("tunic", "Leather_Tunic_item_JE4_BE3.png", 400)
def _load(fname, height=None, width=None, pix=True):
    im = Image.open(os.path.join(IMG, fname)).convert("RGBA")
    im = im.crop(im.getchannel("A").getbbox())
    if width is None:
        width = int(height * im.width / im.height)
    height = int(width * im.height / im.width)
    return im.resize((width, height), Image.NEAREST if pix else Image.LANCZOS)


def COMPO(key, w_, h_, parts):
    """Several cut-out game renders arranged into one scene (one die-cut outline, no rectangle)."""
    out = os.path.join(BUILD, "mc_" + key + ".png")
    can = Image.new("RGBA", (w_, h_), (0, 0, 0, 0))
    for fname, x, y, kw in parts:  # x, y = centre of the part
        im = _load(fname, **kw)
        can.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))
    can.save(out)
    return F.photo_color(("mc", key), out, width=w_)


_BLK = "Brittle_Ice_age_0_JE1_BE1.png"
# ice cave: icicles hanging from an ice ceiling, brittle-ice and powder-snow floor
CAVE = COMPO("cave", 900, 820, [
    ("Icicle_Cluster.png", 230, 250, dict(width=420, pix=False)),
    ("Icicle_Cluster.png", 640, 230, dict(width=440, pix=False)),
    (_BLK, 170, 650, dict(width=260)), ("Powder_Snow_JE1_BE1.png", 410, 690, dict(width=260)),
    (_BLK, 650, 660, dict(width=260)), ("Ice_Ball_JE1_BE1.png", 780, 520, dict(width=110))])
# Deep Freeze: the Frostbite standing on brittle ice next to powder snow
KEYART = COMPO("keyart", 820, 900, [
    (_BLK, 230, 720, dict(width=300)), ("Powder_Snow_JE1_BE1.png", 590, 740, dict(width=280)),
    ("Frostbite_with_Ice_Ball.png", 300, 330, dict(width=380)),
    ("Icicle_Cluster.png", 640, 330, dict(width=300, pix=False))])
CUBE = ST("cube", 440, 580, D.draw_ice_cube)
RULER = ST("ruler", 860, 160, D.draw_blocks_ruler)
TIER = ST("tier", 700, 520, D.draw_tier)
TIMER = ST("timer", 340, 380, D.draw_timer)
SNAIL = ST("snail", 440, 260, D.draw_snail)
FIRE = ST("fire", 560, 300, D.draw_fire_ring)
CAL = A.sticker("cal_dec8", 340, 400, lambda c: G.draw_cal_year(c, "DEC", "8", "#2F7BEA"))
CHECK = A.sticker("check", 260, 260, A.draw_check)
XMARK = A.sticker("xmark", 260, 260, A.draw_x)
QMARK = A.sticker("qmark", 320, 320, F.draw_question)
BURST = A.sticker("burst_boom", 420, 420, lambda c: A.draw_burst(c, 190, "!"))
SWEAT = A.sticker("sweat", 140, 170, C.draw_sweat)
LIKE = A.sticker("like0", 560, 280, lambda c: M.draw_like_button(c))
LIKED = A.sticker("liked", 560, 280, lambda c: M.draw_like_button(c, liked=True))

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


JN_SHOCK = JN("shrug", L(Expr(look=(-0.3, -0.2), mouth="o"), eyes="shock", sweat=True, tilt=0.08))
JN_SCARED = JN("shrug", L(Expr(look=(-0.6, -0.1), mouth="flat"), eyes="shock", sweat=True, tilt=0.1))
JN_SMUG = JN("shrug", L(Expr(look=(0.4, -0.3), mouth="smile"), eyes="squint", tilt=0.1))
JN_EYEROLL = JN("shrug", L(Expr(look=(0.2, -0.9), mouth="flat"), eyes="squint", tilt=0.1))
JN_MAD = JN("angry", L(Expr(look=(0.4, -0.1), mouth="o"), angry=True, eyes="shock"))
JN_POINT = JN("point", L(Expr(look=(0.5, -0.3), mouth="smile")))
JN_HAPPY = JN("wave", L(Expr(look=(-0.4, -0.5), mouth="smile"), eyes="squint"))
JN_COLD = JN("slump", L(Expr(look=(0.0, 0.2), mouth="frown"), head="#DDF2FF", tilt=-0.05), talk=False)


def _frozen(c):
    F.draw_jn_costume(c, "shrug", L(Expr(look=(0.0, -0.2), mouth="o"), eyes="shock", head="#E4F5FF"), "none")
    c.save()
    c.translate(0, 0)
    D.draw_ice_cube(c, 470, 520)
    c.restore()


JN_FROZEN = A.sticker(("df", "frozen"), 500, 560, _frozen)
JN_OUCH = JN("shrug", L(Expr(look=(0.0, -0.6), mouth="o"), eyes="shock", tilt=-0.15), talk=False)

TOP_SAFE = 200


def safe_y(st, sc, y):
    return max(y, TOP_SAFE + st[2] * sc * 1.08)


def title(it, t0, t1, txt, y=300, size=230, tilt=0.0, sfx="", **kw):
    st = T(txt, size, kw.get("color", "#FF0000"), kw.get("ink", "#111111"), tilt)
    sc = min(1.0, 960 / (2 * st[1]))
    it.append(It(st, t0 - 0.03, t1, 540, safe_y(st, sc, y), sc, enter=kw.get("enter", "pop"),
                 exit=kw.get("exit", "pop"), z=9, sfx=sfx, bob=0.6, ein=kw.get("ein", 0.24)))
    it[-1].txt = txt


def words(it, seq, t_end, y=280, size=250, enter="pop", **kw):
    """Each spoken phrase lands as a big title that replaces the previous one (hard swaps, no overlap)."""
    for k, (t0, txt) in enumerate(seq):
        t1 = seq[k + 1][0] if k + 1 < len(seq) else t_end
        title(it, t0 + (0.03 if k else 0), t1 + (0 if k + 1 < len(seq) else (-0.03 if kw.get("exit", "none") == "none" else 0.03)),
              txt, y=y, size=size,
              tilt=(-0.03, 0.025, -0.02, 0.03)[k % 4], enter=enter if k == 0 else "snap",
              exit="none" if k + 1 < len(seq) else kw.get("exit", "none"), **{k_: v for k_, v in kw.items() if k_ != "exit"})


def pile(it, st, t0, spots, t1, dt=0.1, s=1.0, sfx="pop", exit="pop", z=5):
    for k, (x, y, r) in enumerate(spots):
        it.append(It(st, t0 + dt * k, t1, x, y, s, r, enter="pop", exit=exit, z=z,
                     sfx=f"pop{min(7, 1 + k)}" if sfx == "pop" else None))


def shake_x(t0, t1, amp=10, f=55):
    return lambda t: {"x_off": amp * math.sin(t * f) * (t0 <= t < t1)}


# ------------------------------------------------------------------ background segments
TEAR = 0.4
T_OPEN = S("know") - 0.12
T_C0, T_C1 = S("caves") - 0.1, S("brittle") - 0.12
T_R0, T_R1 = S("rant") - 0.08, S("fix") - 0.12
T_LOOP = w("end", 21) - 0.25
ICE_TOP, ICE_BOT = (0.42, 0.74, 0.95), (0.12, 0.33, 0.66)
COLOR_SEGS = [(-1.0, T_OPEN, ICE_TOP, ICE_BOT),
              (T_C0, T_C1, (0.13, 0.22, 0.45), (0.04, 0.08, 0.22)),        # the ice cave: dark
              (T_R0, T_R1, (1.0, 0.55, 0.2), (0.88, 0.2, 0.14)),           # the rant: red
              (T_LOOP, DUR + 5, ICE_TOP, ICE_BOT)]

MID = 1180


def build_items():
    it = []
    h, k_, c_, b_, f_, r_, x_, e_ = [(lambda i, l=l: w(l, i)) for l in
                                    ("hook", "know", "caves", "brittle", "frost", "rant", "fix", "end")]
    # 1 HOOK: every phrase a title; JN shocked -> zombie -> it turns into the Frostbite with an ice ball ->
    #   the ball flies at the camera -> SPLAT on "face": JN frozen in an ice cube
    t_face = h(11)
    hk_end = T_OPEN + 0.14
    words(it, [(-0.3, "MINECRAFT"), (h(1), "JUST ADDED"), (h(3), "A ZOMBIE"), (h(5), "THAT THROWS"),
               (h(7), "ICE BALLS"), (h(9), "AT YOUR|FACE!")], hk_end, size=260, exit="pop")
    it.append(It(FROST_BALL, -0.3, h(3), 540, MID, 1.3, enter="pop", exit="none", z=3, sfx="pop"))
    it.append(It(ZOMBIE, h(3), h(5), 540, MID, 1.25, enter="snap", exit="none", z=3, sfx="thud"))
    it.append(It(FROST_BALL, h(5), h(7), 540, MID, 1.25, enter="snap", exit="none", z=3, sfx="sparkle"))
    fly = lambda t: prog(t, h(7), t_face)
    it.append(It(FROST, h(7), t_face, 300, MID, 1.0, enter="snap", exit="none", z=3))
    it.append(It(BALL, h(7), t_face, 540, MID, 0.5, enter="none", exit="none", z=6, sfx="whoosh",
                 path=lambda t: {"x": lerp(520, 560, fly(t)), "y": lerp(MID - 140, MID - 60, fly(t)),
                                 "s": lerp(0.5, 3.4, ease_in(fly(t))), "rot": 6 * fly(t)}))
    it.append(It(JN_FROZEN, t_face, hk_end, 540, MID + 40, 1.3, enter="snap", exit="pop", z=3, sfx="freeze",
                 path=lambda t: {"x": 540 + 14 * math.sin(t * 70) * (t < t_face + 0.35)}))
    pile(it, FLAKE, t_face + 0.05, [(105, 780, -0.3), (975, 820, 0.25), (105, 1680, 0.2), (975, 1660, -0.2)],
         hk_end, s=0.38, dt=0.06, sfx=None)
    # 2 KNOW: the Frostbite -> Deep Freeze, Dec 8 -> literally a zombie -> powder snow -> 22 s -> came back angry
    words(it, [(k_(0), "IT'S CALLED"), (k_(2), "THE FROSTBITE")], k_(4), size=240)
    it.append(It(FROST, k_(1), k_(4), 540, MID, 1.3, enter="pop", exit="none", z=3, sfx="pop"))
    words(it, [(k_(4), "DEEP FREEZE|UPDATE"), (k_(11), "DECEMBER 8")], k_(15), size=240, color="#2F9BFF",
          ink="#0B1E44")
    it.append(It(KEYART, k_(4), k_(11), 540, MID + 40, 1.25, enter="snap", exit="none", z=3, sfx="sparkle"))
    it.append(It(CAL, k_(11), k_(15), 540, MID, 1.6, enter="snap", exit="none", z=3, sfx="ding"))
    words(it, [(k_(15), "LITERALLY|A ZOMBIE"), (k_(19), "SAT IN|POWDER SNOW"), (k_(25), "22 SECONDS")],
          k_(27), size=230)
    it.append(It(ZOMBIE, k_(15), k_(19), 540, MID, 1.25, enter="snap", exit="none", z=3, sfx="pop"))
    sink = lambda t: ease_io(prog(t, k_(19), k_(25)))
    it.append(It(ZOMBIE, k_(19), k_(27), 520, MID - 80, 1.0, enter="snap", exit="none", z=3, bob=0.2,
                 path=lambda t: {"y": MID - 160 + 260 * sink(t)}))
    it.append(It(POWDER, k_(19), k_(27), 540, MID + 300, 1.45, enter="drop", exit="none", z=4, sfx="thud"))
    it.append(It(TIMER, k_(25), k_(27), 860, 760, 0.7, enter="pop", exit="pop", z=5, sfx="tick"))
    title(it, k_(27), T_C0 + 0.14, "CAME BACK|ANGRY", size=250)
    it.append(It(FROST, k_(27), T_C0 + 0.14, 540, MID, 1.35, enter="snap", exit="pop", z=3, sfx="growl",
                 path=lambda t: {"x": 540 + 10 * math.sin(t * 60) * (t < k_(30) + 0.4)}))
    # 3 CAVES (dark): ice caves -> full of icicles -> "the evil part" -> place a torch -> light melts -> FALL on head
    words(it, [(c_(0), "THE NEW|ICE CAVES"), (c_(7), "FULL OF|ICICLES")], c_(10), size=240, color="#FFFFFF",
          ink="#0B1E44")
    it.append(It(CAVE, c_(0), c_(7), 540, MID, 1.05, enter="pop", exit="none", z=3, sfx="pop"))
    it.append(It(ICICLES, c_(7), c_(10), 540, MID, 1.1, enter="snap", exit="none", z=3, sfx="ding"))
    title(it, c_(10), c_(15), "THE EVIL|PART", size=250, color="#FF3B3B", ink="#1A0505")
    it.append(It(JN_EYEROLL, c_(10), c_(15), 540, MID + 60, 1.35, enter="snap", exit="none", z=3, sfx="pop"))
    words(it, [(c_(15), "PLACE A|TORCH"), (c_(20), "LIGHT|MELTS THEM"), (c_(24), "THEY FALL..."),
               (c_(27), "ON YOUR|HEAD!")], T_C1 + 0.14, size=240, color="#FFFFFF", ink="#0B1E44")
    t_fall, t_bonk = c_(25), c_(29)
    it.append(It(ICICLES, c_(15), c_(24), 540, 1010, 0.8, enter="snap", exit="none", z=3, bob=0.3))
    it.append(It(TORCH, c_(17), c_(24), 540, 1520, 0.95, enter="drop", exit="none", z=4, sfx="place"))
    it.append(It(JN_SCARED, c_(24), T_C1 + 0.14, 540, 1450, 1.2, enter="snap", exit="pop", z=3))
    it.append(It(ICICLE, c_(24), t_bonk + 0.05, 540, 820, 1.0, enter="snap", exit="none", z=4,
                 path=lambda t: {"y": lerp(820, 1100, ease_in(prog(t, t_fall, t_bonk)))}))
    it.append(It(BURST, t_bonk, T_C1 + 0.14, 540, 1160, 1.2, enter="pop", exit="pop", z=5, sfx="bonk"))
    # 4 BRITTLE: the floor? brittle ice -> stand on it -> it cracks (stage by stage) -> you fall in
    words(it, [(b_(0), "THE FLOOR?"), (b_(3), "BRITTLE ICE")], b_(5), size=260)
    it.append(It(QMARK, b_(0), b_(3), 540, MID, 1.3, enter="pop", exit="none", z=3, sfx="pop"))
    it.append(It(BRITTLE[0], b_(3), b_(5), 540, MID, 1.5, enter="snap", exit="none", z=3, sfx="thud"))
    stage = lambda t: BRITTLE[min(3, int(t >= b_(8)) + int(t >= b_(11)) + int(t >= b_(13)))]
    t_drop = b_(16)
    it.append(It(stage, b_(5), T_R0 - 0.5, 540, 1500, 1.2, enter="snap", exit="none", z=3,
                 path=lambda t: {"a": 1 - prog(t, t_drop - 0.05, t_drop + 0.1)}))
    it.append(It(JN_SCARED, b_(5), b_(17) + 0.4, 540, 1080, 1.1, enter="drop", exit="none", z=4, bob=0.3,
                 path=lambda t: {"y": 1080 + 1400 * ease_in(prog(t, t_drop, t_drop + 0.45)),
                                 "x": 540 + 6 * math.sin(t * 50) * (b_(12) <= t < t_drop)}))
    words(it, [(b_(5), "STAND ON IT"), (b_(12), "IT CRACKS..."), (b_(14), "YOU FALL IN!")], S("frost") - 0.03,
          size=250)
    # 5 FROST: the Frostbite stands on it all day (no cracks) -> hits you -> FREEZE -> slow (snail) -> barely jump
    words(it, [(f_(0), "BUT THE|FROSTBITE"), (f_(7), "ALL DAY")], f_(9), size=240)
    it.append(It(BRITTLE[0], S("frost"), f_(9), 540, 1560, 1.1, enter="snap", exit="none", z=3))
    it.append(It(FROST, S("frost"), f_(9), 540, 1060, 1.0, enter="drop", exit="none", z=4, sfx="thud"))
    it.append(It(CHECK, f_(7), f_(9), 930, 1000, 0.75, enter="pop", exit="pop", z=5, sfx="ding"))
    words(it, [(f_(9), "WHEN IT|HITS YOU"), (f_(14), "FREEZE!"), (f_(16), "SLOW DOWN"), (f_(19), "BARELY|JUMP")],
          S("rant") - 0.03, size=250, color="#2F9BFF", ink="#0B1E44")
    it.append(It(FROST, f_(9), f_(14), 320, MID, 1.0, enter="snap", exit="none", z=3, sfx="whoosh",
                 path=lambda t: {"x": 320 + 120 * back_out(prog(t, f_(12) - 0.1, f_(12) + 0.15), 2)}))
    it.append(It(JN_SHOCK, f_(9), f_(14), 820, MID + 60, 0.95, enter="snap", exit="none", z=3,
                 path=lambda t: {"x": 820 + 40 * ease_out(prog(t, f_(12), f_(12) + 0.15))}))
    it.append(It(JN_FROZEN, f_(14), f_(16), 540, MID + 40, 1.25, enter="snap", exit="none", z=3, sfx="freeze"))
    it.append(It(JN_COLD, f_(16), S("rant") - 0.03, 540, MID + 60, 1.25, enter="snap", exit="none", z=3,
                 path=lambda t: {"y": MID + 60 - 40 * abs(math.sin(t * 6)) * (t >= f_(21))}))
    it.append(It(SNAIL, f_(16), f_(19), 540, 1700, 0.75, enter="slide_l", exit="pop", z=5, sfx="whoosh"))
    # 6 RANT (red): some throw ice balls -> from 16 blocks -> SIXTEEN! (ice balls pile in, JN rages)
    words(it, [(r_(1), "SOME OF THEM|THROW ICE BALLS"), (r_(7), "FROM..."), (r_(8), "16 BLOCKS"),
               (r_(11), "SIXTEEN!")], T_R1 + 0.14, size=230, color="#FFFFFF", ink="#2A0A0A")
    it.append(It(FROST_BALL, r_(0), r_(11), 230, 1220, 0.85, enter="slide_l", exit="none", z=3, sfx="whoosh"))
    it.append(It(JN_SCARED, r_(0), r_(11), 900, 1260, 0.85, enter="slide_r", exit="none", z=3))
    it.append(It(RULER, r_(8), r_(11), 540, 1620, 1.1, enter="pop", exit="none", z=4, sfx="tick"))
    it.append(It(JN_MAD, r_(11), T_R1 + 0.14, 540, MID + 80, 1.45, enter="snap", exit="pop", z=3, bob=0,
                 path=lambda t: {"x": 540 + 12 * math.sin(t * 60)}))
    pile(it, BALL, r_(11) + 0.05, [(120, 760, 0), (960, 760, 0), (120, 1700, 0), (960, 1700, 0)],
         T_R1 + 0.14, s=0.55, dt=0.07)
    # 7 FIX: the fix? leather armor -> the worst armor (tier list F) -> or... just be on fire (JN smug in flames)
    words(it, [(x_(0), "THE FIX?"), (x_(2), "LEATHER|ARMOR")], x_(4), size=260)
    it.append(It(QMARK, x_(0), x_(2), 540, MID, 1.3, enter="pop", exit="none", z=3, sfx="pop"))
    it.append(It(TUNIC, x_(2), x_(4), 540, MID, 1.6, enter="snap", exit="none", z=3, sfx="thud"))
    title(it, x_(4), x_(11), "THE WORST|ARMOR", size=250)
    it.append(It(TIER, x_(4), x_(11), 540, MID, 1.25, enter="snap", exit="none", z=3, sfx="pop"))
    words(it, [(x_(11), "OR..."), (x_(14), "JUST BE|ON FIRE")], S("end") - 0.03, size=260, color="#FF8A2B",
          ink="#2A0A0A")
    it.append(It(JN_SMUG, x_(11), S("end") - 0.03, 540, MID + 40, 1.35, enter="snap", exit="none", z=4))
    it.append(It(FIRE, x_(14), S("end") - 0.03, 540, MID + 230, 1.25, enter="pop", exit="none", z=3, sfx="fire"))
    # 8 END: now you know -> bring leather -> torches away from icicles -> hit like before it finds you -> loop
    words(it, [(e_(2), "NOW YOU|KNOW"), (e_(5), "BRING|LEATHER"), (e_(7), "NO TORCHES|UNDER ICICLES")], e_(15),
          size=230)
    it.append(It(JN_POINT, S("end"), e_(5), 540, MID + 60, 1.35, enter="snap", exit="none", z=3))
    it.append(It(TUNIC, e_(5), e_(7), 540, MID, 1.4, enter="snap", exit="none", z=3, sfx="pop"))
    it.append(It(ICICLES, e_(7), e_(15), 540, 960, 0.75, enter="snap", exit="none", z=3, bob=0.3))
    it.append(It(TORCH, e_(9), e_(15), 540, 1500, 0.75, enter="pop", exit="none", z=4, sfx="pop"))
    it.append(It(XMARK, e_(11), e_(15), 540, 1440, 1.0, enter="pop", exit="none", z=5, sfx="buzz"))
    t_liked = e_(19)
    t_end = T_LOOP + 0.05
    words(it, [(e_(15), "HIT LIKE"), (e_(17), "BEFORE IT|FINDS YOU")], t_end, size=250, exit="pop")
    it.append(It(lambda t: LIKED if t >= t_liked else LIKE, e_(15), t_end, 540, 980, 1.3, -0.03,
                 enter="snap", exit="pop", z=3, sfx="thud",
                 path=lambda t: {"s": 1.3 * (1 + 0.1 * back_out(prog(t, t_liked, t_liked + 0.25), 3) *
                                              (1 - prog(t, t_liked + 0.25, t_liked + 0.5)))}))
    it.append(It(FROST, e_(17), t_end, 900, 1520, 0.75, enter="slide_r", exit="slide_r", z=4, sfx="growl"))
    it.append(It(JN_HAPPY, t_liked, t_end, 250, 1540, 0.95, enter="slide_l", exit="slide_l", z=4))
    it.append(It(FROST_BALL, t_end, DUR + 1, 540, MID, 1.3, enter="pop", exit="none", z=3))
    # no empty frames between main pictures: the old one holds (hard cut) until the new one has popped in
    mains = sorted([i for i in it if i.z == 3], key=lambda i: i.t0)
    for a_ in mains:
        if a_.exit != "pop":
            continue
        nxt = [b2 for b2 in mains if b2 is not a_ and a_.t1 - 0.4 <= b2.t0 <= a_.t1 + 0.4]
        if nxt:
            b0 = min(nxt, key=lambda b2: b2.t0)
            a_.t1, a_.exit = b0.t0, "none"
            if b0.enter == "pop":
                b0.enter = "snap"
    it.sort(key=lambda i: i.z)
    return it


ITEMS = build_items()
CUTS = sorted({S(l) for l in LN} | {round(i.t0, 2) for i in ITEMS if i.z == 3 and i.t0 > 0})
_h, _c, _b, _r, _f = (lambda i: w("hook", i)), (lambda i: w("caves", i)), (lambda i: w("brittle", i)), \
    (lambda i: w("rant", i)), (lambda i: w("frost", i))
PUNCHES = [(0.03, 0.06), (_h(11), 0.12), (w("know", 27), 0.08), (_c(29), 0.12), (_b(16), 0.08),
           (_f(14), 0.1), (_r(11), 0.12), (w("fix", 14), 0.08), (w("end", 19), 0.07)]
SHAKES = [(_h(11), 0.4, 30), (w("know", 27), 0.3, 16), (_c(29), 0.45, 30), (_b(16), 0.3, 18), (_f(12), 0.25, 16),
          (_r(11), 0.6, 34)]
EXTRA_SFX = [("whoosh", 0.0), ("splat", _h(11)), ("rip", T_OPEN), ("rip", T_C0), ("crack", _b(12)),
             ("crack", _b(13)), ("fall", _b(16)), ("rip", T_C1), ("punch", _f(12)), ("rip", T_R0), ("boom", _r(11)),
             ("rip", T_R1), ("xp", w("end", 19)), ("rip", T_LOOP)]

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
    """Our restless camera: every shot pushes in, drifts and turns a little; zoom punches on the hits."""
    idx = sum(1 for c in CUTS if c <= t)
    t0 = CUTS[idx - 1] if idx else 0.0
    t1 = CUTS[idx] if idx < len(CUTS) else DUR
    u = (t - t0) / max(0.5, t1 - t0)
    sg = 1 if idx % 2 else -1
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
