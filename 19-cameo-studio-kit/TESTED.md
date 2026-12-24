# What was tested (22 Dec 2026)

34 of 34 checks passed on Windows 11, Python 3 and ffmpeg. No fal.ai key was set during the test, so nothing was paid for.

## Both skills
- Frontmatter is valid (name and description under 1,024 characters), and every reference file and script the
  SKILL.md files mention exists.
- All 17 scripts compile, and `--help` runs on each one, so every import resolves.

## cameo-movie-studio
- **plan_check.py** on `assets/example-plan.json`: 4 scenes, 24 s, about $6.22 on fal.ai, under budget. It also
  catches each mistake it should:
  - a walk-in with no end picture (fix 2)
  - the same start and end picture (fix 6)
  - a background swapped in behind you (fix 1)
  - the same people at both ends (a warning)
  - a cloned voice for a real star
  - a plan over budget
- **models.py** downloads the two free face models.
- **facepaste.py** on a real cameo picture from the video: aligned to within 3.2 px (fix 3).
- **light_match.py** grades only the guest's face toward your real one (fix 4).
- **motion_check.py** passes a moving scene and catches a frozen one (fix 6).
- **rescue.py** (fix 5):
  - The frame sheet works.
  - Cutting at the last good frame gives a start picture identical to the one used for the real fix in the video.
  - The join plays as one continuous clip.
- **smooth60.py** reaches 60 fps through the ffmpeg route. The faster RIFE route was not run in this test.
- **assemble.py** joins scenes with a whip cut, at 60 fps, with sound at -14 LUFS.

## character-recast-studio
- **recast.py**:
  - probe and contact sheet work.
  - The quote for a 10 s clip is HappyWan $2 (list $4).
  - It refuses a clip over 10.5 s unless you approve it, so nothing is spent without your OK.
  - finish makes the side-by-side compare video.
- **relay.py** (fix 7):
  - split found the same four split points (five parts) that were picked by hand for the video, within 0.03 s.
  - assemble lines up each part, trims the handles and keeps your original voice under the whole take.
- **facekeep.py** put the real face back on 95 of 95 frames, average error 1.3 px.

## Not run in this test (they cost money)
- Kling 4.5 scenes, HappyWan and Kling 4.0 recasts. These are the same fal.ai models that made the clips in the video.
- The fal.ai picture edits (GPT Image 2, Nano Banana, Qwen). They follow fal's documentation.
