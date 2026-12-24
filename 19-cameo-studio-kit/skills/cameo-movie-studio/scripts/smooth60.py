"""Smooth a 24/30 fps clip to 60 fps so it moves like phone video, not a slideshow. Audio is copied untouched.

  python smooth60.py SRC OUT [--no-audio] [--engine auto|rife|ffmpeg] [--gpu 0]

Engines
  rife    RIFE frame interpolation on your graphics card (free, best). pip install rife-ncnn-vulkan-python
          (any Vulkan GPU: NVIDIA, AMD, Intel, Apple via MoltenVK). Set RIFE_MODEL to a model folder such as
          rife-v4.6 if your package needs one.
  ffmpeg  ffmpeg's own motion interpolation (minterpolate): no GPU needed, slower and a little softer.
  auto    RIFE if it loads, else ffmpeg (default). The JSON line at the end says which one ran.

Smooth each scene on its own, never across a cut, or two shots smear into each other (assemble.py does this).
"""
import json
import os
import re
import shutil
import subprocess
import sys

FF = os.environ.get("FFMPEG") or shutil.which("ffmpeg") or "ffmpeg"


def info(src):
    txt = subprocess.run([FF, "-hide_banner", "-i", src], capture_output=True, text=True).stderr
    w, h = map(int, re.search(r"Video:.*?, (\d{2,5})x(\d{2,5})", txt).groups())
    fps = float(re.search(r"([\d.]+) fps", txt).group(1))
    return w, h, fps, "Audio:" in txt


def with_ffmpeg(src, out, no_audio):
    aud = ["-an"] if no_audio else ["-c:a", "copy"]
    r = subprocess.run([FF, "-v", "error", "-y", "-i", src, "-vf", "minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:vsbmc=1",
                        *aud, "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
                        "-movflags", "+faststart", out])
    return r.returncode


def with_rife(src, out, no_audio, gpu):
    import numpy as np
    from rife_ncnn_vulkan_python import Rife
    w, h, fps, has_audio = info(src)
    rd = subprocess.Popen([FF, "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                          stdout=subprocess.PIPE)
    frames = []
    while True:
        b = rd.stdout.read(w * h * 3)
        if len(b) < w * h * 3:
            break
        frames.append(np.frombuffer(b, np.uint8).reshape(h, w, 3))
    rd.wait()
    n = len(frames)
    kw = {"gpuid": gpu, "num_threads": 2}
    if os.environ.get("RIFE_MODEL"):
        kw["model"] = os.environ["RIFE_MODEL"]
    rife = Rife(**kw)
    n_out = int(round(n * 60 / fps))  # same length as the source and its sound; the last frame holds
    aud = [] if (no_audio or not has_audio) else ["-i", src, "-map", "0:v", "-map", "1:a", "-c:a", "copy"]
    wr = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", "60",
                           "-i", "-", *aud, "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p",
                           "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for k in range(n_out):
        p = k * fps / 60
        i = int(p)
        fr = p - i
        if fr < 1e-6 or i >= n - 1:
            img = frames[min(i, n - 1)]
        else:
            img = np.ascontiguousarray(rife.process_cv2(frames[i], frames[i + 1], float(fr)))
        wr.stdin.write(img.tobytes())
    wr.stdin.close()
    wr.wait()
    return wr.returncode


def main():
    a = sys.argv[1:]
    if len(a) < 2:
        sys.exit(__doc__)
    src, out = a[0], a[1]
    no_audio = "--no-audio" in a
    engine = a[a.index("--engine") + 1] if "--engine" in a else "auto"
    gpu = int(a[a.index("--gpu") + 1]) if "--gpu" in a else 0
    used, code, why = None, 1, None
    if engine in ("auto", "rife"):
        try:
            code = with_rife(src, out, no_audio, gpu)
            used = "rife"
        except Exception as e:  # not installed, no Vulkan GPU, ...
            why = f"{type(e).__name__}: {e}"[:200]
            if engine == "rife":
                sys.exit(json.dumps({"error": "RIFE failed", "why": why}))
    if used is None:
        code = with_ffmpeg(src, out, no_audio)
        used = "ffmpeg-minterpolate"
    print(json.dumps({"out": out, "engine": used, "rife_unavailable": why, "ok": code == 0}), flush=True)
    # ncnn's Vulkan teardown can crash on exit on some machines after the file is fully written: skip it
    os._exit(0 if code == 0 else 1)


if __name__ == "__main__":
    main()
