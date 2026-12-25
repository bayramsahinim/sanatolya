"""Shorts / Reels cover of Dad's Not Hungry (2160x3840). Title and faces stay inside the middle 4:5 (y 285-1635 of 1920).

usage: node episodes/not_hungry/world/render.mjs --cover=a --scale=2 && python -m episodes.not_hungry.cover
"""
import glob
import os

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W, H = 1080, 1920
LINES = [("DAD'S", (255, 255, 255), 215, 425), ("NOT HUNGRY", (255, 214, 64), 215, 572)]   # text, colour, size, baseline


def main():
    im = Image.open(os.path.join(ROOT, "build", "not_hungry", "cover_a.jpg")).convert("RGBA").resize((2 * W, 2 * H), Image.LANCZOS)
    im = ImageEnhance.Brightness(im).enhance(1.06)
    t = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d, file = ImageDraw.Draw(t), glob.glob(os.path.join(ROOT, "assets", "fonts", "Jersey10*.ttf"))[0]
    for txt, col, size, y in LINES:      # flat colour, the game's own drop shadow, no outline
        f, o = ImageFont.truetype(file, 2 * size), int(size * .1)
        d.text((W + o, 2 * y + o), txt, font=f, anchor="ms", fill=tuple(int(v * .2) for v in col) + (255,))
        d.text((W, 2 * y), txt, font=f, anchor="ms", fill=col + (255,))
        print(txt, [v // 2 for v in d.textbbox((W, 2 * y), txt, font=f, anchor="ms")])
    soft = t.getchannel("A").resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(9)).resize(im.size).point(lambda v: min(150, int(v * .9)))
    im.paste((14, 7, 4, 255), (0, 0), soft)
    im.alpha_composite(t)
    out = os.path.join(ROOT, "output", "Just_Needy_Dads_Not_Hungry_cover.jpg")
    im.convert("RGB").save(out, quality=90)
    print(out, os.path.getsize(out) // 1024, "KB")


if __name__ == "__main__":
    main()
