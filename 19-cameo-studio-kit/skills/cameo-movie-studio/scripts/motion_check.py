"""Fix 6 (no wax museum): measure how much each guest moves in a scene, so a frozen take never reaches you.

  python motion_check.py scenes/s3_raw.mp4 [--region wanda=0.55,0.1,1,0.8] [--region natasha=0,0.1,0.4,0.8]
                         [--sheet review/s3-sheet.jpg] [--every 4] [--min 3]

--region  name=x0,y0,x1,y1 as fractions of the frame (0-1), drawn around one guest (not around you).
          Default: the left and the right third of the frame.
--hold    this is a "standing beside" scene (start picture only): a still ending also counts as frozen.
--min     px per second (measured at the clip's full size) below which a guest reads as frozen. Default 3.
--sheet   optional contact sheet of every Nth frame (--every), to check that hands are complete when they land.

Prints JSON: the movement of each region in the first, middle and last third of the clip, the frames at the end
where nothing moves at all (Kling's frozen tail when start and end pictures match), and a verdict:
"ok" or "frozen: <names>". A frozen scene goes back: start picture only, plus small living movements in the prompt
(breathing, blinking, a glance at you, a shift of weight, a laugh).
Needs: pip install opencv-python numpy; ffmpeg on PATH (or FFMPEG).
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys

import cv2
import numpy as np

FF = os.environ.get("FFMPEG") or shutil.which("ffmpeg") or "ffmpeg"
WORK_W = 540


def probe(src):
    txt = subprocess.run([FF, "-hide_banner", "-i", src], capture_output=True, text=True).stderr
    m = re.search(r"Video:.*?, (\d{2,5})x(\d{2,5})", txt)
    if not m:
        sys.exit(json.dumps({"error": f"no video stream in {src}"}))
    w, h = map(int, m.groups())
    fps = float(re.search(r"([\d.]+) fps", txt).group(1))
    return w, h, fps


def frames(src, w, h):
    p = subprocess.Popen([FF, "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                         stdout=subprocess.PIPE)
    size = w * h * 3
    while True:
        b = p.stdout.read(size)
        if len(b) < size:
            break
        yield np.frombuffer(b, np.uint8).reshape(h, w, 3)
    p.wait()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("--region", action="append")
    ap.add_argument("--min", type=float, default=3.0)
    ap.add_argument("--hold", action="store_true",
                    help="a 'standing beside' scene made from a start picture only: a still ending counts as frozen")
    ap.add_argument("--sheet")
    ap.add_argument("--every", type=int, default=4)
    ap.add_argument("--tile", type=int, default=216)
    a = ap.parse_args()

    w, h, fps = probe(a.src)
    regions = {}
    for r in a.region or ["left=0,0.1,0.34,0.9", "right=0.66,0.1,1,0.9"]:
        name, box = r.split("=", 1)
        regions[name] = [float(v) for v in box.split(",")]
    ww, wh = WORK_W, int(round(h * WORK_W / w))
    scale = w / ww
    full, gray = [], []
    for f in frames(a.src, w, h):
        g = cv2.cvtColor(cv2.resize(f, (ww, wh), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
        gray.append(g)
        if a.sheet:
            full.append(cv2.resize(f, (a.tile, int(a.tile * h / w))))
    n = len(gray)
    if n < 6:
        sys.exit(json.dumps({"error": f"only {n} frames"}))
    flows = {k: [] for k in regions}
    still = []
    for i in range(n - 1):
        fl = cv2.calcOpticalFlowFarneback(gray[i], gray[i + 1], None, 0.5, 3, 15, 3, 5, 1.2, 0)
        mag = np.linalg.norm(fl, axis=2)
        for k, (x0, y0, x1, y1) in regions.items():
            sl = mag[int(y0 * wh):int(y1 * wh), int(x0 * ww):int(x1 * ww)]
            flows[k].append(float(np.median(sl)) * scale * fps)
        still.append(float(np.abs(gray[i + 1].astype(np.int16) - gray[i].astype(np.int16)).mean()) < 0.4)
    tail = 0
    for s in reversed(still):
        if not s:
            break
        tail += 1
    thirds = [(0, (n - 1) // 3), ((n - 1) // 3, 2 * (n - 1) // 3), (2 * (n - 1) // 3, n - 1)]
    report = {k: [round(float(np.mean(v[s:e])), 1) if e > s else None for s, e in thirds] for k, v in flows.items()}
    frozen = [k for k, v in report.items() if any(x is not None and x < a.min for x in v)]
    if a.hold and tail >= fps * 0.5:
        frozen.append("the last %.1f s" % (tail / fps))
    out = {"frames": n, "fps": fps, "px_per_s_by_third": report, "min_px_per_s": a.min,
           "frozen_tail_frames": tail, "verdict": "ok" if not frozen else "frozen: " + ", ".join(frozen)}
    if tail >= fps * 0.5 and not a.hold:
        out["note"] = ("the clip holds still for its last %.1f s; normal when it ends on an end picture: trim it "
                       "with \"out\" in movie.json" % (tail / fps))
    if a.sheet and full:
        tiles = []
        for k in range(0, n, max(1, a.every)):
            t = full[k].copy()
            cv2.putText(t, str(k), (4, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 255), 1)
            tiles.append(t)
        cols = 10
        while len(tiles) % cols:
            tiles.append(np.zeros_like(tiles[0]))
        rows = [np.hstack(tiles[r:r + cols]) for r in range(0, len(tiles), cols)]
        os.makedirs(os.path.dirname(os.path.abspath(a.sheet)), exist_ok=True)
        cv2.imwrite(a.sheet, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88])
        out["sheet"] = a.sheet
    print(json.dumps(out))
    sys.exit(0 if out["verdict"] == "ok" else 1)


if __name__ == "__main__":
    main()
