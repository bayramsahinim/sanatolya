"""Just Needy short: "We Split the Whole Earth Between Everyone" (vertical, ~40 s).

Our style (STYLE_GUIDE.md): shock hook (the ants), then good news / letdown / horror / awe swings, one big
scream, a deadpan letdown (the gold), a whisper (the ants), joking like-ask and a loop on the last "and".

Facts (checked 13 Dec 2026; people = ~8.2 billion, PRB 2026 World Population Data Sheet: 8.24 billion):
- Land: ~148.9 million km2 / 8.24 bn = ~18,000 m2 each; a FIFA pitch is 105 x 68 m = 7,140 m2 -> ~2.5 pitches.
- Trees: ~3.04 trillion (Crowther et al., Nature 2015) -> ~370 each.
- Wild birds: ~50 billion (Callaghan et al., PNAS 2021) -> ~6 each.
- Chickens: ~27 billion live chickens (FAOSTAT via Our World in Data) -> ~3 each.
- Gold: above-ground stock 219,891 t end-2025, ~224,200 t end-Q3 2026 (World Gold Council) -> ~27 g each,
  less than one 1-oz (31.1 g) gold coin.
- Ants: at least 20 quadrillion, a conservative estimate (Schultheiss et al., PNAS 2022) -> ~2.4-2.5 million
  each; the authors themselves say "about 2.5 million ants per human".
- Stars: 100-400 billion in the Milky Way (NASA) -> at least 12 each.
A thought experiment: nobody owns a star, and not all land is livable.

Intro (user request): the first second hits HARD - frame 0 is an explosion (BOOM + crack + white flash, slices
blown apart, screen shake), short (~0.5 s) so the voice is clear from ~0.1 s; second, bigger peak on the
"MILLION ANTS!" scream. Peaks controlled by the oversampled limiter (YouTube normalises loudness).
Mix needs these sfx names: boom, crack, slice, crawl, chirp, coin, coins, shimmer, rumble, rip (+ the usual).
"""

TITLE = "We Split the Whole Earth Between Everyone"

LINES = [
    ("hook",  "We split the whole Earth between eight billion people, and you got two and a half MILLION ANTS!"),
    ("land",  "Okay okay, there's good stuff too! Your land? About two and a half soccer fields!"),
    ("trees", "On it, around three hundred seventy trees, your own little forest, six wild birds, and three "
              "chickens."),
    ("gold",  "And gold? All the gold ever mined, split up, is about twenty-seven grams. Less than one coin."),
    ("ants",  "But the ants. Two and a half million. Per person. They're yours now."),
    ("stars", "Okay, look up. Even the Milky Way splits into at least twelve stars, just for you."),
    ("end",   "So what would you keep? Tell me, and hit like before the ants find you, and"),
]

# one take per line, each with its own emotion (the transitions are what keeps people watching)
LINE_DIRECTION = {
    "hook": "Start fast and excited like announcing a prize, then on the last three words switch to pure horror and "
            "SCREAM them:",
    "land": "Quickly calm yourself down, then happy and proud, like showing off a new house:",
    "trees": "Dreamy and delighted, getting softer and sweeter, and giggle a little on 'three chickens':",
    "gold": "Hyped and greedy at first, rubbing your hands, then disappointed and annoyed for the last sentence, "
            "but keep the same loud, clear voice the whole time:",
    "ants": "Full, strong voice, NOT a whisper and not quiet: slow, dramatic and spooky like a movie trailer "
            "narrator, then shocked and grossed out on the last words:",
    "stars": "Full, clear voice, NOT soft or quiet: amazed and excited, full of wonder, like seeing the night "
             "sky for the first time:",
    "end": "Quick, upbeat and friendly with a little smile in the voice. The line ENDS with the word 'and' - you "
           "must say that last 'and' out loud, rising, as if the sentence continues:",
}

SCRIPT = " ".join(t for _, t in LINES)
