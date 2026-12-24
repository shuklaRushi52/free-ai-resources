"""Finds (and on first use downloads) the two small, free MediaPipe models the face and light scripts need.

Stored in the folder named by CAMEO_MODELS, or in ~/.cache/cameo-studio/ by default. Both models are published by
Google under the Apache 2.0 licence. Run `python models.py` once to download them ahead of time.
"""
import os
import sys
import urllib.request
from pathlib import Path

URLS = {
    "face_landmarker.task":
        "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/latest/"
        "face_landmarker.task",
    "selfie_multiclass_256x256.tflite":
        "https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_multiclass_256x256/float32/latest/"
        "selfie_multiclass_256x256.tflite",
}


def model_dir():
    d = Path(os.environ.get("CAMEO_MODELS") or Path.home() / ".cache" / "cameo-studio")
    d.mkdir(parents=True, exist_ok=True)
    return d


def model_path(name):
    p = model_dir() / name
    if not p.exists() or p.stat().st_size < 100_000:
        print(f"downloading {name} (first run only) ...", file=sys.stderr, flush=True)
        tmp = p.with_suffix(p.suffix + ".part")
        try:
            urllib.request.urlretrieve(URLS[name], tmp)
        except Exception:  # some Python installs fail the SSL check: fall back to curl
            import subprocess
            subprocess.run(["curl", "-sSL", "-o", str(tmp), URLS[name]], check=True)
        tmp.replace(p)
    return str(p)


if __name__ == "__main__":
    for n in URLS:
        print(model_path(n))
