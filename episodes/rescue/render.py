"""HUD, subscribe button and final compositing for The Rescue, part 1 (1080x1920, 30 fps). No narrator, no titles: the only text
is the button and one small line at the very end. Every time comes from beats.json, which the 3D shots read too.

usage: node episodes/rescue/world/render.mjs --workers=3 --worker=K      (K = 0..2, resumable)
       python -m episodes.rescue.render sfx | video
       node .../render.mjs --stills=mid   then   python -m episodes.rescue.render stills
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

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUILD = os.path.join(ROOT, "build", "rescue")
W, H, FPS = 1080, 1920, 30
B = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "beats.json")))
DUR = B["DUR"]


IMG = os.path.join(ROOT, "assets", "img", "makeup")

# ------------------------------------------------------------------ the 3D world is rendered by world/render.mjs
SUB_ON, SUB_CLICK, SUB_OFF = B["freeze"] + .3, B["click"], B["drop"]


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


# ------------------------------------------------------------------ the one line of text, in the game's chat style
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
    cx.set_source_rgb(1, 1, 1)
    cx.fill()
    cx.restore()


CAP_Y, SUB_Y = 1560, 1010
CAPS = [[B["click"] + .62, B["black"] + .03, "To be continued..."]]


def _sound_plan():
    """(sound, time, peak level): only the game's own sounds, each on something seen. E_ = mc_enderman, M_ = mc_makeup,
    R_ = mc_rescue, S_ = mc_sleep, plingN / harpN = note blocks. No boom / thud / whoosh, no explosion."""
    b = B
    ev = [("E_Enderman_idle1", 0.0, .75), ("Grass_hit1", .02, .9), ("Grass_hit3", .22, .5), ("Grass_hit2", .5, .35), ("Pop", .24, .3), ("M_Villager_deny1", 1.62, .001)]
    ev += [("Grass_hit4", b["eyes"] + .1, .35), ("harp4", b["eyes"] + .3, .4), ("harp1", b["eyes"] + .55, .4), ("E_Enderman_idle3", b["look"] + .08, .55), ("harp-12", b["look"], .4)]
    ev += [("E_Teleport1", b["poof"] + .04, .8), ("Player_hurt1", b["poof"] + .12, .3), ("E_Teleport2", b["hill"] - .02, .28), ("S_Zombie_idle3", b["hill"], .001)]
    ev += [(f"Grass_hit{1 + k % 4}", b["run"] - .42 + .145 * k, .42) for k in range(11)] + [("Player_hurt2", b["jump"] + .02, .4)]
    ev += [(f"harp{n}", b["jump"] + .1 + .11 * i, .34) for i, n in enumerate((12, 10, 8, 7, 5, 3))] + [("Grass_hit2", b["hang"] + .02, .9), ("Wood_hit1", b["hang"] + .03, .5), ("Player_hurt1", b["hang"] + .05, .5)]
    ev += [(f"Grass_hit{1 + k % 4}", b["hang"] + .3 + .2 * k, .2) for k in range(4)] + [("S_Skeleton_idle1", b["aim"], .5), ("Bow_shoot", b["aim"] + .33, .7)]
    ev += [(f"R_Arrow_hit{1 + k % 3}", b["arrows"] + .06 + .15 * k, .75) for k in range(5)] + [("Bow_shoot", b["arrows"] + .1 + .3 * k, .2) for k in range(2)] + [("Player_hurt2", b["arrows"] + .08, .25), ("pling12", b["arrows"] + .86, .45), ("pling16", b["arrows"] + .96, .45)]
    ev += [("Wood_hit1", b["climb"] + .02 + .144 * k, .5) for k in range(5)] + [(f"pling{n}", b["climb"] + .02 + .144 * k, .34) for k, n in enumerate((0, 4, 7, 12, 16))] + [("Grass_hit3", b["top"] + .02, .5)]
    ev += [(f"Grass_hit{1 + k % 4}", b["top"] + .02 + .13 * k, .35) for k in range(3)] + [("S_Zombie_idle1", b["top"] + .36, .6), ("S_Skeleton_idle3", b["ring"] - .02, .4), ("S_Spider_idle1", b["ring"] + .2, .45), ("S_Zombie_idle2", b["ring"] + .3, .4)]
    ev += [("M_Equip_iron1", b["draw"] + .06, .8), ("M_Amethyst_shimmer:0.5", b["draw"] + .12, .3), ("harp-11", b["draw"] + .48, .5), ("Pop", b["draw"] + .46, .4)]
    ev += [("S_Spider_idle3", b["pounce"] - .02, .8), ("Player_hurt1", b["ride"] + .04, .4), ("Strong_attack1", b["ride"] + .1, .45), ("Strong_attack3", b["ride"] + .24, .35)]
    ev += [(f"R_Spider_step{1 + k % 3}", b["ride"] + .1 * k, .6) for k in range(13)] + [("Player_hurt2", b["fly"] + .02, .45)] + [(f"harp{n}", b["fly"] + .04 + .085 * i, .34) for i, n in enumerate((0, 3, 5, 8, 10, 12))]
    ev += [("R_Pumpkin_carve1", b["crash"], .9), ("Grass_hit1", b["crash"], .7), ("Player_hurt1", b["crash"] + .04, .35), ("harp-12", b["crash"] + .4, .3)] + [(f"Grass_hit{1 + k % 4}", b["blind"] + .1 + .24 * k, .3) for k in range(5)] + [("E_Enderman_idle2", b["blind"] + .5, .4)]
    ev += [("Cloth_dig1", b["touch"] + .1, .5), ("Cloth_dig2", b["touch"] + .42, .5), ("Cloth_dig3", b["touch"] + .62, .5), ("Cloth_dig2", b["touch"] + .8, .4), ("E_Enderman_idle4", b["touch"] + .45, .4)]
    ev += [("E_Enderman_idle5", b["nose"] + .35, .42)] + [("Note_block_bd", b["nose"] + .1 + .5 * k + d, g) for k in range(3) for d, g in ((0, .26), (.14, .17))]
    ev += [("Cloth_dig2", b["hands"] + .4, .35), ("Random_levelup:0.9", b["hands"] + .55, .3), ("R_Pumpkin_carve2", b["slip"] + .1, .5), ("Pop", b["slip"] + .36, .7), ("Wood_hit1", b["slip"] + .7, .6), ("harp-11", b["slip"] + .52, .4)]
    ev += [("E_Enderman_stare:0.95", b["stare"], .6), ("E_Enderman_scream1", b["stare"] + .5, .85), ("E_Teleport1", b["scream"] + .4, .85), ("Player_hurt2", b["scream"] + .06, .4), ("Grass_hit1", b["scream"] + .42, .5), ("harp-9", b["scream"] + .56, .4), ("harp-12", b["scream"] + .72, .4)]
    ev += [("E_Teleport2", b["portal"], .5), ("R_Portal_hurt1:0.8", b["portal"] + .7, .5)] + [(f"Grass_hit{1 + k % 4}", b["portal"] + .5 + .14 * k, .4) for k in range(15)]
    ev += [("S_Zombie_idle1", b["horde"], .6), ("S_Skeleton_idle1", b["horde"] + .25, .45), ("S_Spider_idle1", b["horde"] + .5, .45), ("S_Zombie_idle3", b["horde"] + .7, .5), ("Player_hurt2", b["dive"] + .04, .35)]
    ev += [("Portal_teleportation@1.0:1.5", b["dive"] + .62, .42), ("S_Zombie_idle2", b["dive"] + .75, .3), ("Netherrack_step1", b["out"] + .06, .5)] + [(f"Netherrack_step{1 + k % 4}", b["out"] + .06 + .12 * k, .4) for k in range(5)]
    ev += [("Lava_pop", b["out"] + .5, .5), ("harp-11", b["out"] + .54, .36), ("harp-12", b["out"] + .76, .34), ("Player_hurt1", b["fall"] - .02, .5), ("Lava:1.4", b["fall"], .5)]
    ev += [("Pop", b["freeze"] + .3, .5), ("Click", b["click"], 1.0), ("Random_levelup:0.8", b["click"] + .05, .4), ("M_Creeper_fuse@.6:1.35", b["click"] + .5, .5), ("Lava_pop", b["drop"] + .1, .5), ("Player_hurt2", b["drop"] + .12, .4), ("Lava:0.9", b["drop"], .5)]
    ev += [(f"harp{n}", b["drop"] + .1 + .1 * i, .4) for i, n in enumerate((12, 10, 8, 7, 5, 3, 0))]
    return [e for e in ev if e[2] > .01]


# ------------------------------------------------------------------ the game's own HUD (hearts + hotbar)
HUD = [(B["arrows"], B["top"], 9), (B["ring"], B["pounce"], 7), (B["pounce"], B["fly"], 5), (B["horde"], B["dive"], 3), (B["fall"], B["freeze"], 1)]
HITS = [B["ride"]]
TEX0 = os.path.join(ROOT, "assets", "img", "ghast", "tex")


@functools.lru_cache(None)
def _icon(name, scale, grey=False):
    im = Image.open(os.path.join(TEX0 if name in ("heart.png", "hotbar.png", "dirt.png") else IMG, name)).convert("RGBA")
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
    for slot, f in enumerate(("poppy.png", "dirt.png")):
        cx.set_source_surface(_icon(f, k), x0 + (3 + 20 * slot) * k, y0 + 3 * k)
        cx.paint()
    cx.rectangle(x0 - 3, y0 - 3, 23 * k, 22 * k + 6)          # the selected slot
    cx.set_source_rgb(0.95, 0.95, 0.95)
    cx.set_line_width(9)
    cx.stroke()


def overlay(t):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cx = cairo.Context(s)
    hurt = max([0.26 * (1 - (t - q) / 0.45) for q in HITS if q <= t < q + 0.45] or [0])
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
    elif sys.argv[1] == "stills":                             # captions + HUD over build/rescue/stills/sNNNNN.jpg
        import glob
        for f in sorted(glob.glob(os.path.join(BUILD, "stills", "s*.jpg"))):
            frame_img(int(os.path.basename(f)[1:6]) / 100, f).save(f, quality=90)
    elif sys.argv[1] == "video":
        json.dump(sfx_events(), open(os.path.join(BUILD, "sfx.json"), "w"), indent=0)
        video()
