"""Shorts cover for the Astra short: the hook as a poster. One chat-box sentence ("my cat destroys the city") and
the giant-cat game it made, Just Needy shocked, "1 SENTENCE = THIS?!". Warm sunburst like the Earth cover.
The title, chat box, game and Just Needy sit inside the centre square (y 420-1500) that 1:1 / 4:5 crops keep.

usage: python -m episodes.astra_game.cover   -> output/Just_Needy_Astra_One_Sentence_Game_Short_cover.jpg
"""
import math
import os

import cairo
from PIL import Image

from episodes.ancestry_en.people import Expr
from episodes.first_emoji import art as F
from episodes.jeans_pocket import art as A
from episodes.earth_share.cover import _background, _big_text, _glow, _tag, W, H
from episodes.astra_game import render as R


def main():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    _background(c)
    _glow(c, 420, 1300, 520, (1.0, 0.95, 0.6), 0.6)
    # top: more one-sentence games flying in (racing, space) - fills the 9:16 top band
    A.place(c, R.CITY_B(1.0), 200, 220, 0.34, -0.2)
    A.place(c, R.SPACE(2.0), 880, 220, 0.34, 0.2)
    # the game it made: giant cat smashing the city (frame with flying debris)
    win = R.game_window("clip_cat", R.N_CAT, "cat-destroys-city.html")(140 / R.FPS)
    A.place(c, win, 400, 1430, 0.66, -0.04)
    # the ONE sentence
    A.place(c, R.PROMPT_AT(-10, 0.1, "my cat destroys the city")(0.4), 540, 950, 0.9, 0.02)
    # Just Needy, shocked, pointing at the game
    jn = F.jn_sticker("point", A.Look(Expr(look=(-0.8, -0.2), mouth="o"), eyes="shock", sweat=True, tilt=-0.08))
    A.place(c, jn, 850, 1400, 1.0, 0.0, 1.0, -1.0, 1.0)
    # GTA VI + 13 YEARS: the 'they waited 13 years' contrast, small, low on the poster
    A.place(c, R.GTA6, 930, 1800, 0.34, 0.06)
    _tag(c, 680, 1830, "13 YEARS", -0.06)
    # title
    _big_text(c, 540, 520, "1 SENTENCE", 230, (1, 1, 1), rot=-0.03)
    _big_text(c, 540, 735, "= THIS?!", 280, (1.0, 0.9, 0.0), max_w=900, rot=0.03)
    out = os.path.join(R.ROOT, "output", "Just_Needy_Astra_One_Sentence_Game_Short_cover.jpg")
    Image.frombuffer("RGBA", (W, H), bytes(s.get_data()), "raw", "BGRA", 0, 1).convert("RGB").save(out, quality=92)
    print(out)


if __name__ == "__main__":
    main()
