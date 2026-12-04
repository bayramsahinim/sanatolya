"""YouTube thumbnails (1280x720) from the loop: a frame with a shooting star in the sky.

    python -m episodes.campfire_loop.thumbnail [LOOP.mp4] [OUT_PREFIX]
"""
import sys
import subprocess
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

SRC = "output/campfire_sleeping_knight_loop_36s.mp4"
FONT = "assets/fonts/Montserrat-ExtraBold.ttf"


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else SRC
    prefix = sys.argv[2] if len(sys.argv) > 2 else "output/campfire_thumbnail"
    tmp = "/tmp/_campfire_thumb_frame.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "4.38", "-i", src, "-frames:v", "1", tmp], check=True)
    im = Image.open(tmp).convert("RGB").crop((70, 30, 1850, 1031)).resize((1280, 720), Image.LANCZOS)
    im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.12)).enhance(1.06)
    im.save(f"{prefix}_1280x720_clean.jpg", quality=94)

    # text version: soft dark halo behind bold type, top-centre over the forest
    txt = im.copy()
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    big = ImageFont.truetype(FONT, 120)
    small = ImageFont.truetype(FONT, 44)
    lines = [("1 HOUR", big, (255, 214, 140)), ("COZY CAMPFIRE NIGHT", small, (245, 240, 230))]
    y = 40
    pos = []
    for s, f, c in lines:
        w = d.textlength(s, font=f)
        pos.append(((1280 - w) / 2 + 60, y, s, f, c))
        y += f.size + 18
    shadow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    for x, y, s, f, c in pos:
        sd.text((x, y), s, font=f, fill=(0, 0, 0, 230), stroke_width=10, stroke_fill=(0, 0, 0, 230))
    shadow = shadow.filter(ImageFilter.GaussianBlur(12))
    for x, y, s, f, c in pos:
        d.text((x, y), s, font=f, fill=c, stroke_width=3, stroke_fill=(40, 20, 5))
    out = Image.alpha_composite(Image.alpha_composite(txt.convert("RGBA"), shadow), layer).convert("RGB")
    out.save(f"{prefix}_1280x720_text.jpg", quality=94)


if __name__ == "__main__":
    main()
