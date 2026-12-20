"""Kimse Bilmeyecek ep. 3 renderer (shared engine: episodes/kimse_bilmeyecek/renderkit.py).

usage:
  python -m episodes.kimse_bilmeyecek_3.render sheet            -> build/kimse_bilmeyecek_3/sheet.jpg
  python -m episodes.kimse_bilmeyecek_3.render still 12.3       -> build/kimse_bilmeyecek_3/still_*.png
  python -m episodes.kimse_bilmeyecek_3.render video [nosub]    -> build/kimse_bilmeyecek_3/video[_nosub].mp4
  python -m episodes.kimse_bilmeyecek_3.render srt              -> build/kimse_bilmeyecek_3/subs.srt

The calm cut of ep. 2 (the user liked it): one picture per sentence, dissolves, slow 4-8 % pushes, longer dissolves
between scenes. 22 new pictures (assets/images/kimse/P), each used once; the end card on the ep. 1 yalı (13a) as in
ep. 2. Grades: night blue for the phone call and Nermin at the door, warm for the study lamp and Kaan's room, plain
daylight in the kitchen, cold for the cemetery.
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

    C, WARM, NIGHT = dict(grade="cold"), dict(grade="warm"), dict(grade="night")
    SCENE = 0.9
    # -- hook: the phone call
    P(E("hook") + 0.35, "P01", 0.5, 0.36, 1.04, push=0.07, xin=None)                 # O gece annemi aradım...
    # -- the attic room, night
    P(E("dinle") + 0.25, "P02", 0.5, 0.5, 1.0, dy=0.02)                              # Anne, beni dinle...
    P(E("uyuyor") + 0.75, "P03", 0.55, 0.45, 1.0, push=0.07, **NIGHT)               # Nazlı Hanım uyuyor...
    P(E("yabanci") + 0.45, "P04", 0.5, 0.5, 1.0)                                     # Annemin evinde bir yabancı...
    # bridge 1: the one lit window (the title rides on it)
    b.add(E("kopru1") + 0.5, "P05", (0.62, 0.55, 1.0), (0.66, 0.55, 1.06), card="title", card_in=(0.2, 0.7),
          card_out=0.35, xin=SCENE)                                                   # O gece uyumayan tek kişi...
    # -- Kenan's study, the same night
    P(S("riza") + 1.0, "P06", 0.5, 0.55, 1.0, dy=0.03, xin=0.6, **WARM)              # (the key in the drawer)
    P(S("riza") + 2.9, "P07", 0.5, 0.45, 1.0, push=0.07, **WARM)                     # Rıza, yirmi iki yıl önce...
    P(E("riza") + 0.3, "P08", 0.5, 0.4, 1.04, **WARM)                                # ...onun öldüğünü sen söyledin.
    P(S("simdilik") - 0.3, "P09", 0.45, 0.4, 1.04, push=0.07, xin=0.3, **NIGHT)      # Yarın sabah beni mezarına... (Nermin hears it)
    # -- the kitchen, morning: the phone first, then who holds it
    P(E("simdilik") + 0.45, "P11", 0.5, 0.5, 1.0, push=0.06, xin=SCENE)             # Annen iyi. Şimdilik.
    P(E("cay") + 0.3, "P10", 0.5, 0.42, 1.0)                                         # Bu akşam Kaan'ın çayını...
    P(E("kapat") + 0.4, "P12", 0.55, 0.38, 1.04)                                     # Neden? / Gerisini düşünme...
    P(E("anladim") + 0.4, "P13", 0.5, 0.38, 1.04, push=0.06)                         # O an anladım...
    # -- the cemetery
    P(E("kopru2") + 0.4, "P14", 0.5, 0.5, 1.0, dy=-0.02, xin=SCENE, **C)            # Aynı saatlerde babam...
    P(E("yatmiyor") + 0.9, "P15", 0.5, 0.5, 1.0, push=0.06, **C)                     # Burada kimse yatmıyor...
    P(E("yasiyor") + 1.0, "P16", 0.5, 0.36, 1.04, push=0.08, **C)                    # Yaşıyor.
    # -- Kaan's room, night (final)
    P(E("kopru3") + 0.3, "P17", 0.5, 0.36, 1.0, xin=SCENE, **WARM)                  # Akşam olunca, o kapıyı...
    P(E("nisan") + 0.3, "P18", 0.5, 0.36, 1.04, **WARM)                              # Selin'le konuştum...
    P(E("yanlis") + 0.3, "P19", 0.5, 0.38, 1.02, **WARM)                             # Yapmayın... / Neden yanlış...?
    P(E("agabey") + 0.4, "P20", 0.5, 0.42, 1.04, push=0.06, **WARM)                  # Çünkü belki de ağabeyimsin.
    P(S("nazli") + 0.5, "P21", 0.5, 0.45, 1.0, push=0.06, xin=0.25, **WARM)          # (the door opens)
    P(E("nazli") + 0.7, "P22", 0.5, 0.35, 1.04, push=0.08, light=(1.0, 0.88), **WARM)  # Annenin adı Nazlı mı?
    b.add(b.t + BLACK, "P22", (0.5, 0.5, 1.6), (0.5, 0.5, 1.6), card="black")
    b.add(b.t + END_CARD, "13a", (0.5, 0.5, 1.0), (0.5, 0.5, 1.03), card="end", xin=0.5)
    return b.done()


EP = K.Episode(BUILD, LINES, EPISODE, shots, sub_style="v2", crf=18, maxrate="5M")
SHOTS, DUR, TL, S, E = EP.SHOTS, EP.DUR, EP.TL, EP.S, EP.E

if __name__ == "__main__":
    EP.main(sys.argv)
