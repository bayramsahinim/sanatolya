"""Our own cartoon drawings for the Punch tribute (no photos): baby macaque Punch, his orange plush
orangutan, the bigger monkeys, the phone post, the new home and the sunset ending props.
All draw functions are centred on (0, 0) for jeans_pocket.art.sticker()."""
import math

from cinecode.core import ellipse, fs, hexc, line, rrect, src
from episodes.jeans_pocket.art import INK2, WHITE, _font

FUR, FUR_DK, FUR_LT = hexc("#A88C74"), hexc("#7A6250"), hexc("#D8C4AE")
SKIN, SKIN_DK = hexc("#F2B3A0"), hexc("#D9897A")
OR, OR_DK, OR_LT, OR_FACE = hexc("#F08A2C"), hexc("#B9561A"), hexc("#FFB061"), hexc("#F6CFA0")
INK = INK2


def circle(c, x, y, r):
    c.new_sub_path()
    c.arc(x, y, r, 0, 2 * math.pi)


def _fluff(c, cx, cy, rx, ry, n=16, amp=0.09, seed=0):
    """Fluffy blob outline: an ellipse with soft tufts."""
    c.new_path()
    pts = []
    for i in range(n):
        a0 = 2 * math.pi * i / n + seed
        a1 = 2 * math.pi * (i + 1) / n + seed
        am = (a0 + a1) / 2
        k = 1 + amp
        pts.append(((cx + rx * math.cos(a0), cy + ry * math.sin(a0)),
                    (cx + rx * k * math.cos(am), cy + ry * k * math.sin(am)),
                    (cx + rx * math.cos(a1), cy + ry * math.sin(a1))))
    c.move_to(*pts[0][0])
    for p0, pm, p1 in pts:
        c.curve_to(pm[0], pm[1], pm[0], pm[1], p1[0], p1[1])
    c.close_path()


def _eye(c, x, y, r, mood, lx=0.0, ly=0.0):
    if mood in ("sleep", "content"):
        c.new_path()
        c.arc(x, y - r * 0.2, r * 0.9, math.pi * 0.15, math.pi * 0.85)
        src(c, INK)
        c.set_line_width(r * 0.32)
        c.stroke()
        return
    ellipse(c, x, y, r, r * 1.08)
    fs(c, INK, None, 0)
    circle(c, x - r * 0.3 + lx * r * 0.2, y - r * 0.38 + ly * r * 0.2, r * 0.34)
    fs(c, WHITE, None, 0)
    circle(c, x + r * 0.35, y + r * 0.35, r * 0.15)
    fs(c, WHITE, None, 0)
    if mood == "sad":
        c.move_to(x + r * 0.1, y + r * 1.0)
        c.curve_to(x - r * 0.4, y + r * 2.2, x + r * 0.7, y + r * 2.5, x + r * 0.45, y + r * 1.0)
        fs(c, hexc("#6CC8FF"), hexc("#2A7FC0"), r * 0.12)


def macaque_head(c, x, y, r, mood="calm", baby=True, tuft=True, look=(0, 0), face_col=None):
    """Japanese macaque head: fluffy fur ring, pink heart-ish face, big eyes for a baby."""
    lx, ly = look
    for s in (-1, 1):  # ears
        ellipse(c, x + s * r * 0.98, y - r * 0.02, r * 0.2, r * 0.26)
        fs(c, SKIN, INK, r * 0.05)
        ellipse(c, x + s * r * 0.98, y - r * 0.02, r * 0.1, r * 0.15)
        fs(c, SKIN_DK, None, 0)
    _fluff(c, x, y, r, r * 0.95, n=18, amp=0.1, seed=0.2)
    fs(c, FUR, INK, r * 0.055)
    if tuft:  # Punch's spiky baby hair
        c.move_to(x - r * 0.35, y - r * 0.8)
        for k, (dx, h) in enumerate(((-0.22, 0.42), (0.0, 0.55), (0.22, 0.4))):
            c.line_to(x + dx * r, y - r * (0.88 + h))
            c.line_to(x + (dx + 0.12) * r, y - r * 0.84)
        c.line_to(x + r * 0.38, y - r * 0.8)
        fs(c, FUR, INK, r * 0.05)
        _fluff(c, x, y - r * 0.7, r * 0.42, r * 0.18, n=8, amp=0.1)
        fs(c, FUR, None, 0)
    # face: two overlapping lobes (eyes) over a muzzle
    fc = face_col or SKIN
    fx, fy = x + lx * r * 0.06, y + r * 0.08 + ly * r * 0.04
    c.new_path()
    c.move_to(fx, fy - r * 0.38)
    c.curve_to(fx + r * 0.35, fy - r * 0.7, fx + r * 0.86, fy - r * 0.38, fx + r * 0.62, fy + r * 0.12)
    c.curve_to(fx + r * 0.52, fy + r * 0.62, fx + r * 0.24, fy + r * 0.72, fx, fy + r * 0.72)
    c.curve_to(fx - r * 0.24, fy + r * 0.72, fx - r * 0.52, fy + r * 0.62, fx - r * 0.62, fy + r * 0.12)
    c.curve_to(fx - r * 0.86, fy - r * 0.38, fx - r * 0.35, fy - r * 0.7, fx, fy - r * 0.38)
    c.close_path()
    fs(c, fc, INK, r * 0.045)
    er = r * (0.15 if baby else 0.09)
    for s in (-1, 1):
        _eye(c, fx + s * r * 0.3, fy - r * 0.1, er, mood, lx, ly)
        ellipse(c, fx + s * r * 0.48, fy + r * 0.22, r * 0.11, r * 0.06)  # rosy cheeks
        src(c, (1.0, 0.45, 0.5, 0.35))
        c.fill()
    for s in (-1, 1):  # nostrils
        ellipse(c, fx + s * r * 0.06, fy + r * 0.22, r * 0.025, r * 0.035)
        fs(c, SKIN_DK, None, 0)
    my = fy + r * 0.44
    c.new_path()
    if mood in ("happy", "content"):
        c.arc(fx, my - r * 0.08, r * 0.13, math.pi * 0.2, math.pi * 0.8)
    elif mood == "sad":
        c.arc(fx, my + r * 0.1, r * 0.11, math.pi * 1.2, math.pi * 1.8)
    elif mood == "o":
        ellipse(c, fx, my, r * 0.06, r * 0.08)
        fs(c, INK, None, 0)
        return
    elif mood == "grumpy":
        c.move_to(fx - r * 0.12, my + r * 0.02)
        c.line_to(fx + r * 0.12, my - r * 0.02)
    else:
        c.move_to(fx - r * 0.07, my)
        c.line_to(fx + r * 0.07, my)
    src(c, INK)
    c.set_line_width(r * 0.045)
    c.stroke()
    if mood == "grumpy":
        for s in (-1, 1):
            line(c, [(fx + s * r * 0.45, fy - r * 0.38), (fx + s * r * 0.15, fy - r * 0.26)], INK, r * 0.06)


def plush(c, x, y, s=1.0, rot=0.0, look=(0, 0)):
    """The orange plush orangutan (generic, our own drawing): shaggy orange, long floppy arms, button eyes."""
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    for sx in (-1, 1):  # legs
        ellipse(c, sx * 70, 175, 62, 44)
        fs(c, OR, INK, 6)
    _fluff(c, 0, 60, 150, 150, n=20, amp=0.08, seed=0.4)  # body
    fs(c, OR, INK, 7)
    ellipse(c, 0, 85, 82, 96)
    fs(c, OR_LT, None, 0)
    for sx in (-1, 1):  # long arms hanging down the sides
        c.new_path()
        c.move_to(sx * 120, -10)
        c.curve_to(sx * 215, 40, sx * 210, 150, sx * 170, 205)
        c.curve_to(sx * 150, 230, sx * 115, 220, sx * 125, 190)
        c.curve_to(sx * 150, 140, sx * 140, 70, sx * 100, 40)
        c.close_path()
        fs(c, OR, INK, 6)
    _fluff(c, 0, -120, 120, 108, n=18, amp=0.1, seed=0.1)  # head
    fs(c, OR, INK, 7)
    for k in range(5):  # shaggy hair on top
        a = -math.pi / 2 + (k - 2) * 0.32
        line(c, [(110 * math.cos(a), -120 + 100 * math.sin(a)), (138 * math.cos(a), -120 + 128 * math.sin(a))],
             OR_DK, 9)
    lx, ly = look
    ellipse(c, lx * 6, -100 + ly * 4, 84, 72)  # face plate
    fs(c, OR_FACE, INK, 5)
    for sx in (-1, 1):
        circle(c, sx * 34 + lx * 8, -122 + ly * 6, 13)
        fs(c, INK, None, 0)
        circle(c, sx * 34 - 4 + lx * 8, -126 + ly * 6, 4.5)
        fs(c, WHITE, None, 0)
    ellipse(c, lx * 6, -78, 46, 30)  # muzzle
    fs(c, hexc("#F9DDBA"), INK, 4)
    for sx in (-1, 1):
        circle(c, sx * 9 + lx * 6, -86, 4)
        fs(c, OR_DK, None, 0)
    c.new_path()
    c.arc(lx * 6, -76, 18, math.pi * 0.2, math.pi * 0.8)
    src(c, INK)
    c.set_line_width(5)
    c.stroke()
    c.restore()


def _macaque_body(c, x, y, r, col=None):
    col = col or FUR
    for sx in (-1, 1):  # feet
        ellipse(c, x + sx * r * 0.42, y + r * 0.95, r * 0.3, r * 0.18)
        fs(c, SKIN, INK, r * 0.05)
    _fluff(c, x, y + r * 0.35, r * 0.78, r * 0.72, n=14, amp=0.08, seed=0.3)
    fs(c, col, INK, r * 0.055)
    ellipse(c, x, y + r * 0.45, r * 0.42, r * 0.45)
    fs(c, FUR_LT, None, 0)


def _arm(c, pts, r):
    c.new_path()
    c.move_to(*pts[0])
    c.curve_to(*pts[1], *pts[2], *pts[3])
    src(c, INK)
    c.set_line_width(r * 0.34)
    c.set_line_cap(1)
    c.stroke_preserve()
    src(c, FUR)
    c.set_line_width(r * 0.24)
    c.stroke()
    circle(c, pts[3][0], pts[3][1], r * 0.12)
    fs(c, SKIN, INK, r * 0.04)


def draw_punch(c, mood="calm", look=(0, 0), wave=False):
    """Punch alone, sitting."""
    r = 120
    _macaque_body(c, 0, 90, r)
    _arm(c, [(-r * 0.6, 120), (-r * 0.9, 190), (-r * 0.5, 230), (-r * 0.25, 215)], r)
    if wave:
        _arm(c, [(r * 0.6, 120), (r * 1.0, 80), (r * 1.15, 10), (r * 1.1, -40)], r)
    else:
        _arm(c, [(r * 0.6, 120), (r * 0.9, 190), (r * 0.5, 230), (r * 0.25, 215)], r)
    macaque_head(c, 0, -40, r, mood, look=look)


def draw_punch_hug(c, mood="happy", plush_look=(0.3, 0.2)):
    """Punch hugging his orange plush (plush in front, his arms wrapped around it)."""
    r = 110
    _macaque_body(c, 70, 80, r)
    macaque_head(c, 92, -75, r, mood, look=(-0.4, 0.2))
    plush(c, -60, 110, 0.72, -0.08, plush_look)
    _arm(c, [(r * 0.3, 100), (-20, 110), (-110, 120), (-165, 150)], r)
    _arm(c, [(r * 0.45, 160), (0, 190), (-100, 200), (-150, 190)], r)


def draw_drag(c):
    """Punch walking, dragging the plush by its arm behind him."""
    r = 100
    plush(c, -200, 120, 0.6, -1.25)
    line(c, [(-150, 25), (-40, 40)], INK, 30)
    line(c, [(-150, 25), (-40, 40)], OR, 20)
    for sx, dy in ((-1, 0), (1, -12)):  # legs mid-step
        ellipse(c, 70 + sx * 45, 210 + dy, r * 0.32, r * 0.18, 0.2 * sx)
        fs(c, SKIN, INK, 5)
    _fluff(c, 70, 120, r * 0.8, r * 0.7, n=14, amp=0.08)
    fs(c, FUR, INK, 6)
    _arm(c, [(30, 90), (0, 70), (-30, 50), (-40, 40)], r)
    macaque_head(c, 95, -15, r, "calm", look=(0.6, 0))
    # little tail
    c.new_path()
    c.move_to(150, 170)
    c.curve_to(190, 160, 200, 130, 185, 120)
    src(c, INK)
    c.set_line_width(16)
    c.stroke_preserve()
    src(c, FUR)
    c.set_line_width(9)
    c.stroke()


def draw_big_monkey(c, mood="grumpy", flip=1):
    """An adult macaque from the troop: bigger, redder face, small eyes."""
    r = 130
    c.save()
    c.scale(flip, 1)
    _macaque_body(c, 0, 110, r * 1.15, FUR_DK)
    _arm(c, [(-r * 0.75, 150), (-r * 1.0, 220), (-r * 0.6, 260), (-r * 0.3, 250)], r)
    _arm(c, [(r * 0.75, 150), (r * 1.0, 220), (r * 0.6, 260), (r * 0.3, 250)], r)
    macaque_head(c, 0, -40, r, mood, baby=False, tuft=False, face_col=hexc("#E98579"))
    c.restore()


def draw_mom_away(c):
    """An adult macaque from behind, walking away (back view: no face)."""
    r = 140
    for sx in (-1, 1):
        ellipse(c, sx * 55, 250, 48, 26)
        fs(c, SKIN_DK, INK, 5)
    _fluff(c, 0, 120, r * 0.95, r * 0.95, n=18, amp=0.07)
    fs(c, FUR_DK, INK, 7)
    c.new_path()  # stubby tail
    c.move_to(0, 200)
    c.curve_to(20, 240, 10, 260, -6, 262)
    src(c, INK)
    c.set_line_width(22)
    c.stroke_preserve()
    src(c, FUR_DK)
    c.set_line_width(13)
    c.stroke()
    for sx in (-1, 1):
        ellipse(c, sx * 112, -55, 22, 28)
        fs(c, SKIN_DK, INK, 5)
    _fluff(c, 0, -60, 110, 100, n=16, amp=0.1)
    fs(c, FUR_DK, INK, 7)


def draw_friends(c):
    """Punch between two small friends, all smiling, the plush on his lap."""
    for x, fl in ((-230, 0.92), (230, 0.92)):
        c.save()
        c.translate(x, 40)
        c.scale(fl, fl)
        _macaque_body(c, 0, 90, 100)
        macaque_head(c, 0, -30, 100, "happy", tuft=False, look=(-0.5 if x > 0 else 0.5, 0))
        c.restore()
    c.save()
    c.translate(0, 20)
    _macaque_body(c, 0, 90, 115)
    plush(c, 0, 150, 0.42, 0.1)
    macaque_head(c, 0, -40, 115, "happy")
    c.restore()


def draw_phone_post(c, photo=None):
    """Phone with a post of Punch + plush and hearts."""
    rrect(c, -190, -340, 380, 680, 52)
    fs(c, hexc("#22262E"), INK, 8)
    rrect(c, -165, -300, 330, 600, 26)
    fs(c, hexc("#FFF4E6"), None, 0)
    c.save()
    rrect(c, -150, -260, 300, 330, 18)
    c.clip()
    src(c, hexc("#BFE3F7"))
    c.paint()
    if photo:  # a real photo on the screen (cover-fit into the 300x330 window)
        from PIL import Image
        import numpy as np
        import cairo
        im = Image.open(photo[0]).convert("RGB").crop(photo[1])
        k = max(300 / im.width, 330 / im.height) * 2
        im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS).convert("RGBA")
        arr = np.asarray(im)[..., [2, 1, 0, 3]].copy()
        surf = cairo.ImageSurface.create_for_data(memoryview(arr), cairo.FORMAT_ARGB32, im.width, im.height,
                                                  im.width * 4)
        c.translate(0, -95)
        c.scale(0.5, 0.5)
        c.set_source_surface(surf, -im.width / 2, -im.height / 2)
        c.paint()
    else:
        c.translate(0, -90)
        c.scale(0.62, 0.62)
        draw_punch_hug(c)
    c.restore()
    rrect(c, -150, -260, 300, 330, 18)
    fs(c, None, INK, 4)
    from episodes.creeper_pig.art import draw_heart
    for k in range(3):  # no made-up numbers: just hearts
        c.save()
        c.translate(-90 + k * 90, 165)
        c.scale(0.26, 0.26)
        draw_heart(c)
        c.restore()
    for k in range(2):
        rrect(c, -150, 230 + k * 32, 300 - k * 110, 18, 9)
        fs(c, hexc("#D9CFC4"), None, 0)


def draw_home(c, big=True):
    """Monkey mountain: rocks, a tree, a little pool; the big one is wider and taller."""
    w_ = 760 if big else 380
    h_ = 420 if big else 260
    rrect(c, -w_ / 2, -h_ / 2 + 40, w_, h_, 40)
    fs(c, hexc("#9BD27A"), INK, 7)
    c.new_path()
    c.move_to(-w_ / 2 + 20, h_ / 2 + 30)
    c.line_to(-w_ * 0.18, -h_ * 0.35)
    c.line_to(w_ * 0.05, h_ * 0.05)
    c.line_to(w_ * 0.22, -h_ * 0.2)
    c.line_to(w_ / 2 - 20, h_ / 2 + 30)
    c.close_path()
    fs(c, hexc("#B9A58F"), INK, 6)
    ellipse(c, w_ * 0.25, h_ / 2 - 10, w_ * 0.16, 28)
    fs(c, hexc("#7FCBF2"), INK, 5)
    if big:
        line(c, [(-w_ * 0.38, h_ / 2 + 20), (-w_ * 0.38, -h_ * 0.15)], hexc("#7A5233"), 22)
        _fluff(c, -w_ * 0.38, -h_ * 0.3, 90, 70, n=10, amp=0.15)
        fs(c, hexc("#4FA34A"), INK, 6)


def draw_coins_money(c):
    """Stack of gold coins with a little heart."""
    for k in range(6):
        ellipse(c, 0, 120 - k * 42, 150, 52)
        fs(c, hexc("#FFC83D"), INK, 7)
        ellipse(c, 0, 112 - k * 42, 110, 30)
        fs(c, hexc("#FFE08A"), None, 0)
    _font(c, 90)
    src(c, hexc("#B07A00"))
    c.move_to(-26, -84)
    c.show_text("$")


def draw_flower(c):
    for k in range(6):
        a = k * math.pi / 3
        ellipse(c, 48 * math.cos(a), -40 + 48 * math.sin(a), 38, 26, a)
        fs(c, hexc("#FFFFFF"), INK, 5)
    circle(c, 0, -40, 26)
    fs(c, hexc("#FFD23F"), INK, 5)
    line(c, [(0, -10), (0, 170)], hexc("#3E8A3A"), 12)
    ellipse(c, 34, 90, 36, 16, -0.5)
    fs(c, hexc("#4FA34A"), INK, 4)


def draw_star(c, r=110):
    c.new_path()
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.45
        (c.move_to if k == 0 else c.line_to)(rr * math.cos(a), rr * math.sin(a))
    c.close_path()
    fs(c, hexc("#FFE27A"), INK, 7)


def draw_sleep(c):
    """Punch curled up asleep against his plush (the gentle last picture)."""
    plush(c, 70, 30, 0.9, 0.05, look=(-0.4, 0.3))
    r = 105
    _fluff(c, -110, 150, r * 0.85, r * 0.62, n=14, amp=0.08)
    fs(c, FUR, INK, 6)
    macaque_head(c, -95, 30, r, "sleep", look=(0.3, 0.2))
    _arm(c, [(-60, 150), (0, 150), (40, 130), (70, 110)], r)


def draw_zoo_sign(c):
    rrect(c, -260, -110, 520, 200, 30)
    fs(c, hexc("#2F7D4F"), INK, 8)
    rrect(c, -236, -88, 472, 156, 20)
    fs(c, None, hexc("#FFFFFF", 0.7), 4)
    _font(c, 120)
    src(c, WHITE)
    e = c.text_extents("ZOO")
    c.move_to(-e.x_advance / 2, 30)
    c.show_text("ZOO")
    for sx in (-1, 1):
        line(c, [(sx * 190, 90), (sx * 190, 230)], hexc("#7A5233"), 26)
