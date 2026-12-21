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
    ("uyuyor",    "ADAM",     "Annen uyuyor.", 1.0),                                # the line goes dead
    ("aglama",    "ZEHRA",    "Alo? Alo! Anne… Anneme ne oldu?", 1.0),             # crying
    # -- the kitchen, the next morning
    ("sabah",     "ZEHRA_IC", "Sabah, Nermin Hanım beni mutfakta bekliyordu.", 0.7),
    ("yolladim",  "NERMIN",   "Ağlama. Annenin evine o adamı ben yolladım.", 0.7),
    ("bak",       "NERMIN",   "Bak. Annen şimdilik iyi.", 0.8),                       # she shows the phone
    ("cay",       "NERMIN",   "Annenin iyi kalmasını istiyorsan, bu akşam oğlumun odasına çay götüreceksin. "
                              "Ve kapıyı kapatacaksın.", 0.6),
    ("neden",     "ZEHRA",    "Neden? Ne istiyorsunuz benden?", 0.6),
    ("gorecek",   "NERMIN",   "Kenan sizi o odada birlikte görecek. Gerisini ben hallederim.", 0.9),
    ("anladim",   "ZEHRA_IC", "Babamın beni Kaan'la görmesini istiyordu.", 1.0),
    # -- Kaan's room, night (final)
    # -- the corridor, evening: the walk to his door (rev. 3: the user asked for her fear on the way, "gerçeklik kat")
    ("yuruyus",   "ZEHRA_IC", "Akşam, çay tepsisiyle Kaan'ın odasına yürüdüm. Ellerim titriyordu.", 0.7),
    ("yaparsa",   "ZEHRA_IC", "Ya bana yaklaşırsa? Ya bana bir şey yaparsa?", 0.6),
    ("zorunda",   "ZEHRA_IC", "O zaman ona gerçeği söylemek zorunda kalırım.", 0.6),
    ("umarim",    "ZEHRA_IC", "Umarım yaklaşmaz… Annem için bu kapıyı kapatmak zorundayım.", 0.7),
    ("kapattim",  "ZEHRA_IC", "Odaya girdim. Ve kapıyı kapattım.", 0.8),
    ("nisan",     "KAAN",     "Selin'le konuştum. Nişanı bozacağım.", 0.6),
    ("yapmayin",  "ZEHRA",    "Yapmayın, Kaan Bey. Bu yanlış.", 0.6),
    ("seviyorum", "KAAN",     "Neden yanlış olsun? Ben seni seviyorum, Zehra.", 0.8),   # he comes close
    ("agabey",    "ZEHRA",    "Çünkü sen benim ağabeyim olabilirsin!", 0.7),
    ("ne",        "KAAN",     "Ne?!", 0.0),
]

# same cast and voices as ep. 1 and ep. 2; the man on the phone is new
VOICES = {"ZEHRA": "Kore", "NERMIN": "Gacrux", "KENAN": "Charon", "KAAN": "Achird", "SELIN": "Laomedeia",
          "ADAM": "Algenib"}

_ZEHRA = ("Bu bir Türk dizisi. Zehra 22 yaşında, fakir ama gururlu, güçlü ve zeki bir genç kadın; konakta "
          "hizmetçi. Asla mızmızlanmaz: acısını içine atar, sesi dik ve net. Doğal İstanbul Türkçesiyle, "
          "profesyonel bir dizi oyuncusu gibi, normal konuşma hızında ve akıcı oku. İç sesi yakın ve samimi ama "
          "net ve duyulur, fısıltı değil. Cümleler arasında uzun sessizlik bırakma.")

TAKES = {
    # rev. 2 (the user's notes on the one-line cut): she cries after the call, Nermin corners her in the
    # morning, and the episode ends on Zehra saying it out loud and Kaan's shock; Kenan's door scene waits for ep. 4
    "zehra_d": {
        "speakers": ["ZEHRA"],
        "direction": _ZEHRA + (
            " Bu take'te üç an var. Önce gece telefonda: annesinin evinde yabancı bir adam telefonu açmış, "
            "hat kapanmış; Zehra panikle, gözyaşlarıyla, sesi kırılarak annesini soruyor; burada gerçekten ağlıyor. "
            "Sonra akşam, sevdiği ama yasak olan adamın odasında onu durdurmaya çalışıyor: titrek ama dik. "
            "En sonda artık dayanamıyor ve gerçeği yüzüne haykırıyor: gözyaşları içinde, sesi yükselerek."),
    },
    "zehra_e": {
        "speakers": ["ZEHRA", "ZEHRA_IC"],
        "direction": _ZEHRA + (
            " Bu take tamamen iç ses: akşam, elinde çay tepsisiyle, yasak olduğunu bildiği ve belki de ağabeyi olan "
            "adamın odasına yürüyor; annesini kurtarmak için kapıyı kapatmak zorunda. Gergin, korkmuş, nefesi sık; "
            "kendi kendine düşünüyor, sorular gerçek bir korkuyla soruluyor. Yakın, samimi, net ve duyulur; fısıltı "
            "değil. Son cümlede kararını vermiş, sakin ve ağır."),
    },
    "nermin_d": {
        "speakers": ["NERMIN"],
        "direction": (
            "Bu bir Türk dizisi. Nermin Hanım zengin, kibirli, soğukkanlı, manipülatif bir yalı hanımefendisi. "
            "Doğal İstanbul Türkçesiyle, alçak, kontrollü, buz gibi sakin bir sesle oku; asla fısıldama, asla "
            "bağırma. Sabah mutfakta, bütün gece ağlamış hizmetçi kızı köşeye sıkıştırıyor: önce sert ve kısa "
            "\"Ağlama.\", sonra hafif gülümseyerek itiraf ediyor; sonra telefonunu gösterip tehdit ediyor. "
            "Normal konuşma hızında, kelimeleri uzatma."),
    },
    "kaan_d": {
        "speakers": ["KAAN"],
        "direction": (
            "Bu bir Türk dizisi. Kaan yirmili yaşlarının sonunda, yalının oğlu; sıcak, kararlı, aşık bir genç adam. "
            "Doğal İstanbul Türkçesiyle, dizi oyunculuğuyla oku, asla fısıldama. Gece odasında, hizmetçi kıza "
            "nişanını bozacağını söylüyor: kararlı ve heyecanlı. Sonra ona yaklaşıp yumuşak, içten bir sesle "
            "sevdiğini söylüyor. En sonda kızın söylediği şeyle şok oluyor ve \"Ne?!\" diye bağırıyor: yüksek, "
            "nefesi kesilmiş, inanamayarak."),
    },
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
    "yuruyus":   "[gergin, alçak, iç ses] Akşam, çay tepsisiyle Kaan'ın odasına yürüdüm. [kısa duraksama] Ellerim "
                 "titriyordu.",
    "yaparsa":   "[korkuyla, nefesi sıklaşarak, iç ses] Ya bana yaklaşırsa? [kısa duraksama] Ya bana bir şey yaparsa?",
    "zorunda":   "[panikle, kendi kendine, iç ses] O zaman ona gerçeği söylemek zorunda kalırım.",
    "umarim":    "[kendini sakinleştirmeye çalışarak, iç ses] Umarım yaklaşmaz… [kısa duraksama, kararlı] Annem için bu "
                 "kapıyı kapatmak zorundayım.",
    "kapattim":  "[sakin ve ağır, iç ses] Odaya girdim. [kısa duraksama] Ve kapıyı kapattım.",
    "aglama":    "[panikle, ağlayarak, sesi kırılarak, telefonda] Alo? Alo! [hıçkırarak] Anne… Anneme ne oldu?",
    "yapmayin":  "[titrek ama dik] Yapmayın, Kaan Bey. Bu yanlış.",
    "agabey":    "[dayanamayıp, gözyaşları içinde, sesi yükselerek haykırır] Çünkü sen benim ağabeyim olabilirsin!",
    "bak":       "[telefonunu göstererek, tehditkâr, sakin] Bak. [kısa duraksama] Annen şimdilik iyi.",
    "nisan":     "[kararlı, heyecanlı] Selin'le konuştum. Nişanı bozacağım.",
    "seviyorum": "[yaklaşarak, yumuşak, içten] Neden yanlış olsun? [kısa duraksama] Ben seni seviyorum, Zehra.",
    "ne":        "[şok olmuş, yüksek sesle bağırır, nefesi kesilmiş] Ne?!",
    "hook":      "[çarpıcı, net, iç ses] O gece annemi aradım. Telefonu annem açmadı. [kısa duraksama, alçak] "
                 "Bir adam açtı.",
    "dinle":     "[hızlı, korkmuş ama dik, telefonda] Anne, beni dinle! Nermin Hanım seni buldu. Hemen evden çık.",
    "sabah":     "[tedirgin, net, iç ses] Sabah, Nermin Hanım beni mutfakta bekliyordu.",
    "neden":     "[dik, korkusunu bastırarak] Neden? Ne istiyorsunuz benden?",
    "anladim":   "[yavaş yavaş anlayarak, acı, iç ses] Babamın beni Kaan'la görmesini istiyordu.",
    "uyuyor":    "[telefonda, çok sakin, kibar ama ürkütücü] Annen uyuyor.",
    "yolladim":  "[sert ve kısa] Ağlama. [kısa duraksama, buz gibi sakin, hafif gülümseyerek] Annenin evine o "
                 "adamı ben yolladım.",
    "cay":       "[emir verir gibi, sakin] Annenin iyi kalmasını istiyorsan, bu akşam oğlumun odasına çay "
                 "götüreceksin. Ve kapıyı kapatacaksın.",
    "gorecek":   "[soğuk, net] Kenan sizi o odada birlikte görecek. Gerisini ben hallederim.",
}
