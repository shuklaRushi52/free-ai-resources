# 42-second story brief (the one used in the video)

Use this to compare skills fairly: same words, same voiceover, same prompt, and only the skill name changes.

## The script: "Nine days" (about 90 words, about 42 seconds)

Biscuit slipped his collar during the fireworks.

For nine nights, Maya left the porch light on.

On the tenth, she typed one line to an AI agent: "Please find my dog."

It thinks: scared dogs run, then hide. Where would he end up?

It uses a tool: it scans every shelter listing in the city.

It checks: brown dog, white paw... no. Not him.

Think. Use a tool. Check. Repeat.

Shelter forty-one. A brown dog. One white paw. A torn red collar.

That night, Maya turns off the porch light.

He's coming home.

## ElevenLabs version with pauses (paste this)

Paste this into ElevenLabs Text to Speech with the **Eleven Multilingual v2** model (Eleven v3 ignores the pause tags). Each `<break time="0.7s" />` is a silent pause of that length; it isn't read aloud.

```
Biscuit slipped his collar during the fireworks. <break time="0.7s" />
For nine nights, Maya left the porch light on. <break time="0.8s" />
On the tenth, she typed one line to an AI agent: <break time="0.6s" /> "Please find my dog." <break time="0.8s" />
It thinks: <break time="0.3s" /> scared dogs run, then hide. Where would he end up? <break time="0.6s" />
It uses a tool: it scans every shelter listing in the city. <break time="0.6s" />
It checks: brown dog, white paw... <break time="0.4s" /> no. Not him. <break time="0.7s" />
Think. <break time="0.4s" /> Use a tool. <break time="0.4s" /> Check. <break time="0.4s" /> Repeat. <break time="1.0s" />
Shelter forty-one. <break time="0.5s" /> A brown dog. One white paw. A torn red collar. <break time="1.0s" />
That night, Maya turns off the porch light. <break time="0.8s" />
He's coming home.
```

### Timestamps (the video's take, 42 s; don't paste these, ElevenLabs would read the times aloud)

- 0:00.0 Biscuit slipped his collar during the fireworks. <break time="0.7s" />
- 0:03.1 For nine nights, Maya left the porch light on. <break time="0.8s" />
- 0:06.5 On the tenth, she typed one line to an AI agent: <break time="0.6s" /> "Please find my dog." <break time="0.8s" />
- 0:12.5 It thinks: <break time="0.3s" /> scared dogs run, then hide. Where would he end up? <break time="0.6s" />
- 0:17.9 It uses a tool: it scans every shelter listing in the city. <break time="0.6s" />
- 0:22.4 It checks: brown dog, white paw... <break time="0.4s" /> no. Not him. <break time="0.7s" />
- 0:27.5 Think. <break time="0.4s" /> Use a tool. <break time="0.4s" /> Check. <break time="0.4s" /> Repeat. <break time="1.0s" />
- 0:31.6 Shelter forty-one. <break time="0.5s" /> A brown dog. One white paw. A torn red collar. <break time="1.0s" />
- 0:37.8 That night, Maya turns off the porch light. <break time="0.8s" />
- 0:40.9 He's coming home.
- 0:42.2 End.

## Folder setup

```
AnimationTest/
  story/
    story.md      ← the ElevenLabs version above (with the pause tags)
    story.wav     ← the voiceover (an AI voice or your own, about 42 s)
  renders/        ← finished films land here
```

## The prompt (swap only <SKILL>)

```
Use the <SKILL> skill. Make a 42-second 16:9 animated film from the story in story/story.md (the <break> tags in it are only pauses for the voice, not words), timed to the voiceover story/story.wav. Pick the style from your library that best fits an emotional, heartwarming short film. Don't change any words; add captions from the voiceover. Save it as renders/story-<SKILL>.mp4. Don't ask me questions; give me your best first draft.
```

For Shorts, change `16:9` to `9:16`.

## Fair-test rules
- First draft only. No second tries.
- Note the time you send the prompt and the time the file appears.
- Watch every result with the sound on before you judge it.
