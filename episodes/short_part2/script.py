"""Just Needy short: "3 MORE Secret Advantages of Being Short" (vertical, ~30 s), part 2 of the channel's biggest hit.

Why part 2 (YouTube data, last 30 days, Dec 21, 2026): "3 Secret Advantages of Being Short" 138.7k views, 87 % viewed,
135 subscribers, 82 comments, 12.7 shares per 1,000 views (the rest of the channel ~0.3). The comments are hundreds of
"I AM the shortest friend" / "how do I send this to myself": the viewer saw himself and sent it on. Part 2 answers
exactly that in its last line, and sends it to the tall friends too.

The points (user: "the points ARE the video: funny, real observations"): everyday scenes every kid has lived, each with
a two-character visual gag (the short kid vs the tall friend) and a short punchline. Point two is a bus, not a plane
(user: the bus is what everyone takes).

Matched to the part-1 video (analysis: output/short_part2/Referans_Analizi.txt): the same beat pattern per point
(number + label / the tall people's problem / "Short people?" payoff / absurd last punch), ~85 words at 2.9 words/s
(~30 s), calm deadpan narrator, no music, one sound effect per gag, whip pans between points.
"""

TITLE = "3 MORE Secret Advantages of Being Short"

LINES = [
    ("hook",   "Being short has three MORE secret advantages."),
    ("one",    "One: snowball fights."),
    ("t1",     "Tall people? Giant target."),
    ("s1",     "Short people? It flies right over your head..."),
    ("x1",     "and hits the tall guy instead. Hitbox: tiny."),
    ("two",    "Two: the bus."),
    ("t2",     "Tall people sit folded like a lawn chair."),
    ("s2",     "Short people? Feet up. Full nap."),
    ("x2",     "Same bus. Different ride."),
    ("three",  "Three: movie tickets."),
    ("t3",     "Tall kids pay adult price at twelve."),
    ("s3",     "Short people? Kid price... at twenty-five."),
    ("x3",     "Discount: forever."),
    ("end",    "Send this to your shortest friend. If it's you... send it to the tall one."),
]

# top keyword captions, as in part 1 (big, bold, one at a time)
CAPTIONS = {
    "hook": "BEING SHORT / 3 MORE / SECRET ADVANTAGES",
    "one": "01 / SNOWBALL FIGHT", "t1": "GIANT TARGET", "s1": "MISSED!", "x1": "HITBOX: TINY",
    "two": "02 / THE BUS", "t2": "FOLDED", "s2": "FULL NAP", "x2": "SAME BUS. / DIFFERENT RIDE.",
    "three": "03 / MOVIE TICKETS", "t3": "ADULT PRICE", "s3": "KID PRICE", "x3": "DISCOUNT: / FOREVER",
    "end": "SEND THIS TO YOUR / SHORTEST FRIEND",
}

# the part-1 narrator: calm, confident, a little deadpan; the joke lands in the pause after each line
EMOTION = {
    "hook": "calm, confident, a little smug",
    "one": "matter-of-fact", "t1": "pitying", "s1": "relaxed", "x1": "deadpan, then dry punch",
    "two": "matter-of-fact", "t2": "pitying", "s2": "blissful", "x2": "deadpan",
    "three": "matter-of-fact", "t3": "mock outrage", "s3": "sly, slow", "x3": "deadpan punch",
    "end": "friendly -> knowing little laugh",
}

SCRIPT = " ".join(t for _, t in LINES)
