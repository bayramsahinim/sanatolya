"""Kimse Bilmeyecek ep. 1 renderer: shot list on the voice timeline -> frames -> mp4 (video only; mix.py adds audio).

usage:
  python -m episodes.kimse_bilmeyecek.render still 12.3 40.5   -> build/kimse_bilmeyecek/still_*.png
  python -m episodes.kimse_bilmeyecek.render sheet               -> build/kimse_bilmeyecek/sheet.jpg (one frame per shot)
  python -m episodes.kimse_bilmeyecek.render video               -> build/kimse_bilmeyecek/video.mp4
"""
import functools
import json
import math
import os
import re
import subprocess
import sys

import cairo
import numpy as np
from PIL import Image

from cinecode import tts
from episodes.kimse_bilmeyecek import chars as C
from episodes.kimse_bilmeyecek import sets as S
from episodes.kimse_bilmeyecek.style_test import H, W, fill, font, hexc, new, pil, stroke

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUILD = os.path.join(ROOT, "build", "kimse_bilmeyecek")
FPS = 30
TL = json.load(open(os.path.join(BUILD, "timeline.json")))
LN = {e["id"]: e for e in TL["lines"]}
END_CARD = 2.8
DUR = TL["duration"] + 0.5 + END_CARD


def L(i):
    return LN[i]


def norm(w):
    w = w.replace("İ", "i").replace("I", "ı").lower()
    return re.sub(r"[^a-zçğıöşü0-9]", "", w)


def WT(line, word, end=False):
    """Time of a word in a line (Whisper on the finished line)."""
    ws = TL["words"][line]
    for w, s, e in ws:
        if norm(w).startswith(norm(word)):
            return e if end else s
    raise KeyError((line, word, [w for w, _, _ in ws]))


SPEAKER = {"ZEHRA": "zehra", "ZEHRA_IC": None, "NERMIN": "nermin", "KENAN": "kenan", "KAAN": "kaan",
           "SELIN": "selin", "FIKRIYE": "fikriye"}
NAME = {"ZEHRA": ("ZEHRA", "#9FB7D0"), "NERMIN": ("NERMİN HANIM", "#E88A96"), "KENAN": ("KENAN BEY", "#D8C090"),
        "KAAN": ("KAAN", "#9FD0B0"), "SELIN": ("SELİN", "#F0A8C8"), "FIKRIYE": ("FİKRİYE ABLA", "#E0B878")}

WARM = (1, 0.42, "#FFE2B8")
WARM_R = (-1, 0.42, "#FFE2B8")
COLD_R = (-1, 0.45, "#C8DCF8")
KITCH = (1, 0.38, "#F2F8E0")
GRADES = {"warm": ((0.03, 0.015, 0.0), (1.05, 0.98, 0.9)), "cold": ((0.0, 0.01, 0.035), (0.92, 0.98, 1.08)),
          "kitchen": ((0.01, 0.02, 0.0), (1.0, 1.02, 0.94)), "dark": ((0.0, 0.0, 0.01), (0.9, 0.9, 0.95)),
          "none": ((0, 0, 0), (1, 1, 1))}


# ------------------------------------------------------------------ shot list
def char(t0, t1, who, mood, bg, light=WARM, speak=None, z=(1.0, 1.06), x=0, y=860, sc=1.62, grade="warm",
         moods=None, sepia=False):
    return dict(kind="char", t0=t0, t1=t1, who=who, mood=mood, bg=bg, light=light, speak=speak, z=z, x=x, y=y,
                sc=sc, grade=grade, moods=moods or [], sepia=sepia)


def ins(t0, t1, fn, z=(1.0, 1.05), grade="none", **kw):
    return dict(kind="ins", t0=t0, t1=t1, fn=fn, z=z, grade=grade, kw=kw)


def shots():
    s = []
    a = L("acik")["start"] - 0.08
    s.append(char(0.0, a, "zehra", "sad", "salon_L", z=(1.0, 1.08)))
    b = L("acik")["end"] + 0.12
    s.append(char(a, b, "kenan", "smile", "salon_R", WARM_R, speak="acik", x=-20))
    c_ = L("anne")["start"] + 1.5
    s.append(ins(b, c_, "tea", z=(1.0, 1.08), grade="warm"))
    d = L("anne")["end"] + 0.15
    s.append(char(c_, d, "zehra", "soft", "salon_L", z=(1.02, 1.1)))
    e = L("gecmis")["start"] - 0.05
    s.append(dict(kind="card", t0=d, t1=e, card="title"))
    f = WT("gecmis", "ertesi") - 0.1
    s.append(char(e, f, "nazli", "sad", "sepia_room", WARM, z=(1.0, 1.1), sepia=True,
                  moods=[(WT("gecmis", "hamile") - 0.1, "longing")]))
    g = L("gecmis")["end"] + 0.25
    s.append(ins(f, g, "door", z=(1.0, 1.0)))
    h = WT("kapi", "şimdi") - 0.08
    s.append(ins(g, h, "door_close", z=(1.0, 1.04)))
    i = L("kapi")["end"] + 0.25
    s.append(char(h, i, "nermin", "smirk", "salon_N", COLD_R, z=(1.0, 1.07), x=10))
    j = WT("bilezik", "bilezik", end=True) + 0.05
    s.append(char(i, j, "nermin", "angry", "salon_N", COLD_R, speak="bilezik", z=(1.04, 1.08)))
    k = WT("bilezik", "kimden") - 0.05
    s.append(ins(j, k, "wrist", z=(1.0, 1.08), grade="warm"))
    l_ = L("bilezik")["end"] + 0.12
    s.append(char(k, l_, "nermin", "angry", "salon_N", COLD_R, speak="bilezik", z=(1.1, 1.16)))
    m = L("klasik")["end"] + 0.15
    s.append(char(l_, m, "selin", "smirk", "salon_S", WARM_R, speak="klasik", z=(1.0, 1.05)))
    n = L("gurur")["end"] + 0.2
    s.append(char(m, n, "zehra", "proud", "salon_L", speak="gurur", z=(1.0, 1.12)))
    o = L("kural")["end"] + 0.1
    s.append(ins(n, o, "pull", z=(1.0, 1.04), grade="warm"))
    p = L("yeter")["end"] + 0.1
    s.append(char(o, p, "kaan", "angry", "salon_R", WARM_R, speak="yeter", z=(1.06, 1.12), x=-10))
    q = L("askim")["end"] + 0.1
    s.append(char(p, q, "selin", "hurt", "salon_S", WARM_R, speak="askim", z=(1.0, 1.06)))
    r = L("yaklas")["start"] - 0.05
    s.append(ins(q, r, "glass", z=(1.0, 1.0), grade="warm"))
    t = L("yaklas")["start"] + 1.6
    s.append(ins(r, t, "hands", z=(1.0, 1.06), grade="warm"))
    u = L("yaklas")["end"] + 0.3
    s.append(char(t, u, "zehra", "longing", "salon_L", z=(1.02, 1.1)))
    v = L("benzer")["end"] + 0.2
    s.append(char(u, v, "fikriye", "sad", "kitchen", KITCH, speak="benzer", z=(1.0, 1.08), grade="kitchen"))
    w = L("yasiyor")["end"] + 0.35
    s.append(char(v, w, "zehra", "shock", "kitchen", KITCH, z=(1.0, 1.16), grade="kitchen"))
    x = L("nereden")["start"] + 0.25
    s.append(ins(w, x, "drop", z=(1.0, 1.05), grade="warm"))
    y = L("nereden")["end"] + 0.12
    s.append(char(x, y, "kenan", "shock", "salon_R", WARM_R, speak="nereden", z=(1.0, 1.08), x=-20))
    z_ = L("kolundan")["end"] + 0.12
    s.append(char(y, z_, "nermin", "cold", "salon_N", COLD_R, speak="kolundan", z=(1.0, 1.05), x=10))
    aa = L("adi")["end"] + 0.25
    s.append(char(z_, aa, "kenan", "hurt", "salon_R", WARM_R, speak="adi", z=(1.06, 1.12), x=-20))
    bb = L("ayse")["end"] + 0.35
    s.append(char(aa, bb, "zehra", "lie", "salon_L", speak="ayse", z=(1.06, 1.14)))
    cc = WT("korku", "karısına") - 0.05
    s.append(char(bb, cc, "kenan", "side", "salon_R", WARM_R, z=(1.0, 1.06), x=-20))
    dd = L("korku")["end"] + 0.4
    s.append(char(cc, dd, "nermin", "cold", "salon_N", COLD_R, z=(1.0, 1.1), x=10))
    ee = WT("koridor", "nazlı") - 0.08
    s.append(char(dd, ee, "nermin", "menace", "corridor", COLD_R, speak="koridor", z=(1.0, 1.12), grade="cold"))
    ff = L("koridor")["end"] + 0.25
    s.append(char(ee, ff, "nermin", "menace", "corridor", COLD_R, speak="koridor", z=(1.0, 1.04), y=1010,
                  sc=2.7, grade="cold"))
    gg = L("final")["end"] + 0.7
    s.append(char(ff, gg, "zehra", "fear", "corridor", COLD_R, z=(1.0, 1.14), grade="cold"))
    s.append(dict(kind="card", t0=gg, t1=DUR, card="end"))
    for k in range(len(s) - 1):
        assert abs(s[k]["t1"] - s[k + 1]["t0"]) < 1e-6 and s[k]["t1"] > s[k]["t0"], (k, s[k]["t0"], s[k]["t1"])
    return s


SHOTS = shots()


# ------------------------------------------------------------------ lip sync
@functools.lru_cache(None)
def env(line):
    x = tts.read_wav(os.path.join(BUILD, "lines", f"{line}.wav"))
    hop = tts.SR // FPS
    n = len(x) // hop
    r = np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(1))
    r = r / (np.percentile(r, 90) + 1e-9)
    o = np.clip((r - 0.12) / 0.75, 0, 1)
    sm = np.convolve(o, [0.25, 0.5, 0.25], mode="same")
    return sm


def mouth_at(line, t):
    e = L(line)
    if t < e["start"] or t > e["end"]:
        return 0.0
    a = env(line)
    i = int((t - e["start"]) * FPS)
    v = a[min(i, len(a) - 1)]
    return round(v * 3) / 3


def blink_at(t, seed):
    ph = (t * 0.29 + seed * 0.37) % 1
    return ph < 0.032


# ------------------------------------------------------------------ sprites
@functools.lru_cache(maxsize=90)
def sprite(who, mood, mo, bl, light, x, y, sc):
    s, c = new()
    c.translate(W / 2 + x, y)
    c.scale(sc, sc)
    C.draw_char(c, who, mood, mo, bl, light)
    im = pil(s)
    box = im.getbbox()
    return im.crop(box), box[:2]


def mood_at(sh, t):
    m = sh["mood"]
    for tt, mm in sh["moods"]:
        if t >= tt:
            m = mm
    return m


def ease(u):
    return u * u * (3 - 2 * u)


def zoom(im, z, cx=W / 2, cy=H * 0.45, dx=0.0, dy=0.0):
    if abs(z - 1) < 1e-4 and dx == 0 and dy == 0:
        return im
    return im.transform(im.size, Image.AFFINE, (1 / z, 0, cx - cx / z - dx / z, 0, 1 / z, cy - cy / z - dy / z),
                        resample=Image.BILINEAR)


# ------------------------------------------------------------------ post
_VIG = None


def vignette():
    global _VIG
    if _VIG is None:
        yy, xx = np.mgrid[0:H, 0:W]
        d = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.46) / (H * 0.62)) ** 2)
        _VIG = (1 - 0.55 * np.clip(d - 0.35, 0, 1) ** 1.6)[..., None].astype(np.float32)
    return _VIG


_GRAIN = [np.random.default_rng(k).normal(0, 7 / 255, (H, W, 1)).astype(np.float32) for k in range(6)]


def post(im, grade, fi):
    lift, gain = GRADES[grade]
    a = np.asarray(im.convert("RGB")).astype(np.float32) / 255
    a = a * np.array(gain, np.float32) + np.array(lift, np.float32)
    a *= vignette()
    a += _GRAIN[fi % 6]
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert("RGBA")


# ------------------------------------------------------------------ subtitles
def chunks(line):
    """Split a line into sentence chunks timed by its words."""
    e = L(line)
    ws = TL["words"][line]
    out, cur, t0 = [], [], None
    for w, s, en in ws:
        if t0 is None:
            t0 = s
        cur.append(w)
        if re.search(r"[.?!]$", w) and len(" ".join(cur)) > 14:
            out.append((" ".join(cur), t0, en))
            cur, t0 = [], None
    if cur:
        out.append((" ".join(cur), t0, ws[-1][2]))
    # display the script's spelling (Whisper writes "22", "Aişe"...): map by chunk count
    script = re.split(r"(?<=[.?!])\s+", e["text"])
    if len(script) >= len(out):
        merged, k = [], 0
        for i, (txt, s, en) in enumerate(out):
            n = len(txt.split())
            take = []
            while k < len(script) and (len(" ".join(take).split()) < n - 1 or not take):
                take.append(script[k])
                k += 1
            if i == len(out) - 1:
                take += script[k:]
            merged.append((" ".join(take), s, en))
        out = merged
    return out


@functools.lru_cache(None)
def sub_layer(text, speaker):
    s, c = new()
    inner = speaker == "ZEHRA_IC"
    size = 50
    c.select_font_face("Inter", cairo.FONT_SLANT_ITALIC if inner else cairo.FONT_SLANT_NORMAL,
                       cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size)
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if c.text_extents(trial).x_advance > 900 and cur:
            lines.append(cur)
            cur = w
        else:
            cur = trial
    lines.append(cur)
    y0 = 1500 - (len(lines) - 1) * 32
    g = cairo.LinearGradient(0, y0 - 300, 0, H)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(0.45, 0, 0, 0, 0.45)
    g.add_color_stop_rgba(1, 0, 0, 0, 0.55)
    c.rectangle(0, y0 - 300, W, H)
    c.set_source(g)
    c.fill()
    if not inner:
        nm, col = NAME[speaker]
        font(c, "Inter", 30, True)
        e = c.text_extents(nm)
        c.move_to(W / 2 - e.x_advance / 2, y0 - 66)
        c.text_path(nm)
        stroke(c, (0, 0, 0, 0.55), 6, keep=True)
        fill(c, hexc(col))
    c.select_font_face("Inter", cairo.FONT_SLANT_ITALIC if inner else cairo.FONT_SLANT_NORMAL,
                       cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size)
    for k, ln in enumerate(lines):
        e = c.text_extents(ln)
        x, y = W / 2 - e.x_advance / 2, y0 + k * 64
        for r in range(6, 0, -1):
            c.move_to(x, y + 3)
            c.text_path(ln)
            stroke(c, (0, 0, 0, 0.09), r * 3)
        c.move_to(x, y)
        c.text_path(ln)
        fill(c, hexc("#F2F0EC" if not inner else "#E6ECF4"))
    return pil(s)


SUBS = [(txt, s, en, e["speaker"]) for e in TL["lines"] for txt, s, en in chunks(e["id"])]


def sub_at(t):
    for k, (txt, s, en, spk) in enumerate(SUBS):
        nxt = SUBS[k + 1][1] if k + 1 < len(SUBS) else en + 0.6
        if s - 0.05 <= t < min(en + 0.45, nxt - 0.02):
            return sub_layer(txt, spk)
    return None


@functools.lru_cache(None)
def cover_title():
    s, c = new()
    g = cairo.LinearGradient(0, 0, 0, 520)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.55)
    g.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.rectangle(0, 0, W, 520)
    c.set_source(g)
    c.fill()
    font(c, "Special Elite", 38)
    t = "1 .  B Ö L Ü M"
    e = c.text_extents(t)
    c.move_to(W / 2 - e.x_advance / 2, 200)
    c.text_path(t)
    fill(c, hexc("#E0C070"))
    font(c, "Playfair Display", 104, True)
    t = "KİMSE BİLMEYECEK"
    e = c.text_extents(t)
    sc = min(1.0, 980 / e.x_advance)
    c.set_font_size(104 * sc)
    e = c.text_extents(t)
    y = 320
    gg = cairo.LinearGradient(0, y - 100, 0, y)
    gg.add_color_stop_rgb(0, *hexc("#F6E2A8")[:3])
    gg.add_color_stop_rgb(1, *hexc("#C99A40")[:3])
    c.move_to(W / 2 - e.x_advance / 2, y)
    c.text_path(t)
    stroke(c, (0, 0, 0, 0.5), 8, keep=True)
    c.set_source(gg)
    c.fill()
    return pil(s)


# ------------------------------------------------------------------ frames
def render_shot(sh, t, fi):
    u = (t - sh["t0"]) / max(1e-6, sh["t1"] - sh["t0"])
    z = sh.get("z", (1, 1))
    zz = z[0] + (z[1] - z[0]) * ease(min(1, max(0, u)))
    if sh["kind"] == "card":
        if sh["card"] == "title":
            im = S.title_card(u)
            a = min(1, u / 0.25, (1 - u) / 0.2)
            return Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), im, max(0, a)), "none"
        im = S.end_card()
        a = min(1, u * (sh["t1"] - sh["t0"]) / 0.5)
        return Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), im, max(0, a)), "none"
    if sh["kind"] == "ins":
        fn = sh["fn"]
        if fn == "tea":
            im = S.insert_tea(u)
        elif fn == "wrist":
            im = S.insert_wrist(u)
        elif fn == "pull":
            k = min(1, u / 0.35)
            im = S.insert_wrist(u, pull=max(0, (u - 0.35) / 0.65), nermin_hand=1 - (1 - k) ** 2)
        elif fn == "glass":
            im = S.insert_glass(u)
        elif fn == "hands":
            im = S.insert_hands(u)
        elif fn == "drop":
            im = S.insert_bracelet_drop(u)
        elif fn == "door":
            im = S.insert_door(u)
        elif fn == "door_close":
            im = S.insert_door(u, closing=True)
        return zoom(im, zz), sh["grade"]
    # character shot
    who = sh["who"]
    mood = mood_at(sh, t)
    mo = mouth_at(sh["speak"], t) if sh["speak"] else 0.0
    bl = blink_at(t, hash(who) % 7)
    spr, (bx, by) = sprite(who, mood, mo, bl, sh["light"], sh["x"], sh["y"], sh["sc"])
    im = S.bg(sh["bg"]).copy()
    breath = math.sin(2 * math.pi * t / 4.2) * 4
    im.alpha_composite(spr, (bx, int(by + breath)))
    drift = (math.sin(t * 0.7) * 4, math.cos(t * 0.53) * 3)
    im = zoom(im, zz, cy=H * 0.42, dx=drift[0], dy=drift[1])
    if sh.get("sepia"):
        return S.sepia(im, seed=fi), "none"
    return im, sh["grade"]


def shot_at(t):
    for sh in SHOTS:
        if sh["t0"] <= t < sh["t1"]:
            return sh
    return SHOTS[-1]


def frame(t, fi=0):
    sh = shot_at(t)
    im, grade = render_shot(sh, t, fi)
    im = post(im, grade, fi)
    if t < L("acik")["start"] - 0.08:  # cover: title on the first shot
        im.alpha_composite(cover_title())
    if sh["kind"] != "card":
        sl = sub_at(t)
        if sl is not None:
            im.alpha_composite(sl)
    return im.convert("RGB")


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "sheet"
    os.makedirs(BUILD, exist_ok=True)
    if cmd == "still":
        for a in sys.argv[2:]:
            t = float(a)
            frame(t, int(t * FPS)).save(os.path.join(BUILD, f"still_{t:06.2f}.png"))
            print(os.path.join(BUILD, f"still_{t:06.2f}.png"))
    elif cmd == "sheet":
        ims = [frame((sh["t0"] + sh["t1"]) / 2, k) for k, sh in enumerate(SHOTS)]
        cols = 9
        rows = (len(ims) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * 216, rows * 384))
        for k, im in enumerate(ims):
            sheet.paste(im.resize((216, 384)), ((k % cols) * 216, (k // cols) * 384))
        sheet.save(os.path.join(BUILD, "sheet.jpg"), quality=88)
        for k, sh in enumerate(SHOTS):
            print(k, f"{sh['t0']:6.2f}-{sh['t1']:6.2f}", sh["kind"], sh.get("who") or sh.get("fn") or sh.get("card"),
                  sh.get("mood", ""))
    elif cmd == "video":
        n = int(DUR * FPS)
        out = os.path.join(BUILD, "video.mp4")
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                              "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                              "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for fi in range(n):
            p.stdin.write(frame(fi / FPS, fi).tobytes())
            if fi % 150 == 0:
                print(f"  {fi}/{n}", flush=True)
        p.stdin.close()
        p.wait()
        print(out, f"{n / FPS:.2f}s")


if __name__ == "__main__":
    main()
