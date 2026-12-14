"""Shot list + frame renderer for the "We Split the Whole Earth" short (1080x1920, 30 fps).

Our style: every phrase lands as a big title, a new picture on (almost) every phrase, things pile up one by
one, Just Needy reacts, and the last "and" loops back to the hook. Pictures are REAL photos cut out along
their silhouette (assets/img/earth, sources + licences in SOURCES.txt). Beats are keyed to narration words
(build/earth_share/timing.json).

usage: python -m episodes.earth_share.render still 3.2 [5.0 ...]
       python -m episodes.earth_share.render sheet
       python -m episodes.earth_share.render video
"""
import json
import math
import os
import random
import subprocess
import sys

import numpy as np
from PIL import Image
import cairo

from cinecode.core import hexc, src
from cinecode.core import back_out, ease_in, ease_io, ease_out, lerp, noise1, prog, smooth
from episodes.ancestry_en.people import Expr
from episodes.first_emoji import art as F
from episodes.jeans_pocket import art as A
from episodes.minecraft_size import art as M
from episodes.astra_game import art as X  # star / helper shapes only

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUILD = os.path.join(ROOT, "build", "earth_share")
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
def T(txt, size=150, color="#FF0000", ink="#111111", tilt=0.0):
    return A.text_sticker(txt, size, color, ink, tilt)


def ST(key, w_, h_, fn):
    return A.sticker(("es",) + (key if isinstance(key, tuple) else (key,)), w_, h_, fn)


IMG = os.path.join(ROOT, "assets", "img", "earth")


def PH(key, fname, width, border=13, flip=False):
    """Real photo cut-out as a die-cut sticker."""
    path = os.path.join(IMG, fname)
    if flip:
        out = os.path.join(BUILD, "flip_" + fname)
        Image.open(path).transpose(Image.FLIP_LEFT_RIGHT).save(out)
        path = out
    return F.photo_color(("es", key), path, width=width, border=border)


EARTH = PH("earth", "earth_as17-148-22727.png", 760, 14)
ANT = PH("ant", "ant_284616165.png", 520, 10)
ANT_S = PH("ant_s", "ant_284616165.png", 300, 2)      # swarm ant (thin border so it stays an ant)
TREE = PH("tree", "acacia_624175037.png", 520)
TREE_S = PH("tree_s", "acacia_624175037.png", 190, 7)
COIN = PH("coin", "coin_met247144.png", 520, 12)
COIN_S = PH("coin_s", "coin_met247144.png", 150, 6)
ROOSTER = PH("rooster", "rooster_356160890.png", 330)
HENS = PH("hens", "hen_319743857.png", 330)
BIRDS = [PH("card1", "cardinal_174841378.png", 250), PH("robin", "robin_741505389.png", 230),
         PH("jay", "bluejay_603805377.png", 250), PH("finch", "goldfinch_12533322.png", 240),
         PH("card2", "cardinal_644694259.png", 260, flip=True), PH("robin2", "robin_741505389.png", 210, flip=True)]


def _wedges(n=8, width=760):
    """The Earth photo cut into n pie slices: [(sticker, dx, dy, mid_angle)], offsets from the Earth's centre."""
    im = Image.open(os.path.join(IMG, "earth_as17-148-22727.png")).convert("RGBA")
    k = width / im.width
    im = im.resize((width, int(im.height * k)), Image.LANCZOS)
    w_, h_ = im.size
    Y, Xg = np.mgrid[:h_, :w_]
    ang = (np.arctan2(Y - h_ / 2, Xg - w_ / 2) + 2 * np.pi + np.pi / 2) % (2 * np.pi)
    out = []
    base = np.asarray(im)
    for q in range(n):
        m = (ang >= q * 2 * np.pi / n) & (ang < (q + 1) * 2 * np.pi / n)
        arr = base.copy()
        arr[..., 3] = np.where(m, arr[..., 3], 0)
        piece = Image.fromarray(arr)
        bb = piece.getchannel("A").getbbox()
        piece = piece.crop(bb)
        f = os.path.join(BUILD, f"wedge{q}.png")
        piece.save(f)
        st = F.photo_color(("es", "wedge", q), f, width=piece.width, border=9)
        mid = (q + 0.5) * 2 * np.pi / n - np.pi / 2
        out.append((st, (bb[0] + bb[2]) / 2 - w_ / 2, (bb[1] + bb[3]) / 2 - h_ / 2, mid))
    return out


WEDGES = _wedges()
WEDGE_ONE = WEDGES[1][0]


def _pitch(c, w_=420, h_=640):
    """A soccer pitch (top view, mowing stripes, white lines)."""
    for k in range(8):
        c.rectangle(-w_ / 2, -h_ / 2 + k * h_ / 8, w_, h_ / 8 + 0.5)
        src(c, hexc("#3FAE4A" if k % 2 else "#4CC257"))
        c.fill()
    lw = 7
    c.set_source_rgb(1, 1, 1)
    c.set_line_width(lw)
    c.rectangle(-w_ / 2 + 18, -h_ / 2 + 18, w_ - 36, h_ - 36)
    c.move_to(-w_ / 2 + 18, 0)
    c.line_to(w_ / 2 - 18, 0)
    c.stroke()
    c.arc(0, 0, 56, 0, 2 * math.pi)
    c.stroke()
    for sg in (-1, 1):
        c.rectangle(-110, sg * (h_ / 2 - 18) - (0 if sg < 0 else 100), 220, 100)
        c.stroke()
        c.rectangle(-50, sg * (h_ / 2 - 18) - (0 if sg < 0 else 40), 100, 40)
        c.stroke()
    c.rectangle(-w_ / 2, -h_ / 2, w_, h_)
    src(c, A.INK2)
    c.set_line_width(8)
    c.stroke()


def _pitches(c):
    """2.5 pitches side by side (the last one cut in half)."""
    for k, x in enumerate((-430, 0)):
        c.save()
        c.translate(x, 0)
        _pitch(c)
        c.restore()
    c.save()
    c.translate(320, 160)
    c.rectangle(-210, -160, 420, 320)
    c.clip()
    _pitch(c)
    c.restore()
    c.rectangle(110, 0, 420, 320)
    src(c, A.INK2)
    c.set_line_width(8)
    c.stroke()


PITCH = ST("pitch", 440, 660, _pitch)
PITCHES = ST("pitches", 1100, 660, lambda c: (c.translate(55, 0), _pitches(c)))


def _star_glow(c, r=70):
    g = cairo.RadialGradient(0, 0, 4, 0, 0, r * 1.6)
    g.add_color_stop_rgba(0, 1, 0.97, 0.75, 0.9)
    g.add_color_stop_rgba(1, 1, 0.9, 0.5, 0)
    c.set_source(g)
    c.arc(0, 0, r * 1.6, 0, 2 * math.pi)
    c.fill()
    X._star(c, 0, 0, r, hexc("#FFE24A"))


STAR = ST("star", 230, 230, _star_glow)
QMARK = A.sticker("qmark", 320, 320, F.draw_question)
LIKE = A.sticker("like0", 560, 280, lambda c: M.draw_like_button(c))
LIKED = A.sticker("liked", 560, 280, lambda c: M.draw_like_button(c, liked=True))


def _tag(txt, color="#FFFFFF", ink="#111111", size=80):
    return A.text_sticker(txt, size, color, ink, 0.0)


L = A.Look

def _mouth_track():
    import numpy as np
    from cinecode import tts
    v = tts.read_wav(os.path.join(BUILD, "voice.wav"))
    hop = tts.SR // FPS
    n = len(v) // hop + 2
    v = np.pad(v, (0, n * hop - len(v)))
    rms = np.sqrt((v[: n * hop].reshape(n, hop) ** 2).mean(axis=1) + 1e-12)
    if not (rms > 1e-3).any():  # preview timing (silent track): mouth closed
        return np.zeros(n, int)
    ref = np.percentile(rms[rms > 1e-3], 90)
    lv = rms / ref
    out = np.where(lv > 0.55, 2, np.where(lv > 0.16, 1, 0))
    for i in range(3, n):
        if out[i] == 2 and out[i - 1] == 2 and out[i - 2] == 2 and out[i - 3] == 2:
            out[i] = 1
    return out


MOUTH = _mouth_track()




def JN(pose, look, talk=True):
    """Just Needy, lip-flapping with the voice."""
    cache = {}

    def get(t):
        i = int(t * FPS)
        m = (int(MOUTH[i]) if 0 <= i < len(MOUTH) else 0) if talk else 0
        if m not in cache:
            cache[m] = F.jn_sticker(pose, look.talking(m) if m else look)
        return cache[m]
    return get


JN_HAPPY = JN("shrug", L(Expr(look=(0.0, -0.2), mouth="grin"), tilt=0.06))
JN_HOLD = JN("hold", L(Expr(look=(0.5, -0.3), mouth="grin")))
JN_SCREAM = JN("angry", L(Expr(look=(0.0, 0.0), mouth="o"), eyes="shock", sweat=True), talk=False)
JN_CALM = JN("wave", L(Expr(look=(0.3, -0.2), mouth="smile")))
JN_PROUD = JN("point", L(Expr(look=(0.6, -0.4), mouth="grin"), tilt=-0.05))
JN_LOVE = JN("shrug", L(Expr(look=(0.0, -0.5), brows=0.6, mouth="smile"), eyes="squint", tilt=0.1))
JN_GREEDY = JN("think", L(Expr(look=(0.6, -0.3), mouth="grin"), eyes="squint"))
JN_DEAD = JN("slump", L(Expr(look=(0.0, 0.3), mouth="flat"), eyes="squint"))
JN_SCARED = JN("shrug", L(Expr(look=(-0.6, 0.2), mouth="flat"), eyes="shock", sweat=True, tilt=0.1))
JN_TINY = JN("slump", L(Expr(look=(0.5, 0.4), mouth="o"), eyes="shock", sweat=True), talk=False)
JN_UP = JN("shrug", L(Expr(look=(0.0, -1.0), brows=0.8, mouth="o")))
JN_WOW = JN("shrug", L(Expr(look=(0.2, -0.8), brows=0.9, mouth="grin"), tilt=0.08))
JN_POINT = JN("point", L(Expr(look=(0.6, -0.3), mouth="smile")))
JN_RUN = JN("shrug", L(Expr(look=(0.7, 0.1), mouth="o"), eyes="shock", sweat=True, tilt=-0.12))


def _overlay(key, draw):
    """Full-frame overlay (no sticker border), placed at the frame centre."""
    sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1080, 1920)
    draw(cairo.Context(sf))
    return (sf, 540, 960, 1.0)


FLASH = _overlay("flash", lambda c: (c.set_source_rgba(1, 1, 1, 0.85), c.paint()))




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
SPACE_TOP, SPACE_BOT = (0.08, 0.1, 0.3), (0.02, 0.02, 0.1)
T_LAND = S("land") - 0.1
T_G0, T_G1 = S("gold") - 0.1, S("ants") - 0.1
T_A1 = S("stars") - 0.1
T_S1 = S("end") - 0.1
T_LOOP = WD("end", "and", 1) - 0.2
COLOR_SEGS = [(T_G0, T_G1, (1.0, 0.82, 0.3), (0.93, 0.55, 0.08)),          # gold
              (T_G1, T_A1, (0.93, 0.6, 0.32), (0.62, 0.33, 0.13))]         # ants: warm, bright soil
PHOTO_SEG = (T_A1, T_S1)  # the real Milky Way photo behind the stars line

MID = 1160
T_BURST = 0.5  # the whole Earth is on screen for half a second, then it bursts into slices


def ant_path(seed, t0, t1, mode="cross", target=(540, MID)):
    """One crawling ant. cross: walks across the frame; swarm: from an edge towards `target`."""
    rnd = random.Random(seed)
    if mode == "cross":
        y0, y1 = rnd.uniform(300, 1750), rnd.uniform(300, 1750)
        x0, x1 = (-150, 1230) if seed % 2 else (1230, -150)
    else:
        a = rnd.uniform(0, 2 * math.pi)
        x0, y0 = 540 + 1300 * math.cos(a), 960 + 1300 * math.sin(a)
        r = rnd.uniform(160, 430)
        b = rnd.uniform(0, 2 * math.pi)
        x1, y1 = target[0] + r * math.cos(b), target[1] + 0.9 * r * math.sin(b)
    dur = rnd.uniform(0.9, 1.6)
    wob = rnd.uniform(0, 6)
    ang = math.atan2(y1 - y0, x1 - x0)

    def p(t):
        u = min(1.0, (t - t0) / dur)
        if mode != "cross":
            u = ease_out(u)
        x = lerp(x0, x1, u) + 14 * math.sin(t * 13 + wob) * (1 - u if mode != "cross" else 1)
        y = lerp(y0, y1, u) + 14 * math.cos(t * 11 + wob) * (1 - u if mode != "cross" else 1)
        jig = 0.15 * math.sin(t * 25 + wob)
        return {"x": x, "y": y, "rot": ang + jig + (math.pi if x1 < x0 else 0) * 0, "sx": -1 if x1 < x0 else 1}
    return p


def swarm(it, n, t0, t1, mode="swarm", target=(540, MID), z=6, scale=(0.32, 0.5), seed=0, dt=0.03):
    for k in range(n):
        rnd = random.Random(seed * 1000 + k)
        s = rnd.uniform(*scale)
        st0 = t0 + k * dt
        it.append(It(ANT_S, st0, t1, 0, 0, s, enter="none", exit="fade", z=z, bob=0,
                     path=ant_path(seed * 1000 + k, st0, t1, mode, target)))


def build_items():
    it = []
    h, l_, r_, g_, a_, s_, e_ = [(lambda wd, n=0, l=l: WD(l, wd, n)) for l in
                                 ("hook", "land", "trees", "gold", "ants", "stars", "end")]
    # 1 HOOK. Frame 0: the Earth, already being sliced (bright cut lines), the slices burst apart on "split",
    #   8 billion people, "you got..." (Just Needy happily holds his slice) -> 2.5 MILLION ANTS swarm him.
    t_split, t_eight, t_and, t_two = h("split"), h("eight"), h("and"), h("two")
    t_ants = h("ANTS")
    words(it, [(T_BURST, "WE SPLIT|THE WHOLE EARTH!"), (h("between"), "BETWEEN"), (t_eight, "8 BILLION|PEOPLE"),
               (t_and, "AND YOU|GOT..."), (t_two, "2.5 MILLION"), (h("MILLION") + 0.05, "2.5 MILLION|ANTS!")],
          T_LAND - 0.02, size=240, exit="pop")
    # frame 0 = the explosion: the slices are blown apart (big kick that settles), then split further on "split"
    kick = lambda t: 1.4 * math.exp(-max(0.0, t - T_BURST) / 0.18) if T_BURST <= t < T_BURST + 0.9 else 0.0
    # the slices only ever move outwards (fast at frame 0, then slowing), a second push on "eight billion"
    spread = lambda t: (0.35 + 0.9 * ease_out(prog(t, T_BURST - 0.02, T_BURST + 0.6))
                        + 0.3 * ease_io(prog(t, t_eight, t_and)))
    for q, (st, dx, dy, mid) in enumerate(WEDGES):
        def pth(t, dx=dx, dy=dy, mid=mid, q=q):
            k = spread(t)
            return {"x": 540 + dx + math.cos(mid) * 120 * k, "y": MID + dy + math.sin(mid) * 120 * k,
                    "rot": 0.15 * k * (1 if q % 2 else -1) + 0.4 * t + 0.6 * kick(t) * (1 if q % 2 else -1)}
        it.append(It(st, T_BURST, t_and, 540, MID, 1.0, enter="none", exit="none", z=3, bob=0, path=pth))
    # frame 0: the whole planet, rumbling harder and harder for half a second, then BOOM
    rumble = lambda t: 10 * prog(t, 0.15, T_BURST) ** 2
    it.append(It(EARTH, -0.3, T_BURST, 540, MID, 1.0, enter="none", exit="none", z=3, bob=0,
                 path=lambda t: {"x": 540 + rumble(t) * math.sin(t * 95), "y": MID + rumble(t) * math.cos(t * 83),
                                 "s": 1.0 + 0.05 * prog(t, 0, T_BURST), "rot": 0.4 * t}))
    tb = T_BURST
    it.append(It(FLASH, tb, tb + 0.2, 540, 960, 1.0, enter="none", exit="none", z=9, bob=0,
                 path=lambda t: {"a": 0.75 * (1 - prog(t, tb + 0.02, tb + 0.2))}))
    it.append(It(JN_HOLD, t_and, t_two, 470, MID + 120, 1.15, enter="pop", exit="none", z=3, sfx="pop"))
    it.append(It(WEDGE_ONE, t_and, t_two, 760, MID - 140, 0.75, enter="pop", exit="none", z=4, sfx="sparkle"))
    it.append(It(JN_SCREAM, t_two, T_LAND + 0.14, 540, MID + 150, 1.15, enter="snap", exit="pop", z=3,
                 path=lambda t: {"x": 540 + 18 * math.sin(t * 80) * (t >= t_ants - 0.1)}))
    swarm(it, 46, t_two + 0.1, T_LAND + 0.2, target=(540, MID + 120), seed=1, dt=0.025)
    # 2 LAND (paper): calm down, the good stuff, YOUR LAND -> 2.5 soccer fields (18,000 m2)
    words(it, [(l_("Okay"), "OKAY, OKAY"), (l_("theres"), "THERE'S GOOD|STUFF TOO!"), (l_("Your"), "YOUR LAND?"),
               (l_("About"), "2.5 SOCCER|FIELDS!")], S("trees") - 0.05, size=240)
    it.append(It(JN_CALM, l_("Okay"), l_("theres"), 540, MID + 120, 1.2, enter="snap", exit="none", z=3))
    goods = [(TREE, 270, 1000, 0.55, -0.1), (COIN, 800, 960, 0.42, 0.1), (BIRDS[1], 260, 1520, 0.8, -0.1),
             (STAR, 820, 1480, 0.9, 0.2)]
    it.append(It(JN_HAPPY, l_("theres"), l_("Your"), 540, MID + 130, 0.9, enter="snap", exit="none", z=3))
    for k, (st, x, y, s, r) in enumerate(goods):
        it.append(It(st, l_("theres") + 0.1 + 0.1 * k, l_("Your"), x, y, s, r, enter="pop", exit="pop", z=4,
                     sfx=f"pop{k + 1}"))
    it.append(It(WEDGE_ONE, l_("Your"), l_("About"), 540, MID, 1.6, enter="snap", exit="none", z=3, sfx="whoosh"))
    t_tr = S("trees")
    it.append(It(PITCHES, l_("About"), r_("your"), 540, MID - 40, 0.84, enter="drop", exit="none", z=2, bob=0.3,
                 sfx="thud"))
    it.append(It(_tag("~18,000 m²", "#FFFFFF", "#111111", 70), l_("About") + 0.3, t_tr - 0.05, 540, MID + 380, 1.0,
                 enter="pop", exit="pop", z=5, sfx="pop2"))
    it.append(It(JN_PROUD, l_("About") + 0.15, t_tr - 0.05, 860, 1560, 0.65, enter="slide_r", exit="slide_r", z=6))
    # 3 TREES: trees pop onto the pitches one by one -> little forest + JN -> 6 wild birds fly in -> 3 chickens
    words(it, [(r_("On"), "ON IT..."), (r_("around"), "370 TREES"), (r_("your"), "YOUR OWN|LITTLE FOREST"),
               (r_("six"), "6 WILD BIRDS"), (r_("three", 1), "AND 3|CHICKENS!")], S("gold") - 0.05, size=240)
    spots = [(x, y) for y in (930, 1060, 1190, 1320) for x in (140, 290, 440, 590, 740, 890)]
    rnd = random.Random(3)
    rnd.shuffle(spots)
    for k, (x, y) in enumerate(spots):
        t0 = r_("around") + 0.035 * k
        it.append(It(TREE_S, t0, S("gold") - 0.05, x + rnd.uniform(-25, 25), y + rnd.uniform(-20, 20),
                     rnd.uniform(0.8, 1.05), enter="pop", exit="pop", z=4 + y / 2000, bob=0.2,
                     sfx=f"pop{min(7, 1 + k % 7)}" if k % 3 == 0 else None))
    it.append(It(PITCHES, r_("your"), S("gold") - 0.05, 540, MID - 40, 0.84, enter="none", exit="pop", z=2, bob=0.3))
    it.append(It(JN_LOVE, r_("your"), S("gold") - 0.05, 540, 1540, 0.8, enter="drop", exit="pop", z=6, sfx="thud"))
    bird_spots = [(200, 820, -0.1), (880, 840, 0.1), (330, 760, 0.05), (720, 760, -0.05), (110, 1000, 0), (980, 1020, 0)]
    for k, (st, (x, y, r)) in enumerate(zip(BIRDS, bird_spots)):
        t0 = r_("six") + 0.09 * k
        side = -1 if x < 540 else 1
        fly = lambda t, t0=t0, x=x, y=y, side=side: {
            "x": x + side * 900 * (1 - ease_out(prog(t, t0, t0 + 0.45))),
            "y": y - 500 * (1 - ease_out(prog(t, t0, t0 + 0.45))) + 30 * math.sin(t * 5 + x)}
        it.append(It(st, t0, S("gold") - 0.05, x, y, 0.85, r, enter="none", exit="pop", z=7, path=fly,
                     sfx="chirp" if k % 2 == 0 else None))
    it.append(It(ROOSTER, r_("three", 1), S("gold") - 0.05, 230, 1450, 0.9, enter="drop", exit="pop", z=7, sfx="thud"))
    it.append(It(HENS, r_("chickens"), S("gold") - 0.05, 850, 1470, 0.9, enter="drop", exit="pop", z=7, sfx="boing"))
    # 4 GOLD (gold sheet): one shiny coin -> all the gold ever mined (a mountain) -> split up -> 27 grams ->
    #   less than one coin (JN deadpan)
    words(it, [(g_("And"), "AND GOLD?"), (g_("All"), "ALL THE GOLD|EVER MINED"), (g_("split"), "SPLIT UP..."),
               (g_("about"), "27 GRAMS"), (g_("Less"), "LESS THAN|ONE COIN.")], T_G1 + 0.14, size=240,
          color="#FFFFFF", ink="#6B3A00")
    it.append(It(COIN, g_("And"), g_("All"), 540, MID, 1.3, enter="pop", exit="none", z=3, sfx="ding",
                 path=lambda t: {"rot": 0.12 * math.sin(t * 4)}))
    it.append(It(JN_GREEDY, g_("And") + 0.15, g_("split"), 850, 1600, 0.6, enter="slide_r", exit="slide_r", z=6))
    pile_spots = []
    rnd = random.Random(9)
    for row in range(7):
        for k in range(7 - row):
            pile_spots.append((540 + (k - (6 - row) / 2) * 120 + rnd.uniform(-15, 15), 1500 - row * 85, rnd.uniform(-0.6, 0.6)))
    t_all, t_spl = g_("All"), g_("split")
    shrink = lambda t: 1 - ease_in(prog(t, t_spl + 0.05, t_spl + 0.55))
    for k, (x, y, r) in enumerate(pile_spots):
        it.append(It(COIN_S, t_all + 0.02 * k, g_("about"), x, y, 1.0, r, enter="drop", exit="none", z=4 + k * 0.001,
                     bob=0.2, sfx="coin" if k % 6 == 0 else None, ein=0.22,
                     path=lambda t, x=x, y=y: {"x": lerp(540, x, shrink(t)), "y": lerp(1300, y, shrink(t)),
                                               "s": 0.3 + 0.7 * shrink(t)}))
    it.append(It(_tag("~220,000 TONNES", "#FFFFFF", "#6B3A00", 70), t_all + 0.3, t_spl, 540, 870, 1.0,
                 enter="pop", exit="pop", z=8, sfx="pop3"))
    it.append(It(_tag("÷ 8 BILLION", "#FFFFFF", "#6B3A00", 110), t_spl + 0.1, g_("about"), 540, 900, 1.0,
                 enter="pop", exit="pop", z=8, sfx="pop4"))
    it.append(It(JN_HOLD, g_("about"), g_("Less"), 440, MID + 130, 1.15, enter="snap", exit="none", z=3))
    it.append(It(COIN_S, g_("about"), g_("Less"), 790, MID - 90, 1.1, enter="pop", exit="none", z=4, sfx="ding"))
    it.append(It(JN_DEAD, g_("Less"), T_G1 + 0.14, 540, MID + 140, 1.15, enter="snap", exit="pop", z=3, sfx="boing"))
    it.append(It(COIN_S, g_("Less"), T_G1 + 0.14, 780, MID + 90, 0.55, enter="pop", exit="pop", z=4))
    # 5 ANTS (warm soil), fast: the giant ant slams in -> lunges -> runs off as the counter races to 2,500,000
    #   while ants pour in from every side -> Just Needy panics -> they swarm all over him.
    t_but, t_ant, t_two, t_mil = a_("But"), a_("ants"), a_("Two"), a_("million")
    t_per, t_they = a_("Per"), a_("Theyre")
    cnt_t0, cnt_t1 = t_two, t_mil + 0.25
    n_cnt = max(6, int((cnt_t1 - cnt_t0) / 0.07))
    seq = [(t_but, "BUT... THE ANTS!")]
    for k in range(n_cnt):
        u = (k + 1) / n_cnt
        v = 2_500_000 if k == n_cnt - 1 else int(2_500_000 * u ** 2.2 / 1000 + 1) * 1000
        seq.append((cnt_t0 + k * (cnt_t1 - cnt_t0) / n_cnt, f"{v:,}"))
    seq += [(t_per, "PER|PERSON!"), (t_they, "THEY'RE|YOURS NOW!")]
    words(it, seq, T_A1 + 0.14, size=220, color="#FFFFFF", ink="#2A0E00")

    def giant(t):
        x = lerp(1500, 560, ease_out(prog(t, T_G1, T_G1 + 0.28)))
        x = lerp(x, -800, ease_in(prog(t, t_two + 0.15, t_two + 0.55)))
        lunge = 0.35 * math.exp(-max(0.0, t - t_ant) / 0.2) if t >= t_ant else 0.0
        return {"x": x + 10 * math.sin(t * 47), "y": MID + 18 * math.sin(t * 31), "s": 1.55 + lunge,
                "rot": 0.06 * math.sin(t * 40), "sx": -1}
    it.append(It(ANT, T_G1, t_two + 0.55, 540, MID, 1.55, enter="none", exit="none", z=3, bob=0, path=giant))
    swarm(it, 70, t_two, t_per + 0.2, mode="cross", z=4, scale=(0.3, 0.55), seed=2, dt=0.012)

    def panic(t):
        k = 1.0 + 1.6 * prog(t, t_they, t_they + 0.5)
        return {"x": 540 + 14 * k * math.sin(t * 60), "y": MID + 120 + 8 * k * math.cos(t * 53),
                "rot": 0.05 * k * math.sin(t * 37)}
    it.append(It(JN_RUN, t_per, T_A1 + 0.14, 540, MID + 120, 0.95, enter="pop", exit="pop", z=5, sfx="pop", path=panic))
    swarm(it, 45, t_per + 0.05, T_A1 + 0.14, target=(540, MID + 120), z=6, scale=(0.28, 0.42), seed=5, dt=0.02)
    swarm(it, 90, t_they, T_A1 + 0.14, target=(540, MID + 100), z=6, scale=(0.3, 0.48), seed=3, dt=0.006)
    # 6 STARS (Milky Way photo): look up -> the Milky Way (100-400 billion stars) -> 12 stars fly to JN -> just for you
    words(it, [(s_("Okay"), "LOOK UP."), (s_("Even"), "THE MILKY WAY"), (s_("at"), "AT LEAST|12 STARS"),
               (s_("just"), "JUST FOR YOU")], T_S1 + 0.14, size=230, color="#FFFFFF", ink="#1B1450")
    it.append(It(JN_UP, s_("Okay"), s_("at"), 540, 1500, 1.0, enter="slide_d", exit="none", z=3))
    it.append(It(_tag("100-400 BILLION STARS", "#FFFFFF", "#1B1450", 60), s_("Even") + 0.25, s_("at"), 540, 720,
                 1.0, enter="pop", exit="pop", z=8, sfx="sparkle"))
    it.append(It(JN_WOW, s_("at"), T_S1 + 0.14, 540, 1500, 1.0, enter="snap", exit="pop", z=3))
    ring = [(540 + 380 * math.cos(a), 1080 + 300 * math.sin(a)) for a in [math.pi * (1.05 + k * 0.9 / 11) for k in range(12)]]
    for k, (x, y) in enumerate(ring):
        t0 = s_("twelve") - 0.15 + 0.06 * k
        fl = lambda t, t0=t0, x=x, y=y: {"x": lerp(540 + (x - 540) * 0.2, x, ease_out(prog(t, t0, t0 + 0.4))),
                                         "y": lerp(520, y, ease_out(prog(t, t0, t0 + 0.4))),
                                         "s": 0.55 + 0.06 * math.sin(t * 6 + k), "rot": 0.3 * math.sin(t * 2 + k)}
        it.append(It(STAR, t0, T_S1 + 0.14, x, y, 0.55, enter="none", exit="pop", z=5, path=fl,
                     sfx="sparkle" if k % 3 == 0 else None))
    # 7 END: which would you keep? (everything around JN) -> tell me -> like -> the ants come -> "and" -> Earth
    words(it, [(e_("So"), "WHICH WOULD|YOU KEEP?"), (e_("Tell"), "TELL ME!"), (e_("hit"), "HIT LIKE"),
               (e_("before"), "BEFORE THE|ANTS FIND YOU")], T_LOOP + 0.05, size=230, exit="pop")
    it.append(It(JN_POINT, e_("So"), e_("hit"), 540, MID + 120, 1.0, enter="snap", exit="none", z=3))
    keep = [(PITCH, 190, 880, 0.42, -0.15), (TREE, 890, 870, 0.42, 0.1), (BIRDS[0], 170, 1380, 0.65, -0.1),
            (ROOSTER, 900, 1400, 0.55, 0.1), (COIN, 190, 1660, 0.3, -0.1), (STAR, 890, 1700, 0.8, 0.1)]
    for k, (st, x, y, s, r) in enumerate(keep):
        it.append(It(st, e_("So") + 0.07 * k, e_("hit"), x, y, s, r, enter="pop", exit="pop", z=4,
                     sfx=f"pop{k + 1}"))
    t_liked = e_("like") + 0.12
    it.append(It(LIKE, e_("hit"), t_liked, 540, MID, 1.3, enter="snap", exit="none", z=3, sfx="pop"))
    it.append(It(LIKED, t_liked, T_LOOP + 0.05, 540, MID - 150, 1.3, enter="none", exit="pop", z=3, sfx="click"))
    it.append(It(JN_RUN, e_("before"), T_LOOP + 0.05, 540, 1500, 0.75, enter="slide_l", exit="slide_r", z=5))
    swarm(it, 30, e_("before"), T_LOOP + 0.1, target=(540, 1500), z=6, scale=(0.28, 0.42), seed=4, dt=0.02)
    # loop: on the last "and" the whole Earth pops back in (= frame 0)
    it.append(It(EARTH, T_LOOP, DUR + 1, 540, MID, 1.0, enter="pop", exit="none", z=3, bob=0, sfx="whoosh",
                 path=lambda t: {"rot": 0.4 * (t - DUR)}))
    # no empty frames between main pictures: the old one holds (hard cut) until the new one has popped in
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
    for i in it:
        if i.z == 3 and not i.sfx and i.t0 > 0.3:
            i.sfx = "swish"
    it.sort(key=lambda i: i.z)
    return it


ITEMS = build_items()
WHIPS = [S(l) - 0.1 for l in ("land", "trees", "gold", "ants", "stars", "end")]
WHIP = 0.13  # seconds out + seconds in


def whip(t):
    """Whip-pan between lines: the old shot flies out to the left, the new one flies in from the right.
    Returns (x offset, velocity in px/frame) for the content layer."""
    for tw in WHIPS:
        if tw - WHIP <= t < tw:
            u = prog(t, tw - WHIP, tw)
            return -1250 * ease_in(u), -1250 * 2 * u / (WHIP * 30)
        if tw <= t < tw + WHIP:
            u = prog(t, tw, tw + WHIP)
            return 1250 * (1 - ease_out(u)), -1250 * 2 * (1 - u) / (WHIP * 30)
    return 0.0, 0.0
CUTS = sorted({S(l) for l in LN} | {round(i.t0, 2) for i in ITEMS if i.z == 3 and i.t0 > 0})
_W = WD
PUNCHES = [(T_BURST, 0.14), (_W("hook", "split"), 0.1), (_W("hook", "ANTS"), 0.2), (_W("land", "About"), 0.08),
           (_W("trees", "chickens"), 0.07), (_W("gold", "Less"), 0.06), (_W("ants", "But"), 0.12), (_W("ants", "ants"), 0.12), (_W("ants", "Two"), 0.1),
           (_W("ants", "Per"), 0.1), (_W("ants", "Theyre"), 0.16),
           (_W("stars", "twelve"), 0.08), (_W("end", "find"), 0.07)]
SHAKES = [(T_BURST, 0.55, 28), (_W("hook", "split"), 0.3, 18), (_W("hook", "MILLION"), 0.9, 40),
          (_W("ants", "But"), 0.3, 18), (_W("ants", "ants"), 0.3, 14), (_W("ants", "Per"), 0.3, 12),
          (_W("ants", "Theyre"), 0.9, 22), (_W("end", "ants"), 0.4, 14)]
EXTRA_SFX = [("rumble", 0.0), ("boom", T_BURST), ("crack", T_BURST), ("slice", T_BURST + 0.03), ("slice", _W("hook", "split")), ("boom", _W("hook", "ANTS")),
             ("crawl", _W("hook", "two")), ("rip", T_G0), ("coins", _W("gold", "All")),
             ("rip", T_G1), ("boom", _W("ants", "But")), ("crawl", _W("ants", "Two")), ("crawl", _W("ants", "Theyre")),
             ("rip", T_A1), ("shimmer", _W("stars", "Even")), ("rip", T_S1)] + [("whoosh", tw - 0.12) for tw in WHIPS]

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
    cx.translate(-1800 + (t * DRIFT[0] + 0.5 * whip(t)[0]) % CELL, -1800 + (t * DRIFT[1]) % CELL)  # constant drift, like the refs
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
    draw_photo(cx, t)
    wx, wv = whip(t)
    if wx:  # content layer, smeared along the motion (motion blur), then slid
        lay = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        _draw_items(cairo.Context(lay), t)
        acc = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        ac = cairo.Context(acc)
        ac.set_operator(cairo.OPERATOR_ADD)
        n = 16
        for k in range(n):
            ac.set_source_surface(lay, wx + wv * (k / (n - 1) - 0.5), 0)
            ac.paint_with_alpha(1.0 / n)
        cx.set_source_surface(acc, 0, 0)
        cx.paint()
    else:
        _draw_items(cx, t)
    s.flush()
    return s


def _draw_items(cx, t):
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



_MW = None


def milkyway():
    global _MW
    if _MW is None:
        im = Image.open(os.path.join(IMG, "milkyway_bg.jpg")).convert("RGB")
        im = im.resize((1920, 1920), Image.LANCZOS).crop((420, 0, 1500, 1920))
        a = np.asarray(im.convert("RGBA")).copy()
        a[..., [0, 2]] = a[..., [2, 0]]
        _MW = cairo.ImageSurface.create_for_data(bytearray(a.tobytes()), cairo.FORMAT_ARGB32, 1080, 1920)
    return _MW


def draw_photo(cx, t):
    """The real Milky Way photo as the background of the stars line (torn in / ripped away like the sheets)."""
    t0, t1 = PHOTO_SEG
    if not (t0 <= t < t1 + TEAR):
        return
    if t < t0 + TEAR:
        y_edge, keep_above = lerp(-60, H + 60, ease_out(prog(t, t0, t0 + TEAR))), True
    elif t >= t1:
        y_edge, keep_above = lerp(-60, H + 60, ease_in(prog(t, t1, t1 + TEAR))), False
    else:
        y_edge, keep_above = None, True
    cx.save()
    if y_edge is not None:
        pts = _torn_edge(y_edge, 11)
        cx.move_to(-40, -100 if keep_above else H + 100)
        for p in pts:
            cx.line_to(*p)
        cx.line_to(W + 40, -100 if keep_above else H + 100)
        cx.close_path()
        cx.clip()
    z = 1.0 + 0.04 * prog(t, t0, t1)
    cx.translate(W / 2, H / 2)
    cx.scale(z, z)
    cx.rotate(0.03 * math.sin(t * 0.5))
    cx.translate(-W / 2, -H / 2)
    cx.set_source_surface(milkyway(), 0, 0)
    cx.paint()
    cx.restore()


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
