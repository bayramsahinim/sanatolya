"""Just Needy short: "The First Emoji Is Older Than Sliced Bread" (vertical, ~48 s).

First-person, opinionated host (the reference channel's voice): hook claim -> "I assumed..." ->
1881 reveal (real public-domain scan, Puck no. 212) -> the four faces as Just Needy clones ->
the 'No copyright.' gag -> 1982 :-) -> late-90s emoji -> name myth -> "now you know why I say..."
which runs straight back into the hook, so the Short loops.

Facts (checked): Puck, 30 March 1881, "Typographical Art": Joy, Melancholy, Indifference,
Astonishment, set in type, the piece ends "No copyright." Scott Fahlman proposed :-) on the
Carnegie Mellon bulletin board in Sept 1982. Emoji sets came from Japanese carriers in the late
1990s (J-Phone 1997, NTT Docomo 1999). "Emoji" = e (picture) + moji (character), unrelated to
"emotion". Sliced bread was first sold in 1928.

The narration is ONE Gemini TTS take of the whole script (voice.py); these lines only split it
for timing. Each line: (id, text).
"""

TITLE = "The First Emoji Is Older Than Sliced Bread"

LINES = [
    ("hook",    "The first emoji is older than sliced bread."),
    ("thought", "Okay, I always assumed emojis were invented by some phone company in the nineties."),
    ("nope",    "But nope!"),
    ("puck",    "Back in 1881, a humor magazine called Puck printed this:"),
    ("faces",   "four little faces, made out of nothing but punctuation."),
    ("names",   "Joy, melancholy, indifference, and astonishment."),
    ("monday",  "Which, honestly, is just me on a Monday."),
    ("flex",    "They were basically flexing that their printers could out-draw any cartoonist alive."),
    ("nocopy",  "And right underneath, they wrote, quote: No copyright."),
    ("ahead",   "In 1881! These guys were way ahead of us."),
    ("smiley",  "A hundred years later, in 1982, a professor typed the first sideways smiley online."),
    ("japan",   "And in the late nineties, Japanese phone companies finally made the first real emoji."),
    ("name",    "Oh, and fun fact: emoji has nothing to do with emotion. It's Japanese for picture character."),
    ("end",     "So yeah, the first emoji is almost a hundred and fifty years old. And now you know why I say..."),
]
TEXT = {l: t for l, t in LINES}
SCRIPT = " ".join(t for _, t in LINES)

DIRECTION = ("Read this like an energetic, young, funny YouTuber narrating a fast comedic explainer Short: quick pace "
             "(about 3.5 words per second), big pitch swings, playful sarcasm, punchy emphasis, deadpan on the Monday "
             "joke, genuinely excited on 'In 1881!'. Short natural pauses between sentences.")
