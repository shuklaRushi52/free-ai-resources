# 01 · Set up the studio (check the PC first)

Open the **Claude desktop app → Code**, choose a new empty folder (for example `ai-drama-studio`), and paste the prompt below. If your plan shows an **Auto** permission mode, you can use it: Claude does the safe steps on its own and still stops before anything risky. Otherwise keep **Ask permissions**.

Use **Prompt A** on your own PC, or **Prompt B** on a rented GPU (no gaming PC needed).

---

## Prompt A · On my own PC

```text
Set up a free, local AI video studio in this folder that you will run for me. I am not a programmer: explain each step in one plain sentence and do the technical work yourself.

STEP 1 · CHECK MY PC AND STOP IF IT IS TOO WEAK
- Find my graphics card and its video memory (VRAM), my RAM, my free disk space and my operating system. Show them in a short table.
- I need an NVIDIA card. Pick my tier and tell me which models fit it:
  - 6–8 GB VRAM: small models only (Wan 2.2 TI2V-5B with ComfyUI's offloading, Z-Image-Turbo for pictures). Short clips, lower resolution.
  - 12–16 GB VRAM: the full list below, one model loaded at a time.
  - 24 GB or more: the full list, faster.
- If I have no NVIDIA card, less than 6 GB VRAM, less than 16 GB RAM or less than 80 GB free disk, stop and tell me honestly what will not work. Then suggest the rented-GPU route (RunPod) instead.

STEP 2 · ONLY MODELS WHOSE LICENCE ALLOWS MY USE
- Ask me which country I am in and whether my videos are monetised.
- Use this licence-safe default list. Before each download, open the model's own licence and tell me in one sentence what it allows:
  - ComfyUI (the engine, GPL-3.0), from the official Comfy-Org source.
  - Pictures and character sheets: Qwen-Image (Apache 2.0), or Z-Image-Turbo (Apache 2.0) on small cards.
  - Video: Wan 2.2 (Apache 2.0). TI2V-5B for 8–12 GB cards, the 14B models for 16 GB and up.
  - Voices: Chatterbox (MIT), with a ComfyUI node or its own Python package.
  - Lip-sync: LongCat-Video-Avatar 1.5 (MIT).
  - Music: ACE-Step 1.5 (MIT).
  - Captions: Whisper (MIT) or faster-whisper.
  - Sharper video: SeedVR2 (Apache 2.0) with the ComfyUI-SeedVR2_VideoUpscaler node.
  - Editing: FFmpeg.
- Some popular models have licences that exclude countries or forbid commercial use (for example MiniMax H3 and Fish Audio S2 Pro). Do not install those unless I say yes after you have read me their licence terms.
- Download only from the model maker's own Hugging Face or GitHub page, or Comfy-Org's repackaged files. Never use a re-upload. Show me each file's name, source and size, and wait for my yes. Check the checksum when the source gives one. Some pages ask me to accept a licence in the browser; tell me when, and I'll click it myself.
- Only install what we need now. When a later step needs a new model, tell me and install it then.

STEP 3 · ONE TEST SHOT, START TO FINISH
Start ComfyUI and control it through its local API (normally http://127.0.0.1:8188). Then, one tool at a time, showing me the result before the next:
1. Picture: one portrait of a fictional person, 3:4. Tell me how many seconds it took.
2. Video: a 4–5 second clip from that portrait with small natural movement.
3. Voice: one short line ("The keys are yours.") in two moods: calm, and holding back tears.
4. Lip-sync: the portrait plus the calm line, as a talking shot.
5. Captions: run Whisper on the talking shot and show me what it heard next to the line.
6. Sharper: run the clip through SeedVR2 (skip on 6–8 GB cards and tell me why).
7. Edit: join the clips with FFmpeg and burn in the caption.
If a test fails, read the error, fix it and run it again. Never tell me something works before you have checked it.

STEP 4 · WRITE IT DOWN
Create studio/SETUP.md: what is installed and where, every model with file name, size, source and licence, the settings that worked on my card, and how long each test took. Read this file at the start of every new session and update it when something changes.

Then tell me the setup is done and ask what drama I want to make.
```

---

## Prompt B · On a rented GPU (RunPod), for laptops and Macs

Rent a pod with a ComfyUI template on [runpod.io](https://www.runpod.io/pricing) (an RTX 3090 or 4090 is plenty; about $0.50–0.89/h on 17 Dec 2026, check the live price), open its web terminal or connect over SSH, and run Claude Code there. Then paste:

```text
You are running on a rented cloud GPU (RunPod), not on my PC. Every hour costs money, so:
- First show me the GPU, VRAM, disk and the pod's hourly price if you can read it. Tell me how to stop the pod when we're done.
- Put the models and the project on the pod's persistent volume (/workspace), so I don't download them again next time.
- Then follow the same setup as for a local PC: licence-safe models only (Qwen-Image or Z-Image-Turbo, Wan 2.2, Chatterbox, LongCat-Video-Avatar 1.5, ACE-Step 1.5, Whisper, SeedVR2, FFmpeg), each licence read to me before the download, my yes before each file, and one test shot from picture to edit.
- Keep a running note in studio/SETUP.md of the time spent, so I can work out the cost.
- At the end, remind me to stop the pod (stopped pods only pay for storage).
```

> Good to know: these setup prompts need a real GPU, so they were checked for structure and links but **not run end to end by us**. They follow publicly shown creator workflows (sources in the README).
