"""Generate the sip keyframes (mug at lips / halfway) with Gemini image editing.

    python -m episodes.campfire_loop.keyframes SOURCE_IMAGE OUT_DIR
"""
import base64, json, sys, urllib.request
from pathlib import Path

MODEL = "gemini-3-pro-image"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"

KEEP = ("Edit this exact painting. Keep the framing, composition, camera, lighting, colors, "
        "art style and every other element exactly identical (forest, moon, river, dragon, scarf, "
        "fire, rocks, lantern, sword, cloak, armor, legs). Only the knight's head, hands and the "
        "mug may change. Same knight, same face, same hair, same beard. ")
POSES = {
    "lips": KEEP + "The knight lifts the same ceramic mug to his lips and is taking a calm sip of "
            "hot coffee, eyes gently closed, head tilted slightly down toward the mug, both hands "
            "still holding the mug. A thin wisp of steam.",
    "half": KEEP + "The knight is halfway through raising the same ceramic mug toward his mouth: "
            "the mug is a little higher and closer to his chin than in the original, his eyes "
            "are half closed, head tilting slightly down. Both hands still hold the mug.",
}


def gen(src, prompt, out):
    img = base64.b64encode(Path(src).read_bytes()).decode()
    mime = "image/webp" if src.endswith(".webp") else "image/png"
    body = {"contents": [{"parts": [{"inline_data": {"mime_type": mime, "data": img}}, {"text": prompt}]}],
            "generationConfig": {"responseModalities": ["IMAGE"],
                                 "imageConfig": {"aspectRatio": "16:9", "imageSize": "2K"}}}
    req = urllib.request.Request(URL, json.dumps(body).encode(),
                                 {"Content-Type": "application/json", "x-goog-api-key": "dummy"})
    d = json.load(urllib.request.urlopen(req, timeout=300))
    for p in d["candidates"][0]["content"]["parts"]:
        if "inlineData" in p:
            Path(out).write_bytes(base64.b64decode(p["inlineData"]["data"]))
            return out
    raise RuntimeError(json.dumps(d)[:500])


if __name__ == "__main__":
    src, od = sys.argv[1], Path(sys.argv[2])
    od.mkdir(parents=True, exist_ok=True)
    for k in sys.argv[3:] or POSES:
        print(gen(src, POSES[k], str(od / f"{k}.png")))
