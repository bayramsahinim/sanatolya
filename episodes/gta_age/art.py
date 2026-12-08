"""Props for the GTA-age short, drawn in the house sticker style (flat colour, black outline).
Real photos (CC0 + official Rockstar screenshots) are loaded in render.py via F.photo_color."""
import math

from cinecode.core import circle, ellipse, fs, hexc, line, rrect, src
from episodes.ancestry_en.people import INK
from episodes.first_emoji import art as F
from episodes.jeans_pocket.art import HEAD_R, HEAD_Y, INK2, WHITE, _font

RED = hexc("#E8241B")


def _text(c, txt, size, y, col):
    _font(c, size)
    e = c.text_extents(txt)
    c.move_to(-e.x_advance / 2, y)
    src(c, col)
    c.show_text(txt)


def draw_age_sign(c, txt="17+", r=160):
    """Generic age-restriction sign (our own design, not a ratings-board logo)."""
    circle(c, 0, 0, r)
    fs(c, WHITE, INK, 8)
    circle(c, 0, 0, r * 0.86)
    fs(c, None, RED, r * 0.16)
    _font(c, r * (0.95 if len(txt) <= 2 else 0.8))
    e = c.text_extents(txt)
    c.move_to(-e.x_advance / 2 - e.x_bearing, -e.y_bearing / 2 - e.height / 2 + e.height / 2)
    c.move_to(-e.x_advance / 2, e.height / 2)
    c.text_path(txt)
    fs(c, hexc("#151519"), None, 0)


def draw_cal_year(c, month="SEP", year="2013", col="#E8302A"):
    rrect(c, -160, -170, 320, 340, 20)
    fs(c, WHITE, INK, 7)
    c.rectangle(-160, -170, 320, 90)
    fs(c, hexc(col), INK, 7)
    for x in (-85, 85):
        rrect(c, x - 11, -198, 22, 56, 9)
        fs(c, hexc("#9AA3AE"), INK, 4)
    _text(c, month, 62, -104, WHITE)
    _text(c, year, 118, 60, hexc("#151519"))
    for k in range(5):  # a few day squares
        c.rectangle(-120 + k * 50, 92, 34, 34)
    fs(c, hexc("#E6EAF0"), INK, 3)


def draw_backpack(c):
    rrect(c, -150, -170, 300, 360, 70)
    fs(c, hexc("#2F7BEA"), INK, 8)
    rrect(c, -110, 40, 220, 120, 30)
    fs(c, hexc("#1F5CC0"), INK, 6)
    c.new_path()
    c.arc(0, -170, 70, math.pi, 2 * math.pi)
    fs(c, None, INK, 16)
    c.new_path()
    c.arc(0, -170, 70, math.pi, 2 * math.pi)
    fs(c, None, hexc("#2F7BEA"), 8)
    rrect(c, -14, 30, 28, 40, 6)
    fs(c, hexc("#F2C14E"), INK, 4)


def draw_grad_cap(c):
    c.move_to(0, -120)
    c.line_to(220, -40)
    c.line_to(0, 40)
    c.line_to(-220, -40)
    c.close_path()
    fs(c, hexc("#1D1D24"), INK, 8)
    c.move_to(-120, 0)
    c.line_to(-120, 90)
    c.curve_to(-60, 130, 60, 130, 120, 90)
    c.line_to(120, 0)
    c.line_to(0, 40)
    c.close_path()
    fs(c, hexc("#2A2A33"), INK, 8)
    line(c, [(0, -40), (170, 10), (170, 110)], hexc("#F2C14E"), 8)
    ellipse(c, 170, 125, 16, 26)
    fs(c, hexc("#F2C14E"), INK, 4)


def _long_beard(c):
    """Waited-13-years beard for Just Needy: bushy white brows + a beard to the belly."""
    r = HEAD_R
    y0 = HEAD_Y + r * 0.32
    for s in (-1, 1):  # brows
        ex = s * r * 0.3
        c.move_to(ex - s * 40, HEAD_Y - 62)
        c.curve_to(ex - s * 10, HEAD_Y - 98, ex + s * 40, HEAD_Y - 94, ex + s * 58, HEAD_Y - 66)
        c.curve_to(ex + s * 30, HEAD_Y - 74, ex, HEAD_Y - 72, ex - s * 40, HEAD_Y - 62)
        c.close_path()
        fs(c, hexc("#F4F4F4"), INK2, 4)
    c.move_to(-r * 0.78, y0 - 30)
    c.curve_to(-r * 0.95, y0 + 120, -r * 0.55, y0 + 300, 0, y0 + 360)
    c.curve_to(r * 0.55, y0 + 300, r * 0.95, y0 + 120, r * 0.78, y0 - 30)
    c.curve_to(r * 0.4, y0 + 30, -r * 0.4, y0 + 30, -r * 0.78, y0 - 30)
    c.close_path()
    fs(c, hexc("#F4F4F4"), INK2, 6)
    for k in range(-3, 4):
        line(c, [(k * 18, y0 + 60), (k * 14, y0 + 280 - abs(k) * 30)], (0.74, 0.77, 0.82, 1), 4)
    for s in (-1, 1):  # mustache
        c.move_to(0, y0 - 2)
        c.curve_to(s * 24, y0 - 22, s * 60, y0 - 12, s * 70, y0 + 12)
        c.curve_to(s * 44, y0 + 4, s * 20, y0 + 10, 0, y0 + 10)
        c.close_path()
        fs(c, hexc("#FFFFFF"), INK2, 4)


F.COSTUMES["beard"] = (_long_beard,)


def draw_calculator(c, shown="2026-2013"):
    """Pocket calculator, ~360 x 520, display showing the sum."""
    rrect(c, -180, -260, 360, 520, 40)
    fs(c, hexc("#3A4250"), INK, 8)
    rrect(c, -150, -225, 300, 120, 18)
    fs(c, hexc("#B9E3A8"), INK, 6)
    _font(c, 58 if len(shown) > 6 else 80)
    e = c.text_extents(shown)
    c.move_to(130 - e.x_advance, -145)
    src(c, hexc("#1E2A1A"))
    c.show_text(shown)
    keys = ["7", "8", "9", "-", "4", "5", "6", "+", "1", "2", "3", "="]
    for k, lab in enumerate(keys):
        x = -135 + (k % 4) * 72
        y = -75 + (k // 4) * 105
        op = lab in "-+="
        rrect(c, x, y, 58, 88, 14)
        fs(c, hexc("#FF8A2A") if op else hexc("#EEF1F5"), INK, 5)
        _font(c, 46)
        e = c.text_extents(lab)
        c.move_to(x + 29 - e.x_advance / 2, y + 60)
        src(c, WHITE if op else INK)
        c.show_text(lab)
