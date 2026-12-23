"""Just Needy short: "How to Make Up With Your Girlfriend" (the How to series in the 3D block world, ~30 s).

Deadpan how-to steps that go wrong one by one; the narrator lives every feeling: confidence, dread, panic, hope,
triumph, terror, false calm. The girlfriend has her own voice. No facts are claimed.
"""

TITLE = "How to Make Up With Your Girlfriend"

LINES = [
    ("hook",  "How to make up with your girlfriend."),
    ("s1",    "Step 1. Say sorry."),
    ("what",  "For what?"),
    ("s2",    "Step 2. Panic!"),
    ("s3",    "Step 3. Give her a flower."),
    ("s4",    "Okay. Step 4. Give her a DIAMOND!"),
    ("aww",   "Aww! Where did you get this?"),
    ("s5",    "Step 5. Do NOT say, from your chest."),
    ("oops",  "From your chest."),
    ("s6",    "Step 6. RUN!"),
    ("con",   "Congratulations! You're sleeping outside."),
    ("end",   "Send this to someone who STILL doesn't know what they did. And subscribe. It's really dark out here."),
]
GIRL = ("what", "aww")
# several lines share one take (10 requests a day), so the feeling carries over; voice.py cuts them apart at the pauses
TAKES = [
    ("calm", ("hook", "s1"), "Fenrir", "Calm, confident, friendly tutorial host with a big smile, loud and clear, as if this were the easiest thing in the world, a clear pause between the two sentences:"),
    ("what", ("what",), "Leda", "A furious young American woman, arms crossed, dangerously calm, suspicious and icy, stretching the second word:"),
    ("panic", ("s2",), "Fenrir", "Start as a calm tutorial host, then on the last word burst into pure screaming panic, voice cracking:"),
    ("gifts", ("s3", "s4"), "Fenrir", "First sentence hopeful, sweet and a little nervous. Then a pause, a nervous gulp, and the rest with rising triumphant excitement, yelling the last word like a winner:"),
    ("aww", ("aww",), "Leda", "A young American woman who just got a diamond, melting with love, squealing with delight, then sweetly curious:"),
    ("warn", ("s5",), "Fenrir", "Deadly serious warning, tense, slow and clear, sweating with fear, stressing the word not:"),
    ("doom", ("oops", "s6"), "Fenrir", "First sentence blurted out by accident, tiny embarrassed nervous smile in the voice but clearly audible. Then a pause, then absolute terror, screaming the last word at the top of the lungs:"),
    ("done", ("con",), "Fenrir", "Cheerful tutorial host who has clearly lost everything, out of breath, fake happy, voice slightly breaking on the last words:"),
    ("end", ("end",), "Fenrir", "Friendly and warm, a bit sorry for himself, then on the last sentence looking around, nervous and shivering, still loud and clear:"),
]
SCRIPT = " ".join(t for _, t in LINES)
