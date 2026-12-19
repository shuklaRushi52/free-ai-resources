# 13 · Video Effect Prompts (Claude Code + Astra)

From the Short **"Is GPT-6.3 Astra worth the hype?"** (Rushi Shukla, [@rushi-shukla-ai](https://www.youtube.com/@rushi-shukla-ai)).

Five copy-paste prompts that put these effects on your own footage: a comet trail on a thrown ball, recolouring an object while it moves, an X-ray window, a face mesh that reads the mood, and writing in the air with your finger. Each one comes in a Claude Code version and a GPT-6.3 Astra version.

## Download

**[video-effect-prompts.zip](video-effect-prompts.zip)**: click it, then click **Download raw file** (the down-arrow at the top right).
Or just open the files below and copy from GitHub.

| File | What it is |
|---|---|
| [01-claude-code-effect-prompts.md](01-claude-code-effect-prompts.md) | A Start block plus the 5 effect prompts for Claude Code. Free tools only (Python, OpenCV, MediaPipe, ffmpeg); Claude installs what's missing. |
| [02-astra-codex-effect-prompts.md](02-astra-codex-effect-prompts.md) | The same 5 effects for GPT-6.3 Astra in Codex or ChatGPT. |

## Start in 3 steps

1. Put your clip in a folder and open Claude Code there (or open Codex / ChatGPT with Astra).
2. Claude Code: paste the **Start** block once. Astra: skip this.
3. Paste one effect block, change the [brackets], check the 4 stills, then say "go".

## Good to know

- **Tested on 19 Dec 2026 (Claude Code route):** all five effects were built the way the prompts describe, with Python, OpenCV and MediaPipe, on real footage: the mood mesh and X-ray window on a 9:16 talking-head clip, the fingertip trail on a real hands clip (hand found in 180 of 180 frames), and the comet trail and recolour on a test clip of a thrown ball. The tests are where three of the rules came from:
  - Recolour first tinted a warm highlight on a forehead. Hence "only that one object".
  - The mood label first stayed on "Calm" for a whole talking clip, because a beard kept every score tiny. Hence "calibrate to this face".
  - Fingertip jumps draw stray lines. Hence "skip a segment over ~120 px".
- The X-ray in the Claude version is a stylised look (inverted, cyan, glowing edges), not a real skeleton.
- The Astra versions weren't run by us. They describe the same results for Astra to build its own way.
- For #5, write big and slowly with your palm to the camera.
- Not affiliated with Anthropic or OpenAI. Free to use and share.
