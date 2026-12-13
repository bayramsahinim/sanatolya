"""Our own blocky drawings for the Deep Freeze short (no Mojang images): the Frostbite, a zombie, ice balls,
icicles, a torch, brittle ice with crack stages, powder snow, the ice cave, leather armour, flames, a frozen
ice cube, the 16-block ruler and an armour tier list. All draw functions are centred on (0, 0) for
jeans_pocket.art.sticker()."""
import math

import cairo
import numpy as np

from cinecode.core import ellipse, fs, hexc, line, rrect, src
from episodes.jeans_pocket.art import INK2, WHITE, _font

INK = INK2


def shade(col, k):
    r, g, b = col[:3]
    if k > 0:
        return (r + (1 - r) * k, g + (1 - g) * k, b + (1 - b) * k, 1)
    return (r * (1 + k), g * (1 + k), b * (1 + k), 1)


def _px(c, x0, y0, cols, rows, px, colour_at, outline=True):
    for j in range(rows):
        for i in range(cols):
            col = colour_at(i, j)
            if col is None:
                continue
            c.rectangle(x0 + i * px, y0 + j * px, px + 0.6, px + 0.6)
            src(c, col)
            c.fill()
    if outline:
        c.rectangle(x0, y0, cols * px, rows * px)
        src(c, INK)
        c.set_line_width(6)
        c.stroke()


def _noise_col(base, rng, amt=0.08):
    return lambda i, j: shade(base, float(rng.uniform(-amt, amt)))


# ------------------------------------------------------------------ mobs (side view, arms forward)
ZOMBIE = dict(skin=hexc("#5E9C47"), hair=hexc("#3E6E2E"), shirt=hexc("#2FA3A6"), pants=hexc("#3B3FA0"),
              eye=hexc("#111111"))
FROST = dict(skin=hexc("#BFE3F2"), hair=hexc("#EAF8FF"), shirt=hexc("#2B4C7E"), pants=hexc("#1D2F55"),
             eye=hexc("#1A5FB4"))


def draw_mob(c, kind="frost", ball=False, walk=0.0, angry=True):
    """Blocky zombie / frostbite, side view facing right, arms out in front. ~ 300 x 560."""
    P = FROST if kind == "frost" else ZOMBIE
    px = 22
    rng = np.random.default_rng(7 if kind == "frost" else 3)
    # legs (one forward, one back when walking)
    for k, sgn in ((0, 1), (1, -1)):
        c.save()
        c.translate(-px * 2 + px * 2 * 0, 110)
        c.rotate(sgn * 0.35 * walk)
        _px(c, -px * 2, 0, 4, 7, px, _noise_col(shade(P["pants"], -0.15 * k), rng, 0.06))
        c.restore()
    # back arm
    _px(c, -px * 2, -150, 11, 4, px, _noise_col(shade(P["skin"], -0.18), rng))
    # body (side: 4 wide)
    _px(c, -px * 4, -170, 4, 12, px, lambda i, j: shade(P["shirt"] if j < 9 else P["pants"],
                                                         float(rng.uniform(-0.07, 0.07))))
    # head 8x8
    hx, hy = -px * 5, -170 - 8 * px

    def head(i, j):
        if j < 2 or (j == 2 and i < 3):
            return shade(P["hair"], float(rng.uniform(-0.06, 0.06)))
        if j == 3 and i in (5, 6):
            return P["eye"] if not angry or i == 6 else shade(P["eye"], 0.3)
        if j == 6 and i in (5, 6, 7):
            return shade(P["skin"], -0.4)
        return shade(P["skin"], float(rng.uniform(-0.07, 0.07)))
    _px(c, hx, hy, 8, 8, px, head)
    if kind == "frost":  # frosty spikes on the head and frost on the shoulders
        for k, (x, h_) in enumerate([(-100, 50), (-60, 70), (-20, 45), (20, 60), (52, 40)]):
            c.move_to(x - 16, hy + 2)
            c.line_to(x, hy - h_)
            c.line_to(x + 16, hy + 2)
            c.close_path()
            fs(c, hexc("#DDF4FF"), INK, 5)
        if angry:
            line(c, [(hx + px * 4.6, hy + px * 2.6), (hx + px * 7.4, hy + px * 3.1)], INK, 8)
    # front arm (reaching forward)
    _px(c, -px * 3, -165, 12, 4, px, _noise_col(P["skin"], rng))
    if kind == "frost":  # little icicles hanging under the arm
        for x in (-20, 40, 100, 160):
            c.move_to(x - 10, -165 + 4 * px)
            c.line_to(x, -165 + 4 * px + 34)
            c.line_to(x + 10, -165 + 4 * px)
            c.close_path()
            fs(c, hexc("#E6F7FF"), INK, 4)
    if ball:
        c.save()
        c.translate(-px * 3 + 12 * px + 20, -165 + 2 * px)
        c.scale(0.55, 0.55)
        draw_ice_ball(c)
        c.restore()


def draw_ice_ball(c, r=110):
    """Chunky icy snowball: pixel-faceted blue sphere with a white highlight."""
    c.save()
    c.new_path()
    c.arc(0, 0, r, 0, 2 * math.pi)
    c.clip()
    rng = np.random.default_rng(11)
    px = r / 4
    for j in range(-5, 5):
        for i in range(-5, 5):
            d = math.hypot(i + 0.5 + 1.2, j + 0.5 + 1.2) / 6.5
            col = shade(hexc("#8FD3F4"), 0.45 - 0.75 * d + float(rng.uniform(-0.06, 0.06)))
            c.rectangle(i * px, j * px, px + 0.6, px + 0.6)
            src(c, col)
            c.fill()
    c.restore()
    c.new_path()
    c.arc(0, 0, r, 0, 2 * math.pi)
    fs(c, None, INK, 8)
    rrect(c, -r * 0.55, -r * 0.6, r * 0.32, r * 0.24, 6)
    src(c, (1, 1, 1, 0.85))
    c.fill()


def draw_snowflake(c, r=120, col="#7FD3FF"):
    for k in range(6):
        a = k * math.pi / 3
        x, y = r * math.cos(a), r * math.sin(a)
        line(c, [(0, 0), (x, y)], INK, 26)
        for f in (0.55,):
            bx, by = x * f, y * f
            for s in (-1, 1):
                b = a + s * 0.7
                line(c, [(bx, by), (bx + 0.35 * r * math.cos(b), by + 0.35 * r * math.sin(b))], INK, 22)
    for k in range(6):
        a = k * math.pi / 3
        x, y = r * math.cos(a), r * math.sin(a)
        line(c, [(0, 0), (x, y)], hexc(col), 13)
        bx, by = x * 0.55, y * 0.55
        for s in (-1, 1):
            b = a + s * 0.7
            line(c, [(bx, by), (bx + 0.35 * r * math.cos(b), by + 0.35 * r * math.sin(b))], hexc(col), 10)


# ------------------------------------------------------------------ blocks
def _cube(c, s, top, left, right, draw_face=None):
    """Isometric cube of edge s centred at (0, 0)."""
    h = s * 0.5
    T = [(0, -s), (s * 0.87, -h), (0, 0), (-s * 0.87, -h)]
    Lf = [(-s * 0.87, -h), (0, 0), (0, s), (-s * 0.87, h)]
    Rf = [(0, 0), (s * 0.87, -h), (s * 0.87, h), (0, s)]
    for poly, col in ((T, top), (Lf, left), (Rf, right)):
        c.move_to(*poly[0])
        for p in poly[1:]:
            c.line_to(*p)
        c.close_path()
        src(c, col)
        c.fill()
    if draw_face:
        draw_face(c, s)
    for poly in (T, Lf, Rf):
        c.move_to(*poly[0])
        for p in poly[1:]:
            c.line_to(*p)
        c.close_path()
        src(c, INK)
        c.set_line_width(7)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.stroke()


_CR = [[(0.0, -0.75), (0.12, -0.45), (-0.08, -0.25)],
       [(-0.08, -0.25), (-0.45, -0.1), (-0.62, 0.1)], [(-0.08, -0.25), (0.35, -0.05), (0.6, -0.3)],
       [(-0.45, -0.1), (-0.5, 0.45)], [(0.35, -0.05), (0.42, 0.55)], [(-0.08, -0.25), (0.05, 0.5)]]


def draw_brittle(c, stage=0, s=150):
    """Brittle ice block; stage 0-3 adds cracks (on the top and front faces)."""
    _cube(c, s, hexc("#CDEFFF"), hexc("#9ED6F2"), hexc("#7EC0E6"))
    rng = np.random.default_rng(5)
    for k in range(4):  # frosty specks
        x, y = rng.uniform(-0.6, 0.6) * s, rng.uniform(-0.8, 0.6) * s
        rrect(c, x, y, 14, 8, 3)
        src(c, (1, 1, 1, 0.7))
        c.fill()
    n = [0, 2, 4, 6][stage]
    for seg in _CR[:n]:
        c.new_path()
        for i, (x, y) in enumerate(seg):
            (c.move_to if i == 0 else c.line_to)(x * s, y * s)
        src(c, INK)
        c.set_line_width(9)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.stroke()


def draw_powder_snow(c, s=170, sinking=0.0):
    """Powder snow block with a zombie head sinking in (sinking 0..1)."""
    _cube(c, s, hexc("#FFFFFF"), hexc("#E4EEF6"), hexc("#CCDCEA"))
    for k in range(6):
        ellipse(c, (k - 2.5) * 40, -s * 0.55 + (k % 2) * 30, 14, 8)
        src(c, (0.8, 0.88, 0.95, 1))
        c.fill()


def draw_icicles(c, n=7, w_=820):
    """A strip of packed ice ceiling with icicles hanging down."""
    rng = np.random.default_rng(9)
    px = w_ / 20
    _px(c, -w_ / 2, -150, 20, 2, px, lambda i, j: shade(hexc("#8CC8F0"), float(rng.uniform(-0.1, 0.12))))
    for k in range(n):
        x = -w_ / 2 + (k + 0.5) * w_ / n + rng.uniform(-20, 20)
        L = rng.uniform(140, 250)
        wd = rng.uniform(34, 52)
        c.move_to(x - wd, -150 + 2 * px)
        c.line_to(x - wd * 0.45, -150 + 2 * px + L * 0.6)
        c.line_to(x, -150 + 2 * px + L)
        c.line_to(x + wd * 0.45, -150 + 2 * px + L * 0.6)
        c.line_to(x + wd, -150 + 2 * px)
        c.close_path()
        g = cairo.LinearGradient(x - wd, 0, x + wd, 0)
        g.add_color_stop_rgba(0, 0.95, 0.99, 1, 1)
        g.add_color_stop_rgba(1, 0.55, 0.8, 0.95, 1)
        c.set_source(g)
        c.fill_preserve()
        src(c, INK)
        c.set_line_width(6)
        c.stroke()


def draw_icicle(c, L=380, wd=90):
    """One big falling icicle (point down)."""
    c.move_to(-wd, -L / 2)
    c.line_to(-wd * 0.5, L * 0.1)
    c.line_to(0, L / 2)
    c.line_to(wd * 0.5, L * 0.1)
    c.line_to(wd, -L / 2)
    c.close_path()
    g = cairo.LinearGradient(-wd, 0, wd, 0)
    g.add_color_stop_rgba(0, 0.96, 0.99, 1, 1)
    g.add_color_stop_rgba(1, 0.5, 0.78, 0.95, 1)
    c.set_source(g)
    c.fill_preserve()
    src(c, INK)
    c.set_line_width(8)
    c.stroke()
    line(c, [(-wd * 0.45, -L * 0.4), (-wd * 0.15, L * 0.15)], (1, 1, 1, 0.9), 10)


def draw_torch(c):
    """Blocky torch: wooden stick, glowing flame."""
    g = cairo.RadialGradient(0, -120, 10, 0, -120, 200)
    g.add_color_stop_rgba(0, 1, 0.85, 0.3, 0.55)
    g.add_color_stop_rgba(1, 1, 0.85, 0.3, 0)
    c.set_source(g)
    c.arc(0, -120, 200, 0, 2 * math.pi)
    c.fill()
    _px(c, -24, -80, 2, 9, 24, lambda i, j: shade(hexc("#8A5A2B"), -0.15 * i))
    _px(c, -24, -130, 2, 2, 24, lambda i, j: (hexc("#FFE36B"), hexc("#FFB52E"), hexc("#FF7A1A"), hexc("#FFF4B0"))[(i + 2 * j) % 4])
    draw_flame(c, 0, -150, 0.45)


def draw_flame(c, x=0, y=0, s=1.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    for col, k in ((hexc("#FF5A1F"), 1.0), (hexc("#FFB21F"), 0.7), (hexc("#FFF07A"), 0.4)):
        c.move_to(0, -170 * k)
        c.curve_to(60 * k, -90 * k, 110 * k, -40 * k, 90 * k, 40 * k)
        c.curve_to(70 * k, 100 * k, -70 * k, 100 * k, -90 * k, 40 * k)
        c.curve_to(-110 * k, -40 * k, -30 * k, -60 * k, 0, -170 * k)
        c.close_path()
        fs(c, col, INK if k == 1.0 else None, 7 if k == 1.0 else 0)
    c.restore()


def draw_fire_ring(c):
    """Flames around a figure (drawn behind Just Needy): five flames."""
    for x, y, s in ((-200, 0, 1.0), (200, 0, 1.0), (-110, 40, 0.8), (110, 40, 0.85), (0, 60, 0.7)):
        draw_flame(c, x, y, s)


def draw_tunic(c, col="#9C6436", bad=False):
    """Blocky leather tunic (front)."""
    base = hexc(col)
    rng = np.random.default_rng(4)
    pts = [(-150, -150), (-60, -170), (-30, -140), (30, -140), (60, -170), (150, -150), (190, -40),
           (120, -10), (110, 170), (-110, 170), (-120, -10), (-190, -40)]
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.close_path()
    c.save()
    c.clip_preserve()
    for j in range(-9, 9):
        for i in range(-10, 10):
            c.rectangle(i * 20, j * 20, 20.6, 20.6)
            src(c, shade(base, float(rng.uniform(-0.08, 0.08)) - (0.12 if i > 4 else 0)))
            c.fill()
    c.restore()
    fs(c, None, INK, 8)
    line(c, [(-110, 120), (110, 120)], shade(base, -0.35), 10)
    for x in (-30, 30):
        line(c, [(x, -140), (x * 0.6, -60)], shade(base, -0.35), 6)


def draw_ice_cube(c, w_=420, h_=560):
    """Translucent ice block to freeze a character in."""
    rrect(c, -w_ / 2, -h_ / 2, w_, h_, 26)
    src(c, (0.6, 0.85, 1.0, 0.45))
    c.fill_preserve()
    src(c, (0.25, 0.55, 0.85, 0.9))
    c.set_line_width(10)
    c.stroke()
    for k, (x0, y0, x1, y1) in enumerate([(-150, -230, -60, -120), (-170, -120, -120, -60), (120, 120, 170, 60)]):
        line(c, [(x0, y0), (x1, y1)], (1, 1, 1, 0.8), 14 - 3 * k)


def draw_cave(c, w_=900, h_=760):
    """Ice cave window: dark blue cave, ice walls, hanging icicles, glowing crystals."""
    rrect(c, -w_ / 2, -h_ / 2, w_, h_, 40)
    c.save()
    c.clip_preserve()
    g = cairo.LinearGradient(0, -h_ / 2, 0, h_ / 2)
    g.add_color_stop_rgb(0, 0.10, 0.20, 0.42)
    g.add_color_stop_rgb(1, 0.20, 0.45, 0.70)
    c.set_source(g)
    c.fill()
    rng = np.random.default_rng(12)
    px = 45
    for j in range(h_ // px + 1):           # ice walls (left, right, floor)
        for i in range(w_ // px + 1):
            x, y = -w_ / 2 + i * px, -h_ / 2 + j * px
            wall = i < 3 - (j % 4 == 0) or i > w_ // px - 4 + (j % 5 == 0) or j > h_ // px - 3 or j < 2
            if wall:
                c.rectangle(x, y, px + 0.6, px + 0.6)
                ice = rng.random() > 0.15
                src(c, shade(hexc("#9FD8F5") if ice else hexc("#E9E4DA"), float(rng.uniform(-0.15, 0.1))))
                c.fill()
    for k in range(9):                      # icicles from the ceiling
        x = -w_ / 2 + 140 + k * (w_ - 280) / 8 + rng.uniform(-15, 15)
        L = rng.uniform(80, 200)
        c.move_to(x - 22, -h_ / 2 + 2 * px)
        c.line_to(x, -h_ / 2 + 2 * px + L)
        c.line_to(x + 22, -h_ / 2 + 2 * px)
        c.close_path()
        fs(c, hexc("#E8F8FF"), INK, 4)
    for x in (-240, -40, 210):              # glowing ice crystals on the floor
        gl = cairo.RadialGradient(x, h_ / 2 - 3 * px, 5, x, h_ / 2 - 3 * px, 110)
        gl.add_color_stop_rgba(0, 0.6, 0.95, 1, 0.7)
        gl.add_color_stop_rgba(1, 0.6, 0.95, 1, 0)
        c.set_source(gl)
        c.paint()
        for dx, hh in ((-18, 70), (8, 100), (30, 60)):
            c.move_to(x + dx - 14, h_ / 2 - 3 * px + 10)
            c.line_to(x + dx, h_ / 2 - 3 * px - hh)
            c.line_to(x + dx + 14, h_ / 2 - 3 * px + 10)
            c.close_path()
            fs(c, hexc("#B8F1FF"), INK, 4)
    c.restore()
    rrect(c, -w_ / 2, -h_ / 2, w_, h_, 40)
    fs(c, None, INK, 10)


def draw_blocks_ruler(c, n=16, cell=50):
    """A row of n little grass-ish blocks with a big count above (16 BLOCKS)."""
    rng = np.random.default_rng(1)
    x0 = -n * cell / 2
    for k in range(n):
        x = x0 + k * cell
        c.rectangle(x, 0, cell, cell * 0.3)
        src(c, shade(hexc("#E9F6FF"), float(rng.uniform(-0.05, 0.02))))
        c.fill()
        c.rectangle(x, cell * 0.3, cell, cell * 0.7)
        src(c, shade(hexc("#8B6A4A"), float(rng.uniform(-0.1, 0.05))))
        c.fill()
        c.rectangle(x, 0, cell, cell)
        src(c, INK)
        c.set_line_width(4)
        c.stroke()
    line(c, [(x0, -40), (-x0, -40)], INK, 8)
    for x in (x0, -x0):
        line(c, [(x, -62), (x, -18)], INK, 8)


def draw_tier(c, hl=3):
    """Armour tier list: DIAMOND / IRON / GOLD / LEATHER, `hl` row highlighted."""
    rows = [("S", "DIAMOND", "#4FD3D9"), ("A", "IRON", "#D9DDE3"), ("B", "GOLD", "#F6C93C"),
            ("F", "LEATHER", "#A86A3A")]
    tier_cols = ["#FF7F7F", "#FFBF7F", "#FFDF7F", "#7F7FFF"]
    for k, (t, name, col) in enumerate(rows):
        y = -230 + k * 120
        rrect(c, -330, y, 120, 105, 14)
        fs(c, hexc(tier_cols[k]), INK, 6)
        _font(c, 70)
        e = c.text_extents(t)
        c.move_to(-270 - e.x_advance / 2, y + 78)
        src(c, INK)
        c.show_text(t)
        rrect(c, -195, y, 525, 105, 14)
        fs(c, hexc("#FFF6E0") if k == hl else WHITE, INK, 6 if k != hl else 10)
        _px(c, -175, y + 20, 3, 3, 22, lambda i, j, col=col: shade(hexc(col), (i - j) * 0.06), outline=False)
        _font(c, 60)
        c.move_to(-90, y + 75)
        src(c, INK)
        c.show_text(name)


def draw_timer(c, txt="22s"):
    """Round stopwatch."""
    c.arc(0, 20, 150, 0, 2 * math.pi)
    fs(c, WHITE, INK, 12)
    rrect(c, -30, -175, 60, 45, 10)
    fs(c, hexc("#E8302A"), INK, 7)
    for k in range(12):
        a = k * math.pi / 6
        line(c, [(125 * math.cos(a), 20 + 125 * math.sin(a)), (108 * math.cos(a), 20 + 108 * math.sin(a))], INK, 6)
    _font(c, 96)
    e = c.text_extents(txt)
    c.move_to(-e.x_advance / 2, 55)
    src(c, hexc("#1A5FB4"))
    c.show_text(txt)


def draw_snail(c):
    """Slow-down icon: a cute snail."""
    c.move_to(-200, 70)
    c.curve_to(-150, 40, 150, 40, 210, 70)
    c.curve_to(150, 100, -150, 100, -200, 70)
    fs(c, hexc("#B8E07A"), INK, 7)
    c.arc(-10, -10, 90, 0, 2 * math.pi)
    fs(c, hexc("#E8A04A"), INK, 8)
    c.new_path()
    for k in range(60):
        a = k * 0.25
        r = 75 - k * 1.1
        (c.move_to if k == 0 else c.line_to)(-10 + r * math.cos(a), -10 + r * math.sin(a))
    src(c, INK)
    c.set_line_width(6)
    c.stroke()
    for x in (150, 185):
        line(c, [(x, 55), (x + 10, -30)], INK, 6)
        c.arc(x + 10, -38, 10, 0, 2 * math.pi)
        fs(c, INK, None, 0)
