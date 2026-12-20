"""Voices for Kimse Bilmeyecek ep. 3 (shared pipeline: episodes/kimse_bilmeyecek/voicekit.py).

One take per character in the same Gemini voices as ep. 1-2 (Zehra and Nermin on the 2.5 model, as their ep. 2
pick-ups that worked; Kenan on 3.1).
usage: python -m episodes.kimse_bilmeyecek_3.voice   -> build/kimse_bilmeyecek_3/lines/*.wav + timeline.json
"""
import os

from episodes.kimse_bilmeyecek import voicekit
from episodes.kimse_bilmeyecek_3.script import ACTING, EMO, LINES, TAKES, VOICES  # noqa: F401 (config for voicekit)

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TAKE_DIR = os.path.join(ROOT, "assets", "audio", "tts_kimse3")
BUILD = os.path.join(ROOT, "build", "kimse_bilmeyecek_3")
MODEL = "gemini-3.1-flash-tts-preview"
# Kaan and the man on the phone went to 2.5 as well: the 3.1 model's free daily quota ran out after Kenan's take
TAKE_MODEL = {"zehra": "gemini-2.5-flash-preview-tts", "nermin": "gemini-2.5-flash-preview-tts",
              "kaan": "gemini-2.5-flash-preview-tts", "adam": "gemini-2.5-flash-preview-tts",
              "zehra_b": "gemini-2.5-flash-preview-tts"}
TAKE_VER = {}
TEMPO = 1.08          # ep. 2 at 5 % was still "a touch slow" on the user's own watch; ep. 3 a little brisker
GAP_SCALE = 0.85
HOOK_TEMPO = 1.0
MAX_PAUSE = 0.3
PAUSE_KEEP = {"kenan": 0.5, "zehra": 0.5, "nermin": 0.5, "adam": 0.5}
LEAD_IN = 0.15
LEVEL = {"hook": 0.5, "uyuyor": -1.0, "yasiyor": -1.5, "nazli": -0.5}
EXTERNAL = {}
LINE_TAKE = {"sabah": "zehra_b"}

if __name__ == "__main__":
    import sys
    voicekit.build(sys.modules[__name__])
