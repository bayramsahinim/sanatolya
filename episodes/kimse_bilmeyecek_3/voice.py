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
TAKE_MODEL = {k: "gemini-2.5-flash-preview-tts"
              for k in ("zehra", "kaan", "zehra_c", "nermin_c", "zehra_d", "nermin_d", "kaan_d", "zehra_e")}
TAKE_MODEL["adam_c"] = "gemini-2.5-flash-preview-tts"   # as his first take
# Kenan stays on 3.1, the model of all his earlier takes (ep. 2 and the first cut of ep. 3)
TAKE_VER = {}
TEMPO = 1.08          # ep. 2 at 5 % was still "a touch slow" on the user's own watch; ep. 3 a little brisker
GAP_SCALE = 0.85
HOOK_TEMPO = 1.0
MAX_PAUSE = 0.3
PAUSE_KEEP = {k: 0.5 for k in ("zehra_c", "nermin_c", "kenan_c", "adam_c", "zehra_d", "nermin_d", "kaan_d", "zehra_e")}
LEAD_IN = 0.15
LEVEL = {"hook": 0.5, "uyuyor": -1.0}
EXTERNAL = {}
# zehra_c still holds the dropped line "...adam yollamıştı." right before "Sabah": cut from "Sabah"
HEAD_CUT = {"sabah": 1}
# every line names its take (rev. 2 added zehra_d, nermin_d, kaan_d for the new and changed lines)
LINE_TAKE = {l: "zehra_c" for l in ("hook", "dinle", "sabah", "neden", "anladim")}
LINE_TAKE.update({l: "zehra_e" for l in ("yuruyus", "yaparsa", "zorunda", "umarim", "kapattim")})
LINE_TAKE.update({l: "zehra_d" for l in ("aglama", "yapmayin", "agabey")})
LINE_TAKE.update({"yolladim": "nermin_d", "bak": "nermin_d", "cay": "nermin_c", "gorecek": "nermin_c",
                  "uyuyor": "adam_c", "nisan": "kaan_d", "seviyorum": "kaan_d", "ne": "kaan_d"})

if __name__ == "__main__":
    import sys
    voicekit.build(sys.modules[__name__])
