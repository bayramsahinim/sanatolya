"""Narration for the I-am-your-phone story (same narrator as Troy / pink). usage (repo root): python3 yumurta/stories/<story>/make_voice.py [model]"""
import json, os, sys
sys.path.insert(0, '.')
from cinecode import tts
D = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open('config/narrator_voice.json'))
NOTES = ("The narrator is a smartphone speaking to its owner, who has died. Voice: young adult American male, warm, clean, "
         "quiet and intimate, never dramatic or theatrical; calm, slightly melancholy, like a soft confession late at night. "
         "The first line is a calm, chilling statement. Quoted messages ('Where are you?', 'Why aren't you picking up?', "
         "'For God's sake, call me.') read a little more urgent, like reading worried texts aloud, but not acted. "
         "The app facts (WhatsApp, Telegram, Google) clear and factual. 'I'm your phone.' a quiet reveal with a pause before it. "
         "'But not on goodbye.' soft. 'I searched. I thought.' slow, each its own beat. The last line gentle, a real question. "
         "Leave short pauses between lines (about a third of a second).\n"
         "Speak only the transcript below, nothing else.")
lines = [l.strip() for l in open(os.path.join(D, 'voice', 'script.txt')) if l.strip()]
txt = "### DIRECTOR'S NOTES\n" + NOTES + "\n\n#### TRANSCRIPT\n" + "\n\n".join(lines)
model = sys.argv[1] if len(sys.argv) > 1 else CFG['model']
OUTD = 'assets/audio/tts_' + os.path.basename(D).replace('-en', '').replace('-', '_')
os.makedirs(OUTD, exist_ok=True)
p = f"{OUTD}/take_{model}_{tts.text_hash(txt, CFG['voice'], model)}.wav"
a = tts.synth(txt, p, model, voice=CFG['voice'])
print(p, len(a) / tts.SR)
