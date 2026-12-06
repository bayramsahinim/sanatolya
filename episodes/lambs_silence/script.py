"""Script: "Why Hannibal Lecter's stare gets under your skin" (Silence of the Lambs, ~60 s Short).

Series idea: one scene detail per episode, and the psychology behind why it works on you.
Each line: (line_id, spoken_text, caption_text).
In caption_text, *word* = highlight box, | = forced caption break.
"""

LINES = [
    # ---- Hook: the stare (loops with the ending)
    ("hook1", "Hannibal Lecter barely blinks in this movie.",
     "Hannibal Lecter|*barely blinks*|in this movie."),
    ("hook2", "You didn't notice. But your brain did.",
     "You didn't notice.|But your *brain did.*"),
    # ---- Blink psychology
    ("blink", "Most people blink fifteen to twenty times a minute.",
     "Most people blink|*15 to 20 times*|a minute."),
    ("stare", "When someone stops, your brain reads it as a predator's stare. Focused. Waiting.",
     "When someone *stops,*|your brain reads it as|a *predator's stare.*|Focused.|*Waiting.*"),
    # ---- Screen time
    ("hop", "And Anthony Hopkins is on screen for less than a quarter of the film.",
     "And Anthony Hopkins|is on screen for|*less than a quarter*|of the film."),
    ("yet", "Yet he won Best Actor, and he haunts even the scenes he's not in.",
     "Yet he won|*Best Actor,*|and he *haunts* even|the scenes he's *not* in."),
    # ---- First appearance
    ("first", "Look at his first appearance. He isn't pacing. He's standing perfectly still, as if he knew she was coming.",
     "Look at his|*first appearance.*|He isn't pacing.|He's standing|*perfectly still,*|as if he *knew*|she was coming."),
    # ---- Demme's camera
    ("cam", "Then director Jonathan Demme does something unusual. The actors look almost straight into the lens.",
     "Then director|*Jonathan Demme*|does something unusual.|The actors look|almost *straight*|*into the lens.*"),
    ("you", "So Lecter isn't just staring at Clarice. He's staring at you.",
     "So Lecter isn't just|staring at Clarice.|He's staring|*at you.*"),
    # ---- Silence
    ("silence", "And the silence is a trap too. When the music drops away, nothing tells you what to feel.",
     "And the *silence*|is a trap too.|When the music|*drops away,*|nothing tells you|what to feel."),
    ("dread", "So your brain fills the gap with dread.",
     "So your brain|fills the gap|with *dread.*"),
    # ---- Ending (loops back into the hook)
    ("end", "Next time you watch it, count his blinks.",
     "Next time you watch it,|*count his blinks.*"),
    ("end2", "And try not to blink yourself.",
     "And try|*not to blink*|yourself."),
]

# extra silence (s) after a line, beyond the default gap
GAP_AFTER = {"hook2": 0.3, "stare": 0.25, "yet": 0.3, "first": 0.2, "cam": 0.1, "you": 0.45,
             "silence": 0.9, "dread": 0.45, "end": 0.15}
DEFAULT_GAP = 0.12
LEAD_IN = 0.25
TAIL = 1.3

TEXT = {i: s for i, s, _ in LINES}
CAPTION = {i: c for i, _, c in LINES}
