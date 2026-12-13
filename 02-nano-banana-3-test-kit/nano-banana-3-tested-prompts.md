# Nano Banana 3 Test Kit: the 9 tested prompts

These are the exact prompts from the video "I tested 9 viral Nano Banana 3 tricks myself", each with the verdict I gave it and what to try if it doesn't work for you.

## How to use this

1. Open the Gemini app at **gemini.google.com** and sign in. The free plan works (you need to be 18+; free use has daily limits).
2. Pick a test below. Upload what it says to upload, then copy the prompt from the grey box and paste it in.
3. For test 1, open **picture-to-sound.html** (it's in this kit) to hear your picture.


**The stamps:** **WORKS** means it does what the hype says. **HYPE** means it's not what it looks like, or it's nothing new. **Score: 5 works, 4 hype.**

| # | Test | Verdict |
|---|---|---|
| 1 | Sound from a picture | WORKS |
| 2 | Does it keep your face? | HYPE |
| 3 | Split a picture into layers | WORKS |
| 4 | Transparent stickers | WORKS |
| 5 | One photo into 3D | WORKS |
| 6 | A picture into a playable game | HYPE |
| 7 | Your own brand style | HYPE |
| 8 | A YouTube thumbnail from a selfie | HYPE |
| 9 | The hidden AI label (SynthID) | WORKS |

---

## 1. Sound from a picture

Nano Banana 3 can't make audio. It can draw a **spectrogram** (a picture of sound), and the player in this kit turns that picture back into sound.

**Upload:** nothing.

```
Draw a spectrogram image. Pure black background. Time runs left to right, pitch runs bottom (low) to top (high). Show one smooth whistle that rises from low to high across the first half, then three short, quick chirps that go up and down. Bright white marks only. No axes, no numbers, no labels, no text, no border. Wide 16:9 image.
```

Then download the image, open `picture-to-sound.html`, drop the image in and press **Play**.

**Verdict from the video:** **WORKS.** Nano Banana 3 drew a convincing spectrogram, and the player in this kit turned it into sound. The sound comes from the player, not from Nano Banana.

**If it fails, try:** If you hear only hiss, open Settings in the player and raise 'Ignore faint pixels' to about 20%. If Gemini adds labels or axes, ask again: 'Same image, but remove every label, number and axis.'

---

## 2. Does it keep your face?

Five edits in a row on one photo of you. Older image tools slowly turn you into someone else. This checks whether you still look like you at the end.

**Upload:** one clear photo of yourself. Run all five prompts **in the same chat**, one after another.

```
Add black rectangular glasses to the person. Change nothing else.
```
```
Change the colour of the person's top to dark green. Change nothing else.
```
```
Put the person on a city rooftop at dusk. Keep the person exactly the same.
```
```
Make the lighting warm golden hour. Keep the person exactly the same.
```
```
Make the person smile naturally. Change nothing else.
```

Then put edit 5 next to your original photo.

**Verdict from the video:** **HYPE.** My face stayed consistent through all five edits. That's good, but it's no longer special: other top image tools keep a face this well too.

**If it fails, try:** If your face drifts, upload the original photo again before the edit that went wrong and add: 'Use this photo as the reference for the face.'

---

## 3. Split a picture into layers

Turns one flat picture into separate pieces (background, person, text) and fills in what was hidden behind each one.

**Upload:** one photo of yourself.

```
Add the title "TESTED" in big bold white letters across the top of this image.
```
```
Split this image into separate layers: the background, the person, and the text. Fill in whatever was hidden behind each one.
```

**Verdict from the video:** **WORKS.** A clean, crisp split: the background, the foreground and the text came apart seamlessly.

**If it fails, try:** If you get one picture back instead of layers, ask for one layer at a time: 'Show only the background, with the person and text removed and the gap filled in.'

---

## 4. Transparent stickers

Stickers and icons with a real see-through background, ready to drop onto a video or a slide.

**Upload:** nothing.

```
Make 4 stickers for a YouTube channel about AI, on a transparent background: a glowing "NEW" badge, a thumbs-up, a laptop with a magenta glow, and a banana wearing headphones. Flat vector style, thick white outline, all the same style.
```

Download them as PNG files.

**Verdict from the video:** **WORKS.** Four transparent stickers in one go, ready to drop straight onto a video.

**If it fails, try:** If you see a grey-and-white checkerboard behind the stickers, it's drawn on, not real transparency. Ask again: 'Export as a PNG with a real transparent background (alpha channel), no checkerboard.'

---

## 5. One photo into 3D

The "photo into a 3D world" demos use a **depth map**: a black-and-white picture where near things are bright and far things are dark. Video tools use it to move a camera through a flat photo.

**Upload:** any photo with something close and something far away: a street, a park, a view from a window, or a plant with the background behind it.

**No photo?** Let Nano Banana 3 make one first, then run the depth-map prompt in the same chat:

```
A photo of a quiet city street at dusk: a bicycle close to the camera on the left, parked cars in the middle, and buildings fading into the distance. Realistic, 16:9, no people.
```

```
Make a depth map of this exact image: greyscale, near objects white, far objects black. Same framing and size. No other changes.
```

**Verdict from the video:** **WORKS.** Its depth map looked comparable to a free, dedicated depth model running on my PC, and it was good enough to move a camera through the photo.

**If it fails, try:** If the depth map changes the scene or the framing, use a free depth model instead, such as Depth Anything V2 (open source), and keep Nano Banana for the picture itself.

---

## 6. A picture into a playable game

Nano Banana 3 makes the art, and Claude builds the game. You can't play a game inside Nano Banana.

**Step 1, in Gemini. Upload:** nothing.

```
A sprite sheet of a small, cute robot character: 4 frames of a walk cycle in one row, side view facing right, same size and same position in each frame, pixel-art style, transparent background.
```

Download it and save it as **sprites.png** in an empty folder.

**Step 2, in Claude Code, inside that folder:**

```
Make a single-file HTML game called game.html from sprites.png (a 4-frame robot walk cycle in one row). Embed the image inside the file as base64, so game.html works on its own. Find each frame by the empty gaps between them, and if the sheet has a solid background instead of real transparency, remove that colour. Arrow keys move the robot along a dark neon platform level, space jumps, and glowing coins add to a score shown top-left. No libraries. Open it in the browser when you're done.
```

Why the prompt asks for the picture to be built into the file: a game opened straight from your computer can't read a separate image file pixel by pixel, so a messy sprite sheet would break it. With the image inside the file, the game can clean up the sheet itself. (Tested on a clean sprite sheet and on a messy one with a solid background and uneven gaps: both played.)

**Verdict from the video:** **HYPE.** Nano Banana made the sprite art, but Claude did the real work: it built the playable game in about a minute to a minute and a half.

**If it fails, try:** If the robot looks cut in half or flickers, tell Claude: 'The frames are cut wrong. Show me the 4 frames side by side on screen so I can check them, then fix the cutting.'

---

## 7. Your own brand style

In the Gemini app you can save your own look (colours, fonts, mood) as a style, give it a name, and mention it in any prompt.

**Set up once.** The style form has four parts (Assets, Guidelines, Colours, Fonts). Your prompt doesn't go in the form: the form describes the look, and you prompt afterwards in a normal chat. This is my `darkroom` style; swap in your own colours.

1. **Make a reference picture first.** In a new chat, paste this and download the result:
```
A mood image for a YouTube channel's look, with no people and no text: a dark room at night lit by one magenta-violet light, a laptop glowing on a desk, a single cyan neon line on the wall, deep shadows, soft haze, cinematic, 16:9.
```
2. **Create the style:** Library → Styles → New style.
   - **Name:** `darkroom`
   - **Assets:** the picture from step 1, plus your logo if you have one. Don't upload a selfie, or your face starts appearing in everything.
   - **Guidelines:** paste the block below.
   - **Colours:** `#0D0B14` (background), `#D946EF` (magenta), `#7C3AED` (violet), `#22D3EE` (cyan accent), `#C6F432` (lime highlight).
   - **Fonts:** headings in Bebas Neue (or Anton, or any bold condensed font), body in Inter (or any clean sans-serif).
```
Dark, moody, night-time look. Backgrounds are near-black with a magenta-violet glow coming from one side, like a single RGB key light in a dark room. Use cyan as the one bright accent colour, for highlights, outlines and small details, and lime green only for tiny highlights. High contrast, soft glow, slight haze. Text is short, bold and condensed, in white or cyan, never more than 4 words. Flat graphics and stickers get a thick white outline. Never bright, pastel or daylight. Never use Google's red, yellow, green and blue together.
```
3. **Use it:** open a new chat, type `@`, pick `darkroom` from the list, then paste the rest of the prompt:

```
@darkroom A YouTube end-screen background with space for two video cards on the right.
```
```
@darkroom A sticker of a banana wearing headphones, transparent background.
```

**Verdict from the video:** **HYPE.** The two images shared the colour palette but didn't fully match each other, and a tech-themed prompt looks like that anyway, so it's hard to tell how much the style did.

**If it fails, try:** If @ doesn't find your style, open the style from the app's style or gallery menu first, then type the prompt without the @ part.

---

## 8. A YouTube thumbnail from a selfie

**Upload:** a selfie (ideally with the lighting you use in your videos).

```
Make a 16:9 YouTube thumbnail using this photo. Keep my face exactly as it is. Put me on the right with a surprised expression, a glowing banana on the left with a sound wave coming out of it, and the words "IT MAKES SOUND?" in huge bold letters. Dark background with magenta and cyan rim light.
```

Swap the words and the object on the left for your own video.

**Verdict from the video:** **HYPE.** It got my face okay, the hair not so much, and the rest was decent. Other good models can get similar or better results.

**If it fails, try:** If the text is misspelled, ask: 'Same thumbnail, but the text must read exactly: IT MAKES SOUND?' If your face changes, ask it to keep your face from the uploaded photo and change only the background and layout.

---

## 9. The hidden AI label (SynthID)

Every image Nano Banana 3 makes or edits carries an invisible watermark called **SynthID**, plus a label in the file's details (C2PA) saying an AI tool made it.

**Upload:** any image you made in the tests above, in a new chat.

```
Was this image made or edited with Google AI?
```

**Verdict from the video:** WORKS. It checks quietly, every time.

Please don't try to remove the label. Say when an image is AI-made: YouTube asks creators to disclose realistic AI-made content.

---

## Credits and sources

- Nano Banana 3 features: Google's launch posts (blog.google, 8 Dec 2026) and Google Cloud's developer guide to Nano Banana 3.
- Picture-to-sound method: Griffin & Lim, "Signal estimation from modified short-time Fourier transform" (1984); the same method used in the open-source librosa library.
- SynthID and C2PA: Google DeepMind (deepmind.google) and the C2PA standard (c2pa.org).

Free to use and share. From the video "I tested 9 viral Nano Banana 3 tricks myself".
