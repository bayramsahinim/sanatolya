# Third film: the drifts are played whole

The same minute of music. A drift is no longer cut in the middle: it runs from the first slide to the smoke, slower where the car slides, and the tyre smoke, a lamp or the car itself brings the next picture.

`ext` and `sr` take the shots out of the clip and enlarge them. `car` finds the cars in every frame (Mask R-CNN), `paint` colours only their bodywork red, as strongly as the paint itself is coloured, and `do` holds the rules made by hand for difficult frames. `mat` cuts cars out of photographs (BiRefNet), `phsr` and `pg` prepare the new photographs. `movie` draws; the pictures between two frames in slow motion are worked out from the movement. Uses `../v2/movie.py` and its sound.

Not in this repository: the song, the clip, the photos, the finished film and the sung words (written as `*`).
