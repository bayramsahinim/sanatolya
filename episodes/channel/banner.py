"""YouTube channel banner (2560x1440) in the house sticker style of the new Shorts.

YouTube shows different slices of the same image:
  TV       the whole 2560x1440
  desktop  the centre band, about 2560x423 (y 508-931)
  phone    the centre 1546x423 (x 507-2053, y 508-931) -> name, slogan and Just Needy must fit here
Stickers from our videos sit left/right of the phone area (seen on desktop) and above/below (seen on TV).

usage: python -m episodes.channel.banner   -> output/channel/banner.jpg + banner_preview.jpg
"""
import math
import os

import cairo
from PIL import Image, ImageDraw

from episodes.ancestry_en.people import Expr
from episodes.first_emoji import art as F
from episodes.gta_age import art as G
from episodes.jeans_pocket import art as A
from episodes.minecraft_size import art as M
from episodes.creeper_pig import art as C

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "output", "channel")
W, H = 2560, 1440
SAFE = (507, 508, 2053, 931)          # phone-visible box
CRI = os.path.join(ROOT, "assets", "img", "creeper")
MCI = os.path.join(ROOT, "assets", "img", "minecraft")


def paper(c):
    c.set_source_rgb(0.905, 0.925, 0.945)
    c.paint()
    c.save()
    c.translate(W / 2, H / 2)
    c.rotate(-0.08)
    cell = 128
    for k in range(-2400, 2400, cell // 4):
        major = k % cell == 0
        c.set_source_rgba(0.70, 0.76, 0.84, 0.95 if major else 0.28)
        c.set_line_width(3.4 if major else 1.4)
        c.move_to(k, -2400)
        c.line_to(k, 2400)
        c.move_to(-2400, k)
        c.line_to(2400, k)
        c.stroke()
    c.restore()
    g = cairo.RadialGradient(W / 2, H / 2, 600, W / 2, H / 2, 1700)
    g.add_color_stop_rgba(0, 1, 1, 1, 0)
    g.add_color_stop_rgba(1, 0.55, 0.62, 0.72, 0.3)
    c.set_source(g)
    c.paint()


def torn_strip(c, cx, cy, w, h, rot, top_col=(0.20, 0.27, 0.62), bot_col=(0.05, 0.07, 0.22)):
    """Night-blue paper strip with ripped top/bottom edges and a white fibre rim."""
    import random
    rnd = random.Random(5)
    n = 40
    top = [(-w / 2 + i * w / n, -h / 2 + rnd.uniform(-14, 14)) for i in range(n + 1)]
    bot = [(w / 2 - i * w / n, h / 2 + rnd.uniform(-14, 14)) for i in range(n + 1)]
    c.save()
    c.translate(cx, cy)
    c.rotate(rot)
    for grow, col in ((22, (0.2, 0.25, 0.33, 0.25)), (14, (1, 1, 1, 1))):
        c.new_path()
        for i, (x, y) in enumerate(top + bot):
            yy = y - grow if y < 0 else y + grow
            (c.move_to if i == 0 else c.line_to)(x + (grow if x > 0 else -grow) * 0.6, yy + (8 if grow == 22 else 0))
        c.close_path()
        c.set_source_rgba(*col)
        c.fill()
    c.new_path()
    for i, (x, y) in enumerate(top + bot):
        (c.move_to if i == 0 else c.line_to)(x, y)
    c.close_path()
    g = cairo.LinearGradient(0, -h / 2, 0, h / 2)
    g.add_color_stop_rgb(0, *top_col)
    g.add_color_stop_rgb(1, *bot_col)
    c.set_source(g)
    c.fill()
    c.restore()


def photo(key, path, width, border=14):
    return F.photo_color(key, path, width, border=border)


PALETTES = {
    "red": ("#FF0000", "#FFD23F", (0.20, 0.27, 0.62), (0.05, 0.07, 0.22)),
}
STYLE = "red"


def main(style=None, out_name="banner.jpg", do_preview=True):
    name_col, tag_col, s_top, s_bot = PALETTES[style or STYLE]
    os.makedirs(OUT, exist_ok=True)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    paper(c)
    P = A.place
    speed = F.sticker("bn_speed", 380, 360, C.draw_speed)
    for x, y, sc, r in ((420, 740, 0.5, 0.0), (2110, 990, 0.5, math.pi), (590, 1230, 0.5, 0.0)):
        P(c, speed, x, y, sc, r)
    # ---- stickers from our videos, around the phone box (desktop sees y 508-931, TV sees everything)
    P(c, photo("bn_creeper", os.path.join(MCI, "creeper.png"), 260), 250, 720, 1.0, -0.12)
    P(c, photo("bn_pig", os.path.join(CRI, "pig.png"), 420), 330, 1200, 0.8, 0.1)
    P(c, F.sticker("bn_smiley", 320, 320, lambda cc: F.draw_smiley(cc, 140, "joy")), 2290, 600, 0.85, 0.18)
    P(c, photo("bn_earth", os.path.join(MCI, "earth.png"), 300), 2330, 960, 0.9, 0.0)
    P(c, F.sticker("bn_age", 340, 340, lambda cc: G.draw_age_sign(cc, "18+", 150)), 2050, 230, 0.75, -0.15)
    P(c, photo("bn_diamond", os.path.join(CRI, "diamond.png"), 180, 10), 760, 240, 0.9, 0.2)
    P(c, F.sticker("bn_jeans", 420, 520, A.draw_jeans), 1180, 210, 0.55, -0.2)
    P(c, photo("bn_grass", os.path.join(CRI, "grass.png"), 220, 10), 1500, 1250, 0.9, 0.12)
    P(c, F.sticker("bn_key", 380, 420, lambda cc: M.draw_keycap(cc, "W", 340)), 900, 1240, 0.6, -0.15)
    P(c, photo("bn_tnt", os.path.join(CRI, "tnt.png"), 200, 10), 1640, 200, 0.85, 0.15)
    P(c, F.sticker("bn_q", 320, 320, F.draw_question), 160, 260, 0.6, -0.2)
    P(c, photo("bn_cat", os.path.join(CRI, "cat.png"), 360), 2380, 1330, 0.7, -0.05)
    # ---- phone box: big name + the promise on a torn night-blue paper strip (the videos' tear transition)
    name = A.text_sticker("JUST NEEDY", 300, name_col, "#111111", -0.03)
    P(c, name, 1280, 625, min(1.0, 1380 / (2 * name[1])))
    torn_strip(c, 1280, 822, 1240, 132, -0.02, s_top, s_bot)
    tag = A.text_sticker("WEIRD FACTS, ANIMATED", 110, tag_col, "#111111", -0.02)
    P(c, tag, 1280, 822, min(1.0, 1100 / (2 * tag[1])))
    s.flush()
    im = Image.frombuffer("RGBA", (W, H), bytes(s.get_data()), "raw", "BGRA", 0, 1).convert("RGB")
    out = os.path.join(OUT, out_name)
    im.save(out, quality=92)
    if do_preview:
        preview(im)
    print(out, os.path.getsize(out) // 1024, "KB")


def preview(im):
    """TV (full), desktop band and phone band, stacked, with the phone box outlined on the TV view."""
    tv = im.resize((1280, 720))
    d = ImageDraw.Draw(tv)
    d.rectangle([SAFE[0] / 2, SAFE[1] / 2, SAFE[2] / 2, SAFE[3] / 2], outline=(255, 0, 160), width=3)
    desk = im.crop((0, 508, 2560, 931)).resize((1280, 212))
    phone = im.crop(SAFE).resize((773 * 1280 // 773, 212 * 1280 // 773))
    gap = 50
    sheet = Image.new("RGB", (1280, 720 + desk.height + phone.height + 3 * gap), "white")
    d = ImageDraw.Draw(sheet)
    y = 0
    for lab, img in (("TV (tamami) - pembe kutu: telefonda gorunen alan", tv), ("Bilgisayar", desk),
                     ("Telefon", phone)):
        d.text((8, y + 14), lab, fill=(0, 0, 0))
        sheet.paste(img, (0, y + gap - 6))
        y += img.height + gap
    sheet.save(os.path.join(OUT, "banner_preview.jpg"), quality=88)


if __name__ == "__main__":
    main()
