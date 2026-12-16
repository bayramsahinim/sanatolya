"""Just Needy short: the true story of Owen the baby hippo and Mzee the old tortoise (vertical, ~38 s).

Lessons from the Astra Short (30% avg view): one simple story, a hook that is understood instantly, a natural pace
(no 1.25x rush), and the emotional animal line that worked for Punch (85% avg view, most comments).

Facts (checked 15 Dec 2026): Snopes "befriended-hippo" (quotes AP 28 Dec 2005, Reuters 2006), NBC/Reuters 6 Jan 2005,
NPR 17 Jul 2005 (Dr. Paula Kahumbu), Wikipedia "Owen and Mzee".
- Dec 2004, Kenya: a ~1-year-old hippo calf (~300 kg) was separated from his herd and found near death in the Indian
  Ocean off Malindi; dehydrated. Rangers rescued him; 27 Dec 2004 he was placed in Haller Park (Mombasa).
  The tsunami's role is disputed (Snopes: he was spotted in the surf before Christmas) -> not claimed.
- He ran straight to Mzee ("old man" in Swahili), an Aldabra giant tortoise, estimated 100-130 years old.
- Mzee was not keen at first: he hissed (Snopes) and moved away; Owen kept following him.
- Within days they ate, swam and slept together; Owen licked him; got aggressive when people approached Mzee.
- Keepers think Mzee's shape and dark grey colour resembled an adult hippo (Reuters: Sabine Baer; Wikipedia).
- Later (by 2007) Owen grew too big and was moved in with a female hippo, Cleo. Today's status unknown -> not claimed.
"""

TITLE = "This Baby Hippo Adopted a 100-Year-Old Tortoise as His Mom"

LINES = [
    ("hook",    "This baby hippo lost his whole family... so he picked a new mom. A 100-year-old TORTOISE!"),
    ("lost",    "Kenya, 2004. He got separated from his herd and ended up all alone... in the ocean."),
    ("rescue",  "Rangers saved him just in time. His name? Owen."),
    ("meet",    "At the animal park, he ran straight to Mzee, a giant tortoise over 100 years old."),
    ("hiss",    "And Mzee? He hissed... and walked away."),
    ("follow",  "But Owen didn't give up. He followed him everywhere, and in just days, they were inseparable."),
    ("together", "They ate, swam and slept together. Owen even licked his face, and guarded him from anyone "
                 "who came close."),
    ("why",     "The keepers think Mzee's big round shell looked just like a mama hippo."),
    ("end",     "Sometimes family isn't who you're born with... it's who you find."),
]

LINE_DIRECTION = {
    "hook_v2": "Shout it, fast, amazed:",
    "hook": "LOUD and full of amazement from the very first word, fast, like a young YouTuber who can't believe this "
            "true story: a quick touch of sadness on 'lost his whole family', then excited, and SHOUT 'TORTOISE!' in "
            "happy shock:",
    "lost": "Full voice, storytelling and serious, building worry: quick on 'Kenya, 2004', then a short tense pause "
            "and a worried, dramatic 'in the ocean.':",
    "rescue": "Full voice, relieved and warm on the first sentence, then playful and proud on 'His name? Owen.':",
    "meet": "Full voice, fast and excited, like the cutest thing ever is about to happen:",
    "hiss": "Full clear voice, comedic: a curious 'And Mzee?', then a funny, deadpan 'He hissed... and walked away.' "
            "like a grumpy grandpa, not quiet:",
    "follow": "Full voice, determined and hopeful, building up, then joyful and warm on 'they were inseparable':",
    "together": "Full voice, fast, smiling and delighted, laughing a little on 'licked his face', then proud and "
                "strong on 'guarded him':",
    "why": "Full voice, warm and amazed, like sharing a sweet secret, not quiet:",
    "end": "Full voice, warm and heartfelt, a little emotional but not sad and not slow, smiling on the last words:",
}

SCRIPT = " ".join(t for _, t in LINES)

# v3 (Dec 16, user: "use the same narrator voice as the monkey video, rebuild it mostly like the monkey video"):
# ONE take of the whole script with the Punch v3 storyteller direction (episodes/punch_tribute/script.py), Fenrir.
DIRECTION = ("Read this like our energetic YouTube explainer Shorts: fast, expressive and fun, like a young YouTuber "
             "telling a crazy true story to a friend, big pitch swings, amazed on 'TORTOISE', worried on 'in the "
             "ocean', playful on 'His name? Owen.' and 'He hissed', excited on 'inseparable'. Then on 'Sometimes "
             "family' a little calmer, warm and sincere, not crying:")

# v4 (user, Dec 16: "duyguları daha doruklarda yaşasın sesi"): same storyteller, every emotion pushed to its peak
DIRECTION_V4 = ("Read this like a young YouTuber telling the most emotional true story of their life, full voice the whole "
                "time, never whispering, HUGE emotion swings: heartbroken on 'lost his whole family', then SHOUTING in "
                "total amazement on 'A 100-year-old TORTOISE!', scared and urgent on 'all alone... in the ocean', huge "
                "relief on 'just in time', bursting with joy on 'His name? Owen.', shocked and offended on 'He hissed... "
                "and walked away', determined on 'Owen didn't give up', overjoyed on 'inseparable', laughing with love on "
                "'licked his face', then deeply moved, warm and from the heart on 'Sometimes family isn't who you're "
                "born with... it's who you find.':")
