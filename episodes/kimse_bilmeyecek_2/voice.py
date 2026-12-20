"""Voices for Kimse Bilmeyecek ep. 2 (shared pipeline: episodes/kimse_bilmeyecek/voicekit.py).

usage: python -m episodes.kimse_bilmeyecek_2.voice   -> build/kimse_bilmeyecek_2/lines/*.wav + timeline.json
"""
import os

from episodes.kimse_bilmeyecek import voicekit
from episodes.kimse_bilmeyecek_2.script import ACTING, EMO, LINES, TAKES, VOICES  # noqa: F401 (config for voicekit)

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TAKE_DIR = os.path.join(ROOT, "assets", "audio", "tts_kimse2")
BUILD = os.path.join(ROOT, "build", "kimse_bilmeyecek_2")
MODEL = "gemini-3.1-flash-tts-preview"
# v2: Nermin on 2.5-flash (3.1 read her bracketed stage directions aloud; 2.5 does not, checked in ep. 1)
TAKE_MODEL = {"nermin": "gemini-2.5-flash-preview-tts", "zehra2": "gemini-2.5-flash-preview-tts"}
# zehra2 v2: v1 (3.1) left seconds of silence and whispered the last line
TAKE_VER = {"nermin": "v2", "zehra2": "v2"}
TEMPO = 1.08          # ep. 1 v3b: a light tempo-up (atempo keeps the pitch); the user found the lines slow
HOOK_TEMPO = 1.08
MAX_PAUSE = 0.2
PAUSE_KEEP = {"kenan": 0.45}
LEAD_IN = 0.15
# mix intent on top of the acting: shouts a bit up, the low menacing lines a bit down (never inaudible)
LEVEL = {"acilis": 2.0, "acilis2": 2.5, "hook": 1.0,  "bak": 2.0, "kovacak": 2.5, "tehdit": -1.0, "sustu": -1.0, "demek": -1.5, "yaklassin": -1.0}
EXTERNAL = {}
# the jetty beat was rewritten after the first cut: its three new lines come from a pick-up take
# cold open: Selin's outburst from the breakfast scene, played first
REUSE = {"acilis": ("bak", 3), "acilis2": ("kovacak", 0)}
LINE_TAKE = {"olmedi": "zehra2", "tekle": "zehra2", "konu": "zehra2", "pencere": "zehra2"}

if __name__ == "__main__":
    import sys
    voicekit.build(sys.modules[__name__])
