"""Instagram carousel (1080x1350, 4:5): 'If rappers were Marvel characters'. Cover, nine pairs, the Drake question.

usage: python -m episodes.marvel_rappers.slides   -> output/marvel_rappers/01_cover.jpg ... 11_drake.jpg
"""
import math
import os

import cairo
from PIL import Image

from episodes.jeans_pocket import art as A
from episodes.marvel_rappers import art as M

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "output", "marvel_rappers")
W, H = 1080, 1350

# name, hero, reason, costume, (bg top, bg bottom), face spec
PAIRS = [
    ("50 CENT", "WOLVERINE", "Shot 9 times. Still here. Healing factor.", "wolverine", ("#F5B800", "#7A3A00"),
     dict(skin="#6B4128", hair="bald", beard="short", mood="smirk")),
    ("KENDRICK LAMAR", "BLACK PANTHER", "He literally made the Black Panther album.", "panther", ("#6A3FB5", "#120A24"),
     dict(skin="#6E4630", hair="twists", beard="short", mood="serious")),
    ("EMINEM", "VENOM", "He wrote the song 'Venom'. Slim Shady lives inside.", "venom", ("#4A4E5C", "#0A0A10"),
     dict(skin="#F2C9A6", hair="blond", hair_col="#E8D9A8", beard="stubble", beard_col="#B08A5A",
          brow_col="#8A6A40", mood="angry")),
    ("DR. DRE", "NICK FURY", "He assembled the team: Snoop, Em, 50, Kendrick.", "fury", ("#2E3A4E", "#05070C"),
     dict(skin="#5E3B26", hair="buzz", beard="grey", mood="serious", extras=("eyepatch",))),
    ("JAY-Z", "IRON MAN", "Billionaire. Genius. Businessman.", "ironman", ("#E0332B", "#4A0608"),
     dict(skin="#5A3A26", hair="buzz", beard="short", mood="smirk")),
    ("TUPAC", "CAPTAIN AMERICA", "Fought for his people. Frozen in time.", "cap", ("#2E5FC4", "#0A1838"),
     dict(skin="#8A5636", pac=True, mood="defiant")),
    ("LIL WAYNE", "DEADPOOL", "Never stops talking. Every line a punchline.", "deadpool", ("#E0332B", "#2A0004"),
     dict(skin="#6A4430", hair="dreads", beard="goatee", mood="laugh", extras=("tattoos", "grill"))),
    ("BUSTA RHYMES", "QUICKSILVER", "The fastest flow alive.", "quick", ("#3EA8F0", "#0A2A5A"),
     dict(skin="#4E3020", hair="big_dreads", beard="goatee", mood="shock")),
    ("SNOOP DOGG", "GROOT", "Everybody loves him. Always calm. Always green.", "groot", ("#4FB34F", "#0E3A12"),
     dict(skin="#7A5034", hair="braids", beard="goatee", mood="calm")),
]


def _bg(c, top, bot, seed=0):
    from cinecode.core import hexc
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *hexc(top)[:3])
    g.add_color_stop_rgb(1, *hexc(bot)[:3])
    c.set_source(g)
    c.paint()
    # comic burst rays from behind the hero
    c.save()
    c.translate(W / 2, 700)
    for k in range(24):
        a0, a1 = k * 2 * math.pi / 24, (k + 0.5) * 2 * math.pi / 24
        c.move_to(0, 0)
        c.line_to(1400 * math.cos(a0), 1400 * math.sin(a0))
        c.line_to(1400 * math.cos(a1), 1400 * math.sin(a1))
        c.close_path()
        c.set_source_rgba(1, 1, 1, 0.07)
        c.fill()
    c.restore()
    # halftone dots, stronger at the bottom
    for y in range(0, H, 34):
        for x in range(0, W, 34):
            r = 2 + 7 * (y / H) ** 2
            c.arc(x + (17 if (y // 34) % 2 else 0), y, r, 0, 2 * math.pi)
            c.set_source_rgba(0, 0, 0, 0.18)
            c.fill()


def _text(c, txt, size, y, color="#FFFFFF", ink="#14141C", tilt=0.0, maxw=980):
    st = A.text_sticker(txt, size, color, ink, tilt)
    s = min(1.0, maxw / (2 * st[1]))
    A.place(c, st, W / 2, y, s, 0.0)


def _plain(c, txt, size, y, col=(1, 1, 1)):
    A._font(c, size)
    e = c.text_extents(txt)
    while e.x_advance > 960:
        size *= 0.94
        A._font(c, size)
        e = c.text_extents(txt)
    c.move_to(W / 2 - e.x_advance / 2, y)
    c.text_path(txt)
    c.set_source_rgb(0.08, 0.08, 0.11)
    c.set_line_width(10)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.stroke_preserve()
    c.set_source_rgb(*col)
    c.fill()


def hero_sticker(spec, costume):
    p = dict(spec, costume=costume)
    key = ("mrv", costume, tuple(sorted((k, str(v)) for k, v in spec.items())))
    return A.sticker(key, 900, 1000, lambda c: (c.translate(0, -90), M.draw_hero(c, p)))


def _save(surf, name):
    os.makedirs(OUT, exist_ok=True)
    surf.flush()
    im = Image.frombuffer("RGBA", (W, H), bytes(surf.get_data()), "raw", "BGRA", 0, 1).convert("RGB")
    path = os.path.join(OUT, name)
    im.save(path, quality=93)
    return path


def slide_pair(k, name, hero, why, costume, bg, spec):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    _bg(c, *bg)
    _text(c, name, 150, 150, "#FFFFFF", "#14141C", -0.02)
    A.place(c, hero_sticker(spec, costume), W / 2, 700, 0.92, 0.0)
    _text(c, "= " + hero, 130, 1150, "#FFD23F", "#3A1408", 0.02)
    _plain(c, why, 44, 1290)
    return _save(s, f"{k + 2:02d}_{name.lower().replace(' ', '_').replace('.', '').replace('-', '')}.jpg")


def slide_cover():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    _bg(c, "#E0332B", "#2A0004")
    _text(c, "IF RAPPERS WERE", 120, 170, "#FFFFFF")
    _text(c, "MARVEL|CHARACTERS", 190, 390, "#FFD23F", "#3A1408", -0.03)
    picks = [PAIRS[0], PAIRS[2], PAIRS[8], PAIRS[1]]
    spots = [(250, 860, 0.5, -0.08), (830, 860, 0.5, 0.08), (270, 1170, 0.42, 0.06), (810, 1170, 0.42, -0.06)]
    for (name, hero, why, cos, bg, spec), (x, y, sc, r) in zip(picks, spots):
        A.place(c, hero_sticker(spec, cos), x, y, sc, r)
    _text(c, "SWIPE >>", 90, 1010, "#FFFFFF", "#14141C", 0.0)
    return _save(s, "01_cover.jpg")


def slide_drake():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    _bg(c, "#3A3A48", "#0A0A10")
    _text(c, "AND DRAKE?", 170, 170, "#FFFFFF")
    st = A.sticker(("mrv", "mystery"), 900, 1000, lambda c2: (c2.translate(0, -90), M.draw_mystery(c2)))
    A.place(c, st, W / 2, 700, 0.92, 0.0)
    _text(c, "YOU TELL US", 140, 1150, "#FFD23F", "#3A1408", -0.02)
    _plain(c, "Comment who he'd be. Who did we get wrong?", 44, 1290)
    return _save(s, f"{len(PAIRS) + 2:02d}_drake.jpg")


def main():
    out = [slide_cover()]
    for k, pr in enumerate(PAIRS):
        out.append(slide_pair(k, *pr))
    out.append(slide_drake())
    for p in out:
        print(p)
    sheet = Image.new("RGB", (6 * 270, 2 * 338), "black")
    for k, p in enumerate(out):
        sheet.paste(Image.open(p).resize((270, 338)), ((k % 6) * 270, (k // 6) * 338))
    sheet.save(os.path.join(ROOT, "build", "marvel_sheet.jpg"), quality=88)


if __name__ == "__main__":
    main()
