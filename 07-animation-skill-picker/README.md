# Animation Skill Picker (free Claude skill)

Paste in your script. Answer two questions. Get the right free animation skill, its one-line install and a ready-to-run prompt.

From the video **"I gave the same story to 5 free Claude animation skills"** on the Rushi Shukla channel.

## Install (2 minutes)

1. Download and unzip `animation-skill-picker.zip`.
2. Put the `animation-skill-picker` folder in your Claude skills folder:
   - **Windows:** `C:\Users\<you>\.claude\skills\`
   - **Mac / Linux:** `~/.claude/skills/`
3. Restart Claude Code.

No Claude Code yet? Download the Claude desktop app, open the Code tab, and paste this repo link with "install this skill".

## Use it

In Claude Code, say:

```
Help me animate this script: <paste your script>
```

or just: **"Which animation skill should I use?"**

It asks two questions (what kind of video, and vertical or wide), then gives you:
- one recommended skill, plus an alternative
- the install line
- the prompt, filled in with your script

## The story from the video

To test a skill the same way the video did, use this 42-second story, "Nine days" (`story-brief.md` has it too):

> Biscuit slipped his collar during the fireworks. For nine nights, Maya left the porch light on. On the tenth, she typed one line to an AI agent: "Please find my dog." It thinks: scared dogs run, then hide. Where would he end up? It uses a tool: it scans every shelter listing in the city. It checks: brown dog, white paw... no. Not him. Think. Use a tool. Check. Repeat. Shelter forty-one. A brown dog. One white paw. A torn red collar. That night, Maya turns off the porch light. He's coming home.

## Good to know

- All five skills it recommends are free and open source, and none needs a paid image or video API: Anidoodle, Huashu Art Motion, Lemo-Opuscar, Explainer Video and Manim.
- Its picks come from a real test: the same 42-second story went to the four story skills, each in one named style, and Manim drew the story's loop. Lemo-Opuscar was the fastest and the most inventive, Explainer Video looked the most like a real film, Anidoodle was the easiest to follow, and Huashu Art Motion had the best light.
- Works on Windows and Mac. You need Node and FFmpeg; Manim and Huashu also need Python/uv. Claude Code can install them for you.
- Runs take a while (18 to 35 minutes for the 42-second story in the test). Start one and do something else.
- Tested: the picker was dry-run 10 times on different scripts (story Shorts, explainer, product promo, maths, a mascot with a voiceover), and every gap found was fixed. Details in `TESTED.md`.
- It never makes up prices or results: ask about a tool it doesn't know and it says so, then names the closest free pick.
- Not affiliated with Anthropic or with any of the five skills' authors. Free to use and share.
