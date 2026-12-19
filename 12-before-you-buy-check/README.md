# 12 · Before-You-Buy Check

From the Short about **Claude reading Reddit, X and YouTube with Agent Reach** (Rushi Shukla, [@rushi-shukla-ai](https://www.youtube.com/@rushi-shukla-ai)).

A copy-paste prompt that has Claude check what real owners complain about before you buy something: Reddit threads and YouTube reviews, every claim linked to the exact comment or timestamp. Plus the 5-minute setup.

## Download

**[before-you-buy-check.zip](before-you-buy-check.zip)**: click it, then click **Download raw file** (the down-arrow at the top right).
Or just open the files below and copy from GitHub.

| File | What it is |
|---|---|
| [01-before-you-buy-prompt.md](01-before-you-buy-prompt.md) | The prompt. Fill in the product, what you'll use it for and your budget. You get a verdict, the top complaints with how many owners mention each, quotes with links, what to check before paying, and alternatives. |
| [02-setup-agent-reach.md](02-setup-agent-reach.md) | Install Agent Reach in Claude Code with one pasted line, switch on Reddit, and why to use a spare account. |

## Start in 3 steps

1. Follow [02-setup-agent-reach.md](02-setup-agent-reach.md) once (about 5 minutes).
2. Copy the prompt from [01-before-you-buy-prompt.md](01-before-you-buy-prompt.md) and fill in the three lines in [brackets].
3. Paste it into Claude Code and read the report before you pay.

## Good to know

- **Tested on 19 Dec 2026:** a fresh Claude, given only this prompt and two real long-term YouTube reviews of the Sony WH-1000XM6 (6 months and 1 year), ran it twice for two different buyers. Both times it returned the full report: verdict "BUY IF they fit your ears" (on sale for one buyer, from a store with a good return window for the other), complaints counted "2 of 2" vs "1 of 2", 50+ quotes that all matched the reviews word for word, timestamp links that land on the quote, and alternatives. It said at the top that Reddit and X were missing. The Reddit and X steps depend on Agent Reach's own channels and weren't run by us.
- You need Claude Code (it comes with a paid Claude plan). Agent Reach itself is free and open source.
- For Reddit and X, use a spare account (see the setup file).
- Not affiliated with Anthropic or the Agent Reach project. Free to use and share.
