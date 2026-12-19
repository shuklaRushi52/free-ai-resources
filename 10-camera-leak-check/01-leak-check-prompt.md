# 01 · Leak Check prompt

Run this before you post a photo, a screenshot or a clip. Claude looks through it the way a stranger or a video-reading AI would, and tells you what it gives away and how to fix each thing.

## How to use it

1. Open a new chat in Claude (claude.ai or the app). Any chat AI that reads pictures works too.
2. Attach what you want to post:
   - **a photo or screenshot:** attach it as it is
   - **a video:** take 3–6 screenshots of the risky moments (typing, unlocking your phone, writing, any paper or screen in view) and attach those
3. Copy the prompt below, paste it, and change the two lines at the top in [brackets].
4. Fix what it flags, then run it again on the fixed version.

## The prompt

```text
I'm about to post the attached picture(s) publicly.
[Where: e.g. Instagram story / YouTube Short / a work chat]
[Video with sound? yes or no. If yes, what can be heard: e.g. me typing, people talking, a TV]

Act as my privacy checker. Go over every picture slowly, corner by corner, including blurry, small, upside-down or half-hidden parts. List everything a stranger, or an AI that can read photos and video, could learn from it.

Check all of these:
1. Screens: phones, laptops, monitors, TVs, watches. Readable text, notifications, names, open apps or tabs.
2. Typing and unlocking: a hand on a phone, keypad or keyboard. Finger or thumb positions can give away a PIN or password even when the screen is hidden.
3. Paper: documents, bills, letters, cards, IDs, tickets, parcels, sticky notes, whiteboards, handwriting. Also a pen moving where the page itself can't be seen.
4. Reflections: glasses, eyes, windows, mirrors, glossy screens, a switched-off TV, shiny metal.
5. Location: house or flat numbers, street and shop signs, car plates, landmarks, the view from a window, school or work logos, badges, uniforms.
6. Other people: faces, children, names on clothes or bags.
7. Sound (only if I said the video has sound): typing or keypad sounds, names, numbers or addresses said out loud, a call or TV in the background.

Rules:
- Report only what is really there or what I told you. If you're not sure, say "possible". Don't guess at the actual password, number or address; just flag that it could be worked out.
- Give every item a risk level:
  HIGH = someone could misuse it right away (a password or PIN, a card, ID or account number, a home address)
  MEDIUM = it helps someone find, follow or profile me (a street sign, a school logo, my routine)
  LOW = minor, but worth knowing
- Give an exact fix for each item: crop, blur or cover it, re-shoot, mute the sound, or don't post.

Answer in this format:
Verdict: SAFE TO POST, FIX FIRST or DON'T POST, plus one line on why.
A table: # | Where in the picture | What it gives away | Risk | Fix
Fastest fix: the one edit that removes most of the risk.
If you find nothing, say so and list what you checked.
```

## Good to know

- It flags risks; it doesn't decode anything. It won't tell you the PIN in your video, only that the PIN could be worked out.
- It can miss things, especially in small or blurry pictures. Use it as a second pair of eyes, not a guarantee.
- Pair it with the [protection checklist](02-protect-checklist.md).

---
Free from Rushi Shukla ([@rushi-shukla-ai](https://www.youtube.com/@rushi-shukla-ai)), from the videos about what GPT-6.3 Astra can read from video.
