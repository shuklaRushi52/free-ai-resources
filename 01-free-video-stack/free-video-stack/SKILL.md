---
name: free-video-stack
description: >-
  Set up and run a free, local AI video-editing stack, FFmpeg plus 10 open-source repos (faster-whisper,
  DeepFilterNet, Playwright, HyperFrames, Remotion, RobustVideoMatting, IOPaint, Video-Depth-Anything,
  MediaPipe, rembg), just by asking in plain English. Use when the user says "set up my free video stack",
  "check my video stack", "install the video tools", "transcribe this video", "make a cut list",
  "remove the pauses / retakes", "clean the voice in this clip", "remove background noise",
  "blur my background", "replace my background", "put text behind me", "cut me out without a green screen",
  "clean plate", "remove an object from my room", "depth push-in", "slider shot", "light my face",
  "touch up my face", "thumbnail cut-out", "screenshot this page for B-roll", "make a motion graphic",
  "Remotion still", "convert my phone video", or "edit this video for YouTube". Also for the prompts in
  ten-prompts.md, such as "find my fumbles" or "put every word on screen".
---

# Free Video Stack

Ten free, open-source repos plus FFmpeg that together cover a YouTube editor's daily jobs, all running on the
user's own computer. Everything here is free to use; check [LICENSES.md](LICENSES.md) before commercial use
(Remotion and the larger depth models have limits).

| Job | Tool | How |
|---|---|---|
| Transcript + cut list (retakes, pauses, fillers) | faster-whisper | `scripts/cutlist.py`, then `scripts/apply_cuts.py` |
| Clean voice (fan, hum, room) | DeepFilterNet | `scripts/clean_voice.py` |
| Real B-roll from web pages | Playwright + Chrome | `scripts/capture.mjs`, pan with FFmpeg |
| Motion graphics as web pages | HyperFrames | recipe 4 |
| Frame-perfect React graphics, stills | Remotion | recipe 5 |
| Cut yourself out: blur, new room, text behind you | RobustVideoMatting | `scripts/matte.py` |
| Clean plate, remove objects | IOPaint (LaMa) | `scripts/plate.py` |
| Slider / push-in shot from a still | Video-Depth-Anything | `scripts/depth_push.py` |
| Light only you: fill, less shine, gentle skin | MediaPipe | `scripts/touchup.py` |
| Thumbnail cut-out | rembg | `scripts/cutout.py` |
| Glue: convert, cut, join, loudness | FFmpeg | recipes 0 and 11 |

Exact commands: [reference/recipes.md](reference/recipes.md). Installs: [reference/install.md](reference/install.md).
Every error already hit while building this, with the fix: [reference/gotchas.md](reference/gotchas.md).

**The ten prompts from the video** are in [ten-prompts.md](ten-prompts.md), with the tool behind each one. When the
user pastes one, do that job on the video they name. If they ask for "the ten prompts", show them that file.

## Where things live

- `<skill>`: this folder (its `scripts/` are referenced below).
- `FVS_HOME`: the install root, default `~/free-video-stack` (Windows: `%USERPROFILE%\free-video-stack`):
  - `venvs/whisper` (faster-whisper), `venvs/scene` (torch, RVM, Video-Depth-Anything, IOPaint, rembg),
    `venvs/face` (MediaPipe). Separate venvs, because their pins conflict.
  - `repos/RobustVideoMatting`, `repos/Video-Depth-Anything`; `models/` (weights); `tools/deep-filter[.exe]`;
    `node/` (playwright, hyperframes, @remotion/cli).
  - `stack.json` (optional) overrides any path, for tools already installed elsewhere. Keys are listed at the top
    of `scripts/check_stack.py`.
- Python for a script = the venv named in its docstring: Windows `FVS_HOME\venvs\<name>\Scripts\python.exe`,
  Mac `FVS_HOME/venvs/<name>/bin/python`.

## 1. "Set up my free video stack" (first reply = a checklist)

1. Run `python <skill>/scripts/check_stack.py` (any Python 3.9+; it uses only the standard library).
2. Your FIRST reply is only this checklist, filled in from the real output, then one question:

   ```
   Free Video Stack - setup check
   [x] FFmpeg               glue: cut, convert, mix        7.1
   [ ] faster-whisper       transcript + cut list          missing
   [x] DeepFilterNet        clean voice                    0.5.6
   ...all 11 rows...
   GPU: NVIDIA GeForce RTX 3060 (12 GB)
   8/11 ready. Want me to install the 3 missing ones? (about 10 min and 4 GB of downloads)
   ```
   Keep it that short: no install steps yet, no explanations. Estimate time and download size from install.md.
3. Only after the user says yes: install the missing items in the order of install.md, one at a time. After
   each one, re-run its check command and say "done" or show the error and the matching gotchas.md fix.
4. Finish with the checklist again (all ticked) and three example asks the user can try, for example
   "clean the voice in this clip", "make a cut list for today.mp4", "blur my background in this clip".

Never install without a yes. Never change system Python or global npm packages; everything goes into FVS_HOME.
On a Mac, follow the Mac steps and say they come from the official docs.

## 2. Single jobs (route by what the user asks)

| The user says | Do this (details in recipes.md) |
|---|---|
| "transcribe", "cut list", "remove pauses/retakes" | recipe 1: `cutlist.py` → show the proposed cuts → only on approval `apply_cuts.py` |
| "clean the voice", "remove noise / fan / hum" | recipe 2: `clean_voice.py --preset natural` (offer `strong` if the room is loud); give before/after WAVs to compare by ear |
| "screenshot / capture this page", "B-roll of a website" | recipe 3: `capture.mjs`, then the FFmpeg pan |
| "motion graphic", "animated title", "lower third" | recipe 4 (HyperFrames) or recipe 5 (Remotion), whichever the user already uses |
| "blur my background", "new background", "text behind me", "cut me out" | recipe 6: `matte.py`, always a 4 s test first (`--start --duration 4`) |
| "remove the … from my room", "clean plate" | recipe 7: `matte.py --alpha-out` then `plate.py` (camera must be locked off) |
| "slider shot", "push-in", "make this photo move" | recipe 8: `depth_push.py` |
| "light my face", "touch up", "less shine" | recipe 9: `touchup.py --duration 5 --compare cmp.mp4` first |
| "thumbnail cut-out", "remove background from this photo" | recipe 10: `cutout.py` |
| "convert my phone video", "it plays sideways" | recipe 0: conform upright with FFmpeg |
| "put every word on screen exactly when I say it", "add captions" | recipe 1 for the word times, then recipe 5 (Remotion) to place each word. Ask the user to check the names |
| "put it all together and give me the final video" | section 3, steps 3 to 5, with the pieces already made |

Rules for every job:
- Never overwrite the user's original files. Write to a sibling folder such as `edit/`.
- Run heavy effects on a 3–6 second sample first, show it, then do the full length.
- Natural results only: no voice changing, no face reshaping, no AI-generated footage of the user.
- Captures of other people's pages get a small "Source: site.com" credit when used in a video.

## 3. A whole edit: plan first, then render

For "edit this video" or anything longer than a single job:

1. **Prepare.** Conform the clips (recipe 0), clean the voice (recipe 2), transcribe (recipe 1).
2. **Edit plan, then stop.** Write `edit/plan.md`: every proposed cut with source times and the reason (retake,
   pause, filler, a hand reaching for the camera); each section with its look (camera, screen, graphic); each
   effect with its time range; captions; music; the credits for any captured pages. Ask the user to approve.
   Render nothing before the yes.
3. **Render in sections** of about 2–3 minutes: cuts (`apply_cuts.py`), then effects on the cut clip, then
   graphics. Check each section before the next.
4. **Join and finish.** Join the sections, set loudness to -14 LUFS (recipe 11), burn or attach captions.
5. **Check before handing over.** Decode the whole file (`ffmpeg -v error -i out.mp4 -f null -`), look at a frame
   at every cut and section join, confirm duration and loudness. Say plainly that listening by ear is the user's
   job: you can measure audio, not hear it.

## Hardware notes

- An NVIDIA GPU with 6 GB is enough for everything here (RVM, depth and LaMa run one at a time).
- Without a GPU everything still works on CPU, just slower: transcription about real time with the small model,
  RVM about 2–4 fps at 1080p. Apple Silicon: PyTorch uses `mps` where supported; MediaPipe and DeepFilterNet run on CPU.
- Close other GPU-heavy apps before RVM or depth; run one GPU job at a time.
