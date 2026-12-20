"""Kimse Bilmeyecek ep. 3 renderer (shared engine: episodes/kimse_bilmeyecek/renderkit.py).

usage:
  python -m episodes.kimse_bilmeyecek_3.render sheet            -> build/kimse_bilmeyecek_3/sheet.jpg
  python -m episodes.kimse_bilmeyecek_3.render still 12.3       -> build/kimse_bilmeyecek_3/still_*.png
  python -m episodes.kimse_bilmeyecek_3.render video [nosub]    -> build/kimse_bilmeyecek_3/video[_nosub].mp4
  python -m episodes.kimse_bilmeyecek_3.render srt              -> build/kimse_bilmeyecek_3/subs.srt

One line through Zehra's eyes, three places (the attic, the kitchen, Kaan's room), two scene changes. The calm cut
of ep. 2: one picture per sentence, dissolves, slow pushes. 14 of the 22 new pictures (P06-P09, P14-P16 and P05 wait
for ep. 4, the study and the cemetery); the end card on the ep. 1 yalı (13a) as in ep. 2.
"""
import os
import sys

from episodes.kimse_bilmeyecek import renderkit as K
from episodes.kimse_bilmeyecek_3.script import EPISODE, LINES

ROOT = K.ROOT
BUILD = os.path.join(ROOT, "build", "kimse_bilmeyecek_3")
END_CARD = 3.0
BLACK = 0.8


def shots(ep):
    S, E = ep.S, ep.E
    b = K.Shots()

    def P(t1, key, cx=0.5, cy=0.4, z=1.0, push=0.05, dx=0.0, dy=-0.01, xin=0.4, **fx):
        b.add(t1, key, (cx, cy, z), (cx + dx, cy + dy, z * (1 + push)), xin=xin, **fx)

    WARM, NIGHT = dict(grade="warm"), dict(grade="night")
    SCENE = 0.9
    # -- hook: the phone call
    P(E("hook") + 0.35, "P01", 0.5, 0.36, 1.04, push=0.07, xin=None)                 # ...Bir adam açtı.
    # -- the attic room, night
    P(E("dinle") + 0.25, "P02", 0.5, 0.5, 1.0, dy=0.02)                              # Anne, beni dinle!...
    P(E("uyuyor") + 0.75, "P03", 0.55, 0.45, 1.0, push=0.07, **NIGHT)               # Annen uyuyor. ...selamı var.
    P(E("yolladi") + 0.5, "P04", 0.5, 0.5, 1.0)                                      # ...annemin evine adam yollamıştı.
    # -- the kitchen, the next morning
    P(E("sabah") + 0.3, "P10", 0.5, 0.42, 1.0, xin=SCENE)                            # Sabah, Nermin Hanım beni...
    P(E("yolladim") + 0.4, "P11", 0.5, 0.5, 1.0, push=0.06)                          # ...o adamı ben yolladım...
    P(E("cay") + 0.3, "P13", 0.5, 0.38, 1.04, push=0.06)                             # ...oğlumun odasına çay...
    P(E("anladim") + 0.5, "P12", 0.5, 0.42, 1.0, push=0.12, dx=0.05, dy=-0.03)      # Neden? / Kenan sizi... / Babamın...
    # -- Kaan's room, night (final)
    P(E("kopru3") + 0.3, "P17", 0.5, 0.36, 1.0, xin=SCENE, **WARM)                  # Akşam, annem için o odaya...
    P(E("nisan") + 0.3, "P18", 0.5, 0.36, 1.04, **WARM)                              # Selin'le konuştum...
    P(E("yanlis") + 0.3, "P19", 0.5, 0.38, 1.02, **WARM)                             # Yapmayın... / Neden yanlış...?
    P(E("agabey") + 0.4, "P20", 0.5, 0.42, 1.04, push=0.06, **WARM)                  # Çünkü sen belki de...
    P(E("odasindan") + 0.4, "P21", 0.5, 0.45, 1.0, push=0.06, xin=0.25, **WARM)      # Bu fotoğraf o kızın odasından...
    P(E("kizi") + 0.7, "P22", 0.5, 0.35, 1.04, push=0.08, light=(1.0, 0.88), **WARM)  # Nazlı… / Sen Nazlı'nın kızı mısın?
    b.add(b.t + BLACK, "P22", (0.5, 0.5, 1.6), (0.5, 0.5, 1.6), card="black")
    b.add(b.t + END_CARD, "13a", (0.5, 0.5, 1.0), (0.5, 0.5, 1.03), card="end", xin=0.5)
    return b.done()


EP = K.Episode(BUILD, LINES, EPISODE, shots, sub_style="v2", crf=18, maxrate="5M")
SHOTS, DUR, TL, S, E = EP.SHOTS, EP.DUR, EP.TL, EP.S, EP.E

if __name__ == "__main__":
    EP.main(sys.argv)
