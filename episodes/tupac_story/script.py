"""godrap.tv Reel: Tupac's life in ~60 s (vertical 1080x1920, English narration, for Instagram).

The video carries the narration + light sound effects only: the Tupac song is added in Instagram's own music picker
(that is where the label licence lives), so no music is baked in. No outro: the last frame is the first (loop).

Facts checked (Dec 18, 2026):
- Nov 30, 1994 shot five times in the lobby of Quad Studios (NYC); checked out of Bellevue hours later and was in
  court the next morning in a wheelchair, head bandaged (NYT, Encyclopedia.com "Tupac Shakur Trial: 1994-95").
- Afeni Shakur (Panther 21) defended herself while pregnant, acquitted of all 156 charges in May 1971; Tupac born
  June 16, 1971, about a month later (Wikipedia, Jacobin, Biography.com).
- Baltimore School for the Arts: acting, poetry, ballet (the "Mouse King" story is one blog only: left out).
- Me Against the World: No. 1 on the Billboard 200 (April 1995) while he was in prison, the first artist to do so.
- Suge Knight / Death Row put up the $1.4M bail (Oct 1995); signed to Death Row.
- All Eyez on Me (Feb 1996): hip hop's first solo double studio album.
- Sept 7, 1996 shot at a red light in Las Vegas from a white Cadillac; died Sept 13, aged 25.
- 5 albums in his lifetime vs 6-7 posthumous (XXL, Wikipedia).
- Aug 31, 2026: a Las Vegas jury convicted Duane "Keffe D" Davis of first-degree murder (NPR, NBC).
- The "spark the brain" quote is attributed to a 1990s MTV interview; the exact source is unconfirmed.
"""

TITLE = "Tupac's Life in 60 Seconds"

LINES = [
    ("hook",   "Tupac got shot five times... and the next morning, he rolled into court. In a wheelchair."),
    ("mom",    "Rewind. Nineteen seventy-one. His mom Afeni is a Black Panther, pregnant, facing hundreds of years "
               "in prison. No lawyer... so she defends herself."),
    ("born",   "And she wins! One month later... Tupac is born."),
    ("kid",    "They're broke, moving again and again. But in Baltimore, he gets into art school. Acting. Poetry. "
               "Even ballet."),
    ("rise",   "In California, he starts as a backup dancer. Then his own album. Movies. Fame."),
    ("shot",   "Then, nineteen ninety-four. A New York studio. Five bullets. He survives... and the next morning, "
               "he's in court."),
    ("prison", "He's sent to prison. But from his cell... his album hits number one. Nobody had ever done that."),
    ("suge",   "Then Suge Knight puts up one point four million dollars... and Tupac walks out. Straight to Death "
               "Row."),
    ("eyez",   "All Eyez on Me. Hip hop's first solo double album. He's on top of the world."),
    ("vegas",  "September seventh, nineteen ninety-six. Las Vegas. A red light. A white Cadillac pulls up..."),
    ("death",  "Six days later, Tupac is gone. He was twenty-five."),
    ("legacy", "But he wasn't done. More albums after his death... than alive. And thirty years later, a jury "
               "finally convicted a man for his murder."),
    ("end",    "He once said: I'm not saying I'm gonna change the world... but I guarantee I will spark the brain "
               "that will."),
]

EMOTION = {
    "hook": "intense, shocked -> defiant",
    "mom": "storyteller, building",
    "born": "triumphant -> warm",
    "kid": "warm, a smile on 'Even ballet'",
    "rise": "hype, faster",
    "shot": "sudden, heavy",
    "prison": "low -> defiant, proud",
    "suge": "sly",
    "eyez": "triumphant",
    "vegas": "slow, tense, low",
    "death": "heavy, slow",
    "legacy": "rising, goosebumps",
    "end": "warm, inspiring",
}

SCRIPT = " ".join(t for _, t in LINES)

DIRECTION = ("Read this like a gripping hip hop documentary narrator telling a legend's life story on a rap page, a "
             "deep, gravelly voice, full voice the whole time, never whispering, with BIG emotion changes from beat "
             "to beat. Start intense and shocked on 'Tupac got shot five times...', then defiant on 'and the next "
             "morning, he rolled into court. In a wheelchair.' Then storyteller, building up, on the mom part, "
             "TRIUMPHANT on 'And she wins!', warm on 'Tupac is born.' Warm, with a smile on 'Even ballet.' Hype and "
             "faster on 'Then his own album. Movies. Fame.' Then sudden and heavy, slow, on 'Then, nineteen "
             "ninety-four... Five bullets.' Defiant and proud on 'his album hits number one. Nobody had ever done "
             "that.' Sly on Suge Knight, triumphant on 'He's on top of the world.' Then slow, tense and low (but full "
             "voice) on 'September seventh, nineteen ninety-six. Las Vegas. A red light...', heavy and slow on 'Six "
             "days later, Tupac is gone. He was twenty-five.' Then rising, goosebumps, on 'But he wasn't done...', "
             "and end warm and inspiring on the quote:")
