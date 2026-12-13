"""Shared FFmpeg helpers: read frames from any video (phone rotation applied) and write them back. numpy only."""
import json
import os
import re
import subprocess
from pathlib import Path

import numpy as np

HOME = Path(os.environ.get("FVS_HOME", Path.home() / "free-video-stack")).expanduser()
_CFG = json.loads((HOME / "stack.json").read_text(encoding="utf-8")) if (HOME / "stack.json").exists() else {}
FFMPEG = os.environ.get("FFMPEG") or _CFG.get("ffmpeg", "ffmpeg")
_DEFAULTS = {"models": HOME / "models", "rvm_repo": HOME / "repos" / "RobustVideoMatting",
             "vda_repo": HOME / "repos" / "Video-Depth-Anything"}


def cfg_get(key, default=None):
    """A value from FVS_HOME/stack.json, if set."""
    return _CFG.get(key, default)


def path_of(key):
    """FVS_HOME layout, unless FVS_HOME/stack.json points somewhere else."""
    return Path(_CFG.get(key, _DEFAULTS[key]))


def probe(path):
    """Display size (rotation applied) and fps, via ffmpeg -i (no ffprobe needed)."""
    cmd = [FFMPEG, "-hide_banner", "-v", "error", "-i", str(path), "-frames:v", "1", "-f", "rawvideo",
           "-pix_fmt", "gray", "-"]
    first = subprocess.run(cmd, capture_output=True).stdout
    info = subprocess.run([FFMPEG, "-hide_banner", "-i", str(path)], capture_output=True, text=True).stderr
    m = re.search(r"Video:.*?(\d{2,5})x(\d{2,5}).*?([\d.]+) fps", info)
    w, h, fps = int(m.group(1)), int(m.group(2)), float(m.group(3))
    if "rotation of -90" in info or "rotation of 90" in info or "rotation of 270" in info:
        w, h = h, w
    assert len(first) == w * h, "could not read the video size"
    return w, h, fps


def reader(path, w, h, fps, start=None, dur=None):
    cmd = [FFMPEG, "-v", "error"] + (["-ss", str(start)] if start else []) + ["-i", str(path)]
    cmd += (["-t", str(dur)] if dur else []) + ["-vf", f"fps={fps}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=0)
    n = w * h * 3
    buf = bytearray(n)
    try:
        while True:
            view, got = memoryview(buf), 0
            while got < n:  # readinto is much faster than read(n) on Windows pipes
                k = p.stdout.readinto(view[got:])
                if not k:
                    return
                got += k
            yield np.frombuffer(buf, np.uint8).reshape(h, w, 3).copy()
    finally:  # the caller may stop early: end FFmpeg quietly instead of a broken-pipe error
        if p.poll() is None:
            p.kill()
        p.stdout.close()
        p.wait()


def writer(out, w, h, fps, src, start, dur, gray=False):
    cmd = [FFMPEG, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray" if gray else "rgb24",
           "-s", f"{w}x{h}", "-r", str(fps), "-i", "-"]
    if gray:
        cmd += ["-c:v", "ffv1", "-pix_fmt", "gray", str(out)]
    else:
        cmd += (["-ss", str(start)] if start else []) + ["-i", str(src)] + (["-t", str(dur)] if dur else [])
        cmd += ["-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)]
    return subprocess.Popen(cmd, stdin=subprocess.PIPE)
