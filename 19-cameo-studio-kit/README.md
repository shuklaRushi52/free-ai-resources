# 19 · Cameo Studio Kit

From the video **This or That with the Avengers** (Rushi Shukla, [@rushi-shukla-ai](https://www.youtube.com/@rushi-shukla-ai)):
six heroes, one chair, and every one of them is me.

Turn yourself into any hero and play this or that, or put yourself in a scene with any star you like. Claude Code runs the
whole thing. You pay per clip on fal.ai, with no subscription.

## Download

**[cameo-studio-kit.zip](cameo-studio-kit.zip)**: click it, then click **Download raw file** (the down-arrow at the
top right). Or read the files right here on GitHub and copy the prompts.

**From the video:**

| File | What it is |
|---|---|
| [hero-prompts.md](hero-prompts.md) | The real prompts that turned me into Iron Man, Black Panther, Ant-Man, the Scarlet Witch, Loki and Doctor Doom, plus a blank one for your own hero |
| [question-cards/](question-cards/) | All 18 question cards as ready pictures ([see them all](question-cards/overview.jpg)), and a page to make your own |
| [step-by-step.md](step-by-step.md) | The whole thing in six steps, from filming to the final cut |

**The tools behind it, and more to make:**

| File | What it is |
|---|---|
| [skills/character-recast-studio/](skills/character-recast-studio/SKILL.md) | The Claude Code skill that swaps you for a hero in a clip you already have, or lets five characters finish your sentence in your own voice |
| [skills/cameo-movie-studio/](skills/cameo-movie-studio/SKILL.md) | The Claude Code skill for cameos: a star walks into your room, high-fives you, sits down for dinner |
| [guest-list-prompts.md](guest-list-prompts.md) | Ready-to-paste cameo prompts for any star: rooms, walk-ins, high-fives, dinner scenes |
| [cost-sheet.md](cost-sheet.md) | What one clip costs, and when a monthly plan is cheaper |
| [SETUP.md](SETUP.md) | Install steps for Windows and Mac, and how to set your fal.ai key safely |

## Start in 3 steps

1. Follow [SETUP.md](SETUP.md): Python, ffmpeg, a fal.ai key saved as `FAL_KEY`, and the two `skills/` folders copied
   into your `.claude/skills/` folder.
2. Take one sharp phone photo of yourself in your usual light (or a still from your own video).
3. **Become a hero:** follow [step-by-step.md](step-by-step.md). **Or make a cameo:** in Claude Code, say: **"Make a cameo: [STAR] walks into my room and high-fives me. My photo is me.jpg."** Claude
   asks a few questions, shows the storyboard and the price, and waits for your yes before anything is paid for.

No Claude Code? Use [guest-list-prompts.md](guest-list-prompts.md) by hand: the picture prompts in any AI photo editor
that takes two pictures, the video prompts wherever you can run Kling 4.5 with a start and an end picture.

## The seven fixes, built in

| # | What goes wrong | The fix |
|---|---|---|
| 1 | The new room looks pasted on: the guest "presents the weather" | Change the room in the start photo, before any video exists |
| 2 | The star turns up as a stranger in their costume | Give the video model an end picture with the star's real face already in it |
| 3 | You come out looking like your cousin | Paste your real face back after every picture, colours matched |
| 4 | Their lighting crew against your lamp | Describe your real light in every prompt; grade only the guests to match |
| 5 | The high-five misses | Keep the clip to the last good moment, remake only the rest from that frame |
| 6 | Guests frozen like wax figures | Start picture only for "standing beside" moments, small living movements, and a movement check |
| 7 | Five characters, one sentence | One take split at your pauses, one character per part, your own voice kept |

## Good to know

- **Tested on 22 Dec 2026** (see `TESTED.md`): both skills load (valid frontmatter, every linked file and script
  present), all 17 scripts compile, and every free step was run on my own footage: the plan check and
  storyboard, the face paste and light match on a real cameo picture, the movement check on a moving and a frozen
  scene, the missed-high-five cut and join, the 60 fps smoothing, the scene joins and sound mix, the relay split (it
  found the same five split points I'd picked by hand, within 0.03 s) and the relay join, and the recast
  probe/cut/finish.
- **Paid steps** (Kling 4.5 scenes, HappyWan and Kling 4.0 recasts) use the same fal.ai models and calls that made
  my own clips; they weren't re-run for the test. The picture step now runs on fal.ai too (GPT Image 2,
  Nano Banana or Qwen edit), so one fal.ai key is all you need. I made my own pictures through another paid tool;
  the fal.ai picture calls follow fal's documentation and weren't run end to end by me.
- **Added 24 Dec 2026:** the hero prompts, the 18 cards and the card page. The prompts are copied from the runs that made the video. The
  card page was tested in Chrome: picture in, words typed, card saved.
- **Content checkers:** some characters get refused. In this video, HappyWan refused Iron Man and Kling 4.0 ran him. In an earlier test, Thor and Doctor Strange were refused by both video
  engines, while Loki, the Scarlet Witch, Doctor Doom, Iron Man and Spider-Man went through. The skills switch engine
  when a checker refuses, and never reword the prompt to sneak past it.
- **Prices** were checked 21–22 Dec 2026 and change often; the cost sheet links every source. HappyWan's 50% discount
  on fal.ai ends 14 Jan 2027.
- **Needs:** Claude Code (a paid Claude plan), Python 3.10+, ffmpeg, a fal.ai account with a little credit. Windows,
  Mac or Linux; a graphics card is optional (only for the smoothest 60 fps).
- Not affiliated with, sponsored or paid by Anthropic, fal.ai, Kling, Alibaba or any company in the cost sheet. No
  affiliate links. Free to use and share.
