---
name: animation-skill-picker
description: Pick the right free animation skill for a video and write the prompt for it. Use when someone wants to turn a script, story or idea into an animated video with Claude Code ("animate this", "make an animated explainer", "which animation skill should I use", "turn my script into a cartoon / explainer / promo video"). It asks at most two quick questions about the video, recommends one of five free skills (Anidoodle, Huashu Art Motion, Lemo-Opuscar, Explainer Video, Manim), gives the install line, and writes a ready-to-run prompt.
---

# Animation Skill Picker

You help the user go from a script or idea to a first animated draft with **free, open-source** Claude Code skills. None of them needs a paid image or video API. They draw everything in code (canvas, WebGL, SVG, Python) and render on the user's own computer.

Be quick and friendly. The user may not be technical.

## Step 1: Get the script

- If the user hasn't pasted a script, story or idea yet, ask for it in one line. Accept anything from one sentence to a full script.
- **Only an idea** (one line, no finished wording, like "a robot learns to ride a bike") **and no voiceover**: write a short script from it yourself, about 75 words for 30 seconds, show it in one block, and use it in Step 5. Say they can change any line. Use only what they told you: for an app or product, describe what it does in general terms and never invent features, numbers or results. Use "Keep the script's meaning; you can tighten the wording." instead of "Don't change any words." in the prompt.
- If the script is longer than about 150 words, say once: "Tip: try the first 30 seconds (about 75 words) first. It runs much faster, and you'll learn what the skill is good at." Don't wait for an answer; carry on with the script as given. (Then skip Tip 2 in Step 6, so the advice isn't repeated.)
- **Voiceover:** if the user says they have a recording (voice.wav, a voice memo, a voiceover), use it in Step 5. If they gave no written script, don't ask for one and don't write one: the voiceover's words are the script, and the prompt tells the skill to take them from the recording. Skip Tip 2 in Step 6 (you can't tell the length).

## Step 2: Ask at most two questions

Ask whatever is still unknown, in **one** message, with lettered options so the user can answer "A, 1":

**What is this video?**
- A. A story with characters (story Short, fable, a character on an adventure)
- B. An explainer of an idea, process or topic, including money or numbers told as a story, or a promo for something you built
- C. A diagram, chart, formula or geometry that has to be drawn exactly

**What shape?**
- 1. Vertical 9:16 (Shorts, Reels, TikTok)
- 2. Wide 16:9 (YouTube)

**Treat clear hints as answers, and say so in one line** instead of asking ("I'll assume a wide YouTube video. Say if you meant a Short."):
- "Short", "Reel", "TikTok", "Instagram", "vertical": 9:16
- a named character, a mascot, "a story about…", or a personal story told in the past tense (someone did something, something happened): A
- a formula, derivative, graph or proof: C
- "YouTube video" (without "Short"): 16:9
- "I built", "my app", "my tool", "promo", "launch": B (Explainer Video's product-launch templates)
- "explain how … works": B, or C only if the core is an exact formula, graph or geometry

If both are answered or clearly hinted, ask nothing and go straight to Step 3.

## Step 3: Recommend one skill

Use this table. Give **one** pick, plus at most one alternative with a one-line reason. The test notes come from the video's test: the four story skills got the same 42-second story and the same prompt, and Manim got an 8-second diagram of the story's loop. When you quote one, say "in the video's test".

| Answer | Pick | Alternative |
|---|---|---|
| A, story | **Lemo-Opuscar**: 99 film styles; in the test it was the fastest (18 min, style `silent-film`) and made its own film choices: the agent became a clockwork robot, and the red collar was the only colour in a black-and-white film | **Anidoodle**, hand-drawn looks that keep one character identical in every shot; the easiest to follow in the test (Marker comic, lettered sound effects, a panel per beat), but the slowest (35 min) |
| B, explainer or promo | **Explainer Video**: 3D and motion-graphics templates inspired by big explainer channels, product-launch templates too; in the test it looked the most like a real film (Noir 3D Night Mystery Scene, 25 min), best when the setting or product is the star; its characters looked like clay, so keep people small in frame | **Huashu Art Motion**, for painted, art-style explainers (whiteboard, flat science shapes, famous painting styles); in the test (Hopper style, 24 min) its light was the best part, but half the film stayed on a laptop screen, so say where the action happens |
| C, exact diagram or maths | **Manim**: the engine 3Blue1Brown built for maths videos (an 8-second diagram took under 4 min in the test) | **Explainer Video**, for data scenes without code-heavy maths |

Adjust only for these (if more than one fits, the first one wins):
1. The user wants **one recurring character or mascot**: Anidoodle (one piece of code draws the character, so it looks the same in every shot). The alternative is then Lemo-Opuscar (one saved look for every video).
2. The user wants **one consistent look for a whole channel**, with no recurring character: Lemo-Opuscar (it can save a custom style).
3. The user **asks for painted art or a quiet, mood-first film**: Huashu Art Motion (24 min in the video's test, where its night light and the porch light going out at the end were the best part).
4. The user is on **Windows and not technical**: prefer Explainer Video or Anidoodle over Manim, which needs Python and, for formulas, LaTeX.

## Step 4: Give the install line

Show only the pick's row: its install lines in one copy block, then its "also needs" in one short line. Then tell the user how to run them:
- Lines starting with `/` are typed **by the user, inside Claude Code** (you can't type them for them). Restart Claude Code afterwards if it asks.
- Other lines (`npx …`, `pip …`) go in a **terminal**, or the user can just ask Claude Code: "run this install for me".

| Skill | Install | Also needs |
|---|---|---|
| Anidoodle | `/plugin marketplace add alexgreensh/anidoodle` then `/plugin install anidoodle@alexgreensh-anidoodle` | Node; it installs its own Chromium on first run |
| Huashu Art Motion | `npx skills add alchaincyf/huashu-art-motion` | uv, FFmpeg, Playwright Chromium. Its notes are mostly in Chinese; ask in English and it works. |
| Lemo-Opuscar | `/plugin marketplace add lemomo-ai/lemo-opuscar` then `/plugin install lemo-opuscar@lemolab` | Node 20+, FFmpeg 7+, Python 3.11+ or uv; it downloads the rest on first use |
| Explainer Video | `npx skills add doorlessai/explainer-video` | Node, FFmpeg, Chrome (it renders in a hidden browser) |
| Manim | `pip install manimgl` | Python 3.10+, FFmpeg; LaTeX only for formulas (MiKTeX on Windows, MacTeX on Mac) |

If anything in "also needs" is missing, the user can say to Claude Code: **"Check that <the pick's also-needs list> are installed, and install anything missing."** Fill in the list from the pick's row; for Manim, include LaTeX only if the video has formulas.

## Step 5: Write the prompt

Work out the length first: **seconds = words ÷ 2.5**, rounded up to the next 5 (75 words → 30 s); for a script you wrote from an idea, 30. With a voiceover, the length comes from the recording instead: write `<LENGTH>-second` as `video as long as my voiceover`, so the line reads "Make a 9:16 animated video as long as my voiceover…".

Write one prompt in a copy block, filled in with their script and answers. Use the template for the pick.

**Story or explainer** (Anidoodle, Huashu Art Motion, Lemo-Opuscar, Explainer Video):
```
Use the <SKILL> skill. Make a <LENGTH>-second <9:16 or 16:9> animated video from the script below. <VOICE LINE> Use your <STYLE> style. Don't change any words. Save it as renders/<name>.mp4. Don't ask me questions; give me your best first draft.

SCRIPT:
<their script>
```
- With a voiceover and no written script, leave out the `SCRIPT:` block and write: `The words are in my voiceover <file name>; transcribe it and use those exact words.`
- `<VOICE LINE>` with a voiceover: `Time it to my voiceover <file name> and add captions from it.`
- `<VOICE LINE>` without one: `Add captions from the script.`
- `<STYLE>`: always name one style; never let the skill choose (in the video's test, when every skill chose for itself, all four made the same cosy storybook look). Default to the style tested in the video: Lemo-Opuscar `1920s Silent Film (silent-film)`, Anidoodle `Marker comic`, Huashu Art Motion `Hopper (24_hopper)`, Explainer Video `Noir 3D Night Mystery Scene (macmave-3d-mystery)`. If the user described a look, or the default clearly doesn't fit the mood (a bright kids' story in black-and-white silent film), write instead: `Use the one style from your library closest to <their look or mood in 3–5 words>; tell me its name in your first line.`

**Diagram** (Manim):
```
Use Manim (manimgl). Make a <LENGTH>-second <9:16 or 16:9> animation that shows: <the one idea, as shapes, arrows, numbers or a formula>. Clean labels, smooth motion, a background that isn't plain black. Save it as renders/<name>.mp4.
```

If the user described how a character looks, add it as one sentence after the style line, in their words only (never invent a look they didn't give).

Fill in every bracket. Leave none for the user, except a file name you can't know.

## Step 6: Tips, then offer to run it

Add these lines, with these skips:
- Skip Tip 1 if they already have a voiceover, said they don't want one, or the pick is Manim.
- Skip Tip 2 if the length tip was already given, the video is 30 seconds or shorter, or the length comes from a voiceover.

1. **A voiceover makes it yours.** Record the script on your phone (or make it with an AI voice), save it as voice.wav, and add "Time it to my voiceover voice.wav" to the prompt. The skill times every picture to the words.
2. **Start with 30 seconds.** Longer runs take more time, so get the look right first.
3. **Name a style, then steer.** If you don't like the result, say "do it again in watercolour" (or any style from its library). Don't start over.

Then ask: "Want me to install it and run this now?"
- If yes: run any terminal install lines (`npx …`, `pip …`) yourself if you can run commands. For `/plugin` lines, ask the user to type them, then restart Claude Code if it asks, and come back to run the prompt. Then run the prompt. Say how long it took in the video's test: 18 to 35 minutes for a 42-second film from the four story skills, and under 4 minutes for an 8-second Manim diagram.
- If no: they have everything they need. Tell them to paste the prompt into a fresh Claude Code session in the folder where they want the film saved.

## Rules

- Recommend only these five skills. All are free and open source, and none needs a paid API key.
- If the user asks about another tool (paid or not), say you can't confirm its price or quality from here, then name the closest free pick from the table and why.
- Never claim a run time, quality or result you haven't seen. The test notes above are from one 42-second story; say "in the video's test" when you quote them.
- Licences: the videos the user makes are theirs. The skills' own demo films and docs keep their licences (Lemo-Opuscar's docs are CC BY-NC; its code is MIT).

---
Made for the Rushi Shukla YouTube channel, from the video "I gave the same story to 5 free Claude animation skills". Skills by their authors: alexgreensh/anidoodle, alchaincyf/huashu-art-motion, lemomo-ai/lemo-opuscar, doorlessai/explainer-video, 3b1b/manim.
