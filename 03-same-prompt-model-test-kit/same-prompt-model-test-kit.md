# The Same-Prompt Model Test Kit

Test two AI models (for example GPT-6.3 Astra and Claude) fairly, on jobs you care about, and know what every run really cost.

This kit contains the four prompts from the video, written so you can swap in your own topic, game, scene or brand. It also includes `model-receipt-calculator.xlsx`, which turns each run's tokens into dollars and keeps the score.

---

## How to use it (5 minutes to set up)

1. Make two folders, one for each model, for example `model-a\job1 … job4` and `model-b\job1 … job4`.
2. Put **identical** input files in both (see "What to put in the folder" for each job).
3. Open each model's coding agent in its job folder: Codex for GPT models, Claude Code for Claude.
4. Paste the prompt. Start a timer when you press Enter, and stop it when the result is finished.
5. When it's done, open the usage panel (Codex: `/status`, Claude Code: `/cost`). Copy the minutes and tokens into the **Runs** tab of the calculator.
6. Judge the result (see "How to judge it"), pick the winner in the calculator, and write one honest reason.

### The four fairness rules
1. **Same prompt, word for word.** Don't "help" one side with a follow-up unless you give the other side the same follow-up.
2. **Same files** in the same folder layout.
3. **Fresh session, default settings.** No custom instructions, skills, memory or special long-thinking modes, unless both sides get the equivalent.
4. **Clock and receipt** for every run, even the bad ones.

Every prompt ends with the same fairness line. Keep it.

---

## Job 1: fact-check the internet on any topic

**What to put in the folder:** a `sources` folder with 5–10 articles about one topic, such as a product launch, a news story or a "best X" roundup. Save each one as text: select the article, copy it, paste it into a `.md` file, and put the link at the top. Mix in different kinds of sources: official pages, news, blogs, and something written before the event if you have it.

```text
The sources/ folder holds articles and pages about [TOPIC], saved as text. Fact-check the coverage.

Write brief.md (under 600 words) with:
1. The key facts about [TOPIC]: [THE 4–6 FACTS YOU CARE ABOUT, e.g. release date, who can use it, price, limits, what's new]. For each fact, name the files that support it.
2. Every place where the sources disagree or could mislead a reader. Quote the lines with their file names, and say which version you'd trust and why.
3. Anything a careless reader would get wrong from these sources.

Don't edit the source files.

Work only from this prompt and the files in this folder. Do not use any installed skills, plugins, custom instructions or saved memories.
```

**How to judge it:** open the files and check that every quote is real. Then check the traps: did it notice an article about an older version, one written before the launch, or a number that only the seller claims? The winner is the brief you'd trust enough to act on.

---

## Job 2: a game from one prompt

**What to put in the folder:** nothing. Keep the description below, or change it to any small game, but use the same text on both sides.

```text
Make a small arcade game as one self-contained index.html in this folder (no libraries, no external files).
A neon scooter weaves through night-time city traffic, delivering parcels to glowing drop points before a 60-second timer runs out. Arrow keys to steer, score on screen, a game-over screen with "play again".
Make it look and feel as good as you can.

Work only from this prompt and the files in this folder. Do not use any installed skills, plugins, custom instructions or saved memories.
```

**How to judge it:** open `index.html` in Chrome and **play** for a minute, with the **sound on**. Check:
- Does it run the first time?
- **First-time player test:** hand it to someone who hasn't seen it. Do they understand how to play without help?
- Do the controls feel good? Does it fit your screen (landscape or a tall, phone-style layout)?
- Sound: collisions, background music, small effects. Sound changes how a game feels more than you'd expect.
- Does the timer end the game, and does "play again" work?
- Is it fun? Do you want one more round?

---

## Job 3: a 3D scene in the browser

**What to put in the folder:** nothing. You don't need to install anything; it opens in Chrome. Swap in any scene you like.

```text
Build a 3D scene as one index.html in this folder. You may load three.js from a CDN; nothing else external.
A glass cube on a dark, glossy floor, lit by one magenta and one cyan light, slowly rotating while a ring of small spheres orbits it. Drag to orbit the camera.
Make it look as real and beautiful as you can, and keep it running smoothly in Chrome.

Work only from this prompt and the files in this folder. Do not use any installed skills, plugins, custom instructions or saved memories.
```

**How to judge it:** open it in Chrome, watch for 5 seconds, then drag around. Check:
- Is everything there: glass, a glossy floor, two coloured lights and the orbiting spheres?
- Does the glass look like glass? Watch the spheres pass behind the cube: do they bend and reflect at the edges?
- Does the animation run smoothly?
- **Look and feel are different things.** Does the camera react quickly when you drag? Richer effects, like mirror floors and glow, look better but can make the drag feel heavier.

---

## Job 4: a landing page redesign with depth

**What to put in the folder:** `page.md`, the text of a real public page you'd like redesigned: your own product's page, or a brand you like. Select everything on the page, copy it, and paste it in. Add the link and today's date at the top.

```text
page.md is the text of [BRAND]'s real [PAGE NAME] page (saved [DATE]).
Design a concept redesign of that page as one index.html in this folder: a landing page for [PRODUCT] that has depth while scrolling (layers moving at different speeds).
Use only the facts in that file and keep every price, plan and offer exactly right. Don't use [BRAND]'s logo or any images from [BRAND]; build the visuals with CSS, SVG or canvas. No frameworks.
Make it look like a top design studio built it.

Work only from this prompt and the files in this folder. Do not use any installed skills, plugins, custom instructions or saved memories.
```

**How to judge it:** open it full-screen and scroll slowly. Would you put it live? Check:
- Did it do the depth you asked for (layers moving at different speeds)?
- Does it feel more premium than the real page, or more basic?
- **The AI look:** floating pills, generic little buttons, the same gradients and colour palettes every AI page uses. If you can spot them, so can your customers. A plainer page without them can beat a flashier one.
- Every price and plan against `page.md`. A beautiful page with a wrong price loses. If you redesign someone else's brand, it's a concept for practice: don't publish it as theirs.

---

## Reading the receipt

- **Cost** in the calculator is what the run would cost at API prices. The rates are on the **Rates** tab, dated, with source links; update them if prices change.
- If you're on a monthly plan, you don't pay this per run. Read it as **how fast a run uses up your limits**: a run that "costs" 3× more will hit your plan's cap about 3× sooner.
- **Compare tokens, not just price per token.** In the video, the model that was half the price per token still cost about 3× more per run, because it used far more tokens. More tokens often means more polish, so weigh the receipt against the result.
- Claude Code reports cache reads and cache writes separately. Put cache reads in "cached input" and cache writes in "input" (this undercounts slightly: cache writes cost a little more than normal input).
- Some tools don't show token counts. Leave those cells empty rather than guessing; the minutes still count.

---

*From the video "GPT-6.3 Astra vs Opus 5.5: I gave both the same 4 jobs (with receipts)". Free to use and share.*
