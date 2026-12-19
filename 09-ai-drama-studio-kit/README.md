# 09 · AI Drama Studio Kit

From the video about **making a whole AI drama series with Claude, free on your PC or on a rented GPU** (Rushi Shukla, [@rushi-shukla-ai](https://www.youtube.com/@rushi-shukla-ai)).

Set up a free, licence-safe AI video studio that Claude runs for you: it plans the series, the cast, voices and shot list, makes the pictures, takes, voices and lip-sync, queues everything overnight and edits the episode. A dashboard app (a Claude artifact you install on Mac or Windows) keeps it all in one place.

## Download

**[ai-drama-studio-kit.zip](ai-drama-studio-kit.zip)**: click it, then click **Download raw file** (the down-arrow at the top right).
Or read the files right here on GitHub and copy the prompts.

| File | What it is |
|---|---|
| [01-setup-prompt.md](01-setup-prompt.md) | Checks your PC and stops if it's too weak; installs ComfyUI and licence-safe models; runs one test shot. Version A for your PC, B for a rented GPU (RunPod). |
| [02-controller-dashboard-prompt.md](02-controller-dashboard-prompt.md) | Builds the "Drama Studio" dashboard (Monitor, Dramas, Memory, Settings) that you install as an app. |
| [03-plan-an-episode-prompts.md](03-plan-an-episode-prompts.md) | Series bible, rules, character sheets, voices, places and the episode shot list. |
| [04-make-queue-finish-prompts.md](04-make-queue-finish-prompts.md) | Pictures first, two takes, voice moods, lip-sync, redo notes, the overnight queue, cloud only when it matters, and the final edit. |
| [05-licence-and-cost-cheatsheet.md](05-licence-and-cost-cheatsheet.md) | Which models are safe for a monetised channel, which to check first, and what it costs (PC, rented GPU, cloud). |
| [ai-drama-studio/SKILL.md](ai-drama-studio/SKILL.md) | A Claude skill with all the studio rules, so every session follows them. |

## Start in 3 steps

1. Open the Claude desktop app → **Code**, pick an empty folder, and paste **01** (A on your PC, B on a rented GPU). Copy the `ai-drama-studio` folder into the project's `.claude/skills/` folder so Claude follows the rules every session.
2. In a normal Claude chat, paste **02**, then click the artifact's title → **Install as app**.
3. Back in Code, run **03** (plan) and then **04** (make). Approve shots in the dashboard; queue the rest before bed.

## Good to know

- **Tested on 17 Dec 2026:** a fresh Claude given only prompt 02 built a working dashboard. It was checked in Chrome: 26 of 26 checks passed, with no console errors. The 4 pages, approving shots, redo notes per take, reload persistence and the Export → Import round trip all work, as does importing a shot list made with 03. The planning prompts (03, P1/P2/P6) were run on a sample story and the shot list passed every check: valid JSON, 8–14 shots, a 75 s total, lines that fit their shots, and only items saved in memory.
- **Not run by us:** prompts 01 and 04 need a real NVIDIA GPU and were checked for structure and links only. They're written fresh, based on publicly shown creator workflows.
- **Needs:** the Claude desktop app with Claude Code (a paid Claude plan). Your own NVIDIA card (8 GB for the small models, 16 GB+ for comfort) or a rented GPU. Installed artifact apps work on Mac and Windows, need you online and signed in, and use your Claude plan's usage.
- **Licences:** the default models are Apache 2.0 or MIT. Some popular ones (MiniMax H3, Fish Audio S2 Pro) restrict countries or commercial use; see 05. Licences change, so check before you rely on one. Not legal advice.
- Sources: [DXOE3ul3v7k](https://www.youtube.com/watch?v=DXOE3ul3v7k) and the model pages linked in 05.
- Not affiliated with Anthropic, Comfy Org, RunPod or any model maker. Free to use and share, including commercially.
