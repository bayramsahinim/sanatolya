"""HUD preview for "Your Life as Zeus".

    python -m episodes.zeus.hud_preview [out_dir] [--no-video]

Writes hud_1_ingame.png, hud_2_level.png, hud_3_items.png and hud_preview.mp4 (24 s, CRT on).
"""
import math
import pathlib
import subprocess
import sys

import cairo

from cinecode import hud
from cinecode.chibi import Chibi, Pose, draw_baby, draw_typhon, glow, prop_sickle
from cinecode.core import W, H, hexc, shade
from episodes.zeus.cast import CAST, SHEET_POSES

FPS = 30


# ------------------------------------------------------------------ helpers
def chibi_portrait(key, expr="determined", zoom=1.0):
    sp = CAST[key] if isinstance(key, str) else key        # a cast key, or a Spec

    def f(cx, x, y, size):
        fig = Chibi(sp)
        hip_y, sh_y, head_y = fig._geo(Pose())
        s = size / (2.5 * sp.head_r) * zoom
        fig.draw(cx, Pose(x=x, y=y - head_y * s + sp.head_r * 0.35 * s, s=s, expr=expr, arm_l=(8, 5), arm_r=(8, 5)))
    return f


def baby_portrait(cx, x, y, size):
    draw_baby(cx, x, y + size * 0.95, size / 210, spark=False)


def stone_icon(cx, x, y, size):
    r = size * 0.42
    pts = [(-1.0, 0.1), (-0.8, -0.55), (-0.2, -0.85), (0.55, -0.7), (1.0, -0.1), (0.85, 0.55), (0.1, 0.8),
           (-0.65, 0.65)]
    for pass_, (col, grow) in enumerate(((hud.INK, 7), (hexc("#9aa0a8"), 0))):
        cx.move_to(x + pts[0][0] * (r + grow), y + pts[0][1] * (r + grow))
        n = len(pts)
        for i in range(n):
            p0, p1 = pts[i], pts[(i + 1) % n]
            m = ((p0[0] + p1[0]) / 2 * 1.08, (p0[1] + p1[1]) / 2 * 1.08)
            cx.curve_to(x + m[0] * (r + grow), y + m[1] * (r + grow), x + m[0] * (r + grow), y + m[1] * (r + grow),
                        x + p1[0] * (r + grow), y + p1[1] * (r + grow))
        cx.close_path()
        if pass_ == 1:
            path = cx.copy_path()
            g = cairo.LinearGradient(x - r, y - r, x + r, y + r)
            g.add_color_stop_rgba(0, *hexc("#a7a29a"))
            g.add_color_stop_rgba(1, *hexc("#55524f"))
            cx.set_source(g)
            cx.fill()
            cx.save()
            cx.append_path(path)
            cx.clip()
            cx.arc(x - r * 0.35, y - r * 0.45, r * 0.22, 0, 2 * math.pi)
            cx.set_source_rgba(1, 1, 1, 0.22)
            cx.fill()
            for (sx, sy, sr) in ((-0.5, 0.2, 0.06), (0.1, -0.5, 0.05), (0.55, 0.05, 0.07), (-0.1, 0.45, 0.05),
                                 (0.3, 0.5, 0.04), (-0.65, -0.15, 0.04)):
                cx.arc(x + sx * r, y + sy * r, sr * r, 0, 2 * math.pi)
                cx.set_source_rgba(*hud.INK[:3], 0.35)
                cx.fill()
            cx.move_to(x + r * 0.2, y - r * 0.1)
            cx.line_to(x + r * 0.45, y + r * 0.2)
            cx.line_to(x + r * 0.35, y + r * 0.45)
            cx.set_source_rgba(*hud.INK[:3], 0.6)
            cx.set_line_width(5)
            cx.stroke()
            cx.restore()
        else:
            cx.set_source_rgba(*col)
            cx.fill()


def scene_bg(kind="crib"):
    """Static backdrop with characters, rendered once."""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cr = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, H)
    if kind == "crib":
        g.add_color_stop_rgb(0, *hexc("#3a1d5c")[:3])
        g.add_color_stop_rgb(1, *hexc("#120a26")[:3])
    else:
        g.add_color_stop_rgb(0, *hexc("#1d3a5c")[:3])
        g.add_color_stop_rgb(1, *hexc("#0a1226")[:3])
    cr.set_source(g)
    cr.paint()
    for i in range(70):
        x = (i * 397) % W
        y = (i * 173) % int(H * 0.6)
        cr.arc(x, y, 1.5 + (i % 3), 0, 2 * math.pi)
        cr.set_source_rgba(1, 1, 1, 0.25 + 0.15 * (i % 4))
        cr.fill()
    cr.rectangle(0, H * 0.82, W, H)
    cr.set_source_rgba(*hexc("#0b0716")[:3], 0.8)
    cr.fill()
    if kind == "crib":
        glow(cr, 1350, 560, 600, hexc("#ff5a1f"), 0.25)
        Chibi(CAST["kronos"]).draw(cr, SHEET_POSES["kronos"].but(x=1380, y=900, s=1.55, expr="furious",
                                                                hold_r=prop_sickle(150)))
        glow(cr, 640, 760, 220, hexc("#43b8ff"), 0.4)
        draw_baby(cr, 640, 900, 1.05)
    else:
        draw_typhon(cr, 1350, 900, 0.95)
        Chibi(CAST["zeus_young"]).draw(cr, SHEET_POSES["zeus_young"].but(x=560, y=900, s=1.25, expr="pain"))
    return s


# ------------------------------------------------------------------ timeline (24 s)
def frame(cr, t, bgs):
    """Draw the preview at global time t (seconds)."""
    if t < 10.5:
        cr.set_source_surface(bgs["crib"])
        cr.paint()
        hud.player_card(cr, t - 0.3, "ZEUS", "KING OF GODS", lvl=1, portrait=baby_portrait, dur=4.6,
                        hearts=(3, 3))
        hud.counter(cr, t - 0.6, [(0, 4), (1.6, 5)], 6, label="SWALLOWED", dur=10.0)
        hud.stage_tag(cr, t - 1.0, "MOUNT OTHRYS", dur=3.8)
        hud.choose_box(cr, t - 5.0, ["TRUST", "SWALLOW"], y=380, dur=3.0)
        hud.item_get(cr, t - 8.0, "STONE", icon=stone_icon, y=430, dur=2.4)
    elif t < 13.6:
        cr.set_source_surface(bgs["crib"])
        cr.paint()
        hud.level_card(cr, t - 10.5, 1, "THE STONE", total=9, dur=3.1)
    elif t < 17.2:
        cr.set_source_surface(bgs["fight"])
        cr.paint()
        tt = t - 13.6
        hud.player_card(cr, tt, "ZEUS", "STORM GOD", lvl=50, portrait=chibi_portrait("zeus_young", "pain"),
                        dur=3.6)
        hud.stat_bar(cr, tt - 0.2, "HP", 0.85, 0.15, x=80, y=330, col=hud.GREEN, t_change=1.0, dur=3.4)
        hud.stage_tag(cr, tt - 0.3, "BOSS • TYPHON", dur=3.3, accent=hud.RED)
        hud.score_pop(cr, tt - 1.05, "-70", 700, 470, col=hud.RED, px=9)
    elif t < 20.6:
        cr.set_source_surface(bgs["fight"])
        cr.paint()
        cr.set_source_rgba(0, 0, 0, 0.45)
        cr.paint()
        hud.save_game(cr, t - 17.2, y=420, dur=3.4)
    else:
        cr.set_source_surface(bgs["crib"])
        cr.paint()
        hud.continue_screen(cr, t - 20.6, start=9, step=0.6)


def render_video(path, bgs, dur=24.0):
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-pix_fmt", "yuv420p",
           "-movflags", "+faststart", str(path)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    for i in range(int(dur * FPS)):
        t = i / FPS
        cr = cairo.Context(surf)
        cr.set_source_rgb(0, 0, 0)
        cr.paint()
        frame(cr, t, bgs)
        hud.crt(surf, t)
        surf.flush()
        p.stdin.write(bytes(surf.get_data()))
    p.stdin.close()
    p.wait()


def still(path, fn):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cr = cairo.Context(surf)
    fn(cr)
    hud.crt(surf, 0.5)
    surf.write_to_png(str(path))


def main(out_dir, video=True):
    out = pathlib.Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    bgs = {"crib": scene_bg("crib"), "fight": scene_bg("fight")}

    def s1(cr):
        cr.set_source_surface(bgs["crib"])
        cr.paint()
        hud.player_card(cr, 2.0, "ZEUS", "KING OF GODS", lvl=1, portrait=baby_portrait, hearts=(3, 3))
        hud.counter(cr, 3.0, [(0, 4), (1.6, 5)], 6, label="SWALLOWED")
        hud.stage_tag(cr, 2.0, "MOUNT OTHRYS")
        hud.stat_bar(cr, 2.0, "HP", 1.0, 1.0, x=80, y=330)
        hud.choose_box(cr, 0.8, ["TRUST", "SWALLOW"], y=380)

    def s2(cr):
        cr.set_source_surface(bgs["crib"])
        cr.paint()
        hud.level_card(cr, 1.6, 4, "TEN YEARS OF THUNDER", total=9, dur=5)

    def s3(cr):
        cr.set_source_surface(bgs["fight"])
        cr.paint()
        cr.set_source_rgba(0, 0, 0, 0.45)
        cr.paint()
        hud.item_get(cr, 1.2, "STONE", icon=stone_icon, x=500, y=420)
        hud.save_game(cr, 2.2, x=1000, y=330, click_t=1.6)
        hud.score_pop(cr, 0.4, "+1 BROTHER", 1380, 860, col=hud.GOLD)

    paths = []
    for name, fn in (("hud_1_ingame", s1), ("hud_2_level", s2), ("hud_3_items", s3)):
        p = out / f"{name}.png"
        still(p, fn)
        paths.append(p)
    if video:
        v = out / "hud_preview.mp4"
        render_video(v, bgs)
        paths.append(v)
    return paths


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    print(main(args[0] if args else "output/zeus/hud", video="--no-video" not in sys.argv))
