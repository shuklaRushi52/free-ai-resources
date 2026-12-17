---
name: session-handoff
description: Write a short handoff note for the current session (goal, what's done, what's decided, what's still open, the next step, key files) and save it, so a fresh session can pick up the work without the old chat. Use when the user says "handoff", "hand off", "handoff note", "wrap up this session", "I'm starting a new chat", or when a long, messy session should restart fresh.
---

# Session handoff

A long chat gets slow and messy, and every old attempt in it is something Claude keeps reading. A fresh session that starts from a clear note often works better than compacting. This skill writes that note.

## Steps

1. **Look back over this session**: the requests, the decisions, the files created or changed, and anything that failed. Check the files themselves when you're not sure; the note must match what's really on disk.
2. **Write the note** in this format, at most about 250 words:

   ```markdown
   # Handoff: <topic>, <date>

   **Goal:** <one line: what we're trying to achieve>

   **Done**
   - <finished item, with the file path where it lives>

   **Decided (and why)**
   - <decision>: <reason, so the next session doesn't reopen it>

   **Still open**
   - <unfinished item, or anything not yet checked>

   **Next step:** <the very first thing the next session should do>

   **Key files:** <paths>

   **Watch out for:** <gotchas, errors we hit, things that didn't work>
   ```

3. **Rules for the note**
   - Facts from this session only. Mark anything you didn't verify as "(not checked)".
   - Paths, not descriptions: the next session can read the files.
   - Never include passwords, API keys, tokens or private personal details.
   - Leave out empty sections instead of writing "none".
4. **Save it** as `handoffs/<YYYY-MM-DD>-<short-topic>.md` in the project folder (create the `handoffs` folder if needed), unless the user says not to save it.
5. **Show it** in a code block, ready to copy, and finish with one line:
   "Start a new session and paste this as your first message."
