# Recipes: one command per job

Shorthand used below:
- `<skill>` = this skill's folder.
- `<whisper>`, `<scene>`, `<face>` = the python inside that venv:
  - Windows: `FVS_HOME\venvs\<name>\Scripts\python.exe`
  - Mac: `FVS_HOME/venvs/<name>/bin/python`
- Commands are shown for PowerShell or bash. Only the paths differ.

Always work on copies, in a folder such as `edit/`. Test heavy effects on 3–6 seconds first.

## 0. Convert a phone clip so it plays upright (1080×1920, 30 fps)

```bash
ffmpeg -i IN.mov -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,fps=30" -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart OUT.mp4
```
- On the CPU, FFmpeg applies the phone's rotation flag by itself.
- Faster on NVIDIA, for a 4K portrait phone file stored as 3840×2160 with a 90° flag (see gotchas.md #5):
  ```bash
  ffmpeg -noautorotate -hwaccel cuda -hwaccel_output_format cuda -i IN.mp4 -vf "scale_cuda=1920:1080,hwdownload,format=nv12,fps=30,transpose=cclock" -c:v h264_nvenc -preset p6 -cq 19 -c:a copy tmp.mp4
  ffmpeg -display_rotation:v:0 0 -i tmp.mp4 -c copy -movflags +faststart OUT.mp4
  ```
- Landscape footage: use `1920:1080`, and on the CUDA path drop `transpose`.
- Always look at one frame before going on:
  ```bash
  ffmpeg -ss 5 -i OUT.mp4 -frames:v 1 check.jpg
  ```

## 1. Transcript and cut list (faster-whisper)

```bash
<whisper> <skill>/scripts/cutlist.py edit/today.mp4 --model small --prompt "Claude, FFmpeg, Remotion"
```
- It writes `today.words.json`, `today.srt` and `today.cutlist.json`.
- Each proposal is one of three types: pause (silence over 1 s), retake (a sentence started again; the later take is kept) or filler.
- Use `--model medium` for better names, and `--min-pause 0.7` for a tighter cut.
- Show the list. Apply it only after the user says yes, optionally with the cleaned voice from recipe 2:
  ```bash
  python <skill>/scripts/apply_cuts.py edit/today.mp4 edit/today.cutlist.json edit/today.cut.mp4 --voice edit/clean/today.after.wav
  ```
- Edit `keep_segments` in the JSON by hand to keep or drop anything.
- Retakes are found when you repeat a sentence's first three words. Read the list for anything it missed, such as half-finished words.
- Also cut moments where your hand reaches to the phone to start, pause or stop recording.

## 2. Clean the voice (DeepFilterNet)

```bash
python <skill>/scripts/clean_voice.py edit/today.mp4 edit/clean --preset natural --mux
```
- It writes `today.before.wav` and `today.after.wav` to compare by ear, and `today.clean.mp4`, which has the original picture and the clean voice.
- Use `--preset strong` for a loud fan or air conditioning. Use `max` only for very noisy rooms, because it can sound processed.
- The same thing by hand:
  ```bash
  ffmpeg -i IN.mp4 -map 0:a:0 -ac 1 -ar 48000 -c:a pcm_s16le voice.wav
  deep-filter -D -a 32 -o cleaned voice.wav
  ```
  - `-D` keeps lip sync.
  - `-a` is the most noise it may remove, in dB.

## 3. Real B-roll from a web page (Playwright and Chrome), plus a smooth scroll

Run these from `FVS_HOME/node`, where playwright is installed:
```bash
node <skill>/scripts/capture.mjs https://github.com/SYSTRAN/faster-whisper shot.png --dark
node <skill>/scripts/capture.mjs https://github.com/SYSTRAN/faster-whisper readme.png --mode readme --dark
```
Then turn the tall README into a 6 s scroll with an eased start and stop, here for a 1920×1080 frame:
```bash
ffmpeg -loop 1 -i readme.png -vf "scale=1920:-2,crop=1920:1080:0:'(ih-1080)*(0.5-0.5*cos(PI*t/6))',fps=30,format=yuv420p" -t 6 -c:v libx264 -crf 18 pan.mp4
```
- For a vertical Short, use `scale=1080:-2,crop=1080:1920:…`.
- A long README scrolls too fast in 6 s. Crop the part you want first (`crop=iw:4000:0:0,` at the start of the filter), or raise `-t` and the `6` in the formula together.
- Credit the site on screen, for example "Source: github.com".
- Before using a capture, check it for ads and sponsor banners (gotchas.md #8).

## 4. Motion graphic as a web page (HyperFrames)

```bash
npx hyperframes init title-card --skip-skills
cd title-card
# edit index.html: the HTML/CSS/GSAP scene (text, colours, timing)
npx hyperframes check
npx hyperframes preview
npx hyperframes render --quality draft --output draft.mp4
npx hyperframes render --output title.mp4
npx hyperframes render --format webm --output title.webm
```
- `check` fixes errors before you render.
- `preview` opens the scene in the browser.
- Render a draft first. The last command writes a transparent overlay.
- Keep one look across the video: the same fonts, colours and speeds.

## 5. Frame-perfect React graphics and still previews (Remotion)

```bash
npx create-video@latest --yes --blank my-graphics   # --yes: no interactive questions
cd my-graphics
npm i
# build the composition in src/
npx remotion still src/index.ts MyComp preview.png --frame=45
npx remotion render src/index.ts MyComp out.mp4
```
- Use the `still` command to check layout and text quickly before a full render.
- For a layer with transparency (alpha), use ProRes 4444 `.mov` (gotchas.md #6):
  ```bash
  npx remotion render src/index.ts MyComp out.mov --codec=prores --prores-profile=4444 --pixel-format=yuva444p10le --image-format=png
  ```
- Licence: free for individuals and companies of up to 3 people (LICENSES.md).

## 6. Cut yourself out: blur, a new room, or text behind you (RobustVideoMatting)

```bash
<scene> <skill>/scripts/matte.py edit/today.mp4 edit/test_blur.mp4 --bg blur --start 10 --duration 4
<scene> <skill>/scripts/matte.py edit/today.mp4 edit/blur.mp4 --bg blur --blur 25
<scene> <skill>/scripts/matte.py edit/today.mp4 edit/room.mp4 --bg night_room.jpg
<scene> <skill>/scripts/matte.py edit/today.mp4 edit/word.mp4 --bg blur --text "FREE" --start 30 --duration 5
```
The first command is the 4 s test; look at the hair and shoulders at 100 %. The others blur your room, replace it with any photo or render, and put big text behind you.

For a natural look:
- Use a background as dark or as bright as your real room, lit from the same side.
- A real photo works better than an AI image.
- Sit a little in front of the wall, in clothes that don't match it.
- `--variant mobilenetv3` is faster on small GPUs and CPU, but the edges are a little softer.

## 7. Clean plate and removing objects from your room (IOPaint / LaMa)

```bash
<scene> <skill>/scripts/matte.py edit/today.mp4 unused.mp4 --bg keep --alpha-out edit/alpha.mkv
<scene> <skill>/scripts/plate.py edit/today.mp4 edit/alpha.mkv edit/plate.png --remove 1500,300,260,420
```
- The phone must not move.
- `--remove x,y,w,h` boxes, in video pixels, are filled too, for example a messy shelf.
- `plate.png` is the empty room. Use it as the background in recipe 6 (`--bg plate.png`) to show a tidier room, or as the still for recipe 8.
- IOPaint alone, for any photo:
  ```bash
  iopaint run --model=lama --device=cuda --image=photo.png --mask=mask.png --output=out/
  ```
  In the mask, white means "fill".

## 8. Slider or push-in shot from a still (Video-Depth-Anything)

```bash
<scene> <skill>/scripts/depth_push.py edit/plate.png edit/push.mp4 --move push --seconds 4 --amount 0.06
<scene> <skill>/scripts/depth_push.py edit/today.mp4 edit/slide.mp4 --at 12.5 --move slide --size 1080x1920
```
- Near things move more than far ones, like a real camera move.
- Keep `--amount` between 0.03 and 0.08: more than that tears the edges.
- It also writes the depth map as `push.depth.png` (white = near).

## 9. Light only you: fill light, less shine, gentle skin (MediaPipe)

```bash
<face> <skill>/scripts/touchup.py edit/today.mp4 edit/look_test.mp4 --preset natural --start 20 --duration 5 --compare edit/compare.mp4
<face> <skill>/scripts/touchup.py edit/today.mp4 edit/today.look.mp4 --preset natural
```
- The first command writes `compare.mp4` with before | after side by side, so check that first. The second does the full clip.
- Use `--preset lowlight` for a dark room with coloured lights that you want to keep.
- Your eyes, brows, lips, beard and hair are never touched, and nothing is reshaped.
- It runs on the CPU at about 3–5 frames per second at 1080p.

## 10. Thumbnail cut-out (rembg)

```bash
<scene> <skill>/scripts/cutout.py edit/today.mp4 edit/me.png --at 42.0
```
This gives a transparent PNG at full resolution. To put it on a 1280×720 background:
```bash
ffmpeg -i bg.png -i edit/me.png -filter_complex "[0]scale=1280:720[b];[1]scale=-1:700[m];[b][m]overlay=W-w-40:H-h" -frames:v 1 thumb.png
```

## 11. FFmpeg glue

- Join clips that share a format:
  ```bash
  printf "file 'a.mp4'\nfile 'b.mp4'\n" > list.txt
  ffmpeg -f concat -safe 0 -i list.txt -c copy joined.mp4
  ```
  If the formats differ, re-encode instead of using `-c copy`.
- Loudness to -14 LUFS, two passes:
  ```bash
  ffmpeg -i IN.mp4 -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=summary -f null -
  ffmpeg -i IN.mp4 -af loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=<I>:measured_TP=<TP>:measured_LRA=<LRA>:measured_thresh=<thresh>:linear=true -c:v copy -c:a aac -b:a 192k OUT.mp4
  ```
  Put the numbers the first pass prints into the second.
- Music under the voice, ducking automatically:
  ```bash
  ffmpeg -i voice.mp4 -i music.mp3 -filter_complex "[1:a]volume=0.25[m];[m][0:a]sidechaincompress=threshold=0.05:ratio=8:attack=20:release=400[d];[0:a][d]amix=inputs=2:duration=first[a]" -map 0:v -map "[a]" -c:v copy -c:a aac out.mp4
  ```
- Burn in captions:
  ```bash
  ffmpeg -i IN.mp4 -vf "subtitles=today.srt:force_style='Fontsize=14,Outline=1,Alignment=2'" -c:a copy OUT.mp4
  ```
- Check the finished file before handing it over:
  ```bash
  ffmpeg -v error -i OUT.mp4 -f null -
  ffmpeg -i OUT.mp4 -af ebur128 -f null -
  ```
  The first decodes everything and should print nothing. The second shows the loudness: look for `I:` near -14.
