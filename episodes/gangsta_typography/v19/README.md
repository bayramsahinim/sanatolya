# v19
Builds on `../v18/`. The clips in the last verse come from other moments of the song, so the lips did not follow the voice.
- `mouth.py` measures how far the mouth is open in every source picture (MediaPipe face landmarks).
- `dp.py` chooses which source picture stands at which film frame, so that open mouths fall on the syllables and closed ones in the gaps, with smooth motion. Only the timing changes; the face is never altered.
- `rife.py` makes the in-between pictures, `run.sh` renders the changed parts.

Not included: song, clips, photos, words, measured data.
Credits: as in `../v18/README.md`; MediaPipe (Apache 2.0).
