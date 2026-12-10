"""Just Needy short: "Every Minecraft World Is 7x Bigger Than Earth" (vertical, ~37 s).

Written to the measured reference rules (STYLE_GUIDE.md / AUDIT.md): ~4 words/s, long run-on
sentences, an opinion/conflict beat ("kids' game with potato graphics"), one outburst
("Five months! Of holding W!"), one aside joke (mom calling for dinner), a joking like-ask that calls
back to the W joke, and a loop: the last line ends on "and" and runs straight into the hook's first words.

Facts (Java Edition):
- World border: 29,999,984 blocks from 0,0 in each direction -> ~60,000,000 blocks across.
- One block = 1 m, so the playable area is 6e7 m x 6e7 m = 3.6e15 m^2 = 3.6 billion km^2.
- Earth's total surface (land + oceans): ~510 million km^2  ->  3.6e9 / 5.1e8 = 7.06x.
- Walking speed 4.317 blocks/s: 6e7 / 4.317 = 1.39e7 s = 161 days (over five months),
  i.e. about 160 dinners.
- World seeds are 64-bit: 2^64 = 18,446,744,073,709,551,616 (~18 quintillion) possible seeds.

Each line: (id, text). The narration is one TTS take; lines only split it for timing.
"""

TITLE = "Every Minecraft World Is 7x Bigger Than Earth"

LINES = [
    ("hook",   "Every single Minecraft world is seven times bigger than the entire Earth."),
    ("ugly",   "And yes, I know, it's the blocky kids' game with the potato graphics, but every block is one meter, "
               "and the world border is thirty million blocks from the center in every direction,"),
    ("math",   "so that's sixty million by sixty million blocks, three point six billion square kilometers, "
               "while Earth's entire surface, oceans included, is only five hundred ten million."),
    ("walk",   "If you walked from one edge to the other without stopping, it would take over five months, "
               "and your mom would call you for dinner a hundred and sixty times."),
    ("rant",   "Five months! Of holding W!"),
    ("seeds",  "And that's just one world, because every seed makes a completely different one, "
               "and there are eighteen quintillion possible seeds."),
    ("end",    "So no, you haven't seen Minecraft, you've seen one tiny corner of one out of eighteen quintillion."),
    # CTA in the reference style (LONGEST WORD: "two hours of recording ... only takes a couple seconds to
    # subscribe. Please, I suffered"), as a callback to the W joke; recorded as its own take, then the loop "and"
    ("cta",    "This took me forever to make, so hit like, it's one click, not five months of holding W, and"),
]
TEXT = {l: t for l, t in LINES}
SCRIPT = " ".join(t for _, t in LINES)

DIRECTION = ("Say this fast, sarcastic and high energy, like a young YouTuber ranting in a comedy Short, "
             "big pitch swings, smug on the mom joke, explode on 'Five months!', and keep going on the last 'and':")

CTA_DIRECTION = ("Say this fast and sarcastic, like a tired young YouTuber in a comedy Short, a little whiny and "
                 "pleading on 'hit like', smug and quick on 'not five months of holding W', and keep going on the "
                 "last 'and':")
