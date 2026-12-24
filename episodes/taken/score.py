"""The score of Taken: ONE tune, ONE tempo (120 bpm), one line of harmony that never stops. Four parts that flow into each other: happy
(F major, 2-22 s), danger (the same tune bent into D minor, 22-34 s), grief (piano, 35-41 s), drive (41-67 s). The user found the first score
"cok kesik kesik ve uyumsuz": it changed instruments every 3 s. So: strings hold the chords from start to end, one volume curve moves
all instruments together, and there is a single real silence, when she is gone.
MuseScore General samples through fluidsynth.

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
HARM = [(0, "Dm"), (1.0, "Edim"), (1.5, "C7"), (2, "F"), (3, "Bb"), (4, "Gm"), (5, "C7"), (6, "F"), (7, "Bb"), (8, "C7"), (9, "F"), (10, "F"), (11, "Bb"), (12, "Gm"), (13, "C"), (14, "Dm"), (15, "Bb"), (16, "C7"), (17, "F"),
        (18, "F"), (19, "Bb"), (20, "Bbm"), (21, "Fm"), (22, "Dm"), (23.5, "EbD"), (24.5, "Dm"), (25, "EbD"), (25.5, "A7"), (26.5, "Dm"), (29, "Gm"), (30, "Bb"), (31, "Asus"), (31.5, "A"), (32, "Bb"), (32.75, "Edim"), (33, "Dm"), (34.2, None),
        (35, "Dm"), (36.5, "Gm"), (38, "Asus"), (39.5, "A"), (40.5, "Dm"), (41.5, "A7"), (42, "Dm"), (43, "Gm"), (44, "Bb"), (45, "A"), (46, "Dm"), (47, "Gm"), (48, "Bb"), (49, "C"), (50, "Dm"), (51, "Gm"), (52, "Bb"), (53.5, "Asus"), (54, "A"),
        (55.5, "Dm"), (57.5, "Dm"), (58.5, "Bb"), (59.5, "BbF"), (61, "Dm"), (62, "Gm"), (62.6, "Dm"), (63.5, "Gm"), (64, "Bb"), (64.5, "A"), (65, "F"), (66, "Bb"), (66.96, None)]
DYN = [(0, 104), (1.0, 108), (1.9, 104), (4, 108), (13.5, 110), (20, 108), (24, 108), (26.5, 110), (32, 108), (33, 112), (33.5, 96), (34.5, 0), (34.95, 0), (35, 116), (40, 114), (42, 108), (46, 110), (54, 108), (55.9, 108), (62.6, 106), (65, 112), (66.9, 118), (67.1, 108), (71, 108)]


def at(t):
    return [c for x, c in HARM if x <= t + 1e-6][-1]


def compose():
    b = B
    # ---- the floor of the whole piece: strings and basses, from the first second to the last
    for (t0, c), (t1, _) in zip(HARM, HARM[1:]):
        if not c:
            continue
        bass, up = CH4[c]
        d, sad = t1 - t0, 35 <= t0 < 40
        v = 50 if t0 < 22 else 56 if t0 < 35 else 46 if sad else 56
        n("slow", t0 - .06 if t0 else 0, d + .22, up, v, True)
        n("cello", t0, d + .06, bass + (12 if bass < 43 else 0), v + 6, True)
        if not 2 <= t0 < 7 and not sad:
            n("bass", t0, d + .04, bass, v, True)
    # ---- 0 hands that slip (danger, already in the key of what comes)
    n("trem", 0, 1.1, [57, 62, 65, 74], 92)
    n("trem", 1.02, .6, [58, 61, 67, 76], 92)
    n("horn", 0, 1.0, [62, 65], 88)
    tune("violin", 0, .5, [(1, 81), (1, 82)], 80)
    for i, p in enumerate((60, 64, 67, 70, 72, 76, 79, 82, 84)):                             # up into the light
        n("harp", 1.42 + .065 * i, 1.0, p, 58 + 2 * i)

    def arp(t0, t1, name, v, step=.25, up=0, shape=(0, 1, 2, 3, 2, 1)):
        k, t = 0, t0
        while t < t1 - .02:
            c = at(t)
            if c:
                n(name, t, step * 1.6 if name != "pizz" else .14, CH4[c][1][shape[k % len(shape)]] + up, v * (1.12 if k % 4 == 0 else .9))
            t += step
            k += 1

    def motor(t0, t1, v0, v1, six=True):
        """the engine: one figure in cellos and violas, it only grows, it never stops"""
        k, t = 0, t0
        while t < t1 - .02:
            c, u = at(t), (t - t0) / (t1 - t0)
            v = (v0 + (v1 - v0) * u) * .78
            bass, up = CH4[c]
            root = bass if bass >= 41 else bass + 12
            n("viola", t, .2, (root, root + 12, up[1], root + 12, up[0], root + 12, up[1], up[2])[k % 8], v * (1.1 if k % 4 == 0 else .88))
            if six:
                n("viola", t + .125, .1, root + 12, v * .6)
            if k % 2 == 0:
                n("bass", t, .3, bass, v * .95)
                n("pizz", t, .15, bass + 12, v * .8)
            t += .25
            k += 1

    roll = (0, 1, 2, 3, 2, 1, 2, 1)
    k, t = 0, 0.0
    while t < 66.9:                                                                        # THE THREAD
        c, step = at(t), .375 if 35 <= t < 39.4 else .25
        if c:
            bass, up = CH4[c]
            v = 44 if t < 20 else 50 if t < 26.5 else 60 if t < 34 else 40 if t < 40 else 62 if t < 46 else 52 if t < 49.5 else 64 if t < 55.5 else 50 if t < 61 else 66
            n("piano", t, step * 2.2, up[roll[k % 8]] - (12 if 22 <= t and roll[k % 8] > 1 else 0), v * (1.15 if k % 4 == 0 else .9))
            if k % 8 == 0 or (c != at(t - step) and k % 2 == 0):
                n("piano", t, 1.6, [bass, bass + 12] if t >= 22 else bass, v * .95)
        t = round(t + step, 4) if not (t < 35 < t + step) else 35.0
        k += 1

    # ---- 2-10 the tune: a gift, a morning. piano, then a flute joins
    tune("piano", 2, .5, US, 84)
    tune("piano", 6, .5, HOME, 84)
    tune("flute", 6, .5, HOME, 58)
    # ---- 10-18 the same tune, warmer: they live here. (his door falls while it plays, the music just smiles)
    arp(7.5, 18, "pizz", 44, up=0, shape=(0, 2, 1, 2, 3, 2, 1, 2))
    tune("piano", 10, .5, US, 88)
    tune("violin", 10, .5, US, 50)
    tune("flute", 10, .5, US, 64)
    n("bassoon", b["door"] + 2.2, .3, 41, 74)
    tune("piano", 14, .5, HOME, 90)
    tune("strings", 14, .5, HOME, 84)
    tune("flute", 14, .5, HOME, 60)
    tune("cello", 14, .5, [(1, 62), (1, 60), (1, 58), (1, 62), (1, 60), (1, 58), (2, 57)], 74)
    # ---- 18-22 once more on a music box, and the chords under it turn cold
    tune("box", 18, .5, US, 92)
    tune("piano", 18, .5, US, 66)
    n("trem", 20.0, 2.1, [58, 61, 65], 50)
    # ---- 22-26.5 it is here
    n("trem", 21.4, 2.2, [50, 57], 54)
    n("trem", 23.5, 2.1, [51, 58, 63], 66)
    n("trem", 25.5, 1.05, [57, 61, 64, 70], 84)
    for i in range(-4, 9):                                                                      # a pulse, slow, then closer
        n("cello", 22 + .5 * i, .3, 38, 52 + 5 * i)
        n("bass", 22 + .5 * i, .3, 38, 48 + 5 * i)
    tune("piano", b["wave"], .5, US[:5], 60)
    tune("box", b["wave"], .5, US[:5], 90)                                                  # she waves
    n("horn", 25.5, 1.05, [57, 61], 74)
    # ---- 26.5-33 the tune in D minor, running
    motor(26.5, 33, 78, 98)
    n("strings", 26.5, 1.55, [62, 69, 74], 84)
    n("horn", 26.5, 1.5, [57, 62], 66)
    tune("piano", 28, .5, MIN, 104)
    tune("piano", 28, .5, MIN, 92, 12)
    tune("horn", 28, .5, MIN, 104)
    tune("strings", 28, .5, MIN, 108)
    tune("violin", 28, .5, MIN, 92)
    tune("strings", 28, .5, MIN, 66, -12)
    tune("piano", 32, .5, [(.5, 77), (.5, 81), (.5, 84)], 96)
    tune("strings", 32, .5, [(.5, 77), (.5, 81), (.5, 84)], 88)                             # the happy tune, for one breath
    tune("violin", 32, .5, [(.5, 77), (.5, 81), (.5, 84)], 84)
    n("strings", 32.75, .3, [67, 73, 76], 88)
    n("strings", 33, .9, [50, 57, 62, 69], 96)
    n("horn", 33, .9, [57, 62], 70)
    # ---- 33.9-35 nothing. then 35-41 alone
    tune("piano", 35, .75, MIN, 92)
    tune("cello", 36.5, .75, [(2, 70), (2, 69), (1, 67), (1, 64)], 78)
    # ---- 40-42 he gets up
    k = 0
    for i in range(8):
        n("viola", 40 + .25 * i, .2, (50, 50, 57, 50, 53, 50, 57, 57)[i], 50 + 5 * i)
    n("trem", 40.5, 1.55, [57, 62, 65], 66)
    tune("horn", 41, .5, [(1, 57), (1, 61)], 76)
    # ---- 42-55.5 iron. the same engine all the way to the jump
    motor(41, 46, 66, 98)
    tune("piano", 42, .5, MIN, 104)
    tune("piano", 42, .5, MIN, 92, 12)
    tune("horn", 42, .5, MIN, 106)
    tune("strings", 42, .5, MIN, 104)
    tune("violin", 42, .5, MIN, 86)
    tune("tbone", 42, .5, [(2, 50), (2, 55), (2, 58), (2, 57)], 52)
    motor(46, 49.5, 76, 84, six=False)                                                      # the bucket: the engine tiptoes
    tune("cello", 46, .5, [(.5, 50), (.5, 53), (1, 57), (1, 55), (1, 53)], 90)
    tune("piano", 46, .5, MIN[:5] + [(.5, 76), (.5, 74)], 84)
    tune("piano", 48.5, .5, [(.5, 77), (.5, 81), (1, 84)], 92)
    tune("strings", 48.5, .5, [(.5, 77), (.5, 81), (1, 84)], 88)                             # her ribbon
    tune("box", 48.5, .5, [(.5, 77), (.5, 81), (1, 84)], 88)
    motor(49.5, 55.5, 90, 108)
    n("horn", 49.5, .5, 69, 90)
    for nm, v, o in (("horn", 110, 0), ("strings", 108, 0), ("violin", 84, 12), ("piano", 104, 0), ("piano", 90, 12)):
        tune(nm, 50, .5, MIN[:5], v, o)
    n("choir", 51.84, 1.5, [58, 62, 67], 84)                                                # the frame
    n("tbone", 52, 1.2, [46, 53], 48)
    tune("piano", 52.5, .5, [(.5, 77), (.5, 81), (.9, 84)], 96)                              # one window, one look back
    tune("strings", 52.5, .5, [(.5, 77), (.5, 81), (.7, 84)], 66)
    n("choir", 53.5, .55, [57, 62, 64], 84)
    tune("strings", 54, .5, [(1, 76), (1, 81), (1, 85)], 94)
    tune("horn", 54, .5, [(1, 64), (1, 69), (1, 73)], 82)
    n("choir", 54, 1.55, [57, 61, 64, 69], 92)
    # ---- 55.5-61 below
    n("tuba", 55.5, 2.0, 38, 44)
    n("choir", 55.5, 2.1, [50, 57, 62], 70)
    n("horn", 57.0, .5, 57, 70)
    for nm, v, o in (("horn", 100, 0), ("cello", 84, -12), ("strings", 92, 0), ("piano", 96, 0)):
        tune(nm, 57.5, .5, [(1, 62), (1, 65), (2, 69 + (1 if nm == "x" else 0))], v, o)
    n("choir", 57.5, 1.05, [62, 65, 69], 88)
    n("choir", 58.5, 1.1, [62, 65, 70], 92)
    tune("box", 59.75, .5, [(.5, 77), (.5, 81), (1.6, 84)], 92)
    tune("piano", 59.75, .5, [(.5, 77), (.5, 81), (1.6, 84)], 74)
    n("trem", 60.4, .7, [57, 62], 54)
    # ---- 61-67 the floor has fingers. the engine again, and at last the happy tune at full height, cut before its last note
    motor(61, 67, 74, 112)
    n("trem", 61, 1.65, [57, 62, 65], 60)
    n("tbone", 62.6, .95, [50, 57], 58)
    n("horn", 62.6, .95, [62, 65], 74)
    n("choir", 62.6, .95, [62, 65, 69], 78)
    tune("horn", 63.5, .5, [(1, 62), (1, 65), (1, 69)], 98)
    tune("strings", 63.5, .5, [(1, 74), (1, 77), (1, 76)], 106)
    for nm, v, o in (("strings", 120, 0), ("violin", 108, 0), ("horn", 104, -12), ("flute", 80, 0), ("piano", 112, 0), ("piano", 98, 12)):
        tune(nm, 65, .5, US[:4], v, o)
    n("choir", 65, 1.05, [65, 69, 72], 96)
    n("choir", 66, 1.0, [65, 70, 74], 100)
    # ---- somebody still has a button to press
    t = b["black"]
    for i in range(6):
        n("pizz", t + .34 + .15 * i, .1, (53, 57, 53, 57, 53, 60)[i], 72)
    p = b["boop"]
    n("flute", t + 1.36, .28, 79, 64)
    n("pizz", p, .15, [53, 60, 65], 92)
    for dt, q in ((.16, 77), (.32, 81), (.48, 84)):
        n("box", p + dt, .9, q, 96)
        n("glock", p + dt, .5, q, 30)
    n("pizz", p + .8, .15, [53, 65], 76)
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
