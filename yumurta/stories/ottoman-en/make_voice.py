"""Narration for the long-form Ottoman history, in chunks (one TTS request per chunk; cached, so a rerun only spends quota
on the chunks that are missing). usage (repo root): python3 yumurta/stories/ottoman-en/make_voice.py [model] [chunk ...]
Writes voice/script.txt (spoken lines only) and assets/audio/tts_ottoman/chunkNN_<model>_<hash>.wav"""
import json, os, re, sys
sys.path.insert(0, '.')
from cinecode import tts
D = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open('config/narrator_voice.json'))
NOTES = ("Narrator of a witty YouTube history documentary in a cartoon style. Voice: young adult American male, energetic "
         "but natural, clean and bright, medium pace, lightly sarcastic and clever, a storyteller who loves this story. "
         "Not deep, not booming, not a movie-trailer voice, never shouting. Dark moments (executions, war, massacres) are "
         "told plainly and seriously, without jokes. Lines in double quotes are short comic dialogue between historical "
         "characters: perform each quote as a slightly different character voice (same speaker, just a different tone), "
         "quick and deadpan. Dates and names clear. Leave a short pause between lines and a longer pause between paragraphs.\n"
         "Speak only the transcript below, nothing else. Do not add or repeat any words.")
src = open(os.path.join(D, 'voice', 'script_src.txt')).read()
chaps = []                                   # [(n, title, [lines])]
for block in re.split(r'^== ', src, flags=re.M)[1:]:
    head, *rest = block.splitlines()
    n, title = head.split(' ', 1)
    chaps.append((int(n), title, [l.strip() for l in rest if l.strip() and not l.startswith('#')]))
GROUPS = [[0, 1], [2, 3], [4], [5, 6], [7, 8], [9, 10], [11]]
open(os.path.join(D, 'voice', 'script.txt'), 'w').write('\n'.join(l for _, _, L in chaps for l in L) + '\n')
json.dump([[n, t, len(L)] for n, t, L in chaps], open(os.path.join(D, 'voice', 'chapters.json'), 'w'))
args = sys.argv[1:]
model = args.pop(0) if args and not args[0].isdigit() else CFG['model']
want = [int(a) for a in args] or range(len(GROUPS))
OUTD = 'assets/audio/tts_ottoman'; os.makedirs(OUTD, exist_ok=True)
for gi in want:
    lines = [l for n, _, L in chaps if n in GROUPS[gi] for l in L]
    paras, cur = [], []
    for l in lines: cur.append(l)
    txt = "### DIRECTOR'S NOTES\n" + NOTES + "\n\n#### TRANSCRIPT\n" + "\n".join(lines)
    p = f"{OUTD}/chunk{gi:02d}_{model}_{tts.text_hash(txt, CFG['voice'], model)}.wav"
    if os.path.exists(p): print('cached', p); continue
    a = tts.synth(txt, p, model, voice=CFG['voice'])
    print(p, round(len(a) / tts.SR, 1), flush=True)
