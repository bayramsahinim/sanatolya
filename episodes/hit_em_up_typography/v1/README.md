# Hit 'Em Up typography v1

About 40 s, 1920 x 1080, 23.976 fps, red / black / white, one uncut piece of the song.

- `eng.py`: paper, ink, lettering (New Rocker + Kaushan Script), and the grading of the four kinds of clip shots (white studio, red corridor, fire, stars).
- `movie.py`: the scenes `s1`-`s18` and the transitions between them; every word has its own start time. Sung words are masked with `*`.
- `enlarge.py`: doubles the clip pictures (Real-ESRGAN); `inbetween.py`: half steps for the end shot (RIFE 4.9).
- `mix.py`: instrumental lead-in, song, instrumental ending with a slow fade.
- `render.sh`, `join.sh`, `check.py`: render in parts, join with sound, overview sheets and frozen-frame check.

Song, footage and photos are not in the repository.
