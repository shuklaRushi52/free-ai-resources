# Cursor Twin Kit: the prompts

From the Rushi Shukla video *"Your 3D twin that follows the cursor"*. Free to use for your own projects.

Order: P1 → P2 → P3 in **Gemini** (Nano Banana) · P4 in **Kling** · P5 → P6 (→ P7/P8 if needed) in **Claude** · then drop the folder onto **Netlify**.

## Before you start: the photo checklist
- You face the camera, and your whole head is in the frame.
- The light is even, with no harsh shadow across your face.
- Nothing covers your face (hands, hair, a mic).
- A plain wall behind you helps.
- Not your face? The same steps work for any character: a mascot, a pet, a product with eyes.

## P1: make your 3D twin
*Gemini: attach your photo, then paste*

```text
Turn the person in this photo into a high-end 3D animated character, like a still from a modern animated feature film. Keep their face shape, hairstyle, skin tone, facial hair and glasses (if any) clearly recognisable. Framing: head and shoulders, centred, facing the camera straight on, relaxed closed-mouth smile, eyes looking into the lens. Lighting: soft front light plus a violet rim light from behind. Background: one flat solid colour, exactly #0b0614 (almost black with a hint of purple), no gradient, no shadows, no objects. Landscape 16:9, high detail.
```

Want a different background colour? Change `#0b0614` here **and** in P5, so they match.

## P2: looking left
*Gemini: same chat*

```text
Keep everything identical: same character, clothes, lighting, framing, size and the same flat #0b0614 background. Change only one thing: turn the head and eyes about 40 degrees toward the LEFT side of the image, as if looking at something just past the left edge of the frame. Shoulders stay where they are. Landscape 16:9.
```

## P3: looking right
*Gemini: same chat*

```text
Keep everything identical to the first front-facing image: same character, clothes, lighting, framing, size and the same flat #0b0614 background. Change only one thing: turn the head and eyes about 40 degrees toward the RIGHT side of the image, as if looking at something just past the right edge of the frame. Shoulders stay where they are. Landscape 16:9.
```

Check that the left, front and right images match: same clothes, light, size and background. Regenerate any that drifted. Download the left and right images.

## P4: animate the turn
*Kling: Video generation → switch "Omni reference" to **Keyframes** → model **Kling 4.0** (not Flash: Flash can't take a last frame). First frame = looking left, last frame = looking right. 720p, 5 s, sound off. On the free plan this costs 50 credits, so you get one try.*

```text
Smooth, slow head turn from the first frame to the last frame. Camera completely still: no zoom, no pan, no camera shake. No body or shoulder movement, no blinking, no change to the background or lighting.
```

Download the clip, rename it **twin.mp4** (all lowercase), and put it in a folder called `my-twin-site`.

## P5: build the website
*Claude: new chat, paste*

```text
Build me a single-file personal website (one index.html, HTML + CSS + vanilla JavaScript, no frameworks, no build step; Google Fonts is fine).

THE EFFECT
- A short video "twin.mp4" sits in the same folder. Its first frame shows a 3D character looking left, its last frame shows it looking right.
- The character must turn its head to follow the visitor's mouse: mouse at the far left of the window = first frame, far right = last frame, centre = middle frame.
- Do NOT play the video or scrub video.currentTime on every mouse move (it stutters on many hosts). Instead:
  1. fetch("twin.mp4"), turn the response into a Blob and an object URL (so seeking is frame-accurate on any host);
  2. load it into a hidden, muted, playsinline video element;
  3. seek through it once at load and cache about 72 evenly spaced frames as ImageBitmaps (await the "seeked" event for each, with a timeout so it can never hang), showing a slim progress bar while it works;
  4. draw the right cached frame on a canvas in a requestAnimationFrame loop.
- Smooth the motion: current += (target - current) * 0.12 each frame.
- The canvas fills its area like object-fit: cover (centre-crop the frame) and is sharp on high-DPI screens (cap the device pixel ratio at 2).
- Touch: pointer events, so dragging a finger works the same as a mouse.
- Idle: if there is no pointer movement for 4 seconds, the character slowly looks around on its own (a gentle sine wave around the centre). Skip the idle motion if prefers-reduced-motion is set.
- When the pointer leaves the window, ease back to the centre.
- Put a constant INVERT = false at the top of the script that flips the direction if set to true.
- If twin.mp4 can't be loaded (for example in your preview), show a "Choose your twin video (.mp4)" button that loads a local file instead, so I can test the page right here.

THE DESIGN
- Page background exactly #0b0614, so it matches the flat background behind my character. Text #f4effa, muted text #a99bbd, accent #b44dff.
- Full-height hero, two columns: left = text, right = the character canvas (slightly wider than the text column).
- Fade the canvas edges into the background with a soft radial mask, and put a blurred accent-coloured glow behind the character.
- Left column: small uppercase eyebrow "Hi, I'm", a big bold name (font: Sora 700), one short line underneath, then pill-shaped link buttons with a thin border that fill with the accent colour on hover.
- Mobile (under 800px wide): one column, character on top (about 58% of the screen height), text centred below.
- Use placeholders for now: name "Your Name", line "One line about what you do", buttons "YouTube", "Free resources", "Say hello".

Give me the complete file in one go.
```

Claude's preview can't see your video. Click **Choose your twin video** and pick twin.mp4 to test it right there.

## P6: your details
*Claude: same chat*

```text
Now use my details and change nothing else:
- Name: [YOUR NAME]
- Line: [ONE LINE ABOUT WHAT YOU DO]
- Buttons: "[BUTTON 1]" → [LINK 1], "[BUTTON 2]" → [LINK 2], "Say hello" → [YOUR CONTACT LINK OR EMAIL]
- Page title: [YOUR NAME]
```

## P7: smoother feel (optional)
*Claude: same chat*

```text
The head follows the mouse a little too quickly. Make the easing smoother (around 0.07) and make the glow behind the character slightly stronger. Change nothing else.
```

## P8: wrong direction (optional)
*Claude: same chat*

```text
The head turns the opposite way to my mouse. Flip the direction (set INVERT to true). Change nothing else.
```

## Put it live
1. Download Claude's file and save it as **index.html** in `my-twin-site`, next to **twin.mp4**. Two files, one folder.
2. Go to **netlify.com** and sign up (free). Having an account is what keeps your site online.
3. Click **Drop folder to deploy** and give it your `my-twin-site` folder. Your site is live in a few seconds.
4. New Netlify sites start out **private**: switch the visibility to **Public**.
5. Under **Name and address**, rename the site to something you'd share.
6. Open it on your phone and drag your finger across it. To update it later, drop the folder in again.

## The three fixes
| Problem | Fix |
|---|---|
| The head turns **away** from the mouse | Swap the start and end frames in Kling, or send P8. |
| The head **wobbles** or the picture swims | The left and right images didn't match, or Kling moved the camera. Regenerate the image that drifted, and keep "camera completely still" in P4. |
| There's a **box** around your character | The image background doesn't match the page. Ask Claude: "Set the page background to exactly the colour of my video's background." |

Free Kling clips carry a small watermark. The template fades the edges, so it barely shows; a paid plan removes it.
