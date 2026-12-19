# Set up Agent Reach in Claude Code (about 5 minutes)

Agent Reach is a free, open-source tool (MIT licence) that lets Claude read Reddit, X, YouTube, GitHub and the web without paid API keys. Project page: https://github.com/Panniantong/Agent-Reach

## 1. Install it

Open Claude Code and paste this line:

```
Install Agent Reach: https://raw.githubusercontent.com/Panniantong/Agent-Reach/main/docs/install.md
```

Claude reads the install guide and runs the steps. Allow it to run commands when it asks.

Doing it by hand instead (needs `uv`):

```
uv tool install https://github.com/Panniantong/Agent-Reach/releases/latest/download/agent-reach.zip
agent-reach setup
```

Don't install the package called `agent-reach` from PyPI. The project says that one isn't theirs.

## 2. Switch on the sites you want

- **YouTube, GitHub and the web** work straight after install.
- **Reddit** needs a login: ask Claude `Add the Reddit channel to Agent Reach` (or run `agent-reach add reddit`).
- **X/Twitter** needs a login too, and the project calls it experimental, so it can break.
- Check what's on with `agent-reach channels`.

## 3. Use a spare account for Reddit and X

For sites that need a login, Agent Reach copies that site's login cookie from your Chrome. It doesn't read your password. Platforms can limit accounts that look automated, so log into a **spare account** in Chrome for Reddit and X, not your main one.

## 4. Run the check

Open [01-before-you-buy-prompt.md](01-before-you-buy-prompt.md), fill in the three lines and paste it into Claude Code.

## Good to know

- Agent Reach is read-only: it can't post, comment, like or send messages.
- Speech-to-text for YouTube videos *without* captions needs a Groq or OpenAI key. Most reviews have captions, so you usually won't need one.
- Windows: if `uv` is missing, Claude installs it for you (`irm https://astral.sh/uv/install.ps1 | iex` in PowerShell).
