# Cost sheet: what a real-looking AI cameo costs, with no subscription

All prices in US dollars, before tax, as listed by each company in **December 2026**. Prices change often: check the
live page before you rely on a number (links at the bottom).

## 1. What you pay for in this kit

Only two things cost money, both on fal.ai, pay per use, nothing expires, no monthly fee:

| Step | Engine | Price |
|---|---|---|
| A video clip (start + end picture) | Kling 4.5 image-to-video on fal.ai | **$0.246 a second at 1080p** on fal's model page (checked 22 Dec 2026), so **about $1.48 for 6 s**. A 480p draft is $0.066 a second (40 cents for 6 s). The video's figures used an earlier price check of $0.197 a second (**about $1.18 for 6 s**) |
| A picture (new room, a star added, an end frame) | Nano Banana edit or Qwen Image Edit on fal.ai | **about $0.04** each (Nano Banana $0.0398; Qwen $0.03 per megapixel). GPT Image 2 edit is priced by tokens: medium quality costs less than high |
| A character swap in an existing clip | HappyWan video edit on fal.ai | **about $2 per 10 s at 1080p** with fal's 50% discount (until 14 Jan 2027), **$4** after. Kling 4.0 Edit (the fallback) is about $2.82 per 10 s |

Everything else is free and runs on your own computer: the face paste, the light match, the movement check, the
last-good-frame rescue, the 60 fps smoothing, the joins and the sound mix. Claude Code runs it all on your Claude plan.

**One clip:** a 6 s full-HD clip is about $1.18–1.48 plus a few cents for the picture(s).
**A finished cameo** (a walk-in, a high-five and a laugh: two or three clips plus a few pictures and one retake):
**about $4**.

## 2. Ten clips a month: pay per clip vs a plan

Ten 6-second, 1080p Kling 4.5 clips with a start and an end picture, one month, no retakes:

| Where | What you'd pay | Per clip |
|---|---|---|
| **fal.ai, pay per clip (this kit)** | **about $12** at $0.197/s ($11.82 + pictures); about $15 at fal's 22 Dec list price ($14.76 + pictures) | $1.18–1.48 |
| Higgsfield Starter | $19 (if Starter renders Kling 4.5 at 1080p; its page lists it only for "selected models") | $1.90 |
| Magnific Premium (formerly Freepik AI) | $20 | $2.00 |
| Kling's own app, Pro (Standard's 660 credits don't cover 10 clips) | $32.56 | $3.26 |
| Runway Pro (Standard's 625 credits cover only 4 such clips) | $35 | $3.50 |
| Higgsfield Plus | $59 ($47 the first month) | $5.90 |
| **Average of the five plans** | **about $33** | |

**What you keep:** about **$20 a month** against the average plan ($33 − $12; about $18 at fal's 22 Dec price), or
about **$47** against Higgsfield Plus ($59 − $12).

**The fair note.** Per second, Kling 4.5 is cheaper inside a big plan *if you use every credit*:
- Higgsfield Plus gives 1,200 credits for $59, and a 6 s 1080p Kling 4.5 clip is 15 credits, so at **about 80 clips
  a month with every credit used** it's about **$0.74 a clip**. In total spend it beats pay-per-clip from roughly
  40–50 clips a month.
- Plan credits reset every cycle (Higgsfield top-ups expire after 90 days and need an active subscription), so a
  quiet month still costs the full plan.
- Google Flow is cheaper still, but its models block real public figures, so it can't make a celebrity cameo.

Most people making a few cameos a month are well under 40 clips. Above that, a plan is worth a look.

## 3. Character swaps (about 10 s at 1080p)

| Where | Price |
|---|---|
| **HappyWan on fal.ai (this kit)** | **about $2** (until 14 Jan 2027), then about $4 |
| Kling 4.0 Edit on fal.ai (fallback) | about $2.82 |
| Higgsfield GenJutsu (Object Swap, 1080p) | about 120–213 credits, **about $6–10** on the $59 Plus plan (published rates conflict) |
| Runway Aleph 2.0 | 280 credits: about $6.72 on Standard, $4.36 on Pro |
| Magnific, Kling 4.0 with a video input | about $3.30 on Premium |

## 4. My own receipts from the video

Every number comes from my own accounts, failed takes included:

| What | Cost |
|---|---|
| fal.ai: every clip so far plus one character-swap test | **about $6** (the first Scarlet Witch and Black Widow film was $4.13 of it, the swap test about $2) |
| A rented computer for the free open-source tools I tested first (about a dollar an hour) | **about $2.40** (cameo tests $0.45, free-tool tests $1.95) |
| **The whole experiment** | **under $9** |
| A finished cameo now | **about $4** |

The free open-source tools I tested on the rented computer (Wan 2.2, Henge) failed on contact shots: every high-five
went straight through the other hand. That's why the kit pays for one thing, Kling 4.5 on fal.ai.

## 5. Your own budget

| You make | Pay per clip (about $1.18–1.48 a clip + pictures) | Cheapest plan that covers it |
|---|---|---|
| 1 finished cameo (3 clips) | about $4–5 | Higgsfield Starter $19 |
| 10 clips | about $12–15 | Higgsfield Starter $19 |
| 30 clips | about $36–45 | Higgsfield Plus $59 |
| 80 clips | about $95–120 | Higgsfield Plus $59 (every credit used) |

Set your budget in `plan.json` (`"budget_usd"`); the cameo skill shows the price before anything is made and waits
for your yes above it.

## Sources (checked 21–22 Dec 2026)

- fal.ai model pages: fal.ai/models/kling/v4.5-preview/image-to-video, fal.ai/models/alibaba/happy-wan/edit-video,
  fal.ai/models/fal-ai/nano-banana/edit, fal.ai/models/fal-ai/qwen-image-edit-2511, fal.ai/models/openai/gpt-image-2/edit
- Higgsfield: higgsfield.ai/pricing (plans), higgsfield.ai/blog/kling-4-5-on-higgsfield (2.5 credits/s at 1080p),
  higgsfield.ai/blog/higgsfield-pricing-explained (credit expiry), higgsfield.ai/blog/higgsfield-genjutsu
- Runway: runway.com/pricing (Kling 4.5 at 24.6 credits/s, Aleph 2.0 at 28 credits/s)
- Magnific: magnific.com/pricing (Kling 4.5 at 1,320 credits per 4 s)
- Kling: plan prices as reported by magichour.ai/blog/kling-ai-pricing (12 Dec 2026); Kling's per-second credit rate
  for 4.5 isn't published (a tester's 15 credits/s at 1080p was used)
- Google Flow: support.google.com/flow (credits per model; celebrity block)

Not affiliated with, sponsored or paid by any company on this sheet. No affiliate links.
