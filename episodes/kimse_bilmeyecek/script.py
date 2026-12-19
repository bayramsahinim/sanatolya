"""Kimse Bilmeyecek, 1. Bölüm: "Pazar Kahvaltısı" (Turkish drama series for Instagram, ~1:40).

Zehra (22) works as a maid in the Bosphorus yalı of Kenan Bey, her father, who doesn't know her. Her mother Nazlı
was thrown out of this house 22 years ago, pregnant, by Kenan's wife Nermin (the villain). Kaan, the son, is engaged
to the rich, spoiled Selin; Zehra fears he may be her half-brother. Fikriye is the old cook. Episode = one Sunday
breakfast, real time; ends on Nermin revealing she knew who Zehra was all along.

Each line: (id, speaker, text, pause after in seconds). "ZEHRA_IC" = Zehra's inner voice (same voice, intimate).
"""

TITLE = "Kimse Bilmeyecek · 1. Bölüm"

LINES = [
    ("hook",    "ZEHRA_IC", "Babam beni tanımıyor. Ben ona her sabah çay taşıyorum.", 0.35),
    ("acik",    "KENAN",    "Zehra kızım, açık olsun.", 0.3),
    ("anne",    "ZEHRA_IC", "Biliyorum. Annem hep söylerdi: baban çayı açık içer.", 0.4),
    ("neden",   "ZEHRA_IC", "Bu eve tek bir şeyi öğrenmek için girdim. Babam, anneme yapılanları biliyor muydu?",
     4.4),   # title sequence: the camera comes off the water onto the yalı, the title fades in
    ("gecmis",  "ZEHRA_IC", "Yirmi iki yıl önce annem de bu evde hizmetçiydi. Hamile olduğunu söyledi. "
                            "Ertesi sabah, bavuluyla kapının önündeydi.", 0.35),
    ("kapi",    "ZEHRA_IC", "Kapıyı arkasından kapatan kadın, şimdi karşımda oturuyor.", 0.6),
    ("servis",  "ZEHRA_IC", "Çayını önüne koydum. Gözü, bileğime takıldı.", 0.3),     # how Nermin sees the bracelet
    ("bilezik", "NERMIN",   "Senin kolunda bu bileziğin ne işi var? Kimden çaldın bunu?", 0.35),
    ("klasik",  "SELIN",    "Anneciğim, bir de buna güvenip eve aldınız.", 0.5),
    ("gurur",   "ZEHRA",    "Ben kimseden bir şey çalmadım, hanımefendi. Bu bileziği bana annem verdi.", 0.45),
    ("kural",   "NERMIN",   "Çıkar şunu. Hemen!", 0.25),
    ("yeter",   "KAAN",     "Anne, yeter!", 0.25),
    ("askim",   "SELIN",    "Aşkım? Hizmetçiyi mi savunuyorsun şimdi?", 1.0),            # Selin drops her glass
    ("dusur",   "SELIN",    "Ay, elimden kaydı. Toplasana şunu.", 0.5),
    ("yaklas",  "ZEHRA_IC", "Bana ilk kez biri sahip çıkmıştı. Üstelik o kişi, ağabeyim olabilirdi.", 0.7),
    ("benzer",  "FIKRIYE",  "Ağlama kuzum. Sen birine öyle benziyorsun ki. Nazlı'ya. Allah rahmet eylesin.", 0.5),
    ("yasiyor", "ZEHRA_IC", "Rahmetli mi? Ama annem yaşıyor. Bu evde herkes onu ölü sanıyor.", 0.8),
    ("donus",   "ZEHRA_IC", "Salona döndüğümde babam da gelmişti. Nermin Hanım, bileziği önüne bıraktı.", 0.3),
    ("nereden", "KENAN",    "Bu bilezik. Bu nereden çıktı?", 0.3),
    ("kolundan", "NERMIN",  "Hizmetçinin kolundan. Annesi vermiş.", 0.4),
    ("adi",     "KENAN",    "Kızım, annenin adı ne?", 0.7),
    ("nazli",   "NAZLI",    "Ne olursa olsun, o evde benim adımı söyleme.", 0.6),      # the mother's voice, memory
    ("ayse",    "ZEHRA",    "Ayşe.", 0.6),
    ("korku",   "ZEHRA_IC", "Babam bana bakmadı. Karısına baktı. Korkuyla.", 2.5),   # bracelet back, night, corridor
    ("burada",  "NERMIN",   "Annen de yıllar önce tam burada durmuştu.", 0.45),
    ("tanima",  "ZEHRA",    "Siz... annemi nereden tanıyorsunuz?", 1.3),               # music cuts, silence
    ("kandir",  "NERMIN",   "Beni kandırabileceğini mi sandın?", 0.6),
    ("tanidim", "NERMIN",   "Seni bu eve adım attığın gün tanıdım.", 0.7),
    ("kizi",    "NERMIN",   "Nazlı'nın kızı.", 0.0),
]

# Gemini TTS voices (one take per speaker group). Multi-speaker takes carry two speakers.
VOICES = {"ZEHRA": "Kore", "NERMIN": "Gacrux", "KENAN": "Algenib", "KAAN": "Achird", "SELIN": "Laomedeia",
          "FIKRIYE": "Sulafat", "NAZLI": "Vindemiatrix"}

# per take: the speakers in it and how to read them (never whisper: the user's rule; quiet = low energy + pauses)
TAKES = {
    "zehra": {
        "speakers": ["ZEHRA", "ZEHRA_IC"],
        "direction": (
            "Bu bir Türk dizisi. Zehra 22 yaşında, fakir ama gururlu, güçlü ve zeki bir genç kadın. Kendi iç sesiyle "
            "anlatıyor, bazen yüksek sesle konuşuyor. Asla mızmızlanmaz, sızlanmaz, ağlamaz: acısını içine atar, "
            "sesi dik, net ve kararlı. Doğal İstanbul Türkçesiyle, profesyonel bir dizi oyuncusu gibi, normal konuşma "
            "hızında ve akıcı oku, ağırdan alma. İç sesi yakın ve samimi ama güçlü."),
    },
    "nermin": {
        "speakers": ["NERMIN"],
        "direction": (
            "Bu bir Türk dizisi. Nermin Hanım, zengin, kibirli, şirret, soğuk bir yalı hanımefendisi. Doğal İstanbul "
            "Türkçesiyle, ağır, tepeden bakan, alaycı ve zehirli bir sesle oku. Asla fısıldama. Hizmetçiyi "
            "aşağılarken sert ve yüksek sesle, emrederken keskin; kocasına cevap verirken buz gibi sakin. Koridordaki "
            "son repliklerde alçak, yavaş, sakin ama ürkütücü, hafif gülümseyerek ve tadını çıkararak; her cümleden "
            "sonra uzun duraklama."),
    },
    "kenan": {
        "speakers": ["KENAN"],
        "direction": (
            "Bu bir Türk dizisi. Kenan Bey altmışlarında, zengin, yorgun, tok ve derin sesli bir adam. Doğal İstanbul "
            "Türkçesiyle, dizi oyunculuğuyla oku, asla fısıldama. İlk cümlede sıcak ve rahat, sabah keyfinde. Sonra "
            "bir şey görüp şaşırıyor: sesi tedirgin, yavaş ve korkmuş, cümleler arasında duraklıyor."),
    },
    "fikriye": {
        "speakers": ["FIKRIYE"],
        "direction": (
            "Bu bir Türk dizisi. Fikriye abla altmışlarında, sıcak, şefkatli, anaç bir aşçı. Doğal İstanbul "
            "Türkçesiyle, yumuşak ama net sesle oku, asla fısıldama. Kelimeleri doğru ve açık telaffuz et. Genç bir "
            "kızı teselli ediyor, sonra eski birini hatırlayıp duygulanıyor, sesi hafif titriyor."),
    },
    "kaan": {
        "speakers": ["KAAN"],
        "direction": (
            "Bu bir Türk dizisi. Kaan yirmilerinde, iyi kalpli bir genç adam. Annesine sinirlenmiş; sert, yüksek "
            "sesle, öfkeyle ve kısa keserek konuşuyor. Doğal İstanbul Türkçesi, asla fısıldama."),
    },
    "selin": {
        "speakers": ["SELIN"],
        "direction": (
            "Bu bir Türk dizisi. Selin zengin, şımarık, burnu havada genç bir kadın. Doğal İstanbul Türkçesiyle, "
            "alaycı, küçümseyen, tatlı-zehirli bir tonla oku, asla fısıldama. İlk cümlede kayınvalidesine "
            "yaranmaya çalışan, iğneleyici. İkinci cümlede nişanlısına şaşırmış, kıskanç ve sitemkâr."),
    },
    "nazli": {
        "speakers": ["NAZLI"],
        "direction": (
            "Bu bir Türk dizisi. Nazlı kırklarında bir anne, kızına yıllar önce verdiği bir öğüdü söylüyor. Doğal "
            "İstanbul Türkçesiyle, sıcak ama ciddi ve endişeli, yavaş ve net. Asla fısıldama."),
    },
}

# Per-line acting cues (v3). Bracketed text is a stage direction for the TTS, it is not read aloud (checked with
# Whisper). The plain LINES text above stays the reference for alignment and subtitles.
ACTING = ("Robot gibi değil, gerçek bir Türk dizisi oyuncusu gibi oyna: duygu güçlü olsun, "
          "gerektiğinde bağırsın, gerektiğinde alçalsın. Normal konuşma hızında, akıcı oku, ağırdan alma. "
          "Köşeli parantez içindekiler sahne yönergesidir, onları sesli okuma.")
EMO = {
    "hook":    "[çok alçak, nefesli, sır verir gibi] Babam beni tanımıyor. [kararlı] Ben ona her sabah çay taşıyorum.",
    "acik":    "[sıcak, babacan, gülümseyerek] Zehra kızım, açık olsun.",
    "anne":    "[hafif buruk bir gülümsemeyle] Biliyorum. [sakin] Annem hep söylerdi: baban çayı açık içer.",
    "neden":   "[kararlı, sert] Bu eve tek bir şeyi öğrenmek için girdim. "
               "[öfkesini bastırarak, net] Babam, anneme yapılanları biliyor muydu?",
    "gecmis":  "[sakin, ciddi, öfkesini bastırarak] Yirmi iki yıl önce annem de bu evde hizmetçiydi. "
               "[soğuk] Hamile olduğunu söyledi. [sert, acı] Ertesi sabah, bavuluyla kapının önündeydi.",
    "kapi":    "[nefretle, alçak ve sert] Kapıyı arkasından kapatan kadın, şimdi karşımda oturuyor.",
    "servis":  "[sakin, dikkatli] Çayını önüne koydum. [gerilerek, yavaşça] Gözü, bileğime takıldı.",
    "bilezik": "[sert, yüksek sesle, aşağılayarak] Senin kolunda bu bileziğin ne işi var? "
               "[bağırarak, öfkeyle] Kimden çaldın bunu?",
    "klasik":  "[tatlı-zehirli, alaycı, iğneleyerek] Anneciğim, bir de buna güvenip eve aldınız.",
    "gurur":   "[başı dik, sakin ama keskin, gururla] Ben kimseden bir şey çalmadım, hanımefendi. "
               "[güçlü, net, meydan okur gibi] Bu bileziği bana annem verdi.",
    "kural":   "[buz gibi, emrederek] Çıkar şunu. [bağırarak] Hemen!",
    "yeter":   "[öfkeyle, yüksek sesle bağırarak, iki kelimeyi ayrı ayrı vurgulayarak] Anne! Yeter!",
    "askim":   "[şaşkın, kıskanç] Aşkım? [sitemle, sesi yükselerek] Hizmetçiyi mi savunuyorsun şimdi?",
    "dusur":   "[sahte bir masumiyetle, alaycı] Ay, elimden kaydı. [küçümseyerek, emreder gibi] Toplasana şunu.",
    "yaklas":  "[şaşırmış, sıcak] Bana ilk kez biri sahip çıkmıştı. "
               "[ciddi, endişeyle] Üstelik o kişi, ağabeyim olabilirdi.",
    "benzer":  "[şefkatle, teselli ederek, her harfi net söyleyerek] Ağlama, kuzum... [dalgın, hatırlayarak] Sen birine öyle benziyorsun ki. "
               "[sesi titreyerek, duygulanmış] Nazlı'ya. [iç çekerek] Allah rahmet eylesin.",
    "yasiyor": "[şaşkın, sert bir nefesle] Rahmetli mi? [kararlı] Ama annem yaşıyor. "
               "[ciddi, alçak] Bu evde herkes onu ölü sanıyor.",
    "nereden": "[donakalmış, sesi titreyerek] Bu bilezik. [korkuyla] Bu nereden çıktı?",
    "kolundan": "[soğuk, umursamaz, küçümseyerek] Hizmetçinin kolundan. Annesi vermiş.",
    "adi":     "[yavaş, yutkunarak, umutla ve korkuyla] Kızım, annenin adı ne?",
    "nazli":   "[sıcak ama endişeli, yalvarır gibi] Ne olursa olsun, o evde benim adımı söyleme.",
    "donus":   "[sakin, gergin] Salona döndüğümde babam da gelmişti. [yavaşça, ciddi] Nermin Hanım, bileziği önüne bıraktı.",
    "ayse":    "[kısa bir duraklamadan sonra, kendinden emin görünmeye çalışarak] Ayşe.",
    "korku":   "[gergin, dikkatli] Babam bana bakmadı. [yavaşça] Karısına baktı. [ciddi] Korkuyla.",
    "burada":  "[alçak, yavaş, sinsi bir gülümsemeyle] Annen de yıllar önce tam burada durmuştu.",
    "tanima":  "[gergin ama dik, sert] Siz... annemi nereden tanıyorsunuz?",
    "kandir":  "[sakin, alaycı, tehditkâr] Beni kandırabileceğini mi sandın?",
    "tanidim": "[yavaşça, her kelimenin tadını çıkararak] Seni bu eve adım attığın gün tanıdım.",
    "kizi":    "[çok alçak, ürkütücü, zafer kazanmış gibi] Nazlı'nın kızı.",
}
