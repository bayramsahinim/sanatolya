# Gangsta v11 (1920x1080, 25 fps, 27.9 s)
Kinetic typography cut with moving footage of the artists. Sources only: the finished film, the song,
the lyric clip and the photos supplied by the project owner are **not** in this repository.

1. `clean.py`, `fill.py`, `lam.py`, `lam2.py`, `fix.py`, `fix2.py` - remove the old captions from the supplied clip (optical flow, then LaMa)
2. `rvm.py` - cut the artists out (Robust Video Matting); `sr.py` - sharpen to 1440x2560 (Real-ESRGAN)
3. `ph.py`, `ph2.py`, `gc.py` - cut-outs of the supplied photos
4. `e11.py` - camera, grading, words; `movie.py` - scenes and transitions (`s t1 t2` stills, `r a b` frames)
5. `run.sh` - render in parallel and add the sound; `sheet.py` - contact sheet and brightness jumps

Needs the modules of `../v10` (record, palms) and their picture credits still apply.
Car: "Cadillac (Stockholm Carsport Fair 2004).jpg", Wikimedia Commons, CC BY-SA 3.0 (cut out, graded).
Models: LaMa-ONNX (Carve), Robust Video Matting (PeterL1n), Real-ESRGAN general x4v3 (xinntao).
Fonts: New Rocker, Kaushan Script (OFL).
