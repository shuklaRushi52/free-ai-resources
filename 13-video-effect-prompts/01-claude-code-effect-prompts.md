# 5 video effect prompts for Claude Code

Comet trail · recolour on the move · X-ray window · mood face-mesh · writing in the air.
Free tools only: Python, OpenCV, MediaPipe and ffmpeg. Claude installs whatever is missing.

**How to use:** open Claude Code in the folder that holds your clip. Paste the **Start** block once, then the block for the effect you want. Change the parts in [brackets].

---

## Start (paste once per session)

```
I want to add effects to my own video clip using free tools only: Python with OpenCV and MediaPipe, and ffmpeg for the audio and the final encode. Check what's installed and install what's missing (pip packages, and MediaPipe model files only from Google's official storage links).

Rules for every effect I ask for:
- Work on a copy. Keep my original audio, resolution and frame rate.
- Before the full render, show me 4 stills from across the clip with the effect on, so I can say "go" or tell you what to change.
- Save the result next to my clip as <clip name>-<effect>.mp4 (H.264).
- Write one script per effect with the settings (colours, sizes, speeds) at the top, so I can tweak them later.
```

---

## 1. Comet trail on a thrown object

```
Effect: a glowing comet trail behind [the ball I throw] in [clip.mp4].

- Track the object every frame. If it's one bright solid colour ([orange]), track it by colour. If not, show me the first frame, let me click on it, and use an OpenCV CSRT tracker.
- Track only that one object: keep the biggest matching blob near its last position, so other [orange] things in the shot are ignored.
- Draw the trail from its last ~0.7 seconds of positions: big and bright at the object, smaller and fading behind it, with a soft glow (a blurred copy added on top). Colour: [warm yellow].
- If the object is lost for a few frames, let the trail fade out instead of jumping.
```

## 2. Recolour an object while it moves

```
Effect: change the colour of [the bottle] in [clip.mp4] while it moves, cycling [pink, then yellow, then purple], one second each.

- Find the object by its colour (sample it from a frame where it's clearly visible) or let me click on it in the first frame.
- Recolour only that object: build the mask from its one tracked shape, not from every pixel of that colour in the frame. Skin and warm lights match more often than you'd think.
- Shift the hue but keep the original light and shadows, so it still looks like a real object. Feather the mask edge by 2-3 px so there's no hard outline.
- Blend each colour change over 3 frames instead of a hard switch.
```

## 3. X-ray window

```
Effect: an "X-ray" window that slides across [the subject] in [clip.mp4] and shows an X-ray look inside it.

- The window is a [340 x 430] px rectangle that slides slowly left and right over [the subject]. If the subject is a person, use MediaPipe to keep it centred on their face or body.
- Inside the window: invert the brightness, boost the contrast (CLAHE), tint it cool cyan, and draw the edges (Canny) brighter so outlines glow like bones and wires.
- Outside the window: the normal frame.
- Add a thin glowing border and a small "X-RAY" label above the window.
```

## 4. Mood face-mesh

```
Effect: a glowing face mesh on the person in [clip.mp4] that changes colour with their mood, with the mood written above their head.

- Use MediaPipe Face Landmarker in VIDEO mode with blendshapes on. Draw the full face mesh at about 50% opacity.
- Moods and colours: Happy (smile) [green], Surprised (brows up and mouth open) [amber], Focused (brows down) [red], Talking (jaw moving) [blue], Calm [white].
- Calibrate to this face first: read the whole clip's blendshape scores, then judge each mood against this person's own range (from their 20th to their 95th percentile). Fixed thresholds fail: a beard or low light can make every score tiny.
- Smooth the scores over a few frames, and only switch the label after the new mood holds for about 4 frames, so it doesn't flicker.
- When it's done, tell me how many frames got each label.
```

## 5. Writing in the air with your finger

```
Effect: wherever my index finger moves in [clip.mp4], it leaves glowing light-writing in the air, like a light pen.

- Use MediaPipe Hand Landmarker in VIDEO mode, one hand. The pen is the index fingertip (landmark 8).
- Draw a line from the fingertip's last position to its new one, [10] px thick, colour [lime], with a soft glow. Skip a segment when the finger jumps more than about 120 px (that's lost tracking), so there are no stray lines.
- Let the ink fade very slowly (about 1.5% per frame) so whole words stay readable.
- Optional: only draw while my index finger points and the other fingers are folded (compare the landmark positions), so moving my hand away doesn't scribble.
- When it's done, tell me in how many frames the hand was found.
```

**Tip for filming #5:** write big and slowly (about 2 seconds a letter), with your palm towards the camera, against a darker background.

---

From the Short "Is GPT-6.3 Astra worth the hype?" by Rushi Shukla ([@rushi-shukla-ai](https://www.youtube.com/@rushi-shukla-ai)). Free to use and share.
