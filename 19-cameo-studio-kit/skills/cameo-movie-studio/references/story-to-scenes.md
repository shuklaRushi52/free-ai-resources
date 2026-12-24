# From story to scenes: planning a cameo movie

This is the step that decides whether the result feels like one film or a stack of AI clips. Work through it in
order. Nothing here costs money, so take the time to get it right.

## Contents
1. What one scene can hold
2. From beats to scenes (actions, or the user's own scenes)
3. Choosing each join
4. The keyframe graph
5. Opening, middle, ending
6. Several characters
7. plan.json schema
8. Worked examples

## 1. What one scene can hold

A scene is one Kling 4.5 clip: one start frame, an optional end frame, native sound, and at most one spoken line.

| Works reliably | Drifts or fails |
|---|---|
| Phone-selfie framing: both faces large, waist-up or closer | Wide shots: small faces get redrawn |
| 1–2 beats: walk in and arm round; high-five, laugh and wave; line, laugh and fist bump | 4+ beats in 6 s: rushed and skipped |
| 5–8 s, 6 by default | Over 10 s: faces and rooms drift |
| Contact between people who start within reach (arm round, high-five, fist bump, hug) | Contact across the room; slaps; anything that looks like a fight |
| A person who enters while the end frame shows their face (fix 2) | A person who enters with no end frame: invented face, "a stranger in their costume" |
| Guests standing beside you with only a start frame and small living movements (fix 6) | The same people in the same pose at start and end: frozen like wax figures |
| Exits: wave and walk off left or right | Exits through doors that aren't in the frame |
| One short line (≤12 words, about 2.5 words a second, said in the first half) | Two people talking back and forth inside one clip |
| Masks and helmets with "stays rigid and does not change shape" | Masks without that phrase: they melt |

A beat is one visible change: someone enters, greets, touches, reacts, says the line, or leaves.

## 2. From beats to scenes

**(a) The user describes the actions** ("Ronaldo walks in, we high-five, then we're on a rooftop with Doom…"):
1. Write the beat list in order.
2. Cut it into scenes: start a new scene whenever the **place** changes, the **time** jumps, the next beat would push
   the scene past 2 beats, or a second spoken line comes up.
3. Give each scene a location from the user's answers. If they gave none, choose one that fits the mood and keep a
   location for at least two scenes, so continuous joins are possible.
4. If a beat has someone appear, add the entrance: they walk in from the side and the end keyframe shows them.

**(b) The user gives scenes.** Keep their order and content, then build them into one movie in your own way, and say
in one line what changed:
- **Split** a scene that holds more than 2 beats or 2 lines.
- **Merge** two tiny scenes in the same place into one 6 s scene.
- **Bridge**: add a 4–5 s beat when two scenes can't meet. Examples: a walk-in so a character isn't suddenly there; a
  reaction shot before a reveal; a walk-off before a location change.
- **Reorder** only for continuity (same place together), and never against the user's story logic.

**Length.** Scenes ≈ target seconds / 6. At about $1.48 per 6 s scene at 1080p (fal list price, Dec 2026), a 30 s
movie (5 scenes) is about $7.40 plus a few cents per picture; a 60 s movie (10 scenes) about $15. Over the user's
budget (default $5), show the storyboard and wait for a yes.

## 3. Choosing each join

| Situation | Join | Transition |
|---|---|---|
| Same place, the action carries straight on (arm round → high-five) | continuous | (3-frame dissolve, invisible) |
| Same place, but time jumps or someone appears or vanishes | cut | hard (comedy) or flash (reveal) |
| New place, same night and energy | cut | whip |
| New place, a big reveal (a new star appears) | cut | flash |
| Time passes; the ending | cut | dip |
| A dream, flashback or "imagine…" | cut | blur or zoom |

Don't overuse transitions. With 3+ cuts, mix whip, flash and hard so no single one repeats more than twice in a row.

A continuous join means the next scene starts exactly where this one ends. There are two ways to do it:
- **A planned end keyframe** (`end: "K4"`, next scene `start: "K4"`). This is precise, costs one picture (a few cents), and lets the scenes generate in parallel. Use it for walk-ins and for any join that must meet exactly.
- **The real last frame** (next scene `start: "last:s2"`). It costs nothing, but the scenes are generated one after
  another: export the sharpest of the last 3 frames (`rescue.py cut --frame <n>` writes it as start.png) and use it as the
  next start frame. Use it for a free-moving
  scene that just carries on.

## 4. The keyframe graph

- **One location master for each place (fix 1).** Take the user's photo, change the room in the photo, and keep the
  person untouched. Never swap a background behind a finished clip: the guest ends up "in front of a weather map". Every frame in that place is an edit of the master: add a character, remove one, change a pose. So the
  room, the light direction and the user's face stay the same across scenes.
- **A new place** gets its own master, made from the previous place's master or from the user's photo: "change only
  the background to a rooftop at night…". Keep the same clothes unless the story changes them.
- **An alone frame** (the user before someone walks in) is made by removing the character from the master with them
  in it. This works better than adding them later, because the "with" frame is the one that has to look perfect.
- **Light continuity**: write each location's light once in `locations` ("warm lamp left, blue window right") and
  repeat it word for word in every image and video prompt for that place.
- **Face lock (fix 3)**: after every keyframe, compare the user's face with `user_photo` and run facepaste.py. Image
  editors redraw you slightly ("me, but my cousin"); the paste puts your real face back with the colours matched.

## 5. Opening, middle, ending

- **Open on the result.** The star should be on screen within 2–3 s. Either start on a frame that already shows
  them, or keep the opening line short so the walk-in lands by second 3. Don't open with the user alone talking for
  6 s.
- **Middle**: raise the stakes with each scene. A bigger star, a bigger place, or a funnier line. When there are
  several characters, save the most surprising one (or a fictional one) for late in the movie.
- **End on a button**: the wave and walk-off, a laugh to camera, or a one-line punchline, then cut out or dip to
  black. Don't end on a frame where someone is half out of shot.
- **Lines**: at most one line per scene and two or three in the whole short movie. The user's lines sound like the
  user ("You won't believe who just walked in!"). Friendly beats only.

## 6. Several characters

- Keep it to 3 people in frame at most: the user plus 2. With more stars, give each a scene, or bring them in through
  walk-ins one at a time.
- The user stays the anchor: on screen in every scene, in the same clothes, at the same place in the frame (left or
  centre).
- Two stars in one frame: edit them into the master one at a time, and check each face before adding the next.

## 7. plan.json schema

`assets/example-plan.json` is a complete example (dinner with two football legends and a gatecrasher).

```json
{
  "title": "…", "slug": "…", "format": "9:16", "mood": "…", "target_seconds": 18, "budget_usd": 5,
  "user_photo": "<path to your photo>",
  "cast": [
    {"id": "me", "name": "Me", "kind": "self", "voice": "own-recording | native | none"},
    {"id": "star1", "name": "[STAR]", "kind": "public", "ref_photo": "<upload.wikimedia.org JPEG>",
     "voice": "native (accent, age, energy described in the prompt) | none"},
    {"id": "villain", "name": "[CHARACTER]", "kind": "fictional", "ref_photo": "<real photo of the actor>",
     "look": "<costume in materials and colours>", "voice": "native | none"},
    {"id": "friend", "name": "[FRIEND]", "kind": "personal", "clip": "<their own clip>",
     "consent": "<who agreed, how, when>"}
  ],
  "locations": {"flat": {"look": "…", "light": "…", "ambience": "…"}},
  "keyframes": [
    {"id": "K0", "location": "flat", "in_frame": ["me"], "made_by": "image-edit | photo",
     "from": "<the keyframe it was edited from>", "note": "…", "file": "keyframes/k0.png"}
  ],
  "scenes": [
    {"id": "s1", "location": "flat", "cast": ["me", "star1"], "duration": 6, "res": "1080p",
     "start": "K0", "end": "K1", "join": "first",
     "action": "I wait at the table; [STAR] walks in from the right and high-fives me",
     "line": {"by": "me", "text": "Oh. They're here."},
     "prompt": "<the Kling prompt>", "file": "scenes/s1_raw.mp4"},
    {"id": "s2", "…": "…", "start": "K1", "join": "continuous"},
    {"id": "s3", "…": "…", "start": "K2", "join": "cut", "transition": "whip"}
  ],
  "music": {"choice": "…", "options": ["…"]},
  "rates": {"kling_1080p_per_s": 0.246, "image": 0.04}
}
```
`file` on a keyframe or scene means it already exists, so plan_check leaves it out of the quote. `rates` overrides
the built-in prices when fal changes them.

## 8. Worked examples

**Two guests, 18 s (about $4.50 + pictures).** "[STAR] surprises me at home, then [CHARACTER] on a rooftop."
- s1, flat: K1 (me alone) → K2 ([STAR]'s arm round me). Line: "You won't believe who just walked in!"
- s2, flat, continuous from K2, start picture only: high-five, laugh, wave, walk off right.
- s3, rooftop, whip cut: K3 ([CHARACTER] beside me, start picture only). [CHARACTER]: one short line, laugh, fist bump.

Make the K2 picture first (it has to look perfect), then K1 by removing the star from K2.

**A 5-scene dinner (≈30 s, about $7.40 + pictures).** "Me with two stars at dinner, a villain crashes it."
- s1, flat: K1 (me alone at the table) → K2 (star 1 beside me). Me: "Oh. They're here."
- s2, continuous from K2, start picture only: star 1 and I clink glasses, laugh.
- s3, flash cut, same flat, later: K3 → K4 (star 2 walks in and high-fives both of us).
- s4, hard cut: K5 (me alone, turning) → K6 (the villain behind me). Villain: "You forgot to invite me."
- s5, continuous from K6, start picture only: everyone laughs, the villain fist-bumps me, dip to black.
