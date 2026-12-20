"""Voices for Kimse Bilmeyecek ep. 3 (shared pipeline: episodes/kimse_bilmeyecek/voicekit.py).

One take per character in the same Gemini voices as ep. 1-2, on the 2.5 model.
usage: python -m episodes.kimse_bilmeyecek_3.voice   -> build/kimse_bilmeyecek_3/lines/*.wav + timeline.json
"""
import os

from episodes.kimse_bilmeyecek import voicekit
from episodes.kimse_bilmeyecek_3.script import ACTING, EMO, LINES, TAKES, VOICES  # noqa: F401 (config for voicekit)

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TAKE_DIR = os.path.join(ROOT, "assets", "audio", "tts_kimse3")
BUILD = os.path.join(ROOT, "build", "kimse_bilmeyecek_3")
MODEL = "gemini-3.1-flash-tts-preview"
# the free tier allows 10 requests a day per model; the rewrite's last two takes (adam_c, kenan_c) wait for the reset
TAKE_MODEL = {k: "gemini-2.5-flash-preview-tts" for k in ("zehra", "kaan", "zehra_c", "nermin_c")}
TAKE_MODEL["adam_c"] = "gemini-2.5-flash-preview-tts"   # as his first take
# Kenan stays on 3.1, the model of all his earlier takes (ep. 2 and the first cut of ep. 3)
TAKE_VER = {}
TEMPO = 1.08          # ep. 2 at 5 % was still "a touch slow" on the user's own watch; ep. 3 a little brisker
GAP_SCALE = 0.85
HOOK_TEMPO = 1.0
MAX_PAUSE = 0.3
PAUSE_KEEP = {"zehra_c": 0.5, "nermin_c": 0.5, "kenan_c": 0.5, "adam_c": 0.5}
LEAD_IN = 0.15
LEVEL = {"hook": 0.5, "uyuyor": -1.0, "kizi": -0.5}
EXTERNAL = {}
LINE_TAKE = {l: "zehra_c" for l in ("hook", "dinle", "yolladi", "sabah", "neden", "anladim", "kopru3", "agabey")}

if __name__ == "__main__":
    import sys
    voicekit.build(sys.modules[__name__])
