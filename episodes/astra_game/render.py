"""Shot list + frame renderer for the Astra short "Can You REALLY Make a Game With ONE Sentence Now?" (1080x1920, 30 fps).

Real visuals only: browser game footage we render ourselves (episodes/astra_game/game, headless Chromium + three.js),
real CC0 museum images (The Met: 1887 Muybridge gallop photos, Van Gogh's Wheat Field with Cypresses, a clay
cuneiform tablet), a CC0 iNaturalist ladybug and the ESO Milky Way. Sources + licences: assets/img/astra/SOURCES.txt.
Beats are keyed to narration words (build/astra_game/timing.json).

usage: python -m episodes.astra_game.render still 3.2 [5.0 ...]
       python -m episodes.astra_game.render sheet
       python -m episodes.astra_game.render video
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

from cinecode.core import hexc, rrect, src
from cinecode.core import back_out, ease_in, ease_io, ease_out, lerp, noise1, prog, smooth
from episodes.ancestry_en.people import Expr
from episodes.first_emoji import art as F
from episodes.jeans_pocket import art as A
from episodes.minecraft_size import art as M
from episodes.astra_game import art as X  # star / helper shapes only

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUILD = os.path.join(ROOT, "build", "astra_game")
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
        if getattr(self.st, "is_jn", False):  # Just Needy is never a statue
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


L = A.Look
# ------------------------------------------------------------------ stickers (spliced into render.py)
IMG = os.path.join(ROOT, "assets", "img", "astra")
IMG_EARTH = os.path.join(ROOT, "assets", "img", "earth")


def PH(key, fname, width, border=13, folder=None):
    """Real photo / cut-out as a die-cut sticker."""
    return F.photo_color(("as", key), os.path.join(folder or IMG, fname), width=width, border=border)


TABLET = PH("tablet", "cuneiform_324238.png", 420)
LADYBUG = PH("ladybug", "ladybug_328522677.png", 300, 8)
APOLLO = PH("apollo", "raw/apollo11_6901001.jpg", 560, 14)
JN_MINI = F.jn_sticker("shrug", A.Look(Expr(look=(0.3, 0.2), mouth="o"), eyes="shock", sweat=True))
COIN_S = PH("coin_s", "coin_met247144.png", 170, 6, IMG_EARTH)
VANGOGH = PH("vangogh", "raw/wheatfield_436535_hi.jpg", 640, 14)
CHATGPT = PH("chatgpt", "raw/chatgpt_logo_square.png", 300, 10)  # Wikimedia Commons, public domain; OpenAI trademark
GTA6 = PH("gta6", "raw/gta6_logo_gradient.png", 520, 12)  # Wikimedia Commons, public domain (text logo); trademark of Rockstar Games


def _surf(im):
    """PIL RGBA -> cairo surface."""
    a = np.asarray(im.convert("RGBA")).copy()
    a[..., [0, 2]] = a[..., [2, 0]]
    a[..., :3] = (a[..., :3].astype(np.uint16) * a[..., 3:4] // 255).astype(np.uint8)
    return cairo.ImageSurface.create_for_data(bytearray(a.tobytes()), cairo.FORMAT_ARGB32, im.width, im.height)


_FR = {}


def _frame_img(folder, k):
    key = (folder, k)
    if key not in _FR:
        if len(_FR) > 24:
            _FR.clear()
        _FR[key] = _surf(Image.open(os.path.join(BUILD, folder, f"f{k:04d}.png")))
    return _FR[key]


def _chrome(c, w, h, url):
    """Browser window around a w x h viewport centred on the origin (top bar above it)."""
    bar = 74
    rrect(c, -w / 2 - 10, -h / 2 - bar, w + 20, h + bar + 10, 34)
    src(c, (0.13, 0.14, 0.18))
    c.fill()
    for k, col in enumerate(((1.0, 0.37, 0.34), (1.0, 0.75, 0.2), (0.2, 0.8, 0.35))):
        c.arc(-w / 2 + 34 + 40 * k, -h / 2 - bar / 2 - 3, 12, 0, 2 * math.pi)
        src(c, col)
        c.fill()
    rrect(c, -w / 2 + 160, -h / 2 - bar + 16, w - 190, bar - 34, 20)
    src(c, (0.24, 0.26, 0.32))
    c.fill()
    A._font(c, 30)
    c.move_to(-w / 2 + 190, -h / 2 - bar / 2 + 8)
    src(c, (0.85, 0.88, 0.95))
    c.show_text(url)


def game_window(folder, n_frames, url, w=720, h=1040, t_off=0.0, glitch=None, speed=1.0):
    """A browser window playing real game footage (headless Chromium renders of episodes/astra_game/game)."""
    pad = 60
    bar = 74

    def get(t):
        k = int(((t + t_off) * speed * FPS)) % n_frames
        g = glitch(t) if glitch else 0.0
        sw, sh = w + 2 * pad + 20, h + bar + 2 * pad + 10
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, sw, sh)
        c = cairo.Context(s)
        c.translate(sw / 2, sh / 2 + bar / 2)
        # white die-cut border + soft shadow, like every other sticker
        for off, col, grow in ((10, (0.2, 0.25, 0.33, 0.3), 16), (0, (0.11, 0.11, 0.13, 1), 16), (0, (1, 1, 1, 1), 13)):
            rrect(c, -w / 2 - 10 - grow, -h / 2 - bar - grow + off, w + 20 + 2 * grow, h + bar + 10 + 2 * grow, 34 + grow)
            src(c, col)
            c.fill()
        _chrome(c, w, h, url)
        fr = _frame_img(folder, k)
        c.save()
        rrect(c, -w / 2, -h / 2, w, h, 8)
        c.clip()
        if g > 0:  # glitch: bands slide sideways, colour split
            rnd = random.Random(int(t * 24))
            y = 0
            while y < h:
                bh = rnd.randint(20, 120)
                dx = rnd.uniform(-60, 60) * g if rnd.random() < 0.5 else 0
                c.save()
                c.rectangle(-w / 2, -h / 2 + y, w, bh)
                c.clip()
                c.set_source_surface(fr, -w / 2 + dx, -h / 2)
                c.paint()
                c.restore()
                y += bh
            c.set_operator(cairo.OPERATOR_ADD)
            c.set_source_rgba(0.5 * g, 0, 0.3 * g, 0.5)
            c.paint()
            c.set_operator(cairo.OPERATOR_OVER)
        else:
            c.set_source_surface(fr, -w / 2, -h / 2)
            c.paint()
        c.restore()
        s.flush()
        return (s, sw / 2, sh / 2, 1.0)
    return get


N_CITY = len(os.listdir(os.path.join(BUILD, "clip_city")))
N_SPACE = len(os.listdir(os.path.join(BUILD, "clip_space")))
CITY = game_window("clip_city", N_CITY, "racing-game.html")
CITY_B = game_window("clip_city", N_CITY, "racing-game.html", t_off=4.0)
SPACE = game_window("clip_space", N_SPACE, "space-game.html")
N_CAT = len(os.listdir(os.path.join(BUILD, "clip_cat")))
CAT = game_window("clip_cat", N_CAT, "cat-destroys-city.html")

_MUY = [_surf(Image.open(os.path.join(IMG, f"muy_{k}.jpg"))) for k in range(6)]


def player(mode=lambda t: (t * 12, 0), w=640, label=None, box=None):
    """Old-film video player playing Muybridge's real 1887 gallop photos as a loop.
    mode(t) -> (frame position, rewind amount 0..1); box(t) -> 0..1 for the AI tracking box."""
    fw, fh = 392, 292
    k_ = w / fw
    h = fh * k_
    ctrl = 86

    def get(t):
        pos, rew = mode(t)
        k = int(pos) % 6
        sw, sh = int(w + 120), int(h + ctrl + 120)
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, sw, sh)
        c = cairo.Context(s)
        c.translate(sw / 2, sh / 2 - ctrl / 2)
        for off, col, grow in ((10, (0.2, 0.25, 0.33, 0.3), 16), (0, (0.11, 0.11, 0.13, 1), 16), (0, (1, 1, 1, 1), 13)):
            rrect(c, -w / 2 - grow, -h / 2 - grow + off, w + 2 * grow, h + ctrl + 2 * grow, 26 + grow)
            src(c, col)
            c.fill()
        rrect(c, -w / 2, -h / 2, w, h + ctrl, 22)
        src(c, (0.1, 0.1, 0.12))
        c.fill()
        c.save()
        rrect(c, -w / 2, -h / 2, w, h, 22)
        c.clip()
        c.translate(-w / 2, -h / 2)
        c.scale(k_, k_)
        c.set_source_surface(_MUY[k], 0, 0)
        c.paint()
        c.restore()
        if box:
            b = box(t)
            if b > 0:  # AI vision tracking box around horse + rider
                bx, by, bw, bh = -w * 0.47, -h * 0.42, w * 0.72, h * 0.86
                c.set_line_width(7)
                src(c, (0.1, 1.0, 0.55, b))
                rrect(c, bx, by, bw, bh, 10)
                c.stroke()
                rrect(c, bx, by - 52, 250, 52, 8)
                c.fill()
                A._font(c, 34)
                c.move_to(bx + 14, by - 14)
                src(c, (0.05, 0.1, 0.08, b))
                c.show_text("HORSE 99%")
        if rew > 0:  # rewind tint + scan lines
            c.save()
            rrect(c, -w / 2, -h / 2, w, h, 22)
            c.clip()
            src(c, (0.2, 0.35, 1.0, 0.18 * rew))
            c.paint()
            for y in range(int(-h / 2), int(h / 2), 9):
                c.rectangle(-w / 2, y, w, 3)
            src(c, (1, 1, 1, 0.12 * rew))
            c.fill()
            c.restore()
        # controls: play/rewind icon + progress bar
        cy = h / 2 + ctrl / 2
        src(c, (1, 1, 1))
        if rew > 0:
            for dx in (0, 34):
                c.move_to(-w / 2 + 70 - dx, cy - 18)
                c.line_to(-w / 2 + 40 - dx, cy)
                c.line_to(-w / 2 + 70 - dx, cy + 18)
                c.close_path()
            c.translate(34, 0)
        else:
            c.move_to(-w / 2 + 36, cy - 20)
            c.line_to(-w / 2 + 70, cy)
            c.line_to(-w / 2 + 36, cy + 20)
            c.close_path()
        c.fill()
        if rew > 0:
            c.translate(-34, 0)
        rrect(c, -w / 2 + 100, cy - 7, w - 140, 14, 7)
        src(c, (0.35, 0.35, 0.4))
        c.fill()
        u = (pos / 60.0) % 1.0
        rrect(c, -w / 2 + 100, cy - 7, (w - 140) * u, 14, 7)
        src(c, (1.0, 0.2, 0.3))
        c.fill()
        c.arc(-w / 2 + 100 + (w - 140) * u, cy, 14, 0, 2 * math.pi)
        c.fill()
        s.flush()
        return (s, sw / 2, sh / 2, 1.0)
    return get


def _wave(c, t, w=560, h=200):
    rrect(c, -w / 2, -h / 2, w, h, 40)
    src(c, (0.1, 0.1, 0.14))
    c.fill()
    # speaker
    src(c, (1, 1, 1))
    c.rectangle(-w / 2 + 40, -22, 26, 44)
    c.fill()
    c.move_to(-w / 2 + 62, -22)
    c.line_to(-w / 2 + 100, -52)
    c.line_to(-w / 2 + 100, 52)
    c.line_to(-w / 2 + 62, 22)
    c.close_path()
    c.fill()
    n = 22
    for k in range(n):
        x = -w / 2 + 140 + k * (w - 170) / n
        a = 0.25 + 0.75 * abs(math.sin(t * 9 + k * 0.7) * math.sin(t * 3.1 + k * 0.33))
        rrect(c, x, -a * h * 0.38, 12, 2 * a * h * 0.38, 6)
        src(c, (0.2, 0.9 + 0.1 * math.sin(k), 1.0))
        c.fill()


WAVE_CACHE = {}


def WAVE(t):
    k = int(t * FPS)
    if k not in WAVE_CACHE:
        if len(WAVE_CACHE) > 8:
            WAVE_CACHE.clear()
        WAVE_CACHE[k] = A.sticker(("wave", k), 560, 200, lambda c: _wave(c, k / FPS))
    return WAVE_CACHE[k]


X.PROMPT = "make me a racing game"


def _draw_prompt(c, txt, n, cur):
    keep = X.PROMPT
    X.PROMPT = txt
    try:
        X.draw_prompt(c, n, cur)
    finally:
        X.PROMPT = keep


def PROMPT_AT(t0, dur=1.5, txt=None):
    """The chat box typing a one-sentence prompt (starts typing at t0, takes `dur`)."""
    txt = txt or X.PROMPT
    n_all = len(txt)

    def get(t):
        n = int(n_all * min(1.0, max(0.0, (t - t0) / dur)))
        cur = (int(t * 3) % 2 == 0) or 0 < n < n_all
        return ST(("prompt", txt, n, cur), 960, 200, lambda c: _draw_prompt(c, txt, n, cur))
    get.typing = (t0, dur, n_all)
    return get


def DEVBAR(t0, t1):
    """'GAME DEVELOPMENT' progress bar that crawls from 0% to 2% (the old days)."""
    def get(t):
        p = int(round(2 * min(1.0, max(0.0, (t - t0) / max(0.1, t1 - t0)))))
        def draw(c):
            c.translate(-460, -170)
            c.set_source_rgb(1, 1, 1); rrect(c, 20, 20, 880, 300, 46); c.fill_preserve()
            c.set_source_rgb(0.07, 0.07, 0.07); c.set_line_width(10); c.stroke()
            A._font(c, 78); c.move_to(70, 125); c.show_text("GAME DEVELOPMENT")
            c.set_source_rgb(0.88, 0.88, 0.88); rrect(c, 70, 175, 600, 90, 30); c.fill()
            c.set_source_rgb(0.2, 0.75, 0.35); rrect(c, 70, 175, max(30, 600 * (0.004 + p / 100)), 90, 30); c.fill()
            c.set_source_rgb(0.07, 0.07, 0.07); A._font(c, 86); c.move_to(700, 252); c.show_text(f"{p}%")
        return ST(("devbar", p), 920, 340, draw)
    return get


PROMPT_FULL = ST(("prompt", "full"), 960, 200, lambda c: X.draw_prompt(c, None, False))
LOCK = ST("lock", 460, 560, lambda c: X.draw_lock(c))
REPLAY = ST("replay", 440, 480, lambda c: X.draw_replay(c))


def BATTERY(t0, t1):
    def get(t):
        f = round(lerp(0.33, 1.0, ease_out(prog(t, t0, t1))), 2)
        return ST(("batt", f), 560, 300, lambda c: X.draw_battery(c, f, "3X"))
    return get


def _badge(c):
    """'GPT-6.3 Astra' launch badge (plain text, no logo)."""
    rrect(c, -380, -95, 760, 190, 95)
    src(c, (0.06, 0.06, 0.08))
    c.fill()
    # sparkle
    for r, a in ((52, 1.0),):
        c.move_to(-280, -r)
        for k in range(4):
            ang = k * math.pi / 2
            c.curve_to(-280, 0, -280, 0, -280 + r * math.cos(ang + math.pi / 2), r * math.sin(ang + math.pi / 2))
        src(c, (0.3, 1.0, 0.75, a))
        c.fill()
    A._font(c, 78)
    c.move_to(-205, 28)
    src(c, (1, 1, 1))
    c.show_text("GPT-6.3 Astra")


BADGE = ST("badge", 780, 200, _badge)


def _ai_video(c):
    """A video of Just Needy... made by the AI (mini player with JN inside)."""
    rrect(c, -330, -260, 660, 520, 30)
    src(c, (0.1, 0.1, 0.13))
    c.fill()
    rrect(c, -310, -240, 620, 400, 18)
    src(c, (0.92, 0.94, 0.97))
    c.fill()
    A.place(c, F.jn_sticker("wave", L(Expr(look=(0.3, -0.2), mouth="grin"))), 0, -40, 0.42)
    src(c, (1, 1, 1))
    c.move_to(-290, 195)
    c.line_to(-260, 215)
    c.line_to(-290, 235)
    c.close_path()
    c.fill()
    rrect(c, -230, 208, 500, 14, 7)
    src(c, (1.0, 0.2, 0.3))
    c.fill()


AI_VIDEO = ST("aivid", 680, 540, _ai_video)
LIKE = A.sticker("like0", 560, 280, lambda c: M.draw_like_button(c))
LIKED = A.sticker("liked", 560, 280, lambda c: M.draw_like_button(c, liked=True))


def _star_glow(c, r=70):
    g = cairo.RadialGradient(0, 0, 0, 0, 0, r * 1.6)
    g.add_color_stop_rgba(0, 1, 1, 0.8, 0.9)
    g.add_color_stop_rgba(1, 1, 0.9, 0.4, 0)
    c.set_source(g)
    c.arc(0, 0, r * 1.6, 0, 2 * math.pi)
    c.fill()
    X._star(c, 0, 0, r, hexc("#FFD23F"))


STAR = ST("star", 230, 230, _star_glow)


def _tag(txt, color="#FFFFFF", ink="#111111", size=80):
    return A.text_sticker(txt, size, color, ink, 0.0)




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




def _beard(c):
    """Long grey 'waited 13 years' beard (no hats)."""
    y = F.HEAD_Y + F.HEAD_R * 0.32
    c.new_path()
    c.move_to(-F.HEAD_R * 0.62, y - 20)
    c.curve_to(-F.HEAD_R * 0.7, y + 60, -40, y + 170, 0, y + 200)
    c.curve_to(40, y + 170, F.HEAD_R * 0.7, y + 60, F.HEAD_R * 0.62, y - 20)
    c.curve_to(F.HEAD_R * 0.3, y + 10, -F.HEAD_R * 0.3, y + 10, -F.HEAD_R * 0.62, y - 20)
    c.close_path()
    F.fs(c, hexc("#D9D9D9"), F.INK2, 4)
    for k in (-1, 0, 1):
        c.move_to(k * 25, y + 40)
        c.curve_to(k * 30, y + 90, k * 20, y + 130, k * 10, y + 160)
    src(c, (0.6, 0.6, 0.6, 1))
    c.set_line_width(4)
    c.stroke()


F.COSTUMES["beard"] = (_beard,)
ALT_POSE = {"point": "shrug", "shrug": "point", "think": "point", "cross": "shrug", "angry": "shrug"}
_MS = None


def mouth_energy(t):
    """0..1: how much Just Needy is talking right now (smoothed mouth track)."""
    global _MS
    if _MS is None:
        import numpy as np
        m = np.asarray(MOUTH, float) / 2
        _MS = np.convolve(m, np.ones(7) / 7, mode="same")
    i = int(t * FPS)
    return float(_MS[i]) if 0 <= i < len(_MS) else 0.0


def JN(pose, look, talk=True, alt=True, costume="none"):
    """Just Needy, lip-flapping with the voice; while talking he gestures (swaps to a second pose on the beat)."""
    cache = {}
    p2 = ALT_POSE.get(pose, pose) if alt else pose

    def get(t):
        i = int(t * FPS)
        m = (int(MOUTH[i]) if 0 <= i < len(MOUTH) else 0) if talk else 0
        ps = p2 if (talk and mouth_energy(t) > 0.25 and int(t / 0.42) % 2) else pose
        if (m, ps) not in cache:
            lk = look.talking(m) if m else look
            cache[(m, ps)] = F.jn_sticker(ps, lk, costume) if costume != "none" else F.jn_sticker(ps, lk)
        return cache[(m, ps)]
    get.is_jn = True
    get.talk = talk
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
T_SHOW = S("show") - 0.1
T_KNOW = S("know") - 0.1
T_GTA = S("gta") - 0.1
T_C0 = S("catch") - 0.1
T_BIG = S("big") - 0.1
T_NEXT = WD("big", "WHATS") - 0.05
T_JOKE = S("joke") - 0.1
T_END = S("end") - 0.1
T_LOOP = WD("end", "and", 0) - 0.15
COLOR_SEGS = [(T_KNOW, T_GTA, (0.12, 0.78, 0.6), (0.02, 0.45, 0.36)),      # know: fresh teal
              (T_GTA, T_C0, (1.0, 0.82, 0.3), (0.93, 0.55, 0.08)),          # gta joke: gold
              (T_C0, T_BIG, (0.62, 0.65, 0.7), (0.4, 0.42, 0.47))]          # catch: flat grey (deadpan)
PHOTO_SEG = (T_NEXT, T_JOKE)  # the real Milky Way photo on "WHAT'S NEXT?!"

MID = 1160
JN_SUS = lambda: JN("think", L(Expr(look=(0.6, -0.4), mouth="flat"), eyes="squint"))
JN_YAY = lambda: JN("shrug", L(Expr(look=(0.2, -0.8), brows=0.9, mouth="grin"), tilt=0.08))
JN_SHOCK = lambda talk=True: JN("shrug", L(Expr(look=(0.0, 0.0), mouth="o"), eyes="shock", sweat=True), talk=talk)


def slam(t0, s0=1.0, kick=0.18):
    """Bursts in big with a spin, settles with a little bounce; later re-kicks are added by the caller."""
    return lambda t: {"s": s0 * back_out(prog(t, t0, t0 + 0.3), 1.8),
                      "rot": 0.45 * (1 - ease_out(prog(t, t0, t0 + 0.35))) - 0.03}


YEAR_TICKS = []


def build_items():
    it = []
    h, sh_, k_, g_, c_, b_, j_, e_ = [(lambda wd, n=0, l=l: WD(l, wd, n)) for l in
                                      ("hook", "show", "know", "gta", "catch", "big", "joke", "end")]
    # 1 HOOK. Frame 0: the chat box slams in and types the one sentence, Just Needy doubts it ->
    #   on "Yes" the send button fires, FLASH, a real playable racing game bursts out of it.
    t_came, t_one_h, t_no, t_no2 = h("came"), h("ONE"), h("NO", 1), h("NO", 1)
    T_IN = 0.1  # frame 0 is empty paper; title, game and Just Needy all slam in together on the first NO
    words(it, [(T_IN, "NO WAY!"), (h("This"), "THIS WHOLE|GAME..."), (t_came, "CAME FROM|ONE SENTENCE?!"),
               (t_no2, "NO WAAAY!!")], T_SHOW, size=240, exit="pop", enter="pop")
    # frame 0: the giant-cat game is already on screen, playing (whole for a beat), then it slides left/down to
    #   make room: the chat box types the ONE sentence that made it (key clicks), send -> NO WAY (shock)
    mv = lambda t: 1.0
    it.append(It(CAT, T_IN, T_SHOW + 0.14, 540, 1250, 0.92, enter="none", exit="none", z=3, bob=0,
                 path=lambda t: {"x": lerp(540, 400, mv(t)), "y": lerp(1250, 1330, mv(t)),
                                 "s": 0.85 * back_out(prog(t, T_IN, T_IN + 0.28), 2.0)
                                 * (1 + 0.06 * math.exp(-max(0.0, t - t_no) / 0.1) * (t >= t_no)
                                    + 0.08 * math.exp(-max(0.0, t - t_no2) / 0.1) * (t >= t_no2))}))
    t_send = t_no - 0.15
    it.append(It(PROMPT_AT(t_came + 0.15, max(0.4, t_send - t_came - 0.3), "my cat destroys the city"),
                 t_came + 0.1, T_SHOW + 0.14, 540, 700, 0.8, enter="snap", exit="none", z=7, bob=0))
    it.append(It(FLASH, T_IN, T_IN + 0.14, 540, 960, 1.0, enter="none", exit="fade", z=9, bob=0, eout=0.14))
    it.append(It(FLASH, t_no, t_no + 0.16, 540, 960, 1.0, enter="none", exit="fade", z=9, bob=0, eout=0.16))
    it.append(It(JN_SHOCK(), T_IN, T_SHOW + 0.14, 925, 1520, 0.68, enter="pop", exit="none", z=8, sfx="pop",
                 path=lambda t: {"s": 0.68 * (1 + 0.25 * math.exp(-max(0.0, t - t_no2) / 0.12) * (t >= t_no2))}))
    for k in range(4):
        it.append(It(STAR, t_no2 + 0.04 * k, T_SHOW + 0.14, (850, 990, 860, 1000)[k], (1050, 1120, 1800, 1760)[k],
                     0.42, enter="pop", exit="pop", z=6, sfx="sparkle" if k == 0 else None))
    # 2 SHOW. Three one-sentence prompts, three games, each slams in bigger: racing -> space -> my cat destroys
    #   the city (giant tabby boss) -> "Bro." -> "That's terrifying." (Just Needy shocked)
    t_mk, t_b1, t_sp, t_b2 = sh_("Make"), sh_("Boom"), sh_("A", 1), sh_("BOOM", 1)
    t_cat, t_bro, t_ter = sh_("A", 2), sh_("Bro"), sh_("Thats")
    words(it, [(sh_("Watch"), "WATCH THIS!"), (t_b1, "BOOM!"), (t_b2, "BOOM!!"), (t_cat + 0.3, "MY CAT...?"),
               (t_bro, "BRO."), (t_ter, "THAT'S|TERRIFYING!")], T_KNOW, size=250)
    prompts = [(sh_("Watch"), t_b1, "make me a racing game"), (t_b1 + 0.15, t_b2, "a space shooter"),
               (t_b2 + 0.15, t_bro, "my cat destroys the city")]
    for k, (p0, p1, txt) in enumerate(prompts):
        typ0 = (t_mk if k == 0 else (t_sp if k == 1 else t_cat)) - 0.05
        if k == 0:  # first prompt: big in the middle while he types, jumps to the top when the game appears
            up = lambda t, g=t_b1: {"y": lerp(1000, 720, ease_out(prog(t, g, g + 0.25))),
                                    "s": lerp(1.0, 0.8, ease_out(prog(t, g, g + 0.25)))}
            it.append(It(PROMPT_AT(typ0, max(0.4, p1 - typ0 - 0.25), txt), p0, p1, 540, 1000, 1.0, enter="snap",
                         exit="none", z=7, bob=0, path=up))
        else:
            it.append(It(PROMPT_AT(typ0, max(0.4, p1 - typ0 - 0.25), txt), p0, p1, 540, 720, 0.8, enter="snap",
                         exit="none", z=7, bob=0))
    games = [(t_b1, t_b2, CITY_B, 1.0), (t_b2, t_bro, SPACE, 1.0), (t_bro, T_KNOW + 0.14, CAT, 1.08)]
    for k, (g0, g1, st, sc) in enumerate(games):
        it.append(It(FLASH, g0, g0 + 0.16, 540, 960, 1.0, enter="none", exit="fade", z=9, bob=0, eout=0.16))
        it.append(It(st, g0, g1, 400 if sc == 1.0 else 410, 1330 if sc == 1.0 else 1370, 0.85 * sc, enter="none", exit="none", z=3, bob=0,
                     path=slam(g0, 0.85 * sc)))
    it.append(It(JN("point", L(Expr(look=(0.0, -0.6), mouth="grin"), tilt=-0.05)), sh_("Watch"), t_b1, 540, 1500,
                 1.0, enter="snap", exit="pop", z=4))
    it.append(It(JN_YAY(), t_b1, t_bro, 925, 1560, 0.58, enter="pop", exit="pop", z=8))
    it.append(It(JN_SHOCK(), t_bro, T_KNOW + 0.14, 925, 1520, 0.68, enter="pop", exit="pop", z=8, sfx="pop"))
    # 3 KNOW (teal): the new ChatGPT -> GPT-6.3 Astra badge -> just dropped -> one prompt -> playable games
    words(it, [(k_("Its"), "THE NEW|CHATGPT"), (k_("GPT63"), "GPT-6.3|ASTRA"), (k_("just"), "JUST|DROPPED!"),
               (k_("people"), "ONE PROMPT..."), (k_("getting"), "PLAYABLE|GAMES!"), (k_("right"), "RIGHT IN THE|BROWSER!")],
          T_GTA, size=220, color="#FFFFFF", ink="#063D30")
    it.append(It(JN("point", L(Expr(look=(0.6, -0.4), mouth="grin"), tilt=-0.05)), k_("Its"), k_("people"), 540, 1570,
                 1.0, enter="snap", exit="pop", z=4))
    it.append(It(_tag("NEW!", "#FFE14D", "#111111", 170), k_("new"), k_("GPT63"), 540, 1020, 1.0, -0.06,
                 enter="pop", exit="pop", z=3, sfx="pop"))
    it.append(It(BADGE, k_("GPT63"), k_("people"), 540, 1010, 1.0, enter="pop", exit="pop", z=3, sfx="pop"))
    it.append(It(_tag("DEC 11, 2026", "#FFFFFF", "#111111", 70), k_("just"), k_("people"), 540, 1225, 1.0, -0.03,
                 enter="pop", exit="pop", z=5, sfx="pop2"))
    it.append(It(PROMPT_FULL, k_("people"), k_("getting") + 0.1, 540, 1000, 0.95, enter="snap", exit="pop", z=3))
    fan = [(CITY_B, 192, 1180, -0.03), (CAT, 540, 1180, 0.0), (SPACE, 888, 1180, 0.03)]
    for k, (st, x, y, r) in enumerate(fan):
        it.append(It(st, k_("getting") + 0.1 * k, T_GTA + 0.14, x, y, 0.38, r, enter="pop", exit="none",
                     z=3 + (k == 1), sfx=f"pop{k + 3}"))
    # 4 THE OLD DAYS -> NEW ERA (gold): big games took hundreds of people (an army of tiny Just Needys pops in)
    #   and years (year counter 2013 -> 2026, GTA fans waited 13 years) -> NOW? ONE sentence (chat box, FLASH)
    #   -> ok it's not GTA (it's a cat) -> BUT STILL! (three games burst) -> a whole new era (Apollo 11 lifts off)
    t_mk2, t_hun, t_yrs, t_gta = g_("Making"), g_("hundreds"), g_("YEARS"), g_("GTA")
    t_now, t_one, t_ok, t_but, t_era = g_("Now"), g_("ONE", 1), g_("Okay"), g_("but"), g_("whole")
    T_G_END = T_C0 + 0.14
    words(it, [(t_mk2, "BIG GAMES|USED TO TAKE..."), (t_hun, "HUNDREDS|OF PEOPLE"), (t_yrs, "AND YEARS!"),
               (t_gta, "GTA FANS WAITED|13 YEARS!"), (t_now, "NOW?"), (t_one, "ONE SENTENCE."),
               (t_ok, "OK, IT'S|NOT GTA..."), (t_but, "BUT STILL!!"), (t_era, "A WHOLE|NEW ERA!")],
          T_C0, size=230, color="#FFFFFF", ink="#5A2A00")
    it.append(It(JN("think", L(Expr(look=(0.3, -0.5), brows=-0.6, mouth="flat"))), t_mk2, t_hun, 540, 1450, 0.9,
                 enter="snap", exit="pop", z=4))
    it.append(It(DEVBAR(t_mk2, t_hun), t_mk2, t_hun, 540, 960, 1.0, enter="pop", exit="pop", z=3, sfx="pop"))
    rnd = random.Random(9)
    army = [(130 + 117 * (k % 8) + rnd.uniform(-12, 12), 800 + 118 * (k // 8) + rnd.uniform(-10, 10)) for k in range(56)]
    dt_a = (t_yrs - t_hun - 0.35) / 7
    for k, (x, y) in enumerate(army):
        t0a = t_hun + (k // 8) * dt_a + rnd.uniform(0, 0.08)
        side = -1 if (k // 8) % 2 == 0 else 1
        ph, fr = rnd.uniform(0, 6.3), rnd.uniform(2.6, 3.6)
        run = (lambda t, x=x, y=y, t0a=t0a, side=side, ph=ph, fr=fr:
               {"x": lerp(x + side * 900, x, ease_out(prog(t, t0a, t0a + 0.3))),
                "y": y - 30 * abs(math.sin(2 * math.pi * fr * t + ph)),
                "rot": 0.18 * math.sin(2 * math.pi * fr * t / 2 + ph) - side * 0.3 * (1 - prog(t, t0a, t0a + 0.3)),
                "sx": -1.0 if side > 0 and t < t0a + 0.3 else 1.0})
        it.append(It(JN_MINI, t0a, t_yrs, x, y, 0.3, enter="none", exit="pop", z=4, bob=0, path=run,
                     sfx=("pop1", "pop2", "pop3", "pop4")[k // 8 % 4] if k % 8 == 0 else None))
    team = [12, 40, 90, 150, 230, 320, 410, 500]
    dt_t = (t_yrs - t_hun - 0.1) / len(team)
    for k, nv in enumerate(team):
        it.append(It(_tag(f"TEAM: {nv}" + ("!!" if k == len(team) - 1 else ""), "#FFE14D", "#111111", 110),
                     t_hun + 0.1 + k * dt_t, t_hun + 0.1 + (k + 1) * dt_t if k < len(team) - 1 else t_yrs,
                     540, 1720, 1.0 + 0.04 * k, (-0.04, 0.04)[k % 2], enter="snap" if k else "pop",
                     exit="none" if k < len(team) - 1 else "pop", z=6, bob=0, sfx="click" if k % 2 == 0 else None))
    years = list(range(2013, 2027))
    span = t_now - t_yrs - 0.1
    YEAR_TICKS.clear()
    for k, yv in enumerate(years):
        y0 = t_yrs + k * span / len(years)
        y1 = t_yrs + (k + 1) * span / len(years) if k < len(years) - 1 else t_now
        YEAR_TICKS.append(y0)
        last = k == len(years) - 1
        fly = (lambda t, y0=y0, y1=y1, last=last, k=k:
               {"x": lerp(1500, 540, ease_out(prog(t, y0, y0 + 0.12))) - (0 if last else 1600 * ease_in(prog(t, y1, y1 + 0.14))),
                "rot": 0.3 * (1 - ease_out(prog(t, y0, y0 + 0.14))) - (0 if last else 0.35 * prog(t, y1, y1 + 0.14))
                       + (-0.04, 0.04)[k % 2],
                "s": 1.0 + 0.15 * math.exp(-max(0.0, t - y0 - 0.12) / 0.08) * (t > y0 + 0.12)})
        it.append(It(_tag(str(yv), "#FFFFFF", "#111111", 230), y0, y1 + (0 if last else 0.14), 540, 1050, 1.0,
                     enter="none", exit="pop" if last else "none", z=3 if k == 0 else 5, bob=0, path=fly))
    it.append(It(GTA6, t_gta, t_now, 540, 690, 0.72, enter="none", exit="pop", z=6, bob=0.5,
                 path=lambda t: {"s": 0.72 * back_out(prog(t, t_gta, t_gta + 0.3), 2.0),
                                 "rot": 0.35 * (1 - ease_out(prog(t, t_gta, t_gta + 0.3))) - 0.04}))
    t_half = t_yrs + span * 0.45
    pace = lambda t, t0=t_yrs: {"x": 540 + 250 * math.sin(2 * math.pi * (t - t0) / 1.5),
                                "sx": 1.0 if math.cos(2 * math.pi * (t - t0) / 1.5) >= 0 else -1.0}
    it.append(It(JN("slump", L(Expr(look=(0.0, 0.3), mouth="frown"), angry=True)), t_yrs, t_half, 540, 1480,
                 1.0, enter="snap", exit="none", z=4, path=pace))
    it.append(It(JN("slump", L(Expr(look=(0.0, 0.3), mouth="frown"), angry=True), costume="beard"), t_half, t_now,
                 540, 1480, 1.0, enter="none", exit="pop", z=4, path=pace, sfx="poof"))
    it.append(It(PROMPT_AT(t_now + 0.05, max(0.4, t_one - t_now - 0.1), "make me a racing game"), t_now, t_ok, 540,
                 960, 1.0, enter="snap", exit="none", z=3, bob=0,
                 path=lambda t: {"s": 1.0 + 0.12 * math.exp(-max(0.0, t - t_one) / 0.12) * (t >= t_one)}))
    it.append(It(FLASH, t_one, t_one + 0.16, 540, 960, 1.0, enter="none", exit="fade", z=9, bob=0, eout=0.16))
    it.append(It(JN_YAY(), t_now, t_ok, 540, 1480, 1.0, enter="snap", exit="none", z=4))
    it.append(It(CAT, t_ok, t_but, 560, 1020, 0.6, 0.04, enter="snap", exit="none", z=3, sfx="pop"))
    it.append(It(JN("shrug", L(Expr(look=(-0.5, 0.2), brows=0.3, mouth="smile"), eyes="squint", tilt=0.12)), t_ok,
                 t_but, 230, 1620, 0.7, enter="snap", exit="none", z=5))
    it.append(It(_tag("(IT'S A CAT)", "#FFFFFF", "#111111", 64), t_ok + 0.35, t_but, 760, 1640, 1.0, -0.06,
                 enter="pop", exit="none", z=6, sfx="pop2"))
    burst3 = [(CITY_B, 192, 940, -0.03), (SPACE, 888, 940, 0.03), (CAT, 540, 940, 0.0)]
    for k, (st, x, y, r) in enumerate(burst3):
        it.append(It(st, t_but + 0.05 * k, t_era, x, y, 0.38, r, enter="pop", exit="none", z=3 + (k == 2),
                     sfx=f"pop{k + 4}"))
    it.append(It(JN_YAY(), t_but, t_era, 540, 1560, 0.95, enter="snap", exit="none", z=5))
    lift = lambda t: {"y": lerp(2500, 1170, ease_out(prog(t, t_era, t_era + 0.5))) + 6 * math.sin(t * 70) * (t > t_era),
                      "s": 0.82 + 0.03 * prog(t, t_era, T_G_END)}
    it.append(It(APOLLO, t_era, T_G_END, 540, 1170, 0.82, -0.03, enter="none", exit="none", z=3, bob=0, path=lift,
                 sfx="whoosh"))
    it.append(It(_tag("APOLLO 11, 1969", "#FFFFFF", "#111111", 50), t_era + 0.4, T_G_END, 760, 1690, 1.0, 0.05,
                 enter="pop", exit="none", z=6))
    # 5 CATCH (grey, deadpan): the catch? -> not on the free plan (lock) -> still glitches (bug walks on the game)
    t_gl = c_("still")
    words(it, [(c_("The"), "THE CATCH?"), (c_("not"), "NOT ON THE|FREE PLAN"), (t_gl, "STILL GLITCHES|SOMETIMES")],
          T_BIG, size=230, color="#FFFFFF", ink="#222222")
    it.append(It(JN("slump", L(Expr(look=(0.0, 0.1), mouth="flat")), talk=False), c_("The"), T_BIG + 0.14,
                 540, 1580, 0.95, enter="snap", exit="pop", z=4))
    it.append(It(LOCK, c_("not"), t_gl, 540, 930, 1.0, enter="pop", exit="pop", z=3, sfx="thud"))
    gl = lambda t: 1.0 if (int(t * 7) % 3 == 0) else 0.25
    it.append(It(game_window("clip_cat", N_CAT, "cat-destroys-city.html", t_off=3.0, glitch=gl), t_gl, T_BIG + 0.14,
                 460, 950, 0.62, 0.04, enter="snap", exit="pop", z=3))
    it.append(It(LADYBUG, t_gl + 0.2, T_BIG + 0.14, 0, 0, 0.75, enter="none", exit="pop", z=6, bob=0,
                 path=lambda t: {"x": lerp(1250, 540, ease_out(prog(t, t_gl + 0.2, t_gl + 0.9))),
                                 "y": 880 + 12 * math.sin(t * 20), "rot": -1.6 + 0.08 * math.sin(t * 30)}))
    it.append(It(_tag("BUG!", "#FF3B3B", "#FFFFFF", 90), t_gl + 0.7, T_BIG + 0.14, 915, 1080, 1.0, 0.1,
                 enter="pop", exit="pop", z=7, sfx="pop"))
    # 6 BIG: text (clay tablet) -> pictures (Van Gogh) -> videos (1887 gallop) -> games, a staircase
    #   -> WHAT'S NEXT?! (Milky Way photo, Just Needy looks up)
    steps = [(b_("Text"), TABLET, 275, 1000, 0.7), (b_("pictures"), VANGOGH, 805, 1000, 0.6),
             (b_("videos"), player(lambda t: (t * 12, 0), 640), 275, 1560, 0.6),
             (b_("now"), game_window("clip_cat", N_CAT, "cat-destroys-city.html", t_off=5.0), 805, 1560, 0.46)]
    words(it, [(b_("Text"), "TEXT"), (b_("pictures"), "PICTURES"), (b_("videos"), "VIDEOS"),
               (b_("now"), "NOW WHOLE|GAMES!"), (T_NEXT + 0.05, "WHAT'S|NEXT?!")], T_JOKE, size=240)
    for k, (t0, st, x, y, s) in enumerate(steps):
        it.append(It(st, t0, T_NEXT, x, y, s, (-0.06, 0.05, -0.04, 0.06)[k], enter="pop", exit="pop", z=3,
                     sfx=f"pop{k + 2}"))
    it.append(It(JN("shrug", L(Expr(look=(0.0, -1.0), brows=0.9, mouth="o"))), T_NEXT, T_JOKE + 0.14, 540, 1450,
                 1.1, enter="slide_d", exit="pop", z=3))
    for k in range(10):
        a = math.pi * (1.1 + k * 0.8 / 9)
        it.append(It(STAR, T_NEXT + 0.15 + 0.04 * k, T_JOKE + 0.14, 540 + 400 * math.cos(a), 1180 + 360 * math.sin(a),
                     0.45, enter="pop", exit="pop", z=5, sfx="sparkle" if k % 4 == 0 else None))
    # 7 JOKE: probably making my videos (an AI video of Just Needy) -> "Wait." (zoom on his scared face)
    t_wait = j_("Wait")
    words(it, [(j_("Probably"), "PROBABLY MAKING|MY VIDEOS..."), (t_wait, "WAIT.")], T_END, size=220)
    it.append(It(AI_VIDEO, j_("Probably"), t_wait, 640, 1000, 1.0, 0.04, enter="pop", exit="none", z=3, sfx="pop"))
    it.append(It(_tag("MADE BY AI", "#7CFFB2", "#111111", 60), j_("Probably") + 0.3, t_wait, 760, 1420, 1.0, 0.04,
                 enter="pop", exit="pop", z=5))
    it.append(It(JN_SUS(), j_("Probably"), t_wait, 220, 1500, 0.8, enter="slide_l", exit="none", z=4))
    it.append(It(JN_SHOCK(False), t_wait, T_END + 0.14, 540, 1250, 1.5, enter="snap", exit="pop", z=4, sfx="boom"))
    # 8 END: what game would YOU make? (empty chat box) -> tell me -> like -> before it replaces me -> loop
    words(it, [(e_("So"), "WHAT GAME WOULD|YOU MAKE?"), (e_("Tell"), "TELL ME!"), (e_("hit"), "HIT LIKE"),
               (e_("before"), "BEFORE IT|REPLACES ME!")], T_LOOP + 0.05, size=230, exit="pop")
    it.append(It(PROMPT_AT(e_("So") + 0.25, 1.1, "a game where..."), e_("So"), e_("hit"), 540, 900, 0.95,
                 enter="snap", exit="pop", z=3))
    it.append(It(JN("point", L(Expr(look=(0.0, -0.4), mouth="smile"))), e_("So"), e_("hit"), 540, 1450, 1.0,
                 enter="snap", exit="none", z=4))
    t_liked = e_("like") + 0.12
    it.append(It(LIKE, e_("hit"), t_liked, 540, MID, 1.3, enter="snap", exit="none", z=3, sfx="pop"))
    it.append(It(LIKED, t_liked, T_LOOP + 0.05, 540, MID - 150, 1.3, enter="none", exit="pop", z=3, sfx="click"))
    it.append(It(JN("shrug", L(Expr(look=(0.7, 0.1), mouth="o"), eyes="shock", sweat=True, tilt=-0.12)),
                 e_("before"), T_LOOP + 0.05, 380, 1500, 0.75, enter="slide_l", exit="slide_r", z=5))
    it.append(It(AI_VIDEO, e_("before") + 0.1, T_LOOP + 0.05, 830, 1480, 0.5, -0.06, enter="slide_r", exit="slide_r",
                 z=5))
    # loop: on the last "and" the giant-cat game slams back in (= frame 0)

    # no empty frames between main pictures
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
WHIPS = [S(l) - 0.1 for l in ("show", "know", "gta", "catch", "big", "joke", "end")]
WHIP = 0.13


def whip(t):
    """Whip-pan between lines: the old shot flies out to the left, the new one flies in from the right."""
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
PUNCHES = [(0.12, 0.2), (_W("hook", "This"), 0.08), (_W("hook", "ONE"), 0.12), (_W("hook", "NO", 1), 0.24), (_W("show", "Boom"), 0.14),
           (_W("show", "BOOM", 1), 0.18), (_W("show", "Bro"), 0.22), (_W("know", "GPT63"), 0.08),
           (_W("know", "getting"), 0.07), (_W("gta", "ONE", 1), 0.16), (_W("gta", "but"), 0.18), (_W("gta", "whole"), 0.1),
           (_W("catch", "not"), 0.06), (_W("big", "now"), 0.08), (T_NEXT, 0.12), (_W("joke", "Wait"), 0.25),
           (_W("end", "like"), 0.07)]
SHAKES = [(0.1, 0.6, 34), (_W("hook", "ONE"), 0.3, 16), (_W("hook", "NO", 1), 0.7, 26),
          (_W("show", "Boom"), 0.4, 22), (_W("show", "BOOM", 1), 0.5, 30), (_W("show", "Bro"), 0.9, 34),
          (_W("gta", "ONE", 1), 0.4, 22), (_W("gta", "but"), 0.6, 30), (_W("gta", "whole"), 1.2, 12), (T_NEXT, 0.5, 16),
          (_W("joke", "Wait"), 0.4, 20), (_W("catch", "still"), 0.6, 8)] + [(t + 0.1, 0.15, 5) for t in YEAR_TICKS]
EXTRA_SFX = [("impact", 0.1), ("boom", 0.1), ("click", _W("hook", "NO", 1) - 0.15), ("riser", _W("hook", "NO", 1) - 0.45),
             ("impact", _W("hook", "NO", 1)), ("boom", _W("hook", "NO", 1)),
             ("riser", _W("show", "Boom") - 0.4), ("impact", _W("show", "Boom")), ("boom", _W("show", "Boom")),
             ("riser", _W("show", "BOOM", 1) - 0.4), ("impact", _W("show", "BOOM", 1)), ("boom", _W("show", "BOOM", 1)),
             ("riser", _W("show", "Bro") - 0.45), ("impact", _W("show", "Bro")), ("rumble", _W("show", "Bro") - 0.1),
             ("boom", _W("show", "Bro")), ("shimmer", _W("know", "GPT63")), ("rip", T_KNOW), ("rip", T_GTA),
             ("thud", _W("gta", "GTA")), ("boom", _W("gta", "ONE", 1)), ("boom", _W("gta", "but")), ("rumble", _W("gta", "whole")), ("rip", T_C0),
             ("crack", _W("catch", "still")), ("rip", T_BIG), ("shimmer", T_NEXT), ("rip", T_JOKE)] \
    + [("whoosh", tw - 0.12) for tw in WHIPS] + [("yeartick", t) for t in YEAR_TICKS] \
    + [("crawl", _W("gta", "hundreds"))]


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
    for i in ITEMS:  # a key click for every typed letter of a visible chat box
        ty = getattr(i.st, "typing", None)
        if ty and ty[0] < 1e8:
            t0, dur, n_all = ty
            ev += [("key", round(t0 + dur * k / n_all, 3)) for k in range(n_all)
                   if i.t0 <= t0 + dur * k / n_all < i.t1]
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
        im = Image.open(os.path.join(IMG_EARTH, "milkyway_bg.jpg")).convert("RGB")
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
