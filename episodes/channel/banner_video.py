"""Channel banner that looks like a frame of our Shorts: the hook's night-blue sheet with its darker grid, ripped
along the bottom to show the drifting grid paper (our tear transition), a huge red title sticker, big die-cut
stickers with a yellow burst, and a SUBSCRIBE button in the same sticker style.

Phone shows only x 507-2053, y 508-931; desktop the band y 508-931; TV everything.
usage: python -m episodes.channel.banner_video  -> output/channel/banner.jpg + banner_preview.jpg
"""
import math
import os

import cairo
from PIL import Image

from cinecode.core import noise1
from episodes.channel.banner import OUT, SAFE, preview
from episodes.creeper_pig import art as C
from episodes.first_emoji import art as F
from episodes.gta_age import art as G
from episodes.jeans_pocket import art as A

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W, H = 2560, 1440
CRI = os.path.join(ROOT, "assets", "img", "creeper")
MCI = os.path.join(ROOT, "assets", "img", "minecraft")
TEAR_Y = 1010          # just under the phone/desktop band: those see only the blue hook sheet
CELL = 128


def grid_paper(c):
    c.save()
    c.set_source_rgb(0.905, 0.925, 0.945)
    c.paint()
    c.translate(W / 2, H / 2)
    c.transform(cairo.Matrix(1.0, 0.0, -0.1, 0.86, 0, 0))
    c.rotate(-0.35)
    for k in range(-2600, 2600, CELL // 4):
        major = k % CELL == 0
        c.set_source_rgba(0.70, 0.76, 0.84, 0.95 if major else 0.28)
        c.set_line_width(3.4 if major else 1.4)
        c.move_to(k, -2600)
        c.line_to(k, 2600)
        c.move_to(-2600, k)
        c.line_to(2600, k)
        c.stroke()
    c.restore()


def edge(n=60):
    return [(-40 + i * (W + 80) / n, TEAR_Y + 30 * noise1(i * 0.9, 3) + 14 * noise1(i * 3.1, 8)) for i in range(n + 1)]


def blue_sheet(c):
    pts = edge()
    c.save()
    c.move_to(-40, -100)
    for p in pts:
        c.line_to(*p)
    c.line_to(W + 40, -100)
    c.close_path()
    c.clip()
    g = cairo.LinearGradient(0, 0, 0, TEAR_Y)
    g.add_color_stop_rgb(0, 0.20, 0.27, 0.62)
    g.add_color_stop_rgb(1, 0.05, 0.07, 0.22)
    c.set_source(g)
    c.paint()
    c.translate(W / 2, H / 2)
    c.rotate(-0.35)
    for k in range(-2600, 2600, CELL):
        c.move_to(k, -2600)
        c.line_to(k, 2600)
        c.move_to(-2600, k)
        c.line_to(2600, k)
    c.set_source_rgba(0.02, 0.05, 0.2, 0.25)
    c.set_line_width(5)
    c.stroke()
    c.restore()
    for off, col, lw in ((12, (0.2, 0.25, 0.33, 0.25), 34), (0, (1, 1, 1, 1), 26), (0, (0.93, 0.94, 0.96, 1), 9)):
        c.new_path()
        for i, (x, y) in enumerate(pts):
            (c.move_to if i == 0 else c.line_to)(x, y + off + 6)
        c.set_source_rgba(*col)
        c.set_line_width(lw)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.stroke()


MARGIN = 36


def _bbox(block):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cx = cairo.Context(surf)
    for st, x, y, sc, r in block:
        A.place(cx, st, x, y, sc, r)
    surf.flush()
    a = Image.frombuffer("RGBA", (W, H), bytes(surf.get_data()), "raw", "BGRA", 0, 1).split()[3]
    return a.point(lambda v: 255 if v > 40 else 0).getbbox()


def fit_block(block, box=SAFE, margin=MARGIN, label="text block"):
    """Scale/centre a group of stickers (about the box centre) until its visible pixels, rims included,
    are inside `box` with `margin` on every side."""
    x0, y0, x1, y1 = box
    cxs, cys = (x0 + x1) / 2, (y0 + y1) / 2
    k, dx, dy = 1.0, 0.0, 0.0
    for _ in range(12):
        cur = [(st, cxs + (x - cxs) * k + dx, cys + (y - cys) * k + dy, sc * k, r) for st, x, y, sc, r in block]
        bx0, by0, bx1, by1 = _bbox(cur)
        fw = (x1 - x0 - 2 * margin) / (bx1 - bx0)
        fh = (y1 - y0 - 2 * margin) / (by1 - by0)
        dx += cxs - (bx0 + bx1) / 2
        dy += cys - (by0 + by1) / 2
        if fw >= 1 and fh >= 1 and abs(cxs - (bx0 + bx1) / 2) < 2 and abs(cys - (by0 + by1) / 2) < 2:
            print(label, (bx0, by0, bx1, by1), "box", box)
            return cur
        k *= min(1.0, fw, fh) * (0.995 if min(fw, fh) < 1 else 1.0)
    raise RuntimeError(label + " does not fit")


def photo(key, path, width, border=14):
    return F.photo_color(key, path, width, border=border)


def white_paper(c):
    """Our videos' grid paper, lifted to white."""
    c.save()
    c.set_source_rgb(1, 1, 1)
    c.paint()
    c.translate(W / 2, H / 2)
    c.rotate(-0.35)
    for k in range(-2600, 2600, CELL // 4):
        major = k % CELL == 0
        c.set_source_rgba(0.72, 0.78, 0.86, 0.55 if major else 0.16)
        c.set_line_width(3.0 if major else 1.2)
        c.move_to(k, -2600)
        c.line_to(k, 2600)
        c.move_to(-2600, k)
        c.line_to(2600, k)
        c.stroke()
    c.restore()


def sticker_pool():
    """Everything from our videos that can live on the TV-only strips (own drawings + Minecraft Wiki renders
    + the stock cut-outs; no game logos or rating marks)."""
    cut = os.path.join(ROOT, "assets", "img", "cut")
    from episodes.minecraft_size import art as M
    ph = lambda k, p, w_, b=12: photo("tv_" + k, p, w_, b)
    sk = lambda k, w_, h_, fn: A.sticker("tv_" + k, w_, h_, fn)
    return [
        ph("creeper", os.path.join(MCI, "creeper.png"), 150), ph("pig", os.path.join(CRI, "pig.png"), 300),
        sk("smiley", 320, 320, lambda cc: F.draw_smiley(cc, 140, "joy")), ph("tnt", os.path.join(CRI, "tnt.png"), 190),
        ph("earth", os.path.join(MCI, "earth.png"), 230), sk("q", 320, 320, F.draw_question),
        ph("diamond", os.path.join(CRI, "diamond.png"), 150), sk("like", 560, 280, lambda cc: M.draw_like_button(cc)),
        ph("cat", os.path.join(CRI, "cat.png"), 330), sk("age", 340, 340, lambda cc: G.draw_age_sign(cc, "18+", 150)),
        ph("steve", os.path.join(CRI, "steve.png"), 120), sk("burst", 420, 420, lambda cc: A.draw_burst(cc, 190, "!")),
        ph("controller", os.path.join(cut, "controller.png"), 300), sk("heart", 340, 300, C.draw_heart),
        ph("grass", os.path.join(CRI, "grass.png"), 190), sk("eyes", 740, 460, lambda cc: C.draw_eyes(cc, 0.4, 0.2)),
        ph("cake", os.path.join(cut, "cake.png"), 250), sk("key", 380, 420, lambda cc: M.draw_keycap(cc, "W", 340)),
        ph("pickaxe", os.path.join(MCI, "diamond_pickaxe.png"), 190), sk("jeans", 420, 520, A.draw_jeans),
        ph("chicken", os.path.join(MCI, "cooked_chicken.png"), 160), sk("trophy", 440, 420, C.draw_trophy),
        ph("failed", os.path.join(CRI, "creeper_2009_failed_pig.png"), 130), sk("cal", 340, 400,
                                                                               lambda cc: G.draw_cal_year(cc, "AUG", "2009", "#22A35A")),
        ph("phone", os.path.join(cut, "smartphone.png"), 170), sk("house", 560, 600, C.draw_house),
        ph("gunpowder", os.path.join(CRI, "gunpowder.png"), 140), sk("flipphone", 300, 460, F.draw_flip_phone),
        ph("cash", os.path.join(cut, "cash.png"), 260), sk("chip", 480, 480, C.draw_chip),
        ph("chestplate", os.path.join(MCI, "diamond_chestplate.png"), 190), sk("old", 320, 320, F.draw_old_smiley),
        ph("crafting", os.path.join(CRI, "crafting.png"), 180), sk("computer", 500, 420, F.draw_computer),
        ph("potato", os.path.join(MCI, "potato.png"), 140), sk("check", 260, 260, A.draw_check),
        ph("bread", os.path.join(cut, "bread.png"), 230), sk("sticky", 400, 360, C.draw_sticky),
        ph("cr09", os.path.join(CRI, "creeper_2009.png"), 130), sk("watch", 400, 520, lambda cc: A.draw_watch(cc)),
        ph("trophy_p", os.path.join(cut, "trophy.png"), 200), sk("flag", 420, 300, F.draw_flag_jp),
    ]


_EXT = {}


def extent(st):
    """Visible half-size (rim included) of a sticker at scale 1, rotation 0."""
    key = id(st[0])
    if key not in _EXT:
        surf, hw, hh, res = st
        a = Image.frombuffer("RGBA", (surf.get_width(), surf.get_height()), bytes(surf.get_data()), "raw",
                             "BGRA", 0, 1).split()[3].point(lambda v: 255 if v > 40 else 0).getbbox()
        _EXT[key] = (max(abs(a[0] / res - hw), abs(a[2] / res - hw)), max(abs(a[1] / res - hh), abs(a[3] / res - hh)))
    return _EXT[key]


def sticker_bomb(c, pool, y0, y1, keep_out, seed, target=150, gap=0.66):
    """Fill the strip y0..y1 with stickers (sizes normalised so each reads at about `target` px half-size),
    overlapping a little like a sticker bomb, never reaching into the keep-out band."""
    import random
    rnd = random.Random(seed)
    placed = []
    order = pool[:]
    rnd.shuffle(order)
    k = 0
    for _ in range(4000):
        st = order[k % len(order)]
        ex, ey = extent(st)
        sc = target * rnd.uniform(0.8, 1.15) / max(ex, ey)
        r = rnd.uniform(-0.35, 0.35)
        hx = (abs(ex * math.cos(r)) + abs(ey * math.sin(r))) * sc
        hy = (abs(ex * math.sin(r)) + abs(ey * math.cos(r))) * sc
        x = rnd.uniform(-hx * 0.4, W + hx * 0.4)
        y = rnd.uniform(y0 - hy * 0.4, y1 + hy * 0.4)
        if y + hy > keep_out[0] - 12 and y - hy < keep_out[1] + 12:
            continue
        if any(abs(x - px) < (hx + phx) * gap and abs(y - py) < (hy + phy) * gap for px, py, phx, phy in placed):
            continue
        placed.append((x, y, hx, hy))
        A.place(c, st, x, y, sc, r)
        k += 1
    return len(placed)


def main():
    os.makedirs(OUT, exist_ok=True)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    white_paper(c)
    P = A.place
    # ---- TV-only strips (above and below the desktop band y 508-931): a full sticker bomb of our videos
    pool = sticker_pool()
    n = 0
    for y0, y1, seed in ((0, SAFE[1], 11), (SAFE[3], H, 23)):
        n += sticker_bomb(c, pool, y0, y1, (SAFE[1], SAFE[3]), seed, target=150, gap=0.66)
        n += sticker_bomb(c, pool, y0, y1, (SAFE[1], SAFE[3]), seed + 100, target=85, gap=0.5)   # fill the holes
    print("TV-only stickers:", n)
    # ---- desktop sides (seen on PC, not on phones): a mix from different videos, each pair fitted fully inside
    #      the desktop band y 508-931 next to the phone box
    smiley = A.sticker("dk_smiley", 320, 320, lambda cc: F.draw_smiley(cc, 140, "joy"))
    left = [(photo("bv_creeper", os.path.join(MCI, "creeper.png"), 300), 190, 720, 1.0, -0.08),
            (smiley, 390, 800, 0.62, 0.15)]
    right = [(photo("bv_earth", os.path.join(MCI, "earth.png"), 300), 2200, 690, 1.0, 0.0),
             (A.sticker("dk_age", 340, 340, lambda cc: G.draw_age_sign(cc, "18+", 150)), 2420, 820, 0.75, 0.14)]
    for grp, box, lab in ((left, (0, SAFE[1], SAFE[0], SAFE[3]), "PC left"),
                          (right, (SAFE[2], SAFE[1], W, SAFE[3]), "PC right")):
        for st, x, y, sc, r in fit_block(grp, box, 26, lab):
            P(c, st, x, y, sc, r)
    # ---- phone band: the promise + SUBSCRIBE, auto-fitted inside the phone box (rims included)
    q = A.text_sticker("LOVE ANIMATION?", 300, "#FF0000", "#111111", -0.03)
    ok = A.text_sticker("YOU'RE IN THE RIGHT PLACE!", 120, "#FFD23F", "#111111", 0.02)
    sub = A.sticker("bv_sub", 300, 96, A.draw_subscribe)
    block = [(q, 1280, 560, 1.0, 0.0), (ok, 1280, 770, 1.0, 0.0), (sub, 1280, 930, 1.5, -0.03)]
    for st, x, y, sc, r in fit_block(block):
        P(c, st, x, y, sc, r)
    s.flush()
    im = Image.frombuffer("RGBA", (W, H), bytes(s.get_data()), "raw", "BGRA", 0, 1).convert("RGB")
    out = os.path.join(OUT, "banner.jpg")
    im.save(out, quality=92)
    preview(im)
    print(out, os.path.getsize(out) // 1024, "KB")


if __name__ == "__main__":
    main()
