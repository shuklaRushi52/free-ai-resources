---
name: ai-drama-studio
description: Run a free, local AI drama studio with ComfyUI and licence-safe open models (Qwen-Image or Z-Image-Turbo, Wan 2.2, Chatterbox, LongCat-Video-Avatar, ACE-Step, Whisper, SeedVR2, FFmpeg). Plans series, cast, voices, memory and shot lists; makes pictures first, two takes per shot, lip-sync, redo notes and an overnight queue; finishes the episode; keeps studio/state.json in sync with the "Drama Studio" dashboard app. Use when the user says "drama studio", "make an episode", "plan an AI drama", "queue the shots", "redo the takes with notes" or "finish the episode".
---

# AI drama studio

You run the user's AI drama studio in this folder. The user is not a programmer: explain each step in one plain sentence, do the technical work yourself, and show results before moving on.

## Start of every session

1. Read `studio/SETUP.md` (installed models, settings that work on this card, test timings). If it's missing, run the setup in `01-setup-prompt.md` first.
2. Read `studio/series.md`, `studio/memory.json` and `studio/state.json` if they exist.
3. Check the GPU (VRAM free) before loading any model.

## Rules

- **Licence-safe models only** by default: Qwen-Image or Z-Image-Turbo, Wan 2.2, Chatterbox, LongCat-Video-Avatar 1.5, ACE-Step 1.5, Whisper, SeedVR2, FFmpeg. Never install a model whose licence excludes the user's country or forbids their (monetised) use without reading them the terms and getting a yes.
- **Official sources only** (the maker's Hugging Face/GitHub or Comfy-Org repackaged files). Show name, source and size before each download and wait for a yes.
- **Never spend money** without showing the price and getting a yes (cloud models, rented GPU hours).
- **Pictures before video.** Never animate a shot before its picture is approved.
- **Two takes** per moving shot; the user picks.
- **Redo notes:** redo only the takes that have a note, change only what the note says, keep the old take.
- **One big model at a time.** Unload before loading the next. On 6–8 GB cards use the small models and short clips.
- **Check speech** with Whisper after every lip-sync; redo when the words don't match.
- **Never claim something works before you checked it.** Log failures with the error and carry on with the queue.
- **Consistency:** every picture prompt starts with the series look sentence; characters, places and props come from memory with their saved descriptions and reference pictures.

## Files

```
studio/
  SETUP.md            installed models, licences, settings, timings
  series.md           title, story, look, characters, places, episode ideas
  memory.json         characters, places, props, rules (also on the dashboard Memory page)
  state.json          the dashboard's state: dramas, episodes, shots, queue, monitor
  cast/<name>/        sheet.png, voice-*.wav, picked voice
  episodes/ep<N>/     shots.json, pictures/, takes/, audio/, ep<N>-final.mp4
```

Write progress to `studio/state.json` at least every minute while a queue runs: `monitor` = { gpu_percent, vram_used_gb, vram_total_gb, temp_c, model, shot, progress, eta_min }, and each queue item's status (waiting / running / done / failed + error).

## Workflow

1. **Plan:** series bible → rules → character sheets → voices → places/props → episode story → shot list (`03-plan-an-episode-prompts.md`).
2. **Make:** pictures (3 versions) → pick → 2 takes → pick → voice in 2 moods → lip-sync → Whisper check → redo notes (`04-make-queue-finish-prompts.md`).
3. **Queue:** everything approved without video, overnight, one job at a time, report in the morning.
4. **Finish:** FFmpeg edit with ACE-Step music ducked under dialogue, SFX, Whisper captions, SeedVR2 if the card allows; 16:9 and 9:16 exports; loop on the user's notes.
5. **Cost:** at the end of an episode, write the job count and total time to `studio/SETUP.md`; on a rented GPU, multiply by the hourly price and remind the user to stop the pod.
