"""Frame renderer for "Why Hannibal Lecter's stare gets under your skin" (1080x1920, 30 fps).

Trailer shots (graded 8:9 crops, slow motion by frame blending, slow push-ins) in a vertical frame,
with the channel's header block, word-timed captions and a few motion-graphic overlays.

usage:
  python -m episodes.lambs_silence.render stills 1.0 12.5 ...   # PNG stills to build/lambs_silence/stills
  python -m episodes.lambs_silence.render video                  # silent render (4 workers)
"""
import math
import os
import subprocess
import sys

import cairo

from cinecode.core import back_out, ease_io, ease_out, hexc, lerp, prog, rgrad, rrect, smooth, src, vgrad
from episodes.ancestry_en import ui
from episodes.lambs_silence import footage, subs
from episodes.lambs_silence.script import BITES, CAPTION, LINES

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUILD = os.path.join(ROOT, "build", "lambs_silence")
W, H, FPS = 1080, 1920, 30

RED = hexc("#E5383B")
BONE = hexc("#EDE3CF")
WHITE = hexc("#FFFFFF")
# header sub-line colour for this series (ui.header reads the module global)
ui.CYAN = hexc("#B8B0A2")

TIMING = ui.load_timing(BUILD)
DUR = TIMING["duration"]
TL = TIMING["lines"]


def S(l):
    return TL[l]["start"]


def E(l):
    return TL[l]["end"]


CAPS = subs.Captions(TIMING, CAPTION, [l for l, _, _ in LINES])   # for the SRT
BITE_T = TIMING["bites"]


def word_t(line_id, word):
    """Start time of the first caption word in a line containing `word`."""
    toks = [tk.replace("*", "") for ch in CAPTION[line_id].split("|") for tk in ch.split()]
    for tk, (t0, _) in zip(toks, TIMING["words"][line_id]):
        if word.lower() in tk.lower():
            return t0
    raise KeyError((line_id, word))


def bite_span(name):
    b = BITES[name]
    return BITE_T[name], BITE_T[name] + b["src"][1] - b["src"][0]


def bite_time(name, src_t):
    """Video time at which trailer time src_t plays inside a film bite."""
    return BITE_T[name] + src_t - BITES[name]["src"][0]


# ------------------------------------------------------------------ layout
# the picture runs full width (1.85:1, never upscaled) over a blurred copy of itself
IW = W
IH = round(W * footage.CH / footage.CW)
IY = 560
SCALE = IW / footage.CW
ZOOM_K = 0.35                         # push-ins are kept gentle so the picture stays sharp
INFO_Y = 1300                         # graphics below the picture
ui.HEADER_LABEL_Y, ui.HEADER_VALUE_Y, ui.HEADER_SUB_Y = 330, 432, 492


class Shot:
    def __init__(self, clip, t0, t1, speed=0.5, z0=1.0, z1=1.1, focus=(0.5, 0.4), src0=0.0, fade=0.0, dim=0.0, hold=0.0):
        self.clip, self.t0, self.t1, self.hold = clip, t0, t1, hold
        self.speed, self.z0, self.z1, self.focus, self.src0, self.fade, self.dim = speed, z0, z1, focus, src0, fade, dim


def shots():
    t_foc = word_t("stare", "Focused") - 0.12
    t_std = word_t("first", "standing") - 0.3
    t_act = word_t("cam", "actors") - 0.12
    t_drop = word_t("silence", "drops") - 0.12
    f0, f1 = bite_span("fun")
    h0, h1 = bite_span("thanks")
    t_black = bite_time("thanks", footage.CLIPS["stare"][0])
    return [
        Shot("stare", -1, S("blink") - 0.15, 0.55, 1.0, 1.16, (0.5, 0.22)),
        Shot("clarice", S("blink") - 0.15, S("stare") - 0.1, 0.5, 1.0, 1.08, (0.5, 0.32)),
        Shot("cell", S("stare") - 0.1, t_foc, 0.3, 1.04, 1.16, (0.45, 0.3)),
        Shot("stare_b", t_foc, f0, 0.32, 1.1, 1.28, (0.5, 0.24)),
        # film bite: the picture holds the first frame of the bars shot while "Oh, Clarice" starts
        Shot("fun", f0, S("hop") - 0.1, 1.0, 1.0, 1.06, (0.45, 0.3), hold=65.10 - BITES["fun"]["src"][0]),
        Shot("lean", S("hop") - 0.1, S("yet") - 0.1, 0.3, 1.0, 1.1, (0.5, 0.4), dim=0.5),
        Shot("reflect", S("yet") - 0.1, S("first") - 0.1, 0.28, 1.0, 1.12, (0.3, 0.4)),
        Shot("corridor", S("first") - 0.1, t_std, 0.6, 1.0, 1.12, (0.5, 0.5)),
        Shot("still", t_std, S("cam") - 0.1, 0.5, 1.0, 1.22, (0.5, 0.3)),
        Shot("clar_lens", S("cam") - 0.1, t_act, 0.4, 1.0, 1.1, (0.5, 0.34)),
        Shot("smile", t_act, S("you") - 0.1, 0.3, 1.0, 1.14, (0.5, 0.36)),
        Shot("stare", S("you") - 0.1, S("silence") - 0.1, 0.5, 1.15, 1.38, (0.5, 0.2), src0=1.0),
        Shot("clar_down", S("silence") - 0.1, t_drop, 0.5, 1.0, 1.1, (0.5, 0.35)),
        Shot("dark", t_drop, h0, 0.45, 1.0, 1.12, (0.45, 0.4)),
        # film bite: the trailer's own silence: "silence" card, black, then the stare and a whisper
        Shot("silence", h0, t_black, 1.0, 1.0, 1.03, (0.5, 0.5), src0=BITES["thanks"]["src"][0] - footage.CLIPS["silence"][0]),
        Shot("stare", t_black, S("dread") - 0.3, 1.0, 1.0, 1.06, (0.5, 0.22)),
        Shot("glass", S("dread") - 0.3, S("end") - 0.1, 0.35, 1.0, 1.16, (0.4, 0.5), fade=0.3),
        Shot("stare", S("end") - 0.1, DUR + 1, 0.55, 1.0, 1.25, (0.5, 0.22)),
    ]


SHOTS = None


def heartbeat(t, t0, t1, bpm=58):
    """0..1 thump envelope inside [t0, t1)."""
    if not (t0 <= t < t1):
        return 0.0
    ph = ((t - t0) * bpm / 60.0) % 1.0
    return math.exp(-ph * 14) + 0.6 * math.exp(-max(0, ph - 0.22) * 16) * (ph > 0.22)


def draw_shot(cx, sh, t, alpha=1.0):
    k = prog(t, sh.t0, sh.t1)
    z = 1 + (lerp(sh.z0, sh.z1, ease_io(k) * 0.4 + k * 0.6) - 1) * ZOOM_K
    # heartbeat "thump" on the hook and the dread shot
    z *= 1 + 0.006 * (heartbeat(t, S("hook2") - 0.1, S("blink") - 0.15) + heartbeat(t, S("dread") - 0.15, S("end")))
    c = footage.clip(sh.clip)
    (pic, _a), (bg, _b) = c.surfaces(sh.src0 + max(sh.hold, max(0.0, t - sh.t0) * sh.speed))
    # blurred, darkened copy of the shot behind everything
    cx.save()
    cx.scale(W / footage.BW, H / footage.BH)
    cx.set_source_surface(bg, 0, 0)
    cx.get_source().set_filter(cairo.FILTER_BILINEAR)
    cx.paint_with_alpha(alpha)
    cx.restore()
    cx.rectangle(0, 0, W, H)
    src(cx, (0, 0, 0, 0.5 * alpha))
    cx.fill()
    # soft shadow under the picture
    for y0, y1, up in ((IY - 90, IY, True), (IY + IH, IY + IH + 90, False)):
        g = [(0, (0, 0, 0, 0)), (1, (0, 0, 0, 0.6 * alpha))] if up else [(0, (0, 0, 0, 0.6 * alpha)), (1, (0, 0, 0, 0))]
        cx.set_source(vgrad(cx, 0, y0, 0, y1, g))
        cx.rectangle(0, y0, W, y1 - y0)
        cx.fill()
    fx = 0.5 + (sh.focus[0] - 0.5) * (1 - 1 / z)
    fy = 0.5 + (sh.focus[1] - 0.5) * (1 - 1 / z)
    cx.save()
    cx.rectangle(0, IY, IW, IH)
    cx.clip()
    cx.translate(IW / 2, IY + IH / 2)
    cx.scale(SCALE * z, SCALE * z)
    cx.translate(-fx * footage.CW, -fy * footage.CH)
    cx.set_source_surface(pic, 0, 0)
    cx.get_source().set_filter(cairo.FILTER_BEST)
    cx.paint_with_alpha(alpha)
    cx.restore()
    if sh.dim > 0:
        d = sh.dim * smooth(prog(t, sh.t0, sh.t0 + 0.5))
        cx.rectangle(0, IY, IW, IH)
        src(cx, (0, 0, 0, d * alpha))
        cx.fill()


def picture_finish(cx, t):
    """Light vignette on the picture; a red pulse on 'your brain did'."""
    cx.set_source(rgrad(cx, W / 2, IY + IH / 2, IH * 0.45, IW * 0.75, [(0, (0, 0, 0, 0)), (1, (0, 0, 0, 0.35))]))
    cx.rectangle(0, IY, IW, IH)
    cx.fill()
    pr = 0.22 * heartbeat(t, word_t("hook2", "brain") - 0.05, S("blink") - 0.15, bpm=70)
    if pr > 0.003:
        cx.set_source(rgrad(cx, W / 2, IY + IH / 2, IH * 0.3, IW * 0.7, [(0, (*RED[:3], 0)), (1, (*RED[:3], pr))]))
        cx.rectangle(0, IY, IW, IH)
        cx.fill()


# ------------------------------------------------------------------ overlays
def eye_icon(cx, x, y, w, open_k, c=BONE, alpha=1.0, lw=6):
    """Almond eye; open_k 0 = closed, 1 = open."""
    h = w * 0.36 * open_k
    cx.new_path()
    cx.move_to(x - w / 2, y)
    cx.curve_to(x - w / 4, y - h, x + w / 4, y - h, x + w / 2, y)
    cx.curve_to(x + w / 4, y + h, x - w / 4, y + h, x - w / 2, y)
    cx.close_path()
    src(cx, c, alpha)
    cx.set_line_width(lw)
    cx.stroke_preserve()
    cx.save()
    cx.clip()
    if open_k > 0.05:
        cx.arc(x, y, w * 0.16, 0, 2 * math.pi)
        src(cx, c, alpha)
        cx.fill()
        cx.arc(x, y, w * 0.07, 0, 2 * math.pi)
        src(cx, (0, 0, 0, alpha))
        cx.fill()
    cx.restore()
    cx.new_path()


def stopwatch(cx, t, t0, t1):
    """'EYES OPEN 00:03.4' chip, top-left of the panel, during the stare shots."""
    a = smooth(prog(t, t0, t0 + 0.3)) * (1 - smooth(prog(t, t1 - 0.2, t1)))
    if a <= 0.003:
        return
    el = max(0.0, t - t0)
    s = f"EYES OPEN  {int(el // 60):02d}:{el % 60:04.1f}"
    x, y = 40, IY + 64
    ui.font(cx, 30)
    w = cx.text_extents(s).x_advance + 76
    rrect(cx, x, y - 34, w, 52, 10)
    src(cx, (0, 0, 0, 0.55 * a))
    cx.fill()
    blink = 0.55 + 0.45 * math.cos(t * 2 * math.pi * 0.9)
    cx.arc(x + 28, y - 8, 9, 0, 2 * math.pi)
    src(cx, RED, a * blink)
    cx.fill()
    ui.draw_text(cx, s, x + 50, y + 3, 30, WHITE, align="left", alpha=a)


def blink_meter(cx, t):
    """Average blink rate: an eye blinking through one sped-up minute."""
    t0, t1 = S("blink") - 0.05, S("stare") - 0.15
    a = smooth(prog(t, t0, t0 + 0.3)) * (1 - smooth(prog(t, t1 - 0.25, t1)))
    if a <= 0.003:
        return
    k = prog(t, t0 + 0.2, E("blink") + 0.1)
    n = 18 * k
    ph = n % 1.0
    open_k = 1 - math.exp(-((ph - 0.5) ** 2) / 0.004) if 0 < n < 18 else 1.0
    y = INFO_Y
    rrect(cx, W / 2 - 250, y - 95, 500, 200, 26)
    src(cx, (0, 0, 0, 0.55 * a))
    cx.fill()
    eye_icon(cx, W / 2 - 110, y, 150, max(0.04, open_k), alpha=a)
    ui.draw_text(cx, f"×{int(n)}", W / 2 + 95, y + 30, 92, WHITE, alpha=a, shadow=0.6)
    ui.draw_text(cx, "1 MINUTE, SPED UP", W / 2, y + 82, 24, ui.CYAN, spacing=3, alpha=a)


def screen_time(cx, t):
    t0, t1 = S("hop") - 0.05, S("yet") - 0.1
    a = smooth(prog(t, t0, t0 + 0.35)) * (1 - smooth(prog(t, t1 - 0.25, t1)))
    if a <= 0.003:
        return
    x0, x1, y, h = 110, 970, INFO_Y, 54
    total = 118.0
    q = x0 + (x1 - x0) * 29.5 / total
    lo = x0 + (x1 - x0) * 16 / total
    hi = x0 + (x1 - x0) * 25 / total
    ui.draw_text(cx, "THE FILM: 118 MIN", x0, y - 52, 28, WHITE, align="left", spacing=3, alpha=a)
    rrect(cx, x0, y - h / 2, x1 - x0, h, 10)
    src(cx, (1, 1, 1, 0.16 * a))
    cx.fill()
    k = ease_out(prog(t, t0 + 0.4, t0 + 1.6))
    k2 = ease_out(prog(t, t0 + 1.3, t0 + 2.2))
    cx.save()
    rrect(cx, x0, y - h / 2, x1 - x0, h, 10)
    cx.clip()
    if k2 > 0:  # the range different counts give: 16-25 min
        cx.rectangle(x0, y - h / 2, (hi - x0) * k2, h)
        src(cx, RED, 0.38 * a)
        cx.fill()
    cx.rectangle(x0, y - h / 2, (lo - x0) * k, h)
    src(cx, RED, a)
    cx.fill()
    cx.restore()
    # quarter mark
    qa = a * smooth(prog(t, t0 + 0.9, t0 + 1.3))
    src(cx, WHITE, qa)
    cx.set_line_width(4)
    cx.move_to(q, y - h / 2 - 16)
    cx.line_to(q, y + h / 2 + 16)
    cx.stroke()
    ui.draw_text(cx, "1/4", q, y + h / 2 + 58, 40, WHITE, alpha=qa)
    ui.draw_text(cx, "HOPKINS", x0, y + h / 2 + 52, 26, RED, align="left", spacing=2, alpha=a * smooth(k))


def viewfinder(cx, t):
    t0, t1 = word_t("cam", "lens") - 0.15, S("you") + 0.4
    a = smooth(prog(t, t0, t0 + 0.25)) * (1 - smooth(prog(t, t1 - 0.3, t1)))
    if a <= 0.003:
        return
    k = back_out(prog(t, t0, t0 + 0.4))
    inset = lerp(0, 34, k)
    L = 80
    x0, y0, x1, y1 = inset + 10, IY + inset, W - inset - 10, IY + IH - inset
    src(cx, WHITE, 0.9 * a)
    cx.set_line_width(6)
    for (x, y, dx, dy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        cx.move_to(x, y + dy * L)
        cx.line_to(x, y)
        cx.line_to(x + dx * L, y)
    cx.stroke()
    mx, my = W / 2, (y0 + y1) / 2
    cx.set_line_width(3)
    cx.arc(mx, my, 34, 0, 2 * math.pi)
    cx.move_to(mx - 60, my)
    cx.line_to(mx - 40, my)
    cx.move_to(mx + 40, my)
    cx.line_to(mx + 60, my)
    cx.move_to(mx, my - 60)
    cx.line_to(mx, my - 40)
    cx.move_to(mx, my + 40)
    cx.line_to(mx, my + 60)
    src(cx, WHITE, 0.6 * a)
    cx.stroke()


def film_chip(cx, t):
    """'ORIGINAL SOUND' chip while a film moment plays with its own audio."""
    for name in BITES:
        t0, t1 = bite_span(name)
        a = smooth(prog(t, t0, t0 + 0.25)) * (1 - smooth(prog(t, t1 - 0.25, t1)))
        if a <= 0.003:
            continue
        s = "ORIGINAL SOUND"
        ui.font(cx, 28)
        w = cx.text_extents(s).x_advance + 30 + 28
        x, y = W - 40 - w, IY + 64
        rrect(cx, x, y - 34, w, 52, 10)
        src(cx, (0, 0, 0, 0.55 * a))
        cx.fill()
        # small speaker glyph
        cx.move_to(x + 16, y - 14)
        cx.line_to(x + 24, y - 14)
        cx.line_to(x + 32, y - 22)
        cx.line_to(x + 32, y + 6)
        cx.line_to(x + 24, y - 2)
        cx.line_to(x + 16, y - 2)
        cx.close_path()
        src(cx, WHITE, a)
        cx.fill()
        ui.draw_text(cx, s, x + 44, y + 3, 28, WHITE, align="left", alpha=a)


# ------------------------------------------------------------------ header
def header_entries():
    return [
        (0.0, "HANNIBAL LECTER", "0 blinks", "", RED),
        (S("hook2") - 0.05, "YOU DIDN'T NOTICE", "your brain did", "", RED),
        (S("blink") - 0.05, "AVERAGE PERSON", "15–20 blinks / min", "", BONE),
        (S("stare") - 0.05, "NO BLINKING", "a predator's stare", "focused · waiting", RED),
        (bite_span("fun")[0] - 0.05, "LECTER, IN THE FILM", "\u201cOh, Clarice\u2026\u201d", "", BONE),
        (bite_time("fun", 66.05), "LECTER, IN THE FILM", "\u201c\u2026more fun out of life.\u201d", "", BONE),
        (S("hop") - 0.05, "SCREEN TIME", "under 1/4 of the film", "about 16–25 min, depending on the count", BONE),
        (S("yet") - 0.05, "64TH ACADEMY AWARDS", "Best Actor", "Anthony Hopkins", BONE),
        (S("first") - 0.05, "FIRST APPEARANCE", "no pacing", "", BONE),
        (word_t("first", "standing") - 0.15, "FIRST APPEARANCE", "perfectly still", "", RED),
        (S("cam") - 0.05, "DIRECTOR · JONATHAN DEMME", "eyes to the lens", "", BONE),
        (S("you") - 0.05, "HE'S STARING AT", "you", "", RED),
        (S("silence") - 0.05, "THE SOUND", "silence", "", BONE),
        (word_t("silence", "drops") - 0.15, "THE MUSIC", "drops away", "", BONE),
        (bite_span("thanks")[0] - 0.05, "IN THE FILM", "silence", "", RED),
        (bite_time("thanks", 83.1), "LECTER, IN THE FILM", "\u201cThank you, Clarice.\u201d", "", RED),
        (S("dread") - 0.05, "WHAT FILLS THE GAP", "dread", "", RED),
        (S("end") - 0.05, "NEXT TIME", "count his blinks", "", BONE),
        (S("end2") - 0.05, "HANNIBAL LECTER", "0 blinks", "", RED),
    ]


HEADERS = None


def render_frame(t):
    global SHOTS, HEADERS
    if SHOTS is None:
        SHOTS, HEADERS = shots(), header_entries()
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cx = cairo.Context(surf)
    cx.set_source_rgb(0, 0, 0)
    cx.paint()
    act = [sh for sh in SHOTS if sh.t0 <= t < sh.t1 + 0.6]
    cur = [sh for sh in act if sh.t0 <= t < sh.t1]
    for sh in cur:
        if sh.fade > 0:
            prev = [p for p in act if p.t1 <= sh.t0 + 0.01 and t < p.t1 + sh.fade and p is not sh]
            fa = smooth(prog(t, sh.t0, sh.t0 + sh.fade))
            # fade through black for shots that come out of a gap, crossfade otherwise
            for p in prev:
                if abs(p.t1 - sh.t0) < 0.05:
                    draw_shot(cx, p, t, 1 - fa)
            draw_shot(cx, sh, t, fa)
        else:
            draw_shot(cx, sh, t)
    picture_finish(cx, t)
    stopwatch(cx, t, 0.0, S("blink") - 0.15)
    stopwatch(cx, t, S("end") - 0.1, DUR + 1)
    blink_meter(cx, t)
    screen_time(cx, t)
    viewfinder(cx, t)
    film_chip(cx, t)
    ui.header(cx, t, HEADERS)
    # no burned-in captions: the narration is subtitled with the uploaded SRT (closed captions)
    # no fade-out: the last shot is the first shot, so the Short loops
    return surf


# ------------------------------------------------------------------ CLI
def stills(times):
    out = os.path.join(BUILD, "stills")
    os.makedirs(out, exist_ok=True)
    for tt in times:
        p = os.path.join(out, f"t{float(tt):06.2f}.png")
        render_frame(float(tt)).write_to_png(p)
        print(p)


def _worker(args):
    wi, f0, f1, path = args
    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                             "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "15",
                             "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for f in range(f0, f1):
        surf = render_frame(f / FPS)
        proc.stdin.write(bytes(surf.get_data()))
        if wi == 0 and (f - f0) % 60 == 0:
            print(f"  worker0 {f - f0}/{f1 - f0}", flush=True)
    proc.stdin.close()
    proc.wait()
    return path


def video(workers=4):
    from multiprocessing import Pool
    n = int(math.ceil(DUR * FPS))
    seg = os.path.join(BUILD, "segments")
    os.makedirs(seg, exist_ok=True)
    k = 8
    bounds = [(i * n // k, (i + 1) * n // k) for i in range(k)]
    jobs = [(i, a, b, os.path.join(seg, f"seg_{i:02d}.mp4")) for i, (a, b) in enumerate(bounds)]
    with Pool(workers) as pool:
        paths = pool.map(_worker, jobs)
    lst = os.path.join(seg, "list.txt")
    with open(lst, "w") as f:
        for p in paths:
            f.write(f"file '{p}'\n")
    out = os.path.join(BUILD, "video_silent.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out], check=True)
    print(out, n, "frames")


if __name__ == "__main__":
    if sys.argv[1] == "stills":
        stills(sys.argv[2:])
    elif sys.argv[1] == "video":
        video()
