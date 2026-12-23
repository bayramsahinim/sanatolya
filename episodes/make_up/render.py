"""Captions, HUD and final compositing for the How to Make Up short (1080x1920, 30 fps).

The picture is a real 3D block world (world/shots.js on the Ghast Short's kit, rendered frame by frame by world/render.mjs with
the game's own textures); this file lays one line of captions, the game HUD and the subscribe button over it
(no titles at the top: the user had them removed).
Every beat is keyed to a narration word (build/make_up/timing.json).

usage: node episodes/make_up/world/render.mjs --workers=4 --worker=K      (K = 0..3, resumable)
       python -m episodes.make_up.render sfx | video
       node .../render.mjs --stills=mid   then   python -m episodes.make_up.render stills
"""
import functools
import json
import math
import os
import subprocess
import sys

import cairo
from PIL import Image

from cinecode.core import back_out, noise1, prog
from episodes.make_up.script import GIRL

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUILD = os.path.join(ROOT, "build", "make_up")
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


IMG = os.path.join(ROOT, "assets", "img", "makeup")

# ------------------------------------------------------------------ the 3D world is rendered by world/render.mjs
LAND, PAN, RUN = 0.92, WD("s2", "Panic") - 0.06, WD("s6", "RUN") - 0.06      # same as in world/shots.js
DIA, TURN, SWD, TOSS = WD("s4", "DIAMOND") - 0.06, E("oops") + 0.32, E("oops") + 0.72, E("s3") + 0.42
SUB_ON, SUB_OFF = WD("end", "and"), E("end") + 0.05
SUB_CLICK = WD("end", "subscribe") + 0.5


@functools.lru_cache(None)
def button(px=8, bw=76, bh=20):
    """The game's own menu button (bevelled pixels, hard text shadow), in subscribe red."""
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, bw * px, bh * px)
    c = cairo.Context(surf)

    def rect(x, y, w_, h_, col):
        c.set_source_rgb(*col)
        c.rectangle(x * px, y * px, w_ * px, h_ * px)
        c.fill()
    c.set_antialias(cairo.ANTIALIAS_NONE)
    rect(0, 0, bw, bh, (0.03, 0.02, 0.02))
    for y in range(1, bh - 1):
        for x in range(1, bw - 1):
            v = 1 + 0.07 * (((x * 7919 + y * 104729 + x * y * 31) % 17) / 8 - 1)
            rect(x, y, 1, 1, (0.74 * v, 0.13 * v, 0.12 * v))
    rect(1, 1, bw - 2, 1, (1.0, 0.45, 0.42))
    rect(1, 1, 1, bh - 3, (1.0, 0.45, 0.42))
    rect(1, bh - 3, bw - 2, 2, (0.40, 0.05, 0.05))
    c.set_antialias(cairo.ANTIALIAS_DEFAULT)
    c.select_font_face("Jersey 10", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(136)
    tw = c.text_extents("Subscribe").x_advance
    for d, col in ((px, (0.22, 0.03, 0.03)), (0, (1, 1, 1))):
        c.move_to(bw * px / 2 - tw / 2 + d, bh * px / 2 + 36 + d)
        c.set_source_rgb(*col)
        c.show_text("Subscribe")
    return surf


def draw_subscribe(cx, t):
    t0 = SUB_ON - 0.03
    if t < t0 or t >= SUB_OFF:
        return
    press = 1 - 0.12 * math.sin(math.pi * prog(t, SUB_CLICK - 0.08, SUB_CLICK + 0.14))
    k = back_out(prog(t, t0, t0 + 0.24), 2.0) * (1 + 0.025 * math.sin(t * 8)) * press
    if k > 0.01:
        cx.save()
        cx.translate(W / 2, SUB_Y)
        cx.scale(k, k)
        b = button()
        cx.set_source_surface(b, -b.get_width() / 2, -b.get_height() / 2)
        cx.paint()
        cx.restore()


# ------------------------------------------------------------------ small captions, one line, in the game's chat style
def build_caps(max_chars=23):
    """Phrase by phrase, split into even lines (no orphan words); the hits get a line of their own, in yellow."""
    caps, starts, solo = [], HIT, HIT
    for l in LN:
        ws = LN[l]["words"]
        segs, cur = [], []
        for wd, t0 in ws:
            if cur and any(abs(t0 - a) < 0.02 for a in starts):
                segs.append(cur)
                cur = []
            cur.append((wd, t0))
            if wd[-1] in ".!?," and (len(" ".join(x for x, _ in cur)) > 4 or t0 < 0.2) or any(abs(t0 - a) < 0.02 for a in solo):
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
    caps.sort(key=lambda c: c[0])
    for c, nx in zip(caps, caps[1:] + [[DUR + 1]]):
        c[1] = nx[0]
    return [c for c in caps if c[2]]


def draw_caption(cx, t):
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
    cx.set_source_rgb(*((1.0, 0.86, 0.25) if t0 in HIT else (1.0, 0.62, 0.82) if any(S(l) - .1 < t0 < E(l) for l in GIRL) else (1, 1, 1)))
    cx.fill()
    cx.restore()


CAP_Y, SUB_Y = 1480, 400
HIT = [WD("s2", "Panic"), WD("s4", "DIAMOND"), WD("s6", "RUN")]
CAPS = build_caps()


def _sound_plan():
    """(sound, time, peak level): only the game's own sounds, each on something seen. M_x = assets/audio/mc_makeup,
    plingN / harpN = note blocks. No boom / thud / whoosh, no explosion: the video ends on the hiss."""
    GIVE, ROOM, WIDE = WD("s4", "Give") - .06, WD("s5", "from") - .12, WD("con", "Youre") - .06
    ev = [("Player_hurt1", 0.0, .5), ("M_Wooden_Door_open3", 0.0, .5), ("M_Sweep_attack3", .12, .3), ("Grass_hit2", LAND, .8), ("Cloth_dig1", LAND + .02, .6), ("Player_hurt2", LAND + .03, .34),
          ("M_Wooden_Door_close2", LAND + .18, .9), ("Wood_hit1", LAND + .24, .5), ("Cloth_dig2", LAND + .22, .5)]
    ev += [("Pop", S("s1") + .1, .3), ("Cloth_dig3", S("s1") + .6, .3), ("M_Bat_idle1", E("what") + .3, .22), ("Pop", E("what") + .5, .3)]
    ev += [("Click", S("s2") - .04, .4)] + [(f"Grass_hit{1 + k % 4}", PAN + .3 + .13 * k, .34) for k in range(int((S("s3") - PAN - .74) / .13))]
    ev += [(f"harp{n}", S("s3") + .1 + .17 * i, .26) for i, n in enumerate((0, 4, 7, 12))] + [("Pop", E("s3") + .06, .45), ("Cloth_dig1", TOSS, .5), ("M_Villager_deny2", TOSS + .08, .34), ("Grass_hit3", TOSS + .42, .4)]
    ev += [("M_Equip_diamond2", GIVE, .5), ("Random_levelup", DIA, .42), ("M_Amethyst_shimmer:1.6", DIA, .4)] + [(f"pling{n}", DIA + .08 * i, .3) for i, n in enumerate((0, 4, 7, 12, 16, 19, 24))]
    ev += [("Pop", S("aww") + .16 * k, .3) for k in range(3)] + [("M_Amethyst_place1", WD("aww", "Where"), .3)]
    ev += [("Click", S("s5") - .04, .4), ("M_Chest_open", ROOM, .45), ("M_Equip_diamond2", ROOM + .32, .4), ("M_Chest_close1", ROOM + .84, .6)]
    ev += [("harp-12", TURN, .34), ("harp-11", TURN + .2, .34), ("M_Equip_iron1", SWD - .03, .7), ("M_Sweep_attack1", SWD + .06, .35), ("M_Villager_deny1", SWD + .3, .26)]
    ev += [("M_Amethyst_place1", .19, .4), ("Cloth_dig1", S("s3") - .36, .75), ("Player_hurt2", S("s3") - .34, .3), ("Pop", S("s4") - .06, .5), ("Click", E("con") + .16, .95)]   # time stops; into the lens; flower in his hair; lights out
    n = int((S("con") - .1 - RUN) / .15)
    ev += [(f"Grass_hit{1 + k % 4}", RUN + .15 * k, .4) for k in range(n)] + [(f"M_Sweep_attack{(1, 3)[k % 2]}", RUN + .5 + .8 * k, .3) for k in range(2)]
    ev += [(f"pling{n}", S("con") + .09 * i, .26) for i, n in enumerate((0, 4, 7, 12))] + [("Pop", S("con") + .06, .4), ("M_Bat_idle1", WIDE + .75, .24)]
    ev += [("Grass_hit1", WD("end", "STILL") + .2 + .42 * k, .16) for k in range(5)]
    ev += [("Pop", SUB_ON, .4), ("Click", SUB_CLICK, .95), ("Random_levelup:1.0", SUB_CLICK + .06, .34), (f"M_Creeper_fuse@1.2:{DUR - E('end') - .08:.2f}", E("end") + .02, .85)]
    return ev


# ------------------------------------------------------------------ the game's own HUD (hearts + hotbar)
HUD = [(RUN, S("con") - 0.1, 4)]
HITS = [RUN + 0.3]
TEX0 = os.path.join(ROOT, "assets", "img", "ghast", "tex")


@functools.lru_cache(None)
def _icon(name, scale, grey=False):
    im = Image.open(os.path.join(TEX0 if name in ("heart.png", "hotbar.png") else IMG, name)).convert("RGBA")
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
    for n in range(10):
        dy = round(noise1(t * 14 + n * 3.1, 5) * (4 + 16 * hit)) if hearts < 7 or hit else 0
        cx.set_source_surface(_icon("heart.png", k, n >= hearts), x0 + n * 8 * k, y0 - 52 + dy)
        cx.paint()
    cx.set_source_surface(_icon("hotbar.png", k), x0, y0)
    cx.paint_with_alpha(0.92)
    for slot, f in enumerate(("poppy.png", "diamond.png", "dandelion.png")):
        cx.set_source_surface(_icon(f, k), x0 + (3 + 20 * slot) * k, y0 + 3 * k)
        cx.paint()
    cx.rectangle(x0 - 3, y0 - 3, 23 * k, 22 * k + 6)          # the selected slot
    cx.set_source_rgb(0.95, 0.95, 0.95)
    cx.set_line_width(9)
    cx.stroke()


def overlay(t):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cx = cairo.Context(s)
    hurt = max([0.55 * (1 - (t - q) / 0.45) for q in HITS if q <= t < q + 0.45] or [0])
    if hurt:                                                   # red damage frame
        g = cairo.RadialGradient(W / 2, H / 2, 420, W / 2, H / 2, 1150)
        g.add_color_stop_rgba(0, 1, 0, 0, 0)
        g.add_color_stop_rgba(1, 0.9, 0, 0, hurt)
        cx.set_source(g)
        cx.paint()
    draw_hud(cx, t)
    draw_caption(cx, t)
    draw_subscribe(cx, t)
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
    elif sys.argv[1] == "stills":                             # captions + HUD over build/make_up/stills/sNNNNN.jpg
        import glob
        for f in sorted(glob.glob(os.path.join(BUILD, "stills", "s*.jpg"))):
            frame_img(int(os.path.basename(f)[1:6]) / 100, f).save(f, quality=90)
    elif sys.argv[1] == "video":
        json.dump(sfx_events(), open(os.path.join(BUILD, "sfx.json"), "w"), indent=0)
        video()
