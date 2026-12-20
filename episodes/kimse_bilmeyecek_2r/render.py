"""Kimse Bilmeyecek ep. 2, revision 2 renderer (shared engine: episodes/kimse_bilmeyecek/renderkit.py).

usage:
  python -m episodes.kimse_bilmeyecek_2r.render sheet            -> build/kimse_bilmeyecek_2r/sheet.jpg
  python -m episodes.kimse_bilmeyecek_2r.render still 12.3       -> build/kimse_bilmeyecek_2r/still_*.png
  python -m episodes.kimse_bilmeyecek_2r.render video [nosub]    -> build/kimse_bilmeyecek_2r/video[_nosub].mp4
  python -m episodes.kimse_bilmeyecek_2r.render srt              -> build/kimse_bilmeyecek_2r/subs.srt

Every camera move has a job: a push-in when a line lands, a figure lifted off its background (par) where the
scene is about one person, focus pulls where attention moves, handheld only where the scene is unsafe, motion blur
only on the one fast move (Zehra's look up to the window). The grade tells the places apart: cold for Nermin's
threats, faded warm for the past, warm for the kitchen, night blue at Selin's door, plain dawn on the jetty.
"""
import os
import sys

from episodes.kimse_bilmeyecek import renderkit as K
from episodes.kimse_bilmeyecek_2r.script import EPISODE, LINES

ROOT = K.ROOT
BUILD = os.path.join(ROOT, "build", "kimse_bilmeyecek_2r")
END_CARD = 3.0       # "takip et, kaçırma" stays long enough to read and act on
BLACK = 0.8


def shots(ep):
    """Calm cut (the user: too fast, too many pictures, the zooms too quick, the viewer loses the story).
    One picture per sentence, never under ~1 s, dissolves between pictures, longer ones between scenes, and every
    camera move a slow 4-6 % push. Bridge lines in Zehra's inner voice carry the viewer from scene to scene."""
    S, E, WI = ep.S, ep.E, ep.WI
    b = K.Shots()

    def P(t1, key, cx=0.5, cy=0.4, z=1.0, push=0.05, dx=0.0, dy=-0.01, xin=0.4, **fx):
        b.add(t1, key, (cx, cy, z), (cx + dx, cy + dy, z * (1 + push)), xin=xin, **fx)

    C, WARM, NIGHT, PAST = dict(grade="cold"), dict(grade="warm"), dict(grade="night"), dict(grade="past")
    SCENE = 0.9  # dissolve between scenes
    # -- opening: the two of them; the word that makes it forbidden
    P(E("hook") + 0.6, "N01", 0.45, 0.45, 1.0, push=0.08, xin=None, **WARM)          # Âşık olduğum adam… öz ağabeyim
    # bridge 1: the woman who knows -> the corridor
    P(WI("kopru1", 4) - 0.06, "N03", 0.5, 0.5, 1.0, dy=0.04, xin=SCENE, **C)          # Bunu bilen tek kadın,
    P(E("kopru1") + 0.3, "N04", 0.5, 0.42, 1.12, **C)                               # o gece beni koridorda durdurdu.
    # -- the corridor
    P(E("kovmam") + 0.3, "21a", 0.5, 0.36, 1.04, **C)                               # Seni kovmayacağım...
    P(E("gozumun") + 0.35, "22a", 0.5, 0.42, 1.04, **C)                             # Burada kalacaksın. Gözümün önünde.
    P(E("soylersem") + 0.35, "21b", 0.5, 0.34, 1.06, **C)                           # Ya babama gerçeği söylersem?
    P(WI("foto", 4) - 0.06, "21c", 0.46, 0.55, 1.0, **C)                            # Bu fotoğraf dün çekildi.
    P(E("foto") + 0.1, "21d", 0.5, 0.5, 1.05)                                       # Balat, mavi kapılı ev.
    P(S("tehdit") + 0.3, "N06", 0.56, 0.36, 1.1, **C)                              # (she stares at it)
    P(WI("tehdit", 8) - 0.06, "22b", 0.5, 0.4, 1.0, xin=0.7, rain=True, label="22 YIL ÖNCE", **PAST)
    P(E("tehdit") + 0.6, "N07", 0.46, 0.36, 1.08, rain=True, **PAST)               # Kenan'a... yaşamazsın.
    P(E("sustu") + 0.4, "22d", 0.5, 0.42, 1.0, xin=0.7)                             # Sustu. O yüzden hâlâ yaşıyor.
    P(S("saklanmis") + 0.2, "22c", 0.5, 0.4, 1.05, **C)                             # (her hand over her mouth)
    P(E("saklanmis") + 0.4, "N09", 0.5, 0.48, 1.03, **C)                            # Annem ölmemişti, saklanmıştı.
    P(E("sebep") + 0.3, "11d", 0.5, 0.44, 1.04, xin=0.7, label="YILLAR ÖNCE", **PAST)  # O evde adımı söyleme...
    # -- the title over the yalı at night
    b.add(S("kesik") + 0.2, "13a", (0.5, 0.5, 1.0), (0.5, 0.5, 1.04), card="title", card_in=(0.2, 0.7),
          card_out=0.35, xin=SCENE)
    # -- the kitchen
    P(WI("kesik", 5) - 0.06, "N12", 0.5, 0.6, 1.04, dy=0.03, xin=0.6, **WARM)       # Sabah kırıkları... kesmiştim.
    P(WI("kesik", 8) - 0.06, "23a", 0.55, 0.5, 1.0, **WARM)                         # Kimse fark etmemişti.
    P(E("kesik") + 0.4, "23c", 0.5, 0.44, 1.0, **WARM)                              # Biri hariç.
    P(E("kaniyor") + 0.3, "N13", 0.6, 0.42, 1.05, **WARM)                           # Elin kanıyor. Neden...?
    P(E("sormaz") + 0.3, "N14", 0.4, 0.38, 1.05, **WARM)                            # Hizmetçinin eli kanayınca...
    P(E("soruyorum") + 0.5, "24a", 0.5, 0.3, 1.12, **WARM)                          # Ben soruyorum.
    P(E("soruyorum") + 1.7, "N15", 0.5, 0.5, 1.0, dy=0.03, **WARM)                 # (he takes her hand)
    P(S("elimi") + 0.6, "24b", 0.5, 0.52, 1.1, dy=0.03, **WARM)                     # (the bandage)
    P(E("elimi") + 0.4, "24c", 0.5, 0.35, 1.1, **WARM)                              # Elimi çekmeliydim… Çekemedim.
    # bridge 2: someone saw them
    P(E("kopru2") + 0.3, "24d", 0.5, 0.42, 1.05, xin=0.7, **NIGHT)                  # Ama o gece, bizi gören biri...
    b.add(E("demek") + 0.5, "N19", (0.5, 0.45, 1.0), (0.46, 0.43, 1.08), flash=True, light=(1.0, 0.9), **NIGHT)
    # bridge 3: the next morning, the jetty
    P(WI("iskele", 6) - 0.06, "25a", 0.5, 0.5, 1.0, xin=SCENE)                     # Ertesi sabah babam beni...
    P(E("iskele") + 0.4, "N22", 0.45, 0.55, 1.0)                                    # İlk kez yalnızdık.
    P(WI("yaptirdim", 8) - 0.06, "25b", 0.5, 0.42, 1.0)                             # O bileziği... yaptırmıştım.
    P(E("yaptirdim") + 0.3, "25c", 0.5, 0.34, 1.06)                                 # Sevdiğim bir kadına.
    P(E("neoldu") + 0.3, "N24", 0.5, 0.4, 1.04)                                     # Ne oldu ona, efendim?
    P(E("oldu") + 0.5, "26a", 0.5, 0.32, 1.06)                                      # Öldü dediler.
    P(E("olmediyse") + 0.4, "N25", 0.45, 0.4, 1.05)                                 # Ya ölmediyse, efendim?
    P(E("nedemek") + 0.35, "N26", 0.5, 0.5, 1.0)                                    # Ne demek istiyorsun sen?
    P(E("okadin") + 0.3, "26b", 0.5, 0.32, 1.1)                                     # O kadın benim…
    P(S("ozur") + 0.2, "N28", 0.5, 0.5, 1.0, push=0.08, xin=0.25)                   # (Nermin at the window, the photo)
    P(E("ozur") + 0.4, "26d", 0.5, 0.34, 1.1)                                       # Özür dilerim... yanlış anladım.
    P(E("nereden") + 0.6, "N29", 0.5, 0.36, 1.05)                                   # Zehra… Sen onu nereden...?
    P(WI("pencere", 2) - 0.06, "N27", 0.5, 0.55, 1.0, dy=-0.04)                     # Gerçeği söyleyemedim.
    P(E("pencere") + 0.5, "26c", 0.5, 0.42, 1.0, push=0.06)                         # Annemin hayatı... elindeydi.
    # bridge 4: the same morning, breakfast
    P(E("kopru3") + 0.3, "28a", 0.5, 0.38, 1.04, xin=SCENE)                         # Aynı sabah kahvaltıda...
    # -- the dining room (final)
    b.add(WI("bak", 3) - 0.06, "27a", (0.5, 0.55, 1.0), (0.5, 0.58, 1.05), shake=3)  # Anneciğim, şuna bak!
    P(E("bak") + 0.3, "27b", 0.48, 0.5, 1.0, push=0.08, xin=0.25)                  # Nişanlım, gece yarısı...!
    P(E("asik") + 0.35, "27c", 0.5, 0.36, 1.04)                                     # Onlar birbirine âşık oluyor.
    P(E("biliyorum") + 0.5, "27d", 0.5, 0.36, 1.06)                                 # Biliyorum.
    P(E("neden") + 0.3, "4c", 0.45, 0.36, 1.08)                                     # O zaman neden...?
    P(S("gec") + 0.1, "28b", 0.5, 0.42, 1.04)                                       # (her slow smile)
    P(WI("gec", 4) - 0.06, "N32", 0.5, 0.4, 1.05, light=(1.0, 0.92))                # Çünkü Kenan gerçeği öğrendiğinde…
    P(E("gec") + 0.6, "28c", 0.5, 0.45, 1.06, push=0.08, xin=0.3, light=(1.0, 0.86))  # çok geç olacak.
    b.add(b.t + BLACK, "28c", (0.5, 0.5, 1.6), (0.5, 0.5, 1.6), card="black")
    b.add(b.t + END_CARD, "13a", (0.5, 0.5, 1.0), (0.5, 0.5, 1.03), card="end", xin=0.5)
    return b.done()


EP = K.Episode(BUILD, LINES, EPISODE, shots, sub_style="v2", crf=18, maxrate="5M")  # 133 s must stay under GitHub's 100 MB
SHOTS, DUR, TL, S, E = EP.SHOTS, EP.DUR, EP.TL, EP.S, EP.E

if __name__ == "__main__":
    EP.main(sys.argv)
