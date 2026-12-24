# Reference pictures and the edit prompt

## Reference pictures

- Use 1–3 pictures per character, **2 for a masked or armoured character** (one front face or mask, one full costume)
  and 1–2 for a bare-faced one. More pictures of the same thing don't help. Keep the total under about 10.
- **Source, in order:** the user's own pictures; frames from the official trailer (the studio's channel); official
  posters and stills. A trailer frame is the best source, because it's the exact current costume and real film light.
  Real film frames keep the skin real; AI-drawn pictures make it plastic.
- **Frames from a trailer:** download it with yt-dlp into `<folder>/ref/` (`-f "bv*[height<=1080]+ba/b"`; if it
  gets a 403 partway, rerun). Find frames where the character is sharp, centred, front-on and not moving fast. Crop
  with ffmpeg so the character fills most of the picture: `-ss <t> -i trailer.mp4 -frames:v 1 -vf crop=W:ih:X:0`.
  Check the trailer's real width first (the Doomsday final trailer is 2560×1072, not 1920 wide).
- Run `recast.py refs <pictures...> --outdir <folder>/ref/use` to get clean JPEGs. They keep their order, and that
  order is the Image numbering in the prompt.
- What worked: Doctor Doom = one front frame of the mask and one full-costume frame from the "Avengers: Doomsday"
  final trailer; Thor = one frame from the same trailer, cropped so he fills most of the picture.

## Prompt template

Write it in this order. Plain sentences, no lists, no weights.

```
Edit Video 1. Keep unchanged: the camera moves, the framing, every cut and its timing, <the action: the dance
choreography and footwork | the gestures and lip movements | the walking path>, <the set: the palace building, the
lawn>, the <light: sunlight> and the original <music | sound>.
Change: <who, by position and clothes> becomes <character> as shown in Image <n> and Image <m>: <3–6 visible costume
facts>. <next person> becomes <character> as shown in Image <k>: <facts>.
<Both | All the> characters perform exactly the same <dance steps | movements> as the original <dancers | people>.
<The crowd of …> becomes <group>. <Objects/set changes: The pink banners become dark green banners.>
Photoreal, cinematic, lighting matched to the source.
```

Copy-paste versions for every case are in the kit's guest-list-prompts.md, sections 10 and 11.

### Rules that matter

- **Name the people by position and clothes** ("the dancer on the left (grey waistcoat, grey trousers, braces)"),
  never by the actor's name. The model sees clothes, not names.
- **Spell out the costume** in visible facts (mask, cloak, colours, medallions, cape, hair, beard). The pictures carry
  most of the look, and the words make it hold through cuts and fast moves.
- **Say what stays.** The "Keep unchanged" sentence is what keeps the cuts, steps and camera exact.
- **One sentence per change.** Crowd, set, props and colours each get their own.
- **Keep the user:** "<the man in the black T-shirt> stays exactly as he is: same face, hair, clothes, position in
  the frame and movements." Then run facekeep.py anyway.
- **Positions can drift in close-ups.** In the test, the close-up put the bulky Doom and Thor costumes in
  different places from the slim dancers, while wide shots stayed exact. When place matters (keeping the user,
  lining up with text), add "every person stays in exactly the same place in the frame".
- **Change the user:** describe them the same way as anyone else ("the man talking to the camera in the black
  T-shirt becomes Doctor Doom …").
- **For Kling,** write it the same way: `recast.py` swaps "Video 1"/"Image 2" for "@Video1"/"@Image2".
- **If a checker blocks it, don't touch the words.** Switch engine (see engines.md). If every engine blocks the same
  character, tell the user and offer different characters.

## Variants

- **Leads only, crowd as filmed:** leave out the crowd sentence and add "The crowd and everyone else stay exactly as
  filmed."
- **The user's room becomes a scene:** "The room becomes Doctor Doom's throne hall: dark green stone walls, tall
  arched windows, torches. The man talking stays exactly as he is …"
- **Objects:** "The red car becomes a black armoured car with angular plates; it drives exactly the same path."
- **A whole crowd into a uniform group** works well (Doom's hooded followers in dark green robes with metal masks).
  Individual far-away people are where it slips, so judge the preview on the far background.

## Judging the preview

Look at `pairs.jpg` and `compare.mp4`:

1. Every target swapped, from the first frame to the last, including after each cut.
2. Steps in sync with the original (the same foot on the same frame).
3. Face, mask and costume steady, with no melting on fast spins or kicks.
4. Hands and props intact.
5. Crowd and set changed as asked, and things that should stay are untouched.
6. The far background (the usual weak spot).
7. Logos and text.

Report the flaws honestly, with the frame times, then ask for the go-ahead.
