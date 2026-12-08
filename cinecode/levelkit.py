"""Shared plumbing for one LEVEL of an episode: narration timing, draft subtitles, sound mixing, render.

    narr = Narration(LINES, lead=3.6, pause_after={...}, fixed={"d3": 4.2}, measured=None)
    narr.V("a1"), narr.V("a1", 1), narr.word_t("a1", 3)

Without a recorded take, line spans are estimated (~2.7 words/s); with `measured` (line -> (start, end) in
the take, seconds) every scene and cue follows the real voice.
"""
import pathlib
import subprocess

import cairo
import numpy as np

from cinecode import hud, audio as A
from cinecode.core import W, H, clamp

FPS = 30
# chapter joins: every part starts and ends on a pixel dissolve through one dark colour, the voice comes in
# HEAD s after the start and the picture holds TAIL s after the last word; the music keeps playing OVER s
# past the end of the part (in its .wav only), so the episode assembler can crossfade it into the next part
HEAD = 0.45
TAIL = 0.8
OVER = 2.0
WIPE = 0.3
MUSIC_TRIM = -1.5                       # global music level trim (dB)
AMB_DUCK = 0.4                          # ambience beds dip by this share (~4.4 dB) while the narrator speaks
SFX_DUCK = 0.5                          # effects dip by this share (-6 dB) while the narrator speaks
SFX_TRIM = 2.0                          # global effects level trim (dB)
WIPE_RGB = (0.027, 0.024, 0.06)
STING_DB = 9           # the music after a part's last line, above its level under the voice


def space_take(spans, order, pause_after=None, skip=(), cap=0.6):
    """Add dramatic silences after some lines of a recorded take, and cut the lines in `skip` out of it.
    spans: line -> (start, end) in the take.
    Returns (spans on the new timeline, [(take_from, take_to, new_start), ...] pieces to paste)."""
    pause_after = {k: min(v, cap) for k, v in (pause_after or {}).items()}   # keep the story moving
    cuts = [0.0] + [(spans[a][1] + spans[b][0]) / 2 for a, b in zip(order, order[1:])] + [None]
    new, pieces, shift = {}, [], 0.0
    for i, k in enumerate(order):
        if k in skip:
            t = round(cuts[i] + shift, 3)
            new[k] = (t, t)
            if cuts[i + 1] is not None:                     # (a skipped last line just ends the take)
                shift -= cuts[i + 1] - cuts[i]
            continue
        new[k] = (round(spans[k][0] + shift, 3), round(spans[k][1] + shift, 3))
        pieces.append((cuts[i], cuts[i + 1], cuts[i] + shift))
        shift += pause_after.get(k, 0.0)
    return new, pieces


def dub_voice(part, n, sr):
    """With ZEUS_DUB=<lang> set: that language's narration for this part, already in video time, at -18 dBFS
    speech RMS (assets/audio/dub/<lang>/<part>.wav, made by episodes.zeus.dub.fit). Otherwise None."""
    import os
    lang = os.environ.get("ZEUS_DUB")
    if not lang:
        return None
    x = load_any(f"assets/audio/dub/{lang}/{part}.wav", sr)
    vox = np.zeros(n)
    vox[:min(n, len(x))] = x[:n]
    act = np.abs(vox) > 0.01
    return vox * db(-18) / np.sqrt((vox[act] ** 2).mean())


def voice_track(path, pieces, lead, n, sr):
    """The take, cut into lines and pasted with the added silences, at -18 dBFS speech RMS."""
    import pathlib
    d = dub_voice(pathlib.Path(path).stem.split("_Charon")[0], n, sr)
    if d is not None:
        return d
    x = load_any(path, sr)
    vox = np.zeros(n)
    f = int(0.01 * sr)
    for a, b, dst in pieces:
        seg = x[int(a * sr):(int(b * sr) if b is not None else len(x))].copy()
        seg[:f] *= np.linspace(0, 1, f)
        seg[-f:] *= np.linspace(1, 0, f)
        A.add(vox, seg, lead + dst)
    act = np.abs(vox) > 0.01
    return vox * db(-18) / np.sqrt((vox[act] ** 2).mean())


class Narration:
    def __init__(self, lines, lead=0.6, pause_after=None, fixed=None, measured=None, wps=2.7, gap=0.45, skip=(), cap=0.6):
        self.lines = lines
        self.text = dict(lines)
        self.lead = lead
        self.pieces = None
        if measured:
            self.take = dict(measured)
            self.vt, self.pieces = space_take({k: v for k, v in measured.items() if not k.startswith("_")},
                                              [k for k, _ in lines], pause_after, skip, cap)
        else:
            self.vt, t = {}, 0.0
            for k, txt in lines:
                words = len(txt.replace("...", " ").split())
                d = (fixed or {}).get(k, words / wps + 0.18 * max(0, txt.count(".") - 1))
                self.vt[k] = (round(t, 2), round(t + d, 2))
                t += d + gap + (pause_after or {}).get(k, 0)

    def take_t(self, t):
        """A time measured in the raw take -> video time (with the pasted-in pauses and the lead)."""
        for (a, b, dst) in self.pieces:
            if t >= a and (b is None or t < b):
                return t - a + dst + self.lead
        return t + self.lead

    def V(self, k, i=0):
        return self.vt[k][i] + self.lead

    def word_t(self, k, n):
        """Time the n-th word (0-based) of line k is spoken: measured if the take has word times, else rough."""
        wt = getattr(self, "take", None) and self.take.get("_w_" + k)
        if wt and 0 <= n < len(wt) and wt[n] is not None:
            return self.take_t(wt[n])
        a, b = self.V(k), self.V(k, 1)
        tot = len(self.text[k].replace("...", " ").split())
        return a + (b - a) * n / tot

    def end(self):
        return self.V(self.lines[-1][0], 1)

    def speech_mask(self, n, sr):
        """Stand-in voice activity (constant -18 dBFS) over the estimated spans, for ducking."""
        v = np.zeros(n)
        for k, _ in self.lines:
            v[int(self.V(k) * sr):int(self.V(k, 1) * sr)] = 10 ** (-18 / 20)
        return v


def subtitle(cr, T, narr):
    """Draft only: the narration as plain text, until the voice is recorded."""
    for k, txt in narr.lines:
        if narr.V(k) - 0.1 <= T <= narr.V(k, 1) + 0.25:
            cr.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            cr.set_font_size(34)
            rows, row = [], ""
            for w in txt.split():
                if cr.text_extents(row + " " + w).width > 1500 and row:
                    rows.append(row)
                    row = w
                else:
                    row = (row + " " + w).strip()
            rows.append(row)
            for i, r in enumerate(rows):
                ext = cr.text_extents(r)
                y = H - 70 - (len(rows) - 1 - i) * 46
                cr.rectangle(W / 2 - ext.width / 2 - 14, y - 36, ext.width + 28, 46)
                cr.set_source_rgba(0, 0, 0, 0.6)
                cr.fill()
                cr.move_to(W / 2 - ext.width / 2, y)
                cr.set_source_rgb(1, 1, 1)
                cr.show_text(r)


def db(x):
    return 10 ** (x / 20)


def load_any(path, sr_out):
    import soundfile as sf
    x, sr = sf.read(path, always_2d=True)
    return A.resample(x.mean(axis=1), sr, sr_out)


class Mix:
    """Mono SFX bus + music bed, voice first (speech at -18 dBFS RMS, the bed ~20 dB under it)."""

    def __init__(self, end, sr=None):
        self.sr = sr or A.SR
        self.n = int((end + OVER) * self.sr)
        self.sfx = np.zeros(self.n)
        self.amb_cues = []

    def amb(self, kind, t0, t1, rms_db, fade=1.2):
        """A stereo ambience bed (cinecode.ambience) under the scene; it only steps back ~4 dB under the voice."""
        self.amb_cues.append((kind, t0, t1, rms_db, fade))

    def _place(self, x, t, pk, mx=None, rate=1.0, fade=0.3):
        if rate != 1.0:
            x = np.interp(np.arange(0, len(x) - 1, rate), np.arange(len(x)), x)
        if mx:
            k = min(len(x), int(mx * self.sr))
            f = min(k, int(fade * self.sr))
            x = x[:k] * np.concatenate([np.ones(k - f), np.linspace(1, 0, f)])
        A.add(self.sfx, x / (np.abs(x).max() + 1e-9) * db(pk), t)

    def lib(self, name, t, pk, mx=None, rate=1.0):
        from cinecode import sfxlib
        self._place(A.resample(sfxlib.load(name), sfxlib.SR, self.sr), t, pk, mx, rate)

    def bed(self, name, t0, t1, pk, fade=1.0):
        """Loop a library ambience from t0 to t1 with fades (e.g. cave drips)."""
        from cinecode import sfxlib
        x = A.resample(sfxlib.load(name), sfxlib.SR, self.sr)
        x = x / (np.abs(x).max() + 1e-9) * db(pk)
        n = int((t1 - t0) * self.sr)
        xf = int(0.3 * self.sr)
        out = np.zeros(n + len(x))
        pos, step = 0, len(x) - xf
        while pos < n:
            seg = x.copy()
            seg[:xf] *= np.linspace(0, 1, xf)
            seg[-xf:] *= np.linspace(1, 0, xf)
            out[pos:pos + len(seg)] += seg
            pos += step
        out = out[:n]
        f = min(n // 2, int(fade * self.sr))
        out[:f] *= np.linspace(0, 1, f)
        out[-f:] *= np.linspace(1, 0, f)
        A.add(self.sfx, out, t0)

    def retro(self, name, t, pk, sfx_dir="assets/audio/sfx_retro"):
        self._place(A.lp(load_any(f"{sfx_dir}/{name}.wav", self.sr), 5500), t, pk)

    def _music(self, path, offset, base_db):
        import soundfile as sf
        sr, n = self.sr, self.n
        m, msr = sf.read(path, always_2d=True)
        if m.shape[1] == 1:
            m = np.repeat(m, 2, axis=1)
        m = np.stack([A.resample(m[:, c], msr, sr) for c in range(2)], axis=1)
        off = int(offset * sr)
        m = m[off:off + n]
        if len(m) < n:
            m = np.pad(m, ((0, n - len(m)), (0, 0)))
        return m * db(base_db + MUSIC_TRIM) / (np.sqrt((m[: int(30 * sr)] ** 2).mean()) + 1e-9)

    def render(self, music, music_offset, narr, voice=None, base_db=-41, lift_db=3, end=None, music2=None, dips=()):
        """music2 = (path, t_switch, offset, xfade_s, db_offset): crossfade into a second track at t_switch.
        dips = [(t0, t1, db), ...]: the music sinks (or swells) by db between t0 and t1, with 0.8 s ramps."""
        import soundfile as sf
        sr, n = self.sr, self.n
        vox = np.zeros(n)
        if voice:
            vox = voice_track(voice, narr.pieces or [(0.0, None, 0.0)], narr.lead, n, sr)
            activity = vox
        else:
            activity = narr.speech_mask(n, sr)
        m = self._music(music, music_offset, base_db)
        if music2:
            path2, ts, off2, xf, dbo = music2
            m2 = np.zeros_like(m)
            k = int(ts * sr)
            seg = self._music(path2, off2, base_db + dbo)[: n - k]
            m2[k:k + len(seg)] = seg
            w = np.clip((np.arange(n) / sr - ts) / xf, 0, 1)[:, None]
            m = m * (1 - w) + m2 * np.sqrt(w)
        tt = np.arange(n) / sr
        for t0, t1, d in dips:
            ramp = np.clip(np.minimum((tt - t0) / 0.8, (t1 - tt) / 0.8), 0, 1)
            m *= (1 + (db(d) - 1) * ramp)[:, None]
        env = A.envelope_follow(activity, att=0.05, rel=0.6)
        speaking = np.clip(env / (db(-18) * 0.6), 0, 1)
        # a gentle lift in the gaps between lines; after the last line (the cliffhanger) the bed swells a little
        # more, like a TV stinger, and carries that into the join, where the next part's voice ducks it again
        t_last = narr.end() + 0.15
        speaking = speaking * np.clip(1 - (tt - narr.end() - 0.05) / 0.3, 0, 1)   # let go after the last word
        gap_db = np.where(tt < t_last, lift_db, lift_db + (STING_DB - lift_db) * np.clip((tt - t_last) / 0.4, 0, 1))
        m *= (1 + (db(gap_db) - 1) * (1 - speaking))[:, None]
        fi = int(0.4 * sr)
        m[:fi] *= np.linspace(0, 1, fi)[:, None]
        e = min(n, int((end or n / sr) * sr))
        # the bed carries on past the end of the part and fades there: the assembler crossfades it into the
        # next part's music, so a chapter join never stops the music dead
        tail = np.zeros(n - e)
        k = min(len(tail), int(OVER * sr))
        tail[:k] = np.linspace(1, 0, k) ** 1.5
        m[e:] *= tail[:, None]
        # effects step back under the narration (-6 dB while speaking), so the voice always leads
        sfx = self.sfx * db(SFX_TRIM) * (1 - SFX_DUCK * speaking)
        out = m + (vox + sfx)[:, None]
        if self.amb_cues:
            from cinecode.ambience import ambience_track
            out += ambience_track(self.amb_cues, n, sr) * (1 - AMB_DUCK * speaking)[:, None]
        pk = np.abs(out).max()
        if pk > db(-1.5):
            out *= db(-1.5) / pk
        return out.astype(np.float32)


def pixel_wipe(surf, p, seed=11, block=48):
    """Cover a share p (0..1) of the picture with blocks of the join colour, in a fixed random order that runs
    roughly left to right."""
    if p <= 0:
        return
    cr = cairo.Context(surf)
    nx, ny = W // block + 1, H // block + 1
    rng = np.random.default_rng(seed)
    order = rng.random((ny, nx)) * 0.6 + np.linspace(0, 0.4, nx)[None, :]
    ys, xs = np.nonzero(order < p)
    for y, x in zip(ys, xs):
        cr.rectangle(x * block, y * block, block, block)
    cr.set_source_rgb(*WIPE_RGB)
    cr.fill()
    surf.flush()


def wipe_amount(T, end, wipe_in=True, wipe_out=True):
    a = 1 - T / WIPE if wipe_in and T < WIPE else 0.0
    b = (T - (end - WIPE)) / WIPE if wipe_out and T > end - WIPE else 0.0
    return clamp(max(a, b))


def render(out, frame_fn, end, audio_fn, frames=None, prefix="f", voiced=False, grain=0.006, wipe_in=True,
           wipe_out=True):
    """frames=[t,...] -> PNG stills only; otherwise the full mp4 (with loudnorm only once the voice exists)."""
    out = pathlib.Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    if frames is not None:
        paths = []
        for T in frames:
            cr = cairo.Context(surf)
            frame_fn(cr, T)
            hud.crt(surf, T, grain=grain)
            p = out.parent / f"{prefix}_{T:05.2f}.png"
            surf.write_to_png(str(p))
            paths.append(p)
        return paths
    import soundfile as sf
    wav = out.with_suffix(".wav")
    sf.write(str(wav), audio_fn(), A.SR)
    silent = out.with_name(out.stem + "_v.mp4")
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-pix_fmt", "yuv420p",
           str(silent)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(end * FPS)):
        T = i / FPS
        cr = cairo.Context(surf)
        frame_fn(cr, T)
        hud.crt(surf, T, grain=grain)
        surf.flush()
        pixel_wipe(surf, wipe_amount(T, end, wipe_in, wipe_out))
        p.stdin.write(bytes(surf.get_data()))
    p.stdin.close()
    p.wait()
    af = "volume=3dB"          # the full episode is loudness-normalised once, in assemble
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(silent), "-i", str(wav), "-c:v", "copy",
                    "-af", af, "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                    str(out)], check=True)
    silent.unlink()
    return [out, wav]
