"""Kimse Bilmeyecek ep. 2 renderer (shared engine: episodes/kimse_bilmeyecek/renderkit.py).

usage:
  python -m episodes.kimse_bilmeyecek_2.render sheet          -> build/kimse_bilmeyecek_2/sheet.jpg
  python -m episodes.kimse_bilmeyecek_2.render still 12.3     -> build/kimse_bilmeyecek_2/still_*.png
  python -m episodes.kimse_bilmeyecek_2.render video          -> build/kimse_bilmeyecek_2/video.mp4 (silent)

Panels: ep. 2 grids are 21..28 (assets/images/kimse/21.jpg ...), ep. 1 panels (1..13) are reused for the
title and a few reactions.
"""
import os
import sys

from episodes.kimse_bilmeyecek import renderkit as K
from episodes.kimse_bilmeyecek_2.script import EPISODE, LINES

ROOT = K.ROOT
BUILD = os.path.join(ROOT, "build", "kimse_bilmeyecek_2")


def shots(ep):
    S, E, WI = ep.S, ep.E, ep.WI
    b = K.Shots()
    add = b.add
    D = dict(dust=True)
    # -- cold open: Selin's outburst at breakfast (the episode's last scene), cut before Nermin answers
    add(E("acilis") + 0.05, "27a", (0.5, 0.6, 1.12), (0.5, 0.56, 1.24), shake=4)      # Nişanlım, gece yarısı...!
    add(E("acilis2") + 0.1, "27c", (0.5, 0.34, 1.12), (0.5, 0.3, 1.24))                # Bu kızı bugün kovacaksınız!
    add(S("hook") - 0.08, "27c", (0.5, 0.3, 1.24), (0.5, 0.3, 1.24), card="black")     # a beat of black
    # -- hook: the forbidden pair, the woman who knows, pushed together (Selin's photo of them)
    add(WI("hook", 3) - 0.06, "24c", (0.5, 0.36, 1.12), (0.5, 0.33, 1.24))             # Âşık olduğum adam
    add(WI("hook", 5) - 0.06, "24a", (0.5, 0.3, 1.1), (0.5, 0.27, 1.2))                 # ağabeyim olabilir.
    add(WI("hook", 10) - 0.06, "28c", (0.5, 0.42, 1.04), (0.5, 0.4, 1.16))              # Ve bunu bilen tek kadın,
    add(E("hook") + 0.12, "27b", (0.48, 0.5, 1.45), (0.47, 0.5, 1.62), **D)             # bizi bilerek birbirimize...
    # -- corridor, the same night
    add(WI("kovmam", 2) - 0.06, "21a", (0.5, 0.36, 1.05), (0.5, 0.33, 1.14))           # Seni kovmayacağım.
    add(E("kovmam") + 0.1, "9b", (0.5, 0.4, 1.04), (0.5, 0.37, 1.1))                   # Kovarsam Kenan soru sorar.
    add(WI("gozumun", 2) - 0.06, "12a", (0.5, 0.5, 1.0), (0.5, 0.42, 1.18))            # Burada kalacaksın.
    add(E("gozumun") + 0.1, "21a", (0.53, 0.33, 1.8), (0.53, 0.33, 1.95))              # Gözümün önünde. (her eyes)
    add(E("soylersem") + 0.12, "21b", (0.5, 0.34, 1.06), (0.5, 0.3, 1.16))             # Ya babama gerçeği söylersem?
    add(WI("foto", 4) - 0.06, "21c", (0.45, 0.55, 1.0), (0.5, 0.6, 1.12))              # Bu fotoğraf dün çekildi.
    add(E("foto") + 0.1, "21d", (0.5, 0.55, 1.0), (0.42, 0.42, 1.25))                  # Balat, mavi kapılı ev.
    add(WI("tehdit", 7) - 0.06, "22b", (0.5, 0.4, 1.0), (0.52, 0.36, 1.12), sepia=True, rain=True,
        label="22 YIL ÖNCE")                                                            # Yirmi iki yıl önce...
    add(E("tehdit") + 0.1, "22a", (0.5, 0.42, 1.04), (0.52, 0.45, 1.16))               # Kenan'a... yaşamazsın.
    add(E("sustu") + 0.12, "22d", (0.5, 0.45, 1.0), (0.48, 0.42, 1.1))                 # Sustu. O yüzden hâlâ yaşıyor.
    add(WI("saklanmis", 4) - 0.06, "22c", (0.5, 0.4, 1.04), (0.5, 0.36, 1.14))         # Annem ölmemişti, saklanmıştı.
    add(E("saklanmis") + 0.1, "11d", (0.5, 0.45, 1.04), (0.48, 0.4, 1.12), sepia=True,
        label="YILLAR ÖNCE")                                                            # O evde adımı söyleme...
    # -- short title: the yalı at night, 1.6 s, the next line already running underneath
    add(WI("kesik", 3) - 0.04, "13a", (0.5, 0.5, 1.0), (0.5, 0.5, 1.06), card="title", card_in=(0.15, 0.5),
        card_out=0.3, xin=0.35)                                                         # Sabah kırıkları toplarken
    # -- kitchen, midnight
    add(WI("kesik", 5) - 0.06, "23b", (0.45, 0.5, 1.05), (0.45, 0.55, 1.18))           # elimi kesmiştim.
    add(WI("kesik", 8) - 0.06, "23a", (0.55, 0.5, 1.0), (0.6, 0.48, 1.12))             # Kimse fark etmemişti.
    add(S("kaniyor") - 0.08, "23c", (0.5, 0.45, 1.0), (0.5, 0.4, 1.08))                # Biri hariç.
    add(E("kaniyor") + 0.1, "23c", (0.5, 0.3, 1.4), (0.5, 0.28, 1.5))                  # Elin kanıyor. Neden...?
    add(E("sormaz") + 0.1, "23d", (0.5, 0.36, 1.06), (0.5, 0.32, 1.16))                # Hizmetçinin eli kanayınca...
    add(E("soruyorum") + 0.12, "24a", (0.5, 0.3, 1.12), (0.5, 0.28, 1.2))              # Ben soruyorum.
    add(WI("kalbim", 5) - 0.06, "24b", (0.35, 0.4, 1.3), (0.33, 0.43, 1.45))           # Kalbim çok hızlı atıyordu.
    add(E("kalbim") + 0.12, "24c", (0.5, 0.36, 1.06), (0.5, 0.34, 1.2))                # Ama belki de bana yasak...
    add(E("demek") + 0.2, "24d", (0.5, 0.4, 1.0), (0.48, 0.3, 1.2))                    # Demek öyle.
    # -- the jetty, dawn
    add(WI("iskele", 6) - 0.06, "25a", (0.5, 0.5, 1.0), (0.45, 0.55, 1.1), xin=0.35)   # Ertesi sabah babam...
    add(E("iskele") + 0.1, "25b", (0.5, 0.45, 1.0), (0.5, 0.4, 1.08))                  # İlk kez yalnızdık.
    add(WI("yaptirdim", 7) - 0.06, "25c", (0.5, 0.35, 1.04), (0.5, 0.32, 1.14))        # O bileziği... yaptırmıştım.
    add(E("yaptirdim") + 0.1, "25d", (0.5, 0.36, 1.1), (0.45, 0.64, 1.35))              # Sevdiğim bir kadına. (bangle)
    add(E("neoldu") + 0.1, "25d", (0.5, 0.3, 1.2), (0.5, 0.28, 1.3))                   # Ne oldu ona, efendim?
    add(E("oldu") + 0.15, "26a", (0.5, 0.32, 1.06), (0.5, 0.3, 1.16))                  # Öldü dediler.
    add(WI("olmedi", 4) - 0.04, "26b", (0.5, 0.34, 1.06), (0.5, 0.3, 1.22))            # Ölmedi, efendim. O kadın
    # she sees Nermin at the window, holding up the photo of her mother's house: the words die
    add(S("tekle") - 0.5, "26c", (0.5, 0.42, 1.0), (0.53, 0.35, 2.6))                 # benim...
    add(S("tekle") - 0.05, "21d", (0.47, 0.45, 1.15), (0.46, 0.42, 1.3))               # (the photo, a flash)
    add(S("konu") - 0.05, "26d", (0.5, 0.34, 1.1), (0.5, 0.3, 1.2))                    # Benim...
    add(WI("konu", 3) - 0.06, "25a", (0.42, 0.62, 1.5), (0.46, 0.66, 1.7))             # Çayınız soğumuş, efendim.
    add(E("konu") + 0.1, "25d", (0.5, 0.6, 1.2), (0.45, 0.66, 1.4))                    # Hemen yenisini getireyim.
    add(WI("pencere", 2) - 0.06, "25c", (0.52, 0.36, 1.3), (0.52, 0.34, 1.4))          # Gerçeği söyleyemedim.
    add(WI("pencere", 4) - 0.06, "22d", (0.45, 0.4, 1.3), (0.45, 0.38, 1.4))           # Annemin hayatı,
    add(E("pencere") + 0.15, "26c", (0.53, 0.37, 1.9), (0.53, 0.36, 1.5))               # o pencereden bakan kadının...
    # -- the dining room, morning
    add(WI("bak", 3) - 0.06, "27a", (0.5, 0.55, 1.0), (0.5, 0.6, 1.1), shake=5, xin=0.2)  # Anneciğim, şuna bak!
    add(E("bak") + 0.1, "27b", (0.48, 0.5, 1.0), (0.47, 0.5, 1.4))                     # Nişanlım, gece yarısı...!
    add(E("kovacak") + 0.1, "27c", (0.5, 0.36, 1.04), (0.5, 0.32, 1.12))               # Bu kızı bugün kovacaksınız!
    add(E("kovmayiz") + 0.15, "27d", (0.5, 0.36, 1.06), (0.5, 0.34, 1.14))             # Kovmayacağız.
    add(E("ne") + 0.3, "4c", (0.45, 0.36, 1.08), (0.45, 0.33, 1.16))                   # Ne?
    add(WI("yaklassin", 2) - 0.06, "28b", (0.5, 0.4, 1.04), (0.5, 0.36, 1.14))         # Bırak yakınlaşsınlar.
    add(E("yaklassin") + 1.4, "28c", (0.5, 0.45, 1.06), (0.5, 0.5, 1.6))               # Sonu, benim için... (smile)
    add(b.t + 0.7, "28c", (0.5, 0.5, 1.6), (0.5, 0.5, 1.6), card="black")
    add(b.t + K.END_CARD, "13a", (0.5, 0.5, 1.0), (0.5, 0.5, 1.05), card="end", xin=0.4)
    return b.done()


EP = K.Episode(BUILD, LINES, EPISODE, shots)
SHOTS, DUR, TL, S, E = EP.SHOTS, EP.DUR, EP.TL, EP.S, EP.E

if __name__ == "__main__":
    EP.main(sys.argv)
