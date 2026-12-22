"""Just Needy short: "The Ghast Is Just a Sleepy Cat" (vertical, ~40 s), in the format of the three Minecraft Shorts.

Per-line takes with their own emotion (the approved Deep Freeze recipe), ~4 words/s, one outburst, one aside joke.
It ends on a plain subscribe joke, not on the looping "and" (channel owner, Dec 2026: ask for the subscribe).

Facts (Minecraft Wiki "Ghast", "Cat", "Daniel Rosenfeld", checked 22 Dec 2026; they quote C418's own posts):
- Reddit AMA, 14 Dec 2011: "my cat has this interesting behaviour of sounding very human if you disturb him while
  he's sleeping. It just so happens that a microphone was next to him when he complained."
- Twitter, 31 Jan 2012 (cats were being added): "my voice actor refuses to say his lines today". The game's purrs are
  his cat; other cat sounds came from Freesound ("the freesound community's weird cats").
- "Ballad of the Cats" is one of the songs that play in the Nether, named after this.
- Ghast: 4x4x4 blocks, fires a fireball every 3 seconds, its idle sounds are subtitled "Ghast cries".
"""

TITLE = "The Ghast Is Just a Sleepy Cat"

LINES = [
    ("hook",   "OW! The Ghast, the scariest scream in Minecraft, is literally just a sleepy CAT, and I can prove it."),
    ("know",   "And yeah, I know, it's a giant flying ghost that cries like a baby and throws fireballs at you "
               "every three seconds,"),
    ("cat",    "but the guy who made the Minecraft music had a cat, and if you bothered that cat while he was sleeping, "
               "he complained like an actual human."),
    ("mic",    "And one day, there just happened to be a microphone next to him. Listen."),
    ("rant",   "That's not a monster! That's a cat who wants five more MINUTES!"),
    ("refuse", "And it gets better, because when Minecraft finally added real cats, he hired the same cat, "
               "and the cat refused to do his lines, so he had to borrow other cats from the internet."),
    ("proof",  "Still don't believe me? One of the songs in the Nether is literally called Ballad of the Cats."),
    ("end",    "So next time a Ghast screams at you, say sorry, because you woke him up. And subscribe, "
               "before he wakes up again."),
]

LINE_DIRECTION = {
    "hook": "Yell the first word in real pain like you just got smacked in the face, then rant fast, shocked and loud, "
            "slam the word in capitals in total disbelief, then turn sly and teasing for the last part:",
    "know": "Fast, excited storytelling, like a young gaming YouTuber, sarcastic on the first words, a little annoyed "
            "at the very end:",
    "cat": "Fun gossip energy, like telling a friend the best secret ever, fast, building up, amazed on the last words:",
    "mic": "Building suspense, excited, with a big grin, then the last word is short, sharp and full of anticipation:",
    "rant": "Completely lose it, outraged and laughing in disbelief, and SCREAM the last word at the top of your lungs:",
    "refuse": "Fast, giddy and delighted, barely holding back laughter, very sarcastic about the cat refusing:",
    "proof": "Smug and confident, like showing the final piece of evidence in court, slow down and land the last "
             "four words:",
    "end": "Quick, upbeat and friendly with a smile in the voice, a warm joking tone, finish the last sentence clearly:",
}
SCRIPT = " ".join(t for _, t in LINES)
