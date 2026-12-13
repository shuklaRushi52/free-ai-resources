"""Check which parts of the Free Video Stack are installed. Standard library only.

    python check_stack.py            # checklist for people to read
    python check_stack.py --json     # machine-readable

Where it looks:
  FVS_HOME (default ~/free-video-stack) holds venvs/, repos/, models/, tools/ and node/.
  FVS_HOME/stack.json can override any path, e.g. {"ffmpeg": "C:/ffmpeg/bin/ffmpeg.exe"}.
Keys: ffmpeg, whisper_python, scene_python, face_python, deep_filter, node_dir, chrome,
      rvm_repo, vda_repo, models; optional iopaint_model_dir (used by plate.py).
"""
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

WIN = os.name == "nt"
HOME = Path(os.environ.get("FVS_HOME", Path.home() / "free-video-stack")).expanduser()


def venv_python(name):
    return str(HOME / "venvs" / name / ("Scripts/python.exe" if WIN else "bin/python"))


def default_chrome():
    if WIN:
        for p in (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                  os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe")):
            if Path(p).exists():
                return p
        return r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    return "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


CFG = {
    "ffmpeg": shutil.which("ffmpeg") or "ffmpeg",
    "whisper_python": venv_python("whisper"),
    "scene_python": venv_python("scene"),
    "face_python": venv_python("face"),
    "deep_filter": str(HOME / "tools" / ("deep-filter.exe" if WIN else "deep-filter")),
    "node_dir": str(HOME / "node"),
    "chrome": default_chrome(),
    "rvm_repo": str(HOME / "repos" / "RobustVideoMatting"),
    "vda_repo": str(HOME / "repos" / "Video-Depth-Anything"),
    "models": str(HOME / "models"),
}
if (HOME / "stack.json").exists():
    CFG.update(json.loads((HOME / "stack.json").read_text(encoding="utf-8")))


def run(cmd, timeout=60):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return p.returncode == 0, (p.stdout or p.stderr).strip().splitlines()
    except (OSError, subprocess.TimeoutExpired) as e:
        return False, [str(e)]


def py_version(py, module, dist=None):
    if not Path(py).exists():
        return None, f"no {Path(py).parents[1].name} venv"
    code = f"import importlib.metadata as m, {module}; print(m.version('{dist or module}'))"
    ok, out = run([py, "-c", code], timeout=120)
    return (out[-1] if ok and out else None), (None if ok else (out[-1] if out else "import failed"))


def node_pkg(pkg):
    pj = Path(CFG["node_dir"]) / "node_modules" / pkg / "package.json"
    if pj.exists():
        return json.loads(pj.read_text(encoding="utf-8")).get("version"), None
    return None, "not installed in node/"


def file_check(*paths):
    missing = [p for p in paths if not Path(p).exists()]
    return missing


def check_ffmpeg():
    ok, out = run([CFG["ffmpeg"], "-hide_banner", "-version"])
    if not ok:
        return None, "ffmpeg not on PATH"
    ver = out[0].split(" ")[2].split("-")[0] if out else "found"
    probe = str(Path(CFG["ffmpeg"]).with_name("ffprobe" + Path(CFG["ffmpeg"]).suffix)) if Path(CFG["ffmpeg"]).exists() else "ffprobe"
    if not run([probe, "-version"])[0] and not run(["ffprobe", "-version"])[0]:
        return None, f"ffmpeg {ver} found, but ffprobe is missing (HyperFrames needs it)"
    return ver, None


def check_deepfilter():
    if not Path(CFG["deep_filter"]).exists() and not shutil.which(CFG["deep_filter"]):
        return None, "binary not in tools/"
    ok, out = run([CFG["deep_filter"], "--version"])
    return (out[0] if ok and out else "found"), None


def check_playwright():
    v, err = node_pkg("playwright")
    if v and not Path(CFG["chrome"]).exists():
        return None, f"playwright {v}, but Chrome not found (set chrome in stack.json)"
    return v, err


def check_rvm():
    miss = file_check(Path(CFG["rvm_repo"]) / "model", Path(CFG["models"]) / "rvm_resnet50.pth")
    if miss:
        return None, "missing " + ", ".join(Path(m).name for m in miss)
    v, err = py_version(CFG["scene_python"], "torch")
    return (f"torch {v}" if v else None), err


def check_vda():
    miss = file_check(Path(CFG["vda_repo"]) / "video_depth_anything",
                      Path(CFG["models"]) / "video_depth_anything_vits.pth")
    if miss:
        return None, "missing " + ", ".join(Path(m).name for m in miss)
    v, err = py_version(CFG["scene_python"], "einops")
    return ("Small (vits)" if v else None), err


def check_mediapipe():
    v, err = py_version(CFG["face_python"], "mediapipe")
    if v and file_check(Path(CFG["models"]) / "face_landmarker.task"):
        return None, f"mediapipe {v} found, face_landmarker.task missing"
    return v, err


def check_gpu():
    if shutil.which("nvidia-smi"):
        ok, out = run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"])
        if ok and out:
            name, mem = (x.strip() for x in out[0].split(",", 1))
            gb = round(int(mem.split()[0]) / 1024)
            return f"{name} ({gb} GB)"
    if platform.system() == "Darwin" and platform.machine() == "arm64":
        return "Apple Silicon (MPS)"
    return "CPU only (everything still works, just slower)"


CHECKS = [
    ("FFmpeg", "glue: cut, convert, mix", check_ffmpeg),
    ("faster-whisper", "transcript + cut list", lambda: py_version(CFG["whisper_python"], "faster_whisper", "faster-whisper")),
    ("DeepFilterNet", "clean voice", check_deepfilter),
    ("Playwright", "web captures (B-roll)", check_playwright),
    ("HyperFrames", "HTML motion graphics", lambda: node_pkg("hyperframes")),
    ("Remotion", "React motion graphics", lambda: node_pkg("@remotion/cli")),
    ("RobustVideoMatting", "cut yourself out", check_rvm),
    ("IOPaint", "clean plate / remove objects", lambda: py_version(CFG["scene_python"], "iopaint")),
    ("Video-Depth-Anything", "depth push-ins", check_vda),
    ("MediaPipe", "light touch-up", check_mediapipe),
    ("rembg", "thumbnail cut-out", lambda: py_version(CFG["scene_python"], "rembg")),
]


def main():
    rows = []
    for name, job, fn in CHECKS:
        try:
            version, err = fn()
        except Exception as e:  # a broken venv must not stop the checklist
            version, err = None, str(e)
        rows.append({"tool": name, "job": job, "ready": bool(version), "version": version, "note": err})
    gpu = check_gpu()
    if "--json" in sys.argv:
        print(json.dumps({"home": str(HOME), "gpu": gpu, "tools": rows}, indent=2))
        return
    ready = sum(r["ready"] for r in rows)
    print(f"Free Video Stack - setup check ({platform.system()})")
    for r in rows:
        mark = "[x]" if r["ready"] else "[ ]"
        detail = r["version"] if r["ready"] else f"missing ({r['note']})"
        print(f"  {mark} {r['tool']:<21} {r['job']:<30} {detail}")
    print(f"  GPU: {gpu}")
    print(f"{ready}/{len(rows)} ready.")


if __name__ == "__main__":
    main()
