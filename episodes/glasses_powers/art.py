"""Our own cartoon drawings for the glasses Short: the kid with glasses ("you"), the teacher, the movie monster and
the blurry potato, the waving classmate, and small props. Same sticker style as the Owen & Mzee drawings (thick dark
ink, flat colours, white die-cut border added by jeans_pocket.art.sticker). Everything is centred on (0, 0).

The kid's face carries the emotion of every beat (script.EMOTION): smile, proud, panic, smug, scared, relief, laugh,
cringe, sly, wink. Without glasses his eyes shrink to a tiny squint, which is the running joke."""
import math

import cairo

from cinecode.core import ellipse, fs, hexc, line, rrect, src
from episodes.jeans_pocket.art import INK2, WHITE, _font

INK = INK2
SKIN, SKIN_DK = hexc("#F6C79D"), hexc("#D99A6C")
HAIR, HAIR_LT = hexc("#3B2418"), hexc("#5C3A26")
HOOD, HOOD_DK, HOOD_LT = hexc("#2F9BD8"), hexc("#1C6E9E"), hexc("#6CC3F0")
FRAME = hexc("#1A1A22")
LENS = (0.78, 0.9, 1.0, 0.35)
BLUSH = hexc("#F48A8A", 0.55)
SWEAT = hexc("#7FD3FF")


def circle(c, x, y, r):
    c.new_sub_path()
    c.arc(x, y, r, 0, 2 * math.pi)


# ------------------------------------------------------------------ face parts
EYE_X, EYE_Y, LENS_R = 74, -40, 64


def _eyes(c, mood, glasses_on, look):
    lx, ly = look
    for sx in (-1, 1):
        x, y = sx * EYE_X, EYE_Y
        if not glasses_on:  # no glasses: he can't see a thing, but every mood keeps its own face
            src(c, INK)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            if mood in ("relief", "laugh", "proud"):  # eyes shut tight with joy: thick arcs + crow's feet
                c.new_path()
                c.arc(x, y + 16, 26, math.pi * 1.12, math.pi * 1.88)
                c.set_line_width(11)
                c.stroke()
                for k in (-1, 1):
                    c.move_to(x + sx * 34, y + k * 6)
                    c.line_to(x + sx * 48, y + k * 16)
                    c.set_line_width(5)
                    c.stroke()
            elif mood == "smug":  # heavy half-closed lids, one eye a bit lower: "I'm so smart"
                ellipse(c, x, y + 4, 26, 16)
                fs(c, WHITE, INK, 5)
                circle(c, x + 8, y + 10, 9)
                fs(c, INK, None, 0)
                c.move_to(x - 30, y - 2 + (8 if sx == -1 else 0))
                c.line_to(x + 30, y - 2 + (6 if sx == -1 else -4))
                src(c, INK)
                c.set_line_width(11)
                c.stroke()
            elif mood == "sly":  # narrow slits glancing to the side
                ellipse(c, x, y + 2, 28, 9)
                fs(c, WHITE, INK, 5)
                circle(c, x + 16, y + 2, 7)
                fs(c, INK, None, 0)
                c.move_to(x - 32, y - 10)
                c.line_to(x + 32, y - 6 - sx * 4)
                src(c, INK)
                c.set_line_width(10)
                c.stroke()
            else:  # blind squint
                c.move_to(x - 22, y - 6)
                c.line_to(x + 22, y)
                c.set_line_width(9)
                c.stroke()
                for k in (-1, 1):
                    c.move_to(x + sx * 30, y + k * 4)
                    c.line_to(x + sx * 44, y + k * 14)
                    c.set_line_width(5)
                    c.stroke()
            continue
        if mood in ("proud", "laugh", "relief"):  # closed happy arcs ^ ^
            c.new_path()
            c.arc(x, y + 14, 26, math.pi * 1.15, math.pi * 1.85)
            src(c, INK)
            c.set_line_width(10)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.stroke()
            continue
        if mood == "wink" and sx == 1:
            c.new_path()
            c.arc(x, y + 14, 24, math.pi * 1.15, math.pi * 1.85)
            src(c, INK)
            c.set_line_width(10)
            c.stroke()
            continue
        big = {"panic": 1.25, "scared": 1.18, "cringe": 1.1}.get(mood, 1.0)
        r = 38 * big  # the lenses magnify the eyes a little
        ellipse(c, x, y, r, r * 1.1)
        fs(c, WHITE, INK, 5)
        pr = r * {"panic": 0.3, "scared": 0.36, "cringe": 0.42}.get(mood, 0.55)
        px, py = x + lx * r * 0.4, y + ly * r * 0.4
        if mood in ("smug", "sly"):
            px += sx * 0 + r * 0.25 * (1 if mood == "sly" else 0)
        circle(c, px, py, pr)
        fs(c, INK, None, 0)
        circle(c, px - pr * 0.35, py - pr * 0.4, pr * 0.33)
        fs(c, WHITE, None, 0)
        if mood in ("smug", "sly"):  # heavy half-closed lids
            c.save()
            ellipse(c, x, y, r + 1, r * 1.1 + 1)
            c.clip()
            c.rectangle(x - r - 4, y - r * 1.2, 2 * r + 8, r * 1.1)
            fs(c, SKIN, None, 0)
            c.restore()
            c.move_to(x - r - 2, y - r * 0.1)
            c.line_to(x + r + 2, y - r * 0.1 + (6 if sx == 1 else -2))
            src(c, INK)
            c.set_line_width(8)
            c.stroke()


def _brows(c, mood, glasses_on):
    shapes = {  # (inner y, outer y) offsets: negative = up
        "smile": (-8, -6), "proud": (-14, -6), "panic": (-26, -6), "smug": (2, -10), "scared": (-22, 4),
        "relief": (-6, -10), "laugh": (-14, -8), "cringe": (-16, 6), "sly": (4, -6), "wink": (-4, -10),
    }
    yi, yo = shapes.get(mood, (-8, -6))
    by = EYE_Y - LENS_R - 18
    for sx in (-1, 1):
        a, b = sx * 30, sx * 112
        if mood == "smug" and sx == 1:  # one raised brow
            yi, yo = -22, -18
        c.move_to(a, by + yi)
        c.curve_to(a + sx * 25, by + min(yi, yo) - 10, b - sx * 25, by + min(yi, yo) - 10, b, by + yo)
        src(c, HAIR)
        c.set_line_width(14)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.stroke()


def _mouth(c, mood):
    c.save()
    c.translate(0, 74)
    c.scale(1.35, 1.35)
    c.translate(0, -70)
    _mouth0(c, mood)
    c.restore()


def _mouth0(c, mood):
    y = 70
    c.new_path()
    src(c, INK)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    if mood in ("smile", "wink"):
        c.arc(0, y - 18, 38, math.pi * 0.2, math.pi * 0.8)
        c.set_line_width(10)
        c.stroke()
    elif mood in ("proud", "laugh"):  # big open grin
        c.move_to(-52, y - 12)
        c.curve_to(-40, y + 52, 40, y + 52, 52, y - 12)
        c.close_path()
        fs(c, hexc("#7A1E2B"), INK, 8)
        c.save()
        c.move_to(-52, y - 12)
        c.curve_to(-40, y + 52, 40, y + 52, 52, y - 12)
        c.close_path()
        c.clip()
        c.rectangle(-60, y - 16, 120, 16)  # teeth
        fs(c, WHITE, None, 0)
        ellipse(c, 0, y + 34, 26, 16)  # tongue
        fs(c, hexc("#F27C8C"), None, 0)
        c.restore()
    elif mood == "panic":
        ellipse(c, 0, y + 6, 26, 36)
        fs(c, hexc("#7A1E2B"), INK, 8)
    elif mood == "scared":  # wobbly line
        c.move_to(-40, y)
        for k in range(1, 9):
            c.line_to(-40 + k * 10, y + (8 if k % 2 else -8))
        c.set_line_width(8)
        c.stroke()
    elif mood == "cringe":  # clenched teeth grimace
        rrect(c, -50, y - 18, 100, 40, 14)
        fs(c, WHITE, INK, 7)
        for k in (-25, 0, 25):
            c.move_to(k, y - 18)
            c.line_to(k, y + 22)
        c.move_to(-50, y + 2)
        c.line_to(50, y + 2)
        c.set_line_width(4)
        src(c, INK)
        c.stroke()
    elif mood in ("smug", "sly"):  # big lopsided smirk
        c.move_to(-40, y)
        c.curve_to(-10, y + 18, 26, y + 12, 46, y - 20)
        c.set_line_width(11)
        c.stroke()
        c.move_to(40, y - 26)
        c.line_to(50, y - 14)
        c.set_line_width(7)
        c.stroke()
    elif mood == "relief":
        ellipse(c, 0, y + 4, 22, 16)
        fs(c, hexc("#7A1E2B"), INK, 7)
    else:
        c.arc(0, y - 18, 34, math.pi * 0.25, math.pi * 0.75)
        c.set_line_width(10)
        c.stroke()


def draw_glasses(c, x=0.0, y=0.0, s=1.0, rot=0.0, glint=True, glow=False):
    """Round black glasses (also used on their own, held in his hand). glow: superpower beams around the lenses."""
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    if glow:
        for sx in (-1, 1):
            g = cairo.RadialGradient(sx * EYE_X, 0, LENS_R, sx * EYE_X, 0, LENS_R * 2.1)
            g.add_color_stop_rgba(0, 1.0, 0.92, 0.3, 0.9)
            g.add_color_stop_rgba(1, 1.0, 0.85, 0.2, 0.0)
            c.save()
            c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
            circle(c, sx * EYE_X, 0, LENS_R * 2.1)
            circle(c, sx * EYE_X, 0, LENS_R)  # the eye inside the lens stays clear
            c.set_source(g)
            c.fill()
            c.restore()
            for k in range(10):
                a = k / 10 * 2 * math.pi + 0.2
                c.move_to(sx * EYE_X + LENS_R * 1.15 * math.cos(a), LENS_R * 1.15 * math.sin(a))
                c.line_to(sx * EYE_X + LENS_R * 1.75 * math.cos(a), LENS_R * 1.75 * math.sin(a))
                src(c, hexc("#FFD23F"))
                c.set_line_width(9)
                c.set_line_cap(cairo.LINE_CAP_ROUND)
                c.stroke()
    for sx in (-1, 1):
        circle(c, sx * EYE_X, 0, LENS_R)
        src(c, LENS)
        c.fill()
    for sx in (-1, 1):
        circle(c, sx * EYE_X, 0, LENS_R)
        src(c, FRAME)
        c.set_line_width(13)
        c.stroke()
        if glint:
            c.new_path()
            c.arc(sx * EYE_X, 0, LENS_R - 18, math.pi * 1.1, math.pi * 1.4)
            src(c, (1, 1, 1, 0.9))
            c.set_line_width(8)
            c.stroke()
    c.move_to(-EYE_X + LENS_R - 4, -6)
    c.curve_to(-14, -26, 14, -26, EYE_X - LENS_R + 4, -6)
    src(c, FRAME)
    c.set_line_width(11)
    c.stroke()
    c.restore()


def _sweat(c, x, y, s=1.0):
    c.move_to(x, y - 26 * s)
    c.curve_to(x + 18 * s, y, x + 16 * s, y + 18 * s, x, y + 18 * s)
    c.curve_to(x - 16 * s, y + 18 * s, x - 18 * s, y, x, y - 26 * s)
    fs(c, SWEAT, INK, 4)


def _tear(c, x, y):
    c.move_to(x, y)
    c.curve_to(x + 22, y + 30, x + 6, y + 48, x - 6, y + 40)
    c.curve_to(x - 14, y + 30, x - 8, y + 14, x, y)
    fs(c, SWEAT, INK, 4)


def draw_head(c, mood="smile", glasses_on=True, look=(0.0, 0.0), glow=False):
    """Head (centre 0, 0; radius ~170) with hair, ears, glasses and the mood's face."""
    for sx in (-1, 1):  # ears
        ellipse(c, sx * 168, 10, 30, 42)
        fs(c, SKIN, INK, 9)
    ellipse(c, 0, 0, 172, 165)
    fs(c, SKIN, INK, 10)
    # hair: a thick swoosh on top with a fringe
    c.move_to(-170, -10)
    c.curve_to(-190, -150, -60, -215, 30, -200)
    c.curve_to(140, -195, 200, -110, 168, -10)
    c.curve_to(150, -90, 120, -130, 80, -135)
    c.curve_to(80, -150, 64, -160, 44, -160)
    c.curve_to(14, -135, -40, -132, -72, -138)
    c.curve_to(-66, -150, -70, -158, -84, -162)
    c.curve_to(-125, -135, -155, -90, -170, -10)
    c.close_path()
    fs(c, HAIR, INK, 10)
    c.move_to(-60, -170)
    c.curve_to(-20, -190, 40, -190, 80, -170)
    src(c, HAIR_LT)
    c.set_line_width(10)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.stroke()
    for sx in (-1, 1):  # cheeks
        ellipse(c, sx * 112, 52, 28, 16)
        src(c, BLUSH if mood not in ("scared", "panic") else hexc("#B9C7F0", 0.5))
        c.fill()
    _eyes(c, mood, glasses_on, look)
    _brows(c, mood, glasses_on)
    if glasses_on:
        draw_glasses(c, 0, EYE_Y, glow=glow)
        for sx in (-1, 1):  # temples to the ears
            c.move_to(sx * (EYE_X + LENS_R), EYE_Y - 4)
            c.line_to(sx * 160, EYE_Y + 6)
            src(c, FRAME)
            c.set_line_width(11)
            c.stroke()
    else:  # the dents the glasses leave on the nose
        for sx in (-1, 1):
            ellipse(c, sx * 18, EYE_Y + 22, 7, 4)
            src(c, SKIN_DK)
            c.fill()
    _mouth(c, mood)
    if mood in ("panic", "scared", "cringe"):
        _sweat(c, 150, -110, 1.3)
        if mood == "panic":
            _sweat(c, -160, -60, 1.0)
    if mood == "laugh":
        for sx in (-1, 1):
            _tear(c, sx * 120, -8)
    if mood == "relief":  # "phew": a little breath cloud
        for k, (px, py, r) in enumerate(((95, 120, 16), (128, 140, 22), (170, 150, 28))):
            circle(c, px, py, r)
            fs(c, WHITE, INK, 5)


# ------------------------------------------------------------------ the kid ("you")
def _arm(c, pts, lw=58):
    line(c, pts, INK, lw + 18)
    line(c, pts, HOOD, lw)


def _hand(c, x, y, r=34):
    circle(c, x, y, r)
    fs(c, SKIN, INK, 8)


def draw_kid(c, mood="smile", pose="idle", glasses_on=True, look=(0.0, 0.0), shake=0.0, cloth=0.0, glow=False):
    """The kid with glasses, bust + hoodie. pose: idle, point (finger up, 'number one'), wipe (cleaning the glasses at
    his chest), hold (holding the glasses out to the side), cover (hands up, scared), cool (arms crossed)."""
    c.save()
    c.translate(shake * 10 * math.sin(shake * 97), 0)
    # hoodie body
    c.move_to(-210, 430)
    c.curve_to(-215, 300, -175, 200, -100, 180)
    c.line_to(100, 180)
    c.curve_to(175, 200, 215, 300, 210, 430)
    c.close_path()
    fs(c, HOOD, INK, 10)
    c.move_to(-70, 185)  # hood strings + collar
    c.curve_to(-40, 230, 40, 230, 70, 185)
    src(c, HOOD_DK)
    c.set_line_width(12)
    c.stroke()
    for sx in (-1, 1):
        line(c, [(sx * 34, 222), (sx * 40, 300)], WHITE, 8)
        circle(c, sx * 40, 306, 9)
        fs(c, WHITE, INK, 3)
    # arms behind / beside the body
    if pose == "idle":
        _arm(c, [(-170, 240), (-205, 400)])
        _arm(c, [(170, 240), (205, 400)])
    elif pose == "point":
        _arm(c, [(-170, 240), (-205, 400)])
        _arm(c, [(170, 240), (250, 120), (250, -30)])
        _hand(c, 250, -40)
        rrect(c, 238, -130, 26, 90, 13)  # index finger up
        fs(c, SKIN, INK, 7)
    elif pose == "cool":
        _arm(c, [(-170, 250), (60, 330)])
        _arm(c, [(170, 250), (-60, 340)])
    rrect(c, -50, 110, 100, 90, 20)  # neck
    fs(c, SKIN, INK, 9)
    c.translate(0, -20)
    draw_head(c, mood, glasses_on and pose not in ("wipe", "hold"), look, glow)
    c.translate(0, 20)
    if pose == "wipe":  # both hands at the chest, rubbing the glasses with a cloth
        rub = 18 * math.sin(cloth)
        _arm(c, [(-170, 250), (-60 + rub, 300)])
        _arm(c, [(170, 250), (118 - rub * 0.3, 296)])
        draw_glasses(c, 0, 290, 0.8, 0.05 * math.sin(cloth))
        c.save()
        c.translate(-75 + rub, 300)
        c.scale(0.8, 0.8)
        c.move_to(-50, -30)
        c.curve_to(-10, -60, 30, -40, 50, -20)
        c.curve_to(60, 20, 20, 50, -30, 40)
        c.curve_to(-60, 20, -70, -10, -50, -30)
        fs(c, hexc("#FFE58A"), INK, 6)  # yellow cleaning cloth
        c.restore()
        _hand(c, 118 - rub * 0.3, 296)
    elif pose == "hold":  # glasses off, held out to the side
        _arm(c, [(-170, 240), (-205, 400)])
        _arm(c, [(170, 240), (300, 150), (330, 40)])
        draw_glasses(c, 330, -20, 0.62, -0.25)
        _hand(c, 330, 40)
    elif pose == "cover":  # hands up at the cheeks, shaking
        _arm(c, [(-170, 250), (-200, 110), (-170, 30)])
        _arm(c, [(170, 250), (200, 110), (170, 30)])
        _hand(c, -170, 20, 40)
        _hand(c, 170, 20, 40)
    c.restore()


# ------------------------------------------------------------------ the teacher
def draw_teacher(c, mood="ask"):
    """Teacher pointing at you, eyebrows up, a hair bun (no glasses, so it is clear who 'you' are)."""
    c.move_to(-220, 430)
    c.curve_to(-220, 290, -170, 200, -90, 185)
    c.line_to(90, 185)
    c.curve_to(170, 200, 220, 290, 220, 430)
    c.close_path()
    fs(c, hexc("#C0392B"), INK, 10)
    c.move_to(-60, 190)
    c.line_to(0, 260)
    c.line_to(60, 190)
    fs(c, WHITE, INK, 6)
    _arm_t = [(-160, 250), (-300, 150), (-360, 60)]
    line(c, _arm_t, INK, 76)
    line(c, _arm_t, hexc("#C0392B"), 58)
    _hand(c, -360, 50)
    rrect(c, -440, 34, 90, 26, 13)  # pointing finger
    fs(c, SKIN_DK, INK, 7)
    line(c, [(170, 250), (205, 400)], INK, 76)
    line(c, [(170, 250), (205, 400)], hexc("#C0392B"), 58)
    c.translate(0, -60)
    circle(c, 0, -205, 70)  # bun
    fs(c, hexc("#8B5A2B"), INK, 9)
    for sx in (-1, 1):
        ellipse(c, sx * 158, 10, 26, 38)
        fs(c, hexc("#E7B48A"), INK, 9)
    ellipse(c, 0, 0, 160, 165)
    fs(c, hexc("#E7B48A"), INK, 10)
    c.move_to(-160, -10)
    c.curve_to(-170, -150, -60, -180, 0, -175)
    c.curve_to(60, -180, 170, -150, 160, -10)
    c.curve_to(120, -90, 40, -110, 0, -100)
    c.curve_to(-40, -110, -120, -90, -160, -10)
    c.close_path()
    fs(c, hexc("#8B5A2B"), INK, 10)
    for sx in (-1, 1):
        ellipse(c, sx * 62, -20, 22, 26)
        fs(c, WHITE, INK, 5)
        circle(c, sx * 62 - 8, -16, 11)
        fs(c, INK, None, 0)
        c.move_to(sx * 30, -66)
        c.line_to(sx * 96, -80 if mood == "ask" else -56)
        src(c, hexc("#5A3A1A"))
        c.set_line_width(12)
        c.stroke()
    ellipse(c, 0, 72, 30, 18)
    fs(c, hexc("#7A1E2B"), INK, 7)


# ------------------------------------------------------------------ movie monster -> blurry potato
def draw_monster(c):
    """A hairy purple movie monster with glowing eyes and too many teeth (cute-scary, not gory)."""
    c.move_to(-230, 260)
    for k in range(24):  # shaggy outline
        a = math.pi + k / 23 * math.pi
        r = 240 + (28 if k % 2 else -6)
        c.line_to(r * math.cos(a), -30 + r * math.sin(a) * 1.05)
    c.line_to(230, 260)
    c.close_path()
    fs(c, hexc("#5B2A86"), INK, 10)
    for sx in (-1, 1):
        ellipse(c, sx * 85, -70, 52, 40, sx * 0.3)
        fs(c, hexc("#FFE14D"), INK, 8)
        ellipse(c, sx * 85, -66, 12, 30)
        fs(c, hexc("#C0161E"), None, 0)
        c.move_to(sx * 20, -150)
        c.line_to(sx * 150, -110)
        src(c, INK)
        c.set_line_width(16)
        c.stroke()
    c.move_to(-160, 40)  # mouth
    c.curve_to(-120, 190, 120, 190, 160, 40)
    c.close_path()
    fs(c, hexc("#2A0A12"), INK, 8)
    for k in range(7):  # teeth
        x = -130 + k * 43
        c.move_to(x, 44 + (abs(k - 3) * 6))
        c.line_to(x + 21, 100)
        c.line_to(x + 42, 44 + (abs(k - 3) * 6))
        c.close_path()
        fs(c, WHITE, INK, 4)
    for sx in (-1, 1):  # claws
        for k in range(3):
            c.move_to(sx * (200 + k * 22), 230)
            c.line_to(sx * (215 + k * 22), 290)
            c.line_to(sx * (228 + k * 22), 232)
            fs(c, hexc("#EDE6D6"), INK, 4)


def draw_potato(c):
    """The same monster, seen without glasses: a cute, blurry potato."""
    c.move_to(-230, 0)
    c.curve_to(-240, -200, 120, -250, 220, -90)
    c.curve_to(280, 40, 200, 240, -20, 230)
    c.curve_to(-200, 220, -225, 120, -230, 0)
    c.close_path()
    fs(c, hexc("#C99A5B"), INK, 10)
    for x, y, r in ((-120, -90, 14), (60, -140, 10), (150, 60, 16), (-60, 140, 12), (-170, 60, 9)):
        circle(c, x, y, r)
        src(c, hexc("#8C6534"))
        c.fill()
    for sx in (-1, 1):
        circle(c, sx * 60, -20, 20)
        fs(c, INK, None, 0)
        circle(c, sx * 60 - 6, -27, 7)
        fs(c, WHITE, None, 0)
        ellipse(c, sx * 100, 30, 24, 13)
        src(c, BLUSH)
        c.fill()
    c.new_path()
    c.arc(0, 20, 30, math.pi * 0.2, math.pi * 0.8)
    src(c, INK)
    c.set_line_width(9)
    c.stroke()


def draw_tv(c, w=760, h=520):
    """An old TV frame (the movie plays inside it)."""
    rrect(c, -w / 2, -h / 2, w, h, 40)
    fs(c, hexc("#3A3A46"), INK, 10)
    rrect(c, -w / 2 + 36, -h / 2 + 36, w - 72, h - 72, 26)
    src(c, hexc("#101018"))
    c.fill()
    for sx in (-1, 1):
        line(c, [(sx * 40, -h / 2), (sx * 150, -h / 2 - 120)], INK, 12)
        circle(c, sx * 150, -h / 2 - 120, 16)
        fs(c, hexc("#3A3A46"), INK, 6)


def draw_popcorn(c):
    c.move_to(-110, -60)
    c.line_to(110, -60)
    c.line_to(80, 170)
    c.line_to(-80, 170)
    c.close_path()
    fs(c, WHITE, INK, 9)
    c.save()
    c.move_to(-110, -60)
    c.line_to(110, -60)
    c.line_to(80, 170)
    c.line_to(-80, 170)
    c.close_path()
    c.clip()
    for k in range(-2, 3):
        c.rectangle(k * 48 - 12, -70, 24, 260)
    src(c, hexc("#E8262B"))
    c.fill()
    c.restore()
    for x, y in ((-80, -70), (-30, -100), (25, -85), (75, -70), (0, -60), (-50, -55), (50, -110)):
        circle(c, x, y, 34)
        fs(c, hexc("#FFF4C8"), INK, 6)


# ------------------------------------------------------------------ the waving classmate
def draw_waver(c, arm=0.0):
    """An over-excited classmate waving at you (green hoodie, big grin)."""
    col, dk = hexc("#3FAE5A"), hexc("#2A7A3E")
    c.move_to(-200, 430)
    c.curve_to(-205, 300, -165, 200, -90, 185)
    c.line_to(90, 185)
    c.curve_to(165, 200, 205, 300, 200, 430)
    c.close_path()
    fs(c, col, INK, 10)
    line(c, [(-160, 250), (-195, 400)], INK, 76)
    line(c, [(-160, 250), (-195, 400)], col, 58)
    a = -1.2 + 0.45 * math.sin(arm)
    hx, hy = 160 + 190 * math.cos(a), 240 + 190 * math.sin(a) - 60
    line(c, [(160, 250), (230, 140), (hx, hy)], INK, 76)
    line(c, [(160, 250), (230, 140), (hx, hy)], col, 58)
    circle(c, hx, hy - 20, 46)  # open hand
    fs(c, hexc("#C98B5E"), INK, 8)
    for k in range(4):
        rrect(c, hx - 42 + k * 24, hy - 100, 18, 50, 9)
        fs(c, hexc("#C98B5E"), INK, 5)
    c.translate(0, -60)
    for sx in (-1, 1):
        ellipse(c, sx * 160, 10, 26, 38)
        fs(c, hexc("#C98B5E"), INK, 9)
    ellipse(c, 0, 0, 162, 160)
    fs(c, hexc("#C98B5E"), INK, 10)
    c.move_to(-162, -20)  # curly hair
    for k in range(9):
        a0 = math.pi + k / 8 * math.pi
        c.arc(150 * math.cos(a0), -40 + 130 * math.sin(a0), 44, a0 - 1.2, a0 + 1.2)
    c.close_path()
    fs(c, hexc("#1E1410"), INK, 9)
    for sx in (-1, 1):
        ellipse(c, sx * 58, -10, 24, 28)
        fs(c, WHITE, INK, 5)
        circle(c, sx * 58 + 4, -6, 13)
        fs(c, INK, None, 0)
        c.move_to(sx * 30, -60)
        c.line_to(sx * 90, -70)
        src(c, INK)
        c.set_line_width(11)
        c.stroke()
    c.move_to(-70, 50)  # huge grin
    c.curve_to(-60, 130, 60, 130, 70, 50)
    c.close_path()
    fs(c, hexc("#7A1E2B"), INK, 8)
    c.rectangle(-62, 50, 124, 18)
    fs(c, WHITE, None, 0)


# ------------------------------------------------------------------ props
def draw_bubble(c, txt="?", w=360, h=240, tail=-1):
    rrect(c, -w / 2, -h / 2, w, h, 60)
    c.move_to(tail * 40, h / 2 - 4)
    c.line_to(tail * 110, h / 2 + 70)
    c.line_to(tail * 100, h / 2 - 4)
    fs(c, WHITE, INK, 9)
    rrect(c, -w / 2 + 6, -h / 2 + 6, w - 12, h - 12, 54)
    src(c, WHITE)
    c.fill()
    _font(c, 150 if len(txt) <= 3 else 96)
    e = c.text_extents(txt)
    c.move_to(-e.x_advance / 2, e.height / 2 - 6)
    src(c, INK)
    c.show_text(txt)


def draw_stopwatch(c, n=3):
    circle(c, 0, 0, 170)
    fs(c, hexc("#FFD23F"), INK, 12)
    circle(c, 0, 0, 132)
    fs(c, WHITE, INK, 7)
    rrect(c, -36, -230, 72, 50, 14)
    fs(c, hexc("#E8262B"), INK, 8)
    _font(c, 180)
    e = c.text_extents(str(n))
    c.move_to(-e.x_advance / 2 - e.x_bearing * 0, e.height / 2)
    src(c, INK)
    c.show_text(str(n))


def draw_badge(c, n=1):
    """Big gold '#1 / #2 / #3' badge."""
    for k in range(16):
        a = k / 16 * 2 * math.pi
        r = 150 if k % 2 == 0 else 128
        (c.move_to if k == 0 else c.line_to)(r * math.cos(a), r * math.sin(a))
    c.close_path()
    fs(c, hexc("#FFD23F"), INK, 10)
    circle(c, 0, 0, 104)
    fs(c, hexc("#E8262B"), INK, 7)
    _font(c, 130)
    txt = f"#{n}"
    e = c.text_extents(txt)
    c.move_to(-e.x_advance / 2, e.height / 2)
    src(c, WHITE)
    c.show_text(txt)


def draw_stamp(c, txt="NOT GUILTY"):
    _font(c, 110)
    e = c.text_extents(txt)
    w = e.x_advance + 80
    c.rotate(-0.12)
    rrect(c, -w / 2, -90, w, 180, 24)
    src(c, hexc("#E8262B"))
    c.set_line_width(16)
    c.stroke()
    rrect(c, -w / 2 + 18, -72, w - 36, 144, 14)
    c.set_line_width(5)
    c.stroke()
    c.move_to(-e.x_advance / 2, e.height / 2 - 4)
    c.show_text(txt)


def draw_bolt(c):
    c.move_to(30, -150)
    c.line_to(-80, 20)
    c.line_to(-5, 20)
    c.line_to(-40, 150)
    c.line_to(90, -30)
    c.line_to(10, -30)
    c.close_path()
    fs(c, hexc("#FFD23F"), INK, 9)
