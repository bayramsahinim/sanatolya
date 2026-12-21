"""Narration for the short-people story (same narrator as Troy / pink). usage (repo root): python3 yumurta/stories/<story>/make_voice.py [model]"""
import json, os, sys
sys.path.insert(0, '.')
from cinecode import tts
D = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open('config/narrator_voice.json'))
NOTES = ("Narrator of a viral comedy YouTube Short. Young adult American male, HIGH energy, fast, punchy and excited, "
         "slightly sarcastic and conversational, grinning the whole time, like telling a friend the funniest secret. "
         "The first line is an exciting hook. Big emphasis on 'BONK', 'Zero' and 'popcorn'; a tiny comic pause before each punchline. "
         "'One kid's ticket, please.' in a cute, innocent little voice. Keep pauses between lines very short. Never shouting.")
lines = [l.strip() for l in open(os.path.join(D, 'voice', 'script.txt')) if l.strip()]
txt = NOTES + "\nRead aloud exactly this text and nothing else:\n\n" + "\n".join(lines)
model = sys.argv[1] if len(sys.argv) > 1 else CFG['model']
OUTD = 'assets/audio/tts_' + os.path.basename(D).replace('-en', '').replace('-', '_')
os.makedirs(OUTD, exist_ok=True)
p = f"{OUTD}/take_{model}_{tts.text_hash(txt, CFG['voice'], model)}.wav"
a = tts.synth(txt, p, model, voice=CFG['voice'])
print(p, len(a) / tts.SR)
