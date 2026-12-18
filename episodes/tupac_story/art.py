"""Our own cartoon drawings for the godrap.tv Tupac Reel, in the channel's sticker style (thick dark ink, flat colours,
white die-cut border added by jeans_pocket.art.sticker). Everything is centred on (0, 0).

No photos, no album artwork and no logos: Tupac, his mom Afeni, Suge Knight and every prop are our own drawings;
album names appear only as plain text. Nothing graphic: the shootings are told with flashes, a counter and silence.

People: draw_pac (adult: bandana, lashes, thin moustache + goatee, gold hoop; outfits tank / jacket / prison;
bandaged + knit cap after the 1994 shooting), draw_teen (short hair, no beard; ballet), draw_afeni (afro, beret,
leather jacket, pregnant), draw_suge (big, red suit, shades), draw_baby.
"""
import math

import cairo

from cinecode.core import ellipse, fs, hexc, line, rrect, src
from episodes.jeans_pocket.art import INK2, WHITE, _font
from episodes.favorite_child.art import circle, draw_heart, draw_stamp, _sweat, _tear

INK = INK2
SKIN, SKIN_DK, SKIN_LT = hexc("#8A5636"), hexc("#6A3F26"), hexc("#A96D47")
LIP = hexc("#5E3322")
BLACK = hexc("#1C1C24")
BANDANA, BANDANA_LT = hexc("#24365E"), hexc("#3E5A93")
GOLD, GOLD_DK = hexc("#FFD23F"), hexc("#E0A10E")
RED = hexc("#E8262B")
TANK = hexc("#F4F4F0")
JACKET, JACKET_LT = hexc("#23232C"), hexc("#3C3C4A")
ORANGE, ORANGE_DK = hexc("#F2832A"), hexc("#C45F12")
BANDAGE = hexc("#FAFAF7")
CAP, CAP_LT = hexc("#22305A"), hexc("#34477D")


def _txt(c, s, size, x, y, col=WHITE, ink=None, lw=8):
    """Centred text at (x, y = baseline)."""
    _font(c, size)
    e = c.text_extents(s)
    c.move_to(x - e.x_advance / 2, y)
    if ink is not None:
        c.text_path(s)
        src(c, ink)
        c.set_line_width(lw)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.stroke_preserve()
        src(c, col)
        c.fill()
    else:
        src(c, col)
        c.show_text(s)


def _star(c, x, y, r, n=5, k=0.45, rot=-math.pi / 2):
    c.new_path()
    for i in range(2 * n):
        a = rot + i * math.pi / n
        q = r if i % 2 == 0 else r * k
        (c.move_to if i == 0 else c.line_to)(x + q * math.cos(a), y + q * math.sin(a))
    c.close_path()


# ================================================================== faces
def _pac_eyes(c, mood, lashes=True):
    for sx in (-1, 1):
        x, y = sx * 66, -30
        if mood in ("calm", "sing_closed"):  # eyes closed, peaceful
            c.new_path()
            c.arc(x, y + 4, 26, math.pi * 0.12, math.pi * 0.88)
            src(c, INK)
            c.set_line_width(9)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.stroke()
            if lashes:
                for k in (-1, 0, 1):
                    a = math.pi * (0.5 + 0.28 * k)
                    line(c, [(x + 26 * math.cos(a), y + 4 + 26 * math.sin(a)),
                             (x + 38 * math.cos(a), y + 4 + 38 * math.sin(a))], INK, 5)
            continue
        rx, ry = (30, 34) if mood == "shock" else (31, 24)
        ellipse(c, x, y, rx, ry)
        fs(c, WHITE, INK, 7)
        look = {"side": (8, 0), "up": (0, -8)}.get(mood, (0, 2))
        circle(c, x + look[0], y + look[1], 15 if mood != "shock" else 10)
        fs(c, hexc("#3A2216"), None, 0)
        circle(c, x + look[0], y + look[1], 7 if mood != "shock" else 5)
        fs(c, INK, None, 0)
        circle(c, x + look[0] + 5, y + look[1] - 6, 4)
        fs(c, WHITE, None, 0)
        lid = {"serious": 0.45, "defiant": 0.5, "sad": 0.4, "smirk": 0.45, "tired": 0.6}.get(mood, 0.0)
        if lid:
            c.save()
            ellipse(c, x, y, rx, ry)
            c.clip()
            c.rectangle(x - rx - 2, y - ry - 2, 2 * rx + 4, 2 * ry * lid + 2)
            src(c, SKIN)
            c.fill()
            c.restore()
            line(c, [(x - rx, y - ry + 2 * ry * lid), (x + rx, y - ry + 2 * ry * lid)], INK, 7)
        if lashes:  # his famous long lashes
            top = y - ry + 2 * ry * lid
            for k in (-1, 0, 1):
                bx = x + k * 14 + sx * 8
                line(c, [(bx, top + 2), (bx + sx * 8 + k * 4, top - 14)], INK, 5)


def _pac_brows(c, mood):
    sh = {"smile": (-6, -4), "laugh": (-10, -8), "serious": (8, 0), "defiant": (12, -6), "smirk": (10, -14),
          "sad": (-18, 8), "shock": (-26, -20), "sing": (-8, -6), "calm": (-4, -2), "up": (-12, -8), "tired": (0, 4)}
    yi, yo = sh.get(mood, (-6, -4))
    for sx in (-1, 1):
        if mood == "smirk" and sx == 1:
            yi, yo = -14, -20  # one brow up
        c.move_to(sx * 26, -84 + yi)
        c.curve_to(sx * 50, -96 + yi, sx * 80, -96 + yo, sx * 104, -82 + yo)
        src(c, INK)
        c.set_line_width(17)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.stroke()


def _pac_mouth(c, mood, beard=True):
    y = 78
    if beard:  # thin moustache + chin goatee
        c.move_to(-58, y - 20)
        c.curve_to(-30, y - 34, 30, y - 34, 58, y - 20)
        c.curve_to(30, y - 26, -30, y - 26, -58, y - 20)
        c.close_path()
        src(c, INK)
        c.set_line_width(7)
        c.stroke_preserve()
        c.fill()
        c.move_to(-34, y + 60)
        c.curve_to(-20, y + 92, 20, y + 92, 34, y + 60)
        c.curve_to(14, y + 72, -14, y + 72, -34, y + 60)
        c.close_path()
        src(c, INK)
        c.fill()
    src(c, INK)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.new_path()
    if mood in ("smile", "laugh", "up"):  # wide grin, teeth
        c.move_to(-56, y - 4)
        c.curve_to(-30, y + 52, 30, y + 52, 56, y - 4)
        c.close_path()
        fs(c, hexc("#5A1E22"), INK, 8)
        c.save()
        c.move_to(-56, y - 4)
        c.curve_to(-30, y + 52, 30, y + 52, 56, y - 4)
        c.close_path()
        c.clip()
        c.rectangle(-60, y - 8, 120, 20)
        src(c, WHITE)
        c.fill()
        c.restore()
    elif mood in ("sing", "shock"):
        ellipse(c, 0, y + 14, 30 if mood == "sing" else 24, 34)
        fs(c, hexc("#5A1E22"), INK, 8)
    elif mood in ("smirk", "defiant"):
        c.move_to(-40, y + 10)
        c.curve_to(-10, y + 18, 20, y + 10, 46, y - 6)
        c.set_line_width(10)
        c.stroke()
    elif mood == "sad":
        c.move_to(-40, y + 16)
        c.curve_to(-14, y, 14, y, 40, y + 16)
        c.set_line_width(10)
        c.stroke()
    else:  # serious / calm / tired: closed lips
        c.move_to(-38, y + 8)
        c.curve_to(-12, y + 14, 12, y + 14, 38, y + 8)
        c.set_line_width(10)
        c.stroke()


def draw_pac_head(c, mood="smile", head="bandana", beard=True):
    """head: bandana (his look), bandage (the morning after: wrapped head + knit cap), bald, short (teen hair)."""
    for sx in (-1, 1):
        ellipse(c, sx * 160, 14, 28, 40)
        fs(c, SKIN, INK, 9)
    c.new_path()
    c.arc(150, 46, 18, -0.3, math.pi * 1.4)  # gold hoop (his left ear = our right)
    src(c, INK)
    c.set_line_width(12)
    c.stroke()
    c.arc(150, 46, 18, -0.3, math.pi * 1.4)
    src(c, GOLD)
    c.set_line_width(6)
    c.stroke()
    c.move_to(-150, -20)  # head: a little longer than wide, strong jaw
    c.curve_to(-160, -160, -80, -200, 0, -200)
    c.curve_to(80, -200, 160, -160, 150, -20)
    c.curve_to(150, 90, 100, 170, 0, 174)
    c.curve_to(-100, 170, -150, 90, -150, -20)
    c.close_path()
    fs(c, SKIN, INK, 10)
    ellipse(c, 0, 22, 22, 14)  # nose
    src(c, SKIN_DK)
    c.fill()
    for sx in (-1, 1):
        ellipse(c, sx * 14, 30, 9, 6)
        src(c, hexc("#4A2A18"))
        c.fill()
    if head == "bandana":
        c.move_to(-156, -52)
        c.curve_to(-170, -170, -80, -214, 0, -214)
        c.curve_to(80, -214, 170, -170, 156, -52)
        c.curve_to(90, -78, -90, -78, -156, -52)
        c.close_path()
        fs(c, BANDANA, INK, 10)
        for px, py in ((-90, -150), (-30, -180), (40, -170), (100, -130), (-110, -95), (10, -120), (80, -95),
                       (-50, -110)):  # paisley dots
            circle(c, px, py, 9)
            fs(c, BANDANA_LT, None, 0)
            circle(c, px + 14, py + 8, 4)
            src(c, WHITE)
            c.fill()
        # the knot at the front, two little ends
        for ang in (-0.9, -0.25):
            c.save()
            c.translate(70, -150)
            c.rotate(ang)
            c.move_to(0, 0)
            c.curve_to(16, -30, 30, -56, 14, -76)
            c.curve_to(0, -60, -14, -30, 0, 0)
            c.close_path()
            fs(c, BANDANA, INK, 7)
            c.restore()
        circle(c, 70, -150, 20)
        fs(c, BANDANA_LT, INK, 7)
    elif head == "bandage":
        c.move_to(-158, -40)  # the wrap
        c.curve_to(-160, -110, 160, -110, 158, -40)
        c.line_to(156, 0)
        c.curve_to(150, -50, -150, -50, -156, 0)
        c.close_path()
        fs(c, BANDAGE, INK, 8)
        for k in range(4):
            line(c, [(-140 + k * 80, -70), (-110 + k * 80, -34)], hexc("#D8D8D0"), 5)
        c.move_to(-160, -70)  # knit cap pulled down over it
        c.curve_to(-170, -190, -80, -226, 0, -226)
        c.curve_to(80, -226, 170, -190, 160, -70)
        c.curve_to(90, -96, -90, -96, -160, -70)
        c.close_path()
        fs(c, CAP, INK, 10)
        c.move_to(-160, -70)
        c.curve_to(-90, -104, 90, -104, 160, -70)
        c.line_to(156, -100)
        c.curve_to(90, -132, -90, -132, -156, -100)
        c.close_path()
        fs(c, CAP_LT, INK, 7)
        for k in range(-5, 6):
            line(c, [(k * 28, -118 + abs(k) * 2), (k * 28, -96 + abs(k) * 2)], CAP, 5)
    elif head == "short":  # teen: short black hair with a sharp line
        c.move_to(-152, -40)
        c.curve_to(-164, -170, -80, -212, 0, -212)
        c.curve_to(80, -212, 164, -170, 152, -40)
        c.curve_to(140, -110, 90, -130, 0, -126)
        c.curve_to(-90, -130, -140, -110, -152, -40)
        c.close_path()
        fs(c, BLACK, INK, 9)
    else:  # bald: a shine
        c.new_path()
        c.arc(-40, -150, 50, math.pi * 1.1, math.pi * 1.5)
        src(c, SKIN_LT)
        c.set_line_width(12)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.stroke()
    _pac_eyes(c, mood)
    _pac_brows(c, mood)
    _pac_mouth(c, mood, beard)
    if mood == "sad":
        _tear(c, -86, 0)
    if mood == "shock":
        _sweat(c, 150, -110, 1.2)


# ================================================================== bodies
def _arm(c, pts, col, lw=58):
    line(c, pts, INK, lw + 18)
    line(c, pts, col, lw)


def _hand(c, x, y, r=34):
    circle(c, x, y, r)
    fs(c, SKIN, INK, 8)


def _fist(c, x, y, r=40):
    rrect(c, x - r, y - r * 0.9, 2 * r, 1.8 * r, r * 0.5)
    fs(c, SKIN, INK, 8)
    for k in range(3):
        line(c, [(x - r * 0.6 + k * r * 0.6, y - r * 0.9), (x - r * 0.6 + k * r * 0.6, y - r * 0.4)], INK, 5)


def _mic(c, x, y, rot=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    rrect(c, -16, 0, 32, 130, 12)
    fs(c, BLACK, INK, 7)
    circle(c, 0, -10, 40)
    fs(c, hexc("#9AA0AE"), INK, 8)
    for k in (-20, 0, 20):
        line(c, [(-30, -10 + k), (30, -10 + k)], hexc("#6A7080"), 4)
    c.restore()


def _chain(c):
    c.new_path()
    for k in range(13):
        a = math.pi * (0.15 + 0.7 * k / 12)
        circle(c, 120 * math.cos(a), 190 + 110 * math.sin(a), 11)
        fs(c, GOLD, INK, 4)
    circle(c, 0, 316, 26)  # medallion
    fs(c, GOLD, INK, 6)
    _txt(c, "$", 34, 0, 328, GOLD_DK)


def draw_pac(c, mood="smile", outfit="tank", pose="idle", head="bandana"):
    """Bust. outfit: tank (white tank top + chain), jacket (black leather), prison (orange jumpsuit). pose: idle, mic,
    fist (raised), arms_up (V for victory), point, chair (sitting, hands on the armrests)."""
    col = {"tank": SKIN, "jacket": JACKET, "prison": ORANGE}[outfit]
    body = {"tank": TANK, "jacket": JACKET, "prison": ORANGE}[outfit]
    # arms behind the body
    if pose in ("idle", "chair"):
        _arm(c, [(-160, 250), (-205, 420)], col)
        _arm(c, [(160, 250), (205, 420)], col)
    elif pose == "fist":
        _arm(c, [(-160, 250), (-205, 420)], col)
        _arm(c, [(160, 250), (260, 90), (250, -80)], col)
    elif pose == "arms_up":
        _arm(c, [(-160, 250), (-270, 80), (-280, -90)], col)
        _arm(c, [(160, 250), (270, 80), (280, -90)], col)
    elif pose == "mic":
        _arm(c, [(-160, 250), (-205, 420)], col)
        _arm(c, [(160, 250), (220, 210), (120, 150)], col)
    elif pose == "point":
        _arm(c, [(-160, 250), (-205, 420)], col)
        _arm(c, [(160, 250), (300, 230), (380, 200)], col)
    # shoulders / torso
    if outfit == "tank":
        c.move_to(-220, 440)
        c.curve_to(-225, 290, -180, 200, -100, 180)
        c.line_to(100, 180)
        c.curve_to(180, 200, 225, 290, 220, 440)
        c.close_path()
        fs(c, SKIN, INK, 10)
        c.move_to(-150, 440)  # the tank top
        c.line_to(-140, 230)
        c.curve_to(-100, 200, -90, 190, -70, 186)
        c.curve_to(-40, 260, 40, 260, 70, 186)
        c.curve_to(90, 190, 100, 200, 140, 230)
        c.line_to(150, 440)
        c.close_path()
        fs(c, TANK, INK, 9)
        _chain(c)
    else:
        c.move_to(-225, 440)
        c.curve_to(-230, 290, -180, 196, -96, 180)
        c.line_to(96, 180)
        c.curve_to(180, 196, 230, 290, 225, 440)
        c.close_path()
        fs(c, body, INK, 10)
        if outfit == "jacket":
            for sx in (-1, 1):  # lapels + zip
                c.move_to(sx * 70, 186)
                c.line_to(sx * 120, 300)
                c.line_to(sx * 20, 440)
                src(c, JACKET_LT)
                c.set_line_width(10)
                c.stroke()
            c.move_to(-60, 186)
            c.curve_to(-30, 250, 30, 250, 60, 186)
            fs(c, TANK, INK, 6)
            _chain(c)
        else:  # prison jumpsuit: V neck + number patch
            c.move_to(-60, 186)
            c.line_to(0, 270)
            c.line_to(60, 186)
            src(c, ORANGE_DK)
            c.set_line_width(10)
            c.stroke()
            rrect(c, 60, 300, 120, 60, 8)
            fs(c, WHITE, INK, 5)
            _txt(c, "95A", 38, 120, 344, INK)
    rrect(c, -48, 118, 96, 86, 20)
    fs(c, SKIN, INK, 9)
    c.save()
    c.translate(0, -20)
    draw_pac_head(c, mood, head)
    c.restore()
    # hands / arms in front
    if pose == "fist":
        _fist(c, 250, -100)
    elif pose == "arms_up":
        _fist(c, -280, -110, 36)
        _fist(c, 280, -110, 36)
    elif pose == "mic":
        _mic(c, 110, 130, -0.35)
        _hand(c, 120, 150, 36)
    elif pose == "point":
        _hand(c, 390, 196)
        rrect(c, 400, 184, 90, 24, 12)
        fs(c, SKIN, INK, 7)


def draw_wheelchair(c):
    """Front-ish view: the push handles behind, two big wheels at the sides (Pac's bust is placed over it)."""
    for sx in (-1, 1):
        line(c, [(sx * 190, 120), (sx * 200, 470)], hexc("#8E96A6"), 20)
        line(c, [(sx * 190, 120), (sx * 240, 100)], INK, 30)
        line(c, [(sx * 190, 120), (sx * 240, 100)], hexc("#3A3A44"), 16)
    rrect(c, -200, 160, 400, 330, 30)
    fs(c, hexc("#4A5368"), INK, 9)


def draw_wheels(c):
    for sx in (-1, 1):
        circle(c, sx * 250, 520, 170)
        fs(c, None if False else hexc("#2A2E38"), INK, 10)
        circle(c, sx * 250, 520, 140)
        fs(c, hexc("#B9C0CC"), INK, 6)
        for k in range(8):
            a = k * math.pi / 4
            line(c, [(sx * 250, 520), (sx * 250 + 136 * math.cos(a), 520 + 136 * math.sin(a))], hexc("#6A7080"), 5)
        circle(c, sx * 250, 520, 24)
        fs(c, hexc("#6A7080"), INK, 6)


def draw_pac_chair(c, mood="defiant"):
    """The morning after: bandaged, knit cap, in a wheelchair, chin up."""
    draw_wheelchair(c)
    c.save()
    c.translate(0, -60)
    draw_pac(c, mood, "jacket", "chair", "bandage")
    c.restore()
    draw_wheels(c)
    c.move_to(-160, 430)  # a blanket over the lap
    c.curve_to(-120, 400, 120, 400, 160, 430)
    c.line_to(170, 600)
    c.line_to(-170, 600)
    c.close_path()
    fs(c, hexc("#7E8BA8"), INK, 9)


def draw_teen(c, mood="smile", pose="idle"):
    """Young Tupac (Baltimore art school): short hair, no beard, black tee. pose: idle, ballet (arms in a round arch
    over his head, chin up), boxes (sitting, a little sad)."""
    col = BLACK
    if pose == "ballet":
        for sx in (-1, 1):
            c.move_to(sx * 150, 240)
            c.curve_to(sx * 290, 100, sx * 250, -200, sx * 60, -280)
            src(c, INK)
            c.set_line_width(58)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.stroke_preserve()
            src(c, SKIN)
            c.set_line_width(42)
            c.stroke()
        for sx in (-1, 1):
            circle(c, sx * 44, -286, 30)
            fs(c, SKIN, INK, 7)
    else:
        _arm(c, [(-160, 250), (-200, 420)], SKIN)
        _arm(c, [(160, 250), (200, 420)], SKIN)
    c.move_to(-210, 440)
    c.curve_to(-215, 290, -170, 200, -92, 182)
    c.line_to(92, 182)
    c.curve_to(170, 200, 215, 290, 210, 440)
    c.close_path()
    fs(c, col, INK, 10)
    if pose == "ballet":
        for sx in (-1, 1):  # sleeves cut, it's a leotard top
            ellipse(c, sx * 160, 250, 34, 30)
            fs(c, SKIN, None, 0)
    rrect(c, -44, 118, 88, 86, 20)
    fs(c, SKIN, INK, 9)
    c.save()
    c.translate(0, -20)
    c.scale(0.94, 0.94)
    draw_pac_head(c, mood, "short", beard=False)
    c.restore()


def draw_afeni(c, mood="proud", pose="fist", pregnant=True):
    """Afeni Shakur, 1971: big afro, black beret, leather jacket, pregnant. pose: fist (raised), speak (finger up,
    arguing her own case), arms_up (she won)."""
    skin = hexc("#7A4A2E")
    c.save()
    c.translate(0, -30)
    circle(c, 0, -40, 230)  # the afro, behind
    fs(c, hexc("#1E1612"), INK, 10)
    c.restore()
    if pose == "fist":
        _arm(c, [(-150, 250), (-195, 430)], JACKET)
        _arm(c, [(150, 250), (240, 90), (230, -70)], JACKET)
    elif pose == "speak":
        _arm(c, [(-150, 250), (-195, 430)], JACKET)
        _arm(c, [(150, 250), (250, 150), (270, 0)], JACKET)
    else:
        _arm(c, [(-150, 250), (-250, 80), (-260, -80)], JACKET)
        _arm(c, [(150, 250), (250, 80), (260, -80)], JACKET)
    c.move_to(-200, 470)
    c.curve_to(-205, 300, -160, 200, -88, 182)
    c.line_to(88, 182)
    c.curve_to(160, 200, 205, 300, 200, 470)
    c.close_path()
    fs(c, JACKET, INK, 10)
    c.move_to(-56, 186)  # turtleneck
    c.curve_to(-30, 240, 30, 240, 56, 186)
    fs(c, hexc("#3A3A48"), INK, 6)
    if pregnant:
        ellipse(c, 10, 390, 150, 110)
        fs(c, hexc("#6A5E8A"), INK, 9)
        c.new_path()
        c.arc(-30, 360, 50, math.pi * 1.1, math.pi * 1.4)
        src(c, hexc("#8E84B0"))
        c.set_line_width(10)
        c.stroke()
    rrect(c, -42, 120, 84, 80, 18)
    c.set_source_rgb(0.478, 0.29, 0.18)
    c.fill_preserve()
    src(c, INK)
    c.set_line_width(9)
    c.stroke()
    c.save()
    c.translate(0, -24)
    for sx in (-1, 1):
        ellipse(c, sx * 140, 10, 24, 34)
        fs(c, skin, INK, 8)
        circle(c, sx * 146, 54, 16)
        fs(c, GOLD, INK, 4)
    ellipse(c, 0, 0, 142, 158)
    fs(c, skin, INK, 10)
    # beret, tilted
    c.save()
    c.translate(-20, -150)
    c.rotate(-0.22)
    ellipse(c, 0, 0, 150, 52)
    fs(c, BLACK, INK, 9)
    circle(c, 0, -36, 14)
    fs(c, BLACK, INK, 6)
    c.restore()
    for sx in (-1, 1):
        x, y = sx * 58, -20
        if mood == "joy":
            c.new_path()
            c.arc(x, y + 8, 24, math.pi * 1.15, math.pi * 1.85)
            src(c, INK)
            c.set_line_width(9)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.stroke()
        else:
            ellipse(c, x, y, 26, 22)
            fs(c, WHITE, INK, 6)
            circle(c, x, y + 2, 11)
            fs(c, hexc("#2A160C"), None, 0)
            circle(c, x + 4, y - 3, 3)
            fs(c, WHITE, None, 0)
        by = -66 if mood != "fierce" else -58
        c.move_to(sx * 26, by + (8 if mood == "fierce" else 0))
        c.line_to(sx * 92, by - (4 if mood == "fierce" else 6))
        src(c, INK)
        c.set_line_width(13)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.stroke()
    ellipse(c, 0, 34, 18, 12)
    src(c, hexc("#5E3620"))
    c.fill()
    y = 82
    if mood in ("speak", "joy"):
        c.move_to(-46, y - 6)
        c.curve_to(-26, y + 44, 26, y + 44, 46, y - 6)
        c.close_path()
        fs(c, hexc("#5A1E22"), INK, 7)
    else:
        c.move_to(-36, y + 4)
        c.curve_to(-12, y + (14 if mood == "proud" else 6), 12, y + (14 if mood == "proud" else 6), 36, y + 4)
        src(c, INK)
        c.set_line_width(9)
        c.stroke()
    c.restore()
    if pose == "fist":
        _fist_skin(c, 230, -90, skin)
    elif pose == "speak":
        circle(c, 270, -10, 32)
        fs(c, skin, INK, 7)
        rrect(c, 258, -100, 24, 80, 12)
        fs(c, skin, INK, 6)
    else:
        _fist_skin(c, -260, -100, skin, 34)
        _fist_skin(c, 260, -100, skin, 34)


def _fist_skin(c, x, y, skin, r=40):
    rrect(c, x - r, y - r * 0.9, 2 * r, 1.8 * r, r * 0.5)
    fs(c, skin, INK, 8)
    for k in range(3):
        line(c, [(x - r * 0.6 + k * r * 0.6, y - r * 0.9), (x - r * 0.6 + k * r * 0.6, y - r * 0.4)], INK, 5)


def draw_suge(c, mood="sly"):
    """A big man in a red suit and dark shades, a fan of cash in his hand."""
    skin = hexc("#5A3622")
    red, red_dk = hexc("#C4161C"), hexc("#8E0E12")
    _arm(c, [(-200, 260), (-250, 440)], red, 76)
    _arm(c, [(200, 260), (300, 200), (330, 80)], red, 76)
    c.move_to(-280, 460)
    c.curve_to(-290, 280, -230, 190, -110, 176)
    c.line_to(110, 176)
    c.curve_to(230, 190, 290, 280, 280, 460)
    c.close_path()
    fs(c, red, INK, 11)
    for sx in (-1, 1):
        c.move_to(sx * 70, 182)
        c.line_to(sx * 140, 320)
        c.line_to(sx * 20, 460)
        src(c, red_dk)
        c.set_line_width(12)
        c.stroke()
    c.move_to(-60, 182)
    c.line_to(0, 300)
    c.line_to(60, 182)
    c.close_path()
    fs(c, BLACK, INK, 6)
    rrect(c, -64, 110, 128, 90, 24)
    fs(c, skin, INK, 9)
    c.save()
    c.translate(0, -30)
    for sx in (-1, 1):
        ellipse(c, sx * 176, 14, 30, 40)
        fs(c, skin, INK, 9)
    c.move_to(-170, -20)  # big round bald head
    c.curve_to(-176, -190, 176, -190, 170, -20)
    c.curve_to(176, 110, 110, 182, 0, 184)
    c.curve_to(-110, 182, -176, 110, -170, -20)
    c.close_path()
    fs(c, skin, INK, 10)
    c.new_path()
    c.arc(-50, -120, 50, math.pi * 1.1, math.pi * 1.5)
    src(c, hexc("#7A5034"))
    c.set_line_width(12)
    c.stroke()
    c.save()
    c.translate(0, -26)
    c.scale(1.25, 1.25)
    from episodes.jeans_pocket.art import draw_sunglasses
    draw_sunglasses(c)
    c.restore()
    ellipse(c, 0, 34, 24, 15)
    src(c, hexc("#3E2414"))
    c.fill()
    c.move_to(-50, 90)  # sly half smile + goatee
    c.curve_to(-10, 110, 30, 104, 56, 76)
    src(c, INK)
    c.set_line_width(10)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.stroke()
    c.move_to(-30, 128)
    c.curve_to(-14, 160, 14, 160, 30, 128)
    c.close_path()
    fs(c, INK, None, 0)
    c.restore()
    c.save()  # the cash fan
    c.translate(330, 30)
    for k in range(5):
        c.save()
        c.rotate(-0.5 + k * 0.22)
        rrect(c, -36, -150, 72, 150, 8)
        fs(c, hexc("#7FCB6A"), INK, 6)
        _txt(c, "$", 50, 0, -60, hexc("#3D7A32"))
        c.restore()
    c.restore()
    circle(c, 330, 60, 38)
    fs(c, skin, INK, 8)


def draw_baby(c):
    """Newborn in a blanket, eyes closed, a little smile."""
    c.move_to(-170, -40)
    c.curve_to(-200, 200, -60, 300, 40, 290)
    c.curve_to(190, 270, 220, 80, 170, -40)
    c.curve_to(150, -200, -150, -200, -170, -40)
    c.close_path()
    fs(c, hexc("#9FD3F5"), INK, 10)
    ellipse(c, 0, -30, 110, 104)
    fs(c, SKIN, INK, 9)
    c.move_to(-10, -132)  # one curl
    c.curve_to(20, -160, 40, -120, 10, -112)
    src(c, INK)
    c.set_line_width(8)
    c.stroke()
    for sx in (-1, 1):
        c.new_path()
        c.arc(sx * 40, -36, 18, math.pi * 0.15, math.pi * 0.85)
        src(c, INK)
        c.set_line_width(7)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.stroke()
        ellipse(c, sx * 62, 0, 18, 10)
        src(c, hexc("#E07A6A", 0.5))
        c.fill()
    c.new_path()
    c.arc(0, 12, 20, math.pi * 0.2, math.pi * 0.8)
    src(c, INK)
    c.set_line_width(7)
    c.stroke()
    c.move_to(-150, 60)  # blanket fold
    c.curve_to(-60, 20, 80, 30, 160, 80)
    src(c, hexc("#6FB6E6"))
    c.set_line_width(14)
    c.stroke()


# ================================================================== props
def draw_court(c):
    """A courthouse: pediment, 'COURT', four columns, steps."""
    c.move_to(-360, -150)
    c.line_to(0, -300)
    c.line_to(360, -150)
    c.close_path()
    fs(c, hexc("#E9E4D8"), INK, 10)
    _txt(c, "COURT", 74, 0, -168, hexc("#5A5448"))
    rrect(c, -380, -160, 760, 50, 6)
    fs(c, hexc("#D8D1C2"), INK, 8)
    for k in range(4):
        x = -270 + k * 180
        rrect(c, x - 38, -110, 76, 360, 6)
        fs(c, hexc("#F3EFE6"), INK, 8)
        for q in (-14, 14):
            line(c, [(x + q, -96), (x + q, 236)], hexc("#D8D1C2"), 5)
    for k in range(3):
        rrect(c, -400 + k * 20, 250 + k * 40, 800 - k * 40, 40, 4)
        fs(c, hexc("#CFC7B6"), INK, 7)


def draw_rewind(c, year="1971"):
    """VHS-style rewind card: big double arrow + the year."""
    rrect(c, -330, -170, 660, 340, 40)
    fs(c, hexc("#14141C"), INK, 10)
    for k in range(2):
        x = -230 + k * 120
        c.move_to(x, 0)
        c.line_to(x + 110, -80)
        c.line_to(x + 110, 80)
        c.close_path()
        fs(c, WHITE, None, 0)
    _txt(c, year, 120, 150, 44, GOLD)
    _txt(c, "REWIND", 40, 150, 110, hexc("#9AA0AE"))


def draw_bars(c, w=760, h=900):
    """Prison bars (a frame with vertical bars; see-through between them)."""
    rrect(c, -w / 2, -h / 2, w, 46, 8)
    fs(c, hexc("#5C6372"), INK, 8)
    rrect(c, -w / 2, h / 2 - 46, w, 46, 8)
    fs(c, hexc("#5C6372"), INK, 8)
    n = 6
    for k in range(n + 1):
        x = -w / 2 + 20 + k * (w - 40) / n
        rrect(c, x - 14, -h / 2 + 30, 28, h - 60, 12)
        fs(c, hexc("#8E96A6"), INK, 7)
        line(c, [(x - 4, -h / 2 + 50), (x - 4, h / 2 - 50)], hexc("#C0C6D2"), 5)
    rrect(c, -w / 2, -40, w, 34, 6)
    fs(c, hexc("#5C6372"), INK, 7)


def draw_chair_x(c):
    """The empty lawyer's chair, crossed out."""
    rrect(c, -110, -230, 220, 220, 24)
    fs(c, hexc("#8B5A2B"), INK, 9)
    rrect(c, -130, -20, 260, 60, 14)
    fs(c, hexc("#A86C34"), INK, 9)
    for sx in (-1, 1):
        line(c, [(sx * 100, 40), (sx * 110, 220)], INK, 26)
        line(c, [(sx * 100, 40), (sx * 110, 220)], hexc("#7A4E22"), 14)
    _txt(c, "LAWYER", 44, 0, -110, hexc("#F0D9B5"))
    for sx in (-1, 1):
        line(c, [(-190 * sx, -230), (190 * sx, 220)], INK, 52)
        line(c, [(-190 * sx, -230), (190 * sx, 220)], RED, 34)


def draw_podium(c):
    """A courtroom podium with a gavel on it."""
    c.move_to(-200, -80)
    c.line_to(200, -80)
    c.line_to(160, 260)
    c.line_to(-160, 260)
    c.close_path()
    fs(c, hexc("#8B5A2B"), INK, 10)
    rrect(c, -230, -110, 460, 50, 10)
    fs(c, hexc("#A86C34"), INK, 9)
    circle(c, 0, 80, 50)
    fs(c, GOLD, INK, 6)
    _star(c, 0, 80, 30)
    fs(c, GOLD_DK, None, 0)


def draw_gavel(c, rot=0.0):
    c.save()
    c.rotate(rot)
    line(c, [(0, 0), (0, 230)], INK, 44)
    line(c, [(0, 0), (0, 230)], hexc("#A86C34"), 28)
    rrect(c, -110, -60, 220, 110, 24)
    fs(c, hexc("#8B5A2B"), INK, 10)
    for sx in (-1, 1):
        rrect(c, sx * 110 - (20 if sx > 0 else 0) - (0 if sx > 0 else 0), -70, 20, 130, 8)
        fs(c, GOLD, INK, 6)
    c.restore()


def draw_calendar(c, month="JUNE", day="16", year="1971"):
    rrect(c, -200, -230, 400, 460, 30)
    fs(c, WHITE, INK, 10)
    rrect(c, -200, -230, 400, 120, 30)
    fs(c, RED, INK, 10)
    c.rectangle(-195, -150, 390, 40)
    src(c, RED)
    c.fill()
    _txt(c, month, 70, 0, -146, WHITE)
    for sx in (-1, 1):
        rrect(c, sx * 110 - 14, -262, 28, 64, 12)
        fs(c, hexc("#9AA0AE"), INK, 6)
    _txt(c, day, 200, 0, 110, INK)
    _txt(c, year, 60, 0, 190, hexc("#6A7080"))


def draw_boxes(c):
    """Moving boxes piled up (they moved again and again)."""
    for x, y, w, h, r in ((-170, 80, 300, 220, 0.0), (150, 90, 280, 200, 0.04), (-10, -130, 300, 220, -0.06)):
        c.save()
        c.translate(x, y)
        c.rotate(r)
        rrect(c, -w / 2, -h / 2, w, h, 10)
        fs(c, hexc("#D9A86A"), INK, 9)
        line(c, [(-w / 2 + 10, -h / 2 + 34), (w / 2 - 10, -h / 2 + 34)], hexc("#B98A4E"), 8)
        rrect(c, -30, -h / 2, 60, h, 0)
        src(c, hexc("#C9C3A8", 0.8))
        c.fill()
        c.restore()
    _txt(c, "MOVING", 40, -170, 120, hexc("#7A5222"))


def draw_school(c):
    """Art school: a brick building with a banner."""
    rrect(c, -360, -200, 720, 440, 16)
    fs(c, hexc("#C8553D"), INK, 10)
    for r in range(6):
        for k in range(9):
            x = -340 + k * 80 + (40 if r % 2 else 0)
            if -350 < x < 300:
                rrect(c, x, -180 + r * 70, 70, 30, 4)
                src(c, hexc("#B04530", 0.6))
                c.fill()
    rrect(c, -300, -280, 600, 120, 18)
    fs(c, GOLD, INK, 9)
    _txt(c, "ART SCHOOL", 76, 0, -194, INK)
    rrect(c, -70, 40, 140, 200, 70)
    fs(c, hexc("#4A3020"), INK, 8)
    for sx in (-1, 1):
        rrect(c, sx * 220 - 60, -60, 120, 100, 10)
        fs(c, hexc("#BFE6FF"), INK, 7)


def draw_masks(c):
    """Comedy + tragedy masks (acting)."""
    for sx, happy, col in ((-1, True, GOLD), (1, False, hexc("#7FB8F0"))):
        c.save()
        c.translate(sx * 110, sx * 20)
        c.rotate(sx * 0.18)
        c.move_to(-120, -120)
        c.curve_to(-40, -150, 40, -150, 120, -120)
        c.curve_to(130, 60, 60, 170, 0, 170)
        c.curve_to(-60, 170, -130, 60, -120, -120)
        c.close_path()
        fs(c, col, INK, 9)
        for ex in (-50, 50):
            ellipse(c, ex, -40, 26, 18 if happy else 22, (0.3 if ex < 0 else -0.3) * (1 if happy else -1))
            fs(c, INK, None, 0)
        c.new_path()
        if happy:
            c.arc(0, 40, 56, math.pi * 0.1, math.pi * 0.9)
        else:
            c.arc_negative(0, 110, 56, -math.pi * 0.1, -math.pi * 0.9)
        src(c, INK)
        c.set_line_width(14)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.stroke()
        c.restore()


def draw_notebook(c):
    """Poetry: a notebook with lines of writing and a pen."""
    rrect(c, -220, -270, 440, 540, 20)
    fs(c, WHITE, INK, 10)
    for k in range(8):
        y = -170 + k * 55
        line(c, [(-180, y), (180, y)], hexc("#BFD8F0"), 4)
    line(c, [(-150, -260), (-150, 260)], hexc("#F0A0A0"), 4)
    for k in range(6):  # handwriting squiggles
        y = -185 + k * 55
        c.move_to(-130, y)
        for q in range(8):
            c.line_to(-130 + q * 36 + 18, y - 14 * (q % 2))
        src(c, INK)
        c.set_line_width(5)
        c.stroke()
    _txt(c, "POETRY", 56, 0, -210, RED)
    c.save()
    c.translate(190, 180)
    c.rotate(0.7)
    rrect(c, -20, -180, 40, 220, 12)
    fs(c, hexc("#2F6FD8"), INK, 7)
    c.move_to(-20, 40)
    c.line_to(0, 90)
    c.line_to(20, 40)
    c.close_path()
    fs(c, hexc("#F3D9B0"), INK, 6)
    c.restore()


def draw_ballet_shoes(c):
    for sx in (-1, 1):
        c.save()
        c.translate(sx * 70, 0)
        c.rotate(sx * 0.2)
        ellipse(c, 0, 40, 60, 130)
        fs(c, hexc("#FFB8CC"), INK, 8)
        ellipse(c, 0, 10, 36, 70)
        fs(c, hexc("#F08CAA"), None, 0)
        c.restore()
    for sx in (-1, 1):
        c.move_to(sx * 60, -60)
        c.curve_to(sx * 140, -180, sx * 40, -220, 0, -150)
        src(c, hexc("#FF8FB0"))
        c.set_line_width(10)
        c.stroke()


def draw_palm(c):
    """California: a palm tree and a sunset."""
    circle(c, 0, 120, 230)
    fs(c, hexc("#FF9E3D"), INK, 9)
    c.save()
    circle(c, 0, 120, 222)
    c.clip()
    for k in range(4):
        c.rectangle(-240, 160 + k * 45, 480, 18)
        src(c, hexc("#FF6B5A", 0.7))
        c.fill()
    c.restore()
    c.move_to(-20, 340)
    c.curve_to(-10, 200, 30, 20, 60, -150)
    src(c, INK)
    c.set_line_width(56)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.stroke_preserve()
    src(c, hexc("#8B5A2B"))
    c.set_line_width(36)
    c.stroke()
    for a in (-2.6, -2.0, -1.2, -0.5, 0.2):
        c.save()
        c.translate(60, -160)
        c.rotate(a)
        c.move_to(0, 0)
        c.curve_to(80, -70, 180, -50, 250, 30)
        c.curve_to(170, 0, 90, 10, 0, 0)
        c.close_path()
        fs(c, hexc("#3FA34D"), INK, 8)
        c.restore()


def draw_vinyl(c, label="", col="#E8262B", sub=""):
    circle(c, 0, 0, 250)
    fs(c, hexc("#15151C"), INK, 10)
    for r in (210, 175, 140):
        circle(c, 0, 0, r)
        src(c, hexc("#2A2A34"))
        c.set_line_width(4)
        c.stroke()
    c.new_path()
    c.arc(0, 0, 225, -2.4, -1.7)
    src(c, (1, 1, 1, 0.35))
    c.set_line_width(10)
    c.stroke()
    circle(c, 0, 0, 100)
    fs(c, hexc(col), INK, 6)
    circle(c, 0, 0, 12)
    fs(c, hexc("#15151C"), None, 0)
    if label:
        lines = label.split("|")
        for k, s in enumerate(lines):
            _txt(c, s, 26, 0, -24 + k * 30 - (len(lines) - 1) * 6, WHITE)
    if sub:
        _txt(c, sub, 22, 0, 70, hexc("#FFE9A8"))


def draw_clap(c):
    """Movies: a clapperboard."""
    rrect(c, -230, -60, 460, 290, 18)
    fs(c, hexc("#1E1E26"), INK, 10)
    for k in range(3):
        line(c, [(-200, 20 + k * 70), (200, 20 + k * 70)], hexc("#9AA0AE"), 4)
    _txt(c, "MOVIES", 64, 0, 90, WHITE)
    c.save()
    c.translate(-230, -70)
    c.rotate(-0.28)
    rrect(c, 0, -70, 470, 70, 10)
    fs(c, hexc("#1E1E26"), INK, 9)
    for k in range(6):
        c.move_to(20 + k * 76, -68)
        c.line_to(60 + k * 76, -68)
        c.line_to(30 + k * 76, -2)
        c.line_to(-10 + k * 76, -2)
        c.close_path()
        src(c, WHITE)
        c.fill()
    c.restore()


def draw_camera(c):
    """A press camera with a flash (fame)."""
    rrect(c, -170, -80, 340, 220, 30)
    fs(c, hexc("#2A2E38"), INK, 10)
    rrect(c, -80, -150, 160, 80, 14)
    fs(c, hexc("#3C4250"), INK, 8)
    circle(c, 0, 30, 82)
    fs(c, hexc("#5C6372"), INK, 8)
    circle(c, 0, 30, 50)
    fs(c, hexc("#1A2240"), INK, 6)
    circle(c, 16, 14, 14)
    fs(c, (1, 1, 1, 0.7), None, 0)
    rrect(c, 100, -60, 50, 34, 8)
    fs(c, GOLD, INK, 5)


def draw_studio(c):
    """A New York recording studio: a door with a red ON AIR light and a mic stand."""
    rrect(c, -230, -330, 460, 660, 20)
    fs(c, hexc("#3B3F4C"), INK, 10)
    rrect(c, -170, -230, 340, 560, 10)
    fs(c, hexc("#5A4030"), INK, 9)
    rrect(c, -150, -320, 300, 70, 14)
    fs(c, RED, INK, 8)
    _txt(c, "ON AIR", 52, 0, -267, WHITE)
    _txt(c, "STUDIO", 60, 0, -120, GOLD)
    circle(c, 120, 60, 18)
    fs(c, GOLD, INK, 6)
    rrect(c, -100, -60, 200, 130, 10)
    fs(c, hexc("#9AC8F0"), INK, 7)


def draw_monitor(c, phase=0.0):
    """Heart monitor: green beat line + heart, 'he survives'."""
    rrect(c, -300, -200, 600, 400, 30)
    fs(c, hexc("#1B2230"), INK, 10)
    rrect(c, -260, -160, 520, 280, 16)
    fs(c, hexc("#0D1A16"), None, 0)
    pts = []
    for k in range(60):
        x = -250 + k * 500 / 59
        u = (k / 59 * 3 + phase) % 1.0
        y = 0
        if 0.40 < u < 0.46:
            y = -110 * math.sin((u - 0.40) / 0.06 * math.pi)
        elif 0.46 < u < 0.52:
            y = 60 * math.sin((u - 0.46) / 0.06 * math.pi)
        pts.append((x, y - 10))
    line(c, pts, hexc("#3DFF8A"), 8)
    c.save()
    c.translate(220, 160)
    draw_heart(c, 30, "#FF4F7B")
    c.restore()


def draw_chart(c):
    """Album chart, #1 = Me Against the World (plain text, no chart logo)."""
    rrect(c, -330, -330, 660, 660, 30)
    fs(c, WHITE, INK, 10)
    rrect(c, -330, -330, 660, 120, 30)
    fs(c, hexc("#1E1E26"), INK, 10)
    c.rectangle(-325, -250, 650, 40)
    src(c, hexc("#1E1E26"))
    c.fill()
    _txt(c, "ALBUM CHART", 64, 0, -250, WHITE)
    rows = [("1", "ME AGAINST THE WORLD", "2PAC"), ("2", "...", ""), ("3", "...", ""), ("4", "...", "")]
    for k, (n, a, b) in enumerate(rows):
        y = -170 + k * 120
        if k == 0:
            rrect(c, -310, y - 10, 620, 110, 16)
            fs(c, GOLD, INK, 7)
        _txt(c, n, 80 if k == 0 else 60, -250, y + 78, RED if k == 0 else hexc("#9AA0AE"))
        _font(c, 40 if k == 0 else 34)
        c.move_to(-190, y + 50)
        src(c, INK if k == 0 else hexc("#B8BDC8"))
        c.show_text(a)
        if b:
            _font(c, 30)
            c.move_to(-190, y + 86)
            src(c, hexc("#7A2E05"))
            c.show_text(b)


def draw_cash(c):
    """A tall stack of cash with the bail amount."""
    for k in range(7):
        y = 200 - k * 56
        rrect(c, -230, y, 460, 60, 10)
        fs(c, hexc("#7FCB6A"), INK, 7)
        rrect(c, -40, y, 80, 60, 0)
        src(c, hexc("#E8E0B0"))
        c.fill()
    rrect(c, -300, -330, 600, 140, 26)
    fs(c, WHITE, INK, 9)
    _txt(c, "$1,400,000", 96, 0, -228, hexc("#2E7A2E"))


def draw_sign(c, txt="DEATH ROW"):
    """A plain dark sign plate with chains (text only)."""
    for sx in (-1, 1):
        for k in range(5):
            ellipse(c, sx * 220, -300 + k * 34, 12, 18)
            src(c, hexc("#8E96A6"))
            c.set_line_width(7)
            c.stroke()
    rrect(c, -340, -140, 680, 280, 30)
    fs(c, hexc("#14141C"), INK, 10)
    rrect(c, -310, -110, 620, 220, 18)
    src(c, hexc("#8E96A6"))
    c.set_line_width(6)
    c.stroke()
    _txt(c, txt, 104, 0, 38, WHITE, hexc("#5C6372"), 10)


def draw_double(c):
    """'All Eyez on Me': two discs side by side (a DOUBLE album) + a sleeve with the title."""
    for sx in (-1, 1):
        c.save()
        c.translate(sx * 130, -90)
        c.scale(0.8, 0.8)
        draw_vinyl(c, "DISC|1" if sx < 0 else "DISC|2", "#E0A10E")
        c.restore()
    rrect(c, -320, 60, 640, 260, 20)
    fs(c, hexc("#1E1E26"), INK, 10)
    _txt(c, "ALL EYEZ ON ME", 70, 0, 170, GOLD)
    _txt(c, "2 DISCS", 52, 0, 260, WHITE)


def draw_globe(c):
    circle(c, 0, 0, 260)
    fs(c, hexc("#3D8FE0"), INK, 10)
    c.save()
    circle(c, 0, 0, 254)
    c.clip()
    for (x, y, rx, ry, r) in ((-90, -80, 110, 70, 0.4), (110, 40, 90, 120, -0.3), (-60, 140, 80, 50, 0.1)):
        ellipse(c, x, y, rx, ry, r)
        fs(c, hexc("#59C26A"), INK, 6)
    c.restore()
    c.new_path()
    c.arc(-80, -90, 140, math.pi * 1.05, math.pi * 1.4)
    src(c, (1, 1, 1, 0.45))
    c.set_line_width(14)
    c.stroke()


def draw_neon(c, on=1.0):
    """'LAS VEGAS' marquee with bulbs and stars (generic, not the real sign)."""
    rrect(c, -380, -200, 760, 400, 50)
    fs(c, hexc("#1A1030"), INK, 10)
    for k in range(28):  # bulbs around
        a = k / 28
        if a < 0.25:
            x, y = -340 + a / 0.25 * 680, -170
        elif a < 0.5:
            x, y = 350, -170 + (a - 0.25) / 0.25 * 340
        elif a < 0.75:
            x, y = 340 - (a - 0.5) / 0.25 * 680, 170
        else:
            x, y = -350, 170 - (a - 0.75) / 0.25 * 340
        lit = (k % 2 == 0) == (on > 0.5)
        circle(c, x, y, 14)
        fs(c, GOLD if lit else hexc("#6A5A20"), INK, 4)
    _txt(c, "LAS VEGAS", 130, 0, 40, hexc("#FF5FD2"), hexc("#7A1060"), 12)
    for sx in (-1, 1):
        _star(c, sx * 250, 110, 34)
        fs(c, hexc("#7FE8FF"), INK, 5)
    _txt(c, "NEVADA", 40, 0, 120, hexc("#7FE8FF"))


def draw_light(c, state="green"):
    """Traffic light; state: green, yellow, red."""
    rrect(c, -110, -330, 220, 620, 40)
    fs(c, hexc("#22242C"), INK, 10)
    for k, (name, on, off) in enumerate((("red", "#FF3B30", "#5A1A18"), ("yellow", "#FFD23F", "#5A4A18"),
                                         ("green", "#3DDC6A", "#18402A"))):
        y = -190 + k * 190
        if name == state:
            circle(c, 0, y, 112)
            src(c, hexc(on, 0.35))
            c.fill()
        circle(c, 0, y, 72)
        fs(c, hexc(on if name == state else off), INK, 7)
        if name == state:
            circle(c, -22, y - 22, 16)
            src(c, (1, 1, 1, 0.6))
            c.fill()
    line(c, [(0, 290), (0, 470)], INK, 46)
    line(c, [(0, 290), (0, 470)], hexc("#3A3C46"), 30)


def draw_car(c, col="#F4F4F0", dark=False, lights=True):
    """Side view of a big old sedan (generic). col: body; lights: headlights glowing to the left."""
    body = hexc(col)
    if lights:
        c.move_to(-420, -10)
        c.line_to(-760, -90)
        c.line_to(-760, 90)
        c.close_path()
        g = cairo.LinearGradient(-420, 0, -760, 0)
        g.add_color_stop_rgba(0, 1, 0.97, 0.7, 0.75)
        g.add_color_stop_rgba(1, 1, 0.97, 0.7, 0.0)
        c.set_source(g)
        c.fill()
    c.move_to(-430, 40)
    c.line_to(-420, -40)
    c.line_to(-200, -60)
    c.line_to(-120, -150)
    c.line_to(170, -150)
    c.line_to(260, -60)
    c.line_to(430, -50)
    c.line_to(440, 50)
    c.close_path()
    fs(c, body, INK, 10)
    for x0, x1 in ((-100, 20), (40, 160)):  # windows (dark: you can't see in)
        c.move_to(x0, -132)
        c.line_to(x1, -132)
        c.line_to(x1 + (70 if x1 > 100 else 0), -66)
        c.line_to(x0 - (60 if x0 < 0 else 0), -66)
        c.close_path()
        fs(c, hexc("#1A2030"), INK, 6)
    line(c, [(-410, -6), (430, 0)], hexc("#B8BDC8") if not dark else hexc("#3A3C46"), 6)
    for x in (-270, 280):
        circle(c, x, 52, 74)
        fs(c, hexc("#1A1A22"), INK, 8)
        circle(c, x, 52, 34)
        fs(c, hexc("#B8BDC8"), INK, 5)
    rrect(c, -436, -30, 30, 30, 8)
    fs(c, hexc("#FFF4B0"), INK, 5)


def draw_candle(c, flick=0.0):
    """A memorial: candle + roses."""
    c.move_to(0, -250 + 10 * flick)
    c.curve_to(40, -200, 34, -160, 0, -150)
    c.curve_to(-34, -160, -40, -200, 0, -250 + 10 * flick)
    fs(c, hexc("#FFB52E"), INK, 6)
    ellipse(c, 0, -180, 12, 22)
    fs(c, hexc("#FFF2A8"), None, 0)
    rrect(c, -60, -150, 120, 330, 14)
    fs(c, hexc("#F4EEDC"), INK, 9)
    for sx in (-1, 1):
        c.save()
        c.translate(sx * 160, 140)
        c.rotate(sx * 0.3)
        line(c, [(0, 0), (0, 160)], hexc("#2E7A2E"), 14)
        circle(c, 0, 0, 52)
        fs(c, hexc("#C4161C"), INK, 7)
        c.new_path()
        c.arc(0, 0, 28, 0.3, 4.6)
        src(c, hexc("#8E0E12"))
        c.set_line_width(8)
        c.stroke()
        c.restore()


def draw_frame(c, mood="smile"):
    """A framed portrait of him (for the memorial)."""
    rrect(c, -230, -290, 460, 580, 20)
    fs(c, GOLD, INK, 10)
    rrect(c, -190, -250, 380, 500, 10)
    fs(c, hexc("#2A2E38"), INK, 7)
    c.save()
    rrect(c, -190, -250, 380, 500, 10)
    c.clip()
    c.translate(0, -20)
    c.scale(0.62, 0.62)
    draw_pac(c, mood, "tank", "idle", "bandana")
    c.restore()
    rrect(c, -150, 200, 300, 70, 10)
    fs(c, hexc("#1E1E26"), INK, 6)
    _txt(c, "1971 - 1996", 44, 0, 250, GOLD)


def draw_stack(c, n=5, label="ALIVE", col="#9AA0AE"):
    """A pile of n records seen edge-on, a label plate under it."""
    for k in range(n):
        y = 160 - k * 52
        rrect(c, -170, y, 340, 44, 22)
        fs(c, hexc("#15151C") if k % 2 else hexc("#22222C"), INK, 6)
        rrect(c, -40, y + 8, 80, 28, 10)
        fs(c, hexc(col), None, 0)
    rrect(c, -170, 230, 340, 100, 18)
    fs(c, WHITE, INK, 8)
    _txt(c, label, 54, 0, 298, INK)


def draw_bulb(c, on=1.0):
    """Light bulb with spark rays (spark the brain)."""
    if on > 0:
        for k in range(10):
            a = k / 10 * 2 * math.pi
            line(c, [(math.cos(a) * 200, -60 + math.sin(a) * 200), (math.cos(a) * 260, -60 + math.sin(a) * 260)],
                 hexc("#FFD23F", on), 16)
        circle(c, 0, -60, 190)
        src(c, hexc("#FFE97A", 0.35 * on))
        c.fill()
    circle(c, 0, -60, 150)
    fs(c, hexc("#FFF2A8") if on > 0.5 else hexc("#E8E4D0"), INK, 10)
    c.move_to(-40, 20)
    c.curve_to(-50, -60, 50, -60, 40, 20)
    src(c, hexc("#E0A10E"))
    c.set_line_width(8)
    c.stroke()
    rrect(c, -70, 80, 140, 110, 16)
    fs(c, hexc("#9AA0AE"), INK, 8)
    for k in range(3):
        line(c, [(-66, 108 + k * 28), (66, 108 + k * 28)], INK, 5)


def draw_head_silhouette(c, lit=False):
    """A young listener (the 'brain' he sparks): a simple head with a glow when lit."""
    if lit:
        circle(c, 0, -10, 170)
        src(c, hexc("#FFE97A", 0.45))
        c.fill()
    ellipse(c, 0, 0, 120, 130)
    fs(c, hexc("#3C4250"), INK, 9)
    rrect(c, -150, 120, 300, 120, 50)
    fs(c, hexc("#3C4250"), INK, 9)
    if lit:
        _star(c, 0, -10, 48)
        fs(c, GOLD, INK, 6)


def draw_counter5(c, n=5):
    """Big hit counter: n marks out of five + the number."""
    rrect(c, -330, -150, 660, 300, 40)
    fs(c, hexc("#14141C"), INK, 10)
    for k in range(5):
        x = -250 + k * 90
        rrect(c, x - 26, -110, 52, 140, 14)
        fs(c, RED if k < n else hexc("#3A3C46"), INK, 6)
    _txt(c, str(n), 170, 230, 70, WHITE, RED, 12)


def draw_pin(c, txt="NYC"):
    """Map pin with a city name."""
    c.move_to(0, 120)
    c.curve_to(-110, -10, -110, -150, 0, -150)
    c.curve_to(110, -150, 110, -10, 0, 120)
    c.close_path()
    fs(c, RED, INK, 9)
    circle(c, 0, -70, 40)
    fs(c, WHITE, INK, 6)
    rrect(c, -150, 140, 300, 90, 20)
    fs(c, WHITE, INK, 7)
    _txt(c, txt, 60, 0, 205, INK)


def draw_behind_bars(c, person, off=0.0, s=0.95):
    """A person with prison bars in front of them; off moves the bars up (negative) / in from the top."""
    c.save()
    person(c)
    c.restore()
    c.save()
    c.translate(0, off)
    c.scale(s, s)
    draw_bars(c)
    c.restore()


def draw_block(c):
    """The gavel's sound block."""
    ellipse(c, 0, 20, 170, 50)
    fs(c, hexc("#6E4524"), INK, 9)
    ellipse(c, 0, 0, 170, 50)
    fs(c, hexc("#A86C34"), INK, 9)
