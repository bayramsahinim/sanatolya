"""Our own drawings for the GPT-6.3 Astra short (no OpenAI / Rockstar artwork): a chat prompt box, an Enter
key, a browser window with a little home-made open-world city, a friendly AI robot, eye / ear / replay icons,
a video timeline with scissors, a 3X battery, token coins, a "no free plan" padlock, the AI evolution stairs
and a robot film camera. Every draw function is centred on (0, 0) for jeans_pocket.art.sticker()."""
import math

import cairo

from cinecode.core import circle, ellipse, fs, hexc, line, poly, rrect, src
from episodes.jeans_pocket.art import INK2, WHITE, _font

INK = INK2
TEAL = hexc("#10A37F")
SKY = hexc("#7FD3FF")
PINK = hexc("#FF5FA2")
YEL = hexc("#FFD23F")
RED = hexc("#FF4B3E")
PURP = hexc("#8B5CF6")
GREY = hexc("#E9EDF3")


def _text(c, txt, size, x, y, col=INK, anchor="c"):
    _font(c, size)
    e = c.text_extents(txt)
    dx = {"c": -e.x_advance / 2, "l": 0, "r": -e.x_advance}[anchor]
    c.move_to(x + dx, y + e.height / 2 if anchor else y)
    src(c, col)
    c.show_text(txt)
    return e.x_advance


def _grad(c, y0, y1, top, bot):
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgb(0, *top[:3])
    g.add_color_stop_rgb(1, *bot[:3])
    c.set_source(g)


# ------------------------------------------------------------------ prompt box + enter key
PROMPT = "make me a GTA game"


def draw_prompt(c, n=None, cursor=True, glow=False):
    """Rounded chat input box, `n` letters of PROMPT typed, blinking caret, send button. ~ 960 x 190."""
    txt = PROMPT if n is None else PROMPT[:n]
    if glow:
        for k in range(6, 0, -1):
            rrect(c, -480 - k * 7, -95 - k * 7, 960 + k * 14, 190 + k * 14, 95 + k * 7)
            src(c, (0.06, 0.64, 0.5, 0.05))
            c.fill()
    rrect(c, -480, -95, 960, 190, 95)
    fs(c, WHITE, INK, 8)
    # little "+" on the left
    circle(c, -400, 0, 38)
    fs(c, GREY, INK, 5)
    line(c, [(-418, 0), (-382, 0)], INK, 6)
    line(c, [(-400, -18), (-400, 18)], INK, 6)
    _font(c, 56)  # shrink long prompts so the full sentence always ends before the send button
    full = c.text_extents(PROMPT).x_advance if PROMPT else 1
    fsz = 56 * min(1.0, 650 / max(1.0, full))
    _font(c, fsz)
    w = c.text_extents(txt).x_advance if txt else 0
    if txt:
        _text(c, txt, fsz, -340, 0, INK, "l")
    if cursor:
        rrect(c, -340 + w + 8, -34, 9, 68, 4)
        src(c, TEAL)
        c.fill()
    # send button
    circle(c, 400, 0, 56)
    fs(c, INK if txt else hexc("#B9C0CC"), INK, 5)
    line(c, [(400, 26), (400, -24)], WHITE, 11)
    line(c, [(378, -2), (400, -26), (422, -2)], WHITE, 11)


def draw_enter(c, down=False):
    """Big Enter key, optionally pressed down. ~ 420 x 300."""
    dy = 18 if down else 0
    rrect(c, -200, -120, 400, 250, 40)
    fs(c, hexc("#8E97A8"), INK, 8)
    rrect(c, -180, -140 + dy, 360, 220, 34)
    _grad(c, -140, 80, hexc("#FFFFFF"), hexc("#D3D9E2"))
    c.fill_preserve()
    src(c, INK)
    c.set_line_width(7)
    c.stroke()
    _text(c, "ENTER", 70, 10, -50 + dy)
    line(c, [(90, 0 + dy), (90, 30 + dy), (-70, 30 + dy)], INK, 11)
    poly(c, [(-95, 30 + dy), (-62, 8 + dy), (-62, 52 + dy)])
    fs(c, INK, INK, 3)


# ------------------------------------------------------------------ game window with a mini city
def _browser(c, w, h, title=""):
    rrect(c, -w / 2, -h / 2, w, h, 34)
    fs(c, WHITE, INK, 8)
    rrect(c, -w / 2, -h / 2, w, 78, 34)
    src(c, GREY)
    c.fill()
    c.rectangle(-w / 2, -h / 2 + 50, w, 28)
    src(c, GREY)
    c.fill()
    line(c, [(-w / 2, -h / 2 + 78), (w / 2, -h / 2 + 78)], INK, 6)
    for k, col in enumerate(("#FF5F57", "#FEBC2E", "#28C840")):
        circle(c, -w / 2 + 44 + k * 42, -h / 2 + 39, 13)
        fs(c, hexc(col), INK, 3)
    rrect(c, -w / 2 + 180, -h / 2 + 18, w - 230, 42, 21)
    fs(c, WHITE, INK, 4)
    if title:
        _text(c, title, 30, -w / 2 + 205, -h / 2 + 39, hexc("#5A6273"), "l")
    rrect(c, -w / 2, -h / 2, w, h, 34)
    src(c, INK)
    c.set_line_width(8)
    c.stroke()


def _building(c, x, base, w, h, col, rows=None):
    c.rectangle(x, base - h, w, h)
    fs(c, col, INK, 5)
    # roof lip
    c.rectangle(x - 6, base - h - 14, w + 12, 16)
    fs(c, hexc("#2E3447"), INK, 4)
    win = hexc("#FFE89A")
    cols = max(1, int(w // 34))
    rows = rows or max(1, int((h - 30) // 46))
    for j in range(rows):
        for i in range(cols):
            wx = x + 12 + i * (w - 24) / cols
            wy = base - h + 16 + j * 46
            c.rectangle(wx, wy, (w - 24) / cols - 10, 26)
            src(c, win if (i * 3 + j) % 4 else hexc("#7FB9E8"))
            c.fill()


def _palm(c, x, base, h):
    c.save()
    c.translate(x, base)
    c.move_to(-8, 0)
    c.curve_to(-6, -h * 0.5, 10, -h * 0.8, 14, -h)
    c.line_to(26, -h)
    c.curve_to(20, -h * 0.8, 8, -h * 0.5, 10, 0)
    c.close_path()
    fs(c, hexc("#9A6B3F"), INK, 4)
    for a in (-2.6, -2.0, -1.2, -0.5, 0.1):
        c.save()
        c.translate(20, -h)
        c.rotate(a)
        ellipse(c, 46, 0, 50, 14, 0.25)
        fs(c, hexc("#2DBE60"), INK, 4)
        c.restore()
    c.restore()


def _car(c, x, y, col=RED, s=1.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    rrect(c, -70, -30, 140, 40, 14)
    fs(c, col, INK, 5)
    rrect(c, -38, -58, 76, 34, 12)
    fs(c, col, INK, 5)
    rrect(c, -30, -52, 28, 22, 5)
    fs(c, SKY, INK, 3)
    rrect(c, 4, -52, 28, 22, 5)
    fs(c, SKY, INK, 3)
    for wx in (-42, 42):
        circle(c, wx, 12, 17)
        fs(c, INK, INK, 3)
        circle(c, wx, 12, 7)
        fs(c, GREY, None)
    c.restore()


def _dude(c, x, y, s=1.0):
    """Tiny player character with a big arrow marker above him."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    line(c, [(-8, -10), (-12, 22)], INK, 8)
    line(c, [(8, -10), (12, 22)], INK, 8)
    rrect(c, -16, -46, 32, 40, 10)
    fs(c, TEAL, INK, 4)
    circle(c, 0, -60, 15)
    fs(c, hexc("#F2C29B"), INK, 4)
    poly(c, [(-16, -112), (16, -112), (0, -88)])
    fs(c, YEL, INK, 4)
    c.restore()


def draw_city(c, w=720, h=520, car_x=0.0, stars=0):
    """Sunset open-world city: skyline, palm trees, road, a car and our little player. Our own drawing."""
    c.save()
    rrect(c, -w / 2, -h / 2, w, h, 20)
    c.clip()
    _grad(c, -h / 2, h / 2, hexc("#FF8A5B"), hexc("#FFD36E"))
    c.paint()
    circle(c, w * 0.22, -h * 0.12, 70)
    src(c, hexc("#FFF1B8"))
    c.fill()
    base = h * 0.22
    rng = [(-0.5, 0.15, 0.55, "#5B4B8A"), (-0.36, 0.12, 0.8, "#3E5C9A"), (-0.25, 0.16, 0.45, "#7A4C9C"),
           (-0.08, 0.11, 0.95, "#2F4B7C"), (0.05, 0.15, 0.6, "#5A4FA0"), (0.21, 0.12, 0.72, "#3E5C9A"),
           (0.34, 0.17, 0.5, "#7A4C9C")]
    for (fx, fw, fh, col) in rng:
        _building(c, fx * w, base, fw * w, fh * h * 0.62, hexc(col))
    _palm(c, -w * 0.42, base + 6, 170)
    _palm(c, w * 0.40, base + 6, 150)
    # road
    c.rectangle(-w / 2, base, w, h / 2 - base)
    fs(c, hexc("#3B3F4C"), INK, 5)
    for k in range(-4, 5):
        c.rectangle(k * 110 - 30, base + (h / 2 - base) / 2 - 5, 60, 10)
        src(c, YEL)
        c.fill()
    _car(c, -w * 0.1 + car_x, base + 75, RED, 1.15)
    _dude(c, w * 0.3, base + 72, 1.0)
    c.restore()
    rrect(c, -w / 2, -h / 2, w, h, 20)
    src(c, INK)
    c.set_line_width(6)
    c.stroke()
    # wanted stars HUD
    for k in range(stars):
        _star(c, w / 2 - 40 - k * 58, -h / 2 + 42, 24, YEL)


def _star(c, x, y, r, col):
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.45
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    poly(c, pts)
    fs(c, col, INK, 4)


def draw_game_window(c, car_x=0.0, stars=3, play=False):
    """Browser window showing the home-made city game. ~ 820 x 700."""
    _browser(c, 820, 700, "my-game.html")
    c.save()
    c.translate(0, 40)
    draw_city(c, 760, 580, car_x, stars)
    c.restore()
    if play:
        circle(c, 0, 40, 90)
        fs(c, (1, 1, 1, 0.85), INK, 7)
        poly(c, [(-28, -2), (-28, 82), (45, 40)])
        fs(c, TEAL, INK, 5)


# ------------------------------------------------------------------ the AI robot
def draw_robot(c, mood="happy", arm=0.0, sparkle=True):
    """Friendly round AI robot with a screen face. mood: happy, wow, wink, sly, oops, film. ~ 460 x 620."""
    # antenna
    line(c, [(0, -250), (0, -300)], INK, 9)
    if sparkle:
        _star(c, 0, -318, 30, YEL)
    else:
        circle(c, 0, -312, 20)
        fs(c, PINK, INK, 5)
    # body
    rrect(c, -150, 40, 300, 230, 70)
    _grad(c, 40, 270, hexc("#FFFFFF"), hexc("#C9D3E0"))
    c.fill_preserve()
    src(c, INK)
    c.set_line_width(8)
    c.stroke()
    circle(c, 0, 150, 42)
    fs(c, TEAL, INK, 6)
    _star(c, 0, 150, 22, WHITE)
    # arms (left fixed, right raised by `arm`)
    for side in (-1, 1):
        c.save()
        c.translate(side * 150, 100)
        c.rotate(side * (0.5 - (arm * 2.2 if side == 1 else 0)))
        rrect(c, -22, 0, 44, 140, 22)
        fs(c, hexc("#DCE3EC"), INK, 6)
        circle(c, 0, 150, 34)
        fs(c, TEAL, INK, 6)
        c.restore()
    # head
    rrect(c, -200, -260, 400, 310, 110)
    _grad(c, -260, 50, hexc("#FFFFFF"), hexc("#D3DCE8"))
    c.fill_preserve()
    src(c, INK)
    c.set_line_width(9)
    c.stroke()
    for side in (-1, 1):
        rrect(c, side * 214 - 22, -150, 44, 110, 20)
        fs(c, TEAL, INK, 6)
    # face screen
    rrect(c, -158, -215, 316, 220, 80)
    fs(c, hexc("#1C2433"), INK, 6)
    eye = hexc("#5FF2C8")
    if mood == "wow":
        for sx in (-62, 62):
            circle(c, sx, -125, 34)
            fs(c, eye, None)
            circle(c, sx + 8, -134, 11)
            fs(c, WHITE, None)
        ellipse(c, 0, -55, 30, 24)
        fs(c, eye, None)
    elif mood == "wink":
        circle(c, -62, -125, 28)
        fs(c, eye, None)
        line(c, [(36, -125), (90, -125)], eye, 14)
        c.arc(0, -85, 52, 0.2, math.pi - 0.2)
        src(c, eye)
        c.set_line_width(13)
        c.stroke()
    elif mood == "sly":
        for sx in (-62, 62):
            c.save()
            ellipse(c, sx, -118, 32, 16)
            fs(c, eye, None)
            c.restore()
        line(c, [(-40, -60), (10, -52), (50, -70)], eye, 12)
    elif mood == "oops":
        for sx in (-62, 62):
            line(c, [(sx - 24, -150), (sx + 24, -102)], RED, 13)
            line(c, [(sx + 24, -150), (sx - 24, -102)], RED, 13)
        c.move_to(-50, -48)
        c.curve_to(-25, -70, 0, -30, 25, -60)
        c.curve_to(35, -70, 45, -55, 50, -55)
        src(c, RED)
        c.set_line_width(11)
        c.stroke()
    else:  # happy / film
        for sx in (-62, 62):
            c.save()
            c.arc(sx, -110, 30, math.pi + 0.15, -0.15)
            src(c, eye)
            c.set_line_width(15)
            c.stroke()
            c.restore()
        c.arc(0, -85, 52, 0.25, math.pi - 0.25)
        src(c, eye)
        c.set_line_width(13)
        c.stroke()
    # cheeks
    for sx in (-110, 110):
        ellipse(c, sx, -70, 20, 12)
        src(c, (1, 0.4, 0.6, 0.55))
        c.fill()
    if mood == "film":
        _camera(c, 250, 60, 0.85)


def _camera(c, x, y, s):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    for rx in (-50, 40):
        circle(c, rx, -110, 52)
        fs(c, hexc("#2E3447"), INK, 6)
        circle(c, rx, -110, 16)
        fs(c, GREY, INK, 4)
    rrect(c, -110, -60, 200, 130, 18)
    fs(c, hexc("#3C4358"), INK, 7)
    poly(c, [(90, -20), (160, -55), (160, 55), (90, 25)])
    fs(c, hexc("#3C4358"), INK, 7)
    circle(c, -70, -30, 12)
    fs(c, RED, INK, 3)
    c.restore()


# ------------------------------------------------------------------ icons
def draw_eye(c):
    """Big cartoon eye (sees the motion). ~ 420 x 260."""
    c.move_to(-200, 0)
    c.curve_to(-110, -150, 110, -150, 200, 0)
    c.curve_to(110, 150, -110, 150, -200, 0)
    c.close_path()
    fs(c, WHITE, INK, 9)
    circle(c, 0, 0, 82)
    fs(c, hexc("#2F80ED"), INK, 6)
    circle(c, 0, 0, 40)
    fs(c, INK, None)
    circle(c, 22, -24, 16)
    fs(c, WHITE, None)
    for k in range(5):
        a = -2.4 + k * 0.42
        line(c, [(math.cos(a) * 150, math.sin(a) * 120 - 10), (math.cos(a) * 185, math.sin(a) * 150 - 18)], INK, 8)


def draw_ear(c):
    """Cartoon ear with sound waves (hears the sound). ~ 420 x 380."""
    c.move_to(-60, 150)
    c.curve_to(-150, 120, -150, -170, 10, -170)
    c.curve_to(150, -170, 150, -30, 60, 30)
    c.curve_to(20, 60, 30, 130, -60, 150)
    c.close_path()
    fs(c, hexc("#F2C29B"), INK, 9)
    c.move_to(-50, 40)
    c.curve_to(-80, -60, -30, -110, 30, -100)
    c.curve_to(80, -90, 70, -30, 30, -10)
    src(c, INK)
    c.set_line_width(8)
    c.stroke()
    for k in range(3):
        c.arc(150, -40, 50 + k * 42, -0.7, 0.7)
        src(c, TEAL)
        c.set_line_width(12)
        c.stroke()


def draw_replay(c):
    """Instant replay: circular arrow round a play triangle + "REPLAY" banner. ~ 420 x 460."""
    c.arc(0, 0, 150, -math.pi * 0.35, math.pi * 1.45)
    src(c, INK)
    c.set_line_width(56)
    c.stroke()
    c.arc(0, 0, 150, -math.pi * 0.35, math.pi * 1.45)
    src(c, YEL)
    c.set_line_width(38)
    c.stroke()
    a = -math.pi * 0.35
    ax, ay = 150 * math.cos(a), 150 * math.sin(a)
    poly(c, [(ax - 55, ay - 30), (ax + 50, ay - 30), (ax, ay + 45)])
    c.save()
    c.translate(0, 0)
    c.restore()
    fs(c, YEL, INK, 7)
    poly(c, [(-40, -60), (-40, 60), (65, 0)])
    fs(c, RED, INK, 7)
    rrect(c, -170, 160, 340, 90, 26)
    fs(c, RED, INK, 7)
    _text(c, "REPLAY", 64, 0, 205, WHITE)


def draw_editor(c, cut=0.0):
    """Video timeline with clips, a playhead and scissors snipping. ~ 760 x 380."""
    rrect(c, -380, -150, 760, 300, 30)
    fs(c, hexc("#2A3142"), INK, 8)
    cols = ("#FF5FA2", "#FFD23F", "#5FD0FF", "#7BE07B", "#B48BFF")
    x = -350
    for k, wd in enumerate((150, 110, 170, 120, 140)):
        rrect(c, x, -110, wd - 10, 90, 14)
        fs(c, hexc(cols[k]), INK, 5)
        # film holes
        for j in range(int(wd // 30)):
            c.rectangle(x + 8 + j * 30, -104, 12, 10)
            src(c, (0, 0, 0, 0.25))
            c.fill()
        x += wd
    # audio wave
    for k in range(60):
        hx = -350 + k * 11.5
        hh = 14 + 28 * abs(math.sin(k * 0.55) * math.cos(k * 0.17))
        line(c, [(hx, 50 - hh), (hx, 50 + hh)], TEAL, 6)
    # playhead
    line(c, [(60, -140), (60, 140)], RED, 8)
    poly(c, [(40, -150), (80, -150), (60, -122)])
    fs(c, RED, INK, 4)
    # scissors
    c.save()
    c.translate(250, 150)
    c.rotate(-0.75)
    c.scale(1.5, 1.5)
    op = 0.35 * (1 - cut) + 0.05
    for sgn in (-1, 1):
        c.save()
        c.rotate(sgn * op)
        poly(c, [(-10, -16), (175, -2 * sgn), (175, 2 * sgn), (-10, 16)])
        fs(c, GREY, INK, 5)
        line(c, [(-10, 0), (-40, 0)], INK, 12)
        ellipse(c, -78, 0, 42, 28)
        fs(c, RED, INK, 7)
        ellipse(c, -78, 0, 22, 12)
        fs(c, hexc("#2A3142"), INK, 4)
        c.restore()
    circle(c, 0, 0, 9)
    fs(c, INK, None)
    c.restore()


def draw_battery(c, fill=1.0, label="3X"):
    """Fat battery / usage meter with a big label. ~ 560 x 300."""
    rrect(c, -260, -130, 500, 260, 44)
    fs(c, WHITE, INK, 10)
    rrect(c, 240, -55, 40, 110, 14)
    fs(c, INK, INK, 4)
    for k in range(3):
        if fill * 3 > k + 0.02:
            rrect(c, -232 + k * 156, -102, 146, 204, 22)
            fs(c, hexc("#2DD36F"), INK, 6)
    if label:
        c.save()
        c.rotate(-0.08)
        _font(c, 170)
        e = c.text_extents(label)
        c.move_to(-e.x_advance / 2 - 10, e.height / 2)
        c.text_path(label)
        src(c, INK)
        c.set_line_width(26)
        c.stroke_preserve()
        src(c, YEL)
        c.fill()
        c.restore()


def draw_token(c, txt="T"):
    """One gold token coin. ~ 220 x 220."""
    circle(c, 0, 0, 100)
    fs(c, hexc("#F2A900"), INK, 8)
    circle(c, 0, 0, 76)
    fs(c, YEL, hexc("#C98700"), 6)
    _text(c, txt, 100, 0, 0, hexc("#B76E00"))


def draw_tokens(c, less=True):
    """Pile of token coins with a green "less" arrow. ~ 520 x 420."""
    for (x, y) in ((-120, 90), (60, 100), (-30, -10), (150, -20)):
        c.save()
        c.translate(x, y)
        draw_token(c)
        c.restore()
    if less:
        c.save()
        c.translate(-200, -110)
        poly(c, [(-34, -90), (34, -90), (34, 10), (70, 10), (0, 90), (-70, 10), (-34, 10)])
        fs(c, hexc("#2DD36F"), INK, 7)
        c.restore()


def draw_lock(c, txt="FREE"):
    """Padlock with a crossed-out FREE tag (no free plan). ~ 460 x 520."""
    c.arc(0, -90, 110, math.pi, 0)
    src(c, INK)
    c.set_line_width(58)
    c.stroke()
    c.arc(0, -90, 110, math.pi, 0)
    src(c, hexc("#AEB7C6"))
    c.set_line_width(36)
    c.stroke()
    rrect(c, -170, -90, 340, 270, 40)
    _grad(c, -90, 180, hexc("#FFD23F"), hexc("#F29E00"))
    c.fill_preserve()
    src(c, INK)
    c.set_line_width(10)
    c.stroke()
    circle(c, 0, 10, 34)
    fs(c, INK, None)
    poly(c, [(-16, 20), (16, 20), (22, 100), (-22, 100)])
    fs(c, INK, None)
    if txt:
        c.save()
        c.translate(40, 210)
        c.rotate(-0.12)
        rrect(c, -150, -50, 300, 100, 22)
        fs(c, WHITE, INK, 7)
        _text(c, txt, 70, 0, 0, INK)
        line(c, [(-140, 30), (140, -30)], RED, 16)
        c.restore()


def draw_bug(c):
    """Little cartoon bug (it still messes up). ~ 300 x 300."""
    for k in range(3):
        for sgn in (-1, 1):
            y = -30 + k * 45
            line(c, [(sgn * 40, y), (sgn * 110, y - 30 + k * 30), (sgn * 130, y + 10 + k * 10)], INK, 9)
    ellipse(c, 0, 20, 85, 105)
    fs(c, RED, INK, 8)
    line(c, [(0, -80), (0, 120)], INK, 6)
    for (x, y) in ((-40, 0), (40, 10), (-30, 70), (35, 75)):
        circle(c, x, y, 16)
        fs(c, INK, None)
    circle(c, 0, -95, 48)
    fs(c, INK, INK, 5)
    for sgn in (-1, 1):
        circle(c, sgn * 18, -100, 13)
        fs(c, WHITE, None)
        circle(c, sgn * 18 + 3, -98, 6)
        fs(c, INK, None)
        line(c, [(sgn * 20, -138), (sgn * 50, -180)], INK, 7)
        circle(c, sgn * 52, -184, 10)
        fs(c, RED, INK, 4)


# ------------------------------------------------------------------ evolution stairs
def _icon_text(c):
    rrect(c, -70, -60, 140, 120, 20)
    fs(c, WHITE, INK, 6)
    _text(c, "Aa", 70, 0, 0, INK)


def _icon_pic(c):
    rrect(c, -70, -60, 140, 120, 16)
    fs(c, SKY, INK, 6)
    poly(c, [(-60, 50), (-15, -10), (20, 30), (40, 10), (62, 50)])
    fs(c, hexc("#2DBE60"), INK, 4)
    circle(c, 35, -28, 16)
    fs(c, YEL, INK, 4)


def _icon_vid(c):
    rrect(c, -70, -60, 140, 120, 16)
    fs(c, hexc("#2A3142"), INK, 6)
    poly(c, [(-22, -32), (-22, 32), (34, 0)])
    fs(c, RED, INK, 4)


def _icon_game(c):
    c.move_to(-60, -30)
    c.curve_to(-90, -30, -110, 60, -70, 60)
    c.curve_to(-50, 60, -40, 30, -20, 30)
    c.line_to(20, 30)
    c.curve_to(40, 30, 50, 60, 70, 60)
    c.curve_to(110, 60, 90, -30, 60, -30)
    c.close_path()
    fs(c, PURP, INK, 6)
    line(c, [(-55, 0), (-25, 0)], WHITE, 9)
    line(c, [(-40, -15), (-40, 15)], WHITE, 9)
    circle(c, 35, -6, 9)
    fs(c, YEL, INK, 3)
    circle(c, 55, 10, 9)
    fs(c, RED, INK, 3)


STEP_ICONS = (_icon_text, _icon_pic, _icon_vid, _icon_game)
STEP_LABELS = ("TEXT", "PICTURES", "VIDEOS", "GAMES")
STEP_COLS = ("#5FD0FF", "#FFD23F", "#FF5FA2", "#8B5CF6")


def draw_stairs(c, n=4, next_q=False):
    """AI evolution stairs: text -> pictures -> videos -> games, `n` steps shown, optional ? on top. ~ 900 x 760."""
    sw, sh = 200, 120
    for k in range(n):
        x = -420 + k * sw
        top = 280 - (k + 1) * sh
        c.rectangle(x, top, sw, 280 - top)
        fs(c, hexc(STEP_COLS[k]), INK, 7)
        c.save()
        c.translate(x + sw / 2, top - 80)
        c.scale(0.8, 0.8)
        STEP_ICONS[k](c)
        c.restore()
        _font(c, 40)
        _text(c, STEP_LABELS[k], 38 if len(STEP_LABELS[k]) > 6 else 44, x + sw / 2, top + 40, INK)
    if next_q:
        x = -420 + 4 * sw
        top = 280 - 5 * sh
        c.rectangle(x, top, sw, 280 - top)
        c.set_dash([18, 12])
        fs(c, (1, 1, 1, 0.5), INK, 7)
        c.set_dash([])
        _text(c, "?", 150, x + sw / 2, top - 70, RED)


def draw_whats_next(c):
    """Huge red ?! burst. ~ 420 x 420."""
    n = 16
    pts = []
    for k in range(2 * n):
        a = k * math.pi / n
        r = 200 if k % 2 == 0 else 140
        pts.append((r * math.cos(a), r * math.sin(a)))
    poly(c, pts)
    fs(c, YEL, INK, 9)
    _text(c, "?!", 190, 0, 0, RED)
