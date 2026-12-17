# 06 · Claude Code Setup Kit

From the video **"30 Claude Code tricks, proven on my own setup"** (Rushi Shukla, [@rushi-shukla-ai](https://www.youtube.com/@rushi-shukla-ai)).

Set up Claude Code in about 15 minutes so it remembers your rules, checks its own work, can't touch what it shouldn't, and hands off cleanly to a fresh session.

## Download

**[claude-code-setup-kit.zip](claude-code-setup-kit.zip)**: click it, then click **Download raw file** (the down-arrow at the top right).
Or read the files right here on GitHub and copy what you need:

| File | What it does |
|---|---|
| [START-HERE.md](START-HERE.md) | The 5-minute setup, with Windows and Mac paths |
| [CLAUDE.md](CLAUDE.md) | Starter instructions: a project map, rules written with a reason, and the "trust the files and tell me" line |
| [settings-snippet.json](settings-snippet.json) + [settings-explained.md](settings-explained.md) | Keep your session history for a year, and block `git push` and secret files with deny rules |
| [session-handoff/SKILL.md](session-handoff/SKILL.md) | A skill: say "handoff" and Claude writes a note you paste into a fresh session |
| [prompt-lines.md](prompt-lines.md) | Every line typed in the video, ready to copy |
| [TESTED.md](TESTED.md) | How each part was tested |

## Start in 3 steps

1. Copy `CLAUDE.md` into your project folder and replace the examples with your own map and rules.
2. Add the two settings from `settings-snippet.json` to your `.claude/settings.json` (`settings-explained.md` shows how to merge them safely).
3. Copy the `session-handoff` folder into your `.claude/skills/` folder, start a new session, and say "handoff" when a chat gets long.

## Good to know

- Tested on Claude Code 2.1.347 (Windows 11) on 16 Dec 2026, in 8 fresh sessions on a sample project: the deny rules held, the handoff skill triggered and saved its note, the "trust the files" line caught a wrong path, and the prompt lines did what they say. Details in `TESTED.md`.
- Works on Windows, Mac and Linux, in the terminal, VS Code, JetBrains or the desktop app. Plain text files: nothing to install, nothing sent anywhere.
- Some commands (`/goal`, `/fork`, `/background`, `/doctor prompt-audit`) need a recent Claude Code version. Artifacts need a paid Claude plan.
- Not affiliated with Anthropic. Free to use and share, including commercially.
