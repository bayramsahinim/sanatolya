"""Just Needy short: "3 Signs You're the Favorite Child" (vertical, ~23 s).

Same recipe as the glasses Short (channel analysis of Dec 17, 2026): the share rate is what separates the hits
("3 Secret Advantages of Being Short": 12.7 shares per 1,000 views) from the rest (~0.3): a big identity group and
a person to send it to (here: your sibling). No outro: the last frame is the first frame (loop). First sign by ~3 s.

The comedy is in the voice's CONTRASTS (user: "bi bağırıp bi sessiz"): sweet mom -> SHOUTING mom, proud and sparkly
-> flat deadpan "...Josh.", hype -> deadpan "he's blinking". Quiet = low energy and a pause, never whispering
and never turned down (user rule).
"""

TITLE = "3 Signs You're the Favorite Child"

LINES = [
    ("hook",  "Three signs you're secretly the favorite child... and your sibling knows it."),
    ("one",   "Number one. You break a vase... and mom says: Aww, accidents happen, sweetie!"),
    ("spoon", "Your sibling breaks a spoon? WHO DID THIS?!"),
    ("two",   "Number two. Check mom's phone. You're saved as My Baby, with three hearts..."),
    ("josh",  "Your sibling? Just... Josh."),
    ("three", "And number three, the family album. Two hundred photos of you..."),
    ("blink", "Your sibling? Three. And in one... he's blinking."),
    ("end",   "So send this to your sibling... and say sorry. Not sorry."),
]

EMOTION = {
    "hook": "excited -> sly",
    "one": "upbeat -> panic -> sweet, soft mom",
    "spoon": "flat -> SHOUTING mom",
    "two": "upbeat -> proud, sparkly",
    "josh": "deadpan, flat",
    "three": "hyped, faster and faster",
    "blink": "deadpan -> dry punchline",
    "end": "smug, playful",
}

SCRIPT = " ".join(t for _, t in LINES)

DIRECTION = ("Read this like a young YouTuber in a funny, relatable Short, full voice the whole time, never whispering, "
             "with BIG, clear emotion changes from beat to beat, acting out every scene. Start excited and fast on "
             "'Three signs you're secretly the favorite child...', then sly and teasing on 'and your sibling knows "
             "it.' Upbeat on 'Number one', then a sudden gasp of panic on 'You break a vase...', then switch to a "
             "super sweet, soft, loving mom voice on 'and mom says: Aww, accidents happen, sweetie!'. Then flat on "
             "'Your sibling breaks a spoon?' and then SHOUT like a furious mom, as LOUD and high as you can, on "
             "'WHO DID THIS?!'. Upbeat on 'Number two. Check mom's phone.', then proud and sparkly, glowing, on "
             "'You're saved as My Baby, with three hearts...'. Then a long pause and totally flat, bored, deadpan, "
             "on 'Your sibling? Just... Josh.' Hyped and faster and faster on 'And number three, the family album. "
             "Two hundred photos of you...'. Then deadpan again on 'Your sibling? Three.' with a dry pause before "
             "the punchline 'And in one... he's blinking.' End smug and playful, with a smile in the voice, on "
             "'So send this to your sibling... and say sorry. Not sorry.':")
