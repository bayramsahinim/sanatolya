"""Kimse Bilmeyecek ep. 1 renderer: the illustrated panels (panels.py) cut to the voice timeline, with camera moves,
light effects, subtitles and title/end cards -> build/kimse_bilmeyecek/video.mp4 (silent; mix.py adds the audio).

usage:
  python -m episodes.kimse_bilmeyecek.render still 12.3 40.5   -> build/kimse_bilmeyecek/still_*.png
  python -m episodes.kimse_bilmeyecek.render sheet               -> build/kimse_bilmeyecek/sheet.jpg (one frame per shot)
  python -m episodes.kimse_bilmeyecek.render video               -> build/kimse_bilmeyecek/video.mp4
"""
import functools
import json
import math
import os
import random
import re
import subprocess
import sys

import cairo
import cv2
import numpy as np
from PIL import Image

from episodes.kimse_bilmeyecek.panels import panel
from episodes.kimse_bilmeyecek.script import LINES
from episodes.kimse_bilmeyecek.style_test import H, W, fill, font, hexc, new, pil, stroke

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUILD = os.path.join(ROOT, "build", "kimse_bilmeyecek")
FPS = 30
TL = json.load(open(os.path.join(BUILD, "timeline.json")))
LN = {e["id"]: e for e in TL["lines"]}
SCRIPT = {l[0]: l[2] for l in LINES}
END_CARD = 3.0


def S(i):
    return LN[i]["start"]


def E(i):
    return LN[i]["end"]


def WI(line, k):
    """Start of the k-th word Whisper found in a line (by index: Whisper misspells some names)."""
    return TL["words"][line][k][1]


NAME = {"ZEHRA": ("ZEHRA", "#A9C4E0"), "NERMIN": ("NERMİN HANIM", "#F08A98"), "KENAN": ("KENAN BEY", "#E2C890"),
        "KAAN": ("KAAN", "#9FD8B4"), "SELIN": ("SELİN", "#F6AECF"), "FIKRIYE": ("FİKRİYE ABLA", "#EBC27E"),
        "NAZLI": ("ANNESİ NAZLI", "#E6D2A8")}


# ------------------------------------------------------------------ shot list
def shot(t0, t1, p, a, b, **fx):
    """a, b: camera at the start / end of the shot: (cx, cy, zoom) in panel coordinates (0..1); zoom 1 = full width.
    fx: keys=[(t, (cx, cy, z)), ...] extra camera keyframes; dust, rain, sepia, flash, shake, xin (dissolve-in s)."""
    return dict(t0=t0, t1=t1, p=p, a=a, b=b, **fx)


def shots():
    """Shot list v2 (Dec 19, after the GPT review): reaction shots, bridge shots between rooms, the bracelet's path
    (her wrist -> pulled off -> dropped on the table -> taken back), day -> night before the corridor, gentler moves."""
    s = []
    c = [0.0]

    def add(t1, p, a, b, **fx):
        s.append(shot(c[0], t1, p, a, b, **fx))
        c[0] = t1

    D = dict(dust=True)
    SEP = dict(sepia=True)
    # -- morning: tea
    add(WI("hook", 3) - 0.1, "1a", (0.5, 0.4, 1.0), (0.48, 0.34, 1.08), **D)          # Babam beni tanımıyor.
    add(S("acik") - 0.1, "1c", (0.45, 0.56, 1.04), (0.43, 0.6, 1.14), **D)             # Ben ona her sabah çay...
    add(E("acik") + 0.12, "1b", (0.46, 0.34, 1.12), (0.46, 0.31, 1.18), **D)           # Zehra kızım, açık olsun.
    add(WI("anne", 4) - 0.1, "1d", (0.5, 0.42, 1.0), (0.5, 0.38, 1.07), **D)           # Biliyorum. Annem hep...
    add(E("anne") + 0.1, "13d", (0.42, 0.55, 1.12), (0.5, 0.55, 1.12), **D)            # Baban çayı açık içer. (wide)
    add(WI("neden", 8) - 0.1, "8c", (0.4, 0.55, 1.08), (0.55, 0.55, 1.08), **D)        # Bu eve tek bir şeyi...
    add(E("neden") + 0.12, "1b", (0.5, 0.55, 1.0), (0.48, 0.5, 1.05), **D)             # Babam, anneme yapılanları...
    # v6 (user: "more cinematic, show the yalı longer, like a series opening"): one continuous move from the
    # water and the ferry across to the yalı and back out to the full view; the title fades in once it is revealed
    # v7: the user's Veo clip of the yalı (made from panel 8b): real motion, mist, ferries, gulls; its own sound unused
    add(S("gecmis") - 0.06, "8b", (0.5, 0.5, 1.0), (0.5, 0.5, 1.04), card="title", card_in=(2.6, 3.8), xin=0.6,
        clip="yali_veo.mp4", clip_t0=2.0)
    # -- 22 years ago
    add(WI("gecmis", 8) - 0.1, "2a", (0.5, 0.34, 1.06), (0.5, 0.3, 1.12), xin=0.35, **SEP)
    add(WI("gecmis", 11) - 0.1, "10a", (0.5, 0.55, 1.04), (0.48, 0.6, 1.12), **SEP)    # hamile + the bracelet
    add(S("kapi") - 0.05, "2b", (0.52, 0.5, 1.0), (0.58, 0.46, 1.1), rain=True, **SEP)
    add(WI("kapi", 4) - 0.06, "2c", (0.45, 0.5, 1.0), (0.43, 0.47, 1.06), rain=True, **SEP)
    # -- the breakfast
    add(E("kapi") + 0.2, "2d", (0.55, 0.34, 1.08), (0.53, 0.3, 1.14), xin=0.45)         # şimdi karşımda oturuyor
    # v5 (user: "when did she serve, when did Nermin see it?"): Zehra serves Nermin, Nermin's eye goes to the wrist
    add(WI("servis", 3) - 0.08, "13d", (0.56, 0.48, 1.8), (0.57, 0.47, 1.9), **D)      # Çayını önüne koydum.
    add(E("servis") + 0.1, "3b", (0.44, 0.52, 1.1), (0.4, 0.56, 1.45), **D)            # Gözü, bileğime takıldı.
    add(WI("bilezik", 7) - 0.06, "3a", (0.5, 0.42, 1.0), (0.5, 0.4, 1.06))             # Senin kolunda... ne işi var?
    add(S("klasik") - 0.1, "3a", (0.48, 0.3, 1.35), (0.48, 0.28, 1.42))                 # Kimden çaldın bunu?
    add(E("klasik") + 0.15, "3c", (0.46, 0.34, 1.04), (0.46, 0.31, 1.1))                # Anneciğim, bir de...
    add(WI("gurur", 6) - 0.08, "3d", (0.5, 0.42, 1.0), (0.5, 0.36, 1.1), **D)           # Ben kimseden...
    add(S("kural") - 0.1, "3b", (0.42, 0.56, 1.35), (0.42, 0.57, 1.45), **D)            # Bu bileziği bana annem verdi.
    add(WI("kural", 2) - 0.05, "3a", (0.5, 0.3, 1.5), (0.5, 0.29, 1.58), shake=6)      # Çıkar şunu.
    add(S("yeter") - 0.06, "10b", (0.55, 0.45, 1.05), (0.55, 0.45, 1.12), shake=8)     # Hemen! (pulled off)
    add(S("askim") - 0.08, "4b", (0.5, 0.28, 1.12), (0.52, 0.24, 1.22), shake=7)       # Anne, yeter!
    add(WI("askim", 1) - 0.08, "4c", (0.45, 0.38, 1.04), (0.45, 0.35, 1.1))            # Aşkım?
    # v5 (user: the glass came from nowhere): Selin, glass in hand, lets it fall on purpose and orders Zehra to
    # pick it up; Kaan kneels to help her. No flash, a small shake only.
    add(E("askim") + 0.12, "3c", (0.5, 0.42, 1.1), (0.52, 0.46, 1.2))                  # Hizmetçiyi mi savunuyorsun?
    add(S("dusur") - 0.1, "4d", (0.48, 0.58, 1.12), (0.5, 0.58, 1.02), shake=5)        # the glass breaks
    add(E("dusur") + 0.15, "11b", (0.5, 0.4, 1.04), (0.5, 0.42, 1.12))                 # Ay, elimden kaydı. Toplasana.
    add(WI("yaklas", 3) - 0.08, "11a", (0.5, 0.55, 1.0), (0.5, 0.5, 1.12))             # Bana ilk kez biri... (both kneel)
    add(WI("yaklas", 6) - 0.08, "5a", (0.5, 0.45, 1.0), (0.5, 0.43, 1.08))             # hands on the glass
    add(E("yaklas") + 0.25, "5b", (0.42, 0.38, 1.06), (0.4, 0.33, 1.16))               # ...ağabeyim olabilirdi.
    # -- kitchen
    add(WI("benzer", 2) - 0.1, "13c", (0.45, 0.5, 1.0), (0.5, 0.48, 1.06), **D)        # Ağlama kuzum.
    add(WI("benzer", 7) - 0.1, "5c", (0.5, 0.52, 1.0), (0.5, 0.48, 1.08), **D)         # Sen birine öyle...
    add(E("benzer") + 0.2, "5c", (0.56, 0.4, 1.4), (0.58, 0.39, 1.48), **D)            # Nazlı'ya. Allah rahmet...
    add(WI("yasiyor", 5) - 0.1, "5d", (0.5, 0.42, 1.0), (0.5, 0.38, 1.1))              # Rahmetli mi? ...
    add(S("donus") - 0.2, "5d", (0.5, 0.3, 1.55), (0.5, 0.29, 1.65))                   # Bu evde herkes...
    # -- back at the table (v5: Zehra says she came back and Kenan was there; Nermin puts the bracelet down)
    add(WI("donus", 5) - 0.08, "13d", (0.3, 0.55, 1.5), (0.27, 0.55, 1.62), **D)       # Salona döndüğümde babam...
    add(S("nereden") - 0.1, "10c", (0.47, 0.88, 1.72), (0.46, 0.88, 1.8), **D)         # Nermin Hanım, bileziği...
    add(S("kolundan") - 0.12, "9b", (0.5, 0.45, 1.0), (0.5, 0.42, 1.05))               # Bu bilezik. Bu nereden çıktı?
    add(S("adi") - 0.12, "9c", (0.5, 0.45, 1.0), (0.5, 0.42, 1.05))                    # Hizmetçinin kolundan...
    add(S("nazli") - 0.15, "9d", (0.5, 0.42, 1.0), (0.5, 0.38, 1.06))                  # Kızım, annenin adı ne?
    # v6 (user: the mother's warning is not 22 years ago): Zehra is a girl in this picture, so "years ago"
    add(S("ayse") - 0.3, "11d", (0.5, 0.45, 1.04), (0.48, 0.4, 1.12), xin=0.3, label="YILLAR ÖNCE", **SEP)
    add(S("korku") - 0.08, "11c", (0.5, 0.36, 1.1), (0.5, 0.33, 1.18))                 # Ayşe.
    add(WI("korku", 3) - 0.06, "7b", (0.47, 0.32, 1.1), (0.45, 0.29, 1.16))            # Babam bana bakmadı.
    add(E("korku") + 0.15, "9c", (0.5, 0.4, 1.06), (0.5, 0.4, 1.1))                    # Karısına baktı. Korkuyla.
    # -- bridge: she takes the bracelet back, night falls, the corridor
    t_b = E("korku") + 0.15
    gap = S("burada") - 0.1 - t_b
    add(t_b + gap * 0.33, "10d", (0.5, 0.55, 1.0), (0.5, 0.52, 1.06))
    add(t_b + gap * 0.66, "13a", (0.5, 0.5, 1.0), (0.5, 0.5, 1.05), xin=0.3)
    add(S("burada") - 0.1, "13b", (0.55, 0.5, 1.0), (0.55, 0.48, 1.06), xin=0.25)
    add(S("tanima") - 0.1, "12a", (0.5, 0.45, 1.0), (0.5, 0.38, 1.2))                  # Annen de yıllar önce...
    add(E("tanima") + 0.3, "12b", (0.48, 0.38, 1.06), (0.47, 0.33, 1.16))              # Siz... annemi nereden...
    add(S("tanidim") - 0.15, "12c", (0.5, 0.42, 1.02), (0.5, 0.36, 1.18))              # (silence) Beni kandırabileceğini
    add(S("kizi") - 0.1, "7d", (0.5, 0.45, 1.0), (0.5, 0.43, 1.08))                    # Seni bu eve adım attığın gün...
    add(E("kizi") + 0.15, "7d", (0.5, 0.47, 1.9), (0.5, 0.47, 2.0))                    # Nazlı'nın kızı. (her eyes)
    add(c[0] + 1.7, "12d", (0.5, 0.42, 1.08), (0.5, 0.36, 1.28))                       # Zehra: eyes wide
    add(c[0] + 0.7, "12d", (0.5, 0.36, 1.28), (0.5, 0.36, 1.28), card="black")
    add(c[0] + END_CARD, "8d", (0.5, 0.5, 1.0), (0.5, 0.5, 1.05), card="end", xin=0.4)
    for k in range(len(s)):
        assert s[k]["t1"] > s[k]["t0"] + 0.25, (k, s[k]["p"], s[k]["t0"], s[k]["t1"])
    return s


SHOTS = shots()
DUR = SHOTS[-1]["t1"]


# ------------------------------------------------------------------ camera
def smooth(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def cam_at(sh, t):
    keys = [(sh["t0"], sh["a"])] + sorted(sh.get("keys", [])) + [(sh["t1"], sh["b"])]
    for (ta, ca), (tb, cb) in zip(keys, keys[1:]):
        if t <= tb:
            u = smooth((t - ta) / max(1e-6, tb - ta))
            return tuple(x + (y - x) * u for x, y in zip(ca, cb))
    return keys[-1][1]


def view(img, cx, cy, z, dx=0.0, dy=0.0):
    ph, pw = img.shape[:2]
    z = max(z, pw * H / W / ph * 1.001)  # never show past the panel's top/bottom
    vw = pw / z
    vh = vw * H / W
    x0 = min(max(cx * pw - vw / 2, 0), pw - vw)
    y0 = min(max(cy * ph - vh / 2, 0), ph - vh)
    s = W / vw
    M = np.float32([[s, 0, -s * x0 + dx], [0, s, -s * y0 + dy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


@functools.lru_cache(maxsize=8)
def panel_np(key):
    return np.asarray(panel(key))


# ------------------------------------------------------------------ effects
_YY, _XX = np.mgrid[0:H, 0:W]
_D = np.sqrt(((_XX - W / 2) / (W * 0.62)) ** 2 + ((_YY - H * 0.46) / (H * 0.62)) ** 2)
VIG = (1 - 0.42 * np.clip(_D - 0.4, 0, 1) ** 1.5)[..., None].astype(np.float32)
VIG_SEP = (1 - 0.8 * np.clip(_D - 0.3, 0, 1) ** 1.4)[..., None].astype(np.float32)
GRAIN = [np.random.default_rng(k).normal(0, 1, (H // 2, W // 2)).astype(np.float32) for k in range(8)]
del _YY, _XX, _D


def grain(fi, amt):
    return cv2.resize(GRAIN[fi % 8], (W, H), interpolation=cv2.INTER_LINEAR)[..., None] * amt


def sepia(a, fi):
    l = a @ np.float32([0.3, 0.59, 0.11])
    l = 0.1 + 0.82 * l
    out = np.stack([l * 1.02 + 0.03, l * 0.88 + 0.02, l * 0.68], -1)
    flick = 1 + 0.03 * math.sin(fi * 2.7) + 0.02 * math.sin(fi * 7.1)
    return out * flick * VIG_SEP + grain(fi, 0.045)


def dust_layer(t, seed=3):
    s, c = new()
    rnd = random.Random(seed)
    for k in range(26):
        x0, y0 = rnd.random() * W, rnd.random() * H
        sp = 12 + rnd.random() * 22
        r = 3 + rnd.random() * 7
        x = (x0 + math.sin(t * 0.4 + k) * 40) % W
        y = (y0 - t * sp) % H
        a = 0.16 + 0.14 * math.sin(t * 1.3 + k * 1.7) ** 2
        g = cairo.RadialGradient(x, y, 0, x, y, r)
        g.add_color_stop_rgba(0, 1, 0.93, 0.78, a)
        g.add_color_stop_rgba(1, 1, 0.93, 0.78, 0)
        c.arc(x, y, r, 0, 2 * math.pi)
        c.set_source(g)
        c.fill()
    return pil(s)


def rain_layer(fi):
    s, c = new()
    rnd = random.Random(fi * 7919)
    for _ in range(140):
        x, y = rnd.random() * W, rnd.random() * H
        ln = 40 + rnd.random() * 50
        c.move_to(x, y)
        c.line_to(x - ln * 0.18, y + ln)
        stroke(c, (0.95, 0.92, 0.85, 0.10 + rnd.random() * 0.12), 1.6)
    return pil(s)


@functools.lru_cache(None)
def label_layer(text="22 YIL ÖNCE"):
    s, c = new()
    c.save()
    c.translate(W / 2, 150)
    c.rotate(-0.02)
    font(c, "Special Elite", 52)
    e = c.text_extents(text)
    c.rectangle(-e.x_advance / 2 - 40, -50, e.x_advance + 80, 88)
    fill(c, hexc("#EDE4CC", 0.92))
    font(c, "Special Elite", 52)
    c.move_to(-e.x_advance / 2, 14)
    c.text_path(text)
    fill(c, hexc("#2A2118"))
    c.restore()
    return pil(s)


def _gold_text(c, t, x, y, size, family="Playfair Display", bold=True):
    font(c, family, size, bold)
    e = c.text_extents(t)
    x = x - e.x_advance / 2
    g = cairo.LinearGradient(0, y - size, 0, y)
    g.add_color_stop_rgb(0, *hexc("#F8E6B0")[:3])
    g.add_color_stop_rgb(1, *hexc("#B8873A")[:3])
    c.move_to(x, y)
    c.text_path(t)
    stroke(c, (0, 0, 0, 0.55), 8, keep=True)
    c.set_source(g)
    c.fill()


@functools.lru_cache(None)
def card_layer(kind):
    s, c = new()
    if kind == "title":
        g = cairo.LinearGradient(0, 1260, 0, 1820)
        g.add_color_stop_rgba(0, 0, 0, 0, 0)
        g.add_color_stop_rgba(0.5, 0, 0, 0, 0.45)
        g.add_color_stop_rgba(1, 0, 0, 0, 0)
        c.rectangle(0, 1260, W, 560)
        c.set_source(g)
        c.fill()
        font(c, "Special Elite", 40)
        t = "1 .  B Ö L Ü M"
        e = c.text_extents(t)
        c.move_to(W / 2 - e.x_advance / 2, 1430)
        c.text_path(t)
        fill(c, hexc("#E8D49A"))
        _gold_text(c, "KİMSE", W / 2, 1550, 112)
        _gold_text(c, "BİLMEYECEK", W / 2, 1670, 112)
    else:
        c.rectangle(0, 0, W, H)
        c.set_source_rgba(0.02, 0.025, 0.04, 0.72)
        c.fill()
        _gold_text(c, "KİMSE", W / 2, 820, 104)
        _gold_text(c, "BİLMEYECEK", W / 2, 935, 104)
        c.move_to(W / 2 - 130, 995)
        c.line_to(W / 2 + 130, 995)
        stroke(c, hexc("#C9A45A", 0.75), 2)
        font(c, "Special Elite", 62)
        t = "2. BÖLÜM YARIN"
        e = c.text_extents(t)
        c.move_to(W / 2 - e.x_advance / 2, 1100)
        c.text_path(t)
        fill(c, hexc("#EEDDB0"))
        font(c, "Inter", 42, True)
        t = "Takip et, kaçırma."
        e = c.text_extents(t)
        c.move_to(W / 2 - e.x_advance / 2, 1200)
        c.text_path(t)
        fill(c, hexc("#B8B8C4"))
    return pil(s)


# ------------------------------------------------------------------ subtitles
def sentences(line):
    """Script sentences of a line timed by Whisper's words (mapped by position: Whisper spells some words its way)."""
    text = SCRIPT[line]
    parts = [p for p in re.split(r"(?<=[.?!:])\s+", text) if p]
    ws = TL["words"][line]
    n_script = sum(len(p.split()) for p in parts)
    out, k = [], 0
    for p in parts:
        i0 = min(len(ws) - 1, round(k / n_script * len(ws)))
        k += len(p.split())
        i1 = max(i0 + 1, round(k / n_script * len(ws)))
        out.append((p, ws[i0][1], ws[i1 - 1][2]))
    merged = []  # very short pieces join the next one ("Anne, yeter!" stays one card)
    for p, a, b in out:
        if merged and len(merged[-1][0]) < 12 and len(p) < 30:
            q, a0, _ = merged.pop()
            merged.append((q + " " + p, a0, b))
        else:
            merged.append((p, a, b))
    return merged


SUBS = [(p, a, b, e["speaker"]) for e in TL["lines"] for p, a, b in sentences(e["id"])]


@functools.lru_cache(None)
def sub_layer(text, speaker, show_name=True):
    s, c = new()
    inner = speaker == "ZEHRA_IC"
    slant = cairo.FONT_SLANT_ITALIC if inner or speaker == "NAZLI" else cairo.FONT_SLANT_NORMAL
    c.select_font_face("Inter", slant, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(54)
    lines, cur = [], ""
    for w in text.split():
        trial = (cur + " " + w).strip()
        if c.text_extents(trial).x_advance > 880 and cur:
            lines.append(cur)
            cur = w
        else:
            cur = trial
    lines.append(cur)
    y0 = 1420 - (len(lines) - 1) * 34
    g = cairo.LinearGradient(0, y0 - 330, 0, H)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(0.4, 0, 0, 0, 0.5)
    g.add_color_stop_rgba(1, 0, 0, 0, 0.72)
    c.rectangle(0, y0 - 330, W, H)
    c.set_source(g)
    c.fill()
    if not inner and show_name:
        nm, col = NAME[speaker]
        font(c, "Inter", 38, True)
        e = c.text_extents(nm)
        c.move_to(W / 2 - e.x_advance / 2, y0 - 76)
        c.text_path(nm)
        stroke(c, (0, 0, 0, 0.8), 8, keep=True)
        fill(c, hexc(col))
    c.select_font_face("Inter", slant, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(54)
    for k, ln in enumerate(lines):
        e = c.text_extents(ln)
        x, y = W / 2 - e.x_advance / 2, y0 + k * 68
        c.move_to(x, y)
        c.text_path(ln)
        stroke(c, (0, 0, 0, 0.75), 7, keep=True)
        fill(c, hexc("#FFFFFF" if not inner else "#E4ECF8"))
    return pil(s)


def sub_at(t):
    for k, (txt, a, b, spk) in enumerate(SUBS):
        nxt = SUBS[k + 1][1] if k + 1 < len(SUBS) else b + 1
        cut = min([sh["t0"] for sh in SHOTS if sh["t0"] >= b - 0.02] + [b + 0.4])  # never past the next cut
        if a - 0.06 <= t < min(b + 0.4, nxt - 0.03, cut):
            prev = SUBS[k - 1][3] if k > 0 else None
            return sub_layer(txt, spk, spk != prev)
    return None


# ------------------------------------------------------------------ frames
CLIP_DIR = os.path.join(ROOT, "assets", "video", "kimse")


@functools.lru_cache(maxsize=4)
def _clip_frames(name):
    """A video clip as 30 fps frames at 1080x1920 (extracted once into build/)."""
    out = os.path.join(BUILD, "clips", os.path.splitext(name)[0])
    if not os.path.exists(os.path.join(out, "done")):
        os.makedirs(out, exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(CLIP_DIR, name), "-vf",
                        f"fps=30,scale={W}:{H}:flags=lanczos", "-q:v", "2", os.path.join(out, "%04d.jpg")], check=True)
        open(os.path.join(out, "done"), "w").close()
    return sorted(f for f in os.listdir(out) if f.endswith(".jpg")), out


@functools.lru_cache(maxsize=8)
def clip_np(name, t):
    files, out = _clip_frames(name)
    i = min(len(files) - 1, max(0, int(round(t * 30))))
    return np.asarray(Image.open(os.path.join(out, files[i])).convert("RGB"))


def render_shot(sh, t, fi):
    u = t - sh["t0"]
    cx, cy, z = cam_at(sh, t)
    dx = math.sin(t * 0.9) * 3 + math.sin(t * 2.3) * 1.5
    dy = math.cos(t * 0.7) * 3
    if sh.get("shake") and u < 0.45:
        amp = sh["shake"] * (1 - u / 0.45) ** 2
        dx += amp * math.sin(fi * 2.9)
        dy += amp * math.cos(fi * 3.7)
    src = clip_np(sh["clip"], sh.get("clip_t0", 0.0) + u) if sh.get("clip") else panel_np(sh["p"])
    a = view(src, cx, cy, z, dx, dy).astype(np.float32) / 255
    if sh.get("sepia"):
        a = sepia(a, fi)
    else:
        a = a * VIG + grain(fi, 0.022)
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    if sh.get("dust"):
        im.alpha_composite(dust_layer(t))
    if sh.get("rain"):
        im.alpha_composite(rain_layer(fi))
    if sh.get("sepia"):
        im.alpha_composite(label_layer(sh.get("label", "22 YIL ÖNCE")))
    if sh.get("card") == "black":
        return Image.new("RGBA", (W, H), (0, 0, 0, 255))
    if sh.get("card"):
        L = card_layer(sh["card"])
        a0, a1 = sh.get("card_in", (0.0, 0.35))  # seconds into the shot
        k = float(np.clip((u - a0) / (a1 - a0), 0, 1))
        if k < 1:
            L = L.copy()
            L.putalpha(L.getchannel("A").point(lambda v: int(v * k)))
        im.alpha_composite(L)
    if sh.get("flash") and u < 0.2:
        im = Image.blend(im, Image.new("RGBA", (W, H), (255, 250, 240, 255)), 0.85 * (1 - u / 0.2))
    return im


def shot_index(t):
    for i, sh in enumerate(SHOTS):
        if sh["t0"] <= t < sh["t1"]:
            return i
    return len(SHOTS) - 1


def frame(t, fi=0):
    i = shot_index(t)
    sh = SHOTS[i]
    im = render_shot(sh, t, fi)
    if sh.get("xin") and i > 0 and t - sh["t0"] < sh["xin"]:
        prev = render_shot(SHOTS[i - 1], t, fi)
        im = Image.blend(prev, im, smooth((t - sh["t0"]) / sh["xin"]))
    if t >= DUR - 0.25:  # the last frames ease to black
        im = Image.blend(im, Image.new("RGBA", (W, H), (0, 0, 0, 255)), min(1, (t - (DUR - 0.25)) / 0.25))
    if not sh.get("card"):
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
            p = os.path.join(BUILD, f"still_{t:06.2f}.png")
            frame(t, int(t * FPS)).save(p)
            print(p)
    elif cmd == "sheet":
        ts = [(sh["t0"] + sh["t1"]) / 2 for sh in SHOTS]
        ims = [frame(t, int(t * FPS)) for t in ts]
        cols = 9
        rows = (len(ims) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * 216, rows * 384))
        for k, im in enumerate(ims):
            sheet.paste(im.resize((216, 384)), ((k % cols) * 216, (k // cols) * 384))
        sheet.save(os.path.join(BUILD, "sheet.jpg"), quality=88)
        for k, sh in enumerate(SHOTS):
            print(k, f"{sh['t0']:6.2f}-{sh['t1']:6.2f}", sh["p"], sh.get("card", ""))
    elif cmd == "video":
        n = int(round(DUR * FPS))
        out = os.path.join(BUILD, "video.mp4")
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                              "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                              "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for fi in range(n):
            p.stdin.write(frame(fi / FPS, fi).tobytes())
            if fi % 300 == 0:
                print(f"  {fi}/{n}", flush=True)
        p.stdin.close()
        p.wait()
        print(out, f"{n / FPS:.2f}s")


if __name__ == "__main__":
    main()
