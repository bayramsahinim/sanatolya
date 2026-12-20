"""Kimse Bilmeyecek, 3. Bölüm (story: output/kimse_bilmeyecek_3/hikaye.txt).

One line, told only through Zehra's eyes, each scene the result of the one before, and every link SAID by a
character, never left for the viewer to work out (the user: "connect everything, tell it very simply"):
the call (a man answers: "Nermin Hanım'ın selamı var") -> the kitchen (Nermin: "I sent him"; her condition: tea to
my son's room, close the door; her aim: Kenan will see you together) -> Kaan's room -> the door: Nermin found the
photo in Zehra's room and brought Kenan; Kenan names Nazlı as the woman he loved and asks the question.
The first cut ran Kenan's study and the cemetery in parallel; the user found it confusing, so they wait for ep. 4.

Each line: (id, speaker, text, pause after in seconds). "ZEHRA_IC" = Zehra's inner voice.
"""

TITLE = "Kimse Bilmeyecek · 3. Bölüm"
EPISODE = 3

LINES = [
    ("hook",      "ZEHRA_IC", "O gece annemi aradım. Telefonu annem açmadı. Bir adam açtı.", 0.9),
    # -- the attic servant's room, night
    ("dinle",     "ZEHRA",    "Anne, beni dinle! Nermin Hanım seni buldu. Hemen evden çık.", 0.6),
    ("uyuyor",    "ADAM",     "Annen uyuyor. Nermin Hanım'ın selamı var.", 1.3),   # the line goes dead
    ("yolladi",   "ZEHRA_IC", "Nermin Hanım annemin evine adam yollamıştı.", 1.0),
    # -- the kitchen, the next morning
    ("sabah",     "ZEHRA_IC", "Sabah, Nermin Hanım beni mutfakta bekliyordu.", 0.7),
    ("yolladim",  "NERMIN",   "Annenin evine o adamı ben yolladım. Annen şimdilik iyi.", 0.8),
    ("cay",       "NERMIN",   "Annenin iyi kalmasını istiyorsan, bu akşam oğlumun odasına çay götüreceksin. "
                              "Ve kapıyı kapatacaksın.", 0.6),
    ("neden",     "ZEHRA",    "Neden? Ne istiyorsunuz benden?", 0.6),
    ("gorecek",   "NERMIN",   "Kenan sizi o odada birlikte görecek. Gerisini ben hallederim.", 0.9),
    ("anladim",   "ZEHRA_IC", "Babamın beni Kaan'la görmesini istiyordu.", 1.0),
    # -- Kaan's room, night (final)
    ("kopru3",    "ZEHRA_IC", "Akşam, annem için o odaya girdim ve kapıyı kapattım.", 0.8),
    ("nisan",     "KAAN",     "Selin'le konuştum. Nişanı bozacağım.", 0.6),
    ("yapmayin",  "ZEHRA",    "Yapmayın, Kaan Bey. Bu yanlış.", 0.6),
    ("yanlis",    "KAAN",     "Neden yanlış olsun?", 0.8),
    ("agabey",    "ZEHRA_IC", "Çünkü sen belki de benim ağabeyimsin. Ve bunu sana söyleyemem.", 1.3),  # the door opens
    ("odasindan", "NERMIN",   "Bu fotoğraf o kızın odasından çıktı, Kenan. Nazlı'nın kızı… oğlunun "
                              "odasında.", 0.8),
    ("sevdigim",  "KENAN",    "Nazlı… Yirmi iki yıl önce sevdiğim kadın.", 0.8),
    ("kizi",      "KENAN",    "Zehra… Sen Nazlı'nın kızı mısın?", 0.0),
]

# same cast and voices as ep. 1 and ep. 2; the man on the phone is new
VOICES = {"ZEHRA": "Kore", "NERMIN": "Gacrux", "KENAN": "Charon", "KAAN": "Achird", "SELIN": "Laomedeia",
          "ADAM": "Algenib"}

_ZEHRA = ("Bu bir Türk dizisi. Zehra 22 yaşında, fakir ama gururlu, güçlü ve zeki bir genç kadın; konakta "
          "hizmetçi. Asla mızmızlanmaz: acısını içine atar, sesi dik ve net. Doğal İstanbul Türkçesiyle, "
          "profesyonel bir dizi oyuncusu gibi, normal konuşma hızında ve akıcı oku. İç sesi yakın ve samimi ama "
          "net ve duyulur, fısıltı değil. Cümleler arasında uzun sessizlik bırakma.")

TAKES = {
    # first takes, still used for the lines that did not change (yapmayin; nisan, yanlis)
    "zehra": {"speakers": ["ZEHRA", "ZEHRA_IC"], "direction": _ZEHRA},
    "kaan": {"speakers": ["KAAN"], "direction": ""},
    # the rewrite: every link said out loud
    "zehra_c": {
        "speakers": ["ZEHRA", "ZEHRA_IC"],
        "direction": _ZEHRA + (
            " Bu bölümde: gece annesini arıyor, telefonu yabancı bir adam açıyor; sabah annesini tehdit eden kadın "
            "ona şart koşuyor; akşam yasak olduğunu bildiği adamın odasında kapıyı kapatıyor. İç ses cümleleri "
            "hikâyeyi anlatan köprüler: sakin, net, anlaşılır."),
    },
    "nermin_c": {
        "speakers": ["NERMIN"],
        "direction": (
            "Bu bir Türk dizisi. Nermin Hanım zengin, kibirli, soğukkanlı, manipülatif bir yalı hanımefendisi. "
            "Doğal İstanbul Türkçesiyle, alçak, kontrollü, buz gibi sakin bir sesle oku; asla fısıldama, asla "
            "bağırma. Önce sabah mutfakta hizmetçi kızı tehdit edip ona şart koşuyor: emir verir gibi, hafif "
            "gülümseyerek. Son cümlede akşam bir odanın kapısında kocasına konuşuyor: zafer kazanmış gibi, "
            "sakin ve zehirli. Normal konuşma hızında, kelimeleri uzatma."),
    },
    "adam_c": {
        "speakers": ["ADAM"],
        "direction": (
            "Bu bir Türk dizisi. Kırklarında, yabancı, tehlikeli bir adam; gece başkasının evinde, başkasının "
            "telefonunu açıyor. Doğal İstanbul Türkçesiyle, çok sakin, kibar ama ürkütücü, acele etmeden oku; "
            "asla fısıldama, asla bağırma."),
    },
    "kenan_c": {
        "speakers": ["KENAN"],
        "direction": (
            "Bu bir Türk dizisi. Kenan Bey altmışlarında, zengin, yorgun, tok ve derin sesli, ağırbaşlı bir adam; "
            "duygularını bastırır. Doğal İstanbul Türkçesiyle, dizi oyunculuğuyla oku, asla fısıldama. Oğlunun "
            "odasının kapısında, elinde yirmi iki yıl önce sevdiği ve öldü sandığı kadının fotoğrafı var; karşısında "
            "o kadının kızı olabilecek genç hizmetçi duruyor. Önce fotoğrafa bakarak alçak ve kırık, sonra sesi "
            "titreyerek, cevabından korktuğu soruyu soruyor."),
    },
}

ACTING = ("Robot gibi değil, gerçek bir Türk dizisi oyuncusu gibi oyna: duygu güçlü olsun ama abartısız. "
          "Normal konuşma hızında, akıcı oku. Köşeli parantez içindekiler sahne yönergesidir, onları sesli okuma.")

EMO = {
    "hook":      "[çarpıcı, net, iç ses] O gece annemi aradım. Telefonu annem açmadı. [kısa duraksama, alçak] "
                 "Bir adam açtı.",
    "dinle":     "[hızlı, korkmuş ama dik, telefonda] Anne, beni dinle! Nermin Hanım seni buldu. Hemen evden çık.",
    "yolladi":   "[şokta, alçak, iç ses] Nermin Hanım annemin evine adam yollamıştı.",
    "sabah":     "[tedirgin, net, iç ses] Sabah, Nermin Hanım beni mutfakta bekliyordu.",
    "neden":     "[dik, korkusunu bastırarak] Neden? Ne istiyorsunuz benden?",
    "anladim":   "[yavaş yavaş anlayarak, acı, iç ses] Babamın beni Kaan'la görmesini istiyordu.",
    "kopru3":    "[alçak, kararlı, iç ses] Akşam, annem için o odaya girdim ve kapıyı kapattım.",
    "agabey":    "[acıyla, iç ses, yakın] Çünkü sen belki de benim ağabeyimsin. [kısa duraksama] Ve bunu sana "
                 "söyleyemem.",
    "uyuyor":    "[telefonda, çok sakin, kibar ama ürkütücü] Annen uyuyor. [kısa duraksama] Nermin Hanım'ın "
                 "selamı var.",
    "yolladim":  "[buz gibi sakin, hafif gülümseyerek] Annenin evine o adamı ben yolladım. [kısa duraksama] "
                 "Annen şimdilik iyi.",
    "cay":       "[emir verir gibi, sakin] Annenin iyi kalmasını istiyorsan, bu akşam oğlumun odasına çay "
                 "götüreceksin. Ve kapıyı kapatacaksın.",
    "gorecek":   "[soğuk, net] Kenan sizi o odada birlikte görecek. Gerisini ben hallederim.",
    "odasindan": "[akşam, kapıda, kocasına, zafer kazanmış gibi sakin ve zehirli] Bu fotoğraf o kızın odasından "
                 "çıktı, Kenan. Gördün mü? [kısa duraksama] Nazlı'nın kızı… oğlunun odasında.",
    "sevdigim":  "[fotoğrafa bakarak, alçak, kırık] Nazlı… [kısa duraksama] Yirmi iki yıl önce sevdiğim kadın.",
    "kizi":      "[sesi titreyerek] Zehra… [kısa duraksama] Sen Nazlı'nın kızı mısın?",
}
