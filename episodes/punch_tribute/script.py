"""Just Needy short: tribute to Punch, the Ichikawa City Zoo macaque (vertical, ~40 s). Gentle tone: no gags,
no like/subscribe ask, soft sound.

Facts (checked 11 Dec 2026; only details reported by at least two of these, single-source ones softened):
Wikipedia "Punch (monkey)", ABC News, Tokyo Weekender (mayor Ko Tanaka's statement), IBTimes UK.
- Born July 2025 at Ichikawa City Zoo (Chiba, near Tokyo); his mother could not raise him, keepers hand-reared him.
- The zoo gave him a stuffed orangutan to cling to (grip strength / comfort); he treated it as his mother.
- His story went viral worldwide in February 2026 (#HangInTherePunch); zoo visitors roughly doubled.
- With the troop he was pushed around by older monkeys at times, went back to the plush, then integrated.
- Donations ~ JPY 90 million (~ USD 557,000) per a zoo official (IBTimes); on 3 Dec the zoo announced a much
  bigger off-exhibit space for the monkeys, construction from 5 Jan 2027 (IBTimes, tender documents).
- Died 11 Dec 2026, 12:10 p.m., at the zoo's animal hospital; cause under investigation (not stated here).
  Age one. The mayor said the stuffed toy that stood in for his mother was placed beside his body.
"""

TITLE = "Punch the Monkey, Rest Easy"

LINES = [
    ("hook",   "This tiny monkey made the whole internet cry. Twice."),
    ("born",   "Meet Punch. He was born in a zoo near Tokyo in July 2025, but there was one problem: "
               "his mom couldn't take care of him."),
    ("plush",  "So the zookeepers gave him a stuffed orangutan. And Punch? He hugged it like it was his mom."),
    ("viral",  "In February, the internet lost it. This little guy was dragging that orange toy everywhere he went."),
    ("troop",  "The bigger monkeys weren't always nice to him, but every single time, he ran back to his orange mom. "
               "And slowly, he made real friends."),
    ("help",   "People sent so much love that the zoo raised over half a million dollars, "
               "and his troop was about to get a bigger home."),
    ("end",    "But on December 11th, Punch passed away. He was just one year old. "
               "And the zoo placed his orange mom right beside him."),
    ("outro",  "Rest easy, Punch."),
]
LINES_V2 = "v2 (calm storyteller): 'His name was Punch...', 'so the zookeepers gave him a stuffed orangutan to hold on to'"

SCRIPT = " ".join(t for _, t in LINES)

DIRECTION = ("Read this like our energetic YouTube explainer Shorts: fast, expressive and fun, like a young YouTuber "
             "telling a crazy true story to a friend, big pitch swings, playful on 'one problem' and 'And Punch?', "
             "excited on 'the internet lost it'. Then from 'But on December 11th' suddenly calm, slower and sincere, "
             "not crying:")
DIRECTION_V2 = ("Read this like a friendly YouTube storyteller telling a true story at a natural pace: warm and clear, "
                "not sad, not dramatic and not slow. Light and happy on the toy, February and friends parts. From 'But on "
                "December 11th' just a little calmer, simple and sincere, no crying voice:")
DIRECTION_V1 = ("Read this like a warm, gentle storyteller in a heartfelt YouTube Short: calm, soft and sincere, "
                "a little smile in your voice when he hugs the toy and makes friends, then slower and quietly sad from "
                "'But on December 11th', and very soft and tender on 'Rest easy, Punch.':")  # felt too heavy
