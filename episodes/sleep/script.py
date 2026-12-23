"""Just Needy short: "How to Sleep" (part 2 of the How to series in the 3D block world, ~38 s).

Carries on from the night outside: every step towards sleep brings the monsters closer. Built on the game's two real bed
messages (monsters nearby / only at night). The girlfriend has her own voice.
"""

TITLE = "How to Sleep"

LINES = [
    ("hook",  "How to sleep."),
    ("s1",    "Step 1. Get comfortable."),
    ("rest",  "You may not rest now. There are monsters nearby."),
    ("what",  "What monsters?"),
    ("s2",    "Step 2. Count sheep."),
    ("cnt",   "One. Two. Three. Wait. That's not a sheep!"),
    ("s3",    "Step 3. Build a wall!"),
    ("fin",   "Finally. Alone."),
    ("not",   "I'm not alone, am I?"),
    ("s4",    "Step 4. Close your eyes."),
    ("morn",  "Good morning! Did you sleep well?"),
    ("baby",  "Like a baby."),
    ("come",  "Aww! You can come inside now."),
    ("only",  "You can only sleep at night."),
    ("end",   "Send this to someone who should be asleep right now. And subscribe."),
    ("awake", "I'll be awake."),
]
GIRL = ("morn", "come")
# several lines share one take (10 requests a day), so the feeling carries over; voice.py cuts them apart at the pauses
TAKES = [
    ("calm", ("hook", "s1"), "Fenrir", "Calm, confident, friendly tutorial host with a big smile, loud and clear, as if this were the easiest thing in the world, a clear pause between the two sentences:"),
    ("rest", ("rest",), "Fenrir", "Reading a warning message out loud, slow, flat, puzzled, clearly:"),
    ("sheep", ("s2", "cnt"), "Fenrir", "Cheerful tutorial host again, a bit forced. Then a long pause, then counting slowly, dreamy and sleepy, a pause after every number, then suddenly wide awake and shouting in horror on the last sentence:"),
    ("wall", ("s3", "fin"), "Fenrir", "First sentence shouted in frantic panic. Then a deep sigh of relief, happy and proud:"),
    ("close", ("s4",), "Fenrir", "Soothing, completely exhausted, giving up:"),
    ("girl", ("morn", "come"), "Leda", "A cheerful young American woman, fresh and well rested, bright and sunny. Then a long pause, then melting with love, sweet and forgiving:"),
    ("end", ("only", "end"), "Fenrir", "First sentence reading a message out loud in total disbelief, flat, dead inside. Then a long pause, then friendly and warm to the audience, with tired humour, loud and clear:"),
    ("bits", ("what", "not", "baby", "awake"), "Fenrir", "Say these four short lines in a nervous, exhausted, darkly funny voice, clear and audible, with a one second pause between them:"),
]
SCRIPT = " ".join(t for _, t in LINES)
