# Assembly and QC

## movie.json

```json
{
  "format": "9:16",
  "scenes": [
    {"id": "s1", "file": "scenes/s1_raw.mp4"},
    {"id": "s2", "file": "scenes/s2.mp4", "join": "continuous"},
    {"id": "s3", "file": "scenes/s3_raw.mp4", "join": "cut", "transition": "whip", "tdur": 0.35,
     "in": 0.0, "out": null}
  ],
  "ambience": {"file": null, "gain_db": -26},
  "music": {"file": "music-options/2-upbeat.mp3", "start": 0, "rel_db": -11,
            "fade_in": 0.8, "fade_out": 1.5},
  "sfx": [{"file": "sound/whistle.wav", "at": 3.2, "gain_db": -6}],
  "out": "movie.mp4"
}
```
- `in` / `out` trim a scene in seconds. Trim away dead frames at the start or end, but never trim the first frame of a
  continuous scene yourself: assemble drops it.
- `transition`: `hard`, `whip` (slide with horizontal motion blur and a whoosh), `flash` (white),
  `dip` (black), `zoom` or `blur`. `tdur` is the transition length: 0.25–0.5 s.
- `music.gain_db` forces a fixed gain instead of the measured `rel_db`.
- `music.at` brings the music in at that movie time (seconds; default 0), e.g. when the first star walks in after a
  real opening, so the user's own lines before it play with no music. `music.start` is still the offset into the track.
- `gain_db` on a scene pins its level (use `0` for a real clip whose sound must stay as recorded).
- `"ending": {"fade_out": 1.0}` dips picture and sound to black at the end.
- **A real clip as a scene** (your own recording, or a friend's own video): cut it by exact frame numbers (read the
  timestamps with `showinfo`; phone clips are often variable frame rate) into `scenes/s0_real.mov` with `trim=start_frame:end_frame`, `-r 24`
  and the same audio span (`atrim`), CRF 10. Its last frame becomes the next AI scene's start keyframe, so the
  join is continuous. Scaling is cover-and-crop (never a stretch), so the person's proportions stay exact.
- Run it with:
  ```
  python scripts/assemble.py movie.json --qa
  ```
  The JSON it prints gives `seconds`, `joins_at`, `lufs`, the per-scene gains and the music gain.

How assembly works:
- Each scene is trimmed, scaled to 1080×1920 (or 1920×1080), converted to ffv1, then smoothed to
  60 fps on its own with `smooth60.py` (RIFE when installed, else ffmpeg's motion interpolation). The scene is cached in `work_assemble/` with a signature, so only changed scenes re-render.
- **Continuous**: drop the first frame (it repeats the previous last frame). The first 1.5 s of the new scene is
  colour-matched in Lab toward the previous scene's last frames, fading out. Then a 3-frame dissolve.
- **Cut**: an xfade transition, with the sound crossfading over exactly the same length (`acrossfade` d = the video
  transition), so picture and sound stay in sync.
- **Sound**: each scene is evened toward the median loudness (±6 dB). Then the whooshes and SFX, the ambience bed,
  and the music (sidechain-ducked under the scenes' sound). Finally `loudnorm`, followed by a measured trim to
  -14 LUFS with a limiter at -1 dBTP.

## QC: look before reporting

For each scene, check the strip `review/sN-strip.jpg`:
- [ ] the user's face matches `user_photo` in every tile (beard, hairline, face shape)
- [ ] the star or character is recognisable, and the mask stays rigid
- [ ] the action happened: the walk-in arrives, hands meet on the contact, the exit leaves frame
- [ ] there are no extra people, no extra fingers or arms, and no text or logos
- [ ] a walk-in scene really ends on its end keyframe (compare the last frame with the next scene's first frame)

For guests' movement (fix 6):
- [ ] `motion_check.py` says "ok" for every scene where guests stand beside you (no region under about 3 px/s, no
  frozen tail at the end)
- [ ] hands complete in every frame where they land (`--sheet`); ask for "her whole hand on his shoulder, all five
  fingers visible" if a hand goes missing

For the movie:
- [ ] `qa_joins.jpg`: continuous joins look like no join at all; cuts show the planned transition
- [ ] 60 fps; frame count = seconds × 60; the sound is the same length
- [ ] `lufs` between -15 and -13
- [ ] the full-movie waveform shows no clicks and no dead silent gaps at the joins

## Known failures and fixes

| Symptom | Cause | Fix |
|---|---|---|
| A new room looks pasted on: the guest "presents the weather" | Background swapped behind a finished clip | Fix 1: change the room in the start photo (`image_edit.py`), then generate the scene |
| A guest walks in as a stranger in their costume | No end keyframe, so Kling invented the face | Fix 2: an end picture with their real face already in it (`--end`) |
| Your face looks like your cousin's | The image editor redrew you | Fix 3: `facepaste.py` after every picture; `align_err_px` under about 4 |
| Guests lit like a magazine cover next to you and your lamp | Studio light from the star's photo | Fix 4: your real light written into every prompt; `light_match.py` grades only the guest if needed |
| A high-five misses | Kling's contact moments are hit and miss | Fix 5: `rescue.py` keeps the clip to the last good frame and remakes only the rest |
| Guests stand still like wax figures | Same people, same pose at start and end | Fix 6: start picture only, living movements in the prompt, `motion_check.py` |
| A stand-in face swap gives a lookalike | Face-swap tools keep the stand-in's hair and head | Don't use stand-ins; put the star in the keyframe |
| A picture engine refuses a character | Its content checker | Switch engine (`image_edit.py --engine qwen`); never reword the prompt to get past a checker |
| An image edit zooms out to a wide shot | The editor reframes freely | "Do not zoom out … keep the exact same close-up framing" |
| The face of someone walking in is wrong | No end keyframe | Put them in the end keyframe |
| Ghost or smear at a cut | Smoothing run across the cut | Smooth each scene on its own (assemble does this) |
| Frames lost at the end | ffmpeg `-shortest` | Never use it; trims are set by frame counts |
| A cut looks like a double exposure | A plain wipe | Whip slides with motion blur |
| Final mix too quiet on a short clip | One-pass loudnorm | Handled: measured trim to -14 LUFS |
| True peak above 0 dBFS after the trim | AAC overshoot | loudnorm TP -1.5 and a limiter in the trim |
