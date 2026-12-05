"""Narration for the paradox of choice. usage (repo root): python3 yumurta/stories/choice-en/make_voice.py [model]"""
import json, os, sys
sys.path.insert(0, '.')
from cinecode import tts
D = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open('config/narrator_voice.json'))
NOTES = ("Read the transcript at a brisk pace in a warm, curious, engaging young American male voice, like a viral 'paradox' YouTube Short: "
         "relatable and conversational, talking straight to a friend. Fast and fluid, almost no pauses between sentences. "
         "A knowing, teasing 'right?' on the first line, an intriguing 'Let me explain.', surprise on 'Only about three percent.', "
         "a soft drop on 'Here's the twist.', and a friendly challenge on the last line.")
lines = [l.strip() for l in open(os.path.join(D, 'voice', 'script.txt')) if l.strip()]
txt = NOTES + "\n\n#### TRANSCRIPT\n" + "\n\n".join(lines)
model = sys.argv[1] if len(sys.argv) > 1 else CFG['model']
OUTD = 'assets/audio/tts_' + os.path.basename(D).replace('-en', '').replace('-', '_')
os.makedirs(OUTD, exist_ok=True)
p = f"{OUTD}/take_{model}_{tts.text_hash(txt, CFG['voice'], model)}.wav"
a = tts.synth(txt, p, model, voice=CFG['voice'])
print(p, len(a) / tts.SR)
