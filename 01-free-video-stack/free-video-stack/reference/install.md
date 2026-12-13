# Install: FFmpeg + 10 repos

Windows steps were run on Windows 11 with an NVIDIA RTX GPU. **Mac steps: from the official docs, not tested on Mac.**
Everything goes into one folder, `FVS_HOME` (default `~/free-video-stack`), so nothing touches system Python or
global npm. After each step, run its **check**; `scripts/check_stack.py` runs all of them.

Set the folder once per terminal:

```powershell
# Windows (PowerShell)
$FVS = "$HOME\free-video-stack"; New-Item -ItemType Directory -Force $FVS\venvs,$FVS\repos,$FVS\models,$FVS\tools,$FVS\node | Out-Null
```
```bash
# Mac (from the official docs, not tested on Mac)
FVS="$HOME/free-video-stack"; mkdir -p "$FVS"/{venvs,repos,models,tools,node}
```

Downloads in total: about 2 GB on CPU/Mac, about 6 GB with NVIDIA PyTorch. Time: 10–20 minutes.

## 0. Prerequisites

| | Windows | Mac (from the official docs, not tested on Mac) |
|---|---|---|
| Python 3.11 | `winget install -e --id Python.Python.3.11` | `brew install python@3.11` |
| Node.js 20+ | `winget install -e --id OpenJS.NodeJS.LTS` | `brew install node` |
| Git | `winget install -e --id Git.Git` | `xcode-select --install` |
| Google Chrome | installed normally | installed normally |

Check: `py -3.11 --version` (Mac: `python3.11 --version`), `node --version`, `git --version`.
Open a new terminal after winget installs so PATH updates.

## 1. FFmpeg (glue for everything)

- Windows: `winget install -e --id Gyan.FFmpeg`, then open a new terminal.
- Mac: `brew install ffmpeg`.
- **Check:** `ffmpeg -version` prints `ffmpeg version …`, and `ffprobe -version` works too. HyperFrames needs ffprobe on PATH; the winget and brew builds include it.

## 2. faster-whisper (transcripts, cut lists) — venv `whisper`

```powershell
py -3.11 -m venv $FVS\venvs\whisper
& $FVS\venvs\whisper\Scripts\python.exe -m pip install -U pip faster-whisper
# NVIDIA only (optional, makes it ~10x faster): CUDA 12 cuBLAS + cuDNN 9 libraries
& $FVS\venvs\whisper\Scripts\python.exe -m pip install nvidia-cublas-cu12 "nvidia-cudnn-cu12==9.*"
```
```bash
python3.11 -m venv "$FVS/venvs/whisper" && "$FVS/venvs/whisper/bin/pip" install -U pip faster-whisper   # Mac: CPU
```
- **Check:** `<whisper python> -c "import faster_whisper; print(faster_whisper.__version__)"`.
- The first transcription downloads the model: `small` about 480 MB, `medium` about 1.5 GB.
- Windows + NVIDIA: if you see `cublas64_12.dll not found`, see gotchas.md #1 (the script falls back to CPU meanwhile).

## 3. DeepFilterNet (clean voice) — a single program, no Python

Download the v0.5.6 release binary into `tools/`:
```powershell
Invoke-WebRequest https://github.com/Rikorose/DeepFilterNet/releases/download/v0.5.6/deep-filter-0.5.6-x86_64-pc-windows-msvc.exe -OutFile $FVS\tools\deep-filter.exe
```
```bash
# Mac (from the official docs, not tested on Mac). Apple Silicon: aarch64-apple-darwin; Intel: x86_64-apple-darwin
curl -L -o "$FVS/tools/deep-filter" https://github.com/Rikorose/DeepFilterNet/releases/download/v0.5.6/deep-filter-0.5.6-aarch64-apple-darwin
chmod +x "$FVS/tools/deep-filter"; xattr -d com.apple.quarantine "$FVS/tools/deep-filter" 2>/dev/null
```
- **Check:** `$FVS\tools\deep-filter.exe --version` prints `deep-filter 0.5.6`. Runs on CPU at about 12× real time.

## 4. Playwright, HyperFrames, Remotion (Node tools) — folder `node/`

```powershell
cd $FVS\node; npm init -y | Out-Null; npm install playwright hyperframes @remotion/cli
```
(Mac: same commands in `"$FVS/node"`.)
- No browser download is needed: the scripts drive your installed Google Chrome (gotchas.md #2).
- **Check:** `node -e "console.log(require('./node_modules/playwright/package.json').version, require('./node_modules/hyperframes/package.json').version, require('./node_modules/@remotion/cli/package.json').version)"` from inside `node/`.
- Remotion projects bring their own copy (`npx create-video@latest --yes --blank <name>`, recipe 5); this install is for the CLI and the check.

## 5. The scene venv: RobustVideoMatting, Video-Depth-Anything, IOPaint, rembg — venv `scene`

These four share PyTorch. IOPaint needs two pins, so install with a constraints file (gotchas.md #3).

```powershell
py -3.11 -m venv $FVS\venvs\scene
$PY = "$FVS\venvs\scene\Scripts\python.exe"; & $PY -m pip install -U pip
# NVIDIA:
& $PY -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cu128
# no NVIDIA GPU: & $PY -m pip install torch torchvision
Set-Content $FVS\venvs\scene\constraints.txt "huggingface_hub<0.26`ntransformers==4.44.2"
& $PY -m pip install -c $FVS\venvs\scene\constraints.txt iopaint==1.2.2 "rembg[gpu]" einops easydict imageio matplotlib
# no NVIDIA GPU: use "rembg[cpu]" instead of "rembg[gpu]"
git clone https://github.com/PeterL1n/RobustVideoMatting $FVS\repos\RobustVideoMatting
git clone https://github.com/DepthAnything/Video-Depth-Anything $FVS\repos\Video-Depth-Anything
Invoke-WebRequest https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_resnet50.pth -OutFile $FVS\models\rvm_resnet50.pth
Invoke-WebRequest "https://huggingface.co/depth-anything/Video-Depth-Anything-Small/resolve/main/video_depth_anything_vits.pth?download=true" -OutFile $FVS\models\video_depth_anything_vits.pth
```
```bash
# Mac (from the official docs, not tested on Mac)
python3.11 -m venv "$FVS/venvs/scene"; PY="$FVS/venvs/scene/bin/python"; "$PY" -m pip install -U pip torch torchvision
printf 'huggingface_hub<0.26\ntransformers==4.44.2\n' > "$FVS/venvs/scene/constraints.txt"
"$PY" -m pip install -c "$FVS/venvs/scene/constraints.txt" iopaint==1.2.2 "rembg[cpu]" einops easydict imageio matplotlib
git clone https://github.com/PeterL1n/RobustVideoMatting "$FVS/repos/RobustVideoMatting"
git clone https://github.com/DepthAnything/Video-Depth-Anything "$FVS/repos/Video-Depth-Anything"
curl -L -o "$FVS/models/rvm_resnet50.pth" https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_resnet50.pth
curl -L -o "$FVS/models/video_depth_anything_vits.pth" "https://huggingface.co/depth-anything/Video-Depth-Anything-Small/resolve/main/video_depth_anything_vits.pth?download=true"
```
- Do **not** run `pip install -r requirements.txt` inside Video-Depth-Anything: it pins torch 2.1.1 and xformers
  and would downgrade the venv (gotchas.md #4). The few packages it really needs are in the line above.
- **Checks** (with the scene python):
  - PyTorch + GPU: `-c "import torch; print(torch.__version__, torch.cuda.is_available())"` → `True` on NVIDIA.
  - IOPaint: `-c "import importlib.metadata as m; print(m.version('iopaint'))"` → `1.2.2`.
  - rembg: `-c "import importlib.metadata as m; print(m.version('rembg'))"`.
  - RVM and depth: the two `.pth` files exist in `models/` and the two repos in `repos/`.
- First use downloads more weights: LaMa (about 200 MB, IOPaint) and BiRefNet-portrait (about 1 GB, rembg, into `~/.u2net`).
- Smaller GPU or CPU only: use `--variant mobilenetv3` for RVM and download `rvm_mobilenetv3.pth` from the same release.

## 6. MediaPipe (light touch-up) — venv `face`

Separate, because MediaPipe pins its own numpy and protobuf.
```powershell
py -3.11 -m venv $FVS\venvs\face
& $FVS\venvs\face\Scripts\python.exe -m pip install -U pip mediapipe opencv-python numpy
Invoke-WebRequest https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/latest/face_landmarker.task -OutFile $FVS\models\face_landmarker.task
Invoke-WebRequest https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_multiclass_256x256/float32/latest/selfie_multiclass_256x256.tflite -OutFile $FVS\models\selfie_multiclass_256x256.tflite
```
(Mac, from the official docs, not tested on Mac: the same with `python3.11`, `bin/pip` and `curl -L -o`.)
- **Check:** `<face python> -c "import mediapipe; print(mediapipe.__version__)"` and both model files exist.
- It runs on CPU on every platform.

## 7. Tools you already have somewhere else

If FFmpeg, a venv or a model already lives elsewhere, don't reinstall: write `FVS_HOME/stack.json`, e.g.
```json
{"ffmpeg": "C:/tools/ffmpeg/bin/ffmpeg.exe", "scene_python": "C:/envs/scene/Scripts/python.exe"}
```
then re-run `python scripts/check_stack.py`.
