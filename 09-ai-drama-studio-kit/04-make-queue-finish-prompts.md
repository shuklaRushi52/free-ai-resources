# 04 · Make it (pictures, takes, voices, lip-sync, redo notes, overnight queue, finish)

Run these in your **Claude Code** studio folder after the shot list is approved.

## M1 · Pictures first

```text
For every approved shot in studio/episodes/ep<N>/shots.json without a picture: make 3 picture versions with the series look and the characters' sheets as references. Save them to studio/episodes/ep<N>/pictures/<shot>-v1.png … and update the dashboard. Pictures are quick to fix, so show me all of them and I'll pick one per shot before we animate anything.
```

## M2 · Two takes of one shot

```text
Animate shot <S07> twice from its picked picture, following its "moves" line. Save take-1 and take-2, update the dashboard, and tell me how long each took. I'll pick the better take.
```

## M3 · Voice in two moods, then lip-sync

```text
Read <NAME>'s line for shot <S07> with their saved voice in two moods: <mood 1> and <mood 2>. Save both and add them to the shot. When I pick one, make the talking shot with LongCat-Video-Avatar from the shot's picture and that voice line, and check it with Whisper: the words it hears must match the line. If they don't match, fix it and run it again.
```

## M4 · Redo notes (don't start again)

```text
Read every take in studio/episodes/ep<N>/shots.json that has a note. Redo only those takes, following the note (for example "slower hand, look at the key"), keep everything else the same, and save the new take next to the old one so I can compare.
```

## M5 · The overnight queue

```text
Queue every approved shot that has no video yet: 2 takes each, then lip-sync for shots with a line. Run them one after another (never two big models at once), write progress to studio/state.json every minute so my dashboard Monitor shows it, and log anything that fails with its error instead of stopping the whole queue. In the morning, give me a short report: done, failed (and why), and total time.
```

## M6 · Cloud only when it matters

```text
For shot <S01> (the opening shot that hooks viewers), compare where it could run: my PC, my rented GPU, or a cloud video model. Show the estimated price and time for each, with where the price comes from. Do not run or pay for anything until I say which one.
```

## M7 · Finish the episode

```text
Put episode <N> together with FFmpeg: the picked takes in shot order, quiet music from ACE-Step 1.5 under the dialogue (ducked when someone speaks), the sound effects the story needs, burned-in captions from Whisper in the episode's language (plus English if I ask), and SeedVR2 on the final shots if my card can do it. Export studio/episodes/ep<N>/ep<N>-final.mp4 (and a 9:16 version for Shorts). Then show it in the dashboard and wait for my notes, like "music lower under <NAME>", and export again after each round.
```

## Good to know

- On your own PC, a second take costs electricity, not credits, so try as often as you need. On a rented GPU you pay for the hours the pod runs; stop it when the queue is done.
- Lip-sync is the slowest step on small cards; keep talking shots short.
- These prompts need a GPU and were checked for structure, **not run end to end by us**. They follow publicly shown creator workflows (sources in the README).
