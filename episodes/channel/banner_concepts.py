"""Three different channel-banner directions (2560x1440), each with a subscribe call, for the user to pick from.

  A  clean dark: navy, big white name, yellow line, red SUBSCRIBE pill, a few glowing stickers on the sides
  B  wall of our new Shorts: tilted grid of real frames, dark centre, name + SUBSCRIBE pill
  C  loud poster: yellow background, black cartoon type, arrow down to the real subscribe button

usage: python -m episodes.channel.banner_concepts FRAMES_DIR OUT_DIR
"""
import glob
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W, H = 2560, 1440
SAFE = (507, 508, 2053, 931)
FONTS = "/tmp/claude-0/s/527888797094/scratchpad/font"
INTER_BLACK = "/usr/share/fonts/truetype/inter/Inter-Black.ttf"
CRI = os.path.join(ROOT, "assets", "img", "creeper")
MCI = os.path.join(ROOT, "assets", "img", "minecraft")


def font(path, size):
    for p in (path, *glob.glob("/usr/share/fonts/**/" + os.path.basename(path), recursive=True)):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    raise FileNotFoundError(path)


def inter(size):
    hits = [p for p in glob.glob("/usr/share/fonts/**/Inter*Black*.*", recursive=True) if "Display" not in p]
    return ImageFont.truetype(hits[0], size)


def cartoon(size, name="LuckiestGuy-Regular.ttf"):
    return ImageFont.truetype(os.path.join(ROOT, "assets", "fonts", name) if os.path.exists(
        os.path.join(ROOT, "assets", "fonts", name)) else os.path.join(FONTS, name), size)


def text_c(d, xy, txt, f, fill, stroke=0, stroke_fill=None, anchor="mm"):
    d.text(xy, txt, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=stroke_fill)


def pill(im, cx, cy, txt, f, bg=(230, 33, 23), fg=(255, 255, 255), pad=(70, 34), bell=True):
    d = ImageDraw.Draw(im)
    tw = d.textlength(txt, font=f)
    bw = 90 if bell else 0
    w, h = tw + 2 * pad[0] + bw, f.size + 2 * pad[1]
    x0, y0 = cx - w / 2, cy - h / 2
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x0 + 8, y0 + 14, x0 + w + 8, y0 + h + 14], h / 2, fill=(0, 0, 0, 110))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], h / 2, fill=bg)
    if bell:
        bx, by, r = x0 + pad[0] + 30, cy, f.size * 0.42
        d.pieslice([bx - r, by - r * 1.25, bx + r, by + r * 0.75], 180, 360, fill=fg)
        d.rectangle([bx - r, by - r * 0.3, bx + r, by + r * 0.55], fill=fg)
        d.polygon([(bx - r * 1.25, by + r * 0.55), (bx + r * 1.25, by + r * 0.55), (bx + r, by + r * 0.2),
                   (bx - r, by + r * 0.2)], fill=fg)
        d.ellipse([bx - r * 0.3, by + r * 0.6, bx + r * 0.3, by + r * 1.05], fill=fg)
    d.text((x0 + pad[0] + bw + tw / 2, cy), txt, font=f, fill=fg, anchor="mm")
    return w, h


def sticker_img(path, width, border=14, glow=None):
    im = Image.open(path).convert("RGBA")
    im = im.resize((width, int(im.height * width / im.width)))
    a = im.split()[3]
    pad = border * 3
    big = Image.new("L", (im.width + 2 * pad, im.height + 2 * pad), 0)
    big.paste(a, (pad, pad))
    rim = big.filter(ImageFilter.MaxFilter(border * 2 + 1))
    out = Image.new("RGBA", big.size, (0, 0, 0, 0))
    if glow:
        g = Image.new("RGBA", big.size, glow)
        g.putalpha(rim.filter(ImageFilter.GaussianBlur(28)).point(lambda v: int(v * 0.8)))
        out.alpha_composite(g)
    white = Image.new("RGBA", big.size, (255, 255, 255, 255))
    white.putalpha(rim)
    out.alpha_composite(white)
    out.alpha_composite(im, (pad, pad))
    return out


def put(im, st, cx, cy, rot=0.0):
    st = st.rotate(math.degrees(-rot), resample=Image.BICUBIC, expand=True)
    im.alpha_composite(st, (int(cx - st.width / 2), int(cy - st.height / 2)))


# ------------------------------------------------------------------ A: clean dark
def concept_a():
    im = Image.new("RGBA", (W, H), (14, 18, 32, 255))
    d = ImageDraw.Draw(im)
    for y in range(0, H, 48):          # subtle dot grid
        for x in range(0, W, 48):
            d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(40, 48, 72, 255))
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([700, 380, 1860, 1060], fill=(60, 90, 200, 90))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(160)))
    for path, w_, x, y, r in ((os.path.join(MCI, "creeper.png"), 200, 250, 720, -0.12),
                              (os.path.join(CRI, "pig.png"), 330, 2290, 640, 0.1),
                              (os.path.join(MCI, "earth.png"), 230, 2330, 1010, 0.0),
                              (os.path.join(CRI, "tnt.png"), 160, 420, 1080, 0.15),
                              (os.path.join(CRI, "diamond.png"), 140, 2120, 330, 0.2)):
        put(im, sticker_img(path, w_, 10, glow=(90, 130, 255, 255)), x, y, r)
    d = ImageDraw.Draw(im)
    text_c(d, (1280, 640), "JUST NEEDY", inter(190), (255, 255, 255))
    f2 = inter(70)
    text_c(d, (1280, 765), "Weird facts, animated.", f2, (255, 210, 63))
    pill(im, 1280, 870, "SUBSCRIBE", inter(50), pad=(54, 22))
    return im


# ------------------------------------------------------------------ B: wall of our new Shorts
def concept_b(frames):
    im = Image.new("RGBA", (W, H), (12, 12, 18, 255))
    wall = Image.new("RGBA", (3600, 2800), (12, 12, 18, 255))
    tw, th, gap = 300, 533, 34
    k = 0
    for row in range(6):
        for col in range(12):
            f = Image.open(frames[k % len(frames)]).convert("RGB").resize((tw, th))
            k += 7
            m = Image.new("L", (tw, th), 0)
            ImageDraw.Draw(m).rounded_rectangle([0, 0, tw, th], 30, fill=255)
            x = col * (tw + gap) + (row % 2) * (tw // 2)
            wall.paste(f, (x, row * (th + gap) - 200), m)
    wall = wall.rotate(-12, resample=Image.BICUBIC)
    im.alpha_composite(wall.crop(((3600 - W) // 2, (2800 - H) // 2, (3600 - W) // 2 + W, (2800 - H) // 2 + H)))
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shade).rounded_rectangle([470, 470, 2090, 970], 80, fill=(8, 8, 14, 230))
    im.alpha_composite(shade.filter(ImageFilter.GaussianBlur(60)))
    dim = Image.new("RGBA", (W, H), (0, 0, 0, 70))
    im.alpha_composite(dim)
    d = ImageDraw.Draw(im)
    text_c(d, (1280, 560), "WEIRD FACTS,", inter(70), (255, 210, 63))
    text_c(d, (1280, 690), "ANIMATED", inter(190), (255, 255, 255))
    pill(im, 1280, 860, "SUBSCRIBE  ·  JUST NEEDY", inter(50), pad=(54, 22))
    return im


# ------------------------------------------------------------------ C: loud poster
def concept_c():
    im = Image.new("RGBA", (W, H), (255, 210, 63, 255))
    d = ImageDraw.Draw(im)
    for k in range(-H, W, 90):        # diagonal stripes
        d.polygon([(k, 0), (k + 40, 0), (k + 40 + H * 0.5, H), (k + H * 0.5, H)], fill=(255, 199, 40, 255))
    for path, w_, x, y, r in ((os.path.join(MCI, "creeper.png"), 220, 260, 720, -0.14),
                              (os.path.join(CRI, "pig.png"), 340, 2300, 700, 0.12),
                              (os.path.join(CRI, "cat.png"), 300, 2280, 1150, -0.06),
                              (os.path.join(MCI, "earth.png"), 220, 300, 1150, 0.0)):
        put(im, sticker_img(path, w_, 12), x, y, r)
    d = ImageDraw.Draw(im)
    text_c(d, (1280, 625), "JUST NEEDY", cartoon(230), (20, 20, 24), stroke=14, stroke_fill=(255, 255, 255))
    text_c(d, (1050, 820), "WEIRD FACTS, ANIMATED", cartoon(86), (230, 33, 23), stroke=8,
           stroke_fill=(255, 255, 255))
    # hand-drawn arrow down-left towards the real subscribe button + note
    text_c(d, (1800, 800), "SUBSCRIBE!", cartoon(80), (20, 20, 24), stroke=8, stroke_fill=(255, 255, 255))
    pts = [(1640, 860), (1560, 905), (1480, 925)]
    d.line(pts, fill=(20, 20, 24), width=16, joint="curve")
    d.polygon([(1450, 928), (1505, 895), (1500, 955)], fill=(20, 20, 24))
    return im


def phone_desktop(im, title):
    ph = im.crop(SAFE).resize((773, 212))
    de = im.crop((0, 508, W, 931)).resize((1280, 212))
    tv = im.resize((640, 360))
    sheet = Image.new("RGB", (1280 + 40 + 773, 212 * 2 + 360 + 120), "white")
    d = ImageDraw.Draw(sheet)
    f = ImageFont.truetype(glob.glob("/usr/share/fonts/**/DejaVuSans-Bold.ttf", recursive=True)[0], 26)
    d.text((10, 8), title, fill=(0, 0, 0), font=f)
    sheet.paste(tv.convert("RGB"), (0, 50))
    d.text((680, 60), "TV (tamami)", fill=(90, 90, 90), font=f)
    sheet.paste(ph.convert("RGB"), (0, 430))
    d.text((800, 440), "Telefon", fill=(90, 90, 90), font=f)
    sheet.paste(de.convert("RGB"), (0, 430 + 212 + 20))
    return sheet


def main(frames_dir, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    frames = sorted(glob.glob(os.path.join(frames_dir, "*.jpg")))
    sheets = []
    for key, title, im in (("A", "A) Sade koyu", concept_a()), ("B", "B) Videolarimizdan duvar", concept_b(frames)),
                           ("C", "C) Sari poster", concept_c())):
        im.convert("RGB").save(os.path.join(out_dir, f"banner_{key}.jpg"), quality=92)
        sheets.append(phone_desktop(im, title))
    big = Image.new("RGB", (sheets[0].width, sum(s.height for s in sheets) + 30 * len(sheets)), "white")
    y = 0
    for s in sheets:
        big.paste(s, (0, y))
        y += s.height + 30
    big.save(os.path.join(out_dir, "banner_concepts.jpg"), quality=86)
    print(os.path.join(out_dir, "banner_concepts.jpg"))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
