# 03 · Plan the drama (series, cast, voices, memory, shot list)

Run these in your **Claude Code** studio folder, in order. P1–P2 are done once per series; P3–P5 once per character or place; P6 for every episode.

## P1 · The series bible

```text
Help me plan a short AI drama series. Ask me 4 quick questions first (genre, mood, where it's set, what language the characters speak), then write studio/series.md with:
- a title and a one-line story
- the "look": one sentence added to every picture (light, colour, lens, era), for example "warm late-afternoon light, 35 mm film look, muted colours"
- 2–3 main characters: name, age, one strong visual detail, what they want, what they hide
- 1–2 places and 2–3 important props
- 6 episode ideas of 60–90 seconds each, every one ending on a surprise or cliffhanger
Keep every episode to 2 people and 1 room where possible; it keeps the pictures consistent.
```

## P2 · My rules (saved to memory)

```text
Save these rules to studio/memory.json and to the Memory page of my dashboard (via studio/state.json), and follow them in every episode:
- Every picture prompt starts with the series look sentence.
- No real people, brands, logos or readable trademarks.
- Characters keep their face, hair, clothes and voice in every shot unless the story changes them.
- Pictures before video: never animate a shot before I approve its picture.
- Two takes per moving shot; I pick the better one.
- Anything that costs money: show the price first and wait for my yes.
Also copy the characters, places and props from studio/series.md into memory.json now, in this shape: {"characters":[{"name","look","voice","picture"}], "places":[{"name","description","picture"}], "props":[{"name","description","picture"}], "rules":[...]}. The pictures are added later (P3, P5).
```

## P3 · A character sheet (once per character)

```text
Make a character sheet for <NAME> from studio/series.md: a front view, a three-quarter view, a side view and a close-up of the face, same outfit, plain background, with the series look. Use the best picture model installed. Save it to studio/cast/<name>/sheet.png and add the character to memory with a one-line look description I can reuse in prompts. Show me the sheet; I'll ask for changes before we keep it.
```

Tip: if the face drifts between shots later, ask Claude to train a small character LoRA from the approved sheet (it will tell you if your card can do it).

## P4 · A voice (once per character)

```text
Make a demo voice for <NAME> with Chatterbox from the voice notes in memory (age, accent, pace, mood). Generate the same test line three ways: "<a line this character would say>". Save them to studio/cast/<name>/voice-1.wav, -2, -3. Play nothing automatically; list the files and I'll pick one. Save my pick as this character's voice for every episode.
```

## P5 · Places and props (once each)

```text
Save <PLACE> and <PROP> to memory with one picture each (studio/memory/<name>.png) and a one-line description I can reuse. Every shot in that place must use the same description.
```

## P6 · Plan an episode and its shot list

```text
Write episode <N> with me: <LENGTH, e.g. 75> seconds, 2 people, 1 room, and one surprise near the end. First give me the story in 5 sentences and save it to studio/episodes/ep<N>/story.md. When I say OK, write the shot list (8–14 shots) to studio/episodes/ep<N>/shots.json and to my dashboard, one object per shot:
{ "id": "S01", "seconds": 5, "place": "<from memory>", "characters": ["<names>"], "speaker": "<name or empty>", "props": ["<from memory>"], "picture": "<look sentence> + <what we see>", "moves": "<what moves, in one line>", "line": "<spoken line or empty>", "how": "<how it's said>", "status": "planned", "takes": [], "picked": null }
Later, each take is added to "takes" as {"id": "T1", "file": "", "note": ""}. Every line must fit its shot (about 2.5 words per second). Keep moving shots to 4–6 seconds (one video clip); talking shots can be longer. Use only characters, places and props that are in memory. Show me the table; I approve shots one by one.
```
