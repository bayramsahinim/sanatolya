"""Alternative cover: "GTA 6 IN 1 SENTENCE?!" - the story hook (GTA VI took 13 years; can one sentence do it?).
A question, not a claim: the video itself says "it's not GTA... but STILL". Vice-City sunset colours, the GTA VI
logo (Wikimedia Commons, public domain text logo; Rockstar trademark, used only to name the game), the ChatGPT logo
(Commons, public domain; OpenAI trademark) + our "GPT-6.3 Astra" badge, the chat box
typing "make me GTA 6", our own neon-city racing game below, Just Needy shocked. Key parts sit in y 420-1500.

usage: python -m episodes.astra_game.cover_gta   -> output/Just_Needy_Astra_One_Sentence_Game_Short_cover_GTA.jpg
"""
import math
import os

import cairo
from PIL import Image

from episodes.ancestry_en.people import Expr
from episodes.first_emoji import art as F
from episodes.jeans_pocket import art as A
from episodes.earth_share.cover import _big_text, _glow, _tag, W, H
from episodes.astra_game import render as R

CX, CY = 540, 1050


def _sunset(c):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.36, 0.13, 0.55)
    g.add_color_stop_rgb(0.45, 0.93, 0.27, 0.6)
    g.add_color_stop_rgb(1, 1.0, 0.62, 0.25)
    c.set_source(g)
    c.paint()
    n = 22
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 0.5) / n
        c.move_to(CX, CY)
        c.line_to(CX + 2400 * math.cos(a0), CY + 2400 * math.sin(a0))
        c.line_to(CX + 2400 * math.cos(a1), CY + 2400 * math.sin(a1))
        c.close_path()
        c.set_source_rgba(1, 1, 1, 0.1)
        c.fill()


def _arrow(c, x0, x1, y):
    """Fat white arrow with a black outline: ChatGPT -> GTA VI."""
    c.save()
    c.translate(x0, y)
    L = x1 - x0
    c.move_to(0, -26); c.line_to(L - 70, -26); c.line_to(L - 70, -62); c.line_to(L, 0)
    c.line_to(L - 70, 62); c.line_to(L - 70, 26); c.line_to(0, 26); c.close_path()
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_source_rgb(0.05, 0.05, 0.05); c.set_line_width(22); c.stroke_preserve()
    c.set_source_rgb(1, 1, 1); c.fill()
    c.restore()


def main():
    """Clean poster, 4 things only: ChatGPT -> GTA VI, 'IN 1 SENTENCE?!', Just Needy shocked (user: less clutter)."""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    _sunset(c)
    _glow(c, 540, 600, 560, (1.0, 0.85, 0.55), 0.4)
    A.place(c, R.CHATGPT, 215, 600, 1.05, -0.06)
    _arrow(c, 395, 545, 600)
    A.place(c, R.GTA6, 790, 600, 0.78, 0.04)
    _big_text(c, 540, 930, "IN 1 SENTENCE?!", 190, (1.0, 0.9, 0.0), max_w=1030, rot=-0.02)
    jn = F.jn_sticker("shrug", A.Look(Expr(look=(0.0, -0.3), mouth="o"), eyes="shock", sweat=True))
    A.place(c, jn, 540, 1460, 1.55, 0.0)
    out = os.path.join(R.ROOT, "output", "Just_Needy_Astra_One_Sentence_Game_Short_cover_GTA.jpg")
    Image.frombuffer("RGBA", (W, H), bytes(s.get_data()), "raw", "BGRA", 0, 1).convert("RGB").save(out, quality=92)
    print(out)


if __name__ == "__main__":
    main()
