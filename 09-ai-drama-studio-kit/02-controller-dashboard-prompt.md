# 02 · Build your controller (a dashboard you install as an app)

Paste this into a normal Claude chat in the **Claude desktop app** (Mac or Windows). Claude builds the dashboard as an artifact. Then click the artifact's title → **Install as app** → **Install**, and it opens in its own window like any other program.

```text
Build me a dashboard artifact called "Drama Studio" that runs my AI drama studio. Keep it simple, readable at a glance, dark theme, one accent colour.

FOUR PAGES (tabs at the top):
1. Monitor: what my studio is doing right now. GPU use %, video memory used/total, GPU temperature, the model that's loaded, the shot it's working on, a progress bar with time left, and a list of the last 10 jobs (done / failed / waiting) with their times.
2. Dramas: my series. Each drama has a title, a one-line story and a "look" sentence that is added to every picture. Each drama has episodes; each episode has a shot table with columns: #, picture (the picture prompt; show the picked image's file name once it exists), what moves, speaker, line, how it's said, takes, picked take, status (planned / approved / picture done / video done / picked). Clicking a shot opens its plan. I can approve a shot, pick a take and write a redo note on any take (each take has its own note).
3. Memory: the things every episode reuses: characters (name, look, voice notes, reference picture), places, props and my rules (for example "no logos", "warm light"). I can add, edit and delete items.
4. Settings: where each step runs (My PC / rented GPU / a cloud model) with an editable estimated price per run next to each option and its source (if unknown, show "ask first"), my VRAM tier, the project folder path, and a switch "always ask me before anything that costs money" that is on and can't be turned off.

DATA:
- Keep everything in a single JSON state object with this shape: { dramas[], memory{characters[], places[], props[], rules[]}, queue[], monitor{}, settings{} }. monitor = { gpu_percent, vram_used_gb, vram_total_gb, temp_c, model, shot, progress (0–1), eta_min, updated }. Each queue item = { job, shot, status: waiting|running|done|failed, started, seconds, error }. Each shot = { id, seconds, place, characters[], speaker, props[], picture, moves, line, how, status, takes[{id, file, note}], picked }. Save it so it's still there when I reopen the app.
- Add "Export state" and "Import state" buttons (JSON), so my studio agent in Claude Code can read the plan and write back progress through a file called studio/state.json.
- If this app has permission to read files on my computer, read studio/state.json from my project folder every 5 seconds and show its progress on the Monitor page. Only read that project folder. Only write a file when I press a Save button (disabled when the app has no file access). If it doesn't have that permission, show a small note explaining which permission level it would need and why, and keep working with Import/Export.
- Start with one example drama (2 characters, 1 place, 1 episode with 6 shots) so I can see how it works, and a "Clear example" button.

RULES:
- Never start or pay for anything by itself. The dashboard plans and shows; my Claude Code session does the work.
- Show prices before anything paid, marked as estimates with their source.
```

## After you install it

- The first time, the app may ask for a permission level. **Default** (what a browser could do) is enough for planning with Import/Export. Give **full computer access** only if you built the app yourself and want it to read your project folder. Each permission is asked again after the app changes.
- You need to be online and signed in to Claude Desktop to open the app, and its calls to Claude count toward your plan's usage.
- To change it, just ask Claude in the same chat: "add a page for music", "make the shot table bigger". The installed app updates.
- Docs: [Install an artifact as an app](https://support.claude.com/en/articles/18516354-install-an-artifact-as-an-app).
