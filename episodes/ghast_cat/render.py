"""Titles, HUD and final compositing for the Minecraft Ghast short (1080x1920, 30 fps).

The picture is a real 3D block world (world/shots.js on world/kit.js, rendered frame by frame by world/render.mjs with
the game's own textures); this file lays the big spoken titles, the game HUD and the subscribe button over it.
Every beat is keyed to a narration word (build/ghast_cat/timing.json).

usage: node episodes/ghast_cat/world/render.mjs --workers=4 --worker=K      (K = 0..3, resumable)
       python -m episodes.ghast_cat.render sfx | video
       node .../render.mjs --stills=mid   then   python -m episodes.ghast_cat.render stills
"""
import functools
import json
import math
import os
import subprocess
import sys

import cairo
from PIL import Image

from cinecode.core import back_out, ease_in, ease_out, noise1, prog, smooth
from episodes.jeans_pocket import art as A

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUILD = os.path.join(ROOT, "build", "ghast_cat")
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


IMG = os.path.join(ROOT, "assets", "img", "ghast")
TOP_SAFE = 200


def safe_y(st, sc, y):
    return max(y, TOP_SAFE + st[2] * sc * 1.08)


def title(it, t0, t1, txt, y=300, size=230, tilt=0.0, sfx="", **kw):
    st = T(txt, size, kw.get("color", "#FF0000"), kw.get("ink", "#111111"), tilt)
    sc = min(1.0, 960 / (2 * st[1]))
    it.append(It(st, t0 - 0.03, t1, 540, safe_y(st, sc, y), sc, enter=kw.get("enter", "pop"),
                 exit=kw.get("exit", "pop"), z=9, sfx=sfx, bob=0.6, ein=kw.get("ein", 0.24)))
    it[-1].txt = txt


# ------------------------------------------------------------------ the 3D world is rendered by world/render.mjs
T_L1 = E("mic") + 0.18            # "Listen.": the real Ghast cry plays twice in the gap, over the Ghast, then over the cat
T_L2 = T_L1 + 0.85
SUB_CLICK = E("end") - 0.95
SUB = A.sticker("subscribe_big", 860, 320, lambda c: (c.scale(2.6, 2.6), A.draw_subscribe(c)))
WH = dict(color="#FFFFFF", ink="#16181F")
YE = dict(color="#FFD21F", ink="#2A1606")


def build_items():
    """Big titles only on the five hits (the user wants the world visible); the rest is one small line of captions."""
    it = []
    big = [(-0.3, WD("hook", "The"), "OW!", {}), (WD("hook", "CAT"), WD("hook", "and"), "CAT?!", {}),
           (WD("rant", "MINUTES"), E("rant") + 0.1, "MINUTES!!", WH), (WD("refuse", "refused"), WD("refuse", "do"), "REFUSED", {}),
           (WD("proof", "Ballad"), E("proof") + 0.2, "BALLAD OF|THE CATS", YE)]
    for t0, t1, txt, kw in big:
        title(it, t0, t1, txt, y=300, size=250, tilt=-0.03, enter="snap" if t0 > 0 else "none", exit="pop", **kw)
    BIG.extend((t0, t1) for t0, t1, _, _ in big)
    press = lambda t: 1 - 0.14 * math.sin(math.pi * prog(t, SUB_CLICK - 0.08, SUB_CLICK + 0.14))
    it.append(It(SUB, WD("end", "And"), DUR + 1, 540, 430, 0.95, enter="pop", exit="none", z=4,
                 path=lambda t: {"s": 0.95 * (1 + 0.03 * math.sin(t * 8)) * press(t)}))
    return it


# ------------------------------------------------------------------ small captions, one line, in the game's chat style
def build_caps(max_chars=23):
    """Phrase by phrase, split into even lines (no orphan words); the big hits are not repeated."""
    caps, starts = [], [a for a, _ in BIG]
    for l in LN:
        ws = LN[l]["words"]
        segs, cur = [], []
        for wd, t0 in ws:
            if cur and any(abs(t0 - a) < 0.02 for a in starts):
                segs.append(cur)
                cur = []
            cur.append((wd, t0))
            if wd[-1] in ".!?," and (len(" ".join(x for x, _ in cur)) > 5 or t0 < 0.2) or any(abs(t0 - a) < 0.02 for a in starts):
                segs.append(cur)
                cur = []
        segs += [cur] if cur else []
        for sg in segs:
            n = -(-len(" ".join(x for x, _ in sg)) // max_chars)
            goal, line, left = len(" ".join(x for x, _ in sg)) / n, [], n
            for wd, t0 in sg:
                now = " ".join(x for x, _ in line)
                if line and left > 1 and len(now) + len(wd) / 2 + 1 > goal:
                    caps.append([line[0][1], None, now])
                    line, left = [], left - 1
                line.append((wd, t0))
            caps.append([line[0][1], None, " ".join(x for x, _ in line)])
        caps.append([E(l) + 0.12, None, ""])
    caps += [[T_L1, None, "[ Ghast ]"], [T_L2, None, "[ Cat ]"]]
    caps.sort(key=lambda c: c[0])
    for c, nx in zip(caps, caps[1:] + [[DUR + 1]]):
        c[1] = nx[0]
    return [c for c in caps if c[2]]


def draw_caption(cx, t):
    if any(a <= t < b for a, b in BIG):
        return
    for t0, t1, txt in CAPS:
        if t0 - 0.03 <= t < t1 - 0.03:
            break
    else:
        return
    txt = txt.rstrip(",")
    cx.select_font_face("Jersey 10", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    cx.set_font_size(112)
    tw = cx.text_extents(txt).x_advance
    s = min(1.0, 940 / tw) * (0.9 + 0.1 * back_out(prog(t, t0 - 0.03, t0 + 0.12), 2.2))
    cx.save()
    cx.translate(W / 2, CAP_Y)
    cx.scale(s, s)
    cx.move_to(-tw / 2, 32)
    cx.text_path(txt)
    path = cx.copy_path()
    cx.new_path()
    cx.translate(6, 7)                                         # the game's hard drop shadow
    cx.append_path(path)
    cx.set_source_rgba(0.05, 0.05, 0.07, 0.9)
    cx.set_line_width(14)
    cx.set_line_join(cairo.LINE_JOIN_ROUND)
    cx.stroke_preserve()
    cx.fill()
    cx.translate(-6, -7)
    cx.append_path(path)
    cx.set_source_rgb(0.07, 0.07, 0.09)
    cx.set_line_width(12)
    cx.stroke_preserve()
    cx.set_source_rgb(*((1.0, 0.86, 0.25) if txt[0] == "[" else (1, 1, 1)))
    cx.fill()
    cx.restore()


BIG, CAP_Y = [], 1480
ITEMS = build_items()
CAPS = build_caps()
_w = WD
FIREBALLS = [_w("know", "throws") - 0.06 + d for d in (0.02, 0.42, 0.86, 1.24)]
CATS_IN = [_w("refuse", "when") + 0.1 + 0.17 * k for k in range(9)]


def _sound_plan():
    """(sound, time, peak level): only the game's own sounds, each on something seen. No explosion boom (channel rule)."""
    h, k_, c_, m_, r_, f_, p_, e_ = [(lambda wd, n=0, l=l: WD(l, wd, n)) for l in
                                    ("hook", "know", "cat", "mic", "rant", "refuse", "proof", "end")]
    ev = [("Player_hurt1", 0.0, .8), ("fireball4", 0.03, .55), ("Netherrack_break1", 0.3, .75), ("Fizz", 0.42, .16),
          ("charge", h("The"), .6), ("fireball4", h("Minecraft"), .3), ("Netherrack_break3", h("Minecraft") + .4, .4),
          ("Item_Frame_add_item1", h("CAT") - .03, .6), ("Cat_idle2", h("CAT") + .12, .62),
          ("idle1", k_("cries") - .05, .5)]
    ev += [(f"Netherrack_step{1 + i % 4}", S("know") + .02 + .27 * i, .55) for i in range(4)]
    for i, t in enumerate(FIREBALLS):
        ev += [("fireball4", t, .42 if i % 2 == 0 else .3)]
    ev += [("Netherrack_break1", FIREBALLS[1] + .02, .6), ("Player_hurt2", FIREBALLS[3] + .5, .5)]
    # the music guy: a real note block riff over the bed, then the cat
    ev += [(f"pling{n}", S("cat") + .12 + .2 * i, .3) for i, n in enumerate((0, 4, 7, 12, 7, 12))]
    ev += [("Cloth_dig1", c_("had") + .37, .45), ("Cat_idle1", c_("cat") + .12, .5), ("Cat_purr1:1.5", c_("if"), .42)]
    ev += [(f"Cloth_dig{1 + i}", c_("bothered") + .1 + .48 * i, (.6, .45, .6)[i]) for i in range(3)]
    ev += [("Cat_hiss1:0.7", c_("he", 1) - .03, .6), ("Cat_purr1:1.1", S("mic"), .35),
           ("Wood_dig1", m_("microphone") - .45, .75), ("idle1", T_L1, .95), ("idle5:1.36", T_L2, .95)]
    ev += [("Strong_attack1", S("rant") + .06, .65), ("Strong_attack3", S("rant") + .54, .65), ("hurt1:0.6", S("rant") + .1, .45),
           ("Cat_purr1:1.3", r_("Thats", 1), .35), ("fireball4", r_("MINUTES") + .05, .8), ("Netherrack_break3", r_("MINUTES") + .12, .8),
           ("Fizz", E("rant") + .02, .3)]
    ev += [(f"Grass_hit{1 + i % 4}", S("refuse") + .28 * i, .3) for i in range(5)]
    ev += [("Pop", t, .5) for t in CATS_IN[::2]] + [("Cat_baby_ambient1", f_("added") + .1, .4), ("Cat_idle3", f_("real") + .15, .4)]
    ev += [("Item_Frame_add_item1", f_("same"), .45), ("Cat_idle4", f_("refused") + .05, .5), ("Strong_attack3", f_("do") + .03, .5),
           ("Wood_hit1", f_("do") + .4, .35), ("portal:1.6", f_("so"), .3), ("Cat_idle1", f_("borrow") + .1, .4),
           ("Cat_baby_ambient3", f_("other") + .15, .4), ("Cat_idle2", f_("from") + .1, .36)]
    ev += [("Pop", S("proof"), .3), ("Item_Frame_add_item1", p_("called") + .04, .6)]
    ev += [(f"pling{n}", p_("Ballad") + .14 * i, .34) for i, n in enumerate((0, 4, 7, 12, 16, 12, 7, 12))]
    ev += [("Cat_idle3", p_("Cats") - .2, .4), ("idle5:0.9", e_("screams"), .4), ("Cat_purr1:0.8", e_("you", 1), .35),
           ("Click", SUB_CLICK, .95), ("Random_levelup:1.0", SUB_CLICK + .06, .45)]
    # the air of the Nether and its lava, only under the Nether shots and gone before the end
    nether = [(0.5, S("cat")), (S("rant"), S("refuse") - .1), (S("proof"), E("end") - .2)]
    ev += [(f"bed:{b - a:.2f}", a, .2) for a, b in nether]
    return [e for e in ev if e[2] > 0]


# ------------------------------------------------------------------ the game's own HUD (hearts + hotbar)
TEX = os.path.join(IMG, "tex")
HUD = [(-1, _w("hook", "is"), 5), (S("know"), S("cat"), 10), (S("rant") - 0.06, _w("rant", "Thats", 1) - 0.05, 8), (S("end") - 0.08, DUR + 1, 9)]
HITS = [0.0, FIREBALLS[3] + 0.5, _w("rant", "MINUTES") + 0.1]


@functools.lru_cache(None)
def _icon(name, scale, grey=False):
    im = Image.open(os.path.join(TEX if name in ("heart.png", "hotbar.png", "pickaxe.png") else IMG, name)).convert("RGBA")
    if name == "hotbar.png":
        im = im.resize((182, 22), Image.NEAREST)
    elif name != "heart.png":
        im = im.resize((16, 16), Image.NEAREST)
    if grey:
        im = Image.merge("RGBA", [c.point(lambda v: v // 5) for c in im.split()[:3]] + [im.split()[3]])
    im = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
    r, g, b, a = im.split()
    from PIL import ImageChops as I
    buf = bytearray(Image.merge("RGBA", [I.multiply(b, a), I.multiply(g, a), I.multiply(r, a), a]).tobytes())
    return cairo.ImageSurface.create_for_data(buf, cairo.FORMAT_ARGB32, im.width, im.height)


def draw_hud(cx, t):
    for t0, t1, hearts in HUD:
        if t0 <= t < t1:
            break
    else:
        return
    k, x0, y0 = 4, (W - 182 * 4) // 2, 1640
    hit = max([1 - (t - q) / 0.6 for q in HITS if q <= t < q + 0.6] or [0])
    if t0 <= HITS[1] <= t < t1:
        hearts = 6
    for n in range(10):
        dy = round(noise1(t * 14 + n * 3.1, 5) * (4 + 16 * hit)) if hearts < 7 or hit else 0
        cx.set_source_surface(_icon("heart.png", k, n >= hearts), x0 + n * 8 * k, y0 - 52 + dy)
        cx.paint()
    cx.set_source_surface(_icon("hotbar.png", k), x0, y0)
    cx.paint_with_alpha(0.92)
    for slot, f in enumerate(("pickaxe.png", "Fire_Charge_JE2_BE2.png", "Music_Disc_Cat_JE1_BE1.png")):
        cx.set_source_surface(_icon(f, k), x0 + (3 + 20 * slot) * k, y0 + 3 * k)
        cx.paint()
    cx.rectangle(x0 - 3, y0 - 3, 23 * k, 22 * k + 6)          # the selected slot
    cx.set_source_rgb(0.95, 0.95, 0.95)
    cx.set_line_width(9)
    cx.stroke()


def overlay(t):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cx = cairo.Context(s)
    hurt = max([0.55 * (1 - (t - q) / 0.45) for q in HITS if q <= t < q + 0.45 and not S("cat") - 0.07 <= t < S("mic")] or [0])
    if hurt:                                                   # red damage frame
        g = cairo.RadialGradient(W / 2, H / 2, 420, W / 2, H / 2, 1150)
        g.add_color_stop_rgba(0, 1, 0, 0, 0)
        g.add_color_stop_rgba(1, 0.9, 0, 0, hurt)
        cx.set_source(g)
        cx.paint()
    draw_hud(cx, t)
    draw_caption(cx, t)
    for i in ITEMS:
        i.draw(cx, t)
    s.flush()
    return s


def frame_img(t, world):
    im = Image.open(world).convert("RGBA")
    ov = Image.frombuffer("RGBa", (W, H), bytes(overlay(t).get_data()), "raw", "BGRa", 0, 1)
    ov = ov.convert("RGBA")
    im.alpha_composite(ov)
    return im.convert("RGB")


def sfx_events():
    return sorted([(n, round(max(0.0, t), 3), g) for n, t, g in _sound_plan()], key=lambda e: e[1])


def _render(n):
    return frame_img(n / FPS, os.path.join(BUILD, "world", f"f{n:05d}.jpg")).tobytes()


def video():
    from multiprocessing import Pool
    n = int(math.ceil(DUR * FPS))
    out = os.path.join(BUILD, "video_silent.mp4")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-maxrate", "13M",
                          "-bufsize", "26M", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    with Pool(3) as pool:
        for k, buf in enumerate(pool.imap(_render, range(n), chunksize=4)):
            p.stdin.write(buf)
            if k % 200 == 0:
                print(f"  frame {k}/{n}", flush=True)
    p.stdin.close()
    p.wait()
    print(out, n, "frames")


if __name__ == "__main__":
    if sys.argv[1] == "sfx":
        json.dump(sfx_events(), open(os.path.join(BUILD, "sfx.json"), "w"), indent=0)
    elif sys.argv[1] == "stills":                             # titles + HUD over build/ghast_cat/stills/sNNNNN.jpg
        import glob
        for f in sorted(glob.glob(os.path.join(BUILD, "stills", "s*.jpg"))):
            frame_img(int(os.path.basename(f)[1:6]) / 100, f).save(f, quality=90)
    elif sys.argv[1] == "video":
        json.dump(sfx_events(), open(os.path.join(BUILD, "sfx.json"), "w"), indent=0)
        video()
