"""Rebuild only the sound of rendered parts (the picture is kept): new <part>.wav, and the part's mp4 remuxed.

    python -m episodes.zeus.remix level4 level5 ...
"""
import importlib
import pathlib
import subprocess
import sys

import soundfile as sf

from cinecode import audio as A


def remix(part):
    mod = importlib.import_module(f"episodes.zeus.{part}")
    mp4 = pathlib.Path(f"output/zeus/{part}/{part}.mp4")
    wav = mp4.with_suffix(".wav")
    sf.write(str(wav), mod.build_audio(), A.SR)
    tmp = mp4.with_name(part + "_remux.mp4")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(mp4), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-af", "volume=3dB", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "-movflags", "+faststart", str(tmp)], check=True)
    tmp.replace(mp4)
    print(part, "ok")


if __name__ == "__main__":
    for p in sys.argv[1:]:
        remix(p)
