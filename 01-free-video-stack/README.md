# Free Video Stack (free Claude skill)

From my video on AI video editing with free open-source repos. It's a Claude skill that sets up and runs
FFmpeg plus 10 free repos (faster-whisper, DeepFilterNet, Playwright, HyperFrames, Remotion,
RobustVideoMatting, IOPaint, Video-Depth-Anything, MediaPipe, rembg) when you ask in plain English.

**Download:** [free-video-stack.zip](free-video-stack.zip). On the file page, click **Download raw file**.

## Install in 3 steps

1. **Unzip** it. You get a folder called `free-video-stack`.
2. **Move that folder** into your Claude skills folder:
   - Windows: `C:\Users\<you>\.claude\skills\`
   - Mac: `~/.claude/skills/`
3. **Open Claude Code** and type: `set up my free video stack`

The 10 prompts from my video are in [ten-prompts.md](free-video-stack/ten-prompts.md), ready to copy.

Then ask for a job in plain words, for example "transcribe this video", "remove the pauses",
"clean the voice in this clip" or "blur my background".

## What's inside

| File | What it is |
|---|---|
| `ten-prompts.md` | The 10 video editing prompts from the video, word for word, in order |
| `SKILL.md` | The skill: when Claude uses it, and the plan-first workflow |
| `reference/install.md` | Install steps for each repo, Windows and Mac |
| `reference/recipes.md` | The exact command for each job |
| `reference/gotchas.md` | Real errors I hit while building this, with fixes |
| `scripts/` | The helper scripts the skill runs |
| `cheat-sheet.pdf` | One page: the 10 repos, what each does, its licence |
| `LICENSES.md` | Licence notes. Read this before commercial use |

## Good to know

- **Tested** on Windows 11 with an NVIDIA RTX 3050 (6 GB), every repo. The Mac steps come from the official docs and were **not tested on a Mac**.
- **Licences:** everything is free to use. Check `LICENSES.md` before commercial use, because Remotion and the larger depth models have limits.

Free to use and share.
