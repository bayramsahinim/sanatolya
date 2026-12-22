"""Just Needy short: "Is the Enderman Saying Hi?" (vertical, ~45 s), the sequel to the Ghast short.

The owner's wish: the narrator LIVES the story, one feeling turning into the next, each one to the full:
panic -> confusion -> excitement -> outrage -> suspense -> shock and joy -> guilt -> love -> last scare.
Never quiet, never whispered (channel rule): sadness is a cracking voice, not a low one.

Facts (Minecraft Wiki "Enderman" and "Loading tips", checked 22 Dec 2026):
- Bedrock loading tip: "The Enderman language is actually English in reverse."
- The developers: that the sounds are backward distortions is "just speculation" (Ask Mojang #5, 6 Dec 2019).
- So the words are NOT confirmed. The archive wiki lists idle2 as a reversed "hiya"; our own blind tests with speech
  models gave a different answer each time. The script only says that fans hear it and asks the viewer.
- Looking at its eyes within 64 blocks provokes it; it carries blocks and flowers; rain and water hurt it.
"""

TITLE = "Is the Enderman Saying Hi?"

LINES = [
    ("hook",  "AAAH! He's right behind me! He's screaming! He's... wait. Is he saying HI?"),
    ("tip",   "Because Minecraft's own loading screen says the Enderman language is actually English in reverse!"),
    ("nah",   "So fans asked the developers, and they said, nah, that's just speculation. "
              "SPECULATION?! It's on YOUR loading screen!"),
    ("test",  "Okay. Okay. I'll check it myself. This is a normal Enderman."),
    ("back",  "And this is the same Enderman, backwards."),
    ("hiya",  "No. No way. Fans swear that's HIYA! He's been saying hi to us this whole time!"),
    ("guilt", "And what did I do? I hit him with a sword. I stole his pearl. He was just holding a flower!"),
    ("end",   "I'm so sorry, buddy. Hiya! So tell me what you heard, and subscribe, before he... "
              "oh no. I looked at him."),
]

LINE_DIRECTION = {
    "hook": "Act this out as if it is happening to you right now. Start with a real scream of terror, out of breath and "
            "running for your life, then stop dead, completely confused, and ask the last question in stunned disbelief:",
    "tip": "Breathless excitement, you just discovered a huge secret and you can't keep it in, getting faster and "
           "more thrilled with every word:",
    "nah": "Start hopeful, then imitate a bored, dismissive developer, then explode in furious outrage, yelling the "
           "word in capitals, voice cracking with indignation:",
    "test": "Trying hard to calm down, breathing out, nervous, then tense and serious like opening a forbidden box:",
    "back": "Full of suspense, clear and tense, almost afraid of what is about to happen:",
    "hiya": "Stunned, breath taken away, then it hits you and you burst with pure joy, laughing and yelling with "
            "amazement:",
    "guilt": "The joy collapses into terrible guilt, voice trembling and breaking, close to tears, each sentence worse "
             "than the last, crying out the last sentence, loud and heartbroken:",
    "end": "Sniffling but smiling, warm and full of love, then cheerful and friendly, then suddenly freeze in "
           "pure dread on the last two sentences:",
}
SCRIPT = " ".join(t for _, t in LINES)
