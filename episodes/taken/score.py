"""The score of Taken, part 1 (final revision): ONE family tune (US / HOME, bent into MIN), ONE tempo (120 bpm), a new light on it in every part.
0-1.7 danger | 2-14.5 the tune, piano and soft strings | 14.5-19 nothing, then a low drone | 19-25.05 dark: basses, cellos, low drums, clusters, a violin that
begs; cut off when the hands part | 27.3-32.7 the tune alone, slow; it stops when he looks at the picture | 32.75-41 it finds its feet, no triumph | 41-47 below |
47-54.5 drones and clusters, one breath of hope | 54.5-56.1 nothing | 56.1 the thing itself. No brass fanfare, no woodwinds, no pizzicato jokes.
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


def n(name, t, d, p, v=70, pad=False):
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
HARM = [(0, "Dm"), (1.0, "Edim"), (1.72, None), (2, "F"), (3, "Bb"), (4, "Gm"), (5, "C7"), (6, "F"), (7, "Bb"), (8, "C7"), (9, "F"), (9.5, "Bb"), (10, "F"),
        (11, "Bb"), (12, "Gm"), (12.5, "Bbm"), (13.25, "Dm"), (14.5, None), (19, "Dm"), (20, "EbD"), (21, "Dm"), (22, "EbD"), (22.8, "Dm"), (23.95, "Bbm"), (24.55, "Edim"), (25.05, None),
        (27.3, "Dm"), (28.75, "Gm"), (29.5, "Bb"), (30.3, "A"), (30.72, None), (31.5, "Bb"), (32.25, "C"), (32.75, "Dm"), (34.0, "Bb"), (35.0, "Gm"), (35.75, "A"), (36.25, "F"), (37.0, "C"), (37.5, "Dm"),
        (38.0, "Bb"), (38.25, "Gm"), (39.25, "A"), (39.9, "Bb"), (40.45, "C"), (41, "Dm"), (42.25, "EbD"), (42.9, "Dm"), (43.9, "Bb"), (44.5, "Gm"), (45.25, "F"), (46.0, "Bb"), (46.3, "EbD"), (47, "Dm"), (48.9, "F"),
        (50.7, None), (57.5, None)]
DYN = [(0, 112), (1.6, 118), (2, 98), (9, 104), (12.5, 92), (14.4, 66), (15, 80), (18.9, 108), (19, 112), (22.0, 118), (25.0, 124), (27.2, 96), (30.7, 88), (32.75, 98), (37.9, 112), (38.4, 92), (39.5, 104), (41, 112), (45, 104), (46.3, 100), (47, 118), (48.7, 96), (50.5, 90), (52.5, 104), (54.4, 122), (55, 100), (57.5, 127), (61, 127)]


def at(t):
    return [c for x, c in HARM if x <= t + 1e-6][-1]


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
        d, happy, sad = t1 - t0, 2 <= t0 < 14, 27 <= t0 < 32.7
        dark = 19 <= t0 < 26 or 41 <= t0
        v = 46 if happy else 34 if sad else 52
        cut = d + (.0 if nx is None else .2)
        if not (sad and t0 < 28):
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
    # ---- 2-14.5 THE TUNE. it belongs to the three of them: piano, and strings that only breathe
    thread(2, 11, 38, 44)
    tune("piano", 2, .5, US, 88)
    tune("piano", 6, .5, HOME, 88)
    tune("strings", 6, .5, HOME, 60)
    tune("cello", 6, .5, [(1, 57), (1, 60), (1, 58), (1, 62), (1, 60), (1, 58), (2, 57)], 62)
    n("harp", 9, 1.2, [65, 69, 72], 44)
    thread(11, 12.4, 40, 32)
    tune("box", 11, .5, US[:4] + [(1, 80), (.5, 79)], 86)
    tune("piano", 11, .5, US[:3], 64)
    n("violin", 12.5, 1.95, 82, 34)                                                         # one thin note that does not belong
    n("bass", 13.25, 1.2, 38, 44)
    tune("box", 13.75, .75, [(.5, 77), (.5, 81)], 66)                                       # it does not get to finish
    # ---- 14.5-19 nothing. then something under the floor
    n("bass", 15.95, 3.05, [26, 27], 50, True)
    n("tuba", 16.1, 1.5, 26, 40)
    n("bowed", 16.4, 2.6, [38, 39], 44)
    n("trem", 17.55, 1.45, [50, 51, 57], 48)
    cresc("cello", 17.6, 19, 38, 40, 98, .25)
    cresc("violin", 18.1, 19, 87, 20, 84, .1)
    # ---- 19-25.05 no tune, no hope: the half step, the drums, and one violin that begs
    engine(19, 25.05, 92, 118, True)
    drum((19, 19.36, 20, 20.36, 20.66, 21, 21.375, 21.75, 22.05, 22.5, 23, 23.5, 23.95, 24.25, 24.55, 24.7, 24.85, 24.95), 96)
    n("tuba", 19, 1.1, [26, 38], 82)
    n("trem", 19, 1.0, [50, 57, 62, 65], 100)
    n("trem", 20, 1.0, [51, 58, 63, 67], 100)
    n("trem", 21, 1.0, [50, 57, 62, 69], 104)
    n("trem", 22, .8, [51, 58, 63, 70], 106)
    n("trem", 22.8, 1.15, [50, 57, 62, 65], 104)
    n("trem", 23.95, .6, [58, 61, 65], 104)
    n("trem", 24.55, .5, [52, 58, 61, 67, 70], 118)
    n("choir", 20, 2.0, [51, 58], 74)
    n("tbone", 21, 1.0, [38, 45], 70)
    n("tbone", 22, .8, [39, 46], 74)
    for t, d, q in ((19.5, .5, 74), (20, 1.0, 75), (21, .5, 77), (21.5, .5, 81), (22.05, .75, 82), (22.8, .65, 81), (23.45, .5, 77), (23.95, .6, 73), (24.55, .5, 76)):
        n("solo", t, d * 1.05, q, 92)
        n("strings", t, d * 1.05, q - 12, 76)
    cresc("violin", 24.55, 25.05, 88, 60, 120, .07)
    # ---- 25.05-27.3 only the night, then only rain. 27.3-30.7 the tune alone, slower, in the dark
    tune("piano", 27.35, .75, MIN[:6], 74)
    thread(28.75, 30.5, 22, 26, .375)
    n("solocello", 28.75, 1.6, 55, 46)
    n("solocello", 30.3, .4, 57, 40)
    # ---- 30.72 he looks at the picture. nobody plays. 31.5 he gets up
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
    # ---- 41-47 below
    drum((41, 41.75, 42.25, 42.5, 42.75, 42.9, 43.15, 43.4, 43.75, 43.92), 92)
    n("tuba", 41, 1.3, [26, 38], 66)
    n("tbone", 41, 1.2, [38, 45], 60)
    n("choir", 41, 1.3, [50, 57, 62], 84)
    engine(41, 44.2, 88, 114, True)
    tune("horn", 41, .5, [(1, 50), (1, 53), (.5, 57)], 84)
    tune("strings", 42.25, .5, [(1.3, 63), (1, 65), (1, 69), (.7, 70)], 98)
    n("trem", 42.25, 1.65, [51, 58], 88)
    n("choir", 42.25, 1.65, [51, 58], 78)
    n("bowed", 43.95, 1.3, [38, 45], 44)
    tune("piano", 45.25, .5, [(.5, 77), (.5, 81), (1, 84)], 84)                             # a piece of her dress. she was here
    tune("solocello", 45.25, .5, [(.5, 65), (.5, 69), (1, 72)], 72)
    n("trem", 46.3, .7, [51, 58, 63], 60)
    cresc("cello", 46.3, 47, 39, 40, 104, .125)
    # ---- 47-54.5 how big it is. drones. one breath of hope, and the half step comes back
    drum((47.1,), 100, 38)
    n("tuba", 47, 1.9, [26, 38], 84)
    n("tbone", 47, 1.7, [38, 39, 45], 80)
    n("choir", 47, 1.8, [50, 51, 57], 104)
    n("trem", 47, 1.8, [38, 50, 57], 92)
    n("bass", 47, 7.5, 26, 70, True)
    tune("piano", 48.95, .5, US[:4], 78)                                                    # she is alive
    tune("solo", 48.95, .5, US[:3], 44)
    n("strings", 49.7, .95, [57, 60, 65], 56)
    n("solo", 50.7, 1.4, [82, 81], 58)                                                      # no
    n("bowed", 50.7, 3.8, [38, 39, 44], 66)
    n("trem", 51.35, 3.15, [50, 51], 52)
    n("tuba", 51.95, .65, [26, 38], 88)                                                    # behind him
    n("tbone", 51.95, .65, [38, 39, 45], 80)
    cresc("choir", 51.95, 52.6, 50, 60, 108, .16)
    drum((51.97, 52.3), 88, 38)
    n("trem", 52.6, 1.9, [56, 57], 58)
    n("trem", 53.6, .9, [62, 63, 69], 84)
    n("choir", 53.6, .9, [50, 51, 56], 92)
    n("tuba", 53.6, .85, 27, 66)
    cresc("violin", 53.5, 54.5, 87, 24, 100, .09)
    # ---- 54.5 nothing. 56.1 what it was afraid of
    t = b["roar"] - .03
    n("tuba", t, 1.6, [26, 27], 112)
    n("tbone", t, 1.6, [38, 39, 45], 108)
    n("bass", t, 1.6, [26, 27], 112)
    for q, v in ((38, 100), (39, 100), (50, 104), (51, 104), (57, 106), (62, 108), (63, 108)):
        cresc("trem", t + .1, b["black"] + .2, q, 40, v + 14, .12)
    n("choir", t + .3, 1.4, [50, 51, 56, 62], 116)
    cresc("taiko", t + .2, b["black"], 38, 50, 124, .1)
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
