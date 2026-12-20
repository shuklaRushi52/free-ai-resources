# 17 · MiniMax H3 setup sheet: run the free video model on your own PC

One page to get MiniMax H3 making video clips with sound on your own graphics card, through WanGP (a free app built for low-memory GPUs). Checked against the WanGP README, its install and troubleshooting docs, and the H3 model pages on 20 Dec 2026.

---

## 1. Which route fits your PC

| Your graphics card | What to do |
|---|---|
| NVIDIA RTX 20, 30, 40 or 50 series, 6 GB or more | Install WanGP (step 2). This is the route this sheet is for. |
| NVIDIA with 4–5 GB | WanGP still starts, but keep clips short and low-res (step 4) and turn on the chunker. |
| AMD Radeon (RDNA 2, 3, 3.5 or 4) | Use the **wan2gp-amd** script in Pinokio. WanGP marks AMD support as experimental. |
| Mac, or no graphics card | Skip the install and try H3 in the browser: **hailuoai.video/tools/minimax-h3** (new accounts get free credits). |

System memory matters too: with 16 GB of RAM, you'll usually run out of RAM before a 12 GB card runs out of VRAM. Close Chrome tabs and other heavy apps before you generate.

---

## 2. Install WanGP (one click with Pinokio)

1. Install **Pinokio** from **https://pinokio.co** and open it.
2. Search for **wan2gp** (NVIDIA) or **wan2gp-amd** (AMD), the community scripts by Morpheus, and click **Install**. Pinokio sets up Python and everything else for you.
3. NVIDIA: update your driver first. The current WanGP build needs an **R580 or newer** driver for RTX 20–50 cards.
4. Click **Start**. WanGP opens in your browser. The first time you pick H3, it downloads the model files, so stay online and leave plenty of disk space.

No Pinokio? WanGP also has **WanGP Manager**, a Windows app that installs everything for you, or `scripts\install.bat` from https://github.com/deepbeepmeep/Wan2GP.

---

## 3. How much graphics memory you need

| VRAM | What people are running | Source |
|---|---|---|
| 5–6 GB | 5-second clips (124 frames) | community low-VRAM build post, Aug 2026 |
| 8–9 GB | 15-second clips at 832×480 | same post |
| 8 GB | 15 s at 1080p with **Smart Inputs Chunker = Auto** | WanGP v20.00 notes |
| 5.9 GB | 15 s at 1080p with the **Extreme Chunker** (10–30% slower) | WanGP v20.12 notes |

The newer the WanGP version, the less memory H3 needs. Update WanGP from Pinokio before you start.

---

## 4. Settings to start with

1. **Model:** pick a MiniMax H3 entry with an accelerator profile, so it renders in a handful of steps instead of about 50. In WanGP's list: **Pika H3 Flex** (6 steps), **pi-H3 DWD** (2 or 4 steps) or **TaoMate H3 FL2VA 3-Step**.
2. **Text encoder:** choose **Distilled Qwen3-VL-4B**. It needs about 5 GB instead of 27 GB.
3. **Memory profile:** leave **Profile 4** (the default for video). If it crashes, switch to **Profile 5**, the fail-safe.
4. **First test:** 480p, 5 seconds. When that works, go longer, then higher.
5. **Config → Performance → Smart Inputs Chunker:** set it to **Auto**.

---

## 5. Prompts that give you sound

H3 makes the sound in the same pass as the picture, so describe what we should hear as well as what we should see.

- **Scene + sound:** `A street café at golden hour, a woman laughs and sets down her cup. Sound: café chatter, cups clinking, light traffic.`
- **A spoken line:** `A man at a train window turns to camera and says: "We're nearly home." Sound: train rumble, soft announcement.`
- **Music:** `Slow push-in on a rainy neon street, lo-fi piano music, rain on the pavement.`
- **From a photo:** load your photo as the first frame, then describe only what happens next and what it sounds like.

---

## 6. If it runs out of memory

Try these in order (from WanGP's troubleshooting guide):

1. Set **Smart Inputs Chunker** to **Auto** (or **Extreme** on 6 GB cards).
2. Lower the frames or the resolution.
3. Start WanGP with `--profile 4`, then try `--perc-reserved-mem-max 0.2`.
4. Still stuck? Use `--attention sdpa`.

---

## Links

- WanGP: https://github.com/deepbeepmeep/Wan2GP
- MiniMax H3 model page: https://huggingface.co/MiniMaxAI/MiniMax-H3
- Try it online: https://hailuoai.video/tools/minimax-h3
- Pinokio: https://pinokio.co
