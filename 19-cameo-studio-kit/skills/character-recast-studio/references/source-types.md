# Source types

Work out the type from the facts first, then confirm it in intake round 1 with the detected type first. The type
decides what the intake asks, whether the face is kept, and how the result is used.

## How to tell

| Signal | Points to |
|---|---|
| A link from a film label, studio or fan channel; a burned-in logo; a 2.39:1 or 16:9 picture with black bars (`active_area` from probe smaller than the frame); film colour; music the whole way through | **Movie or song clip** |
| A phone file; 9:16 or a phone size (1080×1920, 2160×3840); one person close to the lens talking; the user's face | **The user's own recording** |
| A phone or camera file with no sign of the user: a street, an event, friends, a room, pets, a product | **General recording** |

When signals clash (for example a phone video of the user filmed at a wedding dance), ask, with the likely type
first.

## Movie or song clip

- Get the official upload in the language the user names (the viral "Avengers in Indian songs" Shorts used the
  label's own Hindi uploads).
- Targets: the leads, by position and costume. The crowd and set are usually recast too, because a whole-frame redraw
  is what makes the format work.
- The format is a 9:16 Short with the picture letterboxed and the sides trimmed to about 1.48:1, at up to 45 s,
  keeping the film's own cuts.
- Burned-in channel logos survive the edit. Leave them, or crop them out in `finish` with `--inner-aspect` if they sit
  in the trimmed sides.
- Song clips from label uploads normally get a Content ID claim on the music. That is the norm for this format.

## The user's own recording

Ask who changes (round 1, question 3). There are three different jobs:

1. **The user becomes a character** ("swap me with Doom"). There is no face to keep. If they talk in the clip, their
   own voice stays (the original audio goes back on); never a cloned actor's voice.
2. **The user stays and other people, the set or objects change.** Tell the prompt to keep them exactly as they are
   (clothes and position too), then run facekeep.py so their real face is back in every frame. A whole-frame redraw
   always changes the face a little.
3. **The relay** (one sentence, a different character for each part): see "Relay recast" in SKILL.md.

Phone footage is often 9:16 1080×1920. Check the shape of `aligned.mp4` after the preview: if HappyWan returned the
wrong shape, rerun on Kling with `--aspect 9:16` (Kling needs at least 700 px on both sides). Keep the original
framing: don't zoom or crop the user's face.

## General recording

- Targets are usually "everyone", "the person in …" or "the crowd". Name people by position and clothing, never by
  guesses about who they are.
- Recasting strangers into characters is fine. If a real, identifiable non-famous person stays recognisable in the
  final video, ask whether that person agreed.
- Pets, cars, products and places can change too: "the dog becomes a small dragon", "the car becomes a black
  armoured car", "the street becomes a ruined city". Use the same keep/change prompt.
