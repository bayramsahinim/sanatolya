"""The score of The Last Torch, written to the picture: one simple theme (the light) that is heard in pieces while they are apart, whole
when the torch flies, and in full when the fire comes back. Real instrument samples (FluidR3 GM) through fluidsynth, one stem.

needs: apt-get install fluidsynth fluid-soundfont-gm ; pip install mido
usage: python -m episodes.last_torch.score      -> build/last_torch/score.wav
"""
import json
import os
import subprocess

import mido
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, "..", "..", "build", "last_torch")
B = json.load(open(os.path.join(HERE, "beats.json")))
PROG = dict(piano=0, celesta=8, glock=9, box=10, violin=40, viola=41, cello=42, bass=43, trem=44, pizz=45, harp=46, timp=47, strings=48, slow=49, choir=52, horn=60, flute=73, clar=71, bassoon=70, oboe=68)
PAN = dict(violin=48, cello=78, bass=84, horn=44, flute=56, harp=36, celesta=80, box=70, clar=74, bassoon=80, pizz=60)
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


# the theme in D: (beats, pitch)
A = [(1, 69), (1, 74), (1.5, 78), (.5, 76), (1, 74), (1, 71), (2, 69)]
A2 = [(1, 69), (1, 74), (1, 78), (1.5, 81), (.5, 79), (1, 78), (1, 76), (3, 74)]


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


def compose():
    b = B
    dm = [38, 38, 45, 38, 41, 38, 45, 44]
    # one light against all
    swell("trem", [(0, 118), (.8, 84), (.97, 120), (2.0, 84), (2.7, 92), (3.25, 40), (3.6, 40), (3.85, 118), (4.4, 70)])
    n("trem", 0, 4.4, [50, 57, 62, 65], 92)
    n("horn", 0, .5, [38, 45, 50], 96)
    n("horn", .97, .5, [41, 48, 53], 96)
    ost(.02, 2.95, .1875, dm, 88, 92)
    for i, p in enumerate((77, 76, 74, 73)):
        n("violin", 2.95 + .17 * i, .5, p, 60)
    n("strings", 3.66, .8, [50, 57, 62, 69], 100)
    n("harp", 3.66, 1, 74, 70)
    # it is short
    n("slow", b["stub"], 1.7, [50, 57], 46)
    for i, p in enumerate((69, 65, 64)):
        n("piano", b["stub"] + .1 + .5 * i, 1.2, p, 50)
    # somebody small
    t = b["baby"]
    for i, p in enumerate((50, None, 53, None, 57, None)):
        if p:
            n("pizz", t + .06 + .105 * i, .1, p, 62)
    n("trem", t + .8, .55, [62, 68, 74], 80)
    n("pizz", t + .8, .2, [50, 56], 92)
    for i, (d, p) in enumerate(((0, 69), (.2, 74), (.4, 73), (.62, 74))):
        n("clar", t + 1.45 + d, .2, p, 66)
        n("celesta", t + 1.45 + d, .4, p + 12, 54)
    n("slow", t + 2.0, 1.0, [50, 57, 62, 66], 58)
    n("celesta", t + 2.3, .7, [78, 81], 48)
    # he looks up
    n("violin", b["hear"] + .3, 1.25, 81, 58)
    swell("violin", [(b["hear"] + .3, 30), (b["see"], 110), (b["see"] + .1, 100)])
    n("cello", b["hear"] + .34, .9, 47, 66)
    # she is over there
    swell("slow", [(b["see"], 60), (b["see"] + .9, 118), (b["run"], 90)])
    n("slow", b["see"], 1.9, [47, 54, 59, 62, 66], 82)
    tune("flute", b["see"] + .22, .42, A[:4], 82)
    # run
    t0, t1 = b["run"], b["skid"] + .42
    ost(t0, t1, .1667, [35, 47, 42, 47, 38, 50, 45, 50], 92, 112, ("cello", "pizz", "bass"))
    swell("strings", [(t0, 80), (t1, 126), (t1 + .5, 60)])
    for i, c in enumerate(([59, 62, 66], [62, 66, 69], [64, 67, 71])):
        n("strings", t0 + .67 * i, .66, c, 92)
    n("horn", t0 + .05, .66, 59, 84)
    n("horn", t0 + .72, .66, 62, 88)
    n("horn", t0 + 1.38, .8, 66, 94)
    n("strings", t1, .3, [49, 55, 58, 64], 104)
    n("violin", t1 + .1, 1.3, 85, 44)
    # how far
    swell("choir", [(b["wide"], 40), (b["wide"] + 1.1, 112), (b["her1"], 70)])
    n("choir", b["wide"], 2.0, [54, 59, 66], 82)
    n("slow", b["wide"], 2.0, [35, 47, 54, 61], 80)
    n("harp", b["wide"] + .05, 1.5, [47, 54, 61, 66], 62)
    # her
    tune("box", b["her1"] + .08, .3, A[:3], 84)
    n("slow", b["her1"], .95, [55, 62, 66], 52)
    n("trem", b["her1"] + .92, .75, [58, 61, 64, 67], 70)
    # him: the theme, alone, on a piano
    swell("piano", [(b["him"], 118), (b["him"] + .1, 118)])
    t = tune("piano", b["him"] + .1, .46, [(1, 69), (1, 74), (1.5, 78), (.5, 76)], 62)
    n("piano", b["him"] + .1, 1.7, [47, 54], 40)
    n("piano", t, 1.4, [43, 50, 59, 74], 56)
    n("slow", t, 1.2, [55, 59, 62], 46)
    # don't
    swell("trem", [(b["no"], 50), (b["throw"] + .75, 124), (b["throw"] + .82, 40)])
    n("trem", b["no"], 1.2, [57, 61, 64], 74)
    n("trem", b["throw"], .8, [57, 61, 67, 73], 90)
    ost(b["no"] + .2, b["throw"] + .75, .1875, [45, 45, 45, 45], 50, 104, ("cello",))
    for i in range(7):
        n("harp", b["throw"] + .55 + .035 * i, .5, (57, 62, 66, 69, 74, 78, 81)[i], 74)
    # the light flies: the theme for the first time in one piece
    f = b["throw"] + .8
    swell("strings", [(f, 90), (f + 1.4, 124), (b["catch"] + .2, 116), (b["across"], 60)])
    swell("choir", [(f, 60), (f + 1.6, 120), (b["across"], 40)])
    beat = (b["catch"] + .22 - f) / 5.5
    tune("strings", f, beat, [(1, 74), (1, 78), (1.5, 81), (.5, 79), (1.5, 78)], 98)
    tune("violin", f, beat, [(1, 86), (1, 90), (1.5, 93), (.5, 91), (1.5, 90)], 74)
    n("choir", f, 2 * beat, [50, 62, 66], 86)
    n("choir", f + 2 * beat, 3.5 * beat, [55, 62, 67], 88)
    n("cello", f, 2 * beat, 38, 90)
    n("cello", f + 2 * beat, 2 * beat, 43, 90)
    n("cello", f + 4 * beat, 1.5 * beat, 45, 94)
    for i in range(22):
        n("harp", f + .12 * i, .5, ((62, 66, 69, 74, 78, 81) if i < 8 else (62, 67, 71, 74, 79, 83))[i % 6], 58)
    c = b["catch"] + .22
    n("strings", c, 1.4, [50, 57, 66, 74, 78], 108)
    n("horn", c, 1.3, [50, 57, 62], 100)
    n("glock", c, 1.2, [86, 90], 70)
    # he is in the dark now
    a = b["across"]
    swell("slow", [(a, 70), (a + 1.2, 108), (b["hug0"], 66), (b["hug0"] + 1.6, 60), (b["black"] - .3, 0)])
    n("slow", a, 2.4, [35, 47, 54, 59], 78)
    tune("cello", a + .12, .5, [(1, 57), (1, 62), (1.5, 66), (.5, 64)], 88)
    h = b["hug0"]
    n("slow", h, 2.5, [43, 50, 58], 62)
    tune("box", h + .1, .42, [(1, 69), (1, 74), (1.2, 77)], 74)
    n("box", h + 1.75, 1, 76, 52)
    swell("trem", [(h + 1.0, 0), (h + 2.45, 100), (h + 2.55, 0), (h + 2.7, 100)])
    n("trem", h + 1.0, 1.5, [56, 57, 62, 63], 66)
    # (black: nothing at all)
    s = b["tear"]
    swell("cello", [(s - .05, 40), (s + .9, 118), (s + 1.2, 100), (b["fire"], 124)])
    n("cello", s, 1.1, 54, 84)
    n("violin", s + .1, 1.0, 69, 50)
    ost(s + 1.08, b["light"] + .72, .16, [45, 52, 57, 52], 58, 116, ("cello", "pizz"))
    swell("strings", [(s + 1.1, 50), (b["light"] + .74, 124), (b["fire"], 90), (b["fire"] + .15, 127), (b["peek"], 90), (b["peek"] + 1, 70)])
    n("strings", s + 1.15, b["light"] + .72 - s - 1.15, [57, 61, 64], 84)
    n("trem", b["light"] + .74, .75, [57, 64, 69, 73, 76], 86)
    swell("trem", [(b["light"] + .72, 40), (b["fire"], 125), (b["fire"] + .1, 30)])
    for i in range(10):
        n("harp", b["fire"] - .36 + .035 * i, .6, (57, 61, 64, 69, 73, 76, 81, 85, 88, 93)[i], 84)
    # the light comes back
    f = b["fire"] + .02
    q = .36
    tune("strings", f, q, [(1, 74), (1, 78), (1.25, 81), (.75, 79), (1, 78), (1.6, 76)], 116)
    tune("horn", f, q, [(1, 62), (1, 66), (1.25, 69), (.75, 67), (1, 66), (1.6, 64)], 110)
    tune("violin", f, q, [(1, 86), (1, 90), (1.25, 93), (.75, 91), (1, 90), (1.6, 88)], 86)
    swell("choir", [(f, 120), (f + 2.2, 100), (f + 3, 40)])
    for i, (p, r) in enumerate((([50, 57, 62, 66], 38), ([55, 59, 62, 67], 43), ([57, 61, 64, 69], 45))):
        n("choir", f + 2 * q * i, 2 * q, p, 100)
        n("bass", f + 2 * q * i, 2 * q, r, 104)
        n("cello", f + 2 * q * i, 2 * q, r + 12, 96)
    ost(f, b["peek"] - .1, q / 2, [62, 69, 66, 69], 70, 60, ("harp",))
    # is it over?
    p = b["peek"]
    n("slow", p, 2.1, [50, 57, 62, 66], 60)
    swell("slow", [(p, 90), (p + 2, 100), (b["bridge"] + 1.4, 110)])
    tune("flute", p + .62, .36, [(1, 74), (1, 78), (1.5, 81), (.8, 79)], 70)
    for i in range(6):
        n("harp", p + .1 + .32 * i, .7, (50, 57, 62, 66, 69, 74)[i], 50)
    # triumph ... and the bridge
    g = b["bridge"]
    swell("strings", [(g, 100), (g + 1.4, 124), (g + 1.5, 100)])
    n("strings", g, .72, [55, 62, 71, 79], 92)
    n("strings", g + .72, .78, [57, 64, 73, 81], 98)
    n("horn", g, .72, [55, 59], 84)
    n("horn", g + .72, .74, [57, 61], 90)
    n("pizz", g + 1.62, .15, [57, 61], 84)            # cut off: they have seen it
    n("pizz", g + 2.05, .15, [50, 54], 66)
    k = b["look"]
    n("bassoon", k + .4, .22, 50, 92)
    n("bassoon", k + .72, .34, 45, 88)
    n("pizz", k + .72, .2, 45, 64)
    # home
    u = b["hug"]
    ost(u, u + .7, .117, [57, 61, 64, 69], 60, 98, ("pizz", "cello"))
    x = u + .72
    swell("strings", [(u, 90), (x, 122), (x + 1.4, 96), (b["dawn"] + .5, 50)])
    n("strings", x, 1.7, [50, 57, 62, 66, 74], 100)
    tune("violin", x, .4, [(1, 81), (1, 83), (2, 78)], 76)
    n("horn", x, 1.5, [50, 57], 76)
    n("glock", x, 1, [86, 93], 60)
    for i in range(8):
        n("harp", x + .06 * i, .9, (62, 66, 69, 74, 78, 81, 86, 90)[i], 62)
    # morning
    d = b["dawn"]
    bt = .29
    tune("box", d + .06, bt, A[:7], 92)
    tune("piano", d + .06, bt, A[:7], 52, -12)
    n("slow", d, 2.3, [50, 57, 62, 66], 54)
    swell("slow", [(d, 80), (d + 2.25, 96), (d + 2.4, 0), (b["click"], 0), (b["click"] + .05, 100), (b["DUR"] - .5, 60), (b["DUR"] - .1, 0)])
    n("trem", d + 2.36, b["click"] - d - 2.36, [62, 68, 74, 80], 66)
    swell("trem", [(d + 2.36, 20), (b["click"] - .04, 112), (b["click"], 0)])
    e = b["click"]
    n("slow", e, 1.6, [50, 57, 62, 66, 69], 74)
    for i, (dt, pp) in enumerate(((0, 74), (.13, 78), (.26, 81), (.39, 86), (.75, 81), (.92, 86))):
        n("box", e + dt, 1.0, pp, 88)
        n("celesta", e + dt, .8, pp, 60)
    n("piano", e, 1.5, [38, 50, 57], 60)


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
        jobs.append(subprocess.Popen(["fluidsynth", "-ni", "-q", "-g", "0.45", "-r", "48000", "-o", "synth.reverb.active=1", "-o", "synth.reverb.room-size=0.75", "-o", "synth.reverb.width=60", "-o", "synth.reverb.level=0.75",
                                      "-o", "synth.chorus.active=0", "-F", outs[-1], "/usr/share/sounds/sf2/FluidR3_GM.sf2", f]))
    assert all(j.wait() == 0 for j in jobs)
    x = [sf.read(o)[0] for o in outs]
    y = np.zeros((max(map(len, x)), 2))
    for a in x:
        y[:len(a)] += a
    sf.write(os.path.join(BUILD, "score.wav"), y.astype(np.float32), 48000, subtype="FLOAT")
    print("score.wav", len(CH), "instruments", len(EV), "events")


if __name__ == "__main__":
    main()
