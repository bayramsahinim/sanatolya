"""The score of Taken: one tune for the two of them (F major). Whole while they build, cut off in the middle when the chair is empty,
alone on a piano in the rain, in D minor on horns when he gets up, and it never ends: the last bar is missing on purpose.
MuseScore General samples through fluidsynth. 120 bpm, the cuts sit on the beat.

needs: apt-get install fluidsynth musescore-general-soundfont-lossless ; pip install mido
usage: python -m episodes.taken.score      -> build/taken/score.wav
"""
import json
import os
import subprocess

import mido
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, "..", "..", "build", "taken")
B = json.load(open(os.path.join(HERE, "beats.json")))
PROG = dict(piano=0, celesta=8, glock=9, box=10, violin=40, viola=41, cello=42, bass=43, trem=44, pizz=45, harp=46, timp=47, strings=48, slow=49, choir=52, horn=60, tbone=57, tuba=58, marimba=12, bells=14,  flute=73, clar=71, bassoon=70, oboe=68)
PAN = dict(tbone=80, tuba=84, marimba=58, violin=48, cello=78, bass=84, horn=44, flute=56, harp=36, celesta=80, box=70, clar=74, bassoon=80, pizz=60)
CH = {}
EV = []


def ch(name):
    if name not in CH:
        CH[name] = len(CH)                    # 16 channels are not enough: every instrument gets its own track, 12 to a file
        EV.extend([(0, name, mido.Message("program_change", program=PROG[name])), (0, name, mido.Message("control_change", control=10, value=PAN.get(name, 64))),
                   (0, name, mido.Message("control_change", control=91, value=70))])
    return name


def n(name, t, d, p, v=70):
    for q in (p if isinstance(p, (list, tuple)) else [p]):
        EV.append((t, ch(name), mido.Message("note_on", note=int(q), velocity=int(max(1, min(127, v))))))
        EV.append((t + d, ch(name), mido.Message("note_off", note=int(q))))


def swell(name, pts):
    """pts: [(t, 0..127)], expression curve"""
    for (a, x), (b, y) in zip(pts, pts[1:]):
        k = max(1, int((b - a) / .04))
        for i in range(k + 1):
            EV.append((a + (b - a) * i / k, ch(name), mido.Message("control_change", control=11, value=int(x + (y - x) * i / k))))


# the tune, in beats: up to each other, and back home
US = [(.5, 77), (.5, 81), (1, 84), (1, 82), (1, 81), (.5, 79), (.5, 77), (1, 79), (2, 72)]
HOME = [(.5, 77), (.5, 81), (1, 84), (1, 86), (1, 84), (.5, 82), (.5, 81), (1, 79), (2, 77)]
MIN = [(.5, 74), (.5, 77), (1, 81), (1, 79), (1, 77), (.5, 76), (.5, 74), (1, 76), (2, 69)]


def tune(name, t, beat, notes, v=80, tr=0, leg=1.04):
    for b, p in notes:
        n(name, t, b * beat * leg, p + tr, v)
        t += b * beat
    return t


def ost(t0, t1, step, pat, v0, v1, names=("cello", "pizz")):
    k, t = 0, t0
    while t < t1 - .02:
        u = (t - t0) / max(.01, t1 - t0)
        v = (v0 + (v1 - v0) * u) * (1.18 if k % 4 == 0 else .82)
        for m in names:
            n(m, t, step * .8, pat[k % len(pat)] + (12 if m == "pizz" else 0), v)
        t += step
        k += 1


def pad(name, t, d, chords, v):
    k = d / len(chords)
    for i, c in enumerate(chords):
        n(name, t + i * k, k * 1.08, c, v)


F, BB, C7, DM, GM, AM = [53, 60, 65, 69], [53, 58, 62, 70], [52, 60, 64, 70], [50, 57, 62, 65], [50, 55, 62, 70], [52, 57, 61, 67]


def compose():
    b = B
    # hands that slip
    swell("trem", [(0, 122), (.9, 108), (1.02, 127), (1.36, 110), (1.56, 0)])
    n("trem", 0, 1.5, [50, 57, 62, 65, 74], 104)
    n("strings", 0, .45, [50, 57, 62, 77], 112)
    ost(.02, 1.4, .125, [38, 50, 45, 50, 39, 51, 46, 51], 96, 116)
    n("horn", 0, .9, [50, 57], 100)
    n("violin", .05, .95, 89, 92)
    n("violin", 1.02, .45, 88, 96)
    n("strings", 1.02, .42, [49, 55, 58, 64, 76], 116)
    # morning
    d = b["dawn"]
    swell("slow", [(d - .02, 20), (d + 1.6, 100), (d + 3.4, 116), (b["build"] + 1, 80), (b["door"], 0)])
    pad("slow", d, 3.6, [F, BB, [55, 60, 64, 67]], 78)
    n("flute", d + .25, .5, 72, 60)
    tune("piano", d + .5, .5, US[:6], 78)
    tune("flute", d + 1.5, .5, [(1, 82), (1, 81), (.5, 79), (.5, 77), (1, 79)], 72)
    for i in range(14):
        n("harp", d + .02 + .25 * i, .9, (53, 60, 65, 69, 72, 69, 53, 58, 65, 70, 74, 70, 60, 67)[i], 54)
    # they build
    t = b["build"]
    ost(t, t + 2.4, .25, [53, 60, 57, 60, 58, 65, 62, 65, 60, 64], 78, 92, ("pizz",))
    ost(t + .125, t + 2.4, .25, [77, 81, 84, 81, 82, 86, 82, 86, 84, 88], 58, 78, ("marimba",))
    tune("flute", t, .5, [(.5, 77), (.5, 81), (1, 84), (1, 86), (1, 84), (.5, 88)], 84)
    tune("clar", t, .5, [(1, 72), (1, 77), (1, 77), (1, 79), (.5, 79)], 66)
    n("strings", t + 2.25, .45, [53, 60, 65, 69, 77], 88)
    n("glock", t + 2.25, .8, [89, 93], 62)
    # his door
    t = b["door"]
    for i, p in enumerate((53, 60, 53, 60)):
        n("pizz", t + .5 + .25 * i, .12, p, 74)
    for dt, p in ((.5, 72), (.75, 77), (1.0, 81)):
        n("clar", t + dt, .16, p, 74)
    n("clar", t + 1.25, .3, 84, 78)
    n("trem", t + 1.55, .46, [64, 70, 73], 58)
    n("pizz", t + 2.02, .2, [41, 53], 104)
    n("bassoon", t + 2.02, .3, 41, 96)
    n("bassoon", t + 2.5, .16, 48, 76)
    n("bassoon", t + 2.72, .3, 41, 74)
    for i, p in enumerate((84, 81, 84, 81, 77)):
        n("flute", t + 2.5 + .125 * i, .12, p, 66)
    # the three of them
    t = b["paint"]
    swell("strings", [(t - .3, 60), (t + 1.6, 116), (t + 2.6, 80)])
    pad("strings", t, 2.5, [F, BB, C7], 84)
    tune("violin", t, .5, HOME[:5], 82)
    tune("cello", t, .5, [(1, 53), (1, 57), (1, 58), (1, 62), (1, 60)], 80)
    ost(t, t + 2.4, .25, [65, 69, 72, 69, 65, 70, 74, 70, 67, 72], 52, 56, ("harp",))
    # a table for two
    t = b["table"]
    swell("slow", [(t - .3, 40), (t + 1, 88), (b["field"] + 1.6, 84), (b["field"] + 2.6, 30), (b["growl"], 0)])
    pad("slow", t, 5.4, [F, DM, BB, C7], 64)
    tune("box", t + .02, .5, US, 88)
    n("clar", t + 1.25, .22, 77, 60)
    n("clar", t + 1.5, .5, 81, 62)
    # flowers ... and the frame
    t = b["field"]
    tune("oboe", t + .5, .5, HOME[:5], 70)
    for i in range(8):
        n("harp", t + .25 * i, .8, (58, 65, 70, 74, 60, 64, 67, 72)[i], 50)
    swell("trem", [(t + 1.5, 0), (t + 2.6, 96), (t + 3.2, 70), (b["growl"] + .2, 104), (b["growl"] + .7, 40), (b["growl"] + 1.0, 0)])
    n("trem", t + 1.5, 2.9, [47, 48, 53, 54], 78)
    n("violin", t + 2.1, 1.1, [89, 90], 46)
    n("celesta", t + 2.1, .5, 78, 48)
    n("celesta", t + 2.75, .5, 77, 40)
    n("cello", b["growl"] + .02, .8, 36, 92)
    # nobody at the table
    t = b["back"]
    n("slow", t - .3, 1.45, [53, 60, 65], 58)
    swell("slow", [(b["growl"] + .5, 0), (t, 80), (t + 1.15, 70), (t + 1.2, 0)])
    tune("clar", t, .5, [(.5, 77), (.5, 81), (.9, 84)], 72)                                # the tune stops in the middle of a bar
    n("violin", b["chair"] - .1, 1.15, 88, 34)
    # the light
    t = b["light"]
    swell("trem", [(t, 30), (t + .95, 127), (b["drag"] + .2, 100), (b["grab"], 116), (b["him"], 96), (b["slip"], 60)])
    n("trem", t, 1.0, [57, 58, 63, 64, 70], 92)
    n("cello", t + .02, .95, 33, 100)
    # run
    t0, t1 = b["drag"], b["slip"]
    ost(t0, b["grab"] + .28, .125, [38, 50, 45, 50, 41, 53, 46, 50], 104, 120, ("cello", "pizz"))
    ost(b["grab"] + .3, t1, .125, [34, 46, 41, 46, 38, 50, 45, 50], 100, 118)
    swell("strings", [(t0 - .02, 100), (b["grab"] + .28, 126), (b["him"], 104), (t1 - .05, 124), (t1 + .1, 88), (t1 + .72, 127), (b["gone"] + .3, 110), (b["gone"] + .55, 0)])
    for i, c in enumerate(([50, 57, 62, 65], [50, 57, 62, 69], [53, 58, 65, 70], [55, 61, 64, 70])):
        n("strings", t0 + .5 * i, .5, c, 104)
    n("horn", t0, .5, 62, 100)
    n("horn", t0 + .5, .5, 65, 102)
    n("horn", t0 + 1, .5, 69, 106)
    n("horn", t0 + 1.5, .7, [70, 64], 110)
    c = b["grab"] + .3
    n("strings", c, .7, [46, 53, 58, 62, 74], 122)
    n("tbone", c, .7, [46, 53, 58], 104)
    n("strings", b["him"], .5, [50, 57, 62, 65], 104)
    n("strings", b["him"] + .5, .5, [52, 57, 61, 67], 110)
    n("horn", b["him"], .5, 69, 98)
    n("horn", b["him"] + .5, .5, 73, 104)
    # the tune again, for one breath
    s = b["slip"]
    n("strings", s, .74, [46, 58, 62, 65], 82)
    tune("violin", s, .5, [(.4, 77), (.4, 81), (.68, 86)], 96)
    n("strings", s + .74, .62, [44, 56, 59, 62, 74], 120)
    n("trem", s + .74, .6, [62, 65, 68, 71], 110)
    n("violin", s + .74, .55, 85, 104)
    g = b["gone"]
    n("strings", g + .02, .34, [38, 50, 57, 62], 116)
    n("tbone", g + .02, .34, [38, 45, 50], 104)
    n("slow", g + 1.0, 1.4, [38, 50], 54)
    swell("slow", [(g + .9, 0), (g + 1.6, 80), (b["rain"] + .4, 50), (b["rain"] + 2.6, 86), (b["bow"], 74), (b["fist"], 90), (b["fist"] + .4, 60)])
    # rain
    r = b["rain"]
    tune("piano", r + .15, .62, MIN, 74)
    for i, p in enumerate((50, 58, 55, 45)):
        n("piano", r + .15 + 1.24 * i, 1.5, [p, p + 7 if p != 45 else 57], 48)
    pad("slow", r + 1.2, 3.8, [[46, 53, 62], [43, 50, 58], [45, 52, 57]], 52)
    # her bow
    w = b["bow"]
    swell("cello", [(w - .2, 70), (w + 1.4, 116), (w + 2.6, 100), (b["fist"], 118), (b["fist"] + .5, 60), (b["fist"] + .9, 90)])
    tune("cello", w, .55, [(.5, 62), (.5, 65), (1.5, 69), (.5, 70), (1, 69), (1, 65), (1.4, 64)], 96)
    pad("slow", w, 3.5, [DM, [46, 53, 58, 65], [45, 52, 57, 61]], 60)
    n("piano", w + 1.1, 1.2, [74, 77], 40)
    n("piano", w + 2.4, 1.2, [73, 76], 38)
    # he gets up
    f = b["fist"]
    for i, dt in enumerate((.5, 1.0, 1.25, 1.5, 1.75)):
        n("cello", f + dt, .2, [38, 45], 78 + 9 * i)
        n("bass", f + dt, .2, 38, 74 + 9 * i)
    swell("trem", [(f + .4, 0), (f + 1.98, 122), (b["forge"] + .1, 0)])
    n("trem", f + .5, 1.5, [50, 57, 62, 65], 84)
    n("horn", f + 1.0, .5, 62, 70)
    n("horn", f + 1.5, .5, 65, 86)
    # iron
    t = b["forge"]
    pat = [38, 50, 38, 45, 41, 50, 38, 45]
    ost(t, b["helmet"] + .5, .125, pat, 102, 118, ("cello", "pizz"))
    ost(t, b["helmet"] + .5, .5, [38, 38, 41, 43], 96, 108, ("bass", "tuba"))
    swell("strings", [(t - .05, 92), (b["helmet"], 124), (b["helmet"] + .55, 120), (b["tie"] - .05, 40), (b["tie"] + .5, 104), (b["walk"], 116), (b["flint"] + .1, 90), (b["flint"] + .8, 60)])
    for i, c in enumerate(([50, 57, 65], [50, 58, 65], [53, 60, 69], [55, 62, 70], [57, 62, 69], [58, 65, 74], [60, 67, 76], [61, 64, 73])):
        n("strings", t + .5 * i, .4, c, 92 + 3 * i)
    tune("horn", t, .5, [(.5, 62), (.5, 65), (1, 69), (1, 67), (1, 65), (.5, 64), (.5, 62), (1, 64), (1, 69), (1, 70)], 102)
    tune("tbone", t + 2, .5, [(2, 50), (1, 53), (1, 55), (1, 57)], 88)
    h = b["helmet"]
    n("strings", h + .5, .46, [57, 61, 64, 69, 81], 112)                                    # a hero's chord, held up ...
    n("horn", h + .5, .46, [69, 73], 104)
    n("harp", h + .5, .4, [81, 85, 88], 70)
    n("bassoon", h + 1.12, .22, 45, 84)                                                     # ... clonk
    n("pizz", h + 1.12, .15, 45, 80)
    t = b["tilt"]
    n("pizz", t + .15, .12, 57, 74)
    n("bassoon", t + .15, .2, 50, 76)
    n("clar", t + .48, .22, 73, 72)
    n("clar", t + .7, .24, 74, 70)
    # her ribbon
    t = b["tie"]
    tune("box", t, .5, [(.5, 77), (.5, 81), (1, 84)], 92)
    n("strings", t, 1.0, [46, 58, 62, 65], 76)
    ost(t + .5, t + 1, .125, [45, 57, 52, 57], 80, 112, ("cello", "pizz"))
    # the two of them
    t = b["walk"]
    ost(t, b["flint"], .125, pat, 112, 122, ("cello", "pizz"))
    n("bass", t, .7, 38, 112)
    n("bass", t + .75, .7, 34, 112)
    tune("horn", t, .5, [(.5, 74), (.5, 77), (1, 81), (.9, 79)], 114)
    tune("strings", t, .5, [(.5, 74), (.5, 77), (1, 81), (.9, 79)], 112)
    n("strings", t, .75, [50, 57, 62], 104)
    n("strings", t + .75, .75, [46, 53, 58], 104)
    n("choir", t, 1.5, [62, 65, 69], 84)
    # the frame
    t = b["flint"]
    for i, dt in enumerate((.22, .52, .82)):
        n("pizz", t + dt, .1, [50, 57 + i], 84 + 8 * i)
    swell("choir", [(b["walk"], 100), (t, 40), (t + .84, 126), (b["home"], 100), (b["home"] + .3, 40), (b["home"] + 1.4, 124), (b["jump"] + .6, 90), (b["jump"] + .8, 0)])
    n("choir", t + .84, .8, [50, 57, 64, 69], 108)
    n("strings", t + .84, .7, [45, 57, 64, 70], 104)
    n("tbone", t + .84, .7, [38, 45], 92)
    # one window
    t = b["home"]
    tune("piano", t, .5, [(.5, 77), (.5, 81), (.8, 84)], 76)
    n("slow", t, .8, [53, 58, 65], 62)
    n("choir", t + .75, .78, [57, 61, 64, 69], 92)
    ost(t + .75, b["jump"] + .5, .125, [45, 57, 52, 57], 90, 122, ("cello", "pizz"))
    t = b["jump"]
    n("strings", t, .55, [57, 64, 69, 73, 81], 118)
    n("horn", t, .55, [69, 76], 108)
    for i in range(6):
        n("harp", t + .3 + .04 * i, .5, (69, 73, 76, 81, 85, 88)[i], 74)
    n("bassoon", t + .8, .2, 57, 66)
    n("pizz", t + .8, .12, 57, 62)
    for i in range(5):
        n("pizz", t + 1.08 + .06 * i, .08, 62 + 3 * i, 66)
    # below
    t = b["land"]
    swell("slow", [(t - .1, 0), (t + .5, 104), (b["scrap"], 80), (b["reveal"], 96)])
    n("slow", t + .3, 2.0, [38, 45, 51], 84)
    n("tuba", t + .42, .8, 38, 82)
    n("bass", t + .42, 3.4, 38, 80)
    swell("choir", [(t, 0), (t + 1.2, 92), (b["scrap"], 40), (b["reveal"], 60), (b["reveal"] + 1.8, 96), (b["black"] - .15, 127), (b["black"] - .02, 0)])
    n("choir", t + .4, 1.9, [50, 57, 63], 74)
    n("celesta", t + 1.6, .5, 87, 42)
    t = b["scrap"]
    tune("box", t + .55, .5, [(.5, 77), (.5, 81), (1.2, 84)], 88)
    n("slow", t, 1.6, [46, 53, 62], 62)
    n("bass", t + 1.35, 1.0, 37, 104)
    # the floor has fingers
    t = b["reveal"]
    e = b["black"] - .04
    swell("strings", [(t, 40), (t + 1.6, 96), (t + 2.0, 127), (e - .1, 127), (e, 0)])
    swell("trem", [(t - .4, 0), (t + 1.7, 104), (e, 127)])
    n("trem", t - .4, e - t + .4, [50, 51, 57, 58], 84)
    ost(t + .5, t + 1.9, .25, [38, 39, 38, 39], 84, 116, ("cello", "bass"))
    n("violin", t + .4, 1.5, 93, 44)
    x = t + 1.9                                                                             # two eyes
    n("strings", x, e - x, [38, 50, 56, 62, 68], 118)
    n("tbone", x, 1.0, [38, 45, 50], 118)
    n("horn", x, 1.0, [56, 62], 116)
    n("tbone", x + 1.0, e - x - 1.0, [39, 46, 51], 122)
    n("horn", x + 1.0, e - x - 1.0, [57, 63], 120)
    n("tuba", x, 1.0, 38, 112)
    n("tuba", x + 1.0, e - x - 1.0, 39, 116)
    n("choir", x, 1.0, [62, 68, 74], 112)
    n("choir", x + 1.0, e - x - 1.0, [63, 69, 75], 118)
    ost(x, e, .125, [50, 51, 56, 57], 100, 124, ("cello", "pizz"))
    # somebody still has a button to press
    t = b["black"]
    for i in range(6):
        n("pizz", t + .34 + .15 * i, .1, (53, 57, 53, 57, 53, 60)[i], 66)
    p = b["boop"]
    n("clar", t + 1.36, .28, 79, 60)
    n("pizz", p, .15, [53, 60, 65], 88)
    for dt, q in ((.16, 77), (.32, 81), (.48, 84)):
        n("box", p + dt, .9, q, 92)
        n("glock", p + dt, .6, q, 34)
    n("pizz", p + .8, .15, [53, 65], 70)


def main():
    compose()
    os.makedirs(BUILD, exist_ok=True)
    jobs, outs = [], []
    for part in range((len(CH) + 11) // 12):
        mine = {k: v % 12 for k, v in CH.items() if v // 12 == part}
        mid = mido.MidiFile(ticks_per_beat=1000)
        tr = mido.MidiTrack()
        mid.tracks.append(tr)
        tr.append(mido.MetaMessage("set_tempo", tempo=1000000))
        last = 0
        for t, nm, m in sorted((e for e in EV if e[1] in mine), key=lambda e: (round(e[0] * 1000), e[2].type != "program_change", e[2].type != "control_change", e[2].type != "note_off")):
            k, c = max(0, round(t * 1000)), mine[nm]
            tr.append(m.copy(time=k - last, channel=c if c < 9 else c + 1))
            last = k
        f = os.path.join(BUILD, f"score{part}.mid")
        mid.save(f)
        outs.append(f[:-3] + "wav")
        jobs.append(subprocess.Popen(["fluidsynth", "-ni", "-q", "-g", "0.45", "-r", "48000", "-o", "synth.reverb.active=1", "-o", "synth.reverb.room-size=0.62", "-o", "synth.reverb.width=60", "-o", "synth.reverb.level=0.55",
                                      "-o", "synth.chorus.active=0", "-F", outs[-1], "/usr/share/sounds/sf2/MuseScore_General_Full.sf2", f]))
    assert all(j.wait() == 0 for j in jobs)
    x = [sf.read(o)[0] for o in outs]
    y = np.zeros((max(map(len, x)), 2))
    for a in x:
        y[:len(a)] += a
    sf.write(os.path.join(BUILD, "score.wav"), y.astype(np.float32), 48000, subtype="FLOAT")
    print("score.wav", len(CH), "instruments", len(EV), "events")


if __name__ == "__main__":
    main()
