"""Thumbnail mockup: "Your Life as Zeus: Will You Become Your Father?"

Concept: left = LVL 1, baby Zeus in the Cretan cave with Kronos looming out of the dark;
right = LVL 99, King Zeus with a lightning bolt, and the shadow behind him is Kronos.

    python -m episodes.zeus.thumbnail [out_dir]
"""
import math
import sys
import pathlib
import random

import cairo

W, H = 1280, 720          # design units; rendered at SCALE
SCALE = 1.5               # -> 1920x1080 master, also exported at 1280x720
INK = (0.07, 0.05, 0.10)
FONT = "Montserrat ExtraBold"

# ---------------------------------------------------------------- helpers

def rgb(h, a=1.0):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (a,)


def fill_stroke(cr, fill, lw=5, stroke=INK):
    if isinstance(fill, cairo.Pattern):
        cr.set_source(fill)
    else:
        cr.set_source_rgba(*fill)
    cr.fill_preserve()
    if lw:
        cr.set_source_rgba(*stroke) if len(stroke) == 4 else cr.set_source_rgb(*stroke)
        cr.set_line_width(lw)
        cr.set_line_join(cairo.LINE_JOIN_ROUND)
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.stroke()
    else:
        cr.new_path()


def ellipse(cr, x, y, rx, ry, rot=0.0):
    cr.save()
    cr.translate(x, y)
    cr.rotate(rot)
    cr.scale(rx, ry)
    cr.arc(0, 0, 1, 0, 2 * math.pi)
    cr.restore()


def glow(cr, x, y, r, col, a=0.8):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    c = rgb(col)
    g.add_color_stop_rgba(0, c[0], c[1], c[2], a)
    g.add_color_stop_rgba(0.35, c[0], c[1], c[2], a * 0.45)
    g.add_color_stop_rgba(1, c[0], c[1], c[2], 0)
    cr.set_source(g)
    cr.arc(x, y, r, 0, 2 * math.pi)
    cr.fill()


def poly(cr, pts, close=True):
    cr.move_to(*pts[0])
    for p in pts[1:]:
        cr.line_to(*p)
    if close:
        cr.close_path()


def smooth(cr, pts, close=True, t=0.5):
    """Catmull-Rom through pts."""
    n = len(pts)
    P = pts if not close else pts
    cr.move_to(*P[0])
    rng = range(n if close else n - 1)
    for i in rng:
        p0 = P[(i - 1) % n] if close or i > 0 else P[i]
        p1 = P[i]
        p2 = P[(i + 1) % n]
        p3 = P[(i + 2) % n] if close or i + 2 < n else P[(i + 1) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) * t / 3, p1[1] + (p2[1] - p0[1]) * t / 3)
        c2 = (p2[0] - (p3[0] - p1[0]) * t / 3, p2[1] - (p3[1] - p1[1]) * t / 3)
        cr.curve_to(*c1, *c2, *p2)
    if close:
        cr.close_path()


def bolt_path(cr, x0, y0, x1, y1, w, seed=1, segs=5):
    """A cartoon lightning bolt shape (filled zig-zag) from (x0,y0) to (x1,y1)."""
    rnd = random.Random(seed)
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    left, right = [], []
    for i in range(segs + 1):
        t = i / segs
        off = (1 if i % 2 else -1) * w * 0.9 if 0 < i < segs else 0
        cx, cy = x0 + dx * t + nx * off, y0 + dy * t + ny * off
        ww = w * (1 - t * 0.85)
        left.append((cx + nx * ww * 0.5, cy + ny * ww * 0.5))
        right.append((cx - nx * ww * 0.5 + ux * w * 0.3, cy - ny * ww * 0.5 + uy * w * 0.3))
    poly(cr, left + right[::-1])


def classic_bolt(cr, x, y, h, rot=0.0, wr=0.5):
    """Iconic lightning-bolt glyph centred on (x, y), height h."""
    pts = [(0.30, 0.0), (0.80, 0.0), (0.55, 0.36), (0.88, 0.36), (0.18, 1.0), (0.38, 0.54), (0.08, 0.54)]
    w = h * wr / 0.8
    cr.save()
    cr.translate(x, y)
    cr.rotate(rot)
    poly(cr, [((px - 0.48) * w, (py - 0.5) * h) for px, py in pts])
    cr.restore()


def text(cr, s, x, y, size, fill, stroke=INK, lw=14, anchor='l', tilt=0.0, shadow=True):
    cr.save()
    cr.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(size)
    ext = cr.text_extents(s)
    if anchor == 'r':
        x -= ext.x_advance
    elif anchor == 'c':
        x -= ext.x_advance / 2
    cr.translate(x, y)
    cr.rotate(tilt)
    if shadow:
        cr.move_to(6, 8)
        cr.text_path(s)
        cr.set_source_rgba(0, 0, 0, 0.55)
        cr.set_line_width(lw)
        cr.set_line_join(cairo.LINE_JOIN_ROUND)
        cr.stroke_preserve()
        cr.fill()
    cr.move_to(0, 0)
    cr.text_path(s)
    cr.set_source_rgba(*stroke) if len(stroke) == 4 else cr.set_source_rgb(*stroke)
    cr.set_line_width(lw)
    cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.stroke_preserve()
    if isinstance(fill, cairo.Pattern):
        cr.set_source(fill)
    else:
        cr.set_source_rgba(*fill)
    cr.fill()
    cr.restore()
    return ext.x_advance


# ---------------------------------------------------------------- split geometry

SPLIT = [(585, -10), (640, 185), (602, 196), (668, 395), (626, 408), (700, 730)]
RIGHT_POLY = SPLIT + [(1290, 730), (1290, -10)]
LEFT_POLY = SPLIT + [(-10, 730), (-10, -10)]


# ---------------------------------------------------------------- characters

def kronos_face(cr, cx, cy, s, eyes='#ff8a1f', skin='#6a6370', beard='#3d3744', mouth_open=1.0):
    """Big titan face (used as the looming face on the left)."""
    cr.save()
    cr.translate(cx, cy)
    cr.scale(s, s)
    # hair mass
    smooth(cr, [(-190, -40), (-170, -170), (-60, -235), (70, -235), (175, -165), (195, -40),
                (150, 40), (-150, 40)])
    fill_stroke(cr, rgb(beard), 0)
    # head
    smooth(cr, [(-150, -120), (-60, -185), (60, -185), (150, -120), (165, 10), (120, 120),
                (0, 165), (-120, 120), (-165, 10)])
    g = cairo.LinearGradient(0, -190, 0, 160)
    g.add_color_stop_rgb(0, *rgb('#77707c')[:3])
    g.add_color_stop_rgb(1, *rgb(skin)[:3])
    fill_stroke(cr, g, 7)
    # cracks
    cr.set_source_rgba(*INK[:3], 0.7)
    cr.set_line_width(3.5)
    for pts in [[(-120, -140), (-95, -110), (-105, -85)], [(110, -150), (90, -120), (100, -95), (85, -70)],
                [(-150, 20), (-120, 30), (-118, 55)]]:
        poly(cr, pts, close=False)
        cr.stroke()
    # beard
    smooth(cr, [(-160, 0), (-120, 110), (-70, 230), (0, 300), (70, 230), (120, 110), (160, 0),
                (110, 60), (0, 75), (-110, 60)])
    fill_stroke(cr, rgb(beard), 7)
    # mouth (open, hungry)
    if mouth_open:
        smooth(cr, [(-70, 90), (0, 75), (70, 90), (55, 150 * mouth_open + 20), (0, 175 * mouth_open + 20),
                    (-55, 150 * mouth_open + 20)])
        fill_stroke(cr, rgb('#3a0a10'), 6)
        cr.set_source_rgba(*rgb('#f4ead2'))
        for i in range(-3, 4):
            x = i * 18
            poly(cr, [(x - 9, 84 + abs(i) * 2), (x + 9, 84 + abs(i) * 2), (x, 104 + abs(i) * 2)])
            cr.fill()
            poly(cr, [(x - 8, 150 * mouth_open + 12), (x + 8, 150 * mouth_open + 12), (x, 133 * mouth_open + 10)])
            cr.fill()
    # brow (heavy, angry)
    for sx in (-1, 1):
        poly(cr, [(sx * 20, -30), (sx * 140, -75), (sx * 150, -48), (sx * 30, -5)])
        fill_stroke(cr, rgb(beard), 5)
    # eyes
    for sx in (-1, 1):
        glow(cr, sx * 78, -18, 95, eyes, 0.9)
    for sx in (-1, 1):
        ellipse(cr, sx * 78, -18, 34, 20, sx * 0.25)
        fill_stroke(cr, rgb('#ffe29a'), 5)
        ellipse(cr, sx * 78, -18, 14, 14)
        fill_stroke(cr, rgb(eyes), 0)
    # nose
    smooth(cr, [(0, -10), (-28, 50), (0, 62), (28, 50)])
    fill_stroke(cr, rgb('#6f6875'), 5)
    cr.restore()


def baby_zeus(cr, cx, cy, s):
    cr.save()
    cr.translate(cx, cy)
    cr.scale(s, s)
    # swaddle body
    smooth(cr, [(-95, -20), (0, -45), (95, -20), (110, 90), (60, 170), (-60, 170), (-110, 90)])
    g = cairo.LinearGradient(-100, 0, 100, 170)
    g.add_color_stop_rgb(0, *rgb('#ffffff')[:3])
    g.add_color_stop_rgb(1, *rgb('#b9c6d6')[:3])
    fill_stroke(cr, g, 6)
    cr.set_source_rgba(*INK[:3], 0.55)
    cr.set_line_width(4)
    for pts in [[(-90, 40), (0, 70), (95, 30)], [(-80, 110), (10, 125), (80, 100)]]:
        smooth(cr, pts, close=False)
        cr.stroke()
    # little fist with a spark
    ellipse(cr, 62, 52, 22, 20)
    fill_stroke(cr, rgb('#ffd2b0'), 5)
    glow(cr, 100, -10, 120, '#5fd0ff', 0.95)
    classic_bolt(cr, 100, -15, 110, 0.25)
    fill_stroke(cr, rgb('#fff6b0'), 5)
    # head
    ellipse(cr, 0, -110, 102, 96)
    g = cairo.RadialGradient(-30, -150, 10, 0, -110, 110)
    g.add_color_stop_rgb(0, *rgb('#ffe3cc')[:3])
    g.add_color_stop_rgb(1, *rgb('#f5b892')[:3])
    fill_stroke(cr, g, 6)
    # hair curl
    smooth(cr, [(-30, -200), (-5, -232), (30, -222), (20, -196), (0, -205)])
    fill_stroke(cr, rgb('#ffd75e'), 5)
    # cheeks
    for sx in (-1, 1):
        ellipse(cr, sx * 60, -72, 18, 11)
        cr.set_source_rgba(*rgb('#ff7f86', 0.55))
        cr.fill()
    # big scared eyes
    for sx in (-1, 1):
        ellipse(cr, sx * 38, -112, 27, 33)
        fill_stroke(cr, rgb('#ffffff'), 5)
        ellipse(cr, sx * 38 - 4, -104, 17, 21)
        fill_stroke(cr, rgb('#2b6fd1'), 0)
        ellipse(cr, sx * 38 - 4, -104, 9, 11)
        fill_stroke(cr, INK + (1,), 0)
        ellipse(cr, sx * 38 + 2, -115, 6, 7)
        fill_stroke(cr, rgb('#ffffff'), 0)
    # worried brows
    cr.set_line_width(6)
    cr.set_source_rgb(*INK)
    for sx in (-1, 1):
        cr.move_to(sx * 16, -176)
        cr.line_to(sx * 60, -160)
        cr.stroke()
    # mouth "o"
    ellipse(cr, 0, -58, 11, 14)
    fill_stroke(cr, rgb('#7a2430'), 4)
    cr.restore()


def kronos_silhouette(cr, cx, cy, s, col='#12061f', sickle=True):
    """The shadow on the wall: head + beard + raised sickle."""
    cr.save()
    cr.translate(cx, cy)
    cr.scale(s, s)
    c = rgb(col)
    # shoulders
    smooth(cr, [(-330, 420), (-300, 210), (-150, 140), (150, 140), (300, 210), (330, 420)])
    cr.set_source_rgba(*c)
    cr.fill()
    # raised arm + sickle (to the right)
    if sickle:
        poly(cr, [(230, 200), (300, 10), (345, 20), (290, 220)])
        cr.fill()
        cr.set_line_width(26)
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.move_to(320, 30)
        cr.line_to(345, -110)
        cr.stroke()
        cr.arc_negative(260, -110, 90, 0, math.pi * 1.05)
        cr.arc(260, -95, 62, math.pi * 1.05, 0)
        cr.close_path()
        cr.fill()
    # head with crown spikes
    smooth(cr, [(-150, -60), (-120, -170), (0, -210), (120, -170), (150, -60), (140, 60),
                (90, 200), (0, 260), (-90, 200), (-140, 60)])
    cr.fill()
    for i in range(-2, 3):
        x = i * 52
        poly(cr, [(x - 26, -175 + abs(i) * 12), (x, -255 + abs(i) * 22), (x + 26, -175 + abs(i) * 12)])
        cr.fill()
    # glowing eyes
    for sx in (-1, 1):
        glow(cr, sx * 55, -40, 70, '#ff7a1a', 0.95)
        ellipse(cr, sx * 55, -40, 24, 11, sx * 0.3)
        cr.set_source_rgba(*rgb('#ffd36b'))
        cr.fill()
    cr.restore()


def king_zeus(cr, cx, cy, s):
    cr.save()
    cr.translate(cx, cy)
    cr.scale(s, s)
    skin = cairo.LinearGradient(-120, -200, 120, 200)
    skin.add_color_stop_rgb(0, *rgb('#ffd7b3')[:3])
    skin.add_color_stop_rgb(1, *rgb('#e39a6c')[:3])

    # torso (muscular, cut by frame bottom)
    smooth(cr, [(-215, 420), (-205, 170), (-150, 95), (0, 70), (150, 95), (205, 170), (215, 420)])
    fill_stroke(cr, skin, 7)
    cr.set_source_rgba(*INK[:3], 0.55)
    cr.set_line_width(5)
    for pts in [[(-120, 190), (-40, 215), (-10, 190)], [(120, 190), (40, 215), (10, 190)],
                [(-60, 280), (-20, 290)], [(60, 280), (20, 290)]]:
        smooth(cr, pts, close=False)
        cr.stroke()
    # toga over right shoulder (mirrored)
    cr.save()
    cr.scale(-1, 1)
    smooth(cr, [(-215, 260), (-195, 140), (-120, 95), (40, 80), (150, 400), (-215, 430)])
    g = cairo.LinearGradient(-200, 100, 150, 420)
    g.add_color_stop_rgb(0, *rgb('#ffffff')[:3])
    g.add_color_stop_rgb(1, *rgb('#b8c0e0')[:3])
    fill_stroke(cr, g, 7)
    cr.set_source_rgba(*INK[:3], 0.45)
    for pts in [[(-150, 140), (-30, 200), (60, 330)], [(-190, 250), (-60, 300), (0, 400)]]:
        smooth(cr, pts, close=False)
        cr.stroke()
    # gold belt / brooch
    ellipse(cr, -120, 125, 24, 24)
    fill_stroke(cr, rgb('#ffc93a'), 5)
    cr.restore()

    # raised left arm (viewer's left) holding the bolt upright like a sceptre
    smooth(cr, [(-150, 110), (-215, 80), (-250, -20), (-225, -150), (-175, -160), (-185, -40),
                (-150, 60)])
    fill_stroke(cr, skin, 7)
    poly(cr, [(-245, -40), (-182, -48), (-178, -20), (-243, -10)])
    fill_stroke(cr, rgb('#ffc93a'), 5)
    glow(cr, -200, -330, 300, '#4fc3ff', 0.9)
    glow(cr, -200, -330, 120, '#e8fbff', 0.85)
    classic_bolt(cr, -190, -300, 360, -0.08, wr=0.44)
    fill_stroke(cr, rgb('#fff6b0'), 8)
    ellipse(cr, -202, -168, 44, 38)
    fill_stroke(cr, skin, 7)
    for i in range(3):
        ellipse(cr, -176, -192 + i * 22, 20, 12, -0.15)
        fill_stroke(cr, skin, 5)

    # neck
    poly(cr, [(-55, 20), (55, 20), (65, 110), (-65, 110)])
    fill_stroke(cr, skin, 6)

    # hair (white, flowing)
    smooth(cr, [(-175, -60), (-170, -200), (-60, -275), (70, -275), (180, -200), (185, -40),
                (150, 60), (-150, 60)])
    fill_stroke(cr, rgb('#eef2ff'), 7)
    # head
    smooth(cr, [(-125, -130), (-50, -205), (50, -205), (125, -130), (135, -20), (100, 60),
                (0, 95), (-100, 60), (-135, -20)])
    fill_stroke(cr, skin, 7)
    # beard (big)
    smooth(cr, [(-140, -40), (-130, 60), (-95, 170), (-40, 240), (0, 262), (40, 240), (95, 170),
                (130, 60), (140, -40), (95, 20), (40, 30), (0, 45), (-40, 30), (-95, 20)])
    g = cairo.LinearGradient(0, -40, 0, 260)
    g.add_color_stop_rgb(0, *rgb('#ffffff')[:3])
    g.add_color_stop_rgb(1, *rgb('#c9cfea')[:3])
    fill_stroke(cr, g, 7)
    cr.set_source_rgba(*INK[:3], 0.35)
    cr.set_line_width(4)
    for x in (-70, -30, 10, 50, 85):
        smooth(cr, [(x, 70), (x - 8, 140), (x * 0.6, 210)], close=False)
        cr.stroke()
    # moustache
    smooth(cr, [(0, 18), (-40, 10), (-95, 40), (-60, 48), (0, 40), (60, 48), (95, 40), (40, 10)])
    fill_stroke(cr, rgb('#ffffff'), 6)
    # nose
    smooth(cr, [(0, -70), (-22, 5), (0, 14), (22, 5)])
    fill_stroke(cr, rgb('#f0ab7f'), 5)
    # angry brows
    for sx in (-1, 1):
        poly(cr, [(sx * 12, -78), (sx * 108, -122), (sx * 112, -96), (sx * 22, -55)])
        fill_stroke(cr, rgb('#ffffff'), 5)
    # glowing eyes
    for sx in (-1, 1):
        glow(cr, sx * 58, -55, 75, '#43b8ff', 0.95)
    for sx in (-1, 1):
        poly(cr, [(sx * 28, -62), (sx * 92, -72), (sx * 86, -42), (sx * 32, -40)])
        fill_stroke(cr, rgb('#dff6ff'), 5)
        ellipse(cr, sx * 58, -54, 11, 11)
        fill_stroke(cr, rgb('#1ea1ff'), 0)
    # laurel crown (gold)
    for side in (-1, 1):
        for i in range(6):
            a = math.radians(200 + i * 14) if side < 0 else math.radians(340 - i * 14)
            x, y = 150 * math.cos(a), -95 + 150 * math.sin(a) * 0.75
            ellipse(cr, x, y, 30, 13, a + (0.9 if side < 0 else -0.9))
            fill_stroke(cr, rgb('#ffc93a'), 4)
    glow(cr, 0, -210, 50, '#fff1a8', 0.7)
    cr.restore()


def fit_size(cr, lines, size, max_w):
    """The largest size (<= size) at which every line is at most max_w wide (one size for all lines)."""
    cr.save()
    cr.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(size)
    w = max(cr.text_extents(t).x_advance for t in lines)
    cr.restore()
    return size if w <= max_w else size * max_w / w


# ---------------------------------------------------------------- scene

def draw(cr, title_right="LIKE", title_right2="FATHER?", left_tag="LVL 1", right_tag="LVL 99"):
    # ---------- LEFT PANEL
    cr.save()
    poly(cr, LEFT_POLY)
    cr.clip()
    g = cairo.RadialGradient(300, 420, 40, 300, 380, 700)
    g.add_color_stop_rgb(0, *rgb('#2c5a63')[:3])
    g.add_color_stop_rgb(0.55, *rgb('#11262b')[:3])
    g.add_color_stop_rgb(1, *rgb('#05090b')[:3])
    cr.set_source(g)
    cr.paint()
    # Kronos looming
    kronos_face(cr, 300, 215, 1.05)
    # darkness fading over the titan (so he emerges from the dark)
    g = cairo.LinearGradient(0, 0, 0, 720)
    g.add_color_stop_rgba(0, 0.02, 0.04, 0.05, 0.25)
    g.add_color_stop_rgba(0.45, 0.02, 0.04, 0.05, 0.05)
    g.add_color_stop_rgba(0.62, 0.02, 0.04, 0.05, 0.55)
    g.add_color_stop_rgba(1, 0.02, 0.04, 0.05, 0.85)
    cr.set_source(g)
    cr.paint()
    # cave rocks framing
    for pts, col in [([(-10, 520), (90, 470), (170, 540), (150, 730), (-10, 730)], '#0e1b1f'),
                     ([(430, 730), (470, 560), (560, 520), (680, 600), (700, 730)], '#0e1b1f'),
                     ([(-10, -10), (130, -10), (60, 120), (-10, 200)], '#0a1316')]:
        smooth(cr, pts)
        fill_stroke(cr, rgb(col), 6)
    # rim light behind baby
    glow(cr, 300, 560, 220, '#7fe7ff', 0.35)
    baby_zeus(cr, 300, 585, 0.92)
    cr.restore()

    # ---------- RIGHT PANEL
    cr.save()
    poly(cr, RIGHT_POLY)
    cr.clip()
    g = cairo.LinearGradient(600, 0, 1280, 720)
    g.add_color_stop_rgb(0, *rgb('#2a0a52')[:3])
    g.add_color_stop_rgb(0.55, *rgb('#3b1a8f')[:3])
    g.add_color_stop_rgb(1, *rgb('#1239a8')[:3])
    cr.set_source(g)
    cr.paint()
    glow(cr, 880, 470, 520, '#ffb347', 0.55)
    # storm streaks in the sky
    for (x0, y0, x1, y1, w, sd) in [(1180, 0, 1120, 260, 10, 11), (700, 0, 760, 200, 7, 12)]:
        glow(cr, x1, y1, 80, '#6fd3ff', 0.5)
        bolt_path(cr, x0, y0, x1, y1, w, seed=sd, segs=4)
        fill_stroke(cr, rgb('#d8f4ff', 0.9), 0)
    # Kronos' shadow on the wall
    kronos_silhouette(cr, 1150, 480, 0.9, sickle=False)
    # Olympus columns hint
    king_zeus(cr, 905, 470, 0.9)
    cr.restore()

    # ---------- split: glowing white lightning seam
    for lw, col, a in [(34, '#7fdcff', 0.25), (18, '#bff0ff', 0.6), (8, '#ffffff', 1.0)]:
        poly(cr, SPLIT, close=False)
        cr.set_source_rgba(*rgb(col, a))
        cr.set_line_width(lw)
        cr.set_line_join(cairo.LINE_JOIN_MITER)
        cr.stroke()
    poly(cr, SPLIT, close=False)
    cr.set_source_rgb(*INK)
    cr.set_line_width(3)
    cr.stroke()

    # ---------- text
    text(cr, left_tag, 28, 92, 82, rgb('#ffffff'), lw=14)
    gold = cairo.LinearGradient(0, 40, 0, 260)
    gold.add_color_stop_rgb(0, *rgb('#fff27a')[:3])
    gold.add_color_stop_rgb(1, *rgb('#ffb21e')[:3])
    sz = fit_size(cr, [title_right, title_right2], 112, 540)
    text(cr, title_right, 1255, 118 - (112 - sz) * 0.45, sz, gold, lw=18 * sz / 112, anchor='r', tilt=-0.03)
    text(cr, title_right2, 1262, 236 - (112 - sz) * 1.3, sz, gold, lw=18 * sz / 112, anchor='r', tilt=-0.03)
    if right_tag:
        text(cr, right_tag, 1252, 700, 46, rgb('#ffffff'), lw=10, anchor='r')

    # ---------- outer frame
    cr.rectangle(0, 0, W, H)
    cr.set_source_rgb(*INK)
    cr.set_line_width(10)
    cr.stroke()


VARIANTS = {
    'zeus_1_king_of_gods': dict(title_right="KING OF", title_right2="GODS"),
    'zeus_2_thunder_god': dict(title_right="THUNDER", title_right2="GOD"),
    'zeus_3_the_storm': dict(title_right="THE", title_right2="STORM"),
}


# the payoff label in each dubbed language (YouTube Studio: one thumbnail per language)
LOCALE = {
    "en": ("KING OF", "GODS"),
    "es": ("REY DE LOS", "DIOSES"),
    "pt": ("REI DOS", "DEUSES"),
    "de": ("KÖNIG DER", "GÖTTER"),
    "fr": ("ROI DES", "DIEUX"),
    "tr": ("TANRILARIN", "KRALI"),
}


def render_lang(lang, out_dir="output/zeus/thumbnails"):
    from PIL import Image
    out = pathlib.Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, int(W * SCALE), int(H * SCALE))
    cr = cairo.Context(surf)
    cr.scale(SCALE, SCALE)
    a, b = LOCALE[lang]
    draw(cr, title_right=a, title_right2=b)
    p = out / f"thumb_{lang}_1920x1080.png"
    surf.write_to_png(str(p))
    jpg = out / f"thumb_{lang}.jpg"
    Image.open(p).convert("RGB").resize((1280, 720), Image.LANCZOS).save(jpg, quality=92)
    return jpg


def render(out_dir):
    from PIL import Image
    out = pathlib.Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    paths = []
    for name, kw in VARIANTS.items():
        surf = cairo.ImageSurface(cairo.FORMAT_RGB24, int(W * SCALE), int(H * SCALE))
        cr = cairo.Context(surf)
        cr.scale(SCALE, SCALE)
        draw(cr, **kw)
        p = out / f'{name}_1920x1080.png'
        surf.write_to_png(str(p))
        Image.open(p).convert('RGB').resize((1280, 720), Image.LANCZOS).save(
            out / f'{name}_1280x720.jpg', quality=92)
        paths.append(p)
    return paths


if __name__ == '__main__':
    # python -m episodes.zeus.thumbnail --lang en es ...   -> output/zeus/thumbnails/thumb_<lang>.jpg
    if len(sys.argv) > 1 and sys.argv[1] == '--lang':
        for lang in sys.argv[2:] or list(LOCALE):
            print(render_lang(lang))
    else:
        print(render(sys.argv[1] if len(sys.argv) > 1 else 'output/zeus'))
