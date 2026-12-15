# 05 · Cursor Twin Kit

From the video **"Your 3D twin that follows the cursor"** (Rushi Shukla, [@rushi-shukla-ai](https://www.youtube.com/@rushi-shukla-ai)).

Turn one photo of yourself into a 3D character that turns its head to follow your visitor's mouse, on a live website, with free tools: Gemini (Nano Banana) → Kling → Claude → Netlify.

## Download

**[cursor-twin-kit.zip](cursor-twin-kit.zip)**: click it, then click **Download raw file** (the down-arrow at the top right).
Or read **[prompts.md](prompts.md)** right here on GitHub and copy the prompts.

## Start in 3 steps

1. Open `prompts.md`, check the photo checklist, and run P1 → P3 in Gemini with your photo.
2. Run P4 in Kling (start frame = looking left, end frame = looking right, 5 s, sound off). Save the clip as `twin.mp4`.
3. Either run P5–P6 in Claude, **or** skip that step: put `twin.mp4` next to `template/index.html`, change the `EDIT ME` parts, then sign up free at netlify.com, click **Drop folder to deploy**, set the site to **Public** and rename it under **Name and address**.

## Good to know

- The template and the Claude prompt P5 were both tested in Chrome on 15 Dec 2026: the head follows the mouse in the right direction on desktop and phone layouts, with no errors. P5 was run by a fresh Claude that saw only the prompt.
- Works on Windows and Mac; nothing to install. Sign up for Netlify (free) so your dropped site stays live.
- Free Kling clips carry a small watermark; a paid plan removes it.
- Not affiliated with Google, Kling, Anthropic or Netlify. Free to use and share, including commercially.
