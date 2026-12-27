# Tokyo Drift v13

The film shots no longer stutter.

- `timeline.py` finds doubled frames in the uploads, drops them, and gives every remaining frame its true film time.
- `movie.py` has the changed functions only and builds on `../v12`: `rn` runs a shot at an even speed in film time, `fr` returns the picture for any moment, drawn between two real frames by RIFE 4.9 (ONNX) and kept on disk.
- `inbetween_cache.py` lists the pictures the scenes will ask for and draws them before the render.
- `mazda_shot.py` takes out and paints a clear drift that replaces one hidden behind a van.
- `stutter_check.py` compares the movement from frame to frame in two versions.

Song, footage and pictures are not in the repository.
