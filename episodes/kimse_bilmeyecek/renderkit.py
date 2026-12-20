"""Shared renderer for Kimse Bilmeyecek episodes 2+ (ep. 1 keeps its own render.py, already published).

An episode builds an Episode(build_dir, lines, number, shots_fn) where shots_fn(ep) returns the shot list, written
against ep.S / ep.E / ep.WI (line start / end / k-th word start from the voice timeline). Panels come from panels.py
(the AI grids, keys like "21c"); camera moves, light effects, subtitles and title / end cards are drawn here.

Shot fx: keys=[(t, (cx, cy, z)), ...], dust, rain, sepia, mono (recap look), label="...", shake, flash,
xin (dissolve-in seconds), card ("title" | "black" | "end"), card_in=(a, b) seconds into the shot, clip / clip_t0.
Depth and camera (revision 2, all opt-in): par (2.5D parallax: the figure cut out with rembg moves against an
inpainted background), dof (background blur in px), focus=(t0, t1) (focus pulls from the background to the figure
or back with a negative dof), hand (handheld drift in px), mblur (motion-blur sub-frames), light=(a, b) (exposure
ramp), grade ("cold" | "warm" | "past" | "night"), dark (fade in from black, seconds).
Episode(sub_style="v2"): larger subtitles, no speaker names, at most two lines, kept clear of the Reels/Shorts UI.
"""
import functools
import json
import math
import os
import random
import re
import subprocess

import cairo
import cv2
import numpy as np
from PIL import Image

from episodes.kimse_bilmeyecek.panels import panel
from episodes.kimse_bilmeyecek.style_test import H, W, fill, font, hexc, new, pil, stroke

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FPS = 30
END_CARD = 3.0
NAME = {"ZEHRA": ("ZEHRA", "#A9C4E0"), "NERMIN": ("NERMİN HANIM", "#F08A98"), "KENAN": ("KENAN BEY", "#E2C890"),
        "KAAN": ("KAAN", "#9FD8B4"), "SELIN": ("SELİN", "#F6AECF"), "FIKRIYE": ("FİKRİYE ABLA", "#EBC27E"),
        "NAZLI": ("ANNESİ NAZLI", "#E6D2A8")}


def shot(t0, t1, p, a, b, **fx):
    """a, b: camera at the start / end of the shot: (cx, cy, zoom) in panel coordinates (0..1); zoom 1 = full width."""
    return dict(t0=t0, t1=t1, p=p, a=a, b=b, **fx)


class Shots:
    """Builder: each add() ends the current shot at t1 and starts the next one there."""

    def __init__(self):
        self.s, self.t = [], 0.0

    def add(self, t1, p, a, b, **fx):
        self.s.append(shot(self.t, t1, p, a, b, **fx))
        self.t = t1

    def done(self):
        for k, sh in enumerate(self.s):
            assert sh["t1"] > sh["t0"] + 0.25, (k, sh["p"], sh["t0"], sh["t1"])
        return self.s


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


LAYER_DIR = os.path.join(ROOT, "build", "kimse_bilmeyecek", "layers")


@functools.lru_cache(None)
def _rembg():
    from rembg import new_session
    return new_session("isnet-general-use")


@functools.lru_cache(maxsize=6)
def layers(key):
    """(figure RGBA, background RGB) of a panel for 2.5D parallax: the figure cut out with rembg, the hole it leaves in
    the background inpainted (only its edges ever show, the figure moves a few percent). Cached as PNGs."""
    os.makedirs(LAYER_DIR, exist_ok=True)
    pm, pb = os.path.join(LAYER_DIR, f"{key}_mask.png"), os.path.join(LAYER_DIR, f"{key}_bg.png")
    img = panel_np(key)
    if not (os.path.exists(pm) and os.path.exists(pb)):
        from rembg import remove
        m = np.asarray(remove(Image.fromarray(img), session=_rembg(), only_mask=True, post_process_mask=True))
        m = cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3), np.uint8)), (0, 0), 1.5)
        hole = cv2.dilate((m > 40).astype(np.uint8) * 255, np.ones((31, 31), np.uint8))
        q = 4
        small = cv2.resize(img, None, fx=1 / q, fy=1 / q, interpolation=cv2.INTER_AREA)
        hs = cv2.resize(hole, (small.shape[1], small.shape[0]), interpolation=cv2.INTER_NEAREST)
        fillv = cv2.inpaint(cv2.cvtColor(small, cv2.COLOR_RGB2BGR), hs, 9, cv2.INPAINT_TELEA)
        fillv = cv2.resize(cv2.cvtColor(fillv, cv2.COLOR_BGR2RGB), (img.shape[1], img.shape[0]),
                           interpolation=cv2.INTER_CUBIC)
        k = (cv2.GaussianBlur(hole, (0, 0), 6) / 255.0)[..., None]
        bg = (img * (1 - k) + fillv * k).astype(np.uint8)
        Image.fromarray(m).save(pm)
        Image.fromarray(bg).save(pb)
    m = np.asarray(Image.open(pm).convert("L"))
    bg = np.asarray(Image.open(pb).convert("RGB"))
    return np.dstack([img, m]), bg


def grade(a, kind):
    l = (a @ np.float32([0.3, 0.59, 0.11]))[..., None]
    if kind == "cold":      # threat: cool, a little less colour, skin kept (no hue shift, only a tint)
        return (a * 0.88 + l * 0.12) * np.float32([0.95, 0.99, 1.06])
    if kind == "warm":      # the kitchen at night, the closeness
        return a * np.float32([1.05, 1.0, 0.93])
    if kind == "night":
        return (a * 0.9 + l * 0.1) * np.float32([0.93, 0.97, 1.05]) * 0.94
    if kind == "past":      # 22 years ago: faded and warm, lifted blacks (softer than the old sepia)
        out = (a * 0.5 + l * 0.5) * np.float32([1.07, 0.98, 0.84])
        return 0.05 + out * 0.88
    return a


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
    l = 0.1 + 0.82 * (a @ np.float32([0.3, 0.59, 0.11]))
    out = np.stack([l * 1.02 + 0.03, l * 0.88 + 0.02, l * 0.68], -1)
    flick = 1 + 0.03 * math.sin(fi * 2.7) + 0.02 * math.sin(fi * 7.1)
    return out * flick * VIG_SEP + grain(fi, 0.045)


def mono(a, fi):
    """Recap look: cold, nearly grey, darker edges (clearly 'before', not the sepia of the 22-years-ago flashback)."""
    l = (a @ np.float32([0.3, 0.59, 0.11]))[..., None]
    out = l * 0.8 + a * 0.2
    out = out * np.float32([0.94, 0.98, 1.06])
    return out * VIG_SEP + grain(fi, 0.03)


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
def label_layer(text):
    s, c = new()
    c.save()
    c.translate(W / 2, 150)
    c.rotate(-0.02)
    font(c, "Special Elite", 52)
    e = c.text_extents(text)
    c.rectangle(-e.x_advance / 2 - 40, -50, e.x_advance + 80, 88)
    fill(c, hexc("#EDE4CC", 0.92))
    c.move_to(-e.x_advance / 2, 14)
    c.text_path(text)
    fill(c, hexc("#2A2118"))
    c.restore()
    return pil(s)


def gold_text(c, t, x, y, size, family="Playfair Display", bold=True):
    font(c, family, size, bold)
    e = c.text_extents(t)
    g = cairo.LinearGradient(0, y - size, 0, y)
    g.add_color_stop_rgb(0, *hexc("#F8E6B0")[:3])
    g.add_color_stop_rgb(1, *hexc("#B8873A")[:3])
    c.move_to(x - e.x_advance / 2, y)
    c.text_path(t)
    stroke(c, (0, 0, 0, 0.55), 8, keep=True)
    c.set_source(g)
    c.fill()


def _centered(c, t, y, family, size, rgba, bold=False):
    font(c, family, size, bold)
    e = c.text_extents(t)
    c.move_to(W / 2 - e.x_advance / 2, y)
    c.text_path(t)
    fill(c, rgba)


@functools.lru_cache(None)
def card_layer(kind, number):
    s, c = new()
    if kind == "title":
        # upper third, so the subtitles below keep running (the story does not stop for the title)
        g = cairo.LinearGradient(0, 380, 0, 900)
        g.add_color_stop_rgba(0, 0, 0, 0, 0)
        g.add_color_stop_rgba(0.5, 0, 0, 0, 0.5)
        g.add_color_stop_rgba(1, 0, 0, 0, 0)
        c.rectangle(0, 380, W, 520)
        c.set_source(g)
        c.fill()
        _centered(c, " .  ".join([str(number), "B Ö L Ü M"]), 560, "Special Elite", 40, hexc("#E8D49A"))
        gold_text(c, "KİMSE", W / 2, 680, 112)
        gold_text(c, "BİLMEYECEK", W / 2, 800, 112)
    elif kind == "end":
        c.rectangle(0, 0, W, H)
        c.set_source_rgba(0.02, 0.025, 0.04, 0.72)
        c.fill()
        gold_text(c, "KİMSE", W / 2, 820, 104)
        gold_text(c, "BİLMEYECEK", W / 2, 935, 104)
        c.move_to(W / 2 - 130, 995)
        c.line_to(W / 2 + 130, 995)
        stroke(c, hexc("#C9A45A", 0.75), 2)
        _centered(c, f"{number + 1}. BÖLÜM YARIN", 1100, "Special Elite", 62, hexc("#EEDDB0"))
        _centered(c, "Takip et, kaçırma.", 1200, "Inter", 42, hexc("#B8B8C4"), bold=True)
    return pil(s)


# ------------------------------------------------------------------ subtitles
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
        c.move_to(W / 2 - e.x_advance / 2, y0 + k * 68)
        c.text_path(ln)
        stroke(c, (0, 0, 0, 0.75), 7, keep=True)
        fill(c, hexc("#FFFFFF" if not inner else "#E4ECF8"))
    return pil(s)


SUB2_SIZE, SUB2_W, SUB2_LH, SUB2_Y = 60, 780, 74, 1430   # y: baseline of the last line, above the Reels caption


def _sub2_font(c, inner):
    c.select_font_face("Inter", cairo.FONT_SLANT_ITALIC if inner else cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(SUB2_SIZE)


def sub2_wrap(text, inner, c=None):
    if c is None:
        c = new()[1]
    _sub2_font(c, inner)
    lines, cur = [], ""
    for w in text.split():
        trial = (cur + " " + w).strip()
        if c.text_extents(trial).x_advance > SUB2_W and cur:
            lines.append(cur)
            cur = w
        else:
            cur = trial
    lines.append(cur)
    if len(lines) == 2:  # balance two lines (no lonely last word)
        ws = text.split()
        best = min(range(1, len(ws)), key=lambda k: abs(c.text_extents(" ".join(ws[:k])).x_advance -
                                                         c.text_extents(" ".join(ws[k:])).x_advance))
        a, b = " ".join(ws[:best]), " ".join(ws[best:])
        if max(c.text_extents(a).x_advance, c.text_extents(b).x_advance) <= SUB2_W:
            lines = [a, b]
    return lines


@functools.lru_cache(None)
def sub_layer2(text, speaker):
    """Off-white, bold, thin outline and a soft shadow; inner voice in italic; no names; at most two lines."""
    s, c = new()
    inner = speaker in ("ZEHRA_IC", "NAZLI")
    lines = sub2_wrap(text, inner, c)
    y0 = SUB2_Y - (len(lines) - 1) * SUB2_LH
    g = cairo.LinearGradient(0, y0 - 260, 0, y0 + 160)  # a light shade only where the text is
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(0.55, 0, 0, 0, 0.34)
    g.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.rectangle(0, y0 - 260, W, 420)
    c.set_source(g)
    c.fill()
    sh_s, sh_c = new()
    _sub2_font(sh_c, inner)
    _sub2_font(c, inner)
    for k, ln in enumerate(lines):
        e = c.text_extents(ln)
        x, y = W / 2 - e.x_advance / 2 - e.x_bearing, y0 + k * SUB2_LH
        sh_c.move_to(x + 2, y + 4)
        sh_c.text_path(ln)
        sh_c.set_source_rgba(0, 0, 0, 0.75)
        sh_c.fill()
        c.move_to(x, y)
        c.text_path(ln)
        stroke(c, (0, 0, 0, 0.85), 4.5, keep=True)
        fill(c, hexc("#F6F1E6" if not inner else "#E9EEF6"))
    shadow = pil(sh_s).filter(__import__("PIL.ImageFilter", fromlist=["x"]).GaussianBlur(5))
    out = Image.new("RGBA", (W, H))
    out.alpha_composite(shadow)
    out.alpha_composite(pil(s))
    return out


# ------------------------------------------------------------------ video clips (e.g. a Veo shot)
CLIP_DIR = os.path.join(ROOT, "assets", "video", "kimse")


@functools.lru_cache(maxsize=4)
def _clip_frames(build, name):
    out = os.path.join(build, "clips", os.path.splitext(name)[0])
    if not os.path.exists(os.path.join(out, "done")):
        os.makedirs(out, exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(CLIP_DIR, name), "-vf",
                        f"fps=30,scale={W}:{H}:flags=lanczos", "-q:v", "2", os.path.join(out, "%04d.jpg")], check=True)
        open(os.path.join(out, "done"), "w").close()
    return sorted(f for f in os.listdir(out) if f.endswith(".jpg")), out


def clip_np(build, name, t):
    files, out = _clip_frames(build, name)
    i = min(len(files) - 1, max(0, int(round(t * 30))))
    return np.asarray(Image.open(os.path.join(out, files[i])).convert("RGB"))


# ------------------------------------------------------------------ episode
class Episode:
    def __init__(self, build, lines, number, shots_fn, sub_style="v1", crf=17, maxrate=None):
        self.BUILD, self.number, self.sub_style, self.crf = build, number, sub_style, crf
        self.maxrate = maxrate  # e.g. "8M": CRF with a VBV ceiling, so grain/rain frames cannot balloon the file
        self.show_subs = True
        self.SPEAKER = {l[0]: l[1] for l in lines}
        self.TL = json.load(open(os.path.join(build, "timeline.json")))
        self.LN = {e["id"]: e for e in self.TL["lines"]}
        self.SCRIPT = {l[0]: l[2] for l in lines}
        self.SHOTS = shots_fn(self)
        self.DUR = self.SHOTS[-1]["t1"]
        self.SUBS = [(p, a, b, e["speaker"]) for e in self.TL["lines"] for p, a, b in self.sentences(e["id"])]

    def S(self, i):
        return self.LN[i]["start"]

    def E(self, i):
        return self.LN[i]["end"]

    def WI(self, line, k):
        """Start of the k-th word Whisper found in a line (by index: Whisper misspells some words)."""
        return self.TL["words"][line][k][1]

    def sentences(self, line):
        """Script sentences of a line timed by Whisper's words (mapped by position)."""
        stops = r"(?<=[.?!:…])\s+" if self.sub_style == "v2" else r"(?<=[.?!:])\s+"  # v2: a "…" pause is a cut
        parts = [p for p in re.split(stops, self.SCRIPT[line]) if p]
        ws = self.TL["words"][line]
        n_script = sum(len(p.split()) for p in parts)
        wmap = self._word_map(line, parts) if self.sub_style == "v2" else None
        out, k = [], 0
        for p in parts:
            if wmap is not None:  # v2: each sentence starts at its own first word as Whisper heard it
                i0 = wmap[k]
                k += len(p.split())
                i1 = wmap[k] if k < n_script else len(ws)
                i1 = max(i0 + 1, i1)
            else:
                i0 = min(len(ws) - 1, round(k / n_script * len(ws)))
                k += len(p.split())
                i1 = max(i0 + 1, round(k / n_script * len(ws)))
            out.append((p, ws[i0][1], ws[min(i1, len(ws)) - 1][2]))
        merged = []  # very short pieces join the next one ("Anne, yeter!" stays one card)
        for p, a, b in out:
            if merged and len(merged[-1][0]) < 12 and len(p) < 30:
                q, a0, _ = merged.pop()
                merged.append((q + " " + p, a0, b))
            else:
                merged.append((p, a, b))
        if self.sub_style == "v2":
            merged = [q for m in merged for q in self._split2(m, self.SPEAKER[line] in ("ZEHRA_IC", "NAZLI"))]
        return merged

    def _word_map(self, line, parts):
        """script word index -> Whisper word index: matched words exactly, the rest interpolated in order."""
        import difflib
        from episodes.kimse_bilmeyecek.voice import norm
        sw = [norm(w) for p in parts for w in p.split()]
        hw = [norm(w[0]) for w in self.TL["words"][line]]
        known = {}
        for blk in difflib.SequenceMatcher(a=sw, b=hw, autojunk=False).get_matching_blocks():
            for q in range(blk.size):
                known[blk.a + q] = blk.b + q
        known.setdefault(0, 0)
        out = []
        for i in range(len(sw)):
            if i in known:
                out.append(known[i])
                continue
            lo = max(j for j in known if j < i)
            hi = min([j for j in known if j > i], default=None)
            if hi is None:
                out.append(min(len(hw) - 1, known[lo] + (i - lo)))
            else:
                out.append(round(known[lo] + (known[hi] - known[lo]) * (i - lo) / (hi - lo)))
        return [min(max(o, 0), len(hw) - 1) for o in out]

    def _split2(self, piece, inner):
        """v2 subtitles: a card longer than two lines is cut at a comma (or the middle), timed by its words."""
        p, a, b = piece
        if len(sub2_wrap(p, inner)) <= 2:
            return [piece]
        ws = p.split()
        cands = [k for k in range(1, len(ws)) if ws[k - 1][-1] in ",:;…"] or list(range(1, len(ws)))
        k = min(cands, key=lambda k: abs(len(" ".join(ws[:k])) - len(" ".join(ws[k:]))))
        tm = a + (b - a) * k / len(ws)
        return self._split2((" ".join(ws[:k]), a, tm), inner) + self._split2((" ".join(ws[k:]), tm, b), inner)

    def sub_at(self, t):
        for k, (txt, a, b, spk) in enumerate(self.SUBS):
            nxt = self.SUBS[k + 1][1] if k + 1 < len(self.SUBS) else b + 1
            cut = min([sh["t0"] for sh in self.SHOTS if sh["t0"] >= b - 0.02] + [b + 0.4])  # never past the next cut
            if a - 0.06 <= t < min(b + 0.4, nxt - 0.03, cut):
                if self.sub_style == "v2":
                    return sub_layer2(txt, spk)
                prev = self.SUBS[k - 1][3] if k > 0 else None
                return sub_layer(txt, spk, spk != prev)
        return None

    def sub_spans(self):
        """(text, start, end) of every subtitle card, as sub_at shows them (for the .srt)."""
        out = []
        for k, (txt, a, b, spk) in enumerate(self.SUBS):
            nxt = self.SUBS[k + 1][1] if k + 1 < len(self.SUBS) else b + 1
            cut = min([sh["t0"] for sh in self.SHOTS if sh["t0"] >= b - 0.02] + [b + 0.4])
            start = max(0.0, a - 0.06, out[-1][2] + 0.001 if out else 0.0)  # an .srt card never overlaps the last
            out.append((txt, start, min(b + 0.4, nxt - 0.03, cut)))
        return out

    def render_shot(self, sh, t, fi):
        u = t - sh["t0"]
        cx, cy, z = cam_at(sh, t)
        dx = math.sin(t * 0.9) * 3 + math.sin(t * 2.3) * 1.5
        dy = math.cos(t * 0.7) * 3
        if sh.get("shake") and u < 0.45:
            amp = sh["shake"] * (1 - u / 0.45) ** 2
            dx += amp * math.sin(fi * 2.9)
            dy += amp * math.cos(fi * 3.7)
        if sh.get("hand"):  # handheld: slow irregular drift, never a shake
            h = sh["hand"]
            dx += h * (0.6 * math.sin(t * 1.31 + 0.7) + 0.3 * math.sin(t * 2.87 + 2.1) + 0.1 * math.sin(t * 5.3))
            dy += h * (0.6 * math.sin(t * 1.07 + 1.9) + 0.3 * math.sin(t * 2.41 + 0.4) + 0.1 * math.sin(t * 4.7))
        if sh.get("par") or sh.get("dof"):
            a = self._depth(sh, t, u, cx, cy, z, dx, dy)
        else:
            src = (clip_np(self.BUILD, sh["clip"], sh.get("clip_t0", 0.0) + u) if sh.get("clip")
                   else panel_np(sh["p"]))
            a = view(src, cx, cy, z, dx, dy).astype(np.float32) / 255
        if sh.get("light"):
            l0, l1 = sh["light"]
            a = a * (l0 + (l1 - l0) * smooth(u / max(1e-6, sh["t1"] - sh["t0"])))
        if sh.get("grade"):
            a = grade(a, sh["grade"])
        if sh.get("grade") == "past":
            a = a * VIG_SEP + grain(fi, 0.035)
        elif sh.get("sepia"):
            a = sepia(a, fi)
        elif sh.get("mono"):
            a = mono(a, fi)
        else:
            a = a * VIG + grain(fi, 0.022)
        im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
        if sh.get("dust"):
            im.alpha_composite(dust_layer(t))
        if sh.get("rain"):
            im.alpha_composite(rain_layer(fi))
        if sh.get("label"):
            im.alpha_composite(label_layer(sh["label"]))
        if sh.get("card") == "black":
            return Image.new("RGBA", (W, H), (0, 0, 0, 255))
        if sh.get("card"):
            L = card_layer(sh["card"], self.number)
            a0, a1 = sh.get("card_in", (0.0, 0.35))
            k = float(np.clip((u - a0) / (a1 - a0), 0, 1))
            if sh.get("card_out"):  # fade out over the last card_out seconds of the shot
                k = min(k, float(np.clip((sh["t1"] - t) / sh["card_out"], 0, 1)))
            if k < 1:
                L = L.copy()
                L.putalpha(L.getchannel("A").point(lambda v: int(v * k)))
            im.alpha_composite(L)
        if sh.get("flash") and u < 0.2:
            im = Image.blend(im, Image.new("RGBA", (W, H), (255, 250, 240, 255)), 0.85 * (1 - u / 0.2))
        if sh.get("dark") and u < sh["dark"]:
            im = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), im, smooth(u / sh["dark"]))
        return im

    def _depth(self, sh, t, u, cx, cy, z, dx, dy):
        """2.5D: background and figure rendered with slightly different cameras, background out of focus."""
        fg, bg = layers(sh["p"])
        d = max(1e-6, sh["t1"] - sh["t0"])
        k = smooth(u / d)
        par = sh.get("par", 0.0)
        c0 = sh["a"]
        zf = z * (1 + par * k)
        cxf = c0[0] + (cx - c0[0]) * (1 + 6 * par)
        cyf = c0[1] + (cy - c0[1]) * (1 + 6 * par)
        b = view(bg, cx, cy, z, dx, dy).astype(np.float32) / 255
        f = view(fg, cxf, cyf, zf, dx * 1.6, dy * 1.6).astype(np.float32) / 255
        dof = sh.get("dof", 0.0)
        if sh.get("focus"):  # pull: dof > 0 background -> sharp; dof < 0 figure -> sharp (from the background)
            f0, f1 = sh["focus"]
            q = smooth((t - sh["t0"] - f0) / max(1e-6, f1 - f0))
            sb, sf = (abs(dof) * (1 - q), 0.0) if dof > 0 else (abs(dof) * q, abs(dof) * (1 - q))
        else:
            sb, sf = dof, 0.0
        if sb > 0.3:
            b = cv2.GaussianBlur(b, (0, 0), sb)
        al = f[..., 3:4]
        rgb = f[..., :3]
        if sf > 0.3:
            rgb = cv2.GaussianBlur(rgb, (0, 0), sf)
            al = cv2.GaussianBlur(al, (0, 0), sf)[..., None]
        return b * (1 - al) + rgb * al

    def shot_index(self, t):
        for i, sh in enumerate(self.SHOTS):
            if sh["t0"] <= t < sh["t1"]:
                return i
        return len(self.SHOTS) - 1

    def frame(self, t, fi=0):
        i = self.shot_index(t)
        sh = self.SHOTS[i]
        if sh.get("mblur"):  # motion blur: the frame's exposure is spread over sub-frames
            n = sh["mblur"]
            acc = sum(np.asarray(self.render_shot(sh, t - k / FPS / n * 0.8, fi), np.float32) for k in range(n))
            im = Image.fromarray((acc / n).astype(np.uint8), "RGBA")
        else:
            im = self.render_shot(sh, t, fi)
        if sh.get("xin") and i > 0 and t - sh["t0"] < sh["xin"]:
            prev = self.render_shot(self.SHOTS[i - 1], t, fi)
            im = Image.blend(prev, im, smooth((t - sh["t0"]) / sh["xin"]))
        if t >= self.DUR - 0.25:  # the last frames ease to black
            im = Image.blend(im, Image.new("RGBA", (W, H), (0, 0, 0, 255)), min(1, (t - (self.DUR - 0.25)) / 0.25))
        if self.show_subs and sh.get("card") in (None, "title"):  # the short title shares the frame with the subtitles
            sl = self.sub_at(t)
            if sl is not None:
                im.alpha_composite(sl)
        return im.convert("RGB")

    def main(self, argv):
        cmd = argv[1] if len(argv) > 1 else "sheet"
        os.makedirs(self.BUILD, exist_ok=True)
        if cmd == "still":
            for a in argv[2:]:
                t = float(a)
                p = os.path.join(self.BUILD, f"still_{t:06.2f}.png")
                self.frame(t, int(t * FPS)).save(p)
                print(p)
        elif cmd == "sheet":
            ims = [self.frame((sh["t0"] + sh["t1"]) / 2, int((sh["t0"] + sh["t1"]) / 2 * FPS)) for sh in self.SHOTS]
            cols = 9
            sheet = Image.new("RGB", (cols * 216, ((len(ims) + cols - 1) // cols) * 384))
            for k, im in enumerate(ims):
                sheet.paste(im.resize((216, 384)), ((k % cols) * 216, (k // cols) * 384))
            sheet.save(os.path.join(self.BUILD, "sheet.jpg"), quality=88)
            for k, sh in enumerate(self.SHOTS):
                print(k, f"{sh['t0']:6.2f}-{sh['t1']:6.2f}", sh["p"], sh.get("card", ""), sh.get("label", ""))
        elif cmd == "srt":
            def ts(x):
                ms = int(round(x * 1000))
                return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
            out = os.path.join(self.BUILD, "subs.srt")
            with open(out, "w", encoding="utf-8") as f:
                for k, (txt, a, b) in enumerate(self.sub_spans(), 1):
                    f.write(f"{k}\n{ts(a)} --> {ts(b)}\n{txt}\n\n")
            print(out)
        elif cmd == "video":
            n = int(round(self.DUR * FPS))
            self.show_subs = "nosub" not in argv
            out = os.path.join(self.BUILD, "video.mp4" if self.show_subs else "video_nosub.mp4")
            p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                                  f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf",
                                  "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "medium",
                                  "-profile:v", "high", "-crf", str(self.crf), "-pix_fmt", "yuv420p"]
                                 + (["-maxrate", self.maxrate, "-bufsize", f"{2 * int(self.maxrate[:-1])}M"]
                                    if self.maxrate else []) + [
                                  "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", out],
                                 stdin=subprocess.PIPE)
            for fi in range(n):
                p.stdin.write(self.frame(fi / FPS, fi).tobytes())
                if fi % 300 == 0:
                    print(f"  {fi}/{n}", flush=True)
            p.stdin.close()
            p.wait()
            print(out, f"{n / FPS:.2f}s")
        else:
            raise SystemExit(f"unknown command {cmd!r}: still | sheet | video [nosub] | srt")
