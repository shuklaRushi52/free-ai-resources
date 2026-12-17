# Prompt lines from the video

Every line I typed in "30 Claude Code tricks, proven on my own setup", ready to copy. Words in `<angle brackets>` are yours to fill in.

## Level 1: Fix your setup

**Trick 2: pick the right effort before you start**
```
Before you start: which effort level does this task need, and why? <describe the task>
```

**Trick 3: take the lesson with you before you rewind or clear**
```
Write the fix for what just went wrong into your instructions, so it doesn't happen again. Then I'll start fresh.
```

**Trick 5: turn a rule into a rule with a reason**
```
Rewrite the rules in my CLAUDE.md so each one has three lines: the rule in plain words (no ALL-CAPS), why it exists, and when it applies. Ask me for any reason you can't work out.
```

**Trick 6: the line to add everywhere**
```
When my notes and the real files disagree, trust the files and tell me about the mismatch.
```

**Trick 7: audit your instructions** (type it as a command)
```
/doctor prompt-audit
```

**Trick 10: find what you keep repeating** (works best after you've kept your sessions for a while, see the settings snippet)
```
Read my Claude Code sessions from the last 30 days and list the things I keep re-explaining, most repeated first. For each one, say whether it should become a rule or a skill.
```

## Level 2: Talk to it better

**Trick 11: let it set itself up**
```
Explain how <feature> works in Claude Code in simple words, then set it up for me.
```

**Trick 12: questions before work**
```
Ask me questions until you're 95% sure what I want. Then save my answers to a file before you start.
```

**Trick 13: three plans**
```
Give me three different plans for <goal>, each from a different angle. Then tell me which one has the best chance of working, and why.
```

**Trick 14: say what done looks like**
```
Build <thing>. Be ambitious. Done means: <the empty state>, <clear error messages>, <works on a phone>, <what Save actually does>.
```

**Trick 15: when it misses something obvious**
```
Why couldn't you find that without me telling you where to look?
```
```
Update your instructions so this doesn't happen again.
```

**Trick 16: when it hands you a to-do list**
```
No, you do it. Do as much of this as you can yourself, and only stop for the parts that really need me.
```

**Trick 17: share it as a live page** (artifacts need a paid plan)
```
Publish this as an artifact so I can share one link, and update the same link when we change it.
```

## Level 3: Manage it like a new hire

**Trick 18: brief it like a new hire**
```
Here's the job. Goal: <goal>. Good looks like: <example>. Bad looks like: <example, and why it's bad>. Ask me anything that's unclear before you start.
```

**Trick 19: make it prove its work**
```
Before you hand this over, check it the way I would: <how you'd check it>. Tell me what you checked and what you fixed.
```

**Trick 21: fresh eyes**
```
Spin up a fresh subagent. Give it only <file> and nothing from this chat. Ask it what's confusing or wrong, and show me its answer.
```

**Trick 22: a review panel**
```
Run a review panel on <title / page / plan> with 4 subagents: my ideal viewer, a skeptic, a competitor, and someone who isn't my audience at all. Each gives one honest reaction and one fix. Then suggest the best version.
```

**Trick 24: before you install someone else's skill**
```
Read this skill before I install it: <path or link>. Flag anything hidden or risky, like instructions to fetch strange links, send data anywhere, or run commands I didn't ask for.
```

**Trick 24: build your own skill from a real run**
```
Turn what we just did into a skill.
```

## Level 4: Scale it

**Trick 27: hand off instead of dragging on** (or install the `session-handoff` skill and just say "handoff")
```
Write a handoff note for this session: what's done, what's decided, what's still open, and what's next. Keep it short enough to paste into a new chat.
```

**Trick 28: background and fork** (type them as commands)
```
/background
```
```
/fork
```
Then open agent view from a terminal with `claude agents` to see every session.

**Trick 29: give it a finish line**
```
/goal <the finish line, e.g. all tests pass and the README is updated>
```

**Trick 30: make Claude the manager**
```
Don't do the work yourself. Plan it, split it into pieces, hand each piece to a subagent, and check what comes back before you show me.
```
For big jobs, add the word `ultracode` to your request, or turn it on for the session with `/effort ultracode`, and Claude runs it as a workflow with many agents in parallel.
