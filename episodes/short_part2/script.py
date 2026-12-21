"""Just Needy short: "3 MORE Secret Advantages of Being Short" (vertical, ~30 s), part 2 of the channel's biggest hit.

Why part 2 (YouTube data, last 30 days, Dec 21, 2026): "3 Secret Advantages of Being Short" 138.7k views, 87 % viewed,
135 subscribers, 82 comments, 12.7 shares per 1,000 views (the rest of the channel ~0.3). The comments are hundreds of
"I AM the shortest friend" / "how do I send this to myself": the viewer saw himself and sent it on. Part 2 answers
exactly that in its last line, and sends it to the tall friends too.

The points (user: "the points ARE the video: funny, real observations"): everyday scenes every kid has lived, each with
a two-character visual gag (the short kid vs the tall friend) and a short punchline. Point two is a bus, not a plane
(user: the bus is what everyone takes).

STILL TO DO before the voice: analyse the part-1 video itself (pace, sounds, visuals) and match it; see the notes the
analysis adds below.
"""

TITLE = "3 MORE Secret Advantages of Being Short"

LINES = [
    ("hook",   "Short people... you won again. Three MORE secret advantages."),
    ("one",    "Number one. Snowball fight. Everybody's aiming at you..."),
    ("hitbox", "and it flies right over your head. Straight into the tall guy's face. You're not short. You're hard to hit."),
    ("two",    "Number two. Long bus ride. The tall guy is folded like a lawn chair, knees in his face."),
    ("bus",    "You? Feet up, full nap. Same bus. Different ride."),
    ("three",  "And number three, the best one. Movie tickets."),
    ("kid",    "He's twelve and pays adult price. You're twenty-five... and still get the kid price."),
    ("end",    "Send this to your shortest friend. And if it's you... send it to the tall one. Let him cry."),
]

# the emotion of every beat (voice direction and the faces in the drawings)
EMOTION = {
    "hook": "smug, proud -> hyped",
    "one": "upbeat -> PANIC (everyone throws at you)",
    "hitbox": "surprised -> laughing -> cool, deadpan",
    "two": "upbeat -> pitying, cringing for the tall guy",
    "bus": "relaxed, blissful -> smug",
    "three": "hyped",
    "kid": "outraged for him -> sly, whispered-joy (not a real whisper) -> triumphant",
    "end": "playful -> evil little laugh",
}

SCRIPT = " ".join(t for _, t in LINES)
