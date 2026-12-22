"""Just Needy short: "What Is the Tiny Jeans Pocket For?" (vertical, ~30 s).

Fast sticker-cartoon explainer: hook question -> wrong guesses -> rant -> history -> answer -> button.
Each line: (id, text, delivery note for the TTS director).
"""

TITLE = "What Is the Tiny Pocket on Your Jeans For?"

LINES = [
    ("hook",   "What is the tiny pocket on your jeans actually for?",
     "Puzzled, curious, a little suspicious. Quick."),
    ("coins",  "Some people say it's for coins.", "Quick, listing."),
    ("picks",  "Some say it's for guitar picks.", "Quick, listing."),
    ("annoy",  "And some say it's just there to annoy you.", "Dry, sarcastic."),
    ("nothing", "Because NOTHING fits in it! Nothing!",
     "Suddenly fed up and ranting, loud and frustrated, comedic. Second 'Nothing' even more exasperated."),
    ("1800s",  "Well, the answer goes all the way back to the 1800s.",
     "Calm again instantly, like a storyteller who knows a secret."),
    ("cowboys", "Back then, cowboys and miners didn't carry phones.", "Matter-of-fact, brisk."),
    ("watches", "They carried pocket watches.", "Light reveal, a little smile."),
    ("smash",  "And in a big pocket, that watch got smashed.", "Wince, playful."),
    ("tiny",   "So jeans got a tiny pocket, just for the watch.", "Satisfied, clear, this is the answer."),
    ("nobody", "Nobody carries a pocket watch anymore...", "Slower, amused."),
    ("never",  "but the pocket never left.", "Amused, warm."),
    ("solved", "Mystery solved.", "Proud, cool, confident."),
    ("phone",  "I still can't fit my phone in it.", "Deflated mumble, comedic afterthought, quick."),
    ("cta",    "At least the subscribe button fits.", "Perking up, cheeky, quick."),
]
TEXT = {l: t for l, t, _ in LINES}

LEAD_IN = 0.15
DEFAULT_GAP = 0.12
GAP_AFTER = {"nothing": 0.25, "watches": 0.05, "tiny": 0.30, "never": 0.25, "solved": 0.35, "phone": 0.1}
TAIL = 1.2  # hold the payoff, then cut so the Short loops
