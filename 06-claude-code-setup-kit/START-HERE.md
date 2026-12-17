# Claude Code Setup Kit: start here

Free kit from the video **"30 Claude Code tricks, proven on my own setup"** by Rushi Shukla (YouTube: @rushi-shukla-ai).
Everything I typed and every file I showed is in here, made generic so it works on your setup.

| File | What it does | Video |
|---|---|---|
| `CLAUDE.md` | Starter instructions: a short map of your project, rules written with a reason, and the "trust the files" line | Tricks 5, 6, 8, 15 |
| `settings-snippet.json` | Keeps your session history for a year, and blocks risky actions with deny rules | Tricks 9, 23 |
| `settings-explained.md` | What each line of the snippet does, and how to merge it safely | Tricks 9, 23 |
| `session-handoff/SKILL.md` | A skill: say "handoff" and Claude writes a note you paste into a fresh session | Trick 27 |
| `prompt-lines.md` | Every line I typed in the video, ready to copy | Tricks 2–30 |
| `TESTED.md` | How each part was tested, and what happened | |

## 5-minute setup

You need Claude Code installed (terminal, VS Code, JetBrains or the desktop app). No coding needed.

**1. Instructions (2 min).** Copy `CLAUDE.md` into the root folder of your project. Open it and replace the example rows with your own: where things live, and two or three rules with their reasons. Delete anything you don't need; shorter is better.
- *Want it in every project?* Put it in your user folder instead:
  - Windows: `C:\Users\<you>\.claude\CLAUDE.md`
  - Mac / Linux: `~/.claude/CLAUDE.md`

**2. Settings (2 min).** Open your user settings file (create it if it doesn't exist):
- Windows: `C:\Users\<you>\.claude\settings.json`
- Mac / Linux: `~/.claude/settings.json`

Copy the two settings from `settings-snippet.json` into it. If the file already has a `permissions` section, add the deny lines to it instead of making a second one. `settings-explained.md` shows exactly how.

**3. The handoff skill (1 min).** Copy the whole `session-handoff` folder into your skills folder:
- Windows: `C:\Users\<you>\.claude\skills\`
- Mac / Linux: `~/.claude/skills/`

You should end up with `.claude\skills\session-handoff\SKILL.md`. Start a new Claude Code session, and when a chat gets long, say **"handoff"**.

**4. Keep `prompt-lines.md` open** while you work, and paste the lines as you need them.

**Check it worked.** In a new session, type `/doctor`. It reports settings files that don't parse. Then ask Claude: *"What does my CLAUDE.md tell you to do when my notes and files disagree?"*

## Good to know

- **Tested** on Claude Code 2.1.347 (Windows 11), December 2026: the settings load and the deny rule blocks `git push`; the handoff skill triggers on "handoff" and saves a note; the CLAUDE.md "trust the files" line makes Claude report a wrong path instead of quietly working around it; the prompt lines were run on a sample project. Full results are in `TESTED.md`.
- Commands like `/goal`, `/fork`, `/background` and `/doctor prompt-audit` need a recent Claude Code version. If one is missing, run `claude update` (or update the extension).
- Artifacts need a Pro, Max, Ultra, Team or Enterprise plan.
- Nothing in this kit sends data anywhere. It's plain text files.
- Free to use, change and share. Credit is nice, not required.
