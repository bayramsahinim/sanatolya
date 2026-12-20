"""Voices for Kimse Bilmeyecek ep. 2, revision 2 (shared pipeline: episodes/kimse_bilmeyecek/voicekit.py).

The published ep. 2 takes are reused as they are; the new lines come from pick-up takes in the same voices.
usage: python -m episodes.kimse_bilmeyecek_2r.voice   -> build/kimse_bilmeyecek_2r/lines/*.wav + timeline.json
"""
import os

from episodes.kimse_bilmeyecek import voicekit
from episodes.kimse_bilmeyecek_2r.script import ACTING, EMO, LINES, TAKES, VOICES  # noqa: F401 (config for voicekit)

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TAKE_DIR = os.path.join(ROOT, "assets", "audio", "tts_kimse2")
BUILD = os.path.join(ROOT, "build", "kimse_bilmeyecek_2r")
MODEL = "gemini-3.1-flash-tts-preview"
# each pick-up on the model of the character's published take, except Zehra: her 3.1 pick-up left seconds of silence
# and whispered (zehra2_v1), the 2.5 one was clean (zehra2_v2)
TAKE_MODEL = {"nermin": "gemini-2.5-flash-preview-tts", "nermin_r": "gemini-2.5-flash-preview-tts",
              "zehra_r": "gemini-2.5-flash-preview-tts",
              "zehra2": "gemini-2.5-flash-preview-tts", "zehra_b": "gemini-2.5-flash-preview-tts"}
TAKE_VER = {"nermin": "v2", "zehra2": "v2"}
TEMPO = 1.05          # natural pace was "a touch slow": a light 5 % (atempo, pitch unchanged)
GAP_SCALE = 0.85
HOOK_TEMPO = 1.0      # the opening line keeps its own pace (the pause in the middle is the point)
MAX_PAUSE = 0.3
# lines whose own pause (the "..." beat) must survive the pause tightening
PAUSE_KEEP = {"kenan": 0.45, "zehra_r": 0.6, "nermin_r": 0.5, "kenan_r": 0.5}
LEAD_IN = 0.15
LEVEL = {"hook": 0.5, "bak": 2.0, "neden": 1.0, "tehdit": -1.0, "sustu": -1.0, "demek": -1.5, "gec": -0.5,
         "elimi": -1.0}
EXTERNAL = {}
LINE_TAKE = {"pencere": "zehra2", "kopru1": "zehra_b", "kopru2": "zehra_b", "kopru3": "zehra_b",
             "hook": "zehra_r", "elimi": "zehra_r", "olmediyse": "zehra_r", "okadin": "zehra_r", "ozur": "zehra_r",
             "nedemek": "kenan_r", "nereden": "kenan_r", "asik": "selin_r", "neden": "selin_r",
             "biliyorum": "nermin_r", "gec": "nermin_r"}

if __name__ == "__main__":
    import sys
    voicekit.build(sys.modules[__name__])
