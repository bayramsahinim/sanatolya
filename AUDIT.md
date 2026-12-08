# Audit: First Emoji Short vs 10 reference Shorts

Method:
- Two A/B reviews by Gemini (reference vs ours, same request).
- Gemini's structured breakdown of our video.
- Every claim checked against pixel and audio measurements.

Claims that the measurements contradicted are listed at the end.

## Confirmed problems, most important first

| # | Area | References | Ours | Fix |
|---|---|---|---|---|
| 1 | Narration speed | 3.3–4.7 words/s (avg 3.9) | **3.0** | Write for ~4 w/s. Faster TTS direction. A 48 s video becomes ~37 s. |
| 2 | Voice character | Young, high, sarcastic cartoon voice. Median pitch 148–220 Hz (typ. ~170) | 146 Hz, "friendly tutorial" tone (both A/B reviews) | Higher, punchier voice with attitude. Stress the reveal words. |
| 3 | Writing | Long run-on sentences (15.3 words). Conflict or opinion framing ("X is a fraud", rankings, "some may say… but"). One outburst. | 9.3 words/sentence. A chronological list of trivia. | Opinion or conflict angle, chained sentences, one rant beat. |
| 4 | Sound effects | ~11 audible per video, each about as loud as the voice | **72 placed but only 27 audible**, ~4 dB under the voice | ~15 events only on key beats (rip, slam, pop), at voice level |
| 5 | Music character | Bouncy chiptune, cartoon brass, funk/acoustic | Soft low-passed "lo-fi plucks" (both A/B reviews) | Brighter, bouncier bed. The level is already right. |
| 6 | Ending and loop | Content stays to the last frame; the last sentence runs into the first word | **The last ~0.8 s is an empty blue gradient** | Keep the host and props on screen until the cut. Tear the sheet at the very end. |
| 7 | Element size | Content covers median 24% of the frame | 18%; 33% of grid frames are near-empty | Scale the main element up ~20–30%. One big subject per beat. |
| 8 | Too many small changes | Scene-change rate 0.37–1.15 per s | 1.95 per s, 104 timeline events | Fewer, bigger beats (~1 per 1–1.5 s). Let each one breathe and move. |
| 9 | Label typography | One chunky font everywhere | Serif italic labels (Joy, Melancholy…), green "NOW YOU KNOW" | Use the chunky font for all labels. Red, or blue for numbers. |

## Fixed in the last rounds (now matching the references)

- Speech vs music: 16.3 dB (references 12–17)
- Host on screen: 40% (references ~30%)
- Scissor-cut graph-paper stickers
- Flat red titles
- Big diagonal grid
- Photos cut out along the object
- Restless camera: 88% of frames moving (references 96–99%)

## Claims that the measurements contradicted

- **"Almost no SFX, put foley on every keyframe".** We placed 5x more than the references. The problem is that ours are quiet, not that there are too few.
- **"Camera completely locked".** No longer true. Frames are moving 88% of the time.
- **"Shots held 3–5 s, dead pacing".** The longest gap with no visual change is 2.2 s. We change things more often than the references, not less.
- **"References fill 80–90% of the frame".** They cover a median of 24%. The grid background is visible most of the time.
