"""Kimse Bilmeyecek, 3. Bölüm: "Mezar" (story: output/kimse_bilmeyecek_3/hikaye.txt).

One line, told only through Zehra's eyes, each scene the result of the one before: the call (a stranger answers) ->
the kitchen (the stranger was Nermin's man; her order) -> Kaan's room (the trap) -> Kenan at the door. The first cut
also ran Kenan's study and the cemetery in parallel; the user found it confusing ("too many transitions, the story
must run on one line"), so those scenes wait for ep. 4. Hook first, about 60 s.

Each line: (id, speaker, text, pause after in seconds). "ZEHRA_IC" = Zehra's inner voice.
"""

TITLE = "Kimse Bilmeyecek · 3. Bölüm"
EPISODE = 3

LINES = [
    ("hook",      "ZEHRA_IC", "O gece annemi aradım. Telefonu annem açmadı.", 0.9),
    # -- the attic servant's room, night
    ("dinle",     "ZEHRA",    "Anne, beni dinle. O kadın seni buldu. Hemen oradan git.", 0.6),
    ("uyuyor",    "ADAM",     "Nazlı Hanım uyuyor. Kimi aramıştınız?", 1.3),      # the line goes dead
    ("yabanci",   "ZEHRA_IC", "Annemin evinde bir yabancı vardı. Ve artık benim sesimi biliyordu.", 1.0),
    # -- the kitchen, the next morning: the man on the phone was hers
    ("sabah",     "ZEHRA_IC", "Sabah, Nermin Hanım beni mutfakta bekliyordu.", 0.7),
    ("simdilik",  "NERMIN",   "Annen iyi. Şimdilik.", 0.9),                        # the photo on her phone
    ("cay",       "NERMIN",   "Bu akşam Kaan'ın çayını sen götüreceksin. Ve kapıyı kapatacaksın.", 0.6),
    ("neden",     "ZEHRA",    "Neden?", 1.0),                                      # she does not answer
    ("anladim",   "ZEHRA_IC", "O an anladım. Bizi birbirimize itiyordu… herkes görsün diye.", 1.0),
    # -- Kaan's room, night (final)
    ("kopru3",    "ZEHRA_IC", "Akşam olunca, o kapıyı kapattım.", 0.8),
    ("nisan",     "KAAN",     "Selin'le konuştum. Nişanı bozacağım.", 0.6),
    ("yapmayin",  "ZEHRA",    "Yapmayın, Kaan Bey. Bu yanlış.", 0.6),
    ("yanlis",    "KAAN",     "Neden yanlış olsun?", 0.8),
    ("agabey",    "ZEHRA_IC", "Çünkü belki de ağabeyimsin.", 1.6),                 # the door opens
    ("nazli",     "KENAN",    "Zehra… Annenin adı Nazlı mı?", 0.0),
]

# same cast and voices as ep. 1 and ep. 2; the man on the phone is new
VOICES = {"ZEHRA": "Kore", "NERMIN": "Gacrux", "KENAN": "Charon", "KAAN": "Achird", "SELIN": "Laomedeia",
          "ADAM": "Algenib"}

_ZEHRA = ("Bu bir Türk dizisi. Zehra 22 yaşında, fakir ama gururlu, güçlü ve zeki bir genç kadın; konakta "
          "hizmetçi. Asla mızmızlanmaz: acısını içine atar, sesi dik ve net. Doğal İstanbul Türkçesiyle, "
          "profesyonel bir dizi oyuncusu gibi, normal konuşma hızında ve akıcı oku. İç sesi yakın ve samimi ama "
          "net ve duyulur, fısıltı değil. Cümleler arasında uzun sessizlik bırakma.")

TAKES = {
    "zehra": {
        "speakers": ["ZEHRA", "ZEHRA_IC"],
        "direction": _ZEHRA + (
            " Bu bölümde: gece annesini arıyor, telefonu yabancı bir adam açıyor; sabah annesini tehdit eden kadının "
            "tuzağını anlıyor; akşam yasak olduğunu bildiği adamın odasında kapıyı kapatıyor. İç ses cümleleri "
            "hikâyeyi anlatan köprüler: sakin, net, merak uyandıran."),
    },
    "nermin": {
        "speakers": ["NERMIN"],
        "direction": (
            "Bu bir Türk dizisi. Nermin Hanım zengin, kibirli, soğukkanlı, manipülatif bir yalı hanımefendisi. "
            "Doğal İstanbul Türkçesiyle, alçak, kontrollü, buz gibi sakin bir sesle oku; asla fısıldama, asla "
            "bağırma. Sabah mutfakta hizmetçi kızı tezgâha sıkıştırmış, telefonunda kızın annesinin fotoğrafını "
            "gösteriyor; tehdidi gülümseyerek, emir verir gibi söylüyor. Normal konuşma hızında, kelimeleri uzatma."),
    },
    "kenan": {
        "speakers": ["KENAN"],
        "direction": (
            "Bu bir Türk dizisi. Kenan Bey altmışlarında, zengin, yorgun, tok ve derin sesli, ağırbaşlı bir adam; "
            "duygularını bastırır. Doğal İstanbul Türkçesiyle, dizi oyunculuğuyla oku, asla fısıldama. Önce gece "
            "telefonda eski çalışanına sert ve kararlı; sonra mezarlıkta boş toprağın başında, yirmi iki yıldır "
            "öldü sandığı kadının yaşadığını anlarken kırık ve alçak; en sonda kapıda, sesi titreyerek, cevabından "
            "korktuğu bir soruyu soruyor."),
    },
    "kaan": {
        "speakers": ["KAAN"],
        "direction": (
            "Bu bir Türk dizisi. Kaan yirmilerinin sonunda, yakışıklı, kibar ama kararlı bir genç adam. Doğal "
            "İstanbul Türkçesiyle, dizi oyunculuğuyla oku, asla fısıldama. Gece odasında, sevdiği hizmetçi kıza "
            "nişanını bozacağını söylüyor: yumuşak, sıcak, alçak sesle, kararından emin."),
    },
    "zehra_b": {   # the bridge into the kitchen, added when the episode went to one line
        "speakers": ["ZEHRA", "ZEHRA_IC"],
        "direction": _ZEHRA + (
            " Bu, bölümün köprü cümlesi: Zehra'nın iç sesi, izleyiciyi gece sahnesinden ertesi sabaha taşıyor. "
            "Sakin, net, tedirgin, merak uyandıran; fısıltı değil."),
    },
    "adam": {
        "speakers": ["ADAM"],
        "direction": (
            "Bu bir Türk dizisi. Kırklarında, yabancı, tehlikeli bir adam; gece başkasının evinde, başkasının "
            "telefonunu açıyor. Doğal İstanbul Türkçesiyle, çok sakin, kibar ama ürkütücü, acele etmeden oku; "
            "asla fısıldama, asla bağırma."),
    },
}

ACTING = ("Robot gibi değil, gerçek bir Türk dizisi oyuncusu gibi oyna: duygu güçlü olsun ama abartısız. "
          "Normal konuşma hızında, akıcı oku. Köşeli parantez içindekiler sahne yönergesidir, onları sesli okuma.")

EMO = {
    "hook":     "[çarpıcı, net, iç ses] O gece annemi aradım. [kısa duraksama, alçak] Telefonu annem açmadı.",
    "dinle":    "[hızlı, korkmuş ama dik, telefonda] Anne, beni dinle. O kadın seni buldu. Hemen oradan git.",
    "yabanci":  "[şokta, alçak, iç ses] Annemin evinde bir yabancı vardı. [kısa duraksama] Ve artık benim sesimi "
                "biliyordu.",
    "kopru1":   "[sakin, merak uyandıran, iç ses] O gece uyumayan tek kişi ben değildim.",
    "neden":    "[dik, korkusunu bastırarak] Neden?",
    "anladim":  "[yavaş yavaş anlayarak, iç ses] O an anladım. Bizi birbirimize itiyordu… [kısa duraksama, acı] "
                "herkes görsün diye.",
    "sabah":    "[tedirgin, net, iç ses] Sabah, Nermin Hanım beni mutfakta bekliyordu.",
    "kopru3":   "[alçak, kararlı, iç ses] Akşam olunca, o kapıyı kapattım.",
    "yapmayin": "[titrek ama net, kendini tutarak] Yapmayın, Kaan Bey. Bu yanlış.",
    "agabey":   "[acıyla, iç ses, yakın] Çünkü belki de ağabeyimsin.",
    "simdilik": "[buz gibi sakin, hafif gülümseyerek] Annen iyi. [kısa duraksama] Şimdilik.",
    "cay":      "[emir verir gibi, sakin] Bu akşam Kaan'ın çayını sen götüreceksin. Ve kapıyı kapatacaksın.",
    "kapat":    "[soğuk, kısa] Gerisini düşünme. Sadece kapıyı kapat.",
    "riza":     "[gece, telefonda, alçak, sert ve kararlı] Rıza, yirmi iki yıl önce bana onun öldüğünü sen söyledin.",
    "mezar":    "[emir, ağır] Yarın sabah beni mezarına götüreceksin.",
    "yatmiyor": "[mezarlıkta, alçak, inanamayarak] Burada kimse yatmıyor… [kısa duraksama] değil mi Rıza?",
    "yasiyor":  "[kırık, nefesi kesilerek, alçak ama duyulur] Yaşıyor.",
    "nazli":    "[kapıda, sesi titreyerek] Zehra… [kısa duraksama] Annenin adı Nazlı mı?",
    "nisan":    "[yumuşak, sıcak, kararlı] Selin'le konuştum. Nişanı bozacağım.",
    "yanlis":   "[alçak, yaklaşarak] Neden yanlış olsun?",
    "uyuyor":   "[telefonda, çok sakin, kibar ama ürkütücü] Nazlı Hanım uyuyor. [kısa duraksama] Kimi aramıştınız?",
}
