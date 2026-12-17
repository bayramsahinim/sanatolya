"""Our own cartoon drawings for the glasses Short: the kid with glasses ("you"), the teacher, the movie monster and
the blurry potato, the waving classmate, and small props. Same sticker style as the Owen & Mzee drawings (thick dark
ink, flat colours, white die-cut border added by jeans_pocket.art.sticker). Everything is centred on (0, 0).

Favorite-child Short: the same kid is "you" (the favorite, sometimes with a crown); new: the sibling Josh (ginger,
orange hoodie, no glasses), mom (sweet / furious), the vase, the spoon, mom's phone, the family album.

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


def draw_kid(c, mood="smile", pose="idle", glasses_on=True, look=(0.0, 0.0), shake=0.0, cloth=0.0, glow=False,
             crown=False):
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
    if crown:
        c.save()
        c.translate(10, -215)
        c.rotate(0.12)
        draw_crown(c, 0.62)
        c.restore()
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


# ================================================================== favorite child: new drawings
GOLD, GOLD_DK = hexc("#FFD23F"), hexc("#E0A10E")
PINK = hexc("#FF4F7B")
SIB_HAIR, SIB_HAIR_LT = hexc("#D9622B"), hexc("#F08A4B")
SIB_HOOD, SIB_HOOD_DK = hexc("#F39C34"), hexc("#C46F12")
MOM_HAIR, MOM_TOP, MOM_SKIN = hexc("#6B3A22"), hexc("#8E5BD6"), hexc("#F2BE95")


def draw_crown(c, s=1.0):
    c.save()
    c.scale(s, s)
    c.move_to(-150, 70)
    c.line_to(-170, -60)
    c.line_to(-85, 0)
    c.line_to(0, -95)
    c.line_to(85, 0)
    c.line_to(170, -60)
    c.line_to(150, 70)
    c.close_path()
    fs(c, GOLD, INK, 12)
    rrect(c, -150, 40, 300, 46, 14)
    fs(c, GOLD_DK, INK, 9)
    for x, col in ((-80, "#E8262B"), (0, "#2F9BD8"), (80, "#E8262B")):
        circle(c, x, 63, 14)
        fs(c, hexc(col), INK, 5)
    for x, y in ((-170, -60), (0, -95), (170, -60)):
        circle(c, x, y, 18)
        fs(c, GOLD, INK, 7)
    c.restore()


def draw_heart(c, r=150, col="#FF4F7B"):
    c.move_to(0, r * 0.95)
    c.curve_to(-r * 1.5, -r * 0.1, -r * 0.75, -r * 1.25, 0, -r * 0.45)
    c.curve_to(r * 0.75, -r * 1.25, r * 1.5, -r * 0.1, 0, r * 0.95)
    c.close_path()
    fs(c, hexc(col), INK, max(5, r * 0.06))
    c.save()
    c.translate(-r * 0.45, -r * 0.4)
    c.rotate(-0.6)
    c.scale(1, 0.55)
    c.arc(0, 0, r * 0.22, 0, 2 * math.pi)
    c.restore()
    src(c, hexc("#FFFFFF", 0.8))
    c.fill()


def draw_steam(c):
    for k, (x, y, r) in enumerate(((0, 0, 60), (-55, -50, 46), (40, -80, 52), (-10, -140, 40))):
        circle(c, x, y, r)
    fs(c, WHITE, INK, 8)


# ------------------------------------------------------------------ the sibling, Josh
def _sib_eyes(c, mood, look):
    lx, ly = look
    for sx in (-1, 1):
        x, y = sx * 70, -36
        if mood == "blink":  # eyes shut (the photo)
            c.new_path()
            c.arc(x, y + 6, 26, math.pi * 0.15, math.pi * 0.85)
            src(c, INK)
            c.set_line_width(9)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.stroke()
            continue
        rx, ry = (34, 40) if mood in ("shock", "guilty") else (30, 32)
        ellipse(c, x, y, rx, ry)
        fs(c, WHITE, INK, 7)
        pr = 9 if mood == "shock" else 14
        circle(c, x + lx * 12, y + ly * 12 + (4 if mood != "shock" else 0), pr)
        fs(c, INK, None, 0)
        if mood in ("annoyed", "deadpan", "sad"):  # heavy half lids
            c.save()
            ellipse(c, x, y, rx, ry)
            c.clip()
            c.rectangle(x - rx - 2, y - ry - 2, 2 * rx + 4, ry * (1.0 if mood == "deadpan" else 0.85) + 2)
            src(c, hexc("#F6C79D"))
            c.fill()
            c.restore()
            c.move_to(x - rx, y - (0 if mood == "deadpan" else ry * 0.15))
            c.line_to(x + rx, y - (0 if mood == "deadpan" else ry * 0.15) + (sx * 6 if mood == "annoyed" else 0))
            src(c, INK)
            c.set_line_width(8)
            c.stroke()


def _sib_brows(c, mood):
    sh = {"annoyed": (10, -16), "shock": (-36, -26), "guilty": (-30, 0), "deadpan": (0, 0), "sad": (-20, 6),
          "blink": (-6, -8), "smile": (-8, -6)}
    yi, yo = sh.get(mood, (-8, -6))
    by = -100
    for sx in (-1, 1):
        c.move_to(sx * 28, by + yi)
        c.line_to(sx * 106, by + yo)
        src(c, SIB_HAIR)
        c.set_line_width(15)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.stroke()


def _sib_mouth(c, mood):
    y = 82
    src(c, INK)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.new_path()
    if mood == "shock":
        ellipse(c, 0, y + 8, 30, 40)
        fs(c, hexc("#7A1E2B"), INK, 8)
    elif mood in ("annoyed", "deadpan"):
        c.move_to(-40, y)
        c.line_to(40, y + (6 if mood == "annoyed" else 0))
        c.set_line_width(10)
        c.stroke()
    elif mood in ("guilty", "sad"):
        c.move_to(-44, y + 10)
        c.curve_to(-20, y - 14, 20, y - 14, 44, y + 10)
        c.set_line_width(10)
        c.stroke()
    else:  # smile / blink (photo smile)
        c.arc(0, y - 26, 44, math.pi * 0.2, math.pi * 0.8)
        c.set_line_width(10)
        c.stroke()


def draw_sib_head(c, mood="annoyed", look=(0.0, 0.0)):
    for sx in (-1, 1):
        ellipse(c, sx * 166, 14, 30, 42)
        fs(c, SKIN, INK, 9)
    ellipse(c, 0, 0, 170, 166)
    fs(c, SKIN, INK, 10)
    # spiky ginger hair
    c.move_to(-172, -6)
    pts = [(-196, -110), (-150, -128), (-150, -196), (-80, -170), (-50, -236), (10, -186), (70, -232), (100, -166),
           (170, -190), (158, -120), (200, -96), (172, -6), (140, -96), (60, -122), (-30, -116), (-120, -100)]
    for p in pts:
        c.line_to(*p)
    c.close_path()
    fs(c, SIB_HAIR, INK, 10)
    for sx in (-1, 1):  # freckles
        for dx, dy in ((0, 0), (18, 10), (-14, 12)):
            circle(c, sx * 100 + dx, 34 + dy, 5)
            src(c, hexc("#C9773E"))
            c.fill()
    if mood not in ("shock", "guilty"):
        for sx in (-1, 1):
            ellipse(c, sx * 112, 60, 26, 14)
            src(c, BLUSH)
            c.fill()
    if mood == "twitch":  # deadpan, the right eye twitching half shut, its brow pulled down
        _sib_eyes(c, "deadpan", look)
        c.save()
        ellipse(c, 70, -36, 30, 32)
        c.clip()
        c.rectangle(36, -72, 70, 44)
        src(c, hexc("#F6C79D"))
        c.fill()
        c.restore()
        c.move_to(40, -28)
        c.line_to(100, -26)
        src(c, INK)
        c.set_line_width(8)
        c.stroke()
        for dx, dy, ex, ey in ((118, -62, 146, -76), (124, -34, 156, -34), (118, -6, 146, 8)):  # twitch marks
            line(c, [(dx, dy), (ex, ey)], INK, 7)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for (x0, y0), (x1, y1) in (((-28, -100), (-106, -100)), ((28, -86), (106, -80))):
            c.move_to(x0, y0)
            c.line_to(x1, y1)
            src(c, SIB_HAIR)
            c.set_line_width(15)
            c.stroke()
        c.move_to(-40, 82)
        c.line_to(40, 76)
        src(c, INK)
        c.set_line_width(10)
        c.stroke()
        return
    _sib_eyes(c, mood, look)
    _sib_brows(c, mood)
    _sib_mouth(c, mood)
    if mood in ("guilty", "shock"):
        _sweat(c, 150, -110, 1.3)


def draw_sib(c, mood="annoyed", pose="idle", look=(0.0, 0.0), shake=0.0):
    """Josh: bust, orange hoodie. pose: idle, spoon (holding up the broken spoon), hips (hands on hips)."""
    c.save()
    c.translate(shake * 10 * math.sin(shake * 97), 0)
    c.move_to(-210, 430)
    c.curve_to(-215, 300, -175, 200, -100, 180)
    c.line_to(100, 180)
    c.curve_to(175, 200, 215, 300, 210, 430)
    c.close_path()
    fs(c, SIB_HOOD, INK, 10)
    c.move_to(-70, 185)
    c.curve_to(-40, 230, 40, 230, 70, 185)
    src(c, SIB_HOOD_DK)
    c.set_line_width(12)
    c.stroke()

    def arm(pts):
        line(c, pts, INK, 76)
        line(c, pts, SIB_HOOD, 58)
    if pose == "spoon":
        arm([(-170, 240), (-205, 400)])
        arm([(170, 240), (260, 130), (270, 10)])
        c.save()
        c.translate(270, -110)
        c.rotate(0.1)
        draw_spoon(c, broken=True, s=0.9)
        c.restore()
        _hand(c, 270, 10)
    elif pose == "hips":
        arm([(-170, 240), (-260, 330), (-190, 410)])
        arm([(170, 240), (260, 330), (190, 410)])
    else:
        arm([(-170, 240), (-205, 400)])
        arm([(170, 240), (205, 400)])
    rrect(c, -50, 110, 100, 90, 20)
    fs(c, SKIN, INK, 9)
    c.translate(0, -20)
    draw_sib_head(c, mood, look)
    c.restore()


# ------------------------------------------------------------------ mom
def draw_mom(c, mood="sweet", shake=0.0):
    """Mom, bust: long brown hair, purple top. mood: sweet (eyes closed in love, little hearts), angry (red,
    furious brows, shouting mouth)."""
    c.save()
    c.translate(shake * 12 * math.sin(shake * 91), 0)
    angry = mood == "angry"
    skin = hexc("#F08C7A") if angry else MOM_SKIN
    c.move_to(-190, -40)  # long hair behind
    c.curve_to(-260, 120, -240, 300, -170, 380)
    c.line_to(170, 380)
    c.curve_to(240, 300, 260, 120, 190, -40)
    c.close_path()
    fs(c, MOM_HAIR, INK, 10)
    c.move_to(-220, 440)
    c.curve_to(-220, 300, -170, 210, -90, 195)
    c.line_to(90, 195)
    c.curve_to(170, 210, 220, 300, 220, 440)
    c.close_path()
    fs(c, MOM_TOP, INK, 10)
    for k in (-60, 0, 60):  # necklace
        circle(c, k * 0.9, 232 + abs(k) * -0.25, 11)
        fs(c, WHITE, INK, 4)
    rrect(c, -48, 120, 96, 90, 20)
    fs(c, skin, INK, 9)
    c.translate(0, -30)
    for sx in (-1, 1):
        ellipse(c, sx * 160, 14, 26, 38)
        fs(c, skin, INK, 9)
        circle(c, sx * 166, 58, 12)  # earrings
        fs(c, GOLD, INK, 4)
    ellipse(c, 0, 0, 162, 168)
    fs(c, skin, INK, 10)
    c.move_to(-166, 20)  # fringe
    c.curve_to(-176, -150, -40, -196, 20, -186)
    c.curve_to(120, -180, 182, -120, 166, 20)
    c.curve_to(140, -70, 90, -110, 30, -112)
    c.curve_to(-20, -80, -110, -70, -166, 20)
    c.close_path()
    fs(c, MOM_HAIR, INK, 10)
    src(c, INK)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    if angry:
        for sx in (-1, 1):
            ellipse(c, sx * 62, -12, 28, 24)
            fs(c, WHITE, INK, 6)
            circle(c, sx * 58, -8, 9)
            fs(c, INK, None, 0)
            c.move_to(sx * 22, -36)
            c.line_to(sx * 110, -82)
            src(c, INK)
            c.set_line_width(16)
            c.stroke()
        def yell():  # shouting mouth: arched top, corners pulled down
            c.move_to(-66, 108)
            c.curve_to(-50, 38, 50, 38, 66, 108)
            c.curve_to(56, 168, -56, 168, -66, 108)
            c.close_path()
        yell()
        fs(c, hexc("#7A1E2B"), INK, 9)
        c.save()
        yell()
        c.clip()
        c.rectangle(-72, 40, 144, 30)
        fs(c, WHITE, None, 0)
        ellipse(c, 0, 150, 36, 18)
        fs(c, hexc("#F27C8C"), None, 0)
        c.restore()
        for sx in (-1, 1):  # anger veins
            c.save()
            c.translate(sx * 112, -120)
            for a in range(4):
                c.move_to(0, 0)
                c.line_to(22 * math.cos(a * math.pi / 2 + 0.78), 22 * math.sin(a * math.pi / 2 + 0.78))
            src(c, hexc("#C0141E"))
            c.set_line_width(8)
            c.stroke()
            c.restore()
    else:
        for sx in (-1, 1):  # happy closed eyes + lashes
            c.new_path()
            c.arc(sx * 62, 0, 30, math.pi * 1.1, math.pi * 1.9)
            src(c, INK)
            c.set_line_width(10)
            c.stroke()
            for k in (-1, 0, 1):
                c.move_to(sx * 62 + k * 18, -28)
                c.line_to(sx * 62 + k * 24, -44)
                c.set_line_width(5)
                c.stroke()
            ellipse(c, sx * 104, 52, 30, 16)
            src(c, hexc("#FF7FA0", 0.65))
            c.fill()
            c.move_to(sx * 30, -66)
            c.curve_to(sx * 50, -84, sx * 90, -84, sx * 108, -66)
            src(c, MOM_HAIR)
            c.set_line_width(11)
            c.stroke()
        c.move_to(-48, 58)
        c.curve_to(-30, 110, 30, 110, 48, 58)
        c.close_path()
        fs(c, hexc("#7A1E2B"), INK, 8)
    c.restore()


# ------------------------------------------------------------------ props
def draw_vase(c, broken=False):
    blue, blue_dk = hexc("#3FA7E8"), hexc("#1F6FA8")
    if not broken:
        c.move_to(-60, -230)
        c.curve_to(-60, -170, -150, -120, -150, 20)
        c.curve_to(-150, 160, -90, 230, 0, 230)
        c.curve_to(90, 230, 150, 160, 150, 20)
        c.curve_to(150, -120, 60, -170, 60, -230)
        c.close_path()
        fs(c, blue, INK, 11)
        rrect(c, -80, -262, 160, 44, 18)
        fs(c, blue_dk, INK, 9)
        for x, y in ((-60, 40), (40, 0), (10, 120)):  # flowers
            for a in range(5):
                circle(c, x + 22 * math.cos(a * 1.257), y + 22 * math.sin(a * 1.257), 15)
            fs(c, WHITE, INK, 4)
            circle(c, x, y, 11)
            fs(c, GOLD, INK, 4)
        return
    shards = [[(-150, 120), (-90, 30), (-20, 110), (-60, 200)], [(-10, 210), (40, 100), (120, 160), (70, 230)],
              [(-200, 220), (-140, 170), (-120, 240)], [(130, 40), (200, 90), (170, 170), (110, 120)],
              [(-60, -40), (10, -100), (40, -20), (-20, 20)]]
    for k, sh in enumerate(shards):
        c.move_to(*sh[0])
        for p in sh[1:]:
            c.line_to(*p)
        c.close_path()
        fs(c, blue if k % 2 == 0 else blue_dk, INK, 9)
    for x, y in ((-170, 40), (180, -10), (0, -170)):  # little sparkles of "oops"
        for a in range(4):
            c.move_to(x, y)
            c.line_to(x + 34 * math.cos(a * math.pi / 2), y + 34 * math.sin(a * math.pi / 2))
        src(c, GOLD)
        c.set_line_width(9)
        c.stroke()


def draw_spoon(c, broken=False, s=1.0):
    """A spoon; broken: the bowl snapped off the handle (clear gap + crack sparks)."""
    c.save()
    c.scale(s, s)
    steel, steel_dk = hexc("#D8DEE6"), hexc("#9AA6B4")
    if broken:
        c.save()
        c.translate(-40, -70)
        c.rotate(-0.55)
        ellipse(c, 0, -60, 62, 86)
        fs(c, steel, INK, 9)
        ellipse(c, -16, -74, 18, 34)
        src(c, WHITE)
        c.fill()
        rrect(c, -16, 20, 32, 50, 12)
        fs(c, steel_dk, INK, 8)
        c.restore()
        rrect(c, -16, 40, 32, 180, 14)
        fs(c, steel_dk, INK, 8)
        for a in (-0.9, -0.3, 0.3):
            c.move_to(-10 + 40 * math.cos(a - 1.6), 30 + 40 * math.sin(a - 1.6))
            c.line_to(-10 + 80 * math.cos(a - 1.6), 30 + 80 * math.sin(a - 1.6))
        src(c, GOLD)
        c.set_line_width(9)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.stroke()
    else:
        ellipse(c, 0, -120, 62, 86)
        fs(c, steel, INK, 9)
        ellipse(c, -16, -134, 18, 34)
        src(c, WHITE)
        c.fill()
        rrect(c, -16, -40, 32, 240, 14)
        fs(c, steel_dk, INK, 8)
    c.restore()


def draw_phone(c, who="baby"):
    """Mom's phone, contact screen: 'My Baby' + 3 hearts (you) or a plain grey 'Josh'."""
    rrect(c, -210, -380, 420, 760, 60)
    fs(c, hexc("#22222C"), INK, 12)
    rrect(c, -184, -340, 368, 680, 36)
    fs(c, WHITE, None, 0)
    rrect(c, -50, -366, 100, 16, 8)
    src(c, hexc("#55556A"))
    c.fill()
    _font(c, 44)
    src(c, hexc("#8A8FA0"))
    c.move_to(-150, -270)
    c.show_text("Contacts")
    fav = who == "baby"
    rrect(c, -170, -200, 340, 250, 30)
    fs(c, hexc("#FFE3EC") if fav else hexc("#EEF0F4"), None, 0)
    circle(c, 0, -110, 62)
    fs(c, hexc("#FF8FB0") if fav else hexc("#B8BDC8"), INK, 6)
    if fav:
        draw_heart_small = lambda x, y, r: (c.save(), c.translate(x, y), draw_heart(c, r), c.restore())
        draw_heart_small(0, -108, 34)
    else:
        circle(c, 0, -128, 22)
        fs(c, WHITE, None, 0)
        ellipse(c, 0, -76, 38, 22)
        fs(c, WHITE, None, 0)
    name = "My Baby" if fav else "Josh"
    _font(c, 74 if fav else 70)
    e = c.text_extents(name)
    c.move_to(-e.x_advance / 2, 10)
    src(c, hexc("#E8265B") if fav else hexc("#8A8FA0"))
    c.show_text(name)
    if fav:
        for k in (-1, 0, 1):
            c.save()
            c.translate(k * 95, 140)
            draw_heart(c, 38)
            c.restore()
    for k in range(3):  # other contact rows (grey lines)
        y = 220 + k * 50
        rrect(c, -150, y, 300, 22, 11)
        src(c, hexc("#E2E5EB"))
        c.fill()


CONTACTS = [("My Baby", "#FF8FB0", "heart"), ("Grandma", "#B9A6E8", "G"), ("Dentist", "#8FD3FF", "D"),
            ("Pizza Place", "#FFB347", "P"), ("Plumber", "#7FD6A8", "P"), ("Hair Salon", "#F7A8D8", "H"),
            ("Neighbor's Dog", "#C9A27A", "N"), ("Car Wash", "#8FD3FF", "C"), ("Wrong Number", "#FF9A8A", "?"),
            ("Pizza Place 2", "#FFB347", "P"), ("Unknown", "#C8CDD6", "?"), ("Spam Likely", "#C8CDD6", "!"),
            ("Josh", None, None)]
ROW = 112


def draw_phone_list(c, off=0.0):
    """Mom's contacts, scrolled down by off px: 'My Baby' (pink, hearts) on top ... grey, photo-less 'Josh' last."""
    rrect(c, -210, -380, 420, 760, 60)
    fs(c, hexc("#22222C"), INK, 12)
    rrect(c, -184, -340, 368, 680, 36)
    fs(c, WHITE, None, 0)
    c.save()
    rrect(c, -184, -340, 368, 680, 36)
    c.clip()
    y0 = -230 - off
    for k, (name, col, ic) in enumerate(CONTACTS):
        y = y0 + k * ROW
        if y < -340 - ROW or y > 340:
            continue
        fav, josh = k == 0, name == "Josh"
        if fav:
            c.rectangle(-184, y, 368, ROW)
            src(c, hexc("#FFE3EC"))
            c.fill()
        line(c, [(-150, y + ROW), (160, y + ROW)], hexc("#E6E8EE"), 3)
        circle(c, -112, y + ROW / 2, 38)
        if josh:  # no photo: the default grey silhouette
            fs(c, hexc("#D5D8DF"), hexc("#B8BDC8"), 4)
            circle(c, -112, y + ROW / 2 - 10, 13)
            fs(c, WHITE, None, 0)
            ellipse(c, -112, y + ROW / 2 + 18, 22, 12)
            fs(c, WHITE, None, 0)
        else:
            fs(c, hexc(col), INK, 5)
            if ic == "heart":
                c.save()
                c.translate(-112, y + ROW / 2 + 2)
                draw_heart(c, 20)
                c.restore()
            else:
                _font(c, 40)
                e = c.text_extents(ic)
                c.move_to(-112 - e.x_advance / 2, y + ROW / 2 + 14)
                src(c, WHITE)
                c.show_text(ic)
        _font(c, 46 if fav else 40)
        wmax = 230
        if c.text_extents(name).x_advance > wmax:
            _font(c, 40 * wmax / c.text_extents(name).x_advance)
        src(c, hexc("#E8265B") if fav else hexc("#A3A8B4") if josh else hexc("#2A2A36"))
        c.move_to(-60, y + ROW / 2 + 14 - (10 if fav else 0))
        c.show_text(name)
        if fav:
            for q in range(3):
                c.save()
                c.translate(-44 + q * 40, y + ROW / 2 + 30)
                draw_heart(c, 14)
                c.restore()
    c.restore()
    rrect(c, -184, -340, 368, 104, 0)
    fs(c, WHITE, None, 0)
    line(c, [(-184, -236), (184, -236)], hexc("#E6E8EE"), 3)
    rrect(c, -50, -366, 100, 16, 8)
    src(c, hexc("#55556A"))
    c.fill()
    _font(c, 44)
    src(c, hexc("#8A8FA0"))
    c.move_to(-150, -270)
    c.show_text("Contacts")


def phone_list_end():
    """Scroll offset that brings Josh, the last contact, to the middle of the screen."""
    return (len(CONTACTS) - 1) * ROW + ROW / 2 - 230 - 50


def draw_mini(c, who="you", blink=False):
    """A little polaroid photo: you (smiling with glasses, crown) or Josh (blinking in it)."""
    rrect(c, -110, -130, 220, 260, 14)
    fs(c, WHITE, INK, 8)
    rrect(c, -90, -110, 180, 180, 8)
    fs(c, hexc("#BFE6FF") if who == "you" else hexc("#E6E1F7"), INK, 4)
    c.save()
    c.translate(0, -10)
    c.scale(0.36, 0.36)
    if who == "you":
        draw_head(c, "proud", True)
    else:
        draw_sib_head(c, "blink" if blink else "smile")
    c.restore()


def draw_album(c, who="you", n=6):
    """Open family album: two pages of polaroids."""
    rrect(c, -420, -300, 840, 600, 30)
    fs(c, hexc("#B5562B"), INK, 12)
    for sx in (-1, 1):
        rrect(c, (-400 if sx < 0 else 8), -276, 392, 552, 16)
        fs(c, hexc("#FFF6E3"), INK, 6)
    line(c, [(0, -290), (0, 290)], INK, 8)
    spots = [(-300, -140), (-110, -140), (110, -140), (300, -140), (-300, 140), (-110, 140), (110, 140), (300, 140)]
    if who == "you":
        for k, (x, y) in enumerate(spots):
            c.save()
            c.translate(x, y)
            c.rotate(((k * 37) % 7 - 3) * 0.03)
            c.scale(0.78, 0.78)
            draw_mini(c, "you")
            c.restore()
    elif n:  # three lonely photos, one of them blinking
        for k, (x, y) in enumerate([(-200, 0), (110, -140), (300, 140)][:n]):
            c.save()
            c.translate(x, y)
            c.rotate((k - 1) * 0.06)
            c.scale(0.78, 0.78)
            draw_mini(c, "sib", blink=(k == 2))
            c.restore()


def draw_counter(c, n=200, sad=False):
    txt = str(n)
    _font(c, 170)
    e = c.text_extents(txt)
    w = max(260, e.x_advance + 90)
    rrect(c, -w / 2, -120, w, 240, 60)
    fs(c, hexc("#8FA0BC") if sad else GOLD, INK, 11)
    c.move_to(-e.x_advance / 2, e.height / 2 - 6)
    src(c, WHITE if sad else INK)
    c.show_text(txt)


def draw_album_cover(c):
    """The closed family album: leather brown, gold corners, a heart and FAMILY."""
    rrect(c, -330, -300, 660, 600, 34)
    fs(c, hexc("#B5562B"), INK, 12)
    rrect(c, -300, -270, 600, 540, 24)
    src(c, hexc("#C96A3A"))
    c.fill()
    for sx in (-1, 1):
        for sy in (-1, 1):
            c.move_to(sx * 330, sy * 300)
            c.line_to(sx * 230, sy * 300)
            c.line_to(sx * 330, sy * 200)
            c.close_path()
            fs(c, GOLD, INK, 7)
    c.save()
    c.translate(0, -50)
    draw_heart(c, 110)
    c.restore()
    _font(c, 96)
    e = c.text_extents("FAMILY")
    c.move_to(-e.x_advance / 2, 190)
    src(c, GOLD)
    c.show_text("FAMILY")


def draw_page(c):
    """One album page full of your photos (for the page flips)."""
    rrect(c, -196, -276, 392, 552, 16)
    fs(c, hexc("#FFF6E3"), INK, 6)
    for k, (x, y) in enumerate(((-95, -140), (95, -140), (-95, 140), (95, 140))):
        c.save()
        c.translate(x, y)
        c.rotate(((k * 37) % 7 - 3) * 0.03)
        c.scale(0.74, 0.74)
        draw_mini(c, "you")
        c.restore()
