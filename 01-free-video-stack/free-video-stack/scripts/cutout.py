"""Thumbnail cut-out: you on a transparent background, hair-level edges, full resolution.

    python cutout.py IN.(mp4|png|jpg) OUT.png [--at 12.5] [--model birefnet-portrait|u2net_human_seg|isnet-general-use]

From a video, the frame at --at seconds is used (pick one where your eyes are open and your mouth is relaxed).
Run with the scene venv. The first run downloads the model to ~/.u2net (birefnet-portrait is about 1 GB).
"""
import argparse
import io
import subprocess
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from fvs_io import FFMPEG  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--at", type=float, default=0.0)
    ap.add_argument("--model", default="birefnet-portrait")
    a = ap.parse_args()

    from rembg import new_session, remove  # imported late so --help is instant
    if Path(a.src).suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
        img = Image.open(a.src).convert("RGB")
    else:
        png = subprocess.run([FFMPEG, "-v", "error", "-ss", str(a.at), "-i", a.src, "-frames:v", "1",
                              "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True, check=True).stdout
        img = Image.open(io.BytesIO(png)).convert("RGB")
    out = remove(img, session=new_session(a.model), post_process_mask=True)
    out.save(a.out)
    print(f"wrote {a.out} ({out.size[0]}x{out.size[1]}, model {a.model})")


if __name__ == "__main__":
    main()
