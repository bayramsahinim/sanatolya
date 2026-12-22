"""Mouth levels (0, 1, 2) per frame from the finished narration -> build/enderman_hi/env.json (read by world/shots.js)."""
import json

import numpy as np

from cinecode import tts

B = "build/enderman_hi/"


def main():
    x = tts.read_wav(B + "voice.wav")
    n = int(json.load(open(B + "timing.json"))["duration"] * 30) + 2
    e = np.zeros(n)
    for k in range(n):
        q = x[int(max(0, k / 30 - .02) * 24000):int((k / 30 + .03) * 24000)]
        e[k] = np.sqrt(np.mean(q ** 2)) if len(q) > 100 else 0
    r = np.percentile(e[e > .01], 70)
    json.dump([int(0 if v < .25 * r else 1 if v < .95 * r else 2) for v in e], open(B + "env.json", "w"))


if __name__ == "__main__":
    main()
