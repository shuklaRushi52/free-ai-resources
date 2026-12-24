# Voices, sound and music

## Who sounds like whom

| Kind | Voice | How |
|---|---|---|
| you | your own voice | Best: record the line yourself and lay it over the scene (or use a real clip of you as a scene). Kling also voices a line itself, with matching lips, when you put it in the prompt |
| a friend (consented) | their own voice | Only lines from their own real clip; ask them first |
| fictional, masked or armoured | Kling's voice, described | "speaks slowly in a deep, metallic, commanding voice" |
| fictional, played by a real actor | Kling's voice, described | never a clone of the actor's voice |
| a real star | Kling's voice, described (accent, age, energy), or no lines at all (laughs, cheers) | never a clone of their voice |

**Why real stars aren't cloned.** A cloned voice says words the person never said, in a voice people trust as
theirs. Courts in several countries have ruled against it, platforms take such videos down on privacy complaints,
and the voice-cloning tools themselves require the speaker's consent. The stars' faces come from their real photos;
their voices stay a description. Guests who laugh, cheer and high-five need no lines at all, and often play better.

**Kling and spoken lines.** Put who speaks and how in the prompt ("the man on the left turns to the camera and says,
cheerfully: …"). Keep the line under 12 words, said in the first half of the clip. One line per scene.

## Natural sound

- Kling 4.5 makes sound for each scene. Write the ambience into the prompt (quiet room tone; cutlery and a distant
  city at a dinner; wind on a rooftop) along with the contact sounds (the clap of the high-five, glasses clinking).
- An extra ambience bed is only needed when a scene comes out dry. Use any free room-tone recording, save it to
  `sound/`, and set `movie.json` → `ambience.file` (it loops, gain about -26 dB).
- Laughs and reactions stay as Kling made them.

## Music: options the user can hear

1. Pick 3–4 free tracks that fit the mood (for example from Mixkit's free music library, mixkit.co/free-stock-music,
   or the YouTube Audio Library). Skip anything with a famous song in it: it gets claimed.
2. Save them to `music-options/<n>-<slug>.mp3`.
3. Render the movie once per track, plus `movie_no-music.mp4`. Scene preparation is cached, so each extra render
   takes seconds. Put the renders in `music-options/`, so each choice can be heard against the real scenes.
4. Report the list with the feel of each track, mark your pick, and say that `movie.mp4` uses it.

`assemble.py` measures each track and sets it 11 dB under the scenes' median loudness (`rel_db`). It is ducked further
under speech, so tracks with very different loudness all sit right.
