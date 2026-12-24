# Guest-list prompts: walk-ins, high-fives and dinner scenes with any star

Ready-to-paste prompts for every step of a cameo. They are the same prompts the two skills use, so you can also run
them by hand: the picture prompts in any AI photo editor that takes two or more pictures (or `image_edit.py` on
fal.ai), the video prompts in Kling 4.5 (on fal.ai with `kling_scene.py`, or any app that offers Kling 4.5 with a
start and an end picture), and the recast prompts in HappyWan's video edit on fal.ai.

**How to fill them in.** Replace every `[BRACKET]` and delete the brackets. Keep the rest word for word: each phrase
is there because leaving it out broke a take.

| Placeholder | What to write | Example |
|---|---|---|
| `[YOU]` | how you look in your photo, in 8–15 words | the bearded man in the black T-shirt with short dark hair |
| `[STAR]` | the star's name, only in the picture prompts, never in the video prompts | Lionel Messi |
| `[STAR LOOK]` | what the star wears and looks like, for the video prompts | a short-bearded man with swept-back dark hair in a navy knit jumper |
| `[SECOND STAR LOOK]` | the same for a second star | a man with a short beard and slicked-back hair in a black polo shirt |
| `[CHARACTER COSTUME]` | a fictional character's costume as real materials | see "Fictional characters" below |
| `[YOUR ROOM]` | the room you film in, in one line | a dim bedroom with a plain beige wall and a curtain on the right |
| `[NEW ROOM]` | the room you want, with 3–5 concrete objects | a modern flat at night: a wooden dining table with plates and two candles, a bookshelf, a plant, a big window with city lights |
| `[YOUR LIGHT]` | your real light, honestly (fix 4) | one soft warm lamp from the front left and a cool blue glow from the right, low contrast, a dim night exposure, no studio lights |
| `[SIDE]` | where the star comes in from | the right |
| `[SOUND]` | what the room sounds like | quiet room tone, cutlery, a distant city |

**Where the star's face comes from.** Use a real photo of the person (or, for a fictional character, of the actor
who plays them): a sharp, front-facing photo from Wikimedia Commons (commons.wikimedia.org; use the direct
`upload.wikimedia.org/...jpg` link). Never use an AI-drawn picture of the star as the reference, not even one you
made earlier: it passes on glossy, plastic skin.

**Your photo.** A sharp phone photo or a still from your own video, face filling at least a fifth of the frame, your
usual light. Every picture below starts from it.

---

## 1. The room: change it in the photo (fix 1)

Never put a new background behind a finished clip ("the guest presents the weather"). Change the room in the photo,
before any video exists, so the light and shadows already match. Pictures: [your photo].

```
Photo edit of the reference photo. Keep [YOU] exactly as he is: the same face, beard, hair, clothes, expression,
pose, the same vertical phone-selfie framing and camera height. Change only the room behind him: [NEW ROOM].
[YOUR LIGHT], falling on his face exactly as in the original photo. The background is slightly soft, as a phone
camera focused on the face shows it. Photorealistic phone photo, natural skin texture with pores, slight grain,
no text, no logos.
```
Make 2 versions and look at both. This picture is your **location master**: every other picture of this place is an
edit of it, so the room, the light and you stay the same in every scene.

Change "he/his" to "she/her" or "they/their" to match you.

## 2. Add a star to the picture (fix 2's end frame, fix 4's light)

One star per edit. Pictures: [the location master or the last picture], [the star's real photo].

```
Photo edit of the first reference photo. Keep everything exactly the same: [YOU] with the same face, beard, hair
and expression, the same room, the same light, and the same vertical phone framing and camera height. The camera
does not move or zoom out. Add the person from the second reference photo with their exact face, [STAR LOOK],
standing close beside him on [SIDE], their head at the same height as his, leaning in and smiling warmly at the
camera, like a selfie with a friend. The same room light falls on their face: [YOUR LIGHT], exactly as it lights
him. Photorealistic phone photo, natural skin texture with pores, slight grain, no text, no logos.
```
- **Two stars:** run it again on the result with the second star's photo: "Keep … the person on the right with the
  same face, smile, clothes and pose … Add the person from the second reference photo … leaning in from the left …
  All three fit in the frame, close together like a selfie."
- **The composition that looks real:** all faces fully visible, side by side at about the same height, close like a
  selfie, one star slightly in front of you. Never a star peeking over your shoulder with half a face.
- **Then always paste your real face back** (fix 3): `python facepaste.py --src me.jpg --dst picture.png --out picture.png`.
  Image editors redraw you slightly ("me, but my cousin"). In the paste's output, `align_err_px` under about 4 is
  a clean fit.
- **If the star still looks lit by a lighting crew** (warmer, sharper, light from above), run `light_match.py`: it
  grades only the star until their skin matches yours. Your face is never touched.

## 3. The alone picture (before a walk-in)

Make the picture WITH the star first (it has to look perfect), then remove the star to get the start picture.
Pictures: [the picture with the star].

```
Photo edit of the reference photo. Remove the person on [SIDE] completely, including any arm or hand touching
[YOU]. [YOU] stays exactly the same: the same face, beard, hair, expression, position and size in the frame, now
alone. Where the other person was, show the rest of the same room. The same light, the same vertical phone framing
and camera height. Photorealistic phone photo, natural skin texture, slight grain, no text, no logos.
```

## 4. Fictional characters: the costume as a real costume

Name materials and colours, not the brand, and say it is "a real movie costume photographed for real". Use the real
photo of the actor as the face reference when the face shows. Masks and helmets need "stays rigid and does not
change shape" in the video prompt, or they melt.

```
[CHARACTER COSTUME] examples:
- a polished dark-steel face mask with narrow eye slits and a rigid mouth slit, a deep green hood and cloak over a
  green tunic, dark-steel armoured gauntlets, a real movie costume photographed for real: brushed metal with fine
  scratches, a heavy wool cloak, the room light reflecting on the metal mask
- long wavy auburn hair, a pointed crimson metal tiara, a dark crimson leather costume, a real movie costume
  photographed for real
- a fitted black tactical suit with a silver belt, shoulder-length red hair, a real movie costume photographed for
  real
```
If a picture engine refuses a character, switch engine (`image_edit.py --engine qwen`). Never reword the prompt to get
past a checker.

---

## 5. Kling 4.5: the walk-in with a high-five (fix 2)

Start picture: the alone picture. End picture: the picture with the star. In the video prompt, describe people by
their looks, never by name: Kling takes their faces from the pictures. `@image_1` is the start, `@image_2` the end.

```
Vertical phone video on a still tripod in [NEW ROOM], [YOUR LIGHT]. The camera does not move. It starts on
@image_1 and ends on @image_2. [YOU] sits facing the camera. [STAR LOOK] steps in from [SIDE] edge of the frame
and leans in beside him; he looks up, surprised, and they give each other a clear palm-to-palm high-five beside his
shoulder, both hands fully visible, with a clear clap. He laughs and looks at the camera while the guest leans in
close and smiles at the camera, exactly as in @image_2, still breathing and blinking. Nobody speaks: only the clap
of the high-five, a soft laugh, soft footsteps and [SOUND]. Real skin, natural realistic movement, the same room
light on both of them; the man's face stays the same throughout.
```
Settings: 6 s, 1080p. `python kling_scene.py --start k_alone.png --end k_star.png --prompt-file walkin.txt --duration 6 --out scenes/s1_raw.mp4`
(it shows the price first; add `--yes` to make it).

## 6. Kling 4.5: standing beside you, alive (fix 6)

Start picture only. The same people at both ends freezes everyone like wax figures.

```
Vertical phone video on a still tripod in [NEW ROOM], [YOUR LIGHT]. The camera does not move. It starts on
@image_1. [YOU] and [STAR LOOK] stand close together facing the camera like friends in a selfie. They are alive
the whole time, never frozen like a photo: both breathe and blink, the guest glances at him and back at the camera,
shifts their weight, tilts their head and laughs softly at something he says; he grins and nods. Small natural
movements only; nobody leaves. [SOUND], a soft laugh. Real skin, natural realistic movement, the same room light on
both of them; the man's face stays the same throughout.
```
Then check it: `python motion_check.py scenes/s3_raw.mp4 --hold --region guest=0.55,0.1,1,0.8`. Under about 3 px/s, or a
frozen tail at the end, means remake it.

## 7. Kling 4.5: the dinner scene

Start picture: everyone at the table (made with prompts 1–2, the room = a dining table with plates and candles).

```
Vertical phone video on a still tripod at a dinner table in [NEW ROOM], [YOUR LIGHT]. The camera does not move.
It starts on @image_1. [YOU] sits at the table between [STAR LOOK] on the left and [SECOND STAR LOOK] on the right,
plates and glasses in front of them. The guest on the right tells a joke with small hand gestures; everyone bursts
out laughing; the guest on the left raises a glass and the three clink glasses with a bright clink, then the man
high-fives the guest on the right with a clear clap, both hands fully visible. Everyone keeps breathing, blinking
and moving naturally. [SOUND], cutlery, laughter. Real skin, natural realistic movement, the same warm table light
on all three; the man's face stays the same throughout.
```

**A guest at the door (the gatecrasher).** Start: the dinner picture. End: the same picture with the newcomer in the
doorway behind (prompt 2, "standing in the doorway behind the table, looking at them").
```
... It starts on @image_1 and ends on @image_2. The three at the table are laughing when [CHARACTER COSTUME] steps
into the doorway behind them. They turn round, freeze for a beat in surprise, then all burst out laughing; the
newcomer raises one gauntlet in a small wave, exactly as in @image_2. The steel mask stays rigid and does not
change shape. ...
```

## 8. A line for a star

Add who says it and how, never the star's voice from a clone. Keep it under 12 words.
```
... The guest on the right turns to the camera and says, in a warm, confident voice with a Portuguese accent:
"[LINE]". ...
```

## 9. The missed high-five: remake only the rest (fix 5)

1. `python rescue.py sheet scenes/s2_raw.mp4 --out review/s2-sheet.jpg` and pick the last good frame (hands still
   moving toward each other, nothing melted).
2. `python rescue.py cut scenes/s2_raw.mp4 --frame [N] --out-dir scenes/s2_rescue` gives `keep.mp4` and `start.png`.
3. End picture: prompt 2 on `start.png`, "their raised palms pressed together in a high-five, both hands fully
   visible", then facepaste.
4. Video, 4–6 s:
```
Vertical phone video on a still tripod in [NEW ROOM], [YOUR LIGHT]. The camera does not move. It starts on
@image_1 and ends on @image_2. The movement is already under way: their raised hands are close together and they
finish the high-five with a clear palm-to-palm clap, both hands fully visible, exactly as in @image_2, then both
laugh and look at the camera. [SOUND]. Real skin, natural realistic movement; the man's face stays the same
throughout.
```
5. `python rescue.py join scenes/s2_rescue/keep.mp4 scenes/s2_fix_raw.mp4 --out scenes/s2_fixed.mp4`.

---

## 10. Recast a clip you already have (HappyWan video edit)

The clip is "Video 1", the pictures "Image 1", "Image 2"… in the order you give them. Name people by position and
clothes, never by the actor's name. Spell out what stays.

```
Edit Video 1. Keep unchanged: the camera moves, the framing, every cut and its timing, [THE ACTION: the dance
steps | the gestures and lip movements], [THE SET], the [LIGHT] and the original sound.
Change: [WHO, by position and clothes: the dancer on the left in the grey waistcoat] becomes [CHARACTER] as shown in
Image 1 and Image 2: [3–6 visible costume facts]. [NEXT PERSON] becomes [CHARACTER] as shown in Image 3: [facts].
All the characters perform exactly the same movements as the original people. Every person stays in exactly the
same place in the frame.
Photoreal, cinematic, lighting matched to the source.
```
Keep yourself in the shot: "[YOU] stays exactly as he is: same face, hair, clothes, position in the frame and
movements." (Then the skill puts your real face back with `facekeep.py`.)

## 11. Relay: five characters finish your sentence (fix 7)

Film one take of you saying one long sentence, with a clear half-second pause between the parts (see
`skills/character-recast-studio/references/relay-filming.md`). The skill cuts the take at your pauses; each part
gets one character and this prompt; your own voice stays on every part.

```
Edit Video 1. Keep unchanged: the camera, the framing, the room, the light, the man's gestures, head movements and
lip movements, and the original sound. Change: [YOU] becomes [CHARACTER] as shown in Image 1 and Image 2:
[3–6 visible costume facts]. He stays in exactly the same place in the frame and performs exactly the same
movements and lip movements. Photoreal, cinematic, lighting matched to the source.
```
Masked heroes (helmets, full masks) get through content checkers more often than bare-faced ones. If both engines
refuse a character, pick another; never reword.

---

## 12. Ask Claude Code instead (with the two skills installed)

```
Make a cameo: [STAR] walks into my room, we high-five, then [SECOND STAR] joins us for dinner in a nicer flat.
My photo is me.jpg. 9:16, about 20 seconds, feel-good. Budget $8.
```
```
Recast this clip: my take relay.mp4, one sentence in five parts. Part 1 [CHARACTER], part 2 [CHARACTER],
part 3 [CHARACTER], part 4 [CHARACTER], part 5 [CHARACTER]. Keep my voice.
```
```
This high-five missed: scenes/s2_raw.mp4. Keep it to the last good moment and remake only the rest.
```
