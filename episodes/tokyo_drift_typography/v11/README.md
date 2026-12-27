# Tokyo Drift v11

All moving film replaced by a sharp source. `frames.py` finds the real film frames in a 60 fps file (doubled frames are left out). `gr2.py` makes black and white with one red: the paint keeps its own light and shade, its edge follows the picture (guided filter), and a box that follows the car keeps red off signs, hands and road (`par.json`). For a car in smoke the paint fades with the smoke. `ntw` makes the frames in between; where the two directions of movement do not agree the nearest real frame stays as it is.

`movie.py` holds only what is new and builds on `../v10`. Sung words are masked with `*`. Song, footage and pictures are not in the repository.
