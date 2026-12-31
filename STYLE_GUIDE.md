# Short style guide (measured from 10 reference Shorts and 48 covers)

## On-screen text
- Font: chunky, rounded, all-caps display face. The closest free match is **Luckiest Guy**, which the pipeline already uses. Lilita One is the second choice.
- Fill is pure red `#FF0000` (measured value: 254,0,0).
- Outline is **black** and thin, about 3% of the letter height. It is not dark red.
- Around that is a thick white die-cut border, about 12% of the letter height. The border carries a faint graph-paper grid and a light grey inner shade, so it looks like a word cut out of graph paper.
- The sticker also has a soft drop shadow and a slight tilt (±3°).
- Content is 1–2 words per frame, never the full sentence. Examples: FRAUD, COLOR / ACTUALLY, 10 YEARS / OLD!?, 34 LETTERS, 1912.
- Placement:
  - Title words go in the top 20% of the frame, with a width of 60–95% of the frame.
  - Numbers and dates appear alone and big in the centre.
- Colour variations:
  - Numbers sometimes use a blue fill (1912) or a white fill on a dark outline.
  - Ordinals look like `1st` / `2nd` (small "st").
  - Quotes use mixed case in quotation marks: "Rip-Off", "Hollows Out The Middle Class".
- Text is on screen about 40% of the time; the rest of the time the picture carries the joke.

## Narration
- Speed is **3.3–4.7 words/s (average 3.9)**. Our emoji Short ran at 3.06, which is too slow. Aim for about 4.
- Line 1 is the title, said as a blunt claim or a question in 4–9 words: "Oreo is a fraud." / "Longest word in the English language?" Questions open 6 of 10 videos.
- Line 2 is personal: "Okay, I just found this out, but…", "All my life growing up…", "That's right, of all people…".
- Sentences are long and run-on, averaging 15 words. They chain with *because / which / and / but / so*. Ours averaged 9, which is too choppy.
- Key turn words:
  - *But* (24 uses in 10 videos) and *Well* flip the setup.
  - *Some may say X, some may say Y, but the true answer…* is a recurring pattern.
  - *In truth / the real reason / actually / apparently* deliver the reveal.
- Use exactly one emotional outburst per video: "WHY?!", "Okay, what jerk came up with this?", "Kill me.", "Okay, I'm done."
- Add an aside joke inside a sentence: "unless you're Jon Bernthal", "the lazy man's Google", "No pun intended".
- Ending, one of these:
  - "So yeah, now you know." / "But still, now you know." (5 of 10)
  - An anticlimax plus a faint ("I can die happy now")
  - A loop back to line 1 ("…because now you know why I think…")
- Voice: young male, high energy, American, fast, with big pitch swings on the reveal word, and sarcastic rather than cheerful.

## Voice and sound: the approved recipe (Deep Freeze v3, the owner liked it: "from now on we do it like this")
- **One TTS take per line**, each with its own emotion direction (episodes/deep_freeze/script.py `LINE_DIRECTION`,
  voice.py). A single take of the whole script sounds flat and "AI-like". Typical arc: pain/shock hook -> fast story ->
  creepy whisper -> suspicion then panic -> rising frustration -> one SCREAM -> deadpan fix -> upbeat ending.
- **Designed loud/quiet moves applied after the voice compressor** (mix.py `voice_dynamics`), or the compressor flattens
  them: whisper about -6 dB, frustration ramp up to +4 dB, the scream +12 dB, deadpan -3 dB. Check with the
  momentary loudness: the scream should land about 5 dB above the line around it, the whisper about 10 dB below.
- **Music follows the mood** (`music_dynamics`): silent under the cold-open "OW!", dark under the whisper, a hard stop
  just before the scream and a bigger return on it, a record scratch and near-silence under the deadpan.
- Loudness target -15 LUFS with a 4x-oversampled limiter (true peak <= -1 dBTP): the headroom lets the scream stand out.
- Real game sounds for game topics (Minecraft Wiki .ogg: mob growls, ice break, glass crack); a soft swish on
  every main-picture change; flash + big shake on the outburst.
- Hook: a cold-open impact on frame 0 (the thing happens to Just Needy: hit, cracked screen, pain word), then the
  claim, then a curiosity tease that the video pays off later; the last frames lead back into frame 0 (loop).
- Never use the sad-trombone 'wah wah' sting (user, Dec 2026). Never turn the voice down or whisper: emotion
  changes come from the delivery, not from lower volume. Swarm/crawl sounds stay low and short.
- Hook visual: show the thing whole for ~0.5 s, THEN it breaks/explodes (the change must be seen). No yellow
  burst shape behind explosions: flash + shake + flying pieces only.
- Intro sound (user, Dec 2026): the first second must HIT - a short, hard impact (boom/crack, ~0.5 s, flash +
  shake) on frame 0 with the voice clear by ~0.1 s; never a 3-4 s wall of noise. Second, bigger peak on the hook's
  scream word. Peaks stay under the oversampled limiter so YouTube's loudness normalisation doesn't sink the rest.
- Just Needy wears topic gear when it fits (Minecraft: Steve shirt / leather tunic + diamond pickaxe; no hats).

### Opening "ting" (owner rule, Dec 2026: "yeni videolarda yapalım")
Every new video opens on one soft bell "ting" at 0.00 s: `au.get_sfx("hook_chime")` (E5 660 Hz + octave, gone in
~0.5 s, measured from the owner's Answer a Phone Call video). Keep it quiet: in the final mix its 660 Hz band sits
around -22 dBFS RMS over the first 0.2 s, 6-8 dB under the voice (deodorant mix: peak level 0.19 before mastering).
It replaces any title pop at 0. Never a boom or whoosh instead of it.

## Real sound only (owner, 31 Dec 2026)

- **Never** any TV-static / "karıncalanma" hiss, noise sweep or white-noise bed, in transitions or anywhere else,
  in any video. The owner does not want to hear it again.
- Sound effects that stand for a real thing (fireworks, party horn, crowd, doors, steps...) must be **real
  recordings**, not synthesised: take them from BigSoundBank (CC0, credit not required) and note each file in that
  folder's README. Synthetic is only OK for UI-style tones (the opening "ting", soft pops, light glass ticks).
- When fireworks are on screen, drive the bursts from the recording's bangs so picture and sound hit together.
- Gemini TTS takes end (and sometimes start) with a short loud hiss burst: always pass every take through
  `cinecode.tts.dehiss()` after trimming, and scan the final mix for noise-like frames before delivering.

## Graphics and motion (measured: 10 refs vs our emoji Short)

| | References | Our emoji Short |
|---|---|---|
| Frames with motion | **96–99%** | 40% |
| Shots per video / median shot | 7–18 / 2.6 s | — |
| Hard cuts per video | 0–4 (almost none) | 0 |
| Sound effects per second | **0.27** (one about every 3.7 s) | 1.48 (5x too many) |

- **Nothing is ever still.**
  - The graph-paper background (diagonal grid) drifts slowly the whole time.
  - On-screen stickers keep a slow drift or scale (camera push).
  - When nobody is talking, the picture is still moving.
- Backgrounds:
  - Light grey-blue diagonal graph paper.
  - Section changes switch to a full colour gradient (blue, yellow-green, brown), and the same grid shows through faintly.
- Sticker look:
  - White die-cut border with the graph-paper texture on it.
  - Soft grey drop shadow.
  - Shapes carry a darker shade on one side and a highlight (the red X is not flat).
- Transitions, by count across 115 shots:

  | Move | Count |
  |---|---|
  | pop-in with elastic overshoot | 32 |
  | slide | 18 |
  | drop from top | 16 |
  | paper tear | 7 |
  | zoom | 5 |
  | shake | 4 |
  | spin / flip | a few |

  The old element shrinks and rotates out while the new one rises from the bottom. The two moves overlap by about 0.5 s; there is no hard cut.
- Sound effects are used only on beats that matter. By type:

  | Type | Share |
  |---|---|
  | pop | 31% |
  | thud / slam | 24% |
  | whoosh / slide | 15% |
  | paper rip | 9% |
  | tick / click | 8% |
  | ding / chime | 7% |
  | cartoon explosion | 6% |
  | meme sound clip | 6% |

  Big numbers get a heavy slam ("34 LETTERS").
- Music is a bouncy chiptune or synth bed that plays continuously and low under the voice, with no stops.

## Graphics detail (pixel-measured) and what the pipeline now does
| | References | Before | Now (`STYLE = "paper"`) |
|---|---|---|---|
| Sticker cut | scissor polygon: straight edges, uneven margin, gaps between limbs filled | smooth rounded offset | `cv2.approxPolyDP` polygon around the art |
| Cut paper | graph paper (grid lines on the white border) | plain white + grey ring | rotated 24 px graph texture |
| Shadow | wide and soft (about 5% of frame width), slightly below | tight, offset | blur 11 px, offset (3, 7), opacity 0.42 |
| Title text | flat #FF0000, thin near-black outline | glossy gradient, dark-red rim | flat red, #111 outline 7.5% |
| Background grid | big cells (about 1/8 width), lines about 25 grey levels darker, diagonal | 44 px cells, about 14 levels darker | 128 px cells with a faint 1/4 subgrid, rotation ±0.3–0.7 rad |
| Grid on colour sheets | dark lines | faint white lines | dark navy lines, drifting |
| Camera | never still: frame difference p10 ≈ 3.4–4.8 | p10 0.6 (frozen 56% of the time) | per-shot push 1.0→1.09, turn ±0.02 rad, pan; grid drift (110, 160) px/s; moving 88% |
| Real photos | **cut out along the object** (PC, cat, webcam, cookie); screenshots and scenes as rectangles | rectangles | still rectangles; needs a background remover (rembg) |
| Line art | black outline about 6 px, flat fill, soft airbrush shade on one side | thick dark outline, blush, gloss | unchanged |
| Composition | 1–2 big elements, often cropped by the frame edge | many small elements (2x2 clones) | unchanged: write future shot lists with fewer, bigger items |

Requires `opencv-python-headless`.

Real object photos are now cut along their silhouette with `python -m cinecode.cutout in.jpg out.png [u2net|isnet-general-use]`. This needs `pip install rembg onnxruntime`; the weights download once. Keep scenes and screenshots as rectangles.
