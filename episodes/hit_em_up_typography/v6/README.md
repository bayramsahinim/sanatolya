# Hit 'Em Up – version 6

Less clip: where the artist is not in the picture a photograph stands in. Sound and closing walk are those of version 4, `eng.py` and `sr.py` those of version 3.

`trans.py` holds the large changes of scene, each one taken from a word:

- `eye`: the camera goes into the eye, the next picture opens inside the pupil.
- `tear`: the page tears from the top like paper.
- `biggie`, `sweep` (in `movie.py`): large, then small, then a row of small ones that is swept off the page.
- `cut`: one stroke, two halves slide apart.
- `pieces`: the picture breaks like glass.
- `night`: through the black of a letter into a black scene.
- `roll`: one page pushes the other away.

Cutting out: `tsam.py` and `head.py` use guide points (a point-guided model; its raw small mask is enlarged here, the finished mask of the exported decoder has the wrong height), `body.py` joins coat, shirt, head and hat for each frame of the short moving picture, `mats.py` and `cut.py` make plain mattes.
`words.py` holds time and place of each word (words left out).

Song, clip, photographs, frames, models and the finished film are not in the repository.
