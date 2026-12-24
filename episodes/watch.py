"""Let Gemini watch (and hear) a video and answer questions about it. The user allowed this for their own videos (24 Dec 2026); a file is
sent to Google, so nothing else private goes with it: no names, no metadata.

usage: python -m episodes.watch <file.mp4 | YouTube link> <out prefix> [question.txt ...]      -> build/watch/<prefix>_<question>.txt
"""
import base64
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "build", "watch")
MODELS = ["gemini-3.8-flash", "gemini-3.7-flash", "gemini-3.6-flash", "gemini-3.5-flash", "gemini-3-flash-preview", "gemini-3.5-flash-lite"]
FPS = 5     # the default is 1 frame a second, which misses fast action
ASK = {
    "story": "You see this short video for the first time, on a phone, and nobody told you anything about it. Watch it with sound. 1) Tell the story as you understood it, beat by beat with timestamps (m:ss). 2) List every moment "
             "where you were confused or could not tell what was happening. 3) What did you feel, and when? 4) Did any joke land? Which? Only report what you really see and hear; say 'not sure' when you are not.",
    "sound": "Listen to this video carefully; the sound matters most. 1) Describe the music section by section with timestamps: instruments, mood, does it fit the picture? 2) List the sound effects you hear with timestamps. 3) Name anything "
             "unpleasant: hiss, crackle, clipping, harsh or cheap-sounding instruments, wrong notes, effects too loud or too quiet, abrupt cuts, dead silence. 4) Rate the sound 1-10 and give the three most useful fixes. Be strict and concrete.",
    "critic": "You are a strict editor of vertical shorts. Watch this video with sound. 1) First 3 seconds: would a stranger stop scrolling, and why? 2) Give every timestamp where viewers would probably swipe away, and the reason. 3) Judge "
              "camera, light, character acting, pacing and ending, each 1-10 with one concrete reason. 4) The five changes that would help most, most important first. Do not flatter.",
}


def part(src):
    if src.startswith("http"):
        return {"file_data": {"file_uri": src}}
    small = os.path.join(OUT, "small.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-map_metadata", "-1", "-vf", "scale=540:-2", "-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-c:a", "aac", "-b:a", "160k", small], check=True)
    assert os.path.getsize(small) < 14e6, "too big to send inline"
    return {"inline_data": {"mime_type": "video/mp4", "data": base64.b64encode(open(small, "rb").read()).decode()}, "video_metadata": {"fps": FPS}}


def ask(p, q):
    body = json.dumps({"contents": [{"parts": [p, {"text": q}]}]}).encode()
    log = []
    for m in MODELS:
        r = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent", body, {"Content-Type": "application/json", "x-goog-api-key": "dummy"})
        try:
            d = json.load(urllib.request.urlopen(r, timeout=110))
            return m, "".join(x.get("text", "") for x in d["candidates"][0]["content"]["parts"])
        except urllib.error.HTTPError as e:
            log.append(f"{m}: {e.code} {e.read()[:160]!r}")
        except Exception as e:
            log.append(f"{m}: {e!r}")
        time.sleep(1)
    return None, "\n".join(log)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    src, name = sys.argv[1], sys.argv[2]
    qs = {os.path.basename(f)[:-4]: open(f).read() for f in sys.argv[3:]} or ASK
    p = part(src)
    with ThreadPoolExecutor(3) as ex:
        for (k, _), (m, a) in zip(qs.items(), ex.map(lambda kv: ask(p, kv[1]), qs.items())):
            open(os.path.join(OUT, f"{name}_{k}.txt"), "w").write(f"[{m}]\n{a}\n")
            print("=" * 20, k, m, "\n" + a, "\n")
