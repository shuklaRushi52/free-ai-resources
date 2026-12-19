# Scroll-Spin Kit: the prompts

From the Rushi Shukla video about the scroll-spin product page. Free to use for your own projects, including commercial ones.

Order: P1 → P2 in **Gemini** (Nano Banana) · P3 in **Kling** · P4 → P5 in **Claude** · then drop the folder onto **Netlify**. P6–P8 are fixes you only need if something looks off.

## Before you start: the two photos
- **Front and back**, two photos, taken with your phone.
- **Eye level**, straight on. Not from above (from above, the turn looks like the product is tipping over).
- **Plain surface, soft even light.** A window on a cloudy day is perfect. No harsh shadows or strong reflections.
- **Same distance** from the phone in both shots, so the product is the same size.
- Nothing else in the shot: no hands, cables or price tags.
- No real product? A mascot or character works. Use **P2-alt** and Gemini draws the back for you.

## P1: the front studio shot
*Gemini: attach your FRONT photo, then paste*

```text
Turn the product in this photo into a clean, high-end studio product shot, like a 3D render from a premium brand's website. Keep its exact shape, proportions, colours, materials, text and logos. Do not redesign it or add anything.
Camera: straight in front, at eye level (camera at the product's mid-height, no tilt). The product is centred and fills about 50% of the image height, with equal space above and below.
Lighting: soft, even studio light from the front with a subtle cool rim light. No harsh reflections.
Background: one flat solid colour, exactly #070b16 (very dark navy). No gradient, no floor, no shadow, no reflection, no props.
Landscape 16:9, high detail.
```

Want a different background colour? Change `#070b16` here, in P2, and in P4 (or in the template's `--bg`), so they all match.

## P2: the back studio shot
*Gemini: same chat, attach your BACK photo, then paste*

```text
This is a photo of the back of the same product. Make a second studio shot that matches the first image exactly: the same size in the frame, the same position, the same eye-level camera height, the same lighting and the same flat #070b16 background. The only difference is that we now see the product from directly behind, as in this photo. Keep its real shape, colours, text and details. Landscape 16:9.
```

## P2-alt: the back, for a mascot or character (no back photo)
*Gemini: same chat, paste*

```text
Keep everything identical: the same character, size in the frame, position, eye-level camera height, lighting and the same flat #070b16 background. Show it from directly behind, as if it had turned 180 degrees on a turntable. Invent the back so it is consistent with the front: same colours, materials and proportions. Landscape 16:9.
```

**Check before you go on:** put the front and back side by side. Same size? Same height in the frame? Same light, same background? If one drifted, regenerate only that one. Every difference becomes a wobble in the spin. Download both.

## P3: animate the turn
*Kling: Video generation → switch the mode to **Keyframes** → pick a model that accepts a **last frame** (Flash models don't). First frame = FRONT, last frame = BACK. 720p, 5 s, sound off.*

```text
The product rotates slowly and evenly clockwise (as seen from above) on an invisible turntable, turning exactly half a turn from the first frame to the last frame, at a constant speed. Camera completely still: no zoom, no pan, no tilt, no shake. The product stays centred and the same size and does not move up, down or sideways. Nothing else moves. Background and lighting unchanged.
```

Download the clip, rename it **spin.mp4** (all lowercase), and put it in a folder called `my-spin-site`.

**Want a full 360°?** Make a second clip with first frame = BACK, last frame = FRONT and the same prompt, changing only "turning exactly half a turn" to "continuing in the same direction for the second half of the turn". Save it as **spin2.mp4** in the same folder. The page uses one clip or both.

Free Kling clips carry a small watermark; the page fades its edges into the background so it's hard to spot. A paid plan removes it.

## P4: build the page
*Claude: new chat, paste*

```text
Build me a single-file product website (one index.html: HTML + CSS + vanilla JavaScript, no frameworks, no build step; Google Fonts is fine).

THE EFFECT: the product turns as you scroll
- A short video "spin.mp4" sits in the same folder: a product turning on a turntable. An optional second clip "spin2.mp4" continues the turn; if it exists, play its frames after spin.mp4's. If it doesn't exist, just use spin.mp4.
- The page never plays the video. The scroll position chooses the frame: at the top of the spin section you see the first frame, at the bottom the last frame, halfway down the middle frame.
- Build it with a tall section (about 500vh) containing a sticky, full-screen stage, so the product stays pinned in the middle while you scroll through the section.
- Do NOT set video.currentTime on every scroll event (it stutters on phones). Instead:
  1. fetch() each clip, turn it into a Blob and an object URL (so seeking is frame-accurate on any host);
  2. load it into a hidden, muted, playsinline video element;
  3. once, at load, seek through it and cache evenly spaced frames as ImageBitmaps: about 96 frames in total on desktop and 72 on phones (screens under 800px wide), shared between the clips. Before caching, scale each frame down to at most 1280px wide on desktop and 900px on phones, so phones don't run out of memory. Await the "seeked" event for each frame, with a timeout so it can never hang. Show a slim progress bar while it works;
  4. draw the right cached frame on a canvas in a requestAnimationFrame loop.
- Smooth the motion: current += (target - current) * 0.1 every frame, so the product glides to a stop when you stop scrolling. If prefers-reduced-motion is set, skip the easing and jump straight to the frame.
- Canvas sizing: sharp on high-DPI screens (cap the device pixel ratio at 2). On landscape screens, scale the frame so its height fills the stage; on portrait screens, scale it so its width is 1.8 times the canvas width (the product is in the centre, the sides are just background). Fill the canvas with the page background colour first, then draw the frame centred.
- Fade the canvas edges into the background with a soft radial mask. For a glow behind the product: put a blurred, accent-coloured radial glow behind the canvas and give the canvas mix-blend-mode: lighten, so the glow shows through the flat background around the product.
- Put a constant INVERT = false at the top of the script that reverses the direction if set to true.
- If spin.mp4 can't be loaded (for example in your preview), show a "Choose your clip" button that accepts one or two video files (sorted by file name) and loads them instead, so I can test the page right here.

THE DESIGN
- Page background exactly #070b16, so it matches the flat background behind my product. Text #eef2ff, muted text #93a0bf, accent #8b7bff. Font: Manrope (400, 600, 800).
- A fixed header: brand name on the left (bold, uppercase), a small outlined "Get yours" button on the right.
- Text panels that fade and slide in over the pinned stage at set points in the scroll, and fade out again (store each panel's start and end as data attributes so I can change them):
  - 0 to 0.16: the product name, very big, centred near the top, with one short line under it (visible straight away at the top of the page);
  - 0.22 to 0.42: a panel on the left: a short heading and one sentence;
  - 0.48 to 0.68: a panel on the right;
  - 0.74 to 0.9: a panel on the left;
  - 0.93 to the end: a centred closing line and a filled "Shop now" button near the bottom.
  - A small "Scroll" hint at the bottom that disappears once you start scrolling.
- Below the spin section: a short footer with the product name, the "Shop now" button again and a copyright line.
- Mobile (under 800px wide): the side panels become centred text near the bottom of the screen, below the product.
- Use placeholders for now: brand "Your Brand", product "Your Product", and short placeholder headings and sentences.

Give me the complete file in one go.
```

Claude's preview can't see your clip. Click **Choose your clip** and pick spin.mp4 (and spin2.mp4 if you made one) to test it right there.

## P5: your details
*Claude: same chat*

```text
Now use my details and change nothing else:
- Brand: [YOUR BRAND]
- Product name: [PRODUCT NAME] and the line under it: [ONE SHORT LINE]
- Panel 1: [HEADING] / [ONE SENTENCE]
- Panel 2: [HEADING] / [ONE SENTENCE]
- Panel 3: [HEADING] / [ONE SENTENCE]
- Closing line: [CLOSING LINE]; both "Shop now" buttons and "Get yours" link to [YOUR SHOP LINK]
- Page title: [PRODUCT NAME] | [YOUR BRAND]
Also put each side panel on the side the product is NOT facing at that point of the turn, so the text never covers it.
```

## P6: slower, floatier spin (optional)
```text
The spin follows my scroll a bit too quickly. Make the easing smoother (about 0.06) and make the spin section taller (about 650vh) so the turn takes longer. Change nothing else.
```

## P7: wrong direction (optional)
```text
The product turns the opposite way to what I want when I scroll down. Reverse the direction (set INVERT to true). Change nothing else.
```

## P8: box around the product (optional)
```text
There's a visible box around my product: the page colour doesn't match the clip's background. Set the page background (and the colour the canvas is filled with) to exactly [HEX COLOUR], the colour of the top-left corner of my clip. Change nothing else.
```
To find the colour: take a screenshot of the clip, open it in Paint (Windows) or Preview (Mac), and use the colour picker on a corner, or ask Claude to read it from a screenshot you paste in.

## Put it live
1. Save Claude's file as **index.html** in `my-spin-site`, next to **spin.mp4** (and spin2.mp4). One folder.
2. Keep the clips small: a 5-second 720p clip is usually a few MB. That's what makes the page fast on mobile data.
3. Go to **netlify.com** and sign up (free). The account is what keeps your site online.
4. Open **Netlify Drop** and drag the `my-spin-site` folder onto it. It's live in a few seconds.
5. New sites start out **private**: switch the visibility to **Public**.
6. Under **Name and address**, rename it to something you'd share.
7. Open it on your phone and scroll with your thumb. To update it, drop the folder in again.

## The three fixes
| Problem | Fix |
|---|---|
| It spins the **wrong way**, or backwards as you scroll down | Swap the first and last frames in Kling, or send P7. |
| The product **wobbles**, grows or changes shape mid-turn | The front and back shots didn't match, or Kling moved the camera. Regenerate the shot that drifted, and keep "camera completely still" in P3. |
| There's a **box** around the product | The page colour doesn't match the clip's background. Send P8. |
