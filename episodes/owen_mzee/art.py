"""Our own cartoon drawings for the Owen & Mzee Short (Owen's real photos are copyrighted, so the scenes of the two
together are drawn): Owen the baby hippo, Mzee the old Aldabra giant tortoise, and small props.
All draw functions are centred on (0, 0) for jeans_pocket.art.sticker()."""
import math

from cinecode.core import ellipse, fs, hexc, line, rrect, src
from episodes.jeans_pocket.art import INK2, WHITE, _font

INK = INK2
HIP, HIP_DK, HIP_LT, HIP_PINK = hexc("#9E8CB0"), hexc("#6F5F86"), hexc("#C2B4D2"), hexc("#F2A9B8")
SHELL, SHELL_DK, SHELL_LT = hexc("#8A6236"), hexc("#5A3E20"), hexc("#B98A52")
SKIN, SKIN_DK = hexc("#A39A83"), hexc("#756C58")


def circle(c, x, y, r):
    c.new_sub_path()
    c.arc(x, y, r, 0, 2 * math.pi)


def _eye(c, x, y, r, mood, lx=0.0, ly=0.0, lid=0.0):
    if mood in ("sleep", "content", "love"):
        c.new_path()
        if mood == "sleep":
            c.arc(x, y - r * 0.3, r * 0.9, math.pi * 0.2, math.pi * 0.8)
        else:
            c.arc(x, y + r * 0.5, r * 0.9, math.pi * 1.2, math.pi * 1.8)
        src(c, INK)
        c.set_line_width(r * 0.34)
        c.stroke()
        return
    ellipse(c, x, y, r, r * 1.1)
    fs(c, WHITE, INK, r * 0.16)
    pr = r * (0.62 if mood != "shock" else 0.38)
    circle(c, x + lx * r * 0.35, y + ly * r * 0.35, pr)
    fs(c, INK, None, 0)
    circle(c, x + lx * r * 0.35 - pr * 0.35, y + ly * r * 0.35 - pr * 0.4, pr * 0.32)
    fs(c, WHITE, None, 0)
    if lid > 0:  # heavy old-man eyelid (grumpy / sleepy)
        c.new_path()
        c.rectangle(x - r * 1.3, y - r * 1.3, r * 2.6, r * 1.3 * lid * 1.6)
        c.save()
        ellipse(c, x, y, r * 1.05, r * 1.15)
        c.clip()
        c.rectangle(x - r * 1.3, y - r * 1.3, r * 2.6, r * 1.2 * lid * 1.7)
        fs(c, SKIN_DK, None, 0)
        c.restore()
        c.move_to(x - r * 1.05, y - r * 1.15 + r * 2.0 * lid)
        c.line_to(x + r * 1.05, y - r * 1.15 + r * 2.0 * lid - r * 0.25)
        src(c, INK)
        c.set_line_width(r * 0.18)
        c.stroke()
    if mood == "sad":
        c.move_to(x - r * 0.2, y + r * 1.0)
        c.curve_to(x - r * 0.8, y + r * 2.3, x + r * 0.5, y + r * 2.5, x + r * 0.2, y + r * 1.0)
        fs(c, hexc("#6CC8FF"), hexc("#2A7FC0"), r * 0.12)


# ------------------------------------------------------------------ Owen (baby hippo, faces right)
def draw_owen(c, mood="happy", look=(0.4, 0.0), wet=False, tongue=False, legs=0.0):
    """Chubby baby hippo, side view facing right. mood: happy, sad, love, o, shock, sleep."""
    lx, ly = look
    # back legs, then body
    for x0, ph in ((-150, 0.0), (-40, math.pi), (60, math.pi * 0.5), (150, math.pi * 1.5)):
        sw = 18 * math.sin(legs + ph)
        rrect(c, x0 - 34 + sw, 70, 68, 120, 26)
        fs(c, HIP_DK if x0 in (-40, 150) else HIP, INK, 8)
    ellipse(c, -10, 10, 235, 150)
    fs(c, HIP, INK, 9)
    ellipse(c, -10, 85, 170, 55)  # pink belly
    src(c, (*HIP_PINK[:3], 0.55) if len(HIP_PINK) == 3 else HIP_PINK)
    c.fill()
    ellipse(c, -70, -70, 120, 40)  # back highlight
    src(c, (1, 1, 1, 0.18))
    c.fill()
    c.move_to(-238, 0)  # little tail
    c.curve_to(-275, -10, -282, 25, -262, 40)
    src(c, INK)
    c.set_line_width(9)
    c.stroke()
    # head: big round head + wide snout
    hx, hy = 185, -40
    for s in (-1, 1):  # ears
        ellipse(c, hx - 50 + s * 34, hy - 108, 22, 30)
        fs(c, HIP, INK, 7)
        ellipse(c, hx - 50 + s * 34, hy - 104, 10, 16)
        fs(c, HIP_PINK, None, 0)
    ellipse(c, hx - 20, hy - 20, 115, 100)
    fs(c, HIP, INK, 9)
    rrect(c, hx - 30, hy - 10, 210, 140, 70)  # snout
    fs(c, HIP_LT, INK, 9)
    for s in (0, 1):  # nostrils
        ellipse(c, hx + 120 + s * 38, hy + 12, 11, 16)
        fs(c, HIP_DK, None, 0)
    for s in (-1, 1):  # cheeks
        ellipse(c, hx + 40 + s * 0, hy + 70, 34, 20)
        src(c, (1.0, 0.45, 0.6, 0.45))
        c.fill()
    # eyes on top of the head (big, baby)
    for k, ex in enumerate((hx - 70, hx + 5)):
        _eye(c, ex, hy - 72, 26 if k else 24, mood, lx, ly)
    # mouth
    mx, my = hx + 90, hy + 92
    c.new_path()
    if mood in ("happy", "love", "content"):
        c.arc(mx, my - 22, 40, math.pi * 0.15, math.pi * 0.85)
        src(c, INK)
        c.set_line_width(8)
        c.stroke()
    elif mood == "sad":
        c.arc(mx, my + 20, 30, math.pi * 1.2, math.pi * 1.8)
        src(c, INK)
        c.set_line_width(8)
        c.stroke()
    elif mood in ("o", "shock"):
        ellipse(c, mx, my, 18, 22)
        fs(c, INK, None, 0)
    else:
        line(c, [(mx - 25, my), (mx + 25, my)], INK, 8)
    if tongue:
        c.move_to(mx + 10, my + 4)
        c.curve_to(mx + 30, my + 70, mx + 80, my + 55, mx + 60, my - 5)
        fs(c, hexc("#F27A92"), INK, 7)
    if mood == "angry":  # protective frown
        for ex in (hx - 70, hx + 5):
            line(c, [(ex - 30, hy - 118), (ex + 28, hy - 98)], INK, 10)
    if mood == "love":
        _heart(c, hx - 40, hy - 175, 34)
    if wet:
        for x0, y0 in ((-120, -150), (20, -175), (140, -190)):
            c.move_to(x0, y0 - 26)
            c.curve_to(x0 + 18, y0, x0 + 14, y0 + 16, x0, y0 + 16)
            c.curve_to(x0 - 14, y0 + 16, x0 - 18, y0, x0, y0 - 26)
            fs(c, hexc("#8FD6FF"), hexc("#2A7FC0"), 5)


def _heart(c, x, y, r):
    c.new_path()
    c.move_to(x, y + r * 0.9)
    c.curve_to(x - r * 1.5, y - r * 0.2, x - r * 0.7, y - r * 1.3, x, y - r * 0.45)
    c.curve_to(x + r * 0.7, y - r * 1.3, x + r * 1.5, y - r * 0.2, x, y + r * 0.9)
    c.close_path()
    fs(c, hexc("#FF4D6D"), INK, r * 0.16)


def draw_heart(c, r=110):
    _heart(c, 0, 10, r)


# ------------------------------------------------------------------ Mzee (old giant tortoise, faces left)
def _plates(c, cx, cy, rx, ry):
    for (px, py, pr) in ((0, -0.42, 0.26), (-0.48, -0.25, 0.22), (0.48, -0.25, 0.22), (-0.25, 0.05, 0.22),
                         (0.25, 0.05, 0.22), (-0.72, 0.12, 0.16), (0.72, 0.12, 0.16)):
        c.new_path()
        for i in range(6):
            a = i * math.pi / 3 + math.pi / 6
            x, y = cx + px * rx + pr * rx * math.cos(a), cy + py * ry + pr * ry * 1.1 * math.sin(a)
            (c.move_to if i == 0 else c.line_to)(x, y)
        c.close_path()
        fs(c, SHELL_LT, SHELL_DK, 6)


def draw_mzee(c, mood="calm", neck=0.0, look=(-0.4, 0.0), legs=0.0, hiss=False):
    """Old Aldabra giant tortoise facing left. mood: calm, grumpy, happy, sleep, love. neck 0..1 stretches out."""
    lx, ly = look
    for x0, ph in ((-150, 0.0), (-50, math.pi), (80, math.pi * 0.5), (170, math.pi * 1.5)):
        sw = 14 * math.sin(legs + ph)
        rrect(c, x0 - 38 + sw, 60, 76, 110, 30)
        fs(c, SKIN if x0 in (-150, 80) else SKIN_DK, INK, 8)
        for k in range(3):  # toenails
            ellipse(c, x0 - 22 + 22 * k + sw, 168, 9, 7)
            fs(c, hexc("#EDE4CC"), INK, 3)
    # neck + head (left)
    nx = -230 - 70 * neck
    ny = -20 - 30 * neck
    c.move_to(-150, -30)
    c.curve_to(-190, -60, nx + 40, ny - 40, nx + 30, ny - 20)
    c.line_to(nx + 40, ny + 60)
    c.curve_to(nx + 80, ny + 70, -160, 60, -130, 60)
    c.close_path()
    fs(c, SKIN, INK, 8)
    for k in range(4):  # wrinkles
        x = -165 + (nx + 30 + 165) * (k + 1) / 5
        c.move_to(x, ny + 2 + (k * 6))
        c.curve_to(x - 10, ny + 25, x - 10, ny + 40, x, ny + 55)
        src(c, (*SKIN_DK[:3], 1))
        c.set_line_width(4)
        c.stroke()
    hx, hy = nx - 10, ny + 10
    ellipse(c, hx, hy, 82, 64)
    fs(c, SKIN, INK, 8)
    ellipse(c, hx - 62, hy + 6, 9, 6)  # nostril
    fs(c, SKIN_DK, None, 0)
    lid = {"grumpy": 0.45, "calm": 0.3, "happy": 0.15}.get(mood, 0.0)
    em = {"grumpy": "open", "calm": "open", "happy": "content", "sleep": "sleep", "love": "content"}.get(mood, mood)
    _eye(c, hx - 18, hy - 22, 19, em, lx, ly, lid=lid if em == "open" else 0.0)
    if mood == "grumpy":  # bushy brow
        line(c, [(hx - 48, hy - 56), (hx + 8, hy - 46)], hexc("#EDEDED"), 12)
    mx, my = hx - 30, hy + 34
    c.new_path()
    if hiss:
        ellipse(c, mx, my, 20, 13)
        fs(c, INK, None, 0)
        for k in range(3):  # hiss lines
            c.move_to(mx - 40 - 18 * k, my - 20 + 20 * k)
            c.line_to(mx - 75 - 22 * k, my - 30 + 26 * k)
        src(c, INK)
        c.set_line_width(7)
        c.stroke()
    elif mood in ("happy", "love"):
        c.arc(mx + 5, my - 16, 28, math.pi * 0.2, math.pi * 0.8)
        src(c, INK)
        c.set_line_width(7)
        c.stroke()
    elif mood == "grumpy":
        c.arc(mx + 5, my + 14, 26, math.pi * 1.2, math.pi * 1.8)
        src(c, INK)
        c.set_line_width(7)
        c.stroke()
    else:
        line(c, [(mx - 22, my - 4), (mx + 22, my - 8)], INK, 7)
    # the big domed shell on top
    c.new_path()
    c.move_to(-215, 70)
    c.curve_to(-235, -170, 245, -170, 225, 70)
    c.close_path()
    fs(c, SHELL, INK, 10)
    c.save()
    c.move_to(-215, 70)
    c.curve_to(-235, -170, 245, -170, 225, 70)
    c.close_path()
    c.clip()
    _plates(c, 5, -20, 210, 140)
    ellipse(c, -60, -110, 120, 34)
    src(c, (1, 1, 1, 0.16))
    c.fill()
    c.restore()
    rrect(c, -225, 55, 460, 32, 16)  # shell rim
    fs(c, SHELL_DK, INK, 8)
    if mood == "love":
        _heart(c, hx + 10, hy - 110, 30)
    if mood == "sleep":
        _font(c, 60)
        src(c, INK)
        c.move_to(hx - 20, hy - 90)
        c.show_text("z")
        _font(c, 44)
        c.move_to(hx + 20, hy - 130)
        c.show_text("z")


# ------------------------------------------------------------------ scenes (both together)
def draw_follow(c, step=0.0):
    """Mzee walks away to the left, Owen trots right behind him."""
    c.save()
    c.translate(-210, 40)
    c.scale(0.62, 0.62)
    draw_mzee(c, "grumpy", legs=step, look=(-0.8, 0.0))
    c.restore()
    c.save()
    c.translate(250, 20)
    c.scale(-0.62, 0.62)  # Owen faces left (following)
    draw_owen(c, "happy", look=(0.6, 0.0), legs=step * 1.6)
    c.restore()


def draw_sleep(c):
    """Asleep side by side: Owen's head resting against Mzee's shell."""
    c.save()
    c.translate(-150, 30)
    c.scale(0.66, 0.66)
    draw_mzee(c, "sleep")
    c.restore()
    c.save()
    c.translate(215, 55)
    c.scale(-0.62, 0.62)
    draw_owen(c, "sleep")
    c.restore()


def draw_lick(c):
    """Owen licks Mzee's face; Mzee (secretly) loves it."""
    c.save()
    c.translate(-150, 40)
    c.scale(0.62, 0.62)
    draw_owen(c, "love", tongue=True)
    c.restore()
    c.save()
    c.translate(300, 40)
    c.scale(0.62, 0.62)
    draw_mzee(c, "happy", neck=0.6)
    c.restore()


def draw_guard(c):
    """Owen stands in front of Mzee, puffed up and protective."""
    c.save()
    c.translate(140, 20)
    c.scale(0.56, 0.56)
    draw_mzee(c, "calm", look=(-0.6, 0.0))
    c.restore()
    c.save()
    c.translate(-150, 60)
    c.scale(-0.7, 0.7)  # facing left, towards whoever comes close
    draw_owen(c, "angry")
    c.restore()


def draw_swim(c, t=0.0):
    """Both paddling in a pool: water line over their bodies."""
    c.save()
    c.translate(-170, 40)
    c.scale(0.55, 0.55)
    draw_mzee(c, "happy", neck=0.4)
    c.restore()
    c.save()
    c.translate(200, 30)
    c.scale(-0.55, 0.55)
    draw_owen(c, "happy", wet=True)
    c.restore()
    c.new_path()
    c.move_to(-420, 70)
    for k in range(8):
        x = -420 + k * 105
        c.curve_to(x + 26, 50, x + 78, 90, x + 105, 70)
    c.line_to(420, 200)
    c.line_to(-420, 200)
    c.close_path()
    src(c, (0.3, 0.7, 1.0, 0.75))
    c.fill_preserve()
    src(c, INK)
    c.set_line_width(7)
    c.stroke()


def draw_eat(c):
    """Sharing a pile of greens."""
    c.save()
    c.translate(-190, 30)
    c.scale(0.55, 0.55)
    draw_owen(c, "happy")
    c.restore()
    c.save()
    c.translate(200, 30)
    c.scale(0.55, 0.55)
    draw_mzee(c, "happy", neck=0.3)
    c.restore()
    for k, (x, y, r) in enumerate(((-30, 115, 40), (10, 95, 44), (45, 118, 38), (0, 125, 36))):
        ellipse(c, x, y, r, r * 0.55)
        fs(c, hexc("#5DBB4A") if k % 2 else hexc("#3E9A33"), INK, 6)


def draw_kenya_flag(c, w=360, h=240):
    """Kenya's flag (public-domain national flag, drawn simply: shield shown as a plain red/white oval)."""
    rrect(c, -w / 2, -h / 2, w, h, 12)
    c.save()
    c.clip()
    for k, col in enumerate(("#111111", "#FFFFFF", "#BB0000", "#FFFFFF", "#006600")):
        hh = (0.3, 0.05, 0.3, 0.05, 0.3)[k]
        y0 = -h / 2 + sum((0.3, 0.05, 0.3, 0.05, 0.3)[:k]) * h
        c.rectangle(-w / 2, y0, w, hh * h + 1)
        src(c, hexc(col))
        c.fill()
    ellipse(c, 0, 0, w * 0.1, h * 0.42)
    fs(c, hexc("#BB0000"), hexc("#111111"), 6)
    ellipse(c, 0, 0, w * 0.04, h * 0.3)
    fs(c, hexc("#FFFFFF"), None, 0)
    c.restore()
    rrect(c, -w / 2, -h / 2, w, h, 12)
    src(c, INK)
    c.set_line_width(8)
    c.stroke()
