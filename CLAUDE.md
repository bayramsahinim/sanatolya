# CLAUDE.md — read this first in every session

## Default for every new video: the "yumurta" (egg-head) engine

(Exception: Minecraft topics, see "Minecraft Shorts" below.)

The user has decided that **all new videos are made with the yumurta engine** (`yumurta/`: three.js 3D sets +
Canvas 2D toon characters + puppeteer frame capture). Do not use the older Cairo pipeline (`cinecode/` drawing,
`episodes/`) for new videos unless the user explicitly asks for it. `cinecode/` is still used for audio (TTS, SFX,
music) and `episodes/troy_en/` for word timing and QA.

When the user gives a topic (often just a title + one line, e.g. "He Escaped Alcatraz With SPOONS?! 🥄 ..."),
make a vertical 1080×1920 Short in this style. Use the `/yumurta` skill (`.claude/skills/yumurta/SKILL.md`), which
lists the steps.

## The user's approved settings (do not change without asking)

- **Language.** Reply to the user in Turkish. Videos are in English unless the user says otherwise.
- **Newest reference story.** `yumurta/stories/monalisa-en/` (Dec 2026, the approved look) for original stories; then `pink-en`;
  `cham-en` / `text-en` are the newest remakes. Copy one to start a new story. Before it: `thunder-en`, `alcatraz-en`, `troy-en`.
- **Hook.** The user wants a very strong hook every time: the absurd act is shown on screen in the first 2 s.
- **Bell at 0 s.** Very short and quiet (user asked twice): `add(sfx, bell(660, .6, k=.15), 0.0, .5)` as in
  `stories/pink-en/mix.py`. Never a long ringing bell.
- **Story structure.** The "hidden mechanism" maths in `yumurta/STIL_KITABI.md` (section "Hikâye matematiği"):
  - An absurd act at 0 s.
  - A reversal around 50 %.
  - A mini-proof before the big payoff.
  - The reveal at about 89 %.
  - About 200 words, 60–70 s.
- **Voice.** Gemini TTS, voice Puck (`config/narrator_voice.json`), tempo ×1.12. Model `gemini-3.8-flash-tts`. Its free
  quota is 10 requests/day; if it is used up, fall back to `gemini-2.5-flash-preview-tts` and tell the user.
- **Captions.** **Poppins ExtraBold** (the user picked it from samples), phrase mode with 3–4 words:
  ```js
  export const CAPTION = { font: '"Poppins", "Arial Black", sans-serif', size: 60, weight: 800, stroke: .13, shadow: .25, y: .7, mode: 'phrase', maxChars: 22 };
  ```
  On-screen labels use `800 Poppins` too.
  **Only one line of text on screen: the caption at the bottom (user, Dec 2026: "neden 2 altyazı var… alttaki yeterli").**
  No titles, pills or stamps on top that repeat the narration; graphic effects (BOOM bursts, rings, arrows) are fine.
- **Look: bright reference toon look (user approved, Dec 2026; replaces the older "cilalı" ao look).**
  Reference story: `stories/monalisa-en/` (v3). Copy its setup:
  - `import { toonify, REF_LOOK } from '/engine/src/toonworld.js'`. Call `toonify(scene)` at the end of setup (toon
    materials with a 3-step ramp). In `frame()` use `const look = { ...REF_LOOK, inkWidth: 1.45 }` (thick ink outlines,
    no ambient occlusion, sat 1.14).
  - Bright, high-key day lighting (hemi about 1.7–2.0, key 18–20, fill 8–10), neutral `GRADE`. No dark or dawn moods.
  - Cheerful, distinct set colours per location: soft salmon-pink damask gallery, teal office, warm yellow shop, cream
    stone outside. Avoid over-saturated orange/red walls.
  - Characters keep the warm rim light (`rim: { color: '#ffd8a0', a: .75, w: .36 }`), collars and pockets. Each
    character gets a distinct costume and colour (vests, lapels, scarves, hats), so no two read alike.
  - Sets get real dressing (curtains, shelves, plants, lamps, wall pictures). Use real public-domain paintings where they fit.
  - Shot rhythm: many close-ups, low angles and inserts, with short zoom-dissolves (`CUTS` frames 5, zoom .06).
  - Acting: an expression change on every beat, jumps (`bob`) and hands up on surprises, a smoke poof on big moments.
  - **Clothes match the character (user, Dec 2026).** Men and boys wear men's clothes: `pants: '<colour>'` (trousers and
    shoes) on every male look, and `body: 'seat'` when they sit (never `'sit'`, which draws a bell that reads as a dress).
    Women and girls wear women's clothes: a dress (the plain pill or `body: 'robe'`), long hair or a bun, no trousers.
    Reference: `stories/bagel-en/`.
  - The 3D egg-head prototype (`engine/src/toon3d.js`, `--variant=3d`) was rejected for now; don't use it unless the
    user asks.
- **Sound.** Music bed about 14 dB under the voice. **SFX sparse and soft** (user, Nov 2026: "çok fazla ses efekti var"):
  about one every 3–4 s, gain about .2, only on key beats, pinned to words — see `stories/cham-en/mix.py`. Update (Dec 2026, user: "hook'ta ses efekti eksik… çok abartmadan"): the hook gets a few quiet action
  sounds (steps, a clank, a door creak), and small foley (paper, cloth, flashes, footsteps) at gains .06–.13 is welcome
  — see `stories/monalisa-en/mix.py`. **No crowd
  murmur / "rabarba" beds** (user removed them). No "dun" hits.
- **Delivery.**
  - Loudness must be -14 LUFS, true peak ≤ -1 dB: `python3 -m episodes.troy_en.qa <mp4>`. Single-pass loudnorm
    fails here; use this (V = `out/<story>_video.mp4`, A = `audio/mix.wav`, it passed for pink-en):
    ```
    PRE="volume=5dB,alimiter=limit=0.6:attack=1:release=50:level=false"
    J=$(ffmpeg -hide_banner -i $A -af "$PRE,loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
    g(){ echo "$J" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
    ffmpeg -y -i $V -i $A -map 0:v -map 1:a -c:v copy -af "$PRE,loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true,aresample=192000,alimiter=limit=0.7:attack=0.5:level=false,aresample=48000" -c:a aac -b:a 192k -shortest $O
    ```
  - The final file goes to `output/<Name>_yumurta.mp4`. Commit it (`git add -f`) and send it with SendUserFile.
  - Offer the user a YouTube title and tags.
- **Publishing advice already given** (don't re-derive): audience is US. Post 1 Short/day at the same time;
  weekdays 20:00–22:00 Turkey time (12–14 ET), weekends 17:00–19:00. Go to 2/day only if retention stays > 70 %.
- **Facts.** Verify every fact online (Wikipedia + one more source); leave out numbers that sources disagree on.

## Minecraft Shorts: the 3D block world (user approved the graphics, 22 Dec 2026: "grafikler çok iyi")

For Minecraft topics use `episodes/ghast_cat/`, not the sticker format of the older Minecraft Shorts (the user found
stickers on paper "çok durağan") and not the yumurta engine. Copy it to start a new one.

- **World.** `world/kit.js` (blocks, real mob models, player, particles) + `world/shots.js` (sets and shots, every shot
  keyed to a spoken word). The game's own textures are in `assets/img/ghast/tex/` (Minecraft Wiki). Nothing ever stands
  still: a new shot every 1-2 s, the camera always moves, whip pans between sentences.
- **Just Needy** is a player skin: white block head with the channel face, Steve's shirt, diamond pickaxe.
- **Text.** Never a title at the top (user, 22 Dec 2026: "üstteki yazı çok bozuyor her şeyi"). Only the one small caption
  line in Jersey 10 at the bottom ("alttaki yazı mükemmel"); the ~5 hit words get their own line there, in yellow. The
  subscribe button is a pixel Minecraft menu button. Hearts + hotbar only in gameplay shots.
- **Sound.** Only the game's own sounds (`assets/audio/mc_ghast/`), and a bed played on real note block samples
  (`mix.py`). No explosion boom, thud, whoosh, paper rip. Voice: Gemini TTS, Fenrir, one take per line, never re-pitched.
- **Hook.** The hit is already on screen at frame 0, then a clue, then the reveal before 5 s.
- **The narrator lives every feeling** (user, 22 Dec 2026: "duyguyu sonuna kadar yaşasın bizim anlatan kişi"). Each line
  gets its own emotion in the voice direction, and the light, sky, face and note block bed turn with it. Newest example:
  `episodes/enderman_hi/` (`SET` moods in `world/shots.js`, `seg()` in `mix.py`); same commands, other name.
- **Newest approved look (user, 23 Dec 2026: "videoyu aşırı beğendim"): `episodes/make_up/`.** Copy this one to start a
  new episode. `world/post.js` is the film look (depth of field, contact shadows, glow, sun shafts, rim light, a grade
  per feeling, drama bars, focus pulls); `world/hero.js` is the hero from the user's own portrait (brown block hair,
  scarred brow, amber eyes, stubble, teal jumper); `Girl` is in `world/look.js`. Keep the jokes visual (running gags,
  slow motion, something creeping up behind). About 1.7 s per frame and worker, 10 min for 35 s of video. Covers:
  `render.mjs --cover=abc`, then `cover.py` (clean two-line pixel title, no heavy outline).
- **How to series, part 2: `episodes/sleep/`** (23 Dec 2026, user: "beğendim ama sadece sesi beğenmedim"). The first voice was the fallback
  model `gemini-2.5-flash-preview-tts`: **don't use it for Minecraft episodes, wait for the next day's quota**. Adds night mobs (`world/mobs.js`: zombie,
  skeleton, spider, sheep, woolly creeper), a double bed with a blanket, a dirt hut that builds itself.
- **Videos without a narrator: `episodes/last_torch/`** (24 Dec 2026). The first try, `episodes/rescue/` ("The Rescue, part 1"), was
  **rejected** by the user ("çok anlamsız ve saçma… hiç beğenmedim"): trouble after trouble, nobody to care about. Don't continue it.
  The new recipe: one rule the picture teaches in 5 s (light keeps monsters away), one want, one hard choice (he throws her his only
  light), a payoff, then one dry joke (there was a bridge all along). `beats.json` holds all times. `world/rig.js` is the actor rig
  (bending limbs, planted feet, gaze, brows, tears, hair and scarf that follow), `world/set.js` the set, `score.py` the music.
  User verdict, 24 Dec 2026: "genel olarak wow olmadım". Run: stills with `render.mjs --stills=t1,t2`; `render.mjs --workers=3 --worker=0|1|2` (about 13 min for 51 s); `render video`; `score`;
  `mix audio`; `mix final`; `render.mjs --cover=a` then `cover`. The score needs
  `apt-get install fluidsynth fluid-soundfont-gm` and `pip install mido`.
- **Newest silent episode: `episodes/taken/` ("Taken, part 1", 80 s, 24 Dec 2026). User verdict on the 60 s version: "aşırı beğendim… çok aşırı beğendim" (the 80 s version: verdict not in yet).** This is the
  reference for silent episodes. Rules for this series: teens and adults, believable and cinematic, not childish; no subscribe screen, no cheerful outro, no white flash, no black at the end.
  Faces large **but whole** (hair, bow, both arms and the wolf fit in the frame; `WIDE` in `world/shots.js` sets the step back per shot).
  **The end must say that a part 2 is coming** (user, 24 Dec 2026: "İnsanlar Part 2 olduğunu anlamalı"): "TO BE CONTINUED / PART 2 COMING SOON" over the last picture (`title()`); no other text in the film.
  **Voices: never TTS** (user, 24 Dec 2026, on five Gemini lines: "Hiç beğenmedim… hiç uyumamış"). Only real recordings (CC0), very few, at the biggest moments. The big "NOOO!" belongs to
  the shot where **he looks up at the sky** (`scream`), not to the supper table. The user picks by ear from a short numbered reel laid over the real scene; I cannot hear and the AI judge contradicts itself.
  Clips: `assets/audio/taken_voice/` (`V_No`, `V_Girl` in `mix.py`, own bus, music ducked). The user chose No1 and Girl1; keep these two people for part 2.
  **Not everything at once** (user: "Her şey bir anda oluyor. İlk başta da"): the happy part runs at 3/4 speed, and big moments get their own beats: supper face to face, he sees the eyes
  behind her before she does, she is taken in front of him, his frozen hand (shock), then alone in the frame, his empty palm, the anger (three blows on the ground), a scream with **no sound**, and
  thunder answers. Emotion scenes like this are what the user asked for.
  **A clue must be big and clearly hers**: the framed picture of the two of them (`photo()`; on the supper table, in her pocket at the gate, under ash in the Nether, he blows the ash away). The torn cloth was "çok küçük, anlayamadım".
  Hook = the grip that fails, then a match cut to the same two hands on a happy morning. Recurring things: her pink bow (on his arm from the tying shot on), the family portrait, the wolf (hears danger first,
  finds things, jumps first). The finale stays simple: they come out of the portal, wonder (`world/vale.js` `ledge`), one ghast scares them, the wolf finds the picture, and one take rises: straight from above they
  stand in a giant footprint rimmed with lava (`plain`), then the prints lead to a fortress where one purple window lights up. The purple giant, the girl in its palm and the red-eyed one it fears are kept for part 2 (commit 87edda2).
  **Time:** `beats.json` = when a shot is on screen; `scene.json` = each shot's own clock (`at`) and how fast it runs (`rate`). `shots.js` and the older half of `mix.py` use the shot clock, `film()` converts it; `score.py` is in screen time (`mv()` moves written passages).
  Part 2 only when the user asks.
  **Voices:** no Minecraft "player breathe" loops (user: repeating "Ah/Hah" sounds fake). Real CC0 breaths, whines, rain, rock and roars are in `assets/audio/taken_cc0/`
  (`SOURCE.txt`), one breath per feeling, no two alike in a scene. Gemini TTS cannot make breaths (it reads the instructions aloud). Cut new ones from Freesound (CC0 only).
  **Music:** one tune (`US`/`HOME`, the family), one tempo, one harmony line (`HARM`), a new colour per part; the abduction has **no** cheerful tune, brass fanfare, woodwinds or
  pizzicato, only low strings, low drums, clusters. Check that every tune note fits its chord. `write_notes()` ties held chord tones. Real silences: the grip lost (twice), the lantern
  out, the picture, the first second behind the portal. `mix.py`: `^0.6` after a sound name plays it deeper and slower; the 5th value 1 = inside his head (stays clear while the world goes dull).
  `world/shots.js`: every camera move that passes behind somebody must keep them in frame (check strips). Same commands as `last_torch` with `taken` as the name; edited shots: delete their
  `build/taken/world/fNNNNN.jpg` and rerun the 3 workers. The score also needs `apt-get install musescore-general-soundfont-lossless`. Keep the mp4 under 100 MB (GitHub limit).
- **`episodes/one_last_throw/` ("One Last Throw", 55 s, 24 Dec 2026; the user's verdict is not in yet).** Made from the user's own script (PDF) after a set of reference videos
  from a professional Minecraft animation channel; techniques only, no stories, frames or music from there. No text at all on screen.
  **v2 (user's revision, 24 Dec 2026):** "hook kötü, video normal düz başlasın": it now opens on the sunny morning with human Steve, told in order; no zombie prologue, no riddle. The user will lay a song (Duncan Laurence, Arcade)
  over it: cues in `MUSIC.md` (0-13 calm, 13-24 tension, 24-40 rise, 40-45.87 no music, iron at 45.87, chorus at 46.0, the hug at 51.17). The delivered file has effects only: `mix sfx`, then `mix nomusic`. `score.py` still fits the old cut.
  The **best acting rig so far**: `world/rig.js` (rubber limbs, planted feet through `steps()`, brows, lids, iris, tears, mouth), `world/wolf.js` (ears, tail, paws, neck, jaw, tongue move on their own; the ears
  turn before the body does), `world/props.js` (helmet with ring and scratch, bracelet, branch), `world/set.js` (one place, four lights: night, pre-dawn, dawn, day). Copy this for new acting-heavy stories.
  Lessons: one object carries the story (joke, then armour, then rescue), with the **same metal sound** each time (`iron()` in `mix.py`); the music is cut at 40.0 s and returns only when we see who saved him;
  hold a held face for 5-6 s; camera pulls out only when they touch; the limb `hint` is the side the limb FOLDS to; an arm in front of a face: lean the body away (`LEAN`), lower the arm; foreground grass is hidden near the lens.
  Run: `render.mjs --steps=1` (paw times for the sound), `score`, `render.mjs --workers=3 --worker=0|1|2` (about 35 min), `render`, `mix audio`, `mix final`. `--stills=t1,t2 --scale=.4` to look, `--turn` for model turntables.
- **`episodes/bread_thief/`: rejected** (24 Dec 2026, user: "ben bu hikayeyi hiç beğenmedim… İğrenç bir hikaye"). It was not clear why the baker chased the dog or what the prop business meant. Lessons: every cause
  must be seen on screen, one simple want, no unclear prop business, large sharp faces, clear gestures, and the user approves the story before anything is built.
- **`episodes/not_hungry/` ("Dad's Not Hungry", 58 s, 25 Dec 2026; the user approved the story, the verdict on the video is not in yet).** Poor hut, three little Steves (red, yellow, blue jumper); dad secretly takes off his own arm
  (no blood, no knife, it comes off like a block), cooks it, says "I'm full"; the smallest sees him take off his leg; nobody eats, they hug; grown up, each gives a block of himself and dad's arm and leg are complete
  again in red, yellow, blue. No text. The user lays Coldplay's "Fix You" (from 0:41) over it: `MUSIC.md`; the file has effects only. The user wants no question mark in the viewer's head: show everything, make them feel it, gestures.
  **v2 (user, 25 Dec 2026):** "direkt kolunu kesip pişirmeyle başlasın": it opens with the arm coming off and the fire. "koluna sardığı kahverengi şey olmasın çok saçma görünüyor":
  no cloak anywhere, the missing arm is simply seen. Don't cover up a thing the story needs to show.
  **v3 (user):** "kolun pişirince ete dönüştüğünü tam görelim ve o eti yesinler": the arm lies whole over an open fire (`grill`, `crust`, `joint` in `cast.js`), browns, becomes a joint, then three pieces, dad's crying face above it in the same
  picture; then `eat`, one close-up per child, two bites each, the meat gets smaller. A change is shown in one unbroken picture, never through a narrow opening.
  `world/shots.js` is joined from `shots_head/a/b/c/tail.js` by `build.sh` (edit the parts, never `shots.js`). `rig.js` adds body size `sc`, `noArm`/`noLeg`, patched limbs `alt`, greying hair `old`. A limb that has come off is
  held **across** the body (`laid()`), never upright, or it looks as if it were still on. Preview: `render.mjs --scale=.4 --dir=preview --workers=3 --worker=0|1|2` (about 6 min); `mix sfx`, `mix final [silent] [out]`. A full food chest in the last shot (`fullChest()`) answers "where did the food come from" (spring, harvest).
  **v4 (user):** "boş sandık ne alaka": an object alone says nothing; the reason is now three children holding their bellies before empty plates (`hungry`). "yemek yeme animasyonu çok zayıf": `eat` is a real bite: a leg of meat on the bone
  (`drum(n)`, n bites gone, light inside), wide mouth, teeth close, the head tears it off, crumbs, full chewing cheeks (`puff()`), the bitten side turns to the lens. The same leg of meat (`meat()`) is used in every shot.
  **v5 (user):** the talk at the table after the night scene was "saçma"; go straight on: the smallest sees it, the brothers come and see it too (`others`), all three run and throw their arms round dad (`hug`, `group`: same room, same night),
  then one of them has an idea: a light bulb made of blocks over his head (`idea`, `bulb()`), and they do it that same night. No years pass before the gift. When feelings are high, no explaining scene in between: see, run, hug, idea, act.
  Cover: `render.mjs --cover=a --scale=2` (`SH.cover` in `shots_tail.js`), then `python3 -m episodes.not_hungry.cover`: the happy eating children, dad smiling through tears, one empty sleeve; it asks a question and does not give the ending away.
- **Gemini watches the videos** (the user allowed this for The Last Torch and later videos, 24 Dec 2026): `python3 -m episodes.watch <mp4 | YouTube link>
  <name>` asks about story, sound and pacing. It sees the picture and hears the sound, but it also invents things: check each claim
  against `mix.py` and the frames. Also ask it about a **muted** copy: that shows where the story does not read. Focus now: these silent Minecraft animations (user, 24 Dec 2026).
- **Run.** `python3 -m episodes.ghast_cat.voice`; `node episodes/ghast_cat/world/render.mjs --stills=mid` to look;
  `--workers=3 --worker=0|1|2` for all frames (about 4 min, resumable); `python3 -m episodes.ghast_cat.render video`;
  `python3 -m episodes.ghast_cat.mix audio`, then `final`; `python3 -m episodes.ghast_cat.cover`. Install the fonts from
  `assets/fonts/` to `~/.fonts` and `pip install opencv-python-headless` first. `voice.py` must have written
  `build/ghast_cat/timing.json`; `python3 -m episodes.ghast_cat.env` writes the lip flap.

## Remaking an uploaded video (the user often just uploads an .mp4 with no text)

An uploaded Short with no instructions means: remake it in the yumurta engine. Transcribe it (faster-whisper; read the
audio with soundfile and pass the array), keep the **narration word for word**, follow its scenes beat for beat, then
the normal pipeline. Done this way: `color-en` (ColorblindParadox), `cham-en` (ChameleonParadox), `text-en` (TextBack).
Duration is then whatever the original is (the QA 55–75 s check fails; that is expected — say so).
Don't add extra characters the original doesn't have: the user had Dave (a man hanging from the attic hatch) removed
from `text-en`. When the user says "remove X", remove it from the whole video, not only the part being discussed.
To change only part of a finished render: delete those `out/frames/fNNNNN.png` and rerun `render_resumable.sh`.

## Long-form history videos (16:9)

The user also wants 20–30 min YouTube history videos in the style analysed from "The Entire History of DUTCH in 39
minutes". First one: `yumurta/stories/ottoman-en/`, which is the reference to copy. What it does:

- **Frame and audio.** `SIZE = [1920, 1080]`, `FPS = 24`, no running captions.
- **Picture mix.** About 38 % 3D scenes, 26 % narrator cards (2D), 24 % satellite maps (2D), 11 % real paintings or
  photos. Flat shots return `{ skip3d: true }` from `frame()`, so they cost no WebGL.
- **Shot list.** It follows the `# KIND` notes in `voice/script_src.txt`. 2D drawing is in `flat.js`.
- **Narration.** Chunked TTS: `make_voice.py`, then `build_voice.py`, then `declick.py`.
- **Real images.** Wikimedia Commons, public-domain files only, downloaded slowly because of 429s. Check each one by
  eye.
- **Render.** Use `FRAME_EXT=jpg` (PNG frames would fill the disk):
  `FRAME_EXT=jpg nohup setsid yumurta/tools/render_resumable.sh <story> ...`

## Rendering in the cloud container

- The container may restart about every 30 min. Use the resumable renderer:
  ```
  nohup setsid yumurta/tools/render_resumable.sh <story> > build/<story>_driver.log 2>&1 < /dev/null &
  ```
  It writes one PNG per frame (`yumurta/engine/render_frames.mjs`) and skips frames already on disk. After a restart,
  run the same command again. Progress is in `build/<story>.log`, which ends with `DONE`.
- Full renders take about 2.5–3.5 h. Check key frames first with `node render.mjs <story> --stills=t1,t2,...`.
- Chrome: `CHROME_PATH=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome SWGL=1`. Run `cd yumurta/engine && npm install`
  once if `node_modules` is missing.
