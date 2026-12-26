# v20
Builds on `../v18/`. The last verse uses photographs instead of clips; its first picture and the way into the watch are unchanged.
- Behind the dial: a table scene in black and white where only the two cups stay red.
- `prep.py` joins a close portrait and a standing picture of the same sitting into one tall photo (SIFT match, soft seam), so the camera can go from the face to the car and back in one move.
- The record is pulled back at the jump; the tape ends on a photograph of the two artists together.

`photos.py` enlarges the photos, `run.sh` renders only what changed. Words are `W<i>_` (`load.py` puts them back from a local list).
Not included: song, clips, photos, words. Credits: as in `../v18/README.md`.
