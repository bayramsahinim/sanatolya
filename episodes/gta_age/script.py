"""Just Needy short: "Kids Born the Day GTA 5 Came Out Still Can't Buy GTA 6" (vertical, ~36 s).

Written to the measured reference rules (STYLE_GUIDE.md / AUDIT.md): ~4 words/s, long run-on
sentences, an opinion hook that is the title, one outburst, one aside joke, loop ending.

Facts (checked Dec 2026): GTA V released 17 Sep 2013; GTA VI released 19 Nov 2026 (PS5/Xbox
Series). ESRB rating M (Mature 17+) -- advisory in the US, retailers enforce it, hence
"most stores won't sell it"; PEGI 18 in Europe. Someone born 17 Sep 2013 is 13 at GTA VI's
launch, turns 17 in Sep 2030 (almost four years) and 18 in Sep 2031 (almost five).
Rockstar/Take-Two: $3.79B day-one retail sales, "biggest entertainment launch in history"
(company figure, so it is attributed: "Rockstar says").
Official Rockstar logos, key art and screenshots are used briefly and silently as commentary (see assets/img/gta6/SOURCE.txt); no game audio or trailer music.

Each line: (id, text). The narration is one TTS take; lines only split it for timing.
"""

TITLE = "Kids Born the Day GTA 5 Came Out Still Can't Buy GTA 6"

LINES = [
    ("hook",   "Kids born the day GTA 5 came out still can't buy GTA 6."),
    ("math",   "Okay, I did the math on this and it genuinely hurt, because GTA 5 came out in September 2013, "
               "and GTA 6 finally showed up in November 2026."),
    ("years",  "That's thirteen years, which means a baby born on GTA 5's launch day is now in middle school,"),
    ("rating", "and GTA 6 is rated M for Mature, so most stores won't sell it to anyone under seventeen."),
    ("wait",   "So that kid has to wait almost four more years. Four!"),
    ("europe", "And in Europe it's rated eighteen, so make that almost five."),
    ("beard",  "Meanwhile, the rest of us waited so long, I'm pretty sure I grew a beard."),
    ("money",  "And clearly nobody else could wait either, because Rockstar says GTA 6 made three point seven nine "
               "billion dollars on day one, the biggest launch in entertainment history."),
    ("end",    "So yeah, sorry, class of 2013. But at least now you know why..."),
]
TEXT = {l: t for l, t in LINES}
SCRIPT = " ".join(t for _, t in LINES)

DIRECTION = ("Say this fast, sarcastic and high energy, like a young YouTuber ranting in a comedy Short, "
             "big pitch swings, explode on 'Four!', deadpan on the beard joke:")
