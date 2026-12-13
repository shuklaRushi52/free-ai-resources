# Gotchas: real errors hit while building this stack, and the fixes

Each one happened on a real Windows 11 PC with an RTX 3050 6 GB while this setup was built.

## 1. faster-whisper: `Could not load library cublas64_12.dll` (Windows + NVIDIA)

- **Cause:** CTranslate2 needs the CUDA 12 cuBLAS and cuDNN 9 DLLs, and a plain venv doesn't have them.
- **Fix, either way:**
  - Install the wheels into the whisper venv:
    ```
    pip install nvidia-cublas-cu12 "nvidia-cudnn-cu12==9.*"
    ```
    Then put their `bin` folders on PATH before running: `…\site-packages\nvidia\cublas\bin` and `…\site-packages\nvidia\cudnn\bin`.
  - Or put an existing CUDA PyTorch's `…\site-packages\torch\lib` folder (from the scene venv) on PATH. It ships the same DLLs.
- Then load with `device="cuda", compute_type="int8_float16"`. That settings combination is fast and fits a 6 GB GPU.
- `cutlist.py` falls back to CPU by itself, so nothing breaks while you fix this.
- **Built in since v1.1:** `cutlist.py` adds the `nvidia-*` pip DLL folders, and `"cuda_dll_dir"` from `stack.json` (for example a PyTorch install's `torch/lib`), to the DLL path by itself. If the GPU run still fails, it says so and finishes on the CPU instead of crashing.

## 2. Playwright: the browser won't launch, or the version doesn't match

- **Cause:** the bundled browser wasn't downloaded, a global `PLAYWRIGHT_BROWSERS_PATH` points somewhere else, or the downloaded headless shell is a different build from the library.
- **Fix:** always launch your installed Google Chrome with an explicit `executablePath`. `capture.mjs` does this, and you can override it with `CHROME_PATH`. You never need `npx playwright install`.

## 3. IOPaint breaks after installing something else (import errors in huggingface_hub or transformers)

- **Cause:** IOPaint 1.2.2 needs `huggingface_hub<0.26` and `transformers==4.44.2`. Any later `pip install` can upgrade them.
- **Fix:** keep a `constraints.txt` with those two lines, and install everything into the scene venv with `-c constraints.txt`.
- IOPaint is archived on GitHub, so it gets no updates. It still works as-is with these pins.

## 4. Video-Depth-Anything downgrades PyTorch

- **Cause:** its `requirements.txt` pins `torch==2.1.1` and `xformers`. Running `pip install -r requirements.txt` in a shared venv replaces your CUDA PyTorch.
- **Fix:** don't install from that file. The model runs on current PyTorch with only `einops easydict imageio matplotlib` added.
- Use the Small model (`vits`). It's Apache-2.0. Base and Large are non-commercial.

## 5. Phone video comes out sideways after a GPU conversion

- **Cause:** phones store portrait video as 3840×2160 with a "rotate 90°" flag.
  - FFmpeg applies the flag only on the normal CPU path.
  - With `-hwaccel_output_format cuda` it skips the rotation, so frames come out sideways, and the flag is still copied to the output.
- **Fix:**
  - Add `-noautorotate … ,transpose=cclock` (as in recipe 0).
  - Then remux once with `ffmpeg -display_rotation:v:0 0 -i tmp.mp4 -c copy out.mp4` to clear the flag.
  - Look at one frame before doing anything else.

## 6. Remotion: `No frame found at position …` with a transparent WebM

- **Cause:** Remotion's parallel frame extractor fails on VP9-with-alpha `.webm` inputs. Stills work, but full renders fail.
- **Fix:** use ProRes 4444 `.mov` for any layer with alpha (a cut-out of you, an overlay).
- Also: never put Remotion's output folder inside its `public/` folder. The bundler copies `public/` recursively and hangs.

## 7. GitHub "full page" screenshots stop at the first screen

- **Cause:** GitHub pages scroll inside their own layout, so a full-page capture is only viewport-tall.
- **Fix:** capture the README element itself: `capture.mjs --mode readme`, which captures `article.markdown-body`, at `--scale 2` for sharp text. Then pan with FFmpeg (recipe 3).

## 8. Ads and sponsor banners inside READMEs

- **Cause:** some READMEs embed sponsor banners or ads. Captured into your video, they look like an endorsement you didn't make.
- **Fix:** look at every capture before you use it. Crop the band out, or cut it from the image and stitch the halves:
  ```
  ffmpeg -i in.png -vf "crop=iw:Y1:0:0" top.png
  ffmpeg -i in.png -vf "crop=iw:ih-Y2:0:Y2" bottom.png
  ffmpeg -i top.png -i bottom.png -filter_complex vstack out.png
  ```

## 9. DeepFilterNet refuses the audio

- **Cause:** the `deep-filter` binary rejects 24-bit integer WAV, and it expects 48 kHz.
- **Fix:** convert first: `ffmpeg -i in.mp4 -ac 1 -ar 48000 -c:a pcm_s16le voice.wav`. Float 32-bit WAV also works. `clean_voice.py` does this for you.
- Use `-D` (compensate delay) or the cleaned voice drifts a few milliseconds behind your lips.

## 10. Quiet phone audio: the cleaned voice sounds thin, or the noise isn't removed

- **Cause:** phone recordings often arrive around -30 LUFS. The denoiser works best on speech at a healthy level.
- **Fix:** level-match before denoising (high-pass at 75 Hz, then normalise to about -20 LUFS). `clean_voice.py` does it. Set final loudness at the end (recipe 11).

## 11. Whisper misspells names and tools ("cloud" for Claude, "re-motion")

- **Fix:** pass the names with `--prompt "Claude, FFmpeg, Remotion, HeyGen"`, and use `--model medium` for difficult audio.
- Fix the rest in the SRT before burning captions. Captions must match what you actually said, not the script.

## 12. Whisper repeats or invents lines after a long pause

- **Fix:** turn off conditioning on the previous text (`condition_on_previous_text=False`; `cutlist.py` does this). Re-transcribe a doubtful span on its own if a retake looks merged.

## 13. NVENC fails: "Driver does not support the required nvenc API version"

- **Cause:** a very new FFmpeg build needs a newer NVIDIA driver than you have.
- **Fix:** update the driver, or use an FFmpeg build from a few months earlier, or encode on the CPU with `-c:v libx264 -crf 18`. It's slower, and identical in quality for this use.

## 14. "bad allocation" or out-of-memory on long GPU jobs

- **Cause:** RVM, depth and LaMa are heavy, and with 16 GB of RAM plus a browser and editors open, Windows can run out of memory.
- **Fix:**
  - Close heavy apps, and run one GPU job at a time.
  - Keep Windows' page file on "system managed".
  - Process long videos in 2–3 minute sections.

## 15. Slow Python frame reading on Windows

- **Cause:** reading raw frames from an FFmpeg pipe with `.read(n)` is about 15× slower on Windows.
- **Fix:** use `readinto()` with an unbuffered pipe (`bufsize=0`), as `fvs_io.py` does.

## 16. Retakes leave your hand in the shot

- **Cause:** if you pause and restart recording by tapping the phone, your hand reaching to the lens ends up at the edges of each take.
- **Fix:** check the frames at every cut, not just the audio. Move the cut past the reach. If you were already talking, cover it with a slightly tighter crop for those seconds.

## 17. HyperFrames render: `FFprobe not found`

- **Cause:** some FFmpeg downloads ship `ffmpeg.exe` alone. HyperFrames also needs `ffprobe` on PATH.
- **Fix:** install a full build (`winget install -e --id Gyan.FFmpeg`, or `brew install ffmpeg`), open a new terminal, and check `ffprobe -version`.

## 18. `npx create-video` stops on "Add agent skills?"

- **Cause:** the Remotion project creator asks an arrow-key question, which Claude Code can't answer.
- **Fix:** run it non-interactively: `npx create-video@latest --yes --blank my-graphics`.

## 19. The clean plate looks invented, or the depth push barely moves

- **Cause:** in a close-up, you cover most of the frame the whole time, so the empty room is mostly filled in by LaMa (the script prints the filled share). A plain, dark wall also gives the depth model almost nothing to separate.
- **Fix:** record 5 s of the empty room before you sit down and use that frame as the plate, or sit a little further back. Keep depth push-ins for shots with real depth (a shelf, a desk edge, a doorway).
