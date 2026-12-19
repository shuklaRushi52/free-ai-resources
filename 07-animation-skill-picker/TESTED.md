# How the picker was tested

16 Dec 2026. Each test gave the skill a different request in a fresh Claude session and checked every step against the skill's rules: did it ask the right questions (or none), pick the right skill, show the exact install line, work out the length, and fill in the prompt with no blanks left?

## Round 1: first version (3 tests)

| # | Request | Pick | Result |
|---|---|---|---|
| 1 | A story Short about a tiny robot named Bolt | Anidoodle, 9:16 | Right pick |
| 2 | A YouTube explainer of compound interest, on Windows, "not a coder" | Explainer Video, 16:9 | Right pick, Manim avoided |
| 3 | A promo for a habit-tracker app, plus "is Vox Director better?" | Brag | Right pick; didn't guess about the other tool |

The gaps found and fixed:
- The prompt asked for captions "from the voiceover" even when there was no voiceover.
- There was no rule for how long the video should be.
- It could be tempted to quote prices for tools it doesn't know. Now it says it can't confirm them.
- Brag's vertical version and its tips didn't match Brag's real options.
- Lemo-Opuscar's install line was given as a terminal command. It's typed inside Claude Code.

## Round 2: fixed version (4 tests)

| # | Request | Pick | Result |
|---|---|---|---|
| 1 | The Bolt story Short, no voiceover | Anidoodle, 9:16, 20 s | ✅ Pass |
| 2 | The compound-interest explainer for YouTube, with a voice.wav, on Windows | Explainer Video, 16:9, timed to the voiceover | ✅ Pass (Manim avoided, as the rule says) |
| 3 | The habit-tracker promo for Instagram | Brag, plus a 9:16 version | ✅ Pass (no shape question) |
| 4 | The derivative of x² in a Short, on a Mac | Manim, 9:16 | ✅ Pass (LaTeX listed because the video has a formula) |

Round 2 also noted small wording issues, which were tidied up afterwards: the voiceover length rule, when to skip each tip, no shape question for launch videos, and a list of clear hints that count as answers.

## Round 3: five skills, picks from the real runs (18 Dec 2026, 3 tests, run twice)

Brag was taken out, so launch and promo requests now go to Explainer Video's product-launch templates. The picks were re-ordered using the real runs from the video: the same 42-second story went to the four story skills, and Manim drew the story's loop as an 8-second diagram.

| Skill | Run time in the test | What stood out |
|---|---|---|
| Anidoodle (Marker comic) | 34.5 min | The easiest to follow: lettered sound effects, a panel per night, the loop as a comic diagram; feels more like an explainer than a sad story |
| Huashu Art Motion (Hopper, `24_hopper`) | 24.1 min | The best light, and the porch light going out at the end; half the film is a laptop screen with text too small to read |
| Lemo-Opuscar (1920s Silent Film, `silent-film`) | 18.1 min | The fastest and most inventive: the agent became a clockwork robot, the red collar the only colour; a stiff, puppet-like dog and faint captions |
| Explainer Video (Noir 3D Night Mystery Scene, `macmave-3d-mystery`) | 24.6 min | The only one that looks like a real film: wet reflective streets, rain in the lamp light, a search drone over 1,600 buildings; clay-like characters |
| Manim | 3.4 min | Exactly the diagram asked for, plus a "not yet" on the first lap |

These are the second runs (18 Dec), where each story skill was given one named style from its own library. On the first runs every skill chose its own style and all four made the same cosy storybook look, so the picker now always names a style in the prompt.

| # | Request | Pick | First run | After fixes |
|---|---|---|---|---|
| 1 | "I built a habit-tracker app. Make me a promo video for Instagram." | Explainer Video, 9:16 | Pass, but a one-line idea was treated as a finished script | ✅ Pass (it writes a 75-word script, and invents no app features) |
| 2 | A 29-word story about a grandmother's letters, no voiceover | Lemo-Opuscar, 15 s | Rules passed, but it still pushed a voiceover and a "start with 30 s" tip | ✅ Pass (asks only the shape; both tips skipped) |
| 3 | A mascot Short ("Bolt the robot") with voice.wav, no written script | Anidoodle | Fail: no way to fill in the script or the length | ✅ Pass (the length and words come from the voiceover) |

The gaps found and fixed:
- an idea vs a script
- the voiceover length
- a voiceover with no script
- the tip skips
- the mascot rule vs the one-channel-look rule
- `/plugin` lines that only the user can type
- the Manim run time
- one wording for "in the video's test"

**What these tests cover:** the picker's advice and prompts, dry-run in fresh sessions. The skills themselves were run end to end in the video, with the times above.
