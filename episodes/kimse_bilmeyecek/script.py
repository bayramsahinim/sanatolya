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
    ("anne",    "ZEHRA_IC", "Biliyorum. Annem hep söylerdi: baban çayı açık içer.", 1.2),   # title card
    ("gecmis",  "ZEHRA_IC", "Yirmi iki yıl önce annem de bu evde hizmetçiydi. Hamile olduğunu söyledi. "
                            "Ertesi sabah, bavuluyla kapının önündeydi.", 0.35),
    ("kapi",    "ZEHRA_IC", "Kapıyı arkasından kapatan kadın, şimdi karşımda oturuyor.", 0.45),
    ("bilezik", "NERMIN",   "Hizmetçi kısmının kolunda altın bilezik ne arıyor? Kimden çaldın bunu?", 0.3),
    ("klasik",  "SELIN",    "Hırsız hizmetçi. Ne kadar klasik.", 0.5),
    ("gurur",   "ZEHRA",    "Ben fakirim hanımefendi. Ama hırsız değilim. Bu bilezik annemden kaldı.", 0.45),
    ("kural",   "NERMIN",   "Bu evde benim kurallarım geçer.", 0.2),
    ("yeter",   "KAAN",     "Anne, yeter!", 0.2),
    ("askim",   "SELIN",    "Aşkım? Hizmetçiyi mi savunuyorsun şimdi?", 1.1),            # glass breaks
    ("yaklas",  "ZEHRA_IC", "Ona yaklaşmamalıyım. Çünkü nişanlı. Ve abim olabilir.", 0.6),
    ("benzer",  "FIKRIYE",  "Ağlama kuzum. Sen birine öyle benziyorsun ki. Nazlı'ya. Allah rahmet eylesin.", 0.5),
    ("yasiyor", "ZEHRA_IC", "Rahmetli. Annem yaşıyor. Ama bu evde herkes onu ölü sanıyor.", 0.7),
    ("nereden", "KENAN",    "Bu bilezik. Bu nereden çıktı?", 0.3),
    ("kolundan", "NERMIN",  "Hizmetçinin kolundan. Annesinden kalmış.", 0.35),
    ("adi",     "KENAN",    "Kızım, annenin adı ne?", 0.8),
    ("ayse",    "ZEHRA",    "Ayşe.", 0.6),
    ("korku",   "ZEHRA_IC", "Babam bana bakmadı. Karısına baktı. Korkuyla.", 0.9),
    ("koridor", "NERMIN",   "Annen de bu koridorda durmuştu. Aynı bilezikle. Sonunu biliyorsun, değil mi? "
                            "Nazlı'nın kızı.", 0.7),
    ("final",   "ZEHRA_IC", "Kimse bilmeyecek sanıyordum. Meğer ilk günden biliyormuş.", 0.0),
]

# Gemini TTS voices (one take per speaker group). Multi-speaker takes carry two speakers.
VOICES = {"ZEHRA": "Leda", "NERMIN": "Gacrux", "KENAN": "Charon", "KAAN": "Achird", "SELIN": "Laomedeia",
          "FIKRIYE": "Sulafat"}

# per take: the speakers in it and how to read them (never whisper: the user's rule; quiet = low energy + pauses)
TAKES = {
    "zehra": {
        "speakers": ["ZEHRA", "ZEHRA_IC"],
        "direction": (
            "Bu bir Türk dizisi. Genç bir kadın, Zehra, kendi iç sesiyle anlatıyor ve bazen yüksek sesle konuşuyor. "
            "Doğal İstanbul Türkçesiyle, duygulu, sinematik bir dizi oyunculuğuyla oku. Asla fısıldama, ses hep "
            "tam ve net olsun; sakin yerlerde yavaşla ve duraklamalar yap. İlk cümle gizemli ve kırgın. Annesini "
            "anlatırken hüzünlü ve özlemli. Ev sahibesine cevap verirken titrek ama gururlu, başı dik. Annesinin "
            "adını sorduklarında kısa ve yalan söyler gibi tereddütlü. Son cümlelerde şok ve korku."),
    },
    "nermin": {
        "speakers": ["NERMIN"],
        "direction": (
            "Bu bir Türk dizisi. Nermin Hanım, zengin, kibirli, şirret, soğuk bir yalı hanımefendisi. Doğal İstanbul "
            "Türkçesiyle, ağır, tepeden bakan, alaycı ve zehirli bir sesle oku. Asla fısıldama. Hizmetçiyi "
            "aşağılarken sert ve yüksek sesle; kocasına cevap verirken buz gibi sakin; son repliği yavaş, tehditkâr "
            "ve tadını çıkararak, her cümlede kısa duraklamalarla."),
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
            "Türkçesiyle, yumuşak ama net sesle oku, asla fısıldama. Genç bir kızı teselli ediyor, sonra eski birini "
            "hatırlayıp duygulanıyor, sesi hafif titriyor."),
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
            "alaycı, küçümseyen, tatlı-zehirli bir tonla oku, asla fısıldama. İkinci cümlede nişanlısına şaşırmış "
            "ve kırılmış gibi, sitemkâr."),
    },
}
