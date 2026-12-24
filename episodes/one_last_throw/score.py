"""The score of One Last Throw: ONE little game tune (GAME: a question and its answer), four lights on it.
0-4 a held breath, before dawn | 4-13.6 the game: piano, plucked bass, glockenspiel; it stops dead when the helmet drops over the eyes, and laughs with him | 13.65-18.5 night, low strings and low drums |
18.55-20 nothing but the helmet | 20-24 the bite, a lonely cello | 24-32 the tune comes back one note at a time, and finds its harmony when his eyes do | 32-40 dawn: the same tune, slower, for strings;
the answer is never played: at 40.0 the music is cut | 40-47.6 none | 47.7 the missing answer, first alone, then everyone. The notes are our own. Samples: MuseScore General (MIT), through fluidsynth.

usage: python -m episodes.one_last_throw.score      -> build/one_last_throw/score.wav
"""
import json
import os

from episodes.taken import score as S
from episodes.taken.score import n, tune, cresc, ost, pad, swell

HERE = os.path.dirname(os.path.abspath(__file__))
B = json.load(open(os.path.join(HERE, "beats.json")))
Q = [(.5, 74), (.5, 79), (1, 83), (.5, 81), (.5, 79), (1, 76), (1, 79), (3, 74)]             # the question
A = [(.5, 74), (.5, 79), (1, 83), (.5, 84), (.5, 83), (1, 81), (1, 79), (1, 78), (2, 79)]     # and its answer
G, Em, C, D, Am, Bm, Gb, Cm, D4 = [55, 59, 62, 67], [55, 59, 64, 67], [55, 60, 64, 67], [54, 57, 62, 66], [57, 60, 64, 69], [54, 59, 62, 66], [59, 62, 67, 71], [55, 60, 63, 67], [57, 62, 67, 69]


def chord(t, d, bass, c, v, names=("slow",), low="cello"):
    for m in names:
        n(m, t, d * 1.03, c, v, True)
    if low:
        n(low, t, d * 1.03, bass, v, True)


def compose():
    # 1 before dawn. two notes that rub, a harp that does not know yet
    n("bass", 0, 4.0, [28, 40], 74, True)
    n("trem", 0, 2.3, [59, 64], 50, True)
    n("trem", 2.3, 1.72, [59, 66], 58, True)
    for t, p, v in ((.5, 71, 58), (1.15, 76, 62), (2.3, 74, 60), (2.75, 79, 64), (3.15, 83, 60)):
        n("harp", t, 1.6, p, v)
        n("celesta", t, 1.4, p, v - 14)
    cresc("trem", 3.1, 4.0, 71, 20, 78, .11)
    # 2 the game
    b, t0 = .52, B["pat"]
    tune("piano", t0, b, Q, 92)
    tune("glock", t0, b, Q, 44, 12)
    tune("piano", t0 + 8 * b, b, A[:6], 96)
    tune("glock", t0 + 8 * b, b, A[:6], 46, 12)
    for i, (bass, c) in enumerate([(43, G), (47, G), (40, Em), (45, D), (48, C), (43, G), (50, D), (50, D), (43, G), (47, G), (48, C), (45, Am)]):
        t = t0 + i * b
        n("pizz", t, b * .8, bass, 88)
        n("pizz", t + b / 2, b * .4, [c[1], c[3]], 54)
        n("harp", t + b / 2, b, [c[0] + 12, c[2] + 12], 46)
        n("slow", t, b * 1.03, c, 46, True)
    # it falls over the eyes: silence. then he laughs, and so does the music
    t = B["laugh"] + .02
    tune("piano", t, .5, [(.5, 78), (.5, 81), (.5, 79), (.5, 83), (2, 79)], 94)
    tune("glock", t, .5, [(.5, 78), (.5, 81), (.5, 79), (.5, 83), (2, 79)], 50, 12)
    for t1, ba, c in ((t, 50, D), (t + .62, 43, G), (t + .96, 47, Gb)):
        n("pizz", t1, .4, ba, 92)
        n("pizz", t1, .3, c, 60)
    chord(t, .62, 50, D, 54)
    chord(t + .62, B["night"] - t - .64, 43, G, 58)
    n("harp", B["lift"] + .1, .7, [67, 71, 74], 50)
    # 3 night. nothing of the game is left
    t = B["night"]
    n("bass", t, 4.88, 28, 92, True)
    n("trem", t, 1.4, [52, 59], 62, True)
    n("trem", t + 1.35, 1.25, [52, 60], 74, True)
    n("trem", t + 2.6, 1.2, [53, 60], 84, True)
    n("trem", t + 3.8, 1.08, [54, 61, 66], 100, True)
    ost(B["two"], 18.52, .2, [40, 40, 43, 40, 41, 40], 66, 108, ("cello",))
    for t in (15.0, 15.8, 16.25, 16.77, 17.17, 17.45, 17.85, 18.1, 18.3):
        n("taiko", t, .4, 38, 84)
    cresc("violin", 17.45, 18.52, 73, 24, 108, .11)
    # 4 the bite, and what it does
    n("bass", 20.0, 3.95, [28, 40], 88, True)
    cresc("trem", 20.0, 21.1, 65, 60, 96, .11)
    cresc("trem", 20.2, 21.1, 71, 40, 92, .11)
    tune("solocello", 21.2, .62, [(1, 59), (1, 64), (1, 67), (1.3, 66)], 100)
    n("slow", 21.4, 1.3, [52, 55, 59], 56, True)
    n("slow", 22.7, 1.3, [52, 57, 60], 60, True)
    # 5 the tune comes back, one note at a time
    n("slow", 24.0, 1.9, [52, 59], 46, True)
    n("cello", 24.0, 1.9, 40, 50, True)
    for t, p in ((25.7, 74), (26.2, 79), (26.7, 83)):
        n("box", t, 1.5, p, 92)
        n("piano", t, 1.2, p, 50)
    chord(25.9, 1.9, 40, Em, 48)
    chord(27.8, 1.15, 48, C, 58)
    n("piano", 27.8, 1.0, 81, 58)                               # the brows
    n("piano", 28.3, .7, 79, 56)
    chord(28.95, 1.0, 45, Am, 66)                               # the eyes
    chord(29.95, .55, 50, D, 74)
    n("violin", 28.95, 1.0, 76, 66)
    n("violin", 29.95, .6, 78, 74)
    n("harp", 28.95, 1.5, [69, 72, 76], 58)
    tune("violin", B["known"], .5, [(.5, 74), (.5, 79), (1, 83), (1, 81)], 88)                       # the tail
    tune("piano", B["known"], .5, [(.5, 74), (.5, 79), (1, 83), (1, 81)], 80)
    chord(30.5, 1.0, 43, G, 80, ("slow", "strings"))
    chord(31.5, .55, 50, D, 70, ("slow",))
    # 6 first light. it is the same tune, but now it knows how it ends
    chord(32.0, .75, 48, C, 66)
    chord(32.75, .95, 48, Cm, 72)                                                                     # he has seen it
    n("violin", 32.75, .95, 75, 66)
    b, t = .68, B["last"]
    tune("violin", t, b, [(.5, 74), (.5, 79), (1, 83)], 84)
    tune("piano", t, b, [(.5, 74), (.5, 79), (1, 83)], 72)
    chord(t, 1.0, 43, G, 68)
    chord(t + 1.0, .7, 47, Bm, 74)
    n("violin", t + 2 * b, .34, 81, 88)                                                               # the throw
    chord(35.42, 1.1, 48, C, 86, ("slow", "strings"))
    tune("violin", 35.42, .55, [(.5, 84), (.5, 83), (1.2, 79)], 96)
    n("harp", 35.42, 1.4, [60, 67, 72, 76], 70)
    chord(36.5, 1.0, 47, Gb, 70)
    n("violin", 36.55, .95, 74, 72)
    chord(37.5, 1.0, 45, Am, 60)
    tune("solocello", 37.5, .6, [(.5, 62), (.5, 67), (1, 71), (.9, 69)], 88)
    chord(38.5, 1.52, 50, D4, 56)
    n("piano", 38.75, .6, 79, 54)
    n("piano", 39.3, .9, 78, 50)                                                                      # the note before the last one. cut.
    # 7 the answer, after all
    t = B["who"] + .08
    for i, (d, p) in enumerate([(.42, 74), (.42, 79), (.8, 83)]):
        x = t + sum(q for q, _ in [(.42, 0), (.42, 0), (.8, 0)][:i])
        n("piano", x, d * 1.2, p, 66 + 4 * i)
        n("box", x, d * 1.4, p, 70)
    chord(B["smile"], .8, 48, C, 58)
    chord(B["smile"] + .8, .68, 50, D, 68)
    tune("piano", B["smile"], .37, [(.5, 84), (.5, 83), (1, 81), (1.8, 78)], 76)
    n("violin", B["smile"] + .74, .75, 78, 68)
    b, t = .5, 51.14                                                                                 # he is in his arms
    tune("violin", t, b, A[2:], 98)
    tune("piano", t, b, A[2:], 88)
    tune("violin", t, b, A[2:], 62, -12)
    n("harp", t, 1.5, [55, 62, 67, 71, 74], 78)
    chord(t, .5, 43, G, 92, ("slow", "strings"))
    chord(t + .5, .5, 48, C, 90, ("slow", "strings"))
    chord(t + 1.0, .5, 45, Am, 88, ("slow", "strings"))
    chord(t + 1.5, .5, 48, C, 84, ("slow", "strings"))
    chord(t + 2.0, .5, 50, D, 84, ("slow", "strings"))
    chord(t + 2.5, 2.0, 43, G, 82, ("slow", "strings"))
    n("bass", t, 1.0, 31, 74, True)
    n("bass", t + 2.5, 2.0, 31, 74, True)
    for i, p in enumerate((67, 71, 74, 79, 83, 86)):
        n("harp", t + 2.5 + .14 * i, 1.6, p, 62 - 4 * i)
    for i, p in enumerate((86, 91)):
        n("box", 54.2 + .24 * i, 1.4, p, 62)
    for nm in list(S.CH):
        swell(nm, [(0, 84), (3.0, 100), (4.0, 118), (4.1, 112), (13.6, 108), (13.7, 100), (16, 112), (18.5, 127), (20, 118), (21.1, 124), (21.3, 104), (24, 92), (27.8, 98), (30.5, 116), (32, 104), (34.5, 108), (35.5, 122), (37.5, 104), (39.9, 94), (47.6, 96), (50.6, 108), (51.2, 124), (53.7, 116), (55, 96)])


S.BUILD, S.compose = os.path.join(HERE, "..", "..", "build", "one_last_throw"), compose
if __name__ == "__main__":
    S.main()
