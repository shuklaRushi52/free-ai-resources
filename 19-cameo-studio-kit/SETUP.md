# Setup (about 15 minutes, once)

You need Claude Code, Python, ffmpeg and a fal.ai key. Windows and Mac steps are side by side.

## 1. Claude Code

Install Claude Code (the Claude desktop app → **Code**, or the command-line version from claude.com/claude-code).
It needs a paid Claude plan.

## 2. Python 3.10 or newer, ffmpeg and curl

| | Windows (PowerShell) | Mac (Terminal) |
|---|---|---|
| Python | `winget install Python.Python.3.12` (or python.org, tick "Add python.exe to PATH") | `brew install python@3.12` |
| ffmpeg | `winget install Gyan.FFmpeg` | `brew install ffmpeg` |
| curl | already installed on Windows 10/11 | already installed |

Close and reopen the terminal, then check: `python --version` and `ffmpeg -version`. (On a Mac the command may be
`python3`.) If ffmpeg isn't on your PATH, set an environment variable `FFMPEG` to the full path of `ffmpeg`.

## 3. The Python packages

```
pip install opencv-python numpy mediapipe yt-dlp
```
- `opencv-python`, `numpy`, `mediapipe`: the face paste (fix 3), light match (fix 4), movement check (fix 6) and
  the joins. If pip can't find mediapipe for your Python version, use Python 3.11 or 3.12.
- `yt-dlp`: only for recasting clips from a link.
- Optional, for the smoothest 60 fps: `pip install rife-ncnn-vulkan-python` (needs a graphics card with Vulkan:
  most NVIDIA, AMD and Intel cards). Without it, the kit uses ffmpeg's own smoothing, which is slower and a little
  softer.

## 4. A fal.ai account and key

1. Sign up at fal.ai and add a little credit under **Billing** (it's pay as you go: you pay per clip, nothing
   monthly, and the credit doesn't expire the way plan credits do). $10 covers a few finished cameos.
2. Go to **fal.ai/dashboard/keys** → **Add key** → copy it.
3. Save it as an environment variable called `FAL_KEY`, in **your own terminal** (never paste the key into a chat
   with Claude or anyone else):

| Windows (PowerShell or Command Prompt) | Mac (Terminal, zsh) |
|---|---|
| `setx FAL_KEY "paste-your-key-here"` | `echo 'export FAL_KEY="paste-your-key-here"' >> ~/.zshrc` |
| then close and reopen the terminal **and** Claude Code | then `source ~/.zshrc` and restart Claude Code |

Check it without showing it: `python -c "import os; print('FAL_KEY set' if os.environ.get('FAL_KEY') else 'missing')"`

The scripts hand the key to curl through stdin, so it never appears on a command line or in a log. If a key ever
leaks, delete it on the same keys page and make a new one.

## 5. Install the two skills

Copy both folders from `skills/` into your Claude skills folder:

| Windows | Mac |
|---|---|
| `%USERPROFILE%\.claude\skills\` | `~/.claude/skills/` |

So you end up with `.claude/skills/cameo-movie-studio/SKILL.md` and `.claude/skills/character-recast-studio/SKILL.md`.
(To use them in one project only, put them in that project's `.claude/skills/` instead.) Restart Claude Code.

## 6. Check it works (free)

Download the two face models once and price the example movie. Nothing is spent:
```
python ~/.claude/skills/cameo-movie-studio/scripts/models.py
python ~/.claude/skills/cameo-movie-studio/scripts/plan_check.py ~/.claude/skills/cameo-movie-studio/assets/example-plan.json
```
(On Windows, use `%USERPROFILE%\.claude\skills\...` in Command Prompt, or `$HOME\.claude\skills\...` in PowerShell.)
The second command prints the scene count and a price, and writes a `storyboard.md` next to the plan.

Then, in Claude Code, say: **"Make a cameo: [STAR] walks into my room and high-fives me. My photo is me.jpg."**
Claude runs the setup check, asks a few questions, shows the storyboard and the price, and waits for your yes.
