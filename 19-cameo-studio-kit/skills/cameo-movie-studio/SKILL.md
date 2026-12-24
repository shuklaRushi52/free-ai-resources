---
name: cameo-movie-studio
description: Make real-looking AI cameo clips and short multi-scene movies starring the user next to celebrities, footballers, fictional characters or friends, from one photo of the user. Walk-ins, high-fives, hugs, fist bumps, laughs, dinner scenes, one short line, walk-offs, in one or more places, joined into one smooth 60 fps film. Pictures are edited on fal.ai (the room changed in the photo, each star added from a real photo, the user's real face pasted back), scenes are made with Kling 4.5 on fal.ai (pay per clip, no subscription), and the seven fixes for the usual failures are built in. Use when the user says "cameo", "put me in a scene with…", "me and Messi/Ronaldo/Doom…", "make a short film starring me", "a high-five with…", "dinner with…", or "this high-five missed". For swapping characters into a clip that already exists (a song, a movie scene, the user's own recording, a relay of characters finishing one sentence), use character-recast-studio.
---

# Cameo movie studio

The user stars in short AI films next to real celebrities, fictional characters and friends, made from one photo of
them. Each scene is made on its own and then cut into one movie that should feel shot, not stitched.

**Chain:** photo → pictures (the room is changed in the photo itself, each star added from a real photo, the user's
real face pasted back) → Kling 4.5 scenes on fal.ai (start picture + end picture, native sound, at most one line) →
checks → 60 fps per scene → continuous joins or film cuts → one sound mix.

First time on this computer? Do **Step 0**. Everything costs nothing until a picture or a scene is made, and every
paid script shows its price first.

## The seven fixes (built into the steps below)

| # | What goes wrong | The fix | Where |
|---|---|---|---|
| 1 | A new place looks pasted on; the guest "presents the weather" | Change the room **in the start photo**, before any video exists. Never swap a background behind a finished clip | Step 4.1, `image_edit.py` |
| 2 | The star walks in as a stranger in their costume | Kling never sees a photo of the star: give it an **end picture with the star's real face already in it** | Step 4.2, Step 5, `kling_scene.py --end` |
| 3 | The user looks like their cousin | Image editors redraw the user slightly: **paste the real face back after every picture**, colours matched | Step 4.3, `facepaste.py` |
| 4 | Guests lit like a magazine cover next to the user's lamp | **Describe the user's real light** in every prompt; if needed, **grade only the guest** to match | Step 4.4, `light_match.py` |
| 5 | A high-five misses | Keep the clip up to the **last good moment** and make only the rest, starting from that exact frame | Step 6, `rescue.py` |
| 6 | Guests frozen like wax figures | For "standing beside" moments give **only a start picture** and ask for small living movements; **measure the movement** | Step 5, `motion_check.py` |
| 7 | One take, many characters | One take split at the pauses, one character per part, the original voice kept | character-recast-studio (relay) |

Ground rules:
- Celebrities, footballers and fictional characters appear as themselves. Don't swap a requested star for an
  "original character".
- Beats stay friendly: high-fives, smiles, hugs, laughs, waves, walk-offs. Nobody is humiliated or put in a fight.
- Never clone a real person's voice (see references/voices-and-sound.md). Their faces come from real photos.
- If a content checker refuses a character, switch engine; never reword the prompt to sneak past it.
- Friends and family (anyone not famous) only with their OK, and their own real clip is never redrawn (Step 2).

Read the reference file for a step before doing that step:

| Step | Read |
|---|---|
| Turning actions or scenes into a movie plan (the hard part) | [references/story-to-scenes.md](references/story-to-scenes.md) |
| Every picture and video prompt, filled in | [references/guest-list-prompts.md](references/guest-list-prompts.md) |
| Voices, sound, music | [references/voices-and-sound.md](references/voices-and-sound.md) |
| movie.json, assembly, QC checklist, known failures | [references/assembly-and-qc.md](references/assembly-and-qc.md) |

## Step 0: Setup check (first run only)

Run these and fix what's missing before anything else (the kit's SETUP.md has the install steps for Windows and Mac):

1. `python --version` (3.10 or newer) and `ffmpeg -version` (or the `FFMPEG` variable points to it), `curl --version`.
2. `python -c "import cv2, numpy, mediapipe"` (else `pip install opencv-python numpy mediapipe`).
3. `python scripts/models.py` downloads the two small face models once.
4. The fal.ai key: `python -c "import os; print('FAL_KEY set' if os.environ.get('FAL_KEY') else 'FAL_KEY missing')"`.
   If it's missing, ask the user to set it in **their own terminal** as SETUP.md shows. Never ask them to paste the
   key into the chat, and never print, echo or log it. The scripts pass it to curl through stdin.
5. Optional: `python -c "import rife_ncnn_vulkan_python"` for the best 60 fps smoothing. Without it, `smooth60.py`
   uses ffmpeg's interpolation.

## Step 1: Intake (ask every time)

Ask with the AskUserQuestion tool as selectable options (2–4 options each, the recommended one first, at most 4
questions per call). Skip what the request already answers and say "got it: …" for it.

1. **Characters.** For each one, say back which kind it is: *public* (a real famous person), *fictional* (a
   character), *personal* (someone the user knows).
2. **What happens.** Either a description of the actions (Claude splits it into scenes) or the user's own scenes
   (Claude joins them into one movie, says what it changed).
3. **The user's photo.** A sharp, front-facing phone photo or video still, face filling at least a fifth of the frame,
   in the user's usual light. Every face in the movie is checked against it.
4. **Where.** Their own room, or a nicer place made from their photo (fix 1). Ask for the room in a few words.
5. **Format.** 9:16 (Shorts/Reels, default) or 16:9. **Mood** (feel-good surprise, comedy, hype, wholesome).
   **Length**: about 6 s (one clip), 18 s (3 scenes), 30 s (5) or longer.
6. **Budget.** Default $5 a movie; over it, show the storyboard and price and wait for a yes.

Make the folder `cameo-movies/<YYYYMMDD>-<slug>/` with `keyframes/`, `prompts/`, `scenes/`, `review/`.

## Step 2: Cast prep

- **The user**: their photo. Describe them once in 8–15 words (`[YOU]` in the prompts) and reuse it word for word.
- **public**: a real photo from Wikimedia Commons (commons.wikimedia.org): sharp, front-facing, recent if possible.
  Use the direct `https://upload.wikimedia.org/...jpg` link. One star per picture edit.
- **fictional**: a real photo of the actor who plays them as the face reference, plus the costume in words as a "real
  movie costume photographed for real" (materials, colours, mask, light on metal).
- **personal**: ask the user to confirm the person agreed. Their own real clip or photo is **never redrawn**: their
  location picture is a real frame of their own clip, the stars are added around them, and the real pixels of the
  person are pasted back over the edit. Their real clip plays untouched as a scene.
- **Never** use an AI-drawn picture as a face or look reference, not even an earlier picture of the same star. It
  passes on glossy, plastic skin.

## Step 3: Plan the movie (read story-to-scenes.md first)

Write `plan.json` (schema in story-to-scenes.md; `assets/example-plan.json` is a full example). In short:

1. **Beats → scenes.** One scene = one place, one unbroken camera, 1–2 beats, at most one short line, 5–8 s (6 s
   default).
2. **Joins.** *Continuous* when the place is the same and the action carries on (the next scene starts on this
   scene's end picture). *Cut* when the place or time changes: whip (energy), flash (reveal), dip (time passes, the
   ending), hard (comedy timing).
3. **Pictures.** Each scene needs a start picture. It needs an **end picture whenever someone walks in** (fix 2) or
   when the next continuous scene needs an exact meeting point. A scene where people only stand beside the user gets
   **no end picture** (fix 6).
4. **Open on the result** (a star on screen within 2–3 s) and **end on a button** (a wave, walk-off, laugh or
   punchline).
5. `python scripts/plan_check.py plan.json` checks continuity, invented faces, frozen holds, background swaps, long
   lines and voices, writes `storyboard.md` and prints the price on fal.ai.

**Show the storyboard every time** (who is in each scene, where, what happens, the price). Start once the user
confirms; over the budget, wait for a clear yes.

## Step 4: Pictures

The prompts are in references/guest-list-prompts.md (sections 1–4). Make **2 versions of every picture and show both**:
the right composition is not always the obvious one.

1. **Location master (fix 1).** `python scripts/image_edit.py --images <user photo> --prompt-file prompts/k0.txt
   --out keyframes/k0.png --versions 2`. Keep the user exactly as they are; change only the room. Every other
   picture of that place is an edit of this master, so the room, the light and the user stay the same everywhere.
2. **Add a star, one per edit (fix 2's end picture).** `--images keyframes/k0.png <star's real photo>`. For two stars,
   add the second to the result of the first. The composition that looks real: all faces fully visible, side by side
   at about the same height, close like a selfie, one star slightly in front. For a walk-in, make the "with" picture
   first, then remove the star from it to get the alone start picture (prompt 3).
3. **Paste the user's real face back (fix 3), after every picture:**
   `python scripts/facepaste.py --src <user photo> --dst keyframes/k1.png --out keyframes/k1.png --debug review/face-k1.jpg`
   Use `--dst-face left|right` when several faces are in the picture. `align_err_px` under about 4 is a clean fit.
   Around 6 or more the edit changed the head's shape and the face can spill onto the star: don't force it; make the
   picture again, or use it without the paste and say plainly which face is real. On a face lit by two colours, use
   `--color 0.3`.
4. **Light (fix 4).** The user's real light is written into every picture and video prompt (`[YOUR LIGHT]`, the same
   words every time). Most of the time that is all it takes. If a star still looks studio-lit (warmer, sharper, lit
   from above), run `python scripts/light_match.py --frame keyframes/k1.png --ref <user photo> --out keyframes/k1-lit.png --real-face left`:
   it grades only the star, measured on face skin, and never touches the user. Look at a face crop before and after.
   Don't add more after-treatment (relighting passes, cut-outs, skin grading on the star's face): each extra step
   makes the star look pasted on and plastic.
5. **Refusals.** If an engine refuses a character (exit code 3), run the same prompt with `--engine qwen` (or
   `nano-banana`). Never reword around a checker.

## Step 5: Scenes (Kling 4.5 on fal.ai)

For each scene: write `prompts/sN.txt` from guest-list-prompts.md (sections 5–8), then
`python scripts/kling_scene.py --start <K> [--end <K>] --prompt-file prompts/sN.txt --duration 6 --out scenes/sN_raw.mp4`.
It prints the price and stops; run it again with `--yes` once the scene is approved (the storyboard yes covers the
planned scenes). Scenes with fixed pictures can run in parallel.

- **Describe people by their looks** in the video prompt, never by name: Kling takes the faces from the pictures.
  Call the start picture `@image_1` and the end picture `@image_2`.
- **Write the light** (`[YOUR LIGHT]`) and **the sound** (room tone, the clap of the high-five, glasses clinking).
- **Fix 2:** every walk-in has an end picture showing the star's real face where they finish.
- **Fix 6:** a scene where guests stand beside the user gets only `--start`, and the prompt asks for living
  movements for every guest: breathing, blinking, a glance at the user, a shift of weight, a laugh, "never frozen
  like a photo". `kling_scene.py` refuses the same picture at both ends. After each such scene run
  `python scripts/motion_check.py scenes/sN_raw.mp4 --hold --region <guest>=x0,y0,x1,y1 --sheet review/sN-sheet.jpg`;
  "frozen" means remake it with a start picture only.
- **Hands.** Kling sometimes draws a hand partly missing for a few frames; ask for "her whole hand on his shoulder,
  all five fingers visible".
- **Masks and helmets:** "The steel mask stays rigid and does not change shape."
- Make a strip for QC: `ffmpeg -i scenes/sN_raw.mp4 -vf "select='not(mod(n\,16))',scale=240:-2,tile=10x1" -frames:v 1 review/sN-strip.jpg`
  and check it against the list in assembly-and-qc.md. One retake per scene is fine within the budget; more, ask.
- **Log every spend** in `cost.md` (each script writes its price into `<out>.fal.json` / `<out>.json`).

## Step 6: A contact moment that missed (fix 5)

Remaking the whole clip costs full price and can miss again. Instead:
1. `python scripts/rescue.py sheet scenes/sN_raw.mp4 --out review/sN-sheet.jpg` and find the last good frame (hands
   still moving toward each other, nothing melted yet).
2. `python scripts/rescue.py cut scenes/sN_raw.mp4 --frame <N> --out-dir scenes/sN_rescue` → `keep.mp4` + `start.png`.
3. End picture: an edit of `start.png` with the palms together (prompt 2 wording), then facepaste.
4. `kling_scene.py --start scenes/sN_rescue/start.png --end <palms picture> --duration 4` with prompt 9 ("the movement
   is already under way…").
5. `python scripts/rescue.py join scenes/sN_rescue/keep.mp4 scenes/sN_fix_raw.mp4 --out scenes/sN_fixed.mp4`. The new
   clip starts exactly where the old one stopped, so the join can't be seen.

## Step 7: Assemble, music, deliver

1. Write `movie.json` (schema in assembly-and-qc.md), then `python scripts/assemble.py movie.json --qa`. Each scene is
   smoothed to 60 fps on its own (never across a cut). Continuous joins are colour-matched and dissolved over 3 frames;
   cuts get their transition; the sound is evened out, the music ducked under speech, the mix ends at -14 LUFS.
2. Music: offer 3–4 free tracks plus "no music" as separate renders the user can hear (voices-and-sound.md).
3. QC: `qa_joins.jpg`, 60 fps, picture and sound the same length, about -14 LUFS. Look at the strips yourself first.
4. Report briefly: the movie path, one line per scene and join, the motion check results, the music files, and the
   spend against the budget. Ask for a verdict.
5. Delete working files (`work_assemble/`, rejected pictures, review strips) once the user is happy. Keep `plan.json`,
   `storyboard.md`, `movie.json`, the final pictures, the raw scenes, `movie.mp4` and `cost.md`.

## Characters in a clip that already exists

When the user wants characters inside footage that exists (a song, a movie scene, their own recording, or the relay
where each part of one sentence is said by a different character), hand off to **character-recast-studio**. A recast
clip can also be one scene of a cameo movie.

Characters walking into the user's own real clip are this skill: the real clip plays untouched, then a Kling scene
starts from its last real frame (`rescue.py cut --frame <last>` gives `start.png`), with an end picture that has the
characters in place.

## Scripts

| Script | Does | Needs |
|---|---|---|
| `plan_check.py` | checks the plan, writes the storyboard, prices it | Python only |
| `image_edit.py` | picture edits on fal.ai (gpt-image-2, nano-banana, qwen) | FAL_KEY, curl |
| `facepaste.py` | the user's real face back into a picture (fix 3) | opencv, numpy, mediapipe |
| `light_match.py` | grades only the added guest to the user's light (fix 4) | opencv, numpy, mediapipe |
| `kling_scene.py` | one Kling 4.5 scene on fal.ai, start + optional end picture | FAL_KEY, curl |
| `motion_check.py` | movement per guest, frozen tails, contact sheet (fix 6) | opencv, numpy, ffmpeg |
| `rescue.py` | last-good-frame cut and seamless join (fix 5) | ffmpeg (+ opencv for `sheet`) |
| `smooth60.py` | 60 fps per scene (RIFE if installed, else ffmpeg) | ffmpeg |
| `assemble.py` | joins, transitions, sound mix, -14 LUFS | opencv, numpy, ffmpeg |
| `models.py`, `falq.py` | helpers: face models download, fal.ai upload/queue | — |
