---
name: character-recast-studio
description: Recast an EXISTING video. Swap the people in a movie or song clip, a YouTube/Instagram link or the user's own recording for characters they pick (Doctor Doom, Thor, any superhero, celebrity, anime or game character), keeping the original cuts, moves, camera and sound. Swap one lead, several people, the crowd, the user, the set or objects, or do a relay: one take of the user saying a long sentence, each part said by a different character, in the user's own voice. Makes a 10 s preview on fal.ai's HappyWan video edit first (about $2 at 1080p while fal's discount lasts) and runs the rest only after the user's OK; falls back to Kling 4.0 Edit, keeps the user's real face when they stay in the shot, puts the original audio back. Use for "recast this clip", "replace the people in this video with…", "swap me with Doom", "turn the dancers into Avengers", "each part of my sentence is a different character". For new scenes made from a photo, use cameo-movie-studio.
---

# Character recast studio

This skill takes a clip that already exists and swaps who (or what) is in it, while the clip itself stays the same:
the same cuts on the same frames, the same moves, the same camera and the same sound. The model redraws every pixel
of the frame, guided by reference pictures of the new characters.

**Chain:** clip → probe (cuts, length, type) → intake → reference pictures → prompt → **10 s preview** (HappyWan
video edit on fal.ai, 1080p) → the user's OK → full run → retimed onto the source → the user's face kept (own
recordings) → original audio back → optional 60 fps.

**Free and local:** `probe`, `cut`, `refs`, `quote`, `align`, `finish`, `join`, `relay.py split/assemble` and
`facekeep.py`. **Paid:** only `recast.py run`. Never run it as a test.

Ground rules:
- **Preview first.** Always run a 10 s preview (the hardest 10 s, at 1080p) and show the side-by-side before the rest.
  `recast.py run` refuses anything over 10.5 s without `--approved`, which is passed only after the user's yes.
- **Fallback:** if HappyWan refuses the job, use **Kling 4.0 Edit on fal.ai** (same key, same prompt), also with a
  10 s preview first.
- Characters and celebrities are used as themselves. Don't swap a requested character for an "original" one.
- **Never reword a prompt to get past a content checker.** When one blocks, change the engine, not the words. If both
  engines refuse a character, ask which character replaces it (masked heroes like Iron Man and Spider-Man pass more
  often than bare faces).
- Never clone a real actor's voice.

Read the reference file for a step before doing that step:

| Step | Read |
|---|---|
| Engines: limits, prices, inputs, what refuses | [references/engines.md](references/engines.md) |
| Working out the source type, and what changes per type | [references/source-types.md](references/source-types.md) |
| Reference pictures and the edit prompt | [references/prompting.md](references/prompting.md) |
| Filming a relay take | [references/relay-filming.md](references/relay-filming.md) |

## Step 0: Setup check (first run only)

1. `python --version` (3.10+), `ffmpeg -version` (or the `FFMPEG` variable points to it), `curl --version`.
   For links: `yt-dlp --version` (`pip install yt-dlp`).
2. For keeping the user's face: `python -c "import cv2, numpy, mediapipe"` (else `pip install opencv-python numpy
   mediapipe`), then `python scripts/models.py` once.
3. The fal.ai key: `python -c "import os; print('FAL_KEY set' if os.environ.get('FAL_KEY') else 'FAL_KEY missing')"`.
   If missing, the user sets it in **their own terminal** (SETUP.md). Never ask for the key in chat, never print it.

## Step 1: Intake (ask every time)

Probe what the user gave you first (Step 2), so the questions show real facts. Then ask with the AskUserQuestion tool
as selectable options (at most 4 questions per call, 2–4 options each, the detected or recommended one first).

**Round 1: the clip and who changes.** The source clip (if not given); what kind of clip it is (movie or song clip,
the user's own recording, a general recording; see source-types.md); how many change (the lead only, the leads, the
leads and the crowd, everyone; for the user's own recording: me, the others, me and the others, the set only, or a
relay); format (9:16 letterboxed Short, or 16:9).

**Round 2: who becomes whom.** Name each person by what can be seen ("the dancer on the left in the grey waistcoat").
For each, 2–4 character suggestions. For a crowd, ask about the crowd as a group. Also ask (multi-select) whether
the set, props, colours or the time of day change.

**Round 3: only what applies.** Length for a clip over 45 s (the best ≤45 s window, or the whole clip in parts, each
with its price from `recast.py quote`); reference pictures (Claude takes frames from the official trailers, or the
user gives their own).

Make the folder `recasts/<YYYYMMDD>-<slug>/` with `src/`, `ref/`, `preview/`, `final/`, `review/`.

## Step 2: Probe and prepare the source

- **Link:** `yt-dlp -f "bv*[height<=1080]+ba/b" --merge-output-format mp4 -o "<folder>/src/%(title)s.%(ext)s" <link>`.
- **File:** copy it into `<folder>/src/`. Never edit the original.
- `python scripts/recast.py probe <folder>/src/<clip>.mp4 --review <folder>/review` gives the size, fps, length,
  audio, the picture area inside any black bars, the shot cuts and a 1 fps contact sheet (`review/sheet.jpg`). Look
  at the sheet to count the people, find the leads and find the hardest 10 s.
- The edit model takes at most 45 s per pass (HappyWan) or 30 s (Kling). Split longer clips at real cuts with
  `recast.py cut`, never in the middle of a shot.

## Step 3: References and prompt

Follow references/prompting.md. In short:
- 1–3 pictures per character from the official trailer, poster or stills (a clear front view of the face or mask,
  plus the full costume): `python scripts/recast.py refs <pictures...> --outdir <folder>/ref/use` (JPEG, long side
  ≤1280; the order is the Image numbering in the prompt).
- `prompt.txt` in the proven order: what to keep (camera, cuts, moves, set, light, sound), what changes (each person by
  position and clothes → character "as shown in Image N", with 3–6 visible costume facts), the crowd, the set and
  objects, then "Photoreal, cinematic, lighting matched to the source."
- When the user stays in their own recording, say so in the prompt ("the man in the black T-shirt stays exactly as he
  is: same face, hair, clothes, position in the frame and movements"); facekeep.py puts the real face back in Step 5.

## Step 4: 10 s preview, then the full run

1. Cut the hardest 10 s: `python scripts/recast.py cut <src> --start S --end S+10 --out <folder>/preview/src10.mp4`.
2. `python scripts/recast.py quote --seconds 10` and tell the user the price in one line, then:
   `python scripts/recast.py run --engine happywan --video <folder>/preview/src10.mp4 --refs <refs...> --prompt-file <folder>/prompt.txt --out <folder>/preview`
   It takes about 8–15 minutes; run it in the background.
   - Exit 0: `preview/raw.mp4`, **`preview/aligned.mp4`** and `run.json`. The models drop or add a few frames;
     `run` retimes the edit onto the source's timeline (`align.residual_lag_frames` should be 0 or ±1). Use
     `aligned.mp4` from here on.
   - **Exit 3: a content checker refused it.** Rerun the same files with `--engine kling4` (the clip needs at least
     700 px on both sides and 3–30 s). Tell the user which engine refused.
   - Exit 2: read `run.json`, fix the input (length, size), retry once. If a job is still running when the script
     stops, `--resume <request id>` picks it up without paying again.
3. `python scripts/recast.py finish --src preview/src10.mp4 --edit preview/aligned.mp4 --out preview/preview.mp4 --review preview/review`
   puts the original audio back and makes `compare.mp4` (original above, recast below) and `pairs.jpg`. Look at
   `pairs.jpg` yourself first: every target swapped, in sync, faces and costumes steady through the cut, nothing
   melting on fast moves. Then show the user the compare video and an honest list of flaws.
4. Ask: run the full clip (with its price), change something and preview again, try the other engine, or stop.
5. **Full run** after the yes, with `--approved` added to `run`. A pick over the engine's limit runs as parts with the
   same refs and prompt, cut at real cuts, one after another, then
   `recast.py join --parts <each part's aligned.mp4> ... --audio-from <src> --audio-start <window start>`.

## Step 5: Finish

- **The user stays in their own recording:** `python scripts/facekeep.py --src <cut> --edit aligned.mp4 --out aligned_facekept.mp4 --debug review/facekeep.jpg`
  (CPU, about 45 s per 10 s at 1080p). Check the debug strip. If `skipped` is more than about a tenth of the frames
  where the user is on screen, look at those frames and tell the user.
- `python scripts/recast.py finish --src <cut> --edit <aligned or facekept> --out <folder>/final/recast_<fmt>.mp4 --format <16:9 | 9:16-letterbox | 9:16-blur> [--inner-aspect 1.48]`.
  For 9:16 it trims the film's black bars first; the viral Shorts use 9:16 letterbox with the sides trimmed to about
  1.48:1. The original audio always goes back on.
- Optional 60 fps: `python scripts/smooth60.py <final> <final_60>` (or per part for a relay, never across a cut).
  Watch fast moves; if smoothing smears them, keep the 24 fps file.

## Relay recast: one take, a different character for each part (fix 7)

The user films themselves saying one long sentence, and each part is said by a different character who replaces
them. The room and camera stay the same, so the person seems to transform on every cut while the sentence carries
on. **The user's own recorded voice stays on every part**, so the lips match.

1. **Filming:** give the user references/relay-filming.md before they record: a locked camera, a clear half-second
   pause between parts, each part at least 2 s, each part acted in that character's manner (the model keeps the
   performance).
2. **Split at the pauses:** `python scripts/relay.py split <take> --parts 5 --out-dir <folder>/relay --characters "A,B,C,D,E"`.
   It finds the pauses, splits in the middle of each so no word is chopped, cuts each part with 0.4 s handles and makes
   a 24 fps copy of each. Check the printed times against the sentence; fix one with `--at 5.4,8.6,...`.
3. **Preview = the first handover:** write one prompt per part (guest-list-prompts.md section 11), run parts 1 and 2
   (each its own job), show the hard cut from character A to B, and run the rest only after the user's OK. One
   character per run; real film frames as references, never AI-drawn pictures.
4. **Join:** `python scripts/relay.py assemble <folder>/relay/relay.json --out <folder>/final/relay.mp4` aligns each
   part against its 24 fps copy, trims the handles, joins the parts and lays the original take's sound under the
   whole sentence at -14 LUFS.
5. Check the lips at each handover (the edit's mouth should lag the take by 0–1 frames). For 60 fps, smooth each
   part before joining, never across a cut.

## Scripts

| Script | Does | Needs |
|---|---|---|
| `recast.py` | probe, cut, refs, quote, run (paid), align, finish, join | Python, ffmpeg, curl, FAL_KEY for `run` |
| `relay.py` | split a take at the pauses, assemble the recast parts with the original voice | Python, ffmpeg |
| `facekeep.py` | the user's real face back, frame by frame | opencv, numpy, mediapipe |
| `smooth60.py` | 60 fps (RIFE if installed, else ffmpeg); per part, never across a cut | ffmpeg |
| `facepaste.py`, `models.py` | helpers for facekeep (face maths, model download) | — |
