"""Arcade HUD for the "Your Life as..." format.

Our own look: a hand-made 5x7 pixel font, stepped-corner neon panels, thick ink outlines.
Every animated element is a function of `t` = seconds since the element appeared
(and an optional `dur` so it can animate out). All coordinates are 1920x1080 screen space.

On-screen words stay short and universal (names, numbers, levels): one picture carries
several dubbed audio tracks.
"""
import math

import cairo
import numpy as np

from .core import W, H, hexc, mix, shade, clamp, prog, ease_out, back_out, smooth

INK = hexc("#100b1c")
PANEL = hexc("#17112e")
PANEL2 = hexc("#241a48")
GOLD = hexc("#ffc93a")
ORANGE = hexc("#ff8a1f")
CYAN = hexc("#43d8ff")
MAGENTA = hexc("#ff4fa3")
RED = hexc("#ff3b4e")
GREEN = hexc("#6cf08a")
WHITE = hexc("#ffffff")
DIM = hexc("#6a6290")


def _src(cx, c, a=1.0):
    if isinstance(c, cairo.Pattern):
        cx.set_source(c)
        return
    c = c if len(c) == 4 else (*c, 1.0)
    cx.set_source_rgba(c[0], c[1], c[2], c[3] * a)


# ------------------------------------------------------------------ pixel font (5x7, our own)
_G = """
A .###. #...# #...# ##### #...# #...# #...#
B ####. #...# #...# ####. #...# #...# ####.
C .###. #...# #.... #.... #.... #...# .###.
D ####. #...# #...# #...# #...# #...# ####.
E ##### #.... #.... ####. #.... #.... #####
F ##### #.... #.... ####. #.... #.... #....
G .###. #...# #.... #.### #...# #...# .####
H #...# #...# #...# ##### #...# #...# #...#
I .###. ..#.. ..#.. ..#.. ..#.. ..#.. .###.
J ..### ...#. ...#. ...#. #..#. #..#. .##..
K #...# #..#. #.#.. ##... #.#.. #..#. #...#
L #.... #.... #.... #.... #.... #.... #####
M #...# ##.## #.#.# #.#.# #...# #...# #...#
N #...# #...# ##..# #.#.# #..## #...# #...#
O .###. #...# #...# #...# #...# #...# .###.
P ####. #...# #...# ####. #.... #.... #....
Q .###. #...# #...# #...# #.#.# #..#. .##.#
R ####. #...# #...# ####. #.#.. #..#. #...#
S .#### #.... #.... .###. ....# ....# ####.
T ##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..
U #...# #...# #...# #...# #...# #...# .###.
V #...# #...# #...# #...# #...# .#.#. ..#..
W #...# #...# #...# #.#.# #.#.# #.#.# .#.#.
X #...# #...# .#.#. ..#.. .#.#. #...# #...#
Y #...# #...# .#.#. ..#.. ..#.. ..#.. ..#..
Z ##### ....# ...#. ..#.. .#... #.... #####
0 .###. #...# #..## #.#.# ##..# #...# .###.
1 ..#.. .##.. ..#.. ..#.. ..#.. ..#.. .###.
2 .###. #...# ....# ...#. ..#.. .#... #####
3 ####. ....# ....# .###. ....# ....# ####.
4 ...#. ..##. .#.#. #..#. ##### ...#. ...#.
5 ##### #.... ####. ....# ....# #...# .###.
6 ..##. .#... #.... ####. #...# #...# .###.
7 ##### ....# ...#. ..#.. .#... .#... .#...
8 .###. #...# #...# .###. #...# #...# .###.
9 .###. #...# #...# .#### ....# ...#. .##..
: ..... ..#.. ..#.. ..... ..#.. ..#.. .....
/ ....# ....# ...#. ..#.. .#... #.... #....
. ..... ..... ..... ..... ..... .##.. .##..
! ..#.. ..#.. ..#.. ..#.. ..#.. ..... ..#..
? .###. #...# ....# ...#. ..#.. ..... ..#..
> .#... ..#.. ...#. ....# ...#. ..#.. .#...
< ...#. ..#.. .#... #.... .#... ..#.. ...#.
- ..... ..... ..... ##### ..... ..... .....
+ ..... ..#.. ..#.. ##### ..#.. ..#.. .....
• ..... ..... .###. .###. .###. ..... .....
★ ..#.. ..#.. ##### .###. .###. ##.## #...#
♥ .#.#. ##### ##### ##### .###. ..#.. .....
' ..#.. ..#.. .#... ..... ..... ..... .....
, ..... ..... ..... ..... .##.. ..#.. .#...
× ..... #...# .#.#. ..#.. .#.#. #...# .....
= ..... ..... ##### ..... ##### ..... .....
"""
GLYPHS = {}
for _ln in _G.strip().splitlines():
    _k, *_rows = _ln.split()
    GLYPHS[_k] = [[c == "#" for c in r] for r in _rows]
GLYPHS[" "] = [[False] * 5 for _ in range(7)]


def pixel_width(s, px, spacing=1):
    return max(0, len(s) * (5 + spacing) - spacing) * px


def pixel_text(cx, s, x, y, px, col=GOLD, align="left", outline=None, shadow=True, reveal=None,
               spacing=1, alpha=1.0):
    """Draw pixel text with its top edge at y. `col` = colour, (top, bottom) pair, or a Pattern.
    `reveal` 0..1 types the string out. Returns the full width."""
    s = s.upper()
    wdt = pixel_width(s, px, spacing)
    x0 = x - wdt / 2 if align == "center" else x - wdt if align == "right" else x
    n = len(s) if reveal is None else int(round(len(s) * clamp(reveal)))
    cells = []
    for i, ch in enumerate(s[:n]):
        g = GLYPHS.get(ch, GLYPHS[" "])
        for r, row in enumerate(g):
            for c, on in enumerate(row):
                if on:
                    cells.append((x0 + (i * (5 + spacing) + c) * px, y + r * px))
    if not cells:
        return wdt
    o = max(2.0, px * 0.55) if outline is None else outline
    cx.save()
    if alpha < 1:
        cx.push_group()
    if shadow:
        d = o + px * 0.45
        for (rx, ry) in cells:
            cx.rectangle(rx - o + d * 0.5, ry - o + d, px + 2 * o, px + 2 * o)
        _src(cx, INK, 0.55)
        cx.fill()
    if o:
        for (rx, ry) in cells:
            cx.rectangle(rx - o, ry - o, px + 2 * o, px + 2 * o)
        _src(cx, INK)
        cx.fill()
    for (rx, ry) in cells:
        cx.rectangle(rx, ry, px + 0.5, px + 0.5)
    if isinstance(col, tuple) and len(col) == 2 and isinstance(col[0], tuple):
        g = cairo.LinearGradient(0, y, 0, y + 7 * px)
        g.add_color_stop_rgba(0, *col[0])
        g.add_color_stop_rgba(1, *col[1])
        cx.set_source(g)
    else:
        _src(cx, col)
    cx.fill()
    # one-pixel top gloss on every glyph row 0..1
    for (rx, ry) in cells:
        if (ry - y) < px * 1.5:
            cx.rectangle(rx, ry, px + 0.5, px * 0.35)
    _src(cx, WHITE, 0.35)
    cx.fill()
    if alpha < 1:
        cx.pop_group_to_source()
        cx.paint_with_alpha(alpha)
    cx.restore()
    return wdt


# ------------------------------------------------------------------ panels + small parts
def _stepped(cx, x, y, w, h, s):
    """Rectangle with two-step pixel corners."""
    s = max(1.0, min(s, w / 4, h / 4))
    pts = [(x + 2 * s, y), (x + w - 2 * s, y), (x + w - 2 * s, y + s), (x + w - s, y + s), (x + w - s, y + 2 * s),
           (x + w, y + 2 * s), (x + w, y + h - 2 * s), (x + w - s, y + h - 2 * s), (x + w - s, y + h - s),
           (x + w - 2 * s, y + h - s), (x + w - 2 * s, y + h), (x + 2 * s, y + h), (x + 2 * s, y + h - s),
           (x + s, y + h - s), (x + s, y + h - 2 * s), (x, y + h - 2 * s), (x, y + 2 * s), (x + s, y + 2 * s),
           (x + s, y + s), (x + 2 * s, y + s)]
    cx.move_to(*pts[0])
    for p in pts[1:]:
        cx.line_to(*p)
    cx.close_path()


def panel(cx, x, y, w, h, fill=PANEL, border=CYAN, step=7, lw=5, glow_a=0.35):
    """Neon panel: soft glow, ink rim, coloured border, dark gradient body, top sheen."""
    if glow_a:
        for k in range(4, 0, -1):
            _stepped(cx, x - lw - k * 5, y - lw - k * 5, w + 2 * lw + k * 10, h + 2 * lw + k * 10, step + k * 3)
            _src(cx, border, glow_a * 0.12)
            cx.fill()
    _stepped(cx, x - 2 * lw, y - 2 * lw, w + 4 * lw, h + 4 * lw, step + lw)
    _src(cx, INK)
    cx.fill()
    _stepped(cx, x - lw, y - lw, w + 2 * lw, h + 2 * lw, step)
    _src(cx, border)
    cx.fill()
    _stepped(cx, x, y, w, h, step)
    g = cairo.LinearGradient(0, y, 0, y + h)
    g.add_color_stop_rgba(0, *shade(fill, 0.08))
    g.add_color_stop_rgba(1, *shade(fill, -0.25))
    cx.set_source(g)
    cx.fill()
    cx.rectangle(x + step * 2, y + 3, w - step * 4, 3)
    _src(cx, WHITE, 0.12)
    cx.fill()


def chip(cx, text, x, y, px=5, bg=MAGENTA, fg=WHITE, align="left"):
    """Small label tag; (x, y) = top-left (or top-centre)."""
    tw = pixel_width(text, px)
    pad = px * 2.4
    w, h = tw + pad * 2, 7 * px + pad * 1.4
    if align == "center":
        x -= w / 2
    _stepped(cx, x - 4, y - 4, w + 8, h + 8, px + 2)
    _src(cx, INK)
    cx.fill()
    _stepped(cx, x, y, w, h, px)
    _src(cx, bg)
    cx.fill()
    pixel_text(cx, text, x + pad, y + pad * 0.7, px, fg, outline=0, shadow=False)
    return w, h


def heart(cx, x, y, px, full=True):
    pixel_text(cx, "♥", x, y, px, RED if full else DIM, outline=max(2, px * 0.5))


def _life(t, dur, fin=0.35, fout=0.3):
    a_in = clamp(t / fin) if fin else 1.0
    a_out = 1.0 if dur is None else clamp((dur - t) / fout)
    return a_in, a_out


def _scaled(cx, ax, ay, k):
    cx.translate(ax, ay)
    cx.scale(k, k)
    cx.translate(-ax, -ay)


def _sparkle(cx, x, y, r, col=WHITE, a=1.0):
    cx.move_to(x, y - r)
    cx.line_to(x + r * 0.22, y - r * 0.22)
    cx.line_to(x + r, y)
    cx.line_to(x + r * 0.22, y + r * 0.22)
    cx.line_to(x, y + r)
    cx.line_to(x - r * 0.22, y + r * 0.22)
    cx.line_to(x - r, y)
    cx.line_to(x - r * 0.22, y - r * 0.22)
    cx.close_path()
    _src(cx, col, a)
    cx.fill()


# ------------------------------------------------------------------ PLAYER card
def player_card(cx, t, name, sub="", lvl=None, portrait=None, x=70, y=70, dur=None, player="PLAYER 1",
                hearts=None, accent=CYAN):
    """Intro card. portrait(cx, cx_, cy_, size) draws inside a clipped square."""
    a_in, a_out = _life(t, dur, 0.45, 0.3)
    if a_in <= 0 or a_out <= 0:
        return
    w, h = 720, 210
    slide = (1 - back_out(a_in)) * -(w + 120) + (1 - ease_out(a_out)) * -(w + 120)
    cx.save()
    cx.translate(slide, 0)
    panel(cx, x, y, w, h, border=accent)
    # portrait well
    ps = 170
    px_, py_ = x + 20, y + 20
    _stepped(cx, px_ - 4, py_ - 4, ps + 8, ps + 8, 8)
    _src(cx, INK)
    cx.fill()
    _stepped(cx, px_, py_, ps, ps, 7)
    g = cairo.RadialGradient(px_ + ps / 2, py_ + ps * 0.4, 10, px_ + ps / 2, py_ + ps / 2, ps * 0.8)
    g.add_color_stop_rgba(0, *shade(accent, 0.2))
    g.add_color_stop_rgba(1, *shade(PANEL2, -0.2))
    cx.set_source(g)
    cx.fill_preserve()
    if portrait:
        cx.save()
        cx.clip()
        portrait(cx, px_ + ps / 2, py_ + ps / 2, ps)
        cx.restore()
    cx.new_path()
    # scanlines over the portrait
    for yy in range(int(py_), int(py_ + ps), 4):
        cx.rectangle(px_ + 6, yy, ps - 12, 1.5)
    _src(cx, INK, 0.18)
    cx.fill()
    if lvl is not None:
        chip(cx, f"LVL {lvl}", px_ + ps / 2, py_ + ps - 22, px=4, bg=GOLD, fg=INK, align="center")
    # text block
    tx = px_ + ps + 34
    blink = (t < 1.6 and int(t * 6) % 2 == 0) or t >= 1.6
    if blink:
        chip(cx, player, tx, y + 24, px=5, bg=MAGENTA)
    pixel_text(cx, name, tx, y + 82, 11, (shade(GOLD, 0.35), ORANGE), reveal=prog(t, 0.25, 0.7))
    if sub:
        pixel_text(cx, sub, tx, y + 172, 5, accent, reveal=prog(t, 0.6, 1.0), outline=2.5)
    if hearts:
        n, tot = hearts
        for i in range(tot):
            heart(cx, x + w - 40 - (tot - i) * 44, y + 30, 5, full=i < n)
    cx.restore()


# ------------------------------------------------------------------ LEVEL transition (full screen)
BANNER = (0.35, 3.6)          # the level banner: shown from/to (seconds into the part)


def level_card(cx, t, n, title="", total=9, dur=None, final_label="FINAL", accent=CYAN):
    """Level banner over the live picture (the story never stops for it): it drops in at the top centre,
    LEVEL n / title / progress pips, and slides away. n = 1..total, or total+1 for the final. `dur` is ignored."""
    t0, t1 = BANNER
    if t < t0 or t > t1:
        return
    u = t - t0
    a_in = ease_out(clamp(u / 0.35))
    a_out = ease_out(clamp((t1 - t) / 0.35))
    k = min(a_in, a_out)
    is_final = n > total
    label = f"LEVEL {n}" if not is_final else final_label
    col = accent if not is_final else GOLD
    px = 5
    nodes = total + 1
    gap = 26
    lw_, tw_ = pixel_width(label, px), pixel_width(title, px)
    pips_w = gap * (nodes - 1)
    pw = lw_ + 40 + tw_ + 50 + pips_w + 70
    ph = 64
    x = W / 2 - pw / 2
    y = H - ph - 14 + (1 - k) * (ph + 40)                 # rises out of the bottom edge
    cx.save()
    panel(cx, x, y, pw, ph, border=col, step=5, lw=4, glow_a=0.25)
    ty = y + ph / 2 - 3.5 * px
    pixel_text(cx, label, x + 35, ty, px, col, reveal=prog(u, 0.1, 0.3))
    if title:
        pixel_text(cx, title, x + 35 + lw_ + 40, ty, px, WHITE, reveal=prog(u, 0.25, 0.25 + 0.022 * len(title)))
    # progress pips: done gold, current pulsing, rest dim; the last one is the final
    xs = x + pw - 35 - pips_w
    for i in range(nodes):
        idx = i + 1
        xx, yy = xs + i * gap, y + ph / 2
        r = 7 if idx != n else 7 + 2 * (1 + math.sin(u * 9))
        _stepped(cx, xx - r - 3, yy - r - 3, 2 * r + 6, 2 * r + 6, 3)
        _src(cx, INK)
        cx.fill()
        _stepped(cx, xx - r, yy - r, 2 * r, 2 * r, 3)
        _src(cx, GOLD if idx < n else col if idx == n else PANEL2)
        cx.fill()
    cx.restore()


def level_card_full(cx, t, n, title="", total=9, dur=3.0, final_label="FINAL", accent=CYAN):
    """The old full-screen level card (unused: it stopped the story at every chapter)."""
    bars = 9
    bh = H / bars
    if t < 0 or t > dur:
        return
    p_in = clamp(t / 0.4)
    p_out = clamp((t - (dur - 0.4)) / 0.4)
    cx.save()
    # bars wipe in from alternating sides, out the other way
    for i in range(bars):
        st = i * 0.025
        a = ease_out(clamp((p_in * 0.4 - st) / 0.3)) if p_out <= 0 else 1.0
        b = ease_out(clamp((p_out * 0.4 - st) / 0.3))
        side = 1 if i % 2 == 0 else -1
        x0 = side * (1 - a) * W + (-side) * b * W
        cx.rectangle(x0, i * bh - 1, W, bh + 2)
    cx.clip()
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, *hexc("#1a1140"))
    g.add_color_stop_rgba(1, *hexc("#070512"))
    cx.set_source(g)
    cx.paint()
    # moving perspective grid floor
    cx.save()
    hz = H * 0.62
    _src(cx, MAGENTA, 0.35)
    cx.set_line_width(2)
    for k in range(-14, 15):
        cx.move_to(W / 2 + k * 30, hz)
        cx.line_to(W / 2 + k * 260, H)
    off = (t * 0.8) % 1.0
    for j in range(12):
        z = (j + off) / 12
        yy = hz + (H - hz) * z * z
        cx.move_to(0, yy)
        cx.line_to(W, yy)
    cx.stroke()
    g2 = cairo.LinearGradient(0, hz - 40, 0, hz + 120)
    g2.add_color_stop_rgba(0, *hexc("#070512", 1))
    g2.add_color_stop_rgba(1, *hexc("#070512", 0))
    cx.set_source(g2)
    cx.rectangle(0, hz - 40, W, 160)
    cx.fill()
    cx.restore()
    # text
    is_final = n > total
    t2 = t - 0.3
    if t2 > 0:
        pixel_text(cx, "LEVEL" if not is_final else "FINAL", W / 2, 190, 12, accent, align="center",
                   reveal=prog(t2, 0, 0.25))
        k = back_out(clamp(t2 / 0.35))
        cx.save()
        _scaled(cx, W / 2, 400, max(0.01, k))
        label = str(n) if not is_final else "★"
        pixel_text(cx, label, W / 2, 290, 30, (shade(GOLD, 0.4), ORANGE), align="center", outline=9)
        cx.restore()
        if title:
            pixel_text(cx, title, W / 2, 530, 7, WHITE, align="center", reveal=prog(t2, 0.25, 0.25 + 0.018 * len(title)))
        # progress track
        x0, x1, ty = 360, W - 360, 680
        nodes = total + 1
        _src(cx, DIM)
        for i in range(nodes - 1):
            xa = x0 + (x1 - x0) * i / (nodes - 1)
            xb = x0 + (x1 - x0) * (i + 1) / (nodes - 1)
            for d in np.arange(xa + 24, xb - 20, 18):
                cx.rectangle(d, ty - 3, 8, 6)
        cx.fill()
        for i in range(nodes):
            xx = x0 + (x1 - x0) * i / (nodes - 1)
            idx = i + 1
            done = idx < n
            cur = idx == n
            last = i == nodes - 1
            r = 18 if not last else 24
            if cur:
                r *= 1 + 0.18 * math.sin(t * 9)
                for k_ in range(3):
                    cx.arc(xx, ty, r + 10 + k_ * 8, 0, 2 * math.pi)
                    _src(cx, accent, 0.18)
                    cx.fill()
            _stepped(cx, xx - r - 4, ty - r - 4, 2 * r + 8, 2 * r + 8, 5)
            _src(cx, INK)
            cx.fill()
            _stepped(cx, xx - r, ty - r, 2 * r, 2 * r, 4)
            _src(cx, GOLD if done else accent if cur else PANEL2)
            cx.fill()
            if last:
                pixel_text(cx, "★", xx, ty - 14, 4, INK if (done or cur) else GOLD, align="center", outline=0,
                           shadow=False)
            elif done:
                pixel_text(cx, "+", xx, ty - 14, 4, INK, align="center", outline=0, shadow=False)
            if cur:
                # "you are here" marker
                bob = math.sin(t * 6) * 5
                cx.move_to(xx - 14, ty - r - 34 + bob)
                cx.line_to(xx + 14, ty - r - 34 + bob)
                cx.line_to(xx, ty - r - 16 + bob)
                cx.close_path()
                _src(cx, INK)
                cx.set_line_width(8)
                cx.stroke_preserve()
                _src(cx, WHITE)
                cx.fill()
        pixel_text(cx, final_label, x1, ty + 40, 4, GOLD, align="center")
        # tiny stage counter
        pixel_text(cx, f"{min(n, total)}/{total}" if not is_final else "LAST", W / 2, 780, 5, DIM, align="center")
    cx.restore()


# ------------------------------------------------------------------ CHOOSE box
def choose_box(cx, t, options, x=None, y=640, pick=None, pick_t=2.5, dur=None, title="CHOOSE", accent=MAGENTA,
               sel=None):
    """Options with a blinking cursor that wanders until `pick_t`, then locks on `pick` (index)."""
    a_in, a_out = _life(t, dur, 0.3, 0.25)
    if a_in <= 0 or a_out <= 0:
        return
    px = 9
    rowh = 7 * px + 34
    tw = max(pixel_width(o, px) for o in options)
    w = tw + 170
    h = rowh * len(options) + 50
    x = (W - w) / 2 if x is None else x
    k = back_out(a_in) * (0.6 + 0.4 * a_out)
    cx.save()
    _scaled(cx, x + w / 2, y + h / 2, max(0.01, k))
    if a_out < 1:
        cx.push_group()
    panel(cx, x, y, w, h, border=accent)
    chip(cx, title, x + 24, y - 30, px=5, bg=accent)
    locked = pick is not None and t >= pick_t
    if locked:
        sel = pick
    elif sel is None:
        sel = int(t / 0.55) % len(options)
    for i, o in enumerate(options):
        oy = y + 38 + i * rowh
        col = WHITE
        if locked:
            col = GOLD if i == sel else DIM
            if i == sel and t - pick_t < 0.5 and int((t - pick_t) * 16) % 2 == 0:
                col = WHITE
        pixel_text(cx, o, x + 110, oy, px, col)
        if i == sel and (locked or int(t * 5) % 2 == 0):
            nudge = 6 * math.sin(t * 12) if not locked else 0
            pixel_text(cx, ">", x + 40 + nudge, oy, px, GOLD)
    if locked:
        tt = t - pick_t
        for j in range(8):
            a = j / 8 * 2 * math.pi + tt
            rr = 40 + tt * 220
            _sparkle(cx, x + 60 + math.cos(a) * rr * 0.6, y + 38 + sel * rowh + 30 + math.sin(a) * rr * 0.3, 12,
                     GOLD, clamp(1 - tt * 1.6))
    if a_out < 1:
        cx.pop_group_to_source()
        cx.paint_with_alpha(a_out)
    cx.restore()


# ------------------------------------------------------------------ ITEM GET
def item_get(cx, t, name, icon=None, x=W / 2, y=360, dur=None, label="ITEM GET!", accent=GOLD):
    """Rays + slot + name. icon(cx, cx_, cy_, size)."""
    a_in, a_out = _life(t, dur, 0.35, 0.3)
    if a_in <= 0 or a_out <= 0:
        return
    cx.save()
    cx.push_group()
    # rays
    n = 16
    rot = t * 0.6
    R = 260 * ease_out(a_in)
    for i in range(n):
        a0 = rot + i * 2 * math.pi / n
        cx.move_to(x, y)
        cx.line_to(x + math.cos(a0) * R, y + math.sin(a0) * R)
        cx.line_to(x + math.cos(a0 + 0.12) * R, y + math.sin(a0 + 0.12) * R)
        cx.close_path()
    g = cairo.RadialGradient(x, y, 0, x, y, R)
    g.add_color_stop_rgba(0, *shade(accent, 0.5)[:3], 0.8)
    g.add_color_stop_rgba(1, *accent[:3], 0)
    cx.set_source(g)
    cx.fill()
    k = back_out(a_in)
    cx.save()
    _scaled(cx, x, y, max(0.01, k))
    s = 190
    panel(cx, x - s / 2, y - s / 2, s, s, border=accent, step=9)
    if icon:
        cx.save()
        _stepped(cx, x - s / 2, y - s / 2, s, s, 9)
        cx.clip()
        icon(cx, x, y + 6 * math.sin(t * 3), s * 0.7)
        cx.restore()
    cx.restore()
    pixel_text(cx, label, x, y - s / 2 - 80, 7, (WHITE, accent), align="center", reveal=prog(t, 0.1, 0.4))
    pixel_text(cx, name, x, y + s / 2 + 34, 8, WHITE, align="center", reveal=prog(t, 0.3, 0.7))
    for j, (dx, dy, r0) in enumerate(((-150, -60, 18), (140, -90, 14), (170, 50, 10), (-170, 70, 12))):
        tw_ = 0.5 + 0.5 * math.sin(t * 7 + j * 1.7)
        _sparkle(cx, x + dx, y + dy, r0 * tw_ * a_in, WHITE, 0.9)
    cx.pop_group_to_source()
    cx.paint_with_alpha(a_out)
    cx.restore()


# ------------------------------------------------------------------ bars, counters, tags
def stat_bar(cx, t, label, v0, v1, x=70, y=320, w=460, col=GREEN, segs=20, t_change=0.4, dur=None,
             label_col=WHITE):
    """Segmented bar animating from v0 to v1 (0..1) at t_change. Lost segments flash before vanishing."""
    a_in, a_out = _life(t, dur, 0.3, 0.25)
    if a_in <= 0 or a_out <= 0:
        return
    cx.save()
    cx.push_group()
    p = ease_out(clamp((t - t_change) / 0.5))
    v = v0 + (v1 - v0) * p
    shake = 0
    if v1 < v0 and 0 < t - t_change < 0.35:
        shake = math.sin((t - t_change) * 90) * 7 * (1 - (t - t_change) / 0.35)
    cx.translate(shake + (1 - ease_out(a_in)) * -60, 0)
    lw = pixel_text(cx, label, x, y + 4, 5, label_col)
    bx = x + lw + 26
    bh = 40
    panel(cx, bx, y, w, bh, border=shade(col, -0.1), step=4, lw=4, glow_a=0.15)
    gap = 4
    sw = (w - 12 - gap * (segs - 1)) / segs
    for i in range(segs):
        f = (i + 1) / segs
        sx = bx + 6 + i * (sw + gap)
        if f <= v + 1e-6:
            c = col if v > 0.3 else RED
        elif v1 < v0 and f <= v0 + 1e-6 and t - t_change < 0.9:
            c = WHITE if int((t - t_change) * 14) % 2 == 0 else RED
        else:
            c = shade(PANEL2, -0.1)
        cx.rectangle(sx, y + 7, sw, bh - 14)
        _src(cx, c)
        cx.fill()
        cx.rectangle(sx, y + 7, sw, 5)
        _src(cx, WHITE, 0.25 if f <= v else 0.05)
        cx.fill()
    cx.pop_group_to_source()
    cx.paint_with_alpha(a_out)
    cx.restore()


def counter(cx, t, keys, total, label="", x=W - 70, y=70, dur=None, col=RED, icon="•"):
    """Counter like 'SWALLOWED 5/6'. keys = [(time, value), ...]; bumps when the value changes."""
    a_in, a_out = _life(t, dur, 0.3, 0.25)
    if a_in <= 0 or a_out <= 0:
        return
    val, changed = keys[0][1], -9.0
    for (kt, kv) in keys:
        if t >= kt:
            if kv != val:
                changed = kt
            val = kv
    bump = 1 + 0.35 * math.exp(-(t - changed) * 8) if t - changed < 1 else 1
    cx.save()
    cx.push_group()
    txt = f"{val}/{total}"
    px = 10
    wnum = pixel_width(txt, px)
    pixel_text(cx, label, x, y, 5, WHITE, align="right")
    cx.save()
    _scaled(cx, x - wnum / 2, y + 74, bump)
    pixel_text(cx, txt, x, y + 40, px, (shade(col, 0.3), col), align="right")
    cx.restore()
    # pips
    for i in range(total):
        pxp = x - (total - i) * 34 + 6
        _stepped(cx, pxp, y + 130, 24, 24, 4)
        _src(cx, INK)
        cx.fill()
        _stepped(cx, pxp + 3, y + 133, 18, 18, 3)
        _src(cx, col if i < val else PANEL2)
        cx.fill()
    cx.pop_group_to_source()
    cx.paint_with_alpha(a_in * a_out)
    cx.restore()


def stage_tag(cx, t, text, x=70, y=H - 140, dur=None, tag="STAGE", accent=CYAN):
    a_in, a_out = _life(t, dur, 0.25, 0.25)
    if a_in <= 0 or a_out <= 0:
        return
    cx.save()
    cx.push_group()
    w, h = chip(cx, tag, x, y, px=5, bg=accent, fg=INK)
    rev = prog(t, 0.15, 0.15 + 0.035 * len(text))
    tw = pixel_text(cx, text, x + w + 22, y + 8, 6, WHITE, reveal=rev)
    if rev >= 1 and int(t * 3) % 2 == 0:
        cx.rectangle(x + w + 22 + tw + 10, y + 8, 6 * 4, 6 * 7)
        _src(cx, accent)
        cx.fill()
    cx.pop_group_to_source()
    cx.paint_with_alpha(a_in * a_out)
    cx.restore()


def score_pop(cx, t, text, x, y, col=GOLD, px=7):
    """Floating '+1 ...' text that rises and fades over ~1.2 s."""
    if t < 0 or t > 1.3:
        return
    k = back_out(clamp(t / 0.25))
    a = clamp((1.3 - t) / 0.4)
    cx.save()
    _scaled(cx, x, y, max(0.01, k))
    pixel_text(cx, text, x, y - 80 * ease_out(clamp(t / 1.3)), px, col, align="center", alpha=a)
    cx.restore()


def callout(cx, t, text, x, y, tx, ty, col=GOLD, px=5, dur=2.2):
    """A deadpan label at (x, y) with a hand-drawn arrow that draws itself towards the point (tx, ty)."""
    a_in, a_out = _life(t, dur, 0.2, 0.3)
    if a_in <= 0 or a_out <= 0:
        return
    cx.save()
    cx.push_group()
    tw = pixel_width(text, px)
    pad = px * 2
    cx.rectangle(x - tw / 2 - pad, y - pad, tw + 2 * pad, px * 7 + 2 * pad)
    cx.set_source_rgba(0.05, 0.03, 0.1, 0.85)
    cx.fill_preserve()
    _src(cx, col)
    cx.set_line_width(4)
    cx.stroke()
    pixel_text(cx, text, x, y, px, col, align="center")
    # arrow from the label edge to the target, slightly curved, drawn on over 0.3 s
    sx, sy = x, (y + px * 7 + pad) if ty > y else (y - pad)
    u = ease_out(clamp(t / 0.35))
    ex, ey = sx + (tx - sx) * u, sy + (ty - sy) * u
    mx, my = (sx + ex) / 2 + (ey - sy) * 0.18, (sy + ey) / 2 - (ex - sx) * 0.18
    cx.move_to(sx, sy)
    cx.curve_to(mx, my, mx, my, ex, ey)
    cx.set_line_width(6)
    cx.set_line_cap(1)
    cx.stroke()
    ang = math.atan2(ey - my, ex - mx)
    for d in (2.6, -2.6):
        cx.move_to(ex, ey)
        cx.line_to(ex + 26 * math.cos(ang + d), ey + 26 * math.sin(ang + d))
    cx.stroke()
    cx.pop_group_to_source()
    cx.paint_with_alpha(a_in * a_out)
    cx.restore()


# ------------------------------------------------------------------ mid-video subscribe beat
def save_game(cx, t, x=None, y=560, dur=None, click_t=1.6):
    """'SAVE PROGRESS?' box: a pixel hand presses SUBSCRIBE, then 'SAVED' + bell."""
    a_in, a_out = _life(t, dur, 0.3, 0.3)
    if a_in <= 0 or a_out <= 0:
        return
    w, h = 760, 270
    x = (W - w) / 2 if x is None else x
    cx.save()
    _scaled(cx, x + w / 2, y + h / 2, max(0.01, back_out(a_in)))
    cx.push_group()
    panel(cx, x, y, w, h, border=GOLD)
    chip(cx, "SAVE POINT", x + 24, y - 30, px=5, bg=GOLD, fg=INK)
    pixel_text(cx, "SAVE PROGRESS?", x + w / 2, y + 38, 7, WHITE, align="center")
    pressed = t >= click_t
    bw, bh = 470, 96
    bx, by = x + (w - bw) / 2, y + 130
    down = 6 if pressed and t - click_t < 0.15 else 0
    _stepped(cx, bx - 5, by - 5 + 8, bw + 10, bh + 10, 9)
    _src(cx, INK)
    cx.fill()
    _stepped(cx, bx, by + down, bw, bh, 8)
    _src(cx, RED if not pressed else shade(DIM, -0.2))
    cx.fill()
    txt = "SUBSCRIBE" if not pressed else "SAVED ★"
    pixel_text(cx, txt, bx + bw / 2, by + down + 24, 7, WHITE, align="center")
    # bell wobble after press
    if pressed:
        tt = t - click_t
        ang = math.sin(tt * 18) * 0.5 * math.exp(-tt * 2.5)
        cx.save()
        cx.translate(bx + bw + 60, by + 20)
        cx.rotate(ang)
        pixel_text(cx, "★", 0, 0, 7, GOLD, align="center")
        cx.restore()
        for j in range(6):
            a = j * math.pi / 3 + tt * 2
            _sparkle(cx, bx + bw / 2 + math.cos(a) * (150 + tt * 140), by + 48 + math.sin(a) * (40 + tt * 50), 12,
                     GOLD, clamp(1 - tt))
    # pixel hand cursor
    away = ease_out(clamp((t - click_t - 0.3) / 0.4))
    hx = bx + bw * 0.62 + (1 - ease_out(clamp(t / click_t))) * 260 + away * 260
    hy = by + 70 + (1 - ease_out(clamp(t / click_t))) * 120 + down + away * 160
    if away < 1:
        cx.push_group()
        _hand(cx, hx, hy, 6)
        cx.pop_group_to_source()
        cx.paint_with_alpha(1 - away)
    cx.pop_group_to_source()
    cx.paint_with_alpha(a_out)
    cx.restore()


_HAND = ["..##......", ".#..#.....", ".#..#.....", ".#..###...", ".#..#..##.", "##..#..#.#", "#.......#.#",
         "#........#", ".#.......#", "..#.....#.", "...#####.."]


def _hand(cx, x, y, px):
    for pass_ in (0, 1):
        for r, row in enumerate(_HAND):
            for c, ch in enumerate(row):
                if pass_ == 0 and ch == "#":
                    cx.rectangle(x + c * px - 2, y + r * px - 2, px + 4, px + 4)
        if pass_ == 0:
            _src(cx, INK)
            cx.fill()
    # fill interior: scanline between outline pixels
    for r, row in enumerate(_HAND):
        idx = [i for i, ch in enumerate(row) if ch == "#"]
        if len(idx) >= 2:
            cx.rectangle(x + (idx[0] + 1) * px, y + r * px, (idx[-1] - idx[0] - 1) * px, px)
    _src(cx, WHITE)
    cx.fill()
    for r, row in enumerate(_HAND):
        for c, ch in enumerate(row):
            if ch == "#":
                cx.rectangle(x + c * px, y + r * px, px, px)
    _src(cx, INK)
    cx.fill()


# ------------------------------------------------------------------ CONTINUE? countdown
def continue_screen(cx, t, start=9, step=0.8, dim=0.75):
    """Darken the scene, 'CONTINUE?' and a counting-down number."""
    cx.save()
    _src(cx, hexc("#05030c"), dim * clamp(t / 0.4))
    cx.paint()
    if t > 0.2:
        pixel_text(cx, "CONTINUE?", W / 2, 330, 11, WHITE, align="center", reveal=prog(t, 0.2, 0.6))
        n = max(0, start - int(t / step))
        ph = (t / step) % 1.0
        k = 1 + 0.5 * math.exp(-ph * 7)
        cx.save()
        _scaled(cx, W / 2, 560, k)
        pixel_text(cx, str(n), W / 2, 470, 24, (shade(GOLD, 0.4), ORANGE), align="center", outline=8)
        cx.restore()
        if int(t * 2.5) % 2 == 0:
            pixel_text(cx, "PRESS START", W / 2, 720, 5, CYAN, align="center")
    cx.restore()


# ------------------------------------------------------------------ CRT post effect
_CRT_CACHE = {}


def _crt_masks(h, w):
    key = (h, w)
    if key not in _CRT_CACHE:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        nx, ny = (xx / w - 0.5) * 2, (yy / h - 0.5) * 2
        vig = 1 - 0.38 * np.clip((nx ** 2 * 0.8 + ny ** 2) - 0.25, 0, None) ** 1.2
        scan = np.where((yy.astype(int) % 3) == 2, 0.86, 1.0).astype(np.float32)
        _CRT_CACHE[key] = (vig * scan)[..., None].astype(np.float32)
    return _CRT_CACHE[key]


def crt(surface, t=0.0, fringe=2, grain=0.012, flicker=0.015, seed=0):
    """In-place CRT look on an ARGB32 surface: RGB fringe, scanlines, vignette, grain, flicker."""
    surface.flush()
    h, w = surface.get_height(), surface.get_width()
    stride = surface.get_stride()
    buf = np.ndarray((h, stride // 4, 4), dtype=np.uint8, buffer=surface.get_data())
    img = buf[:, :w, :3].astype(np.float32)  # BGR order (little-endian ARGB32)
    if fringe:
        img[:, fringe:, 2] = img[:, :-fringe, 2].copy()   # red shifts right
        img[:, :-fringe, 0] = img[:, fringe:, 0].copy()   # blue shifts left
    img *= _crt_masks(h, w)
    rng = np.random.default_rng(int(t * 30) + seed)
    if grain:
        img += rng.normal(0, 255 * grain, (h // 2, w // 2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1)[:h, :w]
    if flicker:
        img *= 1 + flicker * math.sin(t * 50.0)
    buf[:, :w, :3] = np.clip(img, 0, 255).astype(np.uint8)
    surface.mark_dirty()
