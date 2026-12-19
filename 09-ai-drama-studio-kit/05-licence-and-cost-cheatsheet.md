# 05 · Licence and cost cheat sheet

Checked 17 Dec 2026. Licences and prices change, so open the link before you rely on it. Not legal advice.

## Licence-safe default stack (free, commercial use allowed)

| Job | Model / tool | Licence | Link |
|---|---|---|---|
| Engine | ComfyUI | GPL-3.0 (free to use) | [github.com/Comfy-Org/ComfyUI](https://github.com/Comfy-Org/ComfyUI) |
| Pictures, character sheets | Qwen-Image | Apache 2.0 | [huggingface.co/Qwen/Qwen-Image](https://huggingface.co/Qwen/Qwen-Image) |
| Pictures on small cards | Z-Image-Turbo | Apache 2.0 | [huggingface.co/Tongyi-MAI/Z-Image-Turbo](https://huggingface.co/Tongyi-MAI/Z-Image-Turbo) |
| Video | Wan 2.2 (TI2V-5B fits 8 GB with offloading) | Apache 2.0 | [huggingface.co/Wan-AI/Wan2.2-TI2V-5B](https://huggingface.co/Wan-AI/Wan2.2-TI2V-5B) · [ComfyUI guide](https://docs.comfy.org/tutorials/video/wan/wan2_2) |
| Voices | Chatterbox | MIT | [github.com/resemble-ai/chatterbox](https://github.com/resemble-ai/chatterbox) |
| Lip-sync | LongCat-Video-Avatar 1.5 | MIT | [huggingface.co/meituan-longcat/LongCat-Video-Avatar-1.5](https://huggingface.co/meituan-longcat/LongCat-Video-Avatar-1.5) |
| Music | ACE-Step 1.5 | MIT | [github.com/ACE-Music/ACE-Step-1.5](https://github.com/ACE-Music/ACE-Step-1.5) |
| Captions | Whisper | MIT | [github.com/openai/whisper](https://github.com/openai/whisper) |
| Sharper video | SeedVR2 | Apache 2.0 | [github.com/numz/ComfyUI-SeedVR2_VideoUpscaler](https://github.com/numz/ComfyUI-SeedVR2_VideoUpscaler) |
| Edit | FFmpeg | LGPL/GPL (free) | [ffmpeg.org](https://ffmpeg.org) |

Chatterbox adds an inaudible watermark to its audio (Resemble AI's PerTh). That's normal and doesn't stop commercial use. Resemble AI now lists Chatterbox as archived research (no longer actively developed), but the code and weights stay MIT and free to use.

## Read the licence first

| Model | Why |
|---|---|
| MiniMax H3 (video, pictures) | Its community licence lists **excluded territories (EU, UK, South Korea, USA)** and covers the outputs too; commercial use of outputs needs a licence. [Licence](https://huggingface.co/MiniMaxAI/MiniMax-H3/blob/main/LICENSE) |
| Fish Audio S2 Pro (voices) | Research and **non-commercial** use only; commercial use needs a separate agreement. [Model card](https://huggingface.co/fishaudio/s2-pro) |
| Stable Audio Open (music) | Stability AI Community Licence: free under USD 1M yearly revenue. |

A monetised YouTube channel counts as commercial use.

## What it costs

| Where it runs | What you pay | Note |
|---|---|---|
| Your own PC | $0 in AI fees | Electricity and your time. Needs an NVIDIA card; 8 GB for the small models, 16 GB+ for comfort. |
| Rented GPU (RunPod) | RTX 3090 from about $0.50/h, RTX 4090 from about $0.89/h (RunPod pricing page, 17 Dec 2026; Community Cloud is sometimes lower) | [Live prices](https://www.runpod.io/pricing). You pay while the pod runs, plus a little for storage. Stop the pod when you're done. |
| Cloud video models | Per second of video | Worth it for the one shot that has to be perfect. Always ask for the price first. |

**Rough example (estimate):** a 75-second episode takes around 2–3 hours from first picture to export on a 16 GB card. The same hours on a rented RTX 3090 or 4090 ($0.50–0.89/h) is roughly **$1.25–2.25** plus storage. Your times will differ.

## Claude

The studio is run by Claude Code in the Claude desktop app (a paid Claude plan with Claude Code). Installed dashboard apps use your Claude plan's usage. The AI models themselves cost nothing to download.
