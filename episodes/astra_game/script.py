"""Just Needy short: "You Can Now Make a Game With ONE Sentence" (GPT-6.3 Astra, vertical, ~35 s).

Approved recipe (STYLE_GUIDE.md "Voice and sound"): one TTS take per line with its own emotion, designed loud/quiet
moves after the compressor, music that follows the mood, a cold-open hook, a loop back to line 1.

Facts (checked 13 Dec 2026; OpenAI's launch post "Introducing GPT-6.3 Astra" + press/creator coverage):
- GPT-6.3 Astra: new ChatGPT flagship, released Dec 11, 2026, for Plus, Pro, Business, Edu, Enterprise (no free plan
  mentioned) and the API.
- Creators report playable browser games from one prompt (sometimes plus one follow-up), e.g. a GTA-style open world
  in Three.js. Creator claims, not controlled tests -> said as "people are building", never "I did".
- Understands video and audio directly ("process sound directly", "movements too subtle to notice in still frames",
  can "revisit a few seconds ... at a higher frame rate"). OpenAI: "substantially better at creating and editing
  videos and animations".
- "increasing GPT-6.3 Astra usage by 3x compared to GPT-6.2 Astra for ChatGPT Plus, Pro, and Business users".
  Token efficiency comes from customer quotes (Datadog: "almost half the tokens") -> "companies say".
- Limitations: can still misread speech/motion/timing; OpenAI notes some evaluation regressions.
"""

TITLE = "Can You REALLY Make a Game With ONE Sentence Now?"

LINES = [
    ("hook",  "This whole game... came from ONE sentence?! NO WAY! NO WAY!"),
    ("show",  "Watch this! Make me a racing game. Boom! A space shooter. BOOM! A game where my cat destroys the "
              "city... Bro. That's terrifying."),
    ("know",  "It's the new ChatGPT, GPT-6.3 Astra. It just dropped, and people are typing one prompt and getting "
              "playable games, right in the browser!"),
    ("gta",   "Making a big game used to take hundreds of people and YEARS. GTA fans waited thirteen years for "
              "a new one! Now? ONE sentence. Okay okay, it's not GTA... but STILL! A whole new era just started!"),
    ("catch", "The catch? It's not on the free plan, and it still glitches sometimes."),
    ("big",   "Text, then pictures, then videos, and now whole games! WHAT'S NEXT?!"),
    ("joke",  "Probably making my videos. Wait."),
    ("end",   "So what game would YOU make with one sentence? Tell me, hit like before it replaces me, and"),
]

LINE_DIRECTION = {
    "hook": "Full, loud voice, a young gamer losing his mind. Start low and stunned, almost not believing it, on "
            "'This whole game...', then louder and shocked on 'came from ONE sentence?!', then SHOUT 'NO WAY!' in total "
            "shock, and the second 'NO WAY!' even louder and longer, laughing in disbelief:",
    "show": "Full loud voice, hyped and fast like showing friends a magic trick. Type-talk each game request quickly, "
            "then SHOUT 'Boom!' like an explosion, the second 'BOOM!' even LOUDER and longer, BOOOOM. Then stop, stunned "
            "and slow on 'A game where my cat destroys the city...', then a shocked 'Bro.' and finish half-scared, "
            "half-laughing on 'That's terrifying.':",
    "know": "Fast, excited, full voice, like a young gaming YouTuber sharing huge news with friends:",
    "gta": "Full voice, clear mood changes. 1) Slow, heavy and serious like a sad documentary narrator on 'Making a "
           "big game used to take hundreds of people and YEARS.' 2) Fake-outraged and dramatic on 'GTA fans waited "
           "thirteen years for a new one!' 3) Short stunned pause, then a mind-blown SHOUT on 'Now? ONE sentence.' "
           "4) Quick, sheepish laugh on 'Okay okay, it's not GTA...' 5) LOUD and hyped on 'but STILL!' 6) Epic and "
           "inspired like a movie trailer on 'A whole new era just started!':",
    "catch": "Full, clear voice, NOT quiet: suddenly dry and deadpan, unimpressed:",
    "big": "Building up, faster and louder with each step, then SCREAM the last two words in total disbelief:",
    "joke": "Full, clear voice, NOT a whisper and not quiet: slow and suspicious, then a sudden worried "
            "realization on the last word:",
    "end": "Quick, upbeat and friendly with a nervous laugh. The line ENDS with the word 'and' - you must say that "
           "last 'and' out loud, rising, as if the sentence continues:",
}

SCRIPT = " ".join(t for _, t in LINES)
