# 08 · Scroll-Spin Kit

From the video about the **scroll-spin product page** (Rushi Shukla, [@rushi-shukla-ai](https://www.youtube.com/@rushi-shukla-ai)).

Make a product page where your product turns around as visitors scroll, like a big brand's launch page, from two phone photos and free tools: Gemini (Nano Banana) → Kling → Claude → Netlify.

## Download

**[scroll-spin-kit.zip](scroll-spin-kit.zip)**: click it, then click **Download raw file** (the down-arrow at the top right).
Or read **[prompts.md](prompts.md)** right here on GitHub and copy the prompts.

## Start in 3 steps

1. Take a front and a back photo of your product (checklist in `prompts.md`), then run P1 → P2 in Gemini.
2. Run P3 in Kling (Keyframes: first frame = front, last frame = back, 5 s, sound off). Save the clip as `spin.mp4`.
3. Either run P4–P5 in Claude, **or** skip that step: put `spin.mp4` next to `template/index.html`, change the `EDIT ME` parts, then sign up free at netlify.com, drag the folder onto **Netlify Drop**, set the site to **Public** and rename it under **Name and address**.

## Good to know

- The template and the Claude prompt P4 were both tested in Chrome on 16 Dec 2026: scrolling turns the product from the first frame to the last on desktop, phone and reduced-motion settings, with one or two clips, and no errors. P4 was run by a fresh Claude that saw only the prompt.
- Phones keep fewer, smaller frames in memory, so the page stays smooth. Optional second clip (`spin2.mp4`) for a full 360°.
- Works on Windows and Mac; nothing to install. Sign up for Netlify (free) so your dropped site stays live.
- Free Kling clips carry a small watermark; a paid plan removes it.
- Not affiliated with Google, Kling, Anthropic, Netlify or Apple. Free to use and share, including commercially.
