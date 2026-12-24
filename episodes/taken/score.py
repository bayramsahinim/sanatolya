"""The score of Taken, part 1 (final revision): ONE family tune (US / HOME, bent into MIN), ONE tempo (120 bpm), a new light on it in every part.
0-1.7 danger | 2-14 the tune, piano and soft strings, 90 to the minute | 14-19.5 supper: the music box, it does not get to finish | 19.5-23 nothing, then a low drone
23-32 dark: basses, cellos, low drums, clusters, a violin that begs (in 25-26, the shock, it only holds its breath) | 34-37.2 the tune alone, his empty hand | 37.2-40.3 it turns into anger,
three blows, a climb, and a hole where his scream should be | 40.75 the sky answers with the tune | 43-46.7 what is left of it | 47.75-57 it finds its feet, no triumph | 59.75-66 wonder, wide and slow |
66-69 dread | 70-73.5 the tune, close, it opens when her face comes out of the ash | 73.5-77.5 the ground, the prints | 77.5 the music box asks a question. cut. No brass fanfare, no woodwinds, no pizzicato jokes.
Samples: MuseScore General (MIT, parts CC0 / public domain) through fluidsynth. The notes are our own.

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
PROG = dict(piano=0, celesta=8, glock=9, box=10, violin=40, viola=41, cello=42, bass=43, trem=44, pizz=45, harp=46, timp=47, strings=48, slow=49, choir=52, horn=60, tbone=57, tuba=58, marimba=12, bells=14,  flute=73, clar=71, bassoon=70, oboe=68, taiko=116, bowed=92, solo=40, solocello=42)
PAN = dict(tbone=80, tuba=84, marimba=58, violin=48, cello=78, bass=84, horn=44, flute=56, harp=36, celesta=80, box=70, clar=74, bassoon=80, pizz=60)
CH = {}
EV = []


def ch(name):
    if name not in CH:
        CH[name] = len(CH)                    # 16 channels are not enough: every instrument gets its own track, 12 to a file
        EV.extend([(0, name, mido.Message("program_change", program=PROG[name])), (0, name, mido.Message("control_change", control=10, value=PAN.get(name, 64))),
                   (0, name, mido.Message("control_change", control=91, value=70))])
    return name


NOTES = []
MV = [0, 0, 1]                                # a passage written at one time and played at another: (written, played, stretch)


def mv(src=0, dst=0, k=1):
    MV[:] = [src, dst, k]


def film(t):
    return MV[1] + (t - MV[0]) * MV[2]


def n(name, t, d, p, v=70, pad=False):
    t, d = film(t), d * MV[2]
    for q in (p if isinstance(p, (list, tuple)) else [p]):
        NOTES.append([ch(name), int(q), max(0, t), max(0, t) + d, int(max(1, min(127, v))), pad])


def write_notes():
    """One key can only sound once: if a note starts while the same note still sounds, the end of the first would cut the second off (this
    is what made the first score choppy). Chord tones that stay are tied; repeated melody notes end just before the next one."""
    by = {}
    for x in NOTES:
        by.setdefault((x[0], x[1]), []).append(x)
    ties = 0
    for (name, q), L in by.items():
        L.sort(key=lambda x: x[2])
        out = [L[0]]
        for x in L[1:]:
            a = out[-1]
            if x[2] < a[3] + .03 and x[5] and a[5]:
                a[3], ties = max(a[3], x[3]), ties + 1
                continue
            if x[2] < a[3] + .012:
                a[3] = max(a[2] + .03, x[2] - .012)
            out.append(x)
        for x in out:
            EV.append((x[2], name, mido.Message("note_on", note=q, velocity=x[4])))
            EV.append((x[3], name, mido.Message("note_off", note=q)))
    print(ties, "tied chord tones")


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


# chords: (bass, four voices close to each other so that they glide)
CH4 = dict(F=(41, [57, 60, 65, 69]), Bb=(46, [58, 62, 65, 70]), Gm=(43, [58, 62, 67, 70]), C=(48, [55, 60, 64, 67]), C7=(48, [58, 60, 64, 67]), Dm=(38, [57, 62, 65, 69]), Bbm=(46, [58, 61, 65, 67]), Fm=(44, [56, 60, 65, 68]),
           EbD=(38, [58, 63, 67, 70]), A=(45, [57, 61, 64, 69]), A7=(45, [55, 61, 64, 69]), Asus=(45, [57, 62, 64, 69]), Edim=(40, [55, 58, 61, 67]), BbF=(41, [58, 62, 65, 70]))
_day = [(2, "F"), (3, "Bb"), (4, "Gm"), (5, "C7"), (6, "F"), (7, "Bb"), (8, "C7"), (9, "F"), (9.5, "Bb"), (10, "F")]
_late = [(31.5, "Bb"), (32.25, "C"), (32.75, "Dm"), (34.0, "Bb"), (35.0, "Gm"), (35.75, "A"), (36.25, "F"), (37.0, "C"), (37.5, "Dm"), (38.0, "Bb"), (38.25, "Gm"), (39.25, "A"), (39.9, "Bb"), (40.45, "C"), (41, None),
         (43.5, "F"), (45.0, "Bb"), (46.5, "Dm"), (47.5, "Bb"), (48.0, "C"), (48.5, "F"), (49.25, "Bbm"), (49.72, None)]
HARM = [(0, "Dm"), (1.0, "Edim"), (1.72, None)] + [(round(2 + (t - 2) * 4 / 3, 4), c) for t, c in _day] + [
    (14, "F"), (15.3333, "Bb"), (16.6667, "Gm"), (17.5, "Bbm"), (18.5, "Dm"), (19.48, None), (23, "Dm"), (24, "EbD"), (25, None), (26, "EbD"), (27, "Dm"), (28, "EbD"), (29, "Dm"), (30.5, "Bbm"), (31.5, "Edim"), (32.0, None),
    (34.25, "Dm"), (35.75, "Gm"), (36.5, "A"), (37.25, "Dm"), (38.5, "Bbm"), (39.0, "EbD"), (39.5, "Edim"), (40.28, None), (40.75, "Bb"), (41.5, "Gm"), (42.25, "Dm"), (43.0, None),
    (43.3, "Dm"), (44.75, "Gm"), (45.5, "Bb"), (46.3, "A"), (46.72, None)] + [(t + 16.25, c) for t, c in _late] + [
    (70, "Bb"), (71.25, "C"), (71.75, "F"), (72.5, "Bb"), (73.0, "C"), (73.5, "Dm"), (74.5, "EbD"), (75.5, "Dm"), (80.25, None)]
DYN = [(0, 112), (1.6, 118), (2, 98), (11.3, 104), (14, 94), (17.5, 86), (19.4, 64), (20.5, 78), (22.9, 108), (23, 114), (24.9, 118), (25, 84), (25.9, 92), (26, 114), (29.0, 118), (32.0, 125), (33.9, 88), (34.2, 88), (37.2, 96), (38.5, 116),
       (39.5, 122), (40.25, 127), (40.7, 124), (41.5, 116), (42.8, 92), (43.3, 94), (46.7, 86), (49, 98), (54.15, 112), (54.65, 92), (55.75, 104), (57.25, 70), (58.25, 74), (59.75, 98), (61.25, 114), (62.75, 120), (64.25, 104), (65.75, 88), (66.05, 118), (67.65, 110),
       (68.95, 84), (69.95, 92), (71.7, 98), (71.8, 116), (73.4, 98), (74, 88), (75.5, 114), (76.5, 122), (77.45, 127), (77.6, 116), (79.2, 108), (80.25, 127), (81.5, 127)]


def at(t):
    return [c for x, c in HARM if x <= film(t) + 1e-4][-1]


def cresc(name, t0, t1, p, v0, v1, step=.125):
    """a roll on one note that grows"""
    t = t0
    while t < t1 - .02:
        n(name, t, step * 1.2, p, v0 + (v1 - v0) * ((t - t0) / (t1 - t0)) ** 1.6)
        t += step


def compose():
    b = B
    # ---- the floor: strings, one chord gliding into the next
    for (t0, c), (t1, nx) in zip(HARM, HARM[1:]):
        if not c:
            continue
        bass, up = CH4[c]
        d, happy, sad = t1 - t0, 2 <= t0 < 19, 34 <= t0 < 37 or 43 <= t0 < 48.9 or 70 <= t0 < 71.7
        dark = 23 <= t0 < 33 or 37 <= t0 < 40.5 or 73.5 <= t0
        v = 46 if happy else 34 if sad else 52
        cut = d + (.0 if nx is None else .2)
        if not (sad and (t0 < 35 or 43 <= t0 < 44.5)):
            n("slow", t0 - .05 if t0 else 0, cut, [q - 12 for q in up[:3]] if dark else up, v, True)
        n("cello", t0, d if nx is None else d + .06, bass + (12 if bass < 43 else 0), v + 4 if not sad else 32, True)
        if not happy and not sad:
            n("bass", t0, d if nx is None else d + .04, bass, v + 4, True)
    roll = (0, 1, 2, 3, 2, 1, 2, 1)

    def thread(t0, t1, v0, v1, step=.25, low=False):
        """the piano figure that ties the scenes together"""
        k, t = 0, t0
        while t < t1 - .02:
            c = at(t)
            if c:
                bass, up = CH4[c]
                v = v0 + (v1 - v0) * (t - t0) / (t1 - t0)
                n("piano", t, step * 2.2, up[roll[k % 8]] - (12 if low and roll[k % 8] > 1 else 0), v * (1.15 if k % 4 == 0 else .9))
                if k % 8 == 0 or (c != at(t - step) and k % 2 == 0):
                    n("piano", t, 1.6, [bass, bass + 12] if low else bass, v * .95)
            t = round(t + step, 4)
            k += 1

    def engine(t0, t1, v0, v1, dbl=False):
        """low strings that walk, then run: root, root, the half step above, the fifth"""
        k, t = 0, t0
        while t < t1 - .02:
            c, u = at(t), (t - t0) / (t1 - t0)
            if c:
                r = CH4[c][0]
                r = r if r < 47 else r - 12
                v = v0 + (v1 - v0) * u
                q = (0, 0, 1, 0, 7, 0, 1, 3)[k % 8] if c in ("Dm", "EbD") else (0, 0, 7, 0, 12, 0, 7, 0)[k % 8]
                n("cello", t, .21, r + 12 + q, v * (1.12 if k % 4 == 0 else .82))
                if k % 2 == 0:
                    n("bass", t, .4, r, v * .9)
                if dbl and u > .35:
                    n("viola", t + .125, .1, r + 12, v * .5)
            t = round(t + .25, 4)
            k += 1

    def drum(ts, v, p=43):
        for i, t in enumerate(ts):
            n("taiko", t, .9, p - (i % 2) * 3, v)
    # ---- 0-1.7 a grip that fails. everything stops with it
    n("trem", 0, 1.0, [50, 57, 62, 65], 92)
    n("trem", 1.0, .7, [52, 58, 61, 67], 104)
    cresc("violin", .3, 1.7, 86, 44, 106)
    n("violin", 0, 1.7, [81, 82], 66)
    n("tbone", 0, 1.0, [38, 45], 58)
    engine(0, 1.7, 88, 108)
    drum((0, .75, 1.25), 72)
    # ---- 2-14 THE TUNE. it belongs to the three of them: piano, and strings that only breathe
    mv(2, 2, 4 / 3)
    thread(2, 11, 38, 44)
    tune("piano", 2, .5, US, 88)
    tune("piano", 6, .5, HOME, 88)
    tune("strings", 6, .5, HOME, 60)
    tune("cello", 6, .5, [(1, 57), (1, 60), (1, 58), (1, 62), (1, 60), (1, 58), (2, 57)], 62)
    n("harp", 9, 1.2, [65, 69, 72], 44)
    n("harp", 10.5, .9, [69, 72, 77], 34)
    mv()
    # ---- 14-19.5 supper. the box plays it for them; at the table nobody hears that a note has gone wrong
    thread(14, 17.4, 36, 32, 1 / 3)
    tune("box", 14, 2 / 3, US[:8], 88)
    tune("piano", 14, 2 / 3, US[:5], 60)
    tune("cello", 14, 2 / 3, [(2, 57), (2, 58), (1.3, 58)], 50)
    n("violin", 17.5, 1.98, 82, 36)                                                         # one thin note that does not belong
    n("bass", 17.5, 1.98, 38, 44)
    tune("box", 18.55, .9, [(.5, 77), (.5, 81)], 62)                                        # it does not get to finish
    # ---- 19.5-23 nothing. then something under the floor
    n("bass", 20.7, 2.3, [26, 27], 54, True)
    n("tuba", 20.85, 2.1, 26, 44)
    n("bowed", 21.0, 2.0, [38, 39], 48)
    n("trem", 21.75, 1.25, [50, 51, 57], 50)
    cresc("cello", 21.5, 23, 38, 36, 100, .25)
    cresc("violin", 21.9, 23, 87, 18, 88, .1)
    # ---- 23-32 no tune, no hope: the half step, the drums, and one violin that begs
    engine(23, 25, 96, 112, True)
    engine(26, 32, 96, 120, True)
    drum((23, 23.5, 23.75, 24.12, 24.5, 26, 26.36, 26.66, 27, 27.36, 27.75, 28.1, 28.5, 29, 29.5, 29.75, 30.5, 31, 31.5, 31.66, 31.82, 31.92), 96)
    n("tuba", 23, 1.9, [26, 38], 84)
    n("trem", 23, 1.0, [50, 57, 62, 65], 98)
    n("trem", 24, 1.0, [51, 58, 63, 67], 106)
    n("choir", 24.1, .9, [51, 58, 63], 88)
    n("violin", 25, 1.0, [86, 87], 52)                                                       # the shock: everything stops but this
    n("bowed", 25, 1.0, [38, 45], 40)
    n("trem", 26, 1.0, [51, 58, 63, 67], 100)
    n("trem", 27, 1.0, [50, 57, 62, 69], 104)
    n("trem", 28, 1.0, [51, 58, 63, 70], 106)
    n("trem", 29, 1.5, [50, 57, 62, 65], 104)
    n("trem", 30.5, 1.0, [58, 61, 65], 104)
    n("trem", 31.5, .5, [52, 58, 61, 67, 70], 118)
    n("choir", 26, 2.0, [51, 58], 74)
    n("tbone", 27, 1.0, [38, 45], 70)
    n("tbone", 28.1, .9, [39, 46], 76)
    for t, d, q in ((24.1, .85, 74), (26, 1.0, 75), (27, .5, 77), (27.5, .6, 81), (28.1, .9, 82), (29, .75, 81), (29.75, .75, 77), (30.5, 1.0, 73), (31.5, .5, 76)):
        n("solo", t, d * 1.05, q, 92)
        n("strings", t, d * 1.05, q - 12, 76)
    cresc("violin", 31.5, 32.0, 88, 60, 120, .07)
    # ---- 32-34.25 only the night. 34.25 his empty hand: the tune alone, bent, very slow
    tune("solocello", 34.25, .75, [(.5, 62), (.5, 65), (1, 69), (1, 67), (1, 64)], 78)
    tune("piano", 34.25, .75, [(.5, 74), (.5, 77), (1, 81), (1, 79), (1, 76)], 50)
    n("piano", 34.25, 1.4, [38, 50], 34)
    n("piano", 35.75, .8, [43, 55], 34)
    # ---- 37.25 and then it is anger. three blows; it climbs; and where his scream should be there is nothing
    cresc("trem", 37.25, 38.5, 50, 30, 100, .125)
    cresc("trem", 37.25, 38.5, 57, 30, 100, .125)
    engine(37.5, 38.5, 64, 100)
    for t, c, top in ((38.5, [46, 53, 58, 61, 65], 77), (39.0, [51, 55, 58, 63, 67], 79), (39.5, [52, 58, 61, 64, 67], 82)):
        n("trem", t, .5 if t < 39.5 else .78, c, 116)
        n("tbone", t, .4, c[0] - 12, 100)
        n("tuba", t, .42, c[0] - 24 if c[0] > 50 else c[0] - 12, 100)
        n("strings", t, .5 if t < 39.5 else .78, [top - 12, top], 112)
        n("solo", t, .5 if t < 39.5 else .78, top, 104)
        n("taiko", t, 1.0, 38, 120)
        n("taiko", t + .25, .6, 41, 70)
        n("timp", t, .5, c[0] - 12 if c[0] > 50 else c[0], 96)
    cresc("taiko", 39.75, 40.28, 38, 60, 124, .08)
    cresc("violin", 39.5, 40.28, 88, 60, 124, .07)
    # ---- 40.75 the sky answers for him
    n("taiko", 40.75, 1.6, 36, 124)
    n("tuba", 40.75, 1.5, [34, 46], 96)
    n("choir", 40.75, 2.2, [58, 62, 65, 70], 112)
    for nm, tr, v in (("strings", 0, 118), ("violin", 0, 92), ("strings", -12, 104), ("solo", 0, 96), ("horn", -12, 70)):
        tune(nm, 40.75, .75, [(1, 86), (1, 82), (1, 81)], v, tr)
    n("trem", 40.75, .75, [58, 62, 65, 70], 104)
    n("trem", 41.5, .75, [55, 58, 62, 67], 90)
    # ---- what is left of it
    mv(27.3, 43.3)
    tune("piano", 27.35, .75, MIN[:6], 74)
    thread(28.75, 30.5, 22, 26, .375)
    n("solocello", 28.75, 1.6, 55, 46)
    n("solocello", 30.3, .4, 57, 40)
    # ---- 30.72 he looks at the picture. nobody plays. 31.5 he gets up
    mv(31.5, 47.75)
    tune("solocello", 31.5, .5, [(1.5, 53), (1, 55)], 62)
    n("strings", 32.25, .5, [60, 64], 42)
    # ---- 32.75-41 one thing after the other. it grows, it does not win
    engine(32.75, 38.0, 58, 92)
    thread(32.75, 36.2, 44, 54, low=True)
    drum((33.5, 33.75, 34.62, 35.25, 35.75), 58, 41)
    tune("strings", 33.75, .5, [(.5, 65), (.5, 65), (1.5, 62)], 70)
    tune("cello", 35, .5, [(1.5, 58), (1, 57)], 66)
    tune("piano", 36.25, .5, [(.5, 77), (.5, 81), (.5, 84)], 86)                            # her ribbon
    tune("solocello", 36.25, .5, [(.5, 65), (.5, 69), (.5, 72), (1, 64)], 78)
    n("strings", 37.5, .5, [57, 62, 65], 62)
    drum((37.95,), 84)
    n("trem", 37.95, .35, [58, 62, 65], 84)
    n("bowed", 38.0, 1.6, [46, 53], 50)
    n("trem", 38.25, 1.0, [55, 58, 62], 44)                                                 # he is afraid
    n("solo", 38.6, .9, 79, 46)
    tune("strings", 39.6, .55, [(.5, 64), (1, 65), (1, 67)], 84)                            # the wolf is not. or he is, and goes
    tune("cello", 39.6, .55, [(.5, 57), (1, 58), (1, 60)], 80)
    engine(39.5, 41, 78, 104)
    cresc("taiko", 40.3, 41, 40, 40, 100, .125)
    # ---- 41 the noise of the portal is gone. a glow, then the sky opens
    n("choir", 42.0, 1.6, [53, 60], 40)
    n("bowed", 42.0, 1.6, [53, 60], 44)
    for i, q in enumerate((65, 69, 72, 77, 81, 84)):
        n("harp", 43.02 + .08 * i, 1.6, q, 50 + 5 * i)
    # ---- 43.5-49.7 the tune again, twice as slow, as big as the place. wonder, not joy
    wide = [(.5, 77), (.5, 81), (2, 84), (1, 86), (1, 84), (1, 82)]                         # F F Bb Bb Bb Bb
    tune("strings", 43.5, .5, wide, 88)
    tune("violin", 43.5, .5, wide, 58)
    tune("horn", 43.5, .5, wide, 56, -12)
    tune("strings", 46.5, .5, [(2, 81), (.5, 82), (.5, 82), (1, 79)], 84)
    tune("horn", 46.5, .5, [(2, 69), (1, 70), (1, 67)], 54)
    for t, d, c in ((43.5, 1.55, [53, 60, 65, 69]), (45.0, 1.55, [53, 58, 62, 70]), (46.5, 1.05, [53, 57, 62, 69]), (47.5, .55, [53, 58, 62, 70]), (48.0, .55, [52, 60, 64, 67])):
        n("choir", t, d, c, 84)
    for k in range(20):                                                                     # harp, rising and falling like the falls
        t = 43.5 + .25 * k
        up = CH4[at(t)][1]
        n("harp", t, 1.1, up[(0, 1, 2, 3, 3, 2, 1, 0)[k % 8]] + (0, 0, 0, 0, 12, 12, 12, 12)[k % 8], 48 + (k % 4 == 0) * 8)
    n("timp", 43.5, 1.4, 41, 50)
    n("timp", 45.0, 1.4, 46, 54)
    n("celesta", 44.0, .8, [89], 46)
    n("celesta", 45.75, .8, [94], 44)
    tune("celesta", 48.5, .25, [(1, 77), (1, 81), (1, 84)], 62)                             # a spark lands on a nose
    tune("piano", 48.5, .25, [(1, 65), (1, 69), (1, 72)], 54)
    n("solo", 49.25, .45, 85, 34)                                                           # and one note that does not belong
    # ---- 49.75-52.75 it was never empty
    n("bass", 49.75, 3.0, [26, 27], 82, True)
    n("tuba", 49.75, .65, [26], 70)
    cresc("trem", 49.75, 50.36, 50, 40, 100, .1)
    cresc("trem", 49.75, 50.36, 51, 40, 100, .1)
    n("trem", 50.37, 1.1, [50, 51, 57, 63, 69], 108)
    n("tbone", 50.37, 1.0, [38, 39, 45], 88)
    n("choir", 50.37, 1.1, [50, 51, 56], 98)
    n("violin", 50.37, 1.1, [86, 87], 74)
    drum((50.37, 50.75, 51.0, 51.25), 92, 38)
    n("bowed", 51.5, 1.3, [38, 39], 52)
    for k in range(10):                                                                     # his hand shakes, so do they
        n("viola", 51.5 + .125 * k, .1, 57 if k % 2 else 56, 58 - 3 * k)
        n("cello", 51.5 + .125 * k, .1, 45 if k % 2 else 44, 56 - 3 * k)
    # ---- 52.75 the wolf looks for something. 53.75 the tune, small and close: she was here
    n("solo", 52.8, .9, 74, 30)
    mv()
    tune("piano", 70.0, .5, [(1, 77), (1.5, 81), (1, 79)], 72)
    tune("solocello", 70.0, .5, [(1, 65), (1.5, 69), (1, 67)], 60)
    tune("piano", 71.75, .5, [(1.5, 84), (1, 86), (.9, 84)], 92)                             # under the ash, her face
    tune("strings", 71.75, .5, [(1.5, 84), (1, 86), (.9, 84)], 84)
    tune("solocello", 71.75, .5, [(1.5, 72), (1, 74), (.9, 72)], 80)
    tune("cello", 71.75, .5, [(1.5, 57), (1, 58), (.9, 60)], 70)
    for i, q in enumerate((65, 69, 72, 77, 81)):
        n("harp", 71.62 + .05 * i, 1.4, q, 46 + 4 * i)
    n("celesta", 72.5, .8, [94], 40)
    thread(71.75, 73.4, 40, 34)
    mv(56, 73.5)
    # ---- 56 the camera leaves them. the ground is not ground
    n("bass", 56.0, 6.75, 26, 74, True)
    n("bowed", 56.4, 6.3, [38, 45], 62)
    tune("solo", 56.5, .5, [(1, 81), (1, 79)], 40)                                           # what is left of the tune
    n("tuba", 57.5, 2.5, [26, 38], 92)
    n("tbone", 58.25, 1.75, [38, 45], 90)
    n("choir", 57.5, 2.5, [50, 57], 92)
    for q, v in ((50, 92), (57, 96), (62, 98)):
        cresc("trem", 57.0, 60, q, 24, v, .12)
    n("choir", 59.0, 1.0, [51, 58, 63], 112)                                               # somebody has lit a lamp
    n("trem", 59.0, 1.0, [63, 69, 75], 112)
    n("violin", 59.0, 1.0, [86, 87], 92)
    n("tuba", 59.0, 1.0, [27], 100)
    drum((57.0, 57.5, 58.25, 58.62), 86, 38)
    cresc("taiko", 59.0, 60, 38, 46, 120, .1)
    # ---- 77.5 the words. low and wide, and a music box that asks
    mv()
    n("taiko", 77.5, 1.5, 36, 118)
    n("timp", 77.5, 1.5, 38, 96)
    n("tuba", 77.5, 2.75, [26, 38], 92)
    n("choir", 77.5, 2.75, [50, 57, 62], 92)
    tune("box", 78.1, .5, [(.5, 77), (.5, 81), (3, 82)], 104)
    tune("celesta", 78.1, .5, [(.5, 77), (.5, 81), (3, 82)], 78)
    for q, v in ((50, 92), (57, 100), (62, 108)):
        cresc("trem", 78.6, 80.25, q, 20, v + 14, .12)
    cresc("violin", 79.0, 80.25, 86, 16, 112, .1)
    cresc("taiko", 79.4, 80.25, 38, 30, 124, .1)
    for nm in list(CH):
        swell(nm, DYN)


def main():
    compose()
    write_notes()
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
        jobs.append(subprocess.Popen(["fluidsynth", "-ni", "-q", "-g", "0.45", "-r", "48000", "-o", "synth.reverb.active=1", "-o", "synth.reverb.room-size=0.75", "-o", "synth.reverb.width=60", "-o", "synth.reverb.level=0.7",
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
