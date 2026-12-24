# Step by step: play this or that with six heroes, all of them you

## 1. Set up (about 15 minutes, once)
Claude Code, Python, ffmpeg and a fal.ai key. [SETUP.md](SETUP.md) has every command for Windows and Mac.

## 2. Film yourself
- One chair, a dark wall, one lamp from the side. Lock the phone on a stand and don't touch it again.
- Leave empty space beside both shoulders. Your pointing hands need it, and so do the cards.
- One take per question: sit still for 3 seconds, make the move, **hold it for 2 seconds**, come back to rest.
- Big, slow moves. Small, fast ones get blurry.
- No talking in these takes. The hero only points.
- Play each hero differently: Loki changes his mind, Ant-Man answers too early, Doom ignores your cards.

## 3. Pick the hero
Two sharp pictures per character: the face or mask from the front, and the costume from the waist up. Then open
[hero-prompts.md](hero-prompts.md) and take that hero's prompt.

## 4. Run a short test
Start with your hardest 5 to 10 seconds, the ones with the biggest hand move. Check three things: the hand lands where yours did, all the
fingers are there, and the face or mask stays the same from start to end. Only then run the rest. [cost-sheet.md](cost-sheet.md) has the prices.

In Claude Code: **"Recast this clip: my take loki-q1.mp4. I become Loki. Use the Loki prompt from hero-prompts.md."**

## 5. Add the cards
All 18 questions are in [question-cards/](question-cards/): two pictures per question, `-this` for the left and `-that` for the right
(816 × 1016, see-through corners). *This* goes on the left of the
screen, *that* on the right.

- Show the first card, then the second about a second later.
- Leave 2 to 3 seconds so people can guess. Then let the hero point.
- When the hero points, make the picked card bigger and the other one darker.

**Your own questions:** open `question-cards/make-your-own.html` in your browser, drop in a picture, type the words and save.

## 6. Cut it together
Your question, their answer, your reaction. Three questions per hero is enough.

- Film yourself asking the questions in your normal seat, then cut between you and the hero like two people in an interview.
- Keep the wait before every answer. That is where people guess.
- Save the strangest guest for last, and don't invite them.
