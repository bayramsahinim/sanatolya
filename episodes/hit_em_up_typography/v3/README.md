# Hit 'Em Up – version 3

Version 2 with plain lettering and a cleaner, larger picture (2560×1440).

- No outline or backing behind any word: words stand on the white page, or directly on dark cloth.
- Words are drawn on the page before the film, so people stand in front of them.
- `sr.py` restores each frame: fuse with its neighbours, remove H.264 damage, enlarge. `ov.py` converts the models.
- `slow.py` makes in-between frames for the slow ending. `render.sh`, `join.sh` render and join.
- `words.py` holds time and place of each word (words left out).

Restoration models: 1xDeH264_realplksr and 4xNomosWebPhoto_RealPLKSR by Philip Hofmann (CC BY 4.0).
Song, clip, frames, models and the finished film are not in the repository.
