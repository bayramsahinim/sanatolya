"""Character lines (not the narrator): mom (female voice) and the little one's yell. usage: python3 yumurta/stories/young-en/make_lines.py [model]"""
import json, os, sys
sys.path.insert(0, '.')
from cinecode import tts
CFG = json.load(open('config/narrator_voice.json'))
model = sys.argv[1] if len(sys.argv) > 1 else CFG['model']
OUTD = 'assets/audio/tts_young/lines'; os.makedirs(OUTD, exist_ok=True)
LINES = {
    'mom_sure': ('Kore', "Say it as an exhausted, worn-out American mom on the couch, flat, sighing, totally done, not looking up:\n\nSure... whatever."),
    'mom_never': ('Kore', "Say it as a warm, doting American mom talking to her adorable little baby, sweet and soft, a little sing-song:\n\nYou'd never."),
    'kid_hey': ('Leda', "Say it as a small, cranky little kid yelling at his cousin, loud, short and whiny:\n\nHEEEY!"),
}
for k, (v, txt) in LINES.items():
    p = f"{OUTD}/{k}_{model}.wav"
    if not os.path.exists(p): tts.synth(txt, p, model, voice=v)
    print(p)
