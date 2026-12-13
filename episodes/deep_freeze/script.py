"""Just Needy short: "Minecraft Just Added a Zombie That Throws Ice Balls" (vertical, ~41 s).

Our style (STYLE_GUIDE.md): blunt claim hook, ~4 words/s, run-on sentences, one outburst ("SIXTEEN!"),
an aside joke ("or, you know, just be on fire"), joking like-ask, and a loop: the last line ends on "and".

Facts (Minecraft Wiki: "Deep Freeze", "Frostbite", "Icicle", "Brittle Ice", "Freezing", checked 13 Dec 2026):
- Deep Freeze game drop released December 8, 2026 (Java 26.4 / Bedrock 26.70): ice caves, icicles,
  brittle ice, frostbites, ice balls, the Freezing effect.
- Frostbite: zombie variant; zombies convert after 22 s submerged in powder snow (not if wearing leather).
  Melee applies Freezing for 3 s. 25% spawn holding ice balls and throw them within 16 blocks.
  Frostbites and strays do not break brittle ice.
- Icicles hang in ice caves; at block light 5+ they melt and fall, damaging whoever is below.
- Brittle ice covers crevasses and breaks after 3.6 s of standing on it.
- Freezing: slows to half speed, lowers jump height, damage over time; any leather armour piece
  prevents freezing, so does being on fire.
"""

TITLE = "Minecraft Just Added a Zombie That Throws Ice Balls"

LINES = [
    ("hook",    "Minecraft just added a zombie that throws ice balls at your face."),
    ("know",    "It's called the Frostbite, it came with the Deep Freeze update on December 8th, and it's literally "
                "a zombie that sat in powder snow for twenty-two seconds and came back angry."),
    ("caves",   "It lives in the new ice caves, full of icicles, and here's the evil part: if you place a torch, "
                "the light melts them and they fall on your head."),
    ("brittle", "And the floor? Brittle ice. Stand on it for a few seconds, it cracks, and you fall in."),
    ("frost",   "But the Frostbite can stand on it all day, and when it hits you, you freeze, you slow down, "
                "you can barely jump,"),
    ("rant",    "and some of them throw ice balls from sixteen blocks away! SIXTEEN!"),
    ("fix",     "The fix? Leather armor. Yes, the worst armor in the game. Or, you know, just be on fire."),
    ("end",     "So yeah, now you know, bring leather, keep your torches away from the icicles, and hit like "
                "before it finds you, and"),
]

SCRIPT = " ".join(t for _, t in LINES)

DIRECTION = ("Say this fast, sarcastic and high energy, like a young YouTuber ranting in a gaming comedy Short, big "
             "pitch swings, outraged on 'the evil part', explode on 'SIXTEEN!', deadpan on 'just be on fire', "
             "and keep going on the last 'and':")
