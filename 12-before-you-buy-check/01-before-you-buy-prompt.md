# The Before-You-Buy prompt

Paste this into **Claude Code** after you've set up Agent Reach (see [02-setup-agent-reach.md](02-setup-agent-reach.md)). Fill in the three lines in [brackets] first.

```
I'm thinking about buying: [exact product and model, e.g. Sony WH-1000XM6]
What I'll use it for: [e.g. long flights, gym, I wear glasses, small ears]
My budget: [e.g. under $400, or "flexible"]

Use Agent Reach to find out what real owners say about this exact model. Use only what you read in this session. Don't add facts, specs or prices from your own memory, and don't use the store page or the brand's own site as a source.

1. Reddit: search for threads about this exact model from owners: problems, returns, "after X months", comparisons. Read the comments, not just the titles. Aim for at least 5 threads. Skip anything about older versions unless you label it.
2. YouTube: find 2 reviews of this exact model that the brand didn't make or sponsor, long-term ones if they exist ("6 months later", "1 year later"). Pull the transcripts. Note if a review was sponsored.
3. X: only if that channel is switched on. Search for recent complaints about this model.

If any of these fails or finds nothing, say which one at the top and carry on with the rest. If you end up with fewer than 5 Reddit threads, pull 2 more YouTube reviews.

Then give me:

A. VERDICT: one line, BUY / BUY IF... / WAIT FOR A SALE / SKIP. Then one sentence with the reason that decides it, and its link(s).

B. TOP COMPLAINTS, most common first, as a table:
   complaint | mentioned by N of M sources | matters for my use? (YES / SOMEWHAT / NO + a few words why) | a short quote in the owner's own words | link to the exact comment, or the YouTube link with the timestamp where the quote starts
   Put complaints that only one source raised in a second, smaller table.

C. WHAT OWNERS LIKE: 3 bullets, each with "N of M sources" and a link.

D. CHECK BEFORE YOU PAY: things to confirm before buying (fit or size, a known defect, a missing feature, the return window), each in one line.

E. ALTERNATIVES OWNERS KEEP MENTIONING: up to 3, with the reason owners give and a link.

F. SOURCES: every thread and video you used, with links and dates.

Rules:
- Start the report with today's date and the date range of your sources.
- Every claim needs a link to the comment, post or timestamp it came from. If you can't link it, leave it out.
- Quote owners' real words. Don't soften complaints into nicer wording.
- If sources disagree, show both sides in the same row, each with its link.
- If the sources are thin, old, or mostly about a previous model, say so at the top.
- If none of your sources covers part of my use, say so instead of guessing.
- Prices: only ones a source states. Give the source and its date, say it may not be today's price, and compare it with my budget.
```

## Quick follow-ups (paste after the report)

- `Which of these complaints would bother me most, given what I'll use it for? Be blunt.`
- `Do the same check for [alternative from E] and put both side by side.`
- `Find owners who returned it. What made them return it?`

## No Agent Reach?

The prompt still works in Claude with web search turned on, but Claude can't read most Reddit threads or pull YouTube transcripts that way, so the report will lean on articles. That's the gap Agent Reach fills.
