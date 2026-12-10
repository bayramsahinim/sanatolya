"""Just Needy short: "The Creeper Is a Broken Pig" (vertical, ~42 s).

Built on the reference "X is a fraud" opener (Oreo: "OREO / IS A / FRAUD"), the measured rules in
STYLE_GUIDE.md (~4 words/s, run-on sentences, a personal "yeah, I know" line, one outburst, one aside joke),
the joking like-ask that worked on the Minecraft 7x Short, and a loop: the last line ends on "and".

Facts (Minecraft Wiki "Creeper", quoting Minecraft.net "Meet Creeper" and Notch's 2009 IRC log):
- 20 Aug 2009: a failed pig model is shown; Notch: "it looks creepier when animated ... I'll keep it for a
  creepy creature". Jens Bergensten: "it was supposed to be the pig, but Notch mixed the height and the width
  values ... so it's standing up instead of lain horizontally. But it did have the AI behaviour of looking at
  the player. So he just thought it was extremely creepy ... So he decided to keep it as a monster. He wrote
  that a friend said it would be cool if it exploded".
- Notch's own account (pre-2012 documentary clip): tall instead of long, "four little feet".
- Creepers flee from cats and ocelots within 6 blocks.
"""

TITLE = "The Creeper Is Just a Broken Pig"

LINES = [
    ("hook",  "The Creeper is a fraud, because it's literally just a broken pig."),
    ("know",  "And yeah, I know, it's the scariest thing in Minecraft, but back in 2009, Notch was coding the pig, "
              "and he accidentally mixed up its height and width,"),
    ("tall",  "so instead of a cute little pig lying down, he got this tall, skinny thing standing up on four tiny legs,"),
    ("stare", "and since it still had the AI that looks at the player, it just walked around staring at you, "
              "which was so creepy that he kept it as a monster."),
    ("boom",  "Then a friend said it would be cool if it exploded, and that was the entire design meeting."),
    ("rant",  "My house! My diamonds! Blown up by a pig!"),
    ("cats",  "And the best part? This nightmare pig is terrified of cats, it literally runs away from them."),
    ("end",   "So yeah, now you know, the scariest monster in gaming is just a pig with a typo, "
              "so hit like before it finds your house, and"),
]

SCRIPT = " ".join(t for _, t in LINES)

DIRECTION = ("Say this fast, sarcastic and high energy, like a young YouTuber ranting in a comedy Short, big pitch "
             "swings, dramatic on 'broken pig', explode on 'My house! My diamonds!', smug on the cats part, and keep "
             "going on the last 'and':")
