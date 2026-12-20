"""Kimse Bilmeyecek, 2. Bölüm, revision 2 ("2r"): the professional-revision brief applied to ep. 2.

The published ep. 2 (episodes/kimse_bilmeyecek_2) stays as it was; this is a new revision with its own build and
outputs. Changes against it:
  - opening: only "Âşık olduğum adam... öz ağabeyim olabilir." (Nermin's plan stays hidden until the final scene);
    the Selin cold open is gone because its lines no longer exist in the final scene
  - the jetty opens on pictures and sound, without the narrated "next morning" line
  - the corridor: longer pauses after the threats, the mother-alive beat split in two with room for the shock
  - the kitchen: "Elimi çekmeliydim... Çekemedim." replaces the old inner line; Selin's photo is shown (shutter)
  - the jetty: Kenan reacts ("Ne demek istiyorsun sen?", "Zehra... Sen onu nereden tanıyorsun?"), Zehra stops when
    she sees Nermin at the window with the photo and takes it back; the stammer pick-up ("Benim... im") is gone
  - the final: Nermin's aim shown for the first time: "Çünkü Kenan gerçeği öğrendiğinde... çok geç olacak."
    ("babaları" would state as fact that Kenan is Kaan's father; the long-term plot says he is not, so the
    brief's alternative line is used)

Each line: (id, speaker, text, pause after in seconds). "ZEHRA_IC" = Zehra's inner voice.
"""

TITLE = "Kimse Bilmeyecek · 2. Bölüm"
EPISODE = 2

LINES = [
    ("hook",      "ZEHRA_IC", "Âşık olduğum adam… öz ağabeyim olabilir.", 1.2),
    # -- corridor, the same night (ep. 1's last scene)
    ("kopru1",    "ZEHRA_IC", "Bunu bilen tek kadın, o gece beni koridorda durdurdu.", 0.8),
    ("kovmam",    "NERMIN",   "Seni kovmayacağım. Kovarsam Kenan soru sorar.", 0.6),
    ("gozumun",   "NERMIN",   "Burada kalacaksın. Gözümün önünde.", 0.7),
    ("soylersem", "ZEHRA",    "Ya babama gerçeği söylersem?", 0.7),
    ("foto",      "NERMIN",   "Bu fotoğraf dün çekildi. Balat, mavi kapılı ev.", 1.2),
    ("tehdit",    "NERMIN",   "Yirmi iki yıl önce annene de aynısını söyledim: Kenan'a bir daha görünürsen, "
                              "yaşamazsın.", 1.2),
    ("sustu",     "NERMIN",   "Sustu. O yüzden hâlâ yaşıyor.", 1.8),         # the shock: tears, the photo
    ("saklanmis", "ZEHRA_IC", "Annem ölmemişti, saklanmıştı.", 0.8),
    ("sebep",     "ZEHRA_IC", "O evde adımı söyleme demesinin sebebi buymuş.", 2.2),
    # -- the title over the yalı at night, then the kitchen at midnight
    ("kesik",     "ZEHRA_IC", "Sabah kırıkları toplarken elimi kesmiştim. Kimse fark etmemişti. Biri hariç.", 0.6),
    ("kaniyor",   "KAAN",     "Elin kanıyor. Neden kimseye söylemedin?", 0.6),
    ("sormaz",    "ZEHRA",    "Hizmetçinin eli kanayınca kimse sormaz, Kaan Bey.", 0.7),
    ("soruyorum", "KAAN",     "Ben soruyorum.", 2.6),                       # the bandage, silence and a heartbeat
    ("elimi",     "ZEHRA_IC", "Elimi çekmeliydim… Çekemedim.", 1.2),         # Selin at the door, the shutter
    ("kopru2",    "ZEHRA_IC", "Ama o gece, bizi gören biri daha vardı.", 1.2),
    ("demek",     "SELIN",    "Demek öyle.", 2.0),                          # dawn on the jetty, no words
    # -- the jetty at dawn (bridge lines carry the viewer from scene to scene)
    ("iskele",    "ZEHRA_IC", "Ertesi sabah babam beni iskelede buldu. İlk kez yalnızdık.", 0.8),
    ("yaptirdim", "KENAN",    "O bileziği yirmi iki yıl önce ben yaptırmıştım. Sevdiğim bir kadına.", 0.7),
    ("neoldu",    "ZEHRA",    "Ne oldu ona, efendim?", 0.6),
    ("oldu",      "KENAN",    "Öldü dediler.", 0.9),
    ("olmediyse", "ZEHRA",    "Ya ölmediyse, efendim?", 0.8),
    ("nedemek",   "KENAN",    "Ne demek istiyorsun sen?", 0.7),
    ("okadin",    "ZEHRA",    "O kadın benim…", 2.0),                       # she looks up: Nermin, the photo
    ("ozur",      "ZEHRA",    "Özür dilerim, efendim. Ben yanlış anladım.", 0.8),
    ("nereden",   "KENAN",    "Zehra… Sen onu nereden tanıyorsun?", 1.2),
    # -- the dining room, morning (final)
    ("pencere",   "ZEHRA_IC", "Gerçeği söyleyemedim. Annemin hayatı, o pencereden bakan kadının elindeydi.", 1.0),
    ("kopru3",    "ZEHRA_IC", "Aynı sabah kahvaltıda, Selin o fotoğrafı Nermin Hanım'a gösterdi.", 0.6),
    ("bak",       "SELIN",    "Anneciğim, şuna bak! Nişanlım, gece yarısı hizmetçiyle!", 0.6),
    ("asik",      "SELIN",    "Onlar birbirine âşık oluyor.", 0.7),
    ("biliyorum", "NERMIN",   "Biliyorum.", 0.9),
    ("neden",     "SELIN",    "O zaman neden hiçbir şey yapmıyorsun?", 1.2),  # Nermin's slow smile
    ("gec",       "NERMIN",   "Çünkü Kenan gerçeği öğrendiğinde… çok geç olacak.", 0.0),
]

# same cast and voices as ep. 1 and ep. 2
VOICES = {"ZEHRA": "Kore", "NERMIN": "Gacrux", "KENAN": "Charon", "KAAN": "Achird", "SELIN": "Laomedeia"}

_ZEHRA = ("Bu bir Türk dizisi. Zehra 22 yaşında, fakir ama gururlu, güçlü ve zeki bir genç kadın; konakta "
          "hizmetçi. Asla mızmızlanmaz, ağlamaz: acısını içine atar, sesi dik ve net. Doğal İstanbul Türkçesiyle, "
          "profesyonel bir dizi oyuncusu gibi, normal konuşma hızında ve akıcı oku. İç sesi yakın ve samimi ama "
          "net ve duyulur, fısıltı değil. Cümleler arasında uzun sessizlik bırakma.")

# The first five takes are the published ep. 2 takes (assets/audio/tts_kimse2, reused as they are); the "*_r"
# takes are pick-ups for the lines this revision adds.
TAKES = {
    "zehra": {"speakers": ["ZEHRA", "ZEHRA_IC"], "direction": _ZEHRA},
    "nermin": {"speakers": ["NERMIN"], "direction": ""},
    "kenan": {"speakers": ["KENAN"], "direction": ""},
    "kaan": {"speakers": ["KAAN"], "direction": ""},
    "selin": {"speakers": ["SELIN"], "direction": ""},
    "zehra2": {"speakers": ["ZEHRA", "ZEHRA_IC"], "direction": _ZEHRA},   # the published ep. 2 pick-up (pencere)
    "zehra_b": {
        "speakers": ["ZEHRA", "ZEHRA_IC"],
        "direction": _ZEHRA + (
            " Bunlar bölümün köprü cümleleri: Zehra'nın iç sesi, izleyiciye hikâyeyi anlatıyor ve bir sonraki "
            "sahneye taşıyor. Sakin, net, merak uyandıran; fısıltı değil. Her cümle ayrı bir an."),
    },
    "zehra_r": {
        "speakers": ["ZEHRA", "ZEHRA_IC"],
        "direction": _ZEHRA + (
            " Önce bölümün açılış cümlesi: kendi iç sesi, çarpıcı ve net, ilk yarıdan sonra kısa bir duraksama. "
            "Sonra gece mutfakta, yasak olduğunu bildiği adam elini sararken iç sesi: alçak, nefesli ama net. "
            "Sonra şafakta iskelede babasıyla: cesaretini toplayıp gerçeği söylemeye başlıyor, pencerede annesini "
            "tehdit eden kadını görünce susuyor ve sözünü geri alıyor: kısa, korkmuş ama kontrollü."),
    },
    "kenan_r": {
        "speakers": ["KENAN"],
        "direction": (
            "Bu bir Türk dizisi. Kenan Bey altmışlarında, zengin, yorgun, tok ve derin sesli, ağırbaşlı bir adam; "
            "duygularını bastırır. Doğal İstanbul Türkçesiyle, dizi oyunculuğuyla oku, asla fısıldama. Şafakta "
            "iskelede, yıllar önce öldüğünü sandığı sevdiği kadın için genç hizmetçinin söylediklerine şaşırıyor: "
            "önce sert ve şaşkın, sonra alçak, yavaş ve delici bir merakla soruyor."),
    },
    "selin_r": {
        "speakers": ["SELIN"],
        "direction": (
            "Bu bir Türk dizisi. Selin zengin, şımarık, kıskanç, sabırsız genç bir kadın. Doğal İstanbul "
            "Türkçesiyle oku, asla fısıldama. Sabah kahvaltısında müstakbel kayınvalidesine, nişanlısıyla "
            "hizmetçinin fotoğrafını gösterdikten sonra konuşuyor: önce öfkeyle, sonra kayınvalidesi kılını "
            "kıpırdatmayınca inanamayarak, sesi yükselerek."),
    },
    "nermin_r": {
        "speakers": ["NERMIN"],
        "direction": (
            "Bu bir Türk dizisi. Nermin Hanım zengin, kibirli, soğukkanlı, manipülatif bir yalı hanımefendisi. "
            "Doğal İstanbul Türkçesiyle, alçak, kontrollü, buz gibi sakin bir sesle oku; asla fısıldama, asla "
            "bağırma. Sabah kahvaltısında çayını içerken konuşuyor; son cümlede hafifçe gülümsüyor, cümlenin "
            "ortasında kısa bir duraksama var. Normal konuşma hızında, kelimeleri uzatma."),
    },
}

ACTING = ("Robot gibi değil, gerçek bir Türk dizisi oyuncusu gibi oyna: duygu güçlü olsun ama abartısız. "
          "Normal konuşma hızında, akıcı oku. Köşeli parantez içindekiler sahne yönergesidir, onları sesli okuma.")

EMO = {
    # pick-up lines only (the reused lines keep the published takes)
    "hook":      "[çarpıcı, net, iç ses] Âşık olduğum adam… [kısa duraksama, sonra alçak ve ağır] öz ağabeyim "
                 "olabilir.",
    "elimi":     "[alçak, nefesli, kalbi hızlı] Elimi çekmeliydim… [kısa duraksama, itiraf eder gibi] Çekemedim.",
    "olmediyse": "[cesaretini toplayarak, dikkatli] Ya ölmediyse, efendim?",
    "okadin":    "[kararlı başlayıp birden duraksayarak] O kadın benim…",
    "ozur":      "[korkuyla, hızlı toparlanarak, sesini sabit tutmaya çalışarak] Özür dilerim, efendim. "
                 "Ben yanlış anladım.",
    "nedemek":   "[sert, şaşkın] Ne demek istiyorsun sen?",
    "nereden":   "[alçak, yavaş, delici bir merakla] Zehra… [kısa duraksama] Sen onu nereden tanıyorsun?",
    "asik":      "[öfkeyle, inanamayarak] Onlar birbirine âşık oluyor.",
    "neden":     "[sabırsız, sesi yükselerek] O zaman neden hiçbir şey yapmıyorsun?",
    "biliyorum": "[buz gibi sakin, kısa] Biliyorum.",
    "gec":       "[hafif bir gülümsemeyle, alçak] Çünkü Kenan gerçeği öğrendiğinde… [kısa duraksama] çok geç "
                 "olacak.",
}
