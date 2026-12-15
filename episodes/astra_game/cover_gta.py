"""Alternative cover: "GTA 6 IN 1 SENTENCE?!" - the story hook (GTA VI took 13 years; can one sentence do it?).
A question, not a claim: the video itself says "it's not GTA... but STILL". Vice-City sunset colours, the GTA VI
logo (Wikimedia Commons, public domain text logo; Rockstar trademark, used only to name the game), the chat box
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


def main():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    _sunset(c)
    _glow(c, 540, 560, 520, (1.0, 0.85, 0.5), 0.45)
    # the big question: GTA VI ... in 1 sentence?!
    A.place(c, R.CAT(4.6), 175, 215, 0.3, -0.2)
    A.place(c, R.SPACE(2.0), 905, 215, 0.3, 0.2)
    A.place(c, R.GTA6, 540, 610, 0.86, -0.04)
    _big_text(c, 540, 935, "IN 1 SENTENCE?!", 190, (1.0, 0.9, 0.0), max_w=1030, rot=0.02)
    A.place(c, R.PROMPT_AT(-10, 0.1, "make me GTA 6")(0.4), 540, 1120, 0.82, -0.02)
    # our own neon-city racing game (made for the video) - the GTA-ish street
    win = R.game_window("clip_city", R.N_CITY, "racing-game.html")(3.0) if hasattr(R, "N_CITY") else R.CITY_B(1.0)
    A.place(c, win, 390, 1560, 0.58, -0.04)
    jn = F.jn_sticker("point", A.Look(Expr(look=(-0.8, -0.2), mouth="o"), eyes="shock", sweat=True, tilt=-0.08))
    A.place(c, jn, 850, 1500, 0.95, 0.0, 1.0, -1.0, 1.0)
    _tag(c, 690, 1850, "THEY TOOK 13 YEARS", -0.04)
    out = os.path.join(R.ROOT, "output", "Just_Needy_Astra_One_Sentence_Game_Short_cover_GTA.jpg")
    Image.frombuffer("RGBA", (W, H), bytes(s.get_data()), "raw", "BGRA", 0, 1).convert("RGB").save(out, quality=92)
    print(out)


if __name__ == "__main__":
    main()
