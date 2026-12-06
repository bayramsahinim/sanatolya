"""Burned-in captions for the series: short phrases shown whole, big and outlined, timed to the
recognised words of the narration; the word being spoken pops, key words are coloured.
Film dialogue gets its own quieter subtitle style."""
import cairo

from cinecode.core import prog, rrect, smooth, src
from episodes.ancestry_en import ui

W = 1080
MAX_W = 900


class Captions:
    def __init__(self, timing, captions, order, key_color, size=84):
        self.size = size
        self.key = key_color
        self.chunks = []        # [t_show, t_hide, [(word, is_key, t0, t1)]]
        words = timing["words"]
        for lid in order:
            toks = []
            for ci, chunk in enumerate(captions[lid].split("|")):
                key = False
                for tk in chunk.split():
                    if tk.startswith("*"):
                        key = True
                    toks.append((ci, tk.replace("*", ""), key))
                    if tk.rstrip(",.!?:;").endswith("*"):
                        key = False
            tw = words[lid]
            for ci in range(toks[-1][0] + 1):
                idx = [k for k, x in enumerate(toks) if x[0] == ci]
                self.chunks.append([tw[idx[0]][0] - 0.08, None, [(toks[k][1], toks[k][2], *tw[k]) for k in idx]])
        for i, c in enumerate(self.chunks):
            nxt = self.chunks[i + 1][0] if i + 1 < len(self.chunks) else 1e9
            # stay up until the next phrase, but no longer than 0.7 s after its last word
            c[1] = min(nxt, c[2][-1][3] + 0.7)

    def srt_cues(self):
        cues, cur = [], None
        for t0, t1, ws in self.chunks:
            txt = " ".join(w for w, *_ in ws)
            if cur and len(cur[2]) + 1 + len(txt) <= 42 and t0 - cur[1] < 0.25:
                cur[1], cur[2] = t1, cur[2] + " " + txt
            else:
                if cur:
                    cues.append(cur)
                cur = [t0, t1, txt]
        cues.append(cur)
        return cues

    @staticmethod
    def _width(cx, ws, size):
        return sum(ui.text_w(cx, w[0], size) for w in ws) + size * 0.42 * (len(ws) - 1)

    def draw(self, cx, t, y):
        for t0, t1, ws in self.chunks:
            if t0 <= t < t1:
                self._draw(cx, t, t0, t1, ws, y)

    def _draw(self, cx, t, t0, t1, ws, y):
        size = self.size
        # fit the phrase on one line by shrinking a little; if it still doesn't fit, split it in two
        # balanced lines (never a lone word underneath)
        while size > 70 and self._width(cx, ws, size) > MAX_W:
            size -= 2
        a = smooth(prog(t, t0, t0 + 0.08)) * (1 - smooth(prog(t, t1 - 0.08, t1)))
        pop_in = 0.92 + 0.08 * smooth(prog(t, t0, t0 + 0.12))
        sp = size * 0.42
        widths = [ui.text_w(cx, w, size) for w, *_ in ws]
        if self._width(cx, ws, size) <= MAX_W or len(ws) == 1:
            lines = [list(range(len(ws)))]
        else:
            def row(ix):
                return sum(widths[k] for k in ix) + sp * (len(ix) - 1)
            cut = min(range(1, len(ws)), key=lambda c: max(row(range(c)), row(range(c, len(ws)))))
            lines = [list(range(cut)), list(range(cut, len(ws)))]
        lh = size * 1.18
        y0 = y - (len(lines) - 1) * lh / 2
        cx.save()
        cx.translate(W / 2, y)
        cx.scale(pop_in, pop_in)
        cx.translate(-W / 2, -y)
        for li, ln in enumerate(lines):
            tw = sum(widths[k] for k in ln) + sp * (len(ln) - 1)
            x = W / 2 - tw / 2
            yy = y0 + li * lh + size * 0.35
            for k in ln:
                w, key, w0, w1 = ws[k]
                active = w0 - 0.03 <= t < max(w1, w0 + 0.18)
                s = 1.0 + 0.07 * (smooth(prog(t, w0 - 0.03, w0 + 0.06)) if active else 0.0)
                col = self.key if key else ui.WHITE
                cx.save()
                cx.translate(x + widths[k] / 2, yy - size * 0.35)
                cx.scale(s, s)
                cx.translate(-(x + widths[k] / 2), -(yy - size * 0.35))
                outlined(cx, w, x, yy, size, col, a)
                cx.restore()
                x += widths[k] + sp
        cx.restore()


def outlined(cx, s, x, y, size, col, a):
    ui.font(cx, size)
    cx.move_to(x + size * 0.03, y + size * 0.07)
    cx.text_path(s)
    src(cx, (0, 0, 0, 0.55 * a))
    cx.set_line_width(size * 0.2)
    cx.set_line_join(cairo.LINE_JOIN_ROUND)
    cx.stroke_preserve()
    cx.fill()
    cx.move_to(x, y)
    cx.text_path(s)
    src(cx, (0, 0, 0, a))
    cx.set_line_width(size * 0.16)
    cx.stroke_preserve()
    src(cx, col, a)
    cx.fill()


def film_sub(cx, t, t0, t1, text, y, color, size=50):
    """Subtitle for the film's own dialogue: smaller, on a soft dark band."""
    a = smooth(prog(t, t0, t0 + 0.15)) * (1 - smooth(prog(t, t1 - 0.15, t1)))
    if a <= 0.003:
        return
    while ui.text_w(cx, text, size) > 960 and size > 30:
        size -= 2
    w = ui.text_w(cx, text, size) + 56
    rrect(cx, W / 2 - w / 2, y - size * 0.95, w, size * 1.45, 14)
    src(cx, (0, 0, 0, 0.62 * a))
    cx.fill()
    ui.draw_text(cx, text, W / 2, y, size, color, alpha=a)
