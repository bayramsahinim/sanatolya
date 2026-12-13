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

TITLE = "You Can Now Make a Game With ONE Sentence"

LINES = [
    ("hook",  "You type ONE sentence, and AI makes you a GTA game!"),
    ("know",  "It's the new ChatGPT, GPT-6.3 Astra, it just dropped, and people are building playable games with "
              "one prompt, right in the browser."),
    ("video", "And it can watch videos now, it hears the sound, sees the motion, rewatches the tricky part like an "
              "instant replay, and OpenAI says it's way better at editing them too."),
    ("quota", "Best part? Paid users get three times more uses, and companies say it eats way fewer tokens."),
    ("catch", "The catch? No free plan, and it still messes up sometimes."),
    ("big",   "AI went from text, to pictures, to watching videos and building games! WHAT'S NEXT?!"),
    ("joke",  "Probably making my videos. Wait."),
    ("end",   "So yeah, now you know, hit like before it replaces me, and"),
]

LINE_DIRECTION = {
    "hook": "Start slow and stunned, almost not believing it, then explode with amazement on the last part:",
    "know": "Fast, excited, like a young gaming YouTuber sharing big news with friends:",
    "video": "Amazed and getting more and more impressed with each phrase, like you can't believe the list keeps "
             "going:",
    "quota": "Smug and sly, like you're telling a secret deal, grinning:",
    "catch": "Suddenly flat, dry and deadpan, unimpressed:",
    "big": "Building up, faster and louder with each step, then SCREAM the last two words in total disbelief:",
    "joke": "Very quiet, slow, suspicious whisper, then a sudden worried realization on the last word:",
    "end": "Quick, upbeat and friendly with a nervous laugh, and keep going on the final word as if the sentence "
           "continues:",
}

SCRIPT = " ".join(t for _, t in LINES)
