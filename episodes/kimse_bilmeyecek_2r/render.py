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
END_CARD = 1.5
BLACK = 0.8


def shots(ep):
    S, E, WI = ep.S, ep.E, ep.WI
    b = K.Shots()
    add = b.add
    C = dict(grade="cold")
    WARM = dict(grade="warm")
    # -- opening: the two of them, a heartbeat, then the word that makes it forbidden
    add(WI("hook", 3) - 0.04, "N01", (0.45, 0.45, 1.0), (0.42, 0.42, 1.18), par=0.035, dof=3.0, **WARM)  # Âşık... adam…
    add(E("hook") + 0.45, "24a", (0.5, 0.3, 1.25), (0.5, 0.27, 1.4), par=0.03, dof=2.5, **WARM)          # öz ağabeyim
    # -- the corridor, the same night: heels in the dark, then Nermin
    add(WI("kovmam", 2) - 0.06, "N04", (0.5, 0.55, 1.0), (0.5, 0.36, 1.55), par=0.05, dof=2.0, dark=0.35, **C)
    add(E("kovmam") + 0.1, "9b", (0.5, 0.4, 1.04), (0.5, 0.36, 1.12))                    # Kovarsam Kenan soru sorar.
    add(WI("gozumun", 2) - 0.06, "21a", (0.5, 0.36, 1.06), (0.5, 0.33, 1.2), par=0.03, dof=2.5, **C)  # Burada...
    add(E("gozumun") + 0.15, "21a", (0.53, 0.33, 1.8), (0.53, 0.33, 1.98), **C)            # Gözümün önünde.
    add(E("soylersem") + 0.12, "21b", (0.5, 0.34, 1.08), (0.5, 0.3, 1.2), par=0.03, dof=2.5, hand=5, **C)
    add(WI("foto", 4) - 0.06, "21c", (0.45, 0.55, 1.0), (0.48, 0.58, 1.2), **C)           # Bu fotoğraf dün çekildi.
    add(E("foto") - 0.05, "21d", (0.5, 0.52, 1.05), (0.3, 0.45, 1.9))                    # Balat, mavi kapılı ev.
    add(S("tehdit") + 0.1, "N06", (0.55, 0.36, 1.1), (0.6, 0.32, 1.3), par=0.03, dof=-2.5, focus=(0.0, 0.6), **C)  # (she stares at it)
    add(WI("tehdit", 7) - 0.06, "22b", (0.5, 0.4, 1.0), (0.52, 0.36, 1.12), grade="past", rain=True,
        label="22 YIL ÖNCE", xin=0.25)                                                   # Yirmi iki yıl önce...
    add(E("tehdit") + 0.1, "22a", (0.5, 0.42, 1.04), (0.52, 0.45, 1.2), hand=3, **C)    # Kenan'a... yaşamazsın.
    add(S("sustu") - 0.05, "21b", (0.5, 0.3, 1.5), (0.5, 0.29, 1.62), **C)              # (her face, the silence)
    add(E("sustu") + 0.1, "22d", (0.5, 0.45, 1.0), (0.48, 0.4, 1.12), light=(0.92, 1.0))  # Sustu. ...hâlâ yaşıyor.
    # the shock: no words, the hand over her mouth, then the photo again
    add(S("saklanmis") + 0.3, "22c", (0.5, 0.42, 1.05), (0.5, 0.36, 1.3), par=0.03, dof=3.0, **C)
    add(WI("saklanmis", 2) - 0.06, "N09", (0.5, 0.48, 1.03), (0.5, 0.5, 1.14), **C)       # Annem ölmemişti,
    add(E("saklanmis") + 0.1, "N10", (0.5, 0.5, 1.0), (0.47, 0.44, 1.3), **C)            # saklanmıştı.
    add(E("sebep") + 0.1, "11d", (0.5, 0.45, 1.04), (0.48, 0.4, 1.12), grade="past",
        label="YILLAR ÖNCE")                                                             # O evde adımı söyleme...
    # -- the title over the yalı at night, the story keeps running underneath
    add(WI("kesik", 3) - 0.04, "13a", (0.5, 0.5, 1.0), (0.5, 0.5, 1.06), card="title", card_in=(0.15, 0.5),
        card_out=0.3, xin=0.35)                                                          # Sabah kırıkları toplarken
    # -- the kitchen, midnight
    add(WI("kesik", 5) - 0.06, "23b", (0.45, 0.5, 1.05), (0.42, 0.56, 1.25), **WARM)     # elimi kesmiştim.
    add(WI("kesik", 8) - 0.06, "23a", (0.55, 0.5, 1.0), (0.6, 0.48, 1.12), **WARM)       # Kimse fark etmemişti.
    add(S("kaniyor") - 0.05, "23c", (0.5, 0.45, 1.0), (0.5, 0.42, 1.1), par=0.04, dof=-3.0, focus=(0.0, 0.5),
        **WARM)                                                                          # Biri hariç. (focus to him)
    add(WI("kaniyor", 2) - 0.06, "23d", (0.3, 0.7, 1.6), (0.28, 0.74, 1.8), **WARM)      # Elin kanıyor. (the hand)
    add(E("kaniyor") + 0.1, "23c", (0.5, 0.3, 1.45), (0.5, 0.28, 1.55), **WARM)          # Neden kimseye söylemedin?
    add(E("sormaz") + 0.1, "23d", (0.5, 0.3, 1.25), (0.5, 0.28, 1.35), par=0.03, dof=2.5, **WARM)  # Hizmetçinin...
    add(E("soruyorum") + 0.15, "24a", (0.5, 0.3, 1.15), (0.5, 0.28, 1.25), par=0.03, dof=2.5, **WARM)  # Ben soruyorum.
    # the bandage in silence: his hands, their fingers, her eyes, his look
    add(E("soruyorum") + 0.95, "N15", (0.5, 0.5, 1.0), (0.48, 0.55, 1.15), light=(0.95, 1.03), **WARM)  # he takes it
    add(S("elimi") - 0.05, "24b", (0.5, 0.5, 1.1), (0.5, 0.55, 1.3), **WARM)            # the bandage
    add(WI("elimi", 2) - 0.06, "N17", (0.5, 0.36, 1.05), (0.46, 0.31, 1.22), par=0.03, dof=2.5, **WARM)  # Elimi çekmeliydim…
    add(E("elimi") + 0.25, "24c", (0.5, 0.35, 1.1), (0.5, 0.33, 1.25), par=0.04, dof=3.0, **WARM)  # Çekemedim.
    # Selin at the door: her phone, the shutter (the photo she takes is the one on the breakfast table)
    add(E("elimi") + 0.95, "24d", (0.5, 0.45, 1.05), (0.5, 0.4, 1.15), par=0.04, dof=3.0, grade="night")
    add(S("demek") - 0.05, "N19", (0.5, 0.45, 1.0), (0.42, 0.48, 1.22), flash=True, grade="night")  # the photo
    add(E("demek") + 0.35, "24d", (0.5, 0.3, 1.45), (0.5, 0.28, 1.6), grade="night", light=(1.0, 0.9))  # Demek öyle.
    # -- the jetty at dawn: pictures and the sea first
    add(S("yaptirdim") - 0.9, "25a", (0.5, 0.5, 1.0), (0.46, 0.54, 1.12), xin=0.5)
    add(S("yaptirdim") + 0.05, "25b", (0.5, 0.45, 1.0), (0.5, 0.4, 1.1), par=0.05, dof=2.0)
    add(WI("yaptirdim", 2) - 0.06, "N22", (0.45, 0.55, 1.0), (0.4, 0.58, 1.2))            # O bileziği (his shadow)
    add(E("yaptirdim") + 0.1, "25c", (0.5, 0.36, 1.04), (0.5, 0.31, 1.32), par=0.03, dof=2.5,
        keys=[(WI("yaptirdim", 8) - 0.1, (0.5, 0.35, 1.08))])                           # ...Sevdiğim bir kadına.
    add(E("neoldu") + 0.1, "N24", (0.5, 0.4, 1.04), (0.5, 0.36, 1.16), par=0.03, dof=2.5)  # Ne oldu ona, efendim?
    add(E("oldu") + 0.15, "26a", (0.5, 0.32, 1.06), (0.5, 0.3, 1.16), par=0.03, dof=2.5)  # Öldü dediler.
    add(E("olmediyse") + 0.1, "26b", (0.5, 0.34, 1.06), (0.5, 0.31, 1.18), par=0.03, dof=2.5)  # Ya ölmediyse?
    add(E("nedemek") + 0.1, "25c", (0.52, 0.34, 1.3), (0.52, 0.32, 1.42), hand=3)         # Ne demek istiyorsun sen?
    add(WI("okadin", 2) + 0.15, "26b", (0.5, 0.3, 1.3), (0.5, 0.27, 1.45))               # O kadın benim…
    # she looks up: the window, Nermin with the photo of the Balat house; the photo itself; her face
    add(S("ozur") - 0.85, "26c", (0.5, 0.42, 1.0), (0.53, 0.35, 2.6), mblur=4)
    add(S("ozur") - 0.4, "21d", (0.47, 0.45, 1.15), (0.46, 0.42, 1.3))
    add(E("ozur") + 0.1, "26d", (0.5, 0.34, 1.1), (0.5, 0.3, 1.22))                      # Özür dilerim...
    add(WI("nereden", 1) - 0.06, "26a", (0.5, 0.3, 1.2), (0.5, 0.29, 1.32), hand=2)      # Zehra…
    add(E("nereden") + 0.6, "25d", (0.5, 0.45, 1.1), (0.47, 0.52, 1.3))                  # Sen onu nereden...? (her, the bangle)
    # -- the dining room, morning (final)
    add(WI("bak", 3) - 0.06, "27a", (0.5, 0.55, 1.0), (0.5, 0.6, 1.1), shake=6, par=0.03)  # Anneciğim, şuna bak!
    add(E("bak") + 0.1, "27b", (0.48, 0.5, 1.0), (0.47, 0.5, 1.4))                      # Nişanlım, gece yarısı...!
    add(E("asik") + 0.1, "27c", (0.5, 0.36, 1.04), (0.5, 0.32, 1.14))                    # Onlar birbirine âşık oluyor.
    add(E("biliyorum") + 0.2, "27d", (0.5, 0.36, 1.06), (0.5, 0.34, 1.14))               # Biliyorum.
    add(E("neden") + 0.15, "4c", (0.45, 0.36, 1.08), (0.45, 0.33, 1.16))                 # O zaman neden...?
    add(S("gec") - 0.05, "28b", (0.5, 0.42, 1.04), (0.5, 0.38, 1.12), par=0.03, dof=2.5)  # (her slow smile)
    add(E("gec") + 0.6, "28c", (0.5, 0.45, 1.06), (0.5, 0.48, 1.45), par=0.03, light=(1.0, 0.86))  # Çünkü Kenan...
    add(b.t + BLACK, "28c", (0.5, 0.5, 1.6), (0.5, 0.5, 1.6), card="black")
    add(b.t + END_CARD, "13a", (0.5, 0.5, 1.0), (0.5, 0.5, 1.03), card="end", xin=0.3)
    return b.done()


EP = K.Episode(BUILD, LINES, EPISODE, shots, sub_style="v2", crf=18, maxrate="8M")
SHOTS, DUR, TL, S, E = EP.SHOTS, EP.DUR, EP.TL, EP.S, EP.E

if __name__ == "__main__":
    EP.main(sys.argv)
