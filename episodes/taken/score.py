"""The score of Taken, part 1 (v3): ONE tune (US / HOME, the family), ONE tempo (120 bpm). Dread (0-1.7), the tune on a piano (2-11), it loses its
warmth (11-15), it runs in minor (19-25), silence, the tune alone and slow (27-32), the hammer is the drum (33-37), below (41-47), a drone
with one bar of hope (47-51), and then nothing that anybody knows. Real silences: the grip lost, the lantern out, before the red eyes.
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
HARM = [(0, "Dm"), (1.0, "Edim"), (1.5, "A7"), (1.72, None), (2, "F"), (3, "Bb"), (4, "Gm"), (5, "C7"), (6, "F"), (7, "Bb"), (8, "C7"), (9, "F"), (9.5, "Bb"), (10, "F"),
        (11, "Bb"), (12, "Gm"), (12.5, "Bbm"), (13.25, "Dm"), (14.25, "Fm"), (15.0, None), (16.1, "Dm"), (17.25, "Bb"), (18.0, "EbD"), (19, "Dm"), (21, "Gm"), (21.5, "Bb"), (22, "A7"), (22.5, "Dm"),
        (23, "Bb"), (24, "F"), (24.5, "Edim"), (24.95, None), (27.3, "Dm"), (28.75, "Gm"), (30, "Asus"), (30.75, "A"), (31.5, "Bb"), (32.25, "A7"), (32.75, "Dm"), (34.75, "Gm"), (35, "Bb"), (35.5, "C"), (36.25, "F"), (36.75, "C"),
        (37, "Dm"), (37.7, "Bb"), (38.25, "Gm"), (39.25, "Asus"), (39.6, "A"), (40.3, "Bb"), (41, "Dm"), (43.25, "Gm"), (43.75, "Bb"), (44.25, "F"), (45.25, "Bb"), (46.25, "EbD"), (47, "Dm"), (48.75, "F"), (49.75, "Bb"), (50.1, "F"), (50.5, "Bbm"),
        (51.25, "Edim"), (52, "Dm"), (53, "EbD"), (54.0, None), (57, None)]
DYN = [(0, 112), (1.6, 116), (2, 100), (9, 108), (12.5, 100), (14.8, 74), (15.2, 78), (16.1, 80), (19, 112), (24.9, 122), (27.2, 100), (31, 104), (32.75, 104), (37.7, 116), (38.4, 96), (39.5, 108), (41, 112), (46, 110), (47, 118), (49, 104), (52, 100), (53.4, 114), (54.6, 90), (57, 100), (60, 100)]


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
    # ---- the floor: strings and basses, one chord gliding into the next
    for (t0, c), (t1, _) in zip(HARM, HARM[1:]):
        if not c:
            continue
        bass, up = CH4[c]
        d = t1 - t0
        happy, dark, sad, low = 2 <= t0 < 11, 12.5 <= t0 < 19, 27 <= t0 < 32, 52 <= t0
        v = 48 if happy else 44 if dark else 40 if sad else 58
        cut = d + (.0 if (_ is None) else .2)
        if not (sad and t0 < 28):
            n("slow", t0 - .05 if t0 else 0, cut, [q - 12 for q in up] if low else up, v, True)
        n("cello", t0, d if _ is None else d + .06, bass + (12 if bass < 43 else 0), v + 4 if not sad else 34, True)
        if not happy and not sad:
            n("bass", t0, d if _ is None else d + .04, bass, v, True)

    def motor(t0, t1, v0, v1, six=True):
        """the engine: one figure in cellos and violas, it only grows, it never stops"""
        k, t = 0, t0
        while t < t1 - .02:
            c, u = at(t), (t - t0) / (t1 - t0)
            if c:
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
    # ---- 0-1.7 a grip that fails. everything stops with it
    n("trem", 0, 1.0, [57, 62, 65, 74], 98)
    n("trem", 1.0, .7, [58, 61, 67, 76], 106)
    n("horn", 0, .95, [50, 57, 62], 92)
    n("tbone", 0, .9, [38, 50], 74)
    cresc("violin", .5, 1.7, 86, 50, 104)
    n("violin", 0, 1.7, [81, 82], 70)
    thread(0, 1.7, 70, 84, low=True)
    # ---- 2-11 THE TUNE. it belongs to the three of them: piano, then strings under it
    thread(2, 11, 40, 46)
    tune("piano", 2, .5, US, 88)
    tune("strings", 6, .5, HOME, 66)
    tune("piano", 6, .5, HOME, 88)
    tune("flute", 6, .5, HOME, 50)
    tune("cello", 6, .5, [(1, 57), (1, 60), (1, 58), (1, 62), (1, 60), (1, 58), (2, 57)], 66)
    for t0, t1 in ((3.0, 6.0),):                                                            # the blocks, on the beat
        k, t = 0, t0
        while t < t1 - .02:
            n("pizz", t, .14, CH4[at(t)][1][(0, 2, 1, 2)[k % 4]], 46)
            t += .25
            k += 1
    # ---- 11-15 once more, on a music box. note by note the warmth leaves
    thread(11, 12.4, 42, 34)
    tune("box", 11, .5, US[:4] + [(1, 80), (.5, 79)], 92)
    tune("piano", 11, .5, US[:3], 66)
    n("violin", 12.5, 2.5, 82, 40)                                                          # one thin note that does not belong
    n("bass", 13.25, 1.75, 38, 58)
    n("trem", 13.25, 1.7, [50, 53], 44)
    tune("box", 14.25, .75, [(.5, 77), (.5, 81)], 70)                                       # it does not get to finish
    # ---- 15-16.1 nothing. then it is there
    n("tuba", 16.1, 1.6, 38, 50)
    n("choir", 16.15, 1.1, [50, 51, 57], 78)
    n("trem", 16.1, 1.2, [50, 51], 66)
    n("horn", 17.25, .35, [65, 69], 58)
    tune("piano", 17.25, .5, [(.5, 77)], 76)                                                # he smiles for half a beat
    n("trem", 17.6, 1.42, [51, 58, 63, 70], 70)
    cresc("cello", 17.6, 19, 38, 46, 96, .25)
    cresc("timp", 18.2, 19, 38, 34, 92)
    # ---- 19-24.95 take her. the tune bent into minor, running
    motor(19, 24.5, 92, 112)
    n("strings", 19, .9, [62, 69, 74], 92)
    n("tbone", 19, .8, [38, 50], 76)
    n("timp", 19, .8, 38, 88)
    tune("horn", 20, .5, MIN[:7], 112)
    tune("strings", 20, .5, MIN[:7], 112)
    tune("violin", 20, .5, MIN[:7], 96, 12)
    tune("piano", 20, .5, MIN[:7], 104, 12)
    for i, q in enumerate((38, 38, 41, 38, 43, 38, 46, 46, 45, 45)):
        n("timp", 20 + .5 * i, .4, q, 70 + 2.4 * i)
    thread(19, 24, 60, 74, low=True)
    n("horn", 23, .95, [58, 62, 65], 84)
    n("strings", 23, 1.0, [70, 74, 77], 96)
    tune("piano", 24, .5, [(.5, 77), (.5, 81)], 100)                                        # the happy tune, for one breath
    tune("strings", 24, .5, [(.5, 77), (.5, 81)], 104)
    n("trem", 24.5, .43, [58, 61, 67, 76, 82], 110)
    cresc("violin", 24.45, 24.93, 88, 80, 118, .08)
    # ---- 24.95-27.3 silence, and then only rain. 27.3-32.7 the tune alone, slower, in the dark
    tune("piano", 27.35, .75, MIN[:7] + [(.5, 76)], 84)
    thread(28.75, 32.7, 30, 40, .375)
    tune("cello", 28.75, .75, [(1.65, 67), (1, 69), (1, 64), (1, 70), (.65, 69)], 70)
    tune("strings", 31.5, .5, [(1, 65), (.5, 67), (1, 69)], 62)                             # he gets up
    n("horn", 32.25, .55, [57, 61], 62)
    # ---- 32.75-37.7 iron. the hammer is the drum
    motor(32.75, 37.7, 70, 106)
    thread(32.75, 37.5, 52, 70, low=True)
    for t in (33.5, 33.75, 34.1, 34.62):
        n("timp", t, .4, 38 if t < 34 else 43, 84)
        n("tbone", t, .3, CH4[at(t)][0] + 12, 60)
    tune("horn", 33.75, .5, [(.5, 74), (.5, 77), (1, 81), (.5, 79)], 100, -12)
    tune("strings", 33.75, .5, [(.5, 74), (.5, 77), (1, 81), (.5, 79)], 98)
    tune("cello", 35, .5, [(1, 58), (1, 60), (.5, 62)], 84)
    tune("piano", 35, .5, [(1, 77), (1, 76), (.5, 74)], 80)
    tune("piano", 36.25, .5, [(.5, 77), (.5, 81), (.5, 84)], 98)                            # her ribbon
    tune("box", 36.25, .5, [(.5, 77), (.5, 81), (.5, 84)], 96)
    tune("strings", 36.25, .5, [(.5, 77), (.5, 81), (.5, 84)], 82)
    # ---- 37-41 the frame. a breath of doubt. the wolf
    n("strings", 37, .7, [62, 69, 74], 88)
    n("horn", 37, .7, [57, 62], 88)
    n("choir", 37.7, 1.7, [58, 62, 65], 98)
    n("tuba", 37.7, 1.6, 34, 48)
    n("timp", 37.7, .7, 46, 96)
    n("trem", 38.25, 1.3, [55, 58, 62], 52)
    n("violin", 38.5, 1.0, 86, 40)
    n("bass", 38.5, .3, 43, 70)
    n("bass", 39.0, .3, 43, 78)
    motor(39.6, 41, 84, 110)
    tune("strings", 39.6, .7, [(.5, 76), (.5, 81), (1, 82)], 108)
    tune("horn", 39.6, .7, [(.5, 64), (.5, 69), (1, 70)], 104)
    cresc("timp", 40.2, 41, 45, 40, 104)
    n("choir", 40.3, .72, [58, 62, 65, 70], 96)
    # ---- 41-47 below. the tune is a hunting tune now
    n("timp", 41, .9, 38, 98)
    n("tuba", 41, 1.3, 38, 54)
    n("tbone", 41, 1.2, [50, 57], 66)
    n("choir", 41, 1.4, [50, 57, 62], 90)
    motor(41, 44.2, 82, 108)
    thread(41, 46.2, 54, 50, low=True)
    tune("horn", 41, .5, [(1, 62), (1, 65), (.5, 69)], 104)
    tune("strings", 42.25, .5, [(.5, 74), (.5, 77), (1, 81), (1, 79), (.5, 77), (.5, 74)], 112)
    tune("violin", 42.25, .5, [(.5, 74), (.5, 77), (1, 81), (1, 79), (.5, 77), (.5, 74)], 92, 12)
    for i in range(8):
        n("timp", 42.25 + .25 * i, .2, (43, 38, 38, 43, 46, 41, 41, 46)[i], 62 + 5 * i)
    tune("piano", 45, .5, [(.5, 77), (.5, 81), (1.5, 84)], 98)                              # a piece of her dress
    tune("box", 45, .5, [(.5, 77), (.5, 81), (1.5, 84)], 88)
    tune("strings", 45, .5, [(.5, 65), (.5, 69), (1.5, 72)], 70)
    n("trem", 46.2, .85, [51, 58, 63, 70], 78)
    cresc("cello", 46.2, 47, 39, 44, 100, .125)
    # ---- 47-51 how big it is. fewer drums, a drone, and one bar of hope
    n("timp", 47.1, 1.4, 38, 112)
    n("tuba", 47, 1.9, [26, 38], 84)
    n("tbone", 47, 1.7, [38, 45, 50], 88)
    n("choir", 47, 1.8, [50, 57, 62, 65], 112)
    n("horn", 47, 1.6, [50, 57, 62], 98)
    n("strings", 47, 1.7, [50, 57, 62, 69], 100)
    n("bass", 47, 6.9, 26, 78, True)                                                        # stays until the end
    tune("piano", 48.75, .5, US[:4], 88)                                                    # she is alive
    tune("box", 48.75, .5, US[:4], 74)
    tune("violin", 48.75, .5, US[:4], 62)
    n("horn", 50.1, .4, [57, 60, 65], 78)
    n("trem", 50.5, .75, [58, 61, 65], 66)
    # ---- 51.25-54 the tune falls apart
    n("trem", 51.25, .8, [55, 58, 61], 58)
    tune("box", 51.25, .5, [(1, 77), (1.5, 76)], 60)
    n("cello", 52, 1.0, [38, 39], 60)
    n("trem", 53, 1.0, [50, 51, 57, 63], 84)
    n("choir", 53, .98, [50, 51, 57], 84)
    n("tuba", 53.2, .75, 27, 64)
    # ---- 54 nothing. a heart. 55.7 what it was afraid of
    for i, t in enumerate((54.15, 54.42, 54.78, 55.0)):
        n("bass", t, .12, 26, 60 + 3 * i)
    t = b["roar"] - .06
    n("tuba", t, .8, [26, 27], 112)
    n("tbone", t, .8, [38, 39, 45], 112)
    n("horn", t, .8, [50, 51, 56], 104)
    n("trem", t, .8, [38, 39, 50, 51, 57, 62, 63], 118)
    n("choir", t, .8, [50, 51, 56, 62], 114)
    n("timp", t, .8, 38, 120)
    cresc("timp", t + .1, b["black"], 38, 70, 120, .07)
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
