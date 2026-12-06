"""Pre-delivery checks for the Silence of the Lambs Short.

usage: python -m episodes.lambs_silence.qa output/Silence_of_the_Lambs_Why_Lecters_Stare_Works_EN.mp4
"""
import json
import re
import subprocess
import sys

import numpy as np
import soundfile as sf

from episodes.lambs_silence import render as R
from episodes.lambs_silence.mix import NAME  # noqa: F401  (keeps names in one place)


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,r_frame_rate:format=duration",
                          "-of", "json", path], capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def db(a):
    return 20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9)


def main(path):
    ok = True

    def check(cond, msg):
        nonlocal ok
        print(("PASS " if cond else "FAIL ") + msg)
        ok &= bool(cond)

    info = probe(path)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    dur = float(info["format"]["duration"])
    check(v["width"] == 1080 and v["height"] == 1920, f"resolution {v['width']}x{v['height']}")
    check(v["r_frame_rate"] == "30/1", f"frame rate {v['r_frame_rate']}")
    check(any(s["codec_type"] == "audio" for s in info["streams"]), "audio track present")
    check(50 <= dur <= 65, f"duration {dur:.2f}s (target ~60 s)")
    check(R.E("hook1") < 4.0 and R.E("hook2") < 7.0,
          f"hook line done by {R.E('hook1'):.2f}s, payoff by {R.E('hook2'):.2f}s")
    # every shot has enough source footage or is intentionally held
    for sh in R.shots():
        need = sh.src0 + (min(sh.t1, R.DUR) - max(sh.t0, 0)) * sh.speed
        have = R.footage.clip(sh.clip).dur
        check(need <= have + 0.6, f"shot {sh.clip:9s} needs {need:.2f}s of {have:.2f}s source")
    for t0, t1, words in R.CAPS.chunks:
        if t1 - t0 < 0.3:
            check(False, f"caption phrase on screen too briefly: {' '.join(w[0] for w in words)}")
    check(all(len(" ".join(w[0] for w in c[2])) <= 26 for c in R.CAPS.chunks), "caption phrases short (<= 26 chars)")
    check(R.DUR <= 61, f"timeline {R.DUR:.1f}s")
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", out)
    tp = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", out)
    if m:
        check(-16 <= float(m[-1]) <= -12, f"integrated loudness {m[-1]} LUFS")
    if tp:
        check(float(tp[-1]) <= -0.5, f"true peak {tp[-1]} dBFS")
    vo, sr = sf.read(f"{R.BUILD}/voice_polished.wav")
    mx, _ = sf.read(f"{R.BUILD}/mix.wav")
    def active_db(a):  # speech frames only, so deliberate pauses don't count as quiet delivery
        fr = a[: len(a) // 480 * 480].reshape(-1, 480)
        r = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)
        act = r[r > r.max() - 25]
        return 10 * np.log10((10 ** (act / 10)).mean())
    lv = [active_db(vo[int(x["start"] * sr):int(x["end"] * sr)]) for x in R.TL.values()]
    check(max(lv) - min(lv) <= 2.5, f"narration level spread across lines {max(lv) - min(lv):.1f} dB (<= 2.5, active speech)")
    check(np.abs(mx).max() < 0.99, f"no clipping (mix peak {np.abs(mx).max():.2f})")
    # the music really drops away in the silence beat
    a, b = R.bite_time("thanks", 85.6), R.bite_time("thanks", 86.45)   # the stare, after the whisper
    gap = db(mx[int(a * sr):int(b * sr)])
    speech = np.mean([db(mx[int(x["start"] * sr):int(x["end"] * sr)]) for x in R.TL.values()])
    check(b - a > 0.3 and speech - gap >= 30, f"silence beat is near-silent ({gap:.1f} dB vs speech {speech:.1f} dB)")
    print("ALL CHECKS PASSED" if ok else "SOME CHECKS FAILED")
    return ok


if __name__ == "__main__":
    sys.exit(0 if main(sys.argv[1]) else 1)
