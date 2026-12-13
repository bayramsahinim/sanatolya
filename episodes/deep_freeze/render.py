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
_PK = "Packed_Ice_JE2_BE3.png"
# ice cave: a packed-ice ceiling with icicles hanging from it, a Frostbite on the brittle-ice / powder-snow floor
CAVE = COMPO("cave", 940, 960, [
    *[(_PK, 95 + 187 * k, 95, dict(width=190)) for k in range(5)],
    ("Icicle_Cluster.png", 250, 330, dict(width=400, pix=False)),
    ("Icicle_Cluster.png", 690, 320, dict(width=400, pix=False)),
    ("Frostbite_JE1_BE1.png", 520, 620, dict(width=200)),
    (_BLK, 150, 820, dict(width=250)), ("Powder_Snow_JE1_BE1.png", 380, 850, dict(width=250)),
    (_BLK, 610, 850, dict(width=250)), (_PK, 820, 820, dict(width=230))])
# Deep Freeze: the Frostbite standing on brittle ice next to powder snow
KEYART = COMPO("keyart", 820, 900, [
    (_BLK, 230, 720, dict(width=300)), ("Powder_Snow_JE1_BE1.png", 590, 740, dict(width=280)),
    ("Frostbite_with_Ice_Ball.png", 300, 330, dict(width=380)),
    ("Icicle_Cluster.png", 640, 330, dict(width=300, pix=False))])
FACE = MC("face", "Frostbite_face.png", 520)
SLOW = MC("slow", "Slowness_JE4.png", 250)
CLOCK = MC("clock", "Clock_JE3_BE3.gif", 250)
# 16 blocks: two rows of eight real snow blocks
RULER = COMPO("ruler", 900, 250, [("Snow_Block_JE2_BE2.png", 56 + 112 * (k % 8), 62 + 124 * (k // 8), dict(width=108))
                                  for k in range(16)])
FIRE = COMPO("fire", 620, 300, [("Fire_JE7.png", 110 + 200 * k, 150, dict(width=210)) for k in range(3)])


def _surf(im):
    import numpy as np
    im = im.convert("RGBA")
    rgba = np.asarray(im, np.float32)
    al = rgba[..., 3:4] / 255.0
    pm = (rgba[..., :3] * al + 0.5).astype(np.uint8)
    sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, im.width, im.height)
    arr = np.ndarray((im.height, sf.get_stride() // 4, 4), np.uint8, sf.get_data())[:, :im.width]
    arr[..., 0], arr[..., 1], arr[..., 2] = pm[..., 2], pm[..., 1], pm[..., 0]
    arr[..., 3] = rgba[..., 3].astype(np.uint8)
    sf.mark_dirty()
    return sf


def _paint(c, im, x, y, alpha=1.0):
    """Paint a PIL image centred on (x, y)."""
    c.set_source_surface(_surf(im), x - im.width / 2, y - im.height / 2)
    c.paint_with_alpha(alpha)


def _tier(c, hl=3):
    """Armour tier list with the real chestplate items: S diamond / A iron / B gold / F leather."""
    rows = [("S", "DIAMOND", "Diamond_Chestplate_item_JE2_BE2.png"), ("A", "IRON", "Iron_Chestplate_item_JE2_BE2.png"),
            ("B", "GOLD", "Golden_Chestplate_item_JE3_BE3.png"), ("F", "LEATHER", "Leather_Tunic_item_JE4_BE3.png")]
    tier_cols = ["#FF7F7F", "#FFBF7F", "#FFDF7F", "#7F7FFF"]
    for k, (t, name, f) in enumerate(rows):
        y = -230 + k * 120
        D.rrect(c, -330, y, 120, 105, 14)
        D.fs(c, D.hexc(tier_cols[k]), D.INK, 6)
        D._font(c, 70)
        e = c.text_extents(t)
        c.move_to(-270 - e.x_advance / 2, y + 78)
        D.src(c, D.INK)
        c.show_text(t)
        D.rrect(c, -195, y, 525, 105, 14)
        D.fs(c, D.hexc("#FFF6E0") if k == hl else D.WHITE, D.INK, 6 if k != hl else 10)
        _paint(c, _load(f, width=88), -130, y + 52)
        D._font(c, 60)
        c.move_to(-65, y + 75)
        D.src(c, D.INK)
        c.show_text(name)


TIER = ST("tier_img", 700, 520, _tier)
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
    _paint(c, _load("Ice_JE4_BE6.png", width=600), 0, 10, 0.62)


JN_FROZEN = A.sticker(("df", "frozen_ice"), 600, 620, _frozen)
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
T_LOOP = WD("end", "and", 1) - 0.25
ICE_TOP, ICE_BOT = (0.42, 0.74, 0.95), (0.12, 0.33, 0.66)
COLOR_SEGS = [(-1.0, T_OPEN, ICE_TOP, ICE_BOT),
              (T_C0, T_C1, (0.13, 0.22, 0.45), (0.04, 0.08, 0.22)),        # the ice cave: dark
              (T_R0, T_R1, (1.0, 0.55, 0.2), (0.88, 0.2, 0.14)),           # the rant: red
              (T_LOOP, DUR + 5, ICE_TOP, ICE_BOT)]

MID = 1180


def ball_throw(u):
    """The thrown ice ball, u s after it leaves the Frostbite's hand (shared by the last frames and frame 0,
    so the loop is seamless)."""
    return {"x": 470 + 640 * u, "y": MID - 170 - 330 * u + 120 * u * u, "s": 0.42 + 0.5 * u, "rot": 7 * u}


def build_items():
    it = []
    h, k_, c_, b_, f_, r_, x_, e_ = [(lambda wd, n=0, l=l: WD(l, wd, n)) for l in
                                    ("hook", "know", "caves", "brittle", "frost", "rant", "fix", "end")]
    t_end = T_LOOP + 0.05
    loop_u = DUR - t_end  # how far the ball has flown when the video loops back to frame 0
    # 1 HOOK: frame 0 is already moving (the ball flying out of the Frostbite's hand, continuing the last frame)
    #   -> zombie -> Frostbite with ice ball -> the ball flies at the camera -> SPLAT on "face": JN frozen in ice
    t_face = h("face")
    hk_end = T_OPEN + 0.14
    words(it, [(-0.3, "MINECRAFT"), (h("just"), "JUST ADDED"), (h("zombie"), "A ZOMBIE"), (h("that"), "THAT THROWS"),
               (h("ice"), "ICE BALLS"), (h("at"), "AT YOUR|FACE!")], hk_end, size=260, exit="pop")
    it.append(It(FROST, -0.3, h("zombie"), 330, MID, 1.05, enter="none", exit="none", z=3))
    it.append(It(BALL, -0.3, h("zombie"), 470, MID, 0.4, enter="none", exit="none", z=6,
                 path=lambda t: ball_throw(t + loop_u)))
    it.append(It(ZOMBIE, h("zombie"), h("that"), 540, MID, 1.25, enter="snap", exit="none", z=3, sfx="thud"))
    it.append(It(FROST_BALL, h("that"), h("ice"), 540, MID, 1.25, enter="snap", exit="none", z=3, sfx="sparkle"))
    fly = lambda t: prog(t, h("ice"), t_face)
    it.append(It(FROST, h("ice"), t_face, 300, MID, 1.0, enter="snap", exit="none", z=3))
    it.append(It(BALL, h("ice"), t_face, 540, MID, 0.5, enter="none", exit="none", z=6, sfx="whoosh",
                 path=lambda t: {"x": lerp(470, 560, fly(t)), "y": lerp(MID - 170, MID - 60, fly(t)),
                                 "s": lerp(0.42, 3.4, ease_in(fly(t))), "rot": 6 * fly(t)}))
    it.append(It(JN_FROZEN, t_face, hk_end, 540, MID + 40, 1.2, enter="snap", exit="pop", z=3, sfx="freeze",
                 path=lambda t: {"x": 540 + 14 * math.sin(t * 70) * (t < t_face + 0.35)}))
    pile(it, FLAKE, t_face + 0.05, [(105, 780, -0.3), (975, 820, 0.25), (105, 1680, 0.2), (975, 1660, -0.2)],
         hk_end, s=0.38, dt=0.06, sfx=None)
    # 2 KNOW: the Frostbite (its face, close) -> Deep Freeze update -> literally a zombie -> sat in powder snow
    #   -> 22 seconds (clock) -> came back angry (face, shaking)
    words(it, [(k_("It's"), "IT'S CALLED"), (k_("Frostbite"), "THE FROSTBITE")], k_("from"), size=240)
    it.append(It(FACE, k_("It's"), k_("from"), 540, MID, 1.0, enter="pop", exit="none", z=3, sfx="pop"))
    words(it, [(k_("from"), "DEEP FREEZE|UPDATE")], k_("literally"), size=240, color="#2F9BFF", ink="#0B1E44")
    it.append(It(KEYART, k_("from"), k_("literally"), 540, MID + 40, 1.2, enter="snap", exit="none", z=3,
                 sfx="sparkle"))
    words(it, [(k_("literally"), "LITERALLY|A ZOMBIE"), (k_("sat"), "SAT IN"), (k_("powder"), "POWDER SNOW"),
               (k_("twentytwo"), "22 SECONDS")], k_("came"), size=250)
    it.append(It(ZOMBIE, k_("literally"), k_("sat"), 540, MID, 1.25, enter="snap", exit="none", z=3, sfx="pop"))
    sink = lambda t: ease_io(prog(t, k_("sat"), k_("came") - 0.2))
    it.append(It(ZOMBIE, k_("sat"), k_("came"), 520, MID - 80, 1.0, enter="snap", exit="none", z=3, bob=0.2,
                 path=lambda t: {"y": MID - 160 + 260 * sink(t)}))
    it.append(It(POWDER, k_("sat"), k_("came"), 540, MID + 300, 1.45, enter="drop", exit="none", z=4, sfx="thud"))
    it.append(It(CLOCK, k_("twentytwo"), k_("came"), 880, 800, 0.8, enter="pop", exit="pop", z=5, sfx="tick"))
    title(it, k_("came"), T_C0 + 0.14, "CAME BACK|ANGRY", size=250)
    it.append(It(FACE, k_("came"), T_C0 + 0.14, 540, MID, 1.15, enter="snap", exit="pop", z=3,
                 path=lambda t: {"x": 540 + 12 * math.sin(t * 60) * (t >= k_("angry") - 0.05)}))
    # 3 CAVES (dark): ice caves -> full of icicles -> "the evil part" -> place a torch -> light melts -> FALL on head
    words(it, [(c_("It"), "THE ICE|CAVES"), (c_("full"), "FULL OF|ICICLES")], c_("heres"), size=240,
          color="#FFFFFF", ink="#0B1E44")
    it.append(It(CAVE, c_("It"), c_("full"), 540, MID + 110, 0.86, enter="pop", exit="none", z=3, sfx="pop"))
    it.append(It(ICICLES, c_("full"), c_("heres"), 540, MID, 1.1, enter="snap", exit="none", z=3, sfx="ding"))
    title(it, c_("heres"), c_("place"), "THE EVIL|PART", size=250, color="#FF3B3B", ink="#1A0505")
    it.append(It(JN_EYEROLL, c_("heres"), c_("place"), 540, MID + 60, 1.35, enter="snap", exit="none", z=3,
                 sfx="pop"))
    words(it, [(c_("place"), "PLACE A|TORCH"), (c_("light"), "LIGHT|MELTS THEM"), (c_("they"), "THEY FALL..."),
               (c_("on"), "ON YOUR|HEAD!")], T_C1 + 0.14, size=240, color="#FFFFFF", ink="#0B1E44")
    t_fall, t_bonk = c_("fall"), c_("head")
    it.append(It(ICICLES, c_("place"), c_("they"), 540, 1010, 0.8, enter="snap", exit="none", z=3, bob=0.3))
    it.append(It(TORCH, c_("torch"), c_("they"), 540, 1520, 0.95, enter="drop", exit="none", z=4, sfx="place"))
    it.append(It(JN_SCARED, c_("they"), T_C1 + 0.14, 540, 1450, 1.2, enter="snap", exit="pop", z=3))
    it.append(It(ICICLE, c_("they"), t_bonk + 0.05, 540, 820, 1.0, enter="snap", exit="none", z=4,
                 path=lambda t: {"y": lerp(820, 1100, ease_in(prog(t, t_fall, t_bonk)))}))
    it.append(It(BURST, t_bonk, T_C1 + 0.14, 540, 1160, 1.2, enter="pop", exit="pop", z=5, sfx="bonk"))
    # 4 BRITTLE: the floor? brittle ice -> stand on it too long -> it cracks (stage by stage) -> you fall in
    words(it, [(b_("And"), "THE FLOOR?"), (b_("Brittle"), "BRITTLE ICE")], b_("Stand"), size=260)
    it.append(It(QMARK, b_("And"), b_("Brittle"), 540, MID, 1.3, enter="pop", exit="none", z=3, sfx="pop"))
    it.append(It(BRITTLE[0], b_("Brittle"), b_("Stand"), 540, MID, 1.5, enter="snap", exit="none", z=3,
                 sfx="thud"))
    st1, st2, st3 = b_("too"), b_("cracks"), b_("and")
    stage = lambda t: BRITTLE[min(3, int(t >= st1) + int(t >= st2) + int(t >= st3))]
    t_drop = b_("fall")
    it.append(It(stage, b_("Stand"), T_R0 - 0.5, 540, 1500, 1.2, enter="snap", exit="none", z=3,
                 path=lambda t: {"a": 1 - prog(t, t_drop - 0.05, t_drop + 0.1)}))
    it.append(It(JN_SCARED, b_("Stand"), b_("in") + 0.4, 540, 1080, 1.1, enter="drop", exit="none", z=4, bob=0.3,
                 path=lambda t: {"y": 1080 + 1400 * ease_in(prog(t, t_drop, t_drop + 0.45)),
                                 "x": 540 + 6 * math.sin(t * 50) * (st1 <= t < t_drop)}))
    words(it, [(b_("Stand"), "STAND ON IT"), (b_("it", 1), "IT CRACKS..."), (b_("you"), "YOU FALL IN!")],
          S("frost") - 0.03, size=250)
    # 5 FROST: the Frostbite stands on it all day (no cracks) -> hits you -> FREEZE -> slow (slowness) -> barely jump
    words(it, [(f_("But"), "BUT THE|FROSTBITE"), (f_("all"), "ALL DAY")], f_("and"), size=240)
    it.append(It(BRITTLE[0], t_drop + 0.4, f_("and"), 540, 1560, 1.1, enter="snap", exit="none", z=3))
    it.append(It(FROST, t_drop + 0.4, f_("and"), 540, 1060, 1.0, enter="drop", exit="none", z=4, sfx="thud"))
    it.append(It(CHECK, f_("all"), f_("and"), 930, 1000, 0.75, enter="pop", exit="pop", z=5, sfx="ding"))
    words(it, [(f_("and"), "WHEN IT|HITS YOU"), (f_("freeze"), "FREEZE!"), (f_("slow"), "SLOW DOWN"),
               (f_("barely"), "BARELY|JUMP")], S("rant") - 0.03, size=250, color="#2F9BFF", ink="#0B1E44")
    t_hit = f_("hits")
    it.append(It(FROST, f_("and"), f_("freeze"), 320, MID, 1.0, enter="snap", exit="none", z=3, sfx="whoosh",
                 path=lambda t: {"x": 320 + 120 * back_out(prog(t, t_hit - 0.1, t_hit + 0.15), 2)}))
    it.append(It(JN_SHOCK, f_("and"), f_("freeze"), 820, MID + 60, 0.95, enter="snap", exit="none", z=3,
                 path=lambda t: {"x": 820 + 40 * ease_out(prog(t, t_hit, t_hit + 0.15))}))
    it.append(It(JN_FROZEN, f_("freeze"), f_("slow"), 540, MID + 40, 1.15, enter="snap", exit="none", z=3,
                 sfx="freeze"))
    t_jump = f_("jump")
    it.append(It(JN_COLD, f_("slow"), S("rant") - 0.03, 540, MID + 60, 1.25, enter="snap", exit="none", z=3,
                 path=lambda t: {"y": MID + 60 - 40 * abs(math.sin(t * 6)) * (t >= t_jump)}))
    it.append(It(SLOW, f_("slow"), f_("barely"), 540, 1670, 0.92, enter="pop", exit="pop", z=5, sfx="pop"))
    # 6 RANT (red): some throw ice balls -> from 16 blocks -> SIXTEEN! (ice balls pile in, JN rages)
    t_six = r_("SIXTEEN", 1)
    words(it, [(r_("some"), "SOME OF THEM"), (r_("throw"), "THROW|ICE BALLS"), (r_("from"), "FROM..."),
               (r_("sixteen"), "16 BLOCKS"), (t_six, "SIXTEEN!")], T_R1 + 0.14, size=240, color="#FFFFFF",
          ink="#2A0A0A")
    it.append(It(FROST_BALL, S("rant"), t_six, 230, 1150, 0.85, enter="slide_l", exit="none", z=3, sfx="whoosh"))
    it.append(It(JN_SCARED, S("rant"), t_six, 900, 1190, 0.85, enter="slide_r", exit="none", z=3))
    it.append(It(RULER, r_("sixteen"), t_six, 540, 1655, 0.92, enter="pop", exit="none", z=4, sfx="tick"))
    it.append(It(JN_MAD, t_six, T_R1 + 0.14, 540, MID + 80, 1.45, enter="snap", exit="pop", z=3, bob=0,
                 path=lambda t: {"x": 540 + 12 * math.sin(t * 60)}))
    pile(it, BALL, t_six + 0.05, [(120, 760, 0), (960, 760, 0), (120, 1700, 0), (960, 1700, 0)],
         T_R1 + 0.14, s=0.55, dt=0.07)
    # 7 FIX: the fix? leather armor -> the worst armor (tier list F) -> or just be on fire (JN smug in real fire)
    words(it, [(x_("The"), "THE FIX?"), (x_("Leather"), "LEATHER|ARMOR")], x_("The", 1), size=260)
    it.append(It(QMARK, x_("The"), x_("Leather"), 540, MID, 1.3, enter="pop", exit="none", z=3, sfx="pop"))
    it.append(It(TUNIC, x_("Leather"), x_("The", 1), 540, MID, 1.6, enter="snap", exit="none", z=3, sfx="thud"))
    title(it, x_("The", 1), x_("Or"), "THE WORST|ARMOR", size=250)
    it.append(It(TIER, x_("The", 1), x_("Or"), 540, MID, 1.25, enter="snap", exit="none", z=3, sfx="pop"))
    words(it, [(x_("Or"), "OR JUST BE|ON FIRE")], S("end") - 0.03, size=250, color="#FF8A2B", ink="#2A0A0A")
    it.append(It(JN_SMUG, x_("Or"), S("end") - 0.03, 540, MID + 20, 1.3, enter="snap", exit="none", z=4))
    it.append(It(FIRE, x_("be"), S("end") - 0.03, 540, MID + 280, 1.35, enter="pop", exit="none", z=3, sfx="fire"))
    # 8 END: bring leather -> hit like before it finds you (the Frostbite peeks in) -> loop: it throws again
    t_liked = e_("finds")
    words(it, [(S("end"), "BRING|LEATHER"), (e_("hit"), "HIT LIKE"), (e_("before"), "BEFORE IT|FINDS YOU")],
          t_end, size=250, exit="pop")
    it.append(It(TUNIC, S("end"), e_("hit"), 540, MID, 1.4, enter="snap", exit="none", z=3, sfx="pop"))
    it.append(It(lambda t: LIKED if t >= t_liked else LIKE, e_("hit"), t_end, 540, 980, 1.3, -0.03,
                 enter="snap", exit="pop", z=3, sfx="thud",
                 path=lambda t: {"s": 1.3 * (1 + 0.1 * back_out(prog(t, t_liked, t_liked + 0.25), 3) *
                                              (1 - prog(t, t_liked + 0.25, t_liked + 0.5)))}))
    it.append(It(FACE, e_("before"), t_end, 860, 1540, 0.55, enter="slide_r", exit="slide_r", z=4, sfx="mc_growl2"))
    it.append(It(JN_SCARED, t_liked, t_end, 250, 1540, 0.9, enter="slide_l", exit="slide_l", z=4))
    it.append(It(FROST, t_end, DUR + 1, 330, MID, 1.05, enter="snap", exit="none", z=3))
    it.append(It(BALL, t_end, DUR + 1, 470, MID, 0.4, enter="none", exit="none", z=6,
                 path=lambda t: ball_throw(t - t_end)))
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
_W = WD
PUNCHES = [(0.03, 0.06), (_W("hook", "face"), 0.12), (_W("know", "angry"), 0.08), (_W("caves", "head"), 0.12),
           (_W("brittle", "fall"), 0.08), (_W("frost", "freeze"), 0.1), (_W("rant", "SIXTEEN", 1), 0.12),
           (_W("fix", "fire"), 0.08), (_W("end", "finds"), 0.07)]
SHAKES = [(_W("hook", "face"), 0.4, 30), (_W("know", "angry"), 0.3, 16), (_W("caves", "head"), 0.45, 30),
          (_W("brittle", "fall"), 0.3, 18), (_W("frost", "hits"), 0.25, 16), (_W("rant", "SIXTEEN", 1), 0.6, 34)]
# real Minecraft sounds (mc_*): Frostbite growl / conversion, glass-like cracks, ice break, powder snow
EXTRA_SFX = [("splat", _W("hook", "face")), ("rip", T_OPEN), ("mc_growl", _W("know", "Frostbite")),
             ("mc_snow", _W("know", "sat")), ("mc_convert", _W("know", "came")), ("rip", T_C0),
             ("mc_glass", _W("brittle", "too")), ("mc_glass", _W("brittle", "cracks")),
             ("mc_icebreak", _W("brittle", "fall")), ("fall", _W("brittle", "fall") + 0.1), ("rip", T_C1),
             ("mc_growl2", _W("frost", "Frostbite")), ("punch", _W("frost", "hits")), ("rip", T_R0),
             ("boom", _W("rant", "SIXTEEN", 1)), ("rip", T_R1), ("xp", _W("end", "finds")), ("rip", T_LOOP)]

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
