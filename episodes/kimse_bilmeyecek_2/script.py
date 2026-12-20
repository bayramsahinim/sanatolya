"""Kimse Bilmeyecek, 2. Bölüm: "Gözümün Önünde" (Turkish drama series for Instagram, ~1:40).

Picks up in the dark corridor right after ep. 1: Nermin knows Zehra is Nazlı's daughter. She does not fire her (Kenan
would ask questions); she keeps her close and threatens her mother, whom she has had watched for 22 years. Midnight:
Kaan bandages the hand Zehra cut on the glass in ep. 1, Selin photographs them. Dawn: Kenan tells Zehra the bracelet
was his gift to a woman he loved, "they said she died"; Zehra starts to tell him, sees Nermin at the window holding
the photo of her mother, stammers and changes the subject. Morning: Selin shows Nermin
the photo and demands Zehra be fired; Nermin smiles: let them get close.

Each line: (id, speaker, text, pause after in seconds). "ZEHRA_IC" = Zehra's inner voice (same voice, intimate).
"""

TITLE = "Kimse Bilmeyecek · 2. Bölüm"
EPISODE = 2

LINES = [
    # -- cold open: Selin's outburst from the last scene, cut before Nermin's answer (audio reused from bak/kovacak)
    ("acilis",    "SELIN",    "Nişanlım, gece yarısı hizmetçiyle!", 0.25),
    ("acilis2",   "SELIN",    "Bu kızı bugün kovacaksınız!", 0.9),
    ("hook",      "ZEHRA_IC", "Âşık olduğum adam ağabeyim olabilir. Ve bunu bilen tek kadın, bizi bilerek birbirimize "
                              "itiyor.", 1.0),                                     # straight into the corridor
    # -- corridor, the same night
    ("kovmam",    "NERMIN",   "Seni kovmayacağım. Kovarsam Kenan soru sorar.", 0.35),
    ("gozumun",   "NERMIN",   "Burada kalacaksın. Gözümün önünde.", 0.4),
    ("soylersem", "ZEHRA",    "Ya babama gerçeği söylersem?", 0.5),
    ("foto",      "NERMIN",   "Bu fotoğraf dün çekildi. Balat, mavi kapılı ev.", 0.35),
    ("tehdit",    "NERMIN",   "Yirmi iki yıl önce annene de aynısını söyledim: Kenan'a bir daha görünürsen, "
                              "yaşamazsın.", 0.4),
    ("sustu",     "NERMIN",   "Sustu. O yüzden hâlâ yaşıyor.", 0.5),
    ("saklanmis", "ZEHRA_IC", "Annem ölmemişti, saklanmıştı. O evde adımı söyleme demesinin sebebi buymuş.", 0.3),
    # -- short title (1.5 s, no stop in the story), then the kitchen at midnight
    ("kesik",     "ZEHRA_IC", "Sabah kırıkları toplarken elimi kesmiştim. Kimse fark etmemişti. Biri hariç.", 0.35),
    ("kaniyor",   "KAAN",     "Elin kanıyor. Neden kimseye söylemedin?", 0.35),
    ("sormaz",    "ZEHRA",    "Hizmetçinin eli kanayınca kimse sormaz, Kaan Bey.", 0.35),
    ("soruyorum", "KAAN",     "Ben soruyorum.", 0.6),
    ("kalbim",    "ZEHRA_IC", "Kalbim çok hızlı atıyordu. Ama belki de bana yasak olan tek adama.", 0.45),
    ("demek",     "SELIN",    "Demek öyle.", 0.6),
    # -- the jetty at dawn
    ("iskele",    "ZEHRA_IC", "Ertesi sabah babam beni iskelede buldu. İlk kez yalnızdık.", 0.35),
    ("yaptirdim", "KENAN",    "O bileziği yirmi iki yıl önce ben yaptırmıştım. Sevdiğim bir kadına.", 0.35),
    ("neoldu",    "ZEHRA",    "Ne oldu ona, efendim?", 0.4),
    ("oldu",      "KENAN",    "Öldü dediler.", 0.5),
    ("olmedi",    "ZEHRA",    "Ölmedi, efendim. O kadın benim...", 1.5),    # she sees Nermin at the window, the photo
    ("tekle",     "ZEHRA",    "Benim...", 0.9),                              # she stammers, then changes the subject
    ("konu",      "ZEHRA",    "Çayınız soğumuş, efendim. Hemen yenisini getireyim.", 0.4),
    ("pencere",   "ZEHRA_IC", "Gerçeği söyleyemedim. Annemin hayatı, o pencereden bakan kadının elindeydi.", 0.5),
    # -- the dining room, morning (final)
    ("bak",       "SELIN",    "Anneciğim, şuna bak! Nişanlım, gece yarısı hizmetçiyle!", 0.25),
    ("kovacak",   "SELIN",    "Bu kızı bugün kovacaksınız!", 0.4),
    ("kovmayiz",  "NERMIN",   "Kovmayacağız.", 0.35),
    ("ne",        "SELIN",    "Ne?", 0.8),
    ("yaklassin", "NERMIN",   "Bırak yakınlaşsınlar. Sonu, benim için çok güzel olacak.", 0.0),
]

# same cast and voices as ep. 1
VOICES = {"ZEHRA": "Kore", "NERMIN": "Gacrux", "KENAN": "Charon", "KAAN": "Achird", "SELIN": "Laomedeia"}

TAKES = {
    "zehra": {
        "speakers": ["ZEHRA", "ZEHRA_IC"],
        "direction": (
            "Bu bir Türk dizisi. Zehra 22 yaşında, fakir ama gururlu, güçlü ve zeki bir genç kadın. Kendi iç sesiyle "
            "anlatıyor, bazen yüksek sesle konuşuyor. Asla mızmızlanmaz, sızlanmaz, ağlamaz: acısını içine atar, "
            "sesi dik, net ve kararlı. Doğal İstanbul Türkçesiyle, profesyonel bir dizi oyuncusu gibi, normal konuşma "
            "hızında ve akıcı oku, ağırdan alma. İç sesi yakın ve samimi ama güçlü. İlk cümle bölümün açılışı: "
            "çarpıcı, dik ve net, fısıltı yok."),
    },
    # pick-up take for the rewritten jetty beat (the first take keeps its other lines)
    "zehra2": {
        "speakers": ["ZEHRA", "ZEHRA_IC"],
        "direction": (
            "Bu bir Türk dizisi. Zehra 22 yaşında, fakir ama gururlu, güçlü bir genç kadın; konakta hizmetçi. Şafakta "
            "iskelede, kendi babası olduğunu bildiği ama babasının bunu bilmediği adama gerçeği söylemek üzere. "
            "Tam söyleyecekken pencerede annesini tehdit eden kadını görüyor: korkuyla tekliyor, sonra hemen "
            "toparlanıp konuyu değiştiriyor. Son cümle kendi iç sesi: acılı ama net ve duyulur, fısıltı değil. "
            "Cümleler arasında uzun sessizlik bırakma. "
            "Asla mızmızlanmaz, ağlamaz. Doğal İstanbul Türkçesiyle, dizi oyuncusu gibi, normal hızda ve akıcı oku."),
    },
    "nermin": {
        "speakers": ["NERMIN"],
        "direction": (
            "Bu bir Türk dizisi. Nermin Hanım, zengin, kibirli, şirret, soğuk bir yalı hanımefendisi. Doğal İstanbul "
            "Türkçesiyle, ağır, tepeden bakan, alaycı ve zehirli bir sesle oku. Asla fısıldama. Gece karanlık bir "
            "koridorda genç bir hizmetçiyi sakin, alçak ve ürkütücü bir sesle tehdit ediyor. Sonra sabah "
            "kahvaltısında buz gibi sakin, sonunda gülümseyerek konuşuyor. Normal konuşma hızında, akıcı; ağırdan "
            "alma, kelimeleri uzatma."),
    },
    "kenan": {
        "speakers": ["KENAN"],
        "direction": (
            "Bu bir Türk dizisi. Kenan Bey altmışlarında, zengin, yorgun, tok ve derin sesli bir adam. Doğal İstanbul "
            "Türkçesiyle, dizi oyunculuğuyla oku, asla fısıldama. Şafakta iskelede, yıllar önce kaybettiği sevdiği "
            "kadını anlatıyor: alçak, yorgun, hüzünlü; son cümlede sesi kırılıyor."),
    },
    "kaan": {
        "speakers": ["KAAN"],
        "direction": (
            "Bu bir Türk dizisi. Kaan yirmilerinde, iyi kalpli bir genç adam. Gece yarısı mutfakta, eli kesilmiş genç "
            "bir kadınla konuşuyor: yumuşak, sıcak, endişeli ama kararlı. Doğal İstanbul Türkçesi, asla fısıldama."),
    },
    "selin": {
        "speakers": ["SELIN"],
        "direction": (
            "Bu bir Türk dizisi. Selin zengin, şımarık, burnu havada, kıskanç genç bir kadın. Doğal İstanbul "
            "Türkçesiyle oku, asla fısıldama. İlk cümlede kapı aralığından nişanlısını bir hizmetçiyle görüyor: alçak, "
            "zehirli, intikam yemini eder gibi. Sonra sabah kayınvalidesine öfkeyle bağırıyor, en sonda şaşkın."),
    },
}

ACTING = ("Robot gibi değil, gerçek bir Türk dizisi oyuncusu gibi oyna: duygu güçlü olsun, "
          "gerektiğinde bağırsın, gerektiğinde alçalsın. Normal konuşma hızında, akıcı oku, ağırdan alma. "
          "Köşeli parantez içindekiler sahne yönergesidir, onları sesli okuma.")

EMO = {
    "hook":      "[çarpıcı, dik, net, güçlü] Âşık olduğum adam ağabeyim olabilir. "
                 "[sert, öfkesini bastırarak] Ve bunu bilen tek kadın, bizi bilerek birbirimize itiyor.",
    "kovmam":    "[soğuk, sakin, küçümseyerek] Seni kovmayacağım. Kovarsam Kenan soru sorar.",
    "gozumun":   "[tehditkâr] Burada kalacaksın. Gözümün önünde.",
    "soylersem": "[dik, meydan okur gibi] Ya babama gerçeği söylersem?",
    "foto":      "[sakin, alaycı] Bu fotoğraf dün çekildi. Balat, mavi kapılı ev.",
    "tehdit":    "[alçak, ürkütücü, buz gibi] Yirmi iki yıl önce annene de aynısını söyledim: "
                 "Kenan'a bir daha görünürsen, yaşamazsın.",
    "sustu":     "[zafer kazanmış gibi, hafif gülümseyerek] Sustu. O yüzden hâlâ yaşıyor.",
    "saklanmis": "[şokta, sert bir nefesle] Annem ölmemişti, saklanmıştı. "
                 "[acıyla ama dik] O evde adımı söyleme demesinin sebebi buymuş.",
    "kesik":     "[sakin, yorgun] Sabah kırıkları toplarken elimi kesmiştim. Kimse fark etmemişti. "
                 "[yumuşayarak, şaşırmış] Biri hariç.",
    "kaniyor":   "[yumuşak, endişeli] Elin kanıyor. [sitemle, sıcak] Neden kimseye söylemedin?",
    "sormaz":    "[gururlu, başı dik, biraz acı] Hizmetçinin eli kanayınca kimse sormaz, Kaan Bey.",
    "soruyorum": "[yumuşak ama kararlı, sıcak] Ben soruyorum.",
    "kalbim":    "[heyecanlı, nefesi hızlanmış] Kalbim çok hızlı atıyordu. "
                 "[ciddi, korkuyla] Ama belki de bana yasak olan tek adama.",
    "demek":     "[alçak, zehirli, intikam yemini eder gibi] Demek öyle.",
    "iskele":    "[sakin, gergin] Ertesi sabah babam beni iskelede buldu. [yavaşça, duygulu] İlk kez yalnızdık.",
    "yaptirdim": "[alçak, yorgun, hatırlayarak] O bileziği yirmi iki yıl önce ben yaptırmıştım. "
                 "[hüzünle, sesi yumuşayarak] Sevdiğim bir kadına.",
    "neoldu":    "[nefesini tutarak, dikkatli] Ne oldu ona, efendim?",
    "oldu":      "[sesi kırılarak, acıyla] Öldü dediler.",
    "olmedi":    "[cesaretini toplayarak, hızlı] Ölmedi, efendim. O kadın benim...",
    "tekle":     "[korkuyla tekleyerek] Benim...",
    "konu":      "[hemen toparlanarak] Çayınız soğumuş, efendim. Hemen yenisini getireyim.",
    "pencere":   "[acıyla ama net] Gerçeği söyleyemedim. Annemin hayatı, o pencereden bakan kadının elindeydi.",
    "bak":       "[öfkeyle, yüksek sesle] Anneciğim, şuna bak! [bağırarak, aşağılayarak] Nişanlım, gece yarısı "
                 "hizmetçiyle!",
    "kovacak":   "[bağırarak, emreder gibi] Bu kızı bugün kovacaksınız!",
    "kovmayiz":  "[buz gibi sakin, kısa] Kovmayacağız.",
    "ne":        "[şaşkın, inanamayarak] Ne?",
    "yaklassin": "[sinsi bir gülümsemeyle] Bırak yakınlaşsınlar. Sonu, benim için çok güzel olacak.",
}
