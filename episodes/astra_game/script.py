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
    ("hook",  "Wait, can you really make a whole game with just ONE sentence now? Yes. YES YOU CAN!"),
    ("know",  "It's the new ChatGPT, GPT-6.3 Astra. It just dropped, and people are typing one prompt and getting "
              "playable games, right in the browser!"),
    ("video", "And it can watch videos now! It hears the sound, sees the motion, and even rewatches the tricky part "
              "like an instant replay!"),
    ("quota", "Paid users get three times more uses, and companies say it eats way fewer tokens."),
    ("catch", "The catch? No free plan, and it still messes up sometimes."),
    ("big",   "Text, then pictures, then videos, and now whole games! WHAT'S NEXT?!"),
    ("joke",  "Probably making my videos. Wait."),
    ("end",   "So what game would you make? Tell me, hit like before it replaces me, and"),
]

LINE_DIRECTION = {
    "hook": "Full, loud voice the whole time. Start curious and doubtful on the question, then a short beat, then "
            "EXPLODE with amazement and joy on 'Yes. YES YOU CAN!':",
    "know": "Fast, excited, full voice, like a young gaming YouTuber sharing huge news with friends:",
    "video": "Full voice, amazed and getting more and more impressed with each phrase, like you can't believe the "
             "list keeps going:",
    "quota": "Full voice, smug and sly, grinning, like you're telling a secret deal:",
    "catch": "Full, clear voice, NOT quiet: suddenly dry and deadpan, unimpressed:",
    "big": "Building up, faster and louder with each step, then SCREAM the last two words in total disbelief:",
    "joke": "Full, clear voice, NOT a whisper and not quiet: slow and suspicious, then a sudden worried "
            "realization on the last word:",
    "end": "Quick, upbeat and friendly with a nervous laugh. The line ENDS with the word 'and' - you must say that "
           "last 'and' out loud, rising, as if the sentence continues:",
}

SCRIPT = " ".join(t for _, t in LINES)
