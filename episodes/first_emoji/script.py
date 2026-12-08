"""Just Needy short: "The First Emoji Is Older Than Sliced Bread" (vertical, ~40 s).

First-person, opinionated host (the reference channel's voice): hook claim -> "I thought..." ->
1881 reveal (real public-domain scan, Puck no. 212) -> the four faces as Just Needy clones ->
the 'No copyright.' gag -> 1982 :-) -> late-90s emoji -> name myth -> "now you know why I say..."
which runs straight back into the hook, so the Short loops.

Facts (checked): Puck, 30 March 1881, "Typographical Art": Joy, Melancholy, Indifference,
Astonishment, set in type, the piece ends "No copyright." Scott Fahlman proposed :-) on the
Carnegie Mellon bulletin board in Sept 1982. Emoji sets came from Japanese carriers in the late
1990s (J-Phone 1997, NTT Docomo 1999). "Emoji" = e (picture) + moji (character), unrelated to
"emotion". Sliced bread was first sold in 1928.
Each line: (id, text, delivery note).
"""

TITLE = "The First Emoji Is Older Than Sliced Bread"

LINES = [
    ("hook",    "The first emoji is older than sliced bread.", "Big claim, punchy."),
    ("thought", "Okay, I always thought emojis came from, like, a phone company in the nineties.", "Chatty."),
    ("nope",    "But nope!", "Snappy."),
    ("puck",    "Back in 1881, a funny magazine called Puck printed this.", "Storyteller, reveal on 'this'."),
    ("faces",   "Four little faces, made out of nothing but punctuation.", "Impressed."),
    ("names",   "Joy, melancholy, indifference, and astonishment.", "Listing, each a beat."),
    ("monday",  "Which, honestly, is just me on a Monday.", "Deadpan."),
    ("flex",    "They were basically flexing that their printers could out-draw their cartoonists.", "Amused."),
    ("nocopy",  "And right under it, they wrote, quote, No copyright.", "Building to the joke."),
    ("ahead",   "In 1881! These guys were way ahead of us.", "Delighted."),
    ("smiley",  "A hundred years later, in 1982, a professor typed the first sideways smiley online.", "Brisk."),
    ("japan",   "And in the late nineties, Japanese phone companies made the first real emoji.", "Brisk."),
    ("name",    "Oh, and emoji has nothing to do with emotion. It's Japanese for picture character.", "Fun fact aside."),
    ("end",     "So yeah, the first emoji is almost a hundred and fifty years old. And now you know why I say...",
     "Wrapping up, runs into the hook for the loop."),
]
TEXT = {l: t for l, t, _ in LINES}

LEAD_IN = 0.12
DEFAULT_GAP = 0.1
GAP_AFTER = {"hook": 0.25, "nope": 0.05, "names": 0.15, "monday": 0.25, "nocopy": 0.3, "ahead": 0.15, "name": 0.1}
TAIL = 0.05  # the last line runs straight into the hook on loop
