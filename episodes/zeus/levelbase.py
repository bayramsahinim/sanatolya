"""Shared plumbing for LEVEL 4 onwards: narration (recorded take or estimate), shot list, frame loop, CLI.

    B = LevelBase("level4", LINES, pause_after={...})
    B.shots([("war", "p1"), ...])          # shot name -> the line it starts on
    ... define shot_* functions, hud_layer, build_audio ...
    B.main(SHOT_FN, hud_layer, build_audio, kinds=SHOT_KIND, amb_front=ambience_front)
"""
import json
import pathlib
import sys

from cinecode import levelkit as K
from cinecode.chibi import set_clock
from episodes.zeus.hook import flash, LAST_SET, ambience_front as palace_front

TTS = pathlib.Path("assets/audio/tts_zeus")
CARD = K.HEAD + 0.3          # no level card any more: the voice comes in K.HEAD s after the join


class LevelBase:
    def __init__(self, name, lines, pause_after=None, card=CARD, tail=K.TAIL, skip=()):
        self.name = name
        self.lines = lines
        wav = TTS / f"{name}_Charon.wav"
        js = wav.with_suffix(".json")
        self.voice = str(wav) if wav.exists() and js.exists() else None
        self.take = json.loads(js.read_text()) if self.voice else None
        self.card = card
        self.N = K.Narration(lines, lead=card - 0.3, measured=self.take, pause_after=pause_after or {}, skip=skip)
        self.END = self.N.end() + tail
        self.shot_list = [("card", 0.0)]

    def V(self, k, i=0):
        return self.N.V(k, i)

    def w(self, k, n):
        return self.N.word_t(k, n)

    def tk(self, key, fallback):
        """A beat measured in the take, mapped to video time (or the estimate if there is no take)."""
        if self.take and key in self.take:
            v = self.take[key]
            return [self.N.take_t(x) for x in v] if isinstance(v, list) else self.N.take_t(v)
        return fallback

    def shots(self, pairs, early=0.3):
        self.shot_list = [("card", 0.0)] + [(nm, 0.0 if i == 0 else self.V(k) - early)
                                            for i, (nm, k) in enumerate(pairs)]     # the first scene from frame 0
        self.T0 = dict(self.shot_list)
        return self.shot_list

    def shot_at(self, T):
        cur = self.shot_list[0]
        for sh in self.shot_list:
            if T >= sh[1]:
                cur = sh
        return cur

    def next_t(self, name):
        names = [n for n, _ in self.shot_list]
        i = names.index(name)
        return self.shot_list[i + 1][1] if i + 1 < len(names) else self.END

    def main(self, shot_fn, hud_layer, build_audio, kinds=None, amb_front=None, flash_cuts=True):
        def frame(cr, T):
            set_clock(T)
            LAST_SET[0] = None
            name, t0 = self.shot_at(T)
            cr.set_source_rgb(0, 0, 0)
            cr.paint()
            shot_fn[name](cr, T - t0, T)
            if kinds and name in kinds and amb_front:
                amb_front(cr, kinds[name], T)
            else:
                palace_front(cr, T)
            if flash_cuts:
                for nm, ts in self.shot_list[2:]:
                    if 0 <= T - ts < 0.12:
                        flash(cr, 0.2 * (1 - (T - ts) / 0.12))
            hud_layer(cr, T)
            if self.voice is None:
                K.subtitle(cr, T, self.N)
        self.frame = frame
        return frame

    def cli(self, build_audio):
        args = sys.argv[1:]
        fr = None
        if "--frames" in args:
            i = args.index("--frames")
            fr = [float(x) for x in args[i + 1].split(",")]
            args = args[:i] + args[i + 2:]
        out = args[0] if args else f"output/zeus/{self.name}/{self.name}.mp4"
        print(K.render(out, self.frame, self.END, build_audio, fr, prefix=self.name[:2] + self.name[-1],
                       voiced=self.voice is not None))
