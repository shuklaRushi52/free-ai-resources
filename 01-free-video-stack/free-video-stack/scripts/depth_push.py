"""A 'slider shot' from a still: Video-Depth-Anything estimates depth, then near things move more than far ones.

    python depth_push.py IMAGE.(png|jpg) OUT.mp4 [--move push|slide] [--seconds 4] [--amount 0.06] [--size 1080x1920]
    python depth_push.py IN.mp4 OUT.mp4 --at 12.5 ...      # use the frame at 12.5 s of a video

Good stills: a clean plate (plate.py), a frame of your room, a thumbnail background.
Writes OUT.mp4 and OUT.depth.png (white = near). Uses the Small model (Apache-2.0); Base/Large are non-commercial.
Run with the scene venv. Needs FVS_HOME/repos/Video-Depth-Anything and models/video_depth_anything_vits.pth.
"""
import argparse
import os
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).parent))
from fvs_io import FFMPEG, path_of  # noqa: E402

sys.path.insert(0, str(path_of("vda_repo")))


def load_image(path, at):
    if Path(path).suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
        return cv2.cvtColor(cv2.imread(path), cv2.COLOR_BGR2RGB)
    png = subprocess.run([FFMPEG, "-v", "error", "-ss", str(at), "-i", path, "-frames:v", "1", "-f", "image2pipe",
                          "-vcodec", "png", "-"], capture_output=True, check=True).stdout
    return cv2.cvtColor(cv2.imdecode(np.frombuffer(png, np.uint8), cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB)


def depth_of(img, dev):
    from video_depth_anything.video_depth import VideoDepthAnything
    net = VideoDepthAnything(encoder="vits", features=64, out_channels=[48, 96, 192, 384])
    net.load_state_dict(torch.load(path_of("models") / "video_depth_anything_vits.pth", map_location="cpu"), strict=True)
    net = net.to(dev).eval()
    frames = np.stack([img] * 32)  # the model wants a clip: a still repeated gives a steady map
    depths, _ = net.infer_video_depth(frames, 30, input_size=518, device=dev, fp32=dev != "cuda")
    d = np.median(np.stack(depths), axis=0)
    lo, hi = np.percentile(d, 2), np.percentile(d, 98)
    return ((d - lo) / max(hi - lo, 1e-6)).clip(0, 1).astype(np.float32)  # 1 = near


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--at", type=float, default=0.0)
    ap.add_argument("--move", default="push", choices=["push", "slide"])
    ap.add_argument("--seconds", type=float, default=4)
    ap.add_argument("--amount", type=float, default=0.06, help="0.03 subtle ... 0.10 strong")
    ap.add_argument("--size", default=None, help="WxH output, default = image size")
    ap.add_argument("--fps", type=int, default=30)
    a = ap.parse_args()

    dev = "cuda" if torch.cuda.is_available() else "cpu"
    img = load_image(a.src, a.at)
    if a.size:
        W, H = (int(v) for v in a.size.split("x"))
        s = max(W / img.shape[1], H / img.shape[0])
        img = cv2.resize(img, (round(img.shape[1] * s), round(img.shape[0] * s)), interpolation=cv2.INTER_AREA)
        y0, x0 = (img.shape[0] - H) // 2, (img.shape[1] - W) // 2
        img = img[y0:y0 + H, x0:x0 + W]
    h, w = img.shape[:2]
    d = cv2.resize(depth_of(img, dev), (w, h), interpolation=cv2.INTER_CUBIC)
    d = cv2.GaussianBlur(d, (0, 0), 3)  # soft depth edges avoid tearing
    cv2.imwrite(str(Path(a.out).with_suffix(".depth.png")), (d * 255).astype(np.uint8))

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = w / 2, h / 2
    weight = 0.25 + 0.75 * d  # far still moves a little, like a real camera move
    p = subprocess.Popen([FFMPEG, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
                          "-r", str(a.fps), "-i", "-", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p",
                          "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
    n = int(a.seconds * a.fps)
    margin = 1 + a.amount * 1.2  # zoom in slightly so the edges never show
    for i in range(n):
        t = i / max(n - 1, 1)
        e = t * t * (3 - 2 * t)  # ease in and out
        if a.move == "push":
            z = margin + a.amount * e * weight
            mx, my = cx + (xx - cx) / z, cy + (yy - cy) / z
        else:
            shift = (e - 0.5) * a.amount * w * weight
            mx, my = cx + (xx - cx) / margin + shift, cy + (yy - cy) / margin
        fr = cv2.remap(img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        p.stdin.write(fr.tobytes())
    p.stdin.close()
    p.wait()
    print(f"wrote {a.out} ({n} frames, {a.move}, device {dev})")


if __name__ == "__main__":
    main()
