"""Just Needy short: "3 Secret Advantages of Wearing Glasses" (vertical, ~27 s).

Built from the channel analysis of Dec 17, 2026 (last 7 Shorts):
- the "3 Secret Advantages of Being Short" format is the channel's biggest hit (138k views, 1,767 shares): a big
  identity group + everyday scenes everyone has lived + a reason to send it to a friend;
- every recent Short lost ~1/3 of its viewers in the last 1-2 s (moral line + piano + fade to black), so: no outro,
  the last line hands straight back to the first one (loop);
- 15-23 % left between 5 and 10 s (background info after the hook), so: the first power starts at ~3 s;
- under 30 s, like the Short (31 s).

Every power is a scene, not a fact, and the narration lives each emotion fully (user: "duygu geçişleri"):
the voice swings from feeling to feeling inside each power: setup -> problem (panic / fear / cringe) -> the glasses
trick (smug / relief / sly) -> payoff (proud / laughing / triumphant).
"""

TITLE = "3 Secret Advantages of Wearing Glasses"

LINES = [
    ("hook",   "If you wear glasses... you secretly have three superpowers."),
    ("one",    "Number one. The teacher asks you a question... and you have NO idea."),
    ("wipe",   "So you slowly take off your glasses... and clean them. Three free seconds to think."),
    ("two",    "Number two. A horror movie is way too scary?"),
    ("potato", "Just take them off. Now the monster is a blurry potato."),
    ("three",  "And number three, the best one. Someone you don't wanna talk to is waving at you?"),
    ("legal",  "Take them off. Legally... you didn't see them."),
    ("end",    "So if your friend with glasses ignored you today... now you know why."),
]

# the emotion of every beat (also drives the background colour and the kid's face in render.py)
EMOTION = {
    "hook": "intriguing -> proud",
    "one": "upbeat -> PANIC",
    "wipe": "slow, smug -> cocky",
    "two": "upbeat -> scared, shaky",
    "potato": "relieved -> laughing",
    "three": "hyped -> awkward, cringing",
    "legal": "sly, deadpan",
    "end": "playful, knowing",
}

SCRIPT = " ".join(t for _, t in LINES)

# ONE take of the whole script (as in the monkey video), voice Fenrir. Full voice the whole time (user rules: never
# whisper, never turned down); the emotion changes are big and clear, line by line, but not over the top.
DIRECTION = ("Read this like a young YouTuber in a funny, relatable Short, full voice the whole time, never whispering, "
             "with BIG, clear emotion changes from beat to beat, like acting out every scene: start mysterious and "
             "intriguing on 'If you wear glasses...', then excited and proud on 'three superpowers'. Upbeat on "
             "'Number one', then sudden total PANIC, LOUDER and higher, almost shouting, on 'and you have NO idea!'. Then slow, calm and super smug on 'So "
             "you slowly take off your glasses... and clean them', and cocky and proud on 'Three free seconds to "
             "think.' Upbeat on 'Number two', then genuinely scared, voice shaking a little, on 'A horror movie is way "
             "too scary?'. Then relieved and casual on 'Just take them off', and laughing on 'Now the monster is a "
             "blurry potato.' Hyped on 'And number three, the best one', then awkward and cringing on 'Someone you "
             "don't wanna talk to is waving at you?'. Then cool, sly and deadpan on 'Take them off. Legally... you "
             "didn't see them.' And end playful and knowing, with a little smile in the voice, on 'So if your friend "
             "with glasses ignored you today... now you know why.':")
