"""Put the user's real face back, frame by frame, into a recast clip in which they stay themselves.

A video edit (HappyWan, Kling) redraws every pixel, so even a person the prompt says to keep comes back with a
slightly different face. When the user is in their own recording and only other people, the room or objects were
recast, this pastes their face from the matching source frame onto each edited frame: MediaPipe landmarks in both
frames, a similarity transform (the framing is the same, so it stays close to identity), light matched to the edit,
blended inside the face oval only, so the recast hair, clothes and background stay. The transform and the mask are
smoothed over time so the face doesn't shimmer.

Needs: pip install mediapipe opencv-python numpy (CPU only; the face model downloads itself on first use):
  python facekeep.py \
      --src source_cut.mp4 --edit raw.mp4 --out raw_facekept.mp4 [--face largest|left|right|x,y] [--color 0.5]
      [--debug review/facekeep_check.jpg]

--face picks the user when several faces are in the source frame (default: largest, then followed frame to frame).
Writes video only; recast.py finish puts the audio back. Prints JSON: frames, pasted, held, skipped, mean error.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from facepaste import ALIGN, FACE_OVAL, color_match, pick  # noqa: E402  (same paste maths as cameo)
from models import model_path  # noqa: E402

MODEL = model_path("face_landmarker.task")
FF = os.environ.get("FFMPEG") or shutil.which("ffmpeg") or "ffmpeg"


def meta(path):
    err = subprocess.run([FF, "-hide_banner", "-i", str(path)], capture_output=True, text=True).stderr
    w, h = map(int, re.search(r"Video:.*?, (\d{2,5})x(\d{2,5})", err).groups())
    fps = re.search(r"([\d.]+) fps", err)
    return w, h, float(fps.group(1)) if fps else 24.0


def reader(path, w, h, fps):
    return subprocess.Popen([FF, "-v", "error", "-i", str(path), "-map", "0:v:0", "-vf",
                             f"fps={fps},scale={w}:{h}:flags=bicubic", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                            stdout=subprocess.PIPE)


def frames(proc, w, h):
    n = w * h * 3
    while True:
        b = proc.stdout.read(n)
        if len(b) < n:
            return
        yield np.frombuffer(b, np.uint8).reshape(h, w, 3)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--src", required=True); p.add_argument("--edit", required=True); p.add_argument("--out", required=True)
    p.add_argument("--face", default="largest")
    p.add_argument("--color", type=float, default=0.5)
    p.add_argument("--grow", type=float, default=1.03)
    p.add_argument("--feather", type=float, default=0.04)
    p.add_argument("--smooth", type=float, default=0.55, help="0 = no smoothing, 0.9 = very smooth (lags fast turns)")
    p.add_argument("--hold", type=int, default=4, help="frames to keep the last paste when a face is briefly lost")
    p.add_argument("--debug")
    a = p.parse_args()

    import mediapipe as mp
    from mediapipe.tasks import python as mpt
    from mediapipe.tasks.python import vision
    opts = vision.FaceLandmarkerOptions(base_options=mpt.BaseOptions(model_asset_path=MODEL), num_faces=6,
                                        min_face_detection_confidence=0.3, min_face_presence_confidence=0.3)
    det_src = vision.FaceLandmarker.create_from_options(opts)
    det_edit = vision.FaceLandmarker.create_from_options(opts)

    def detect(det, rgb, box=None):
        x0, y0 = (box[0], box[1]) if box else (0, 0)
        sub = rgb[box[1]:box[3], box[0]:box[2]] if box else rgb
        h, w = sub.shape[:2]
        res = det.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(sub)))
        return [np.array([[q.x * w + x0, q.y * h + y0] for q in f], np.float32) for f in res.face_landmarks]

    def square(c, side, W, H):
        side = int(min(side, W, H))
        x0 = int(np.clip(c[0] - side / 2, 0, W - side))
        y0 = int(np.clip(c[1] - side / 2, 0, H - side))
        return (x0, y0, x0 + side, y0 + side)

    def search(det, rgb):
        """Whole frame first; MediaPipe only sees faces that fill a good part of its input, so if that finds
        nothing, look again in overlapping squares half the frame's height (a film close-up, a wide phone shot)."""
        fs = detect(det, rgb)
        if fs:
            return fs
        H, W = rgb.shape[:2]
        side = min(H, W) // 2
        step = side // 2
        found = []
        for y0 in range(0, H - side + 1, step):
            for x0 in range(0, W - side + 1, step):
                for f in detect(det, rgb, (x0, y0, x0 + side, y0 + side)):
                    c, fw = f[ALIGN].mean(0), np.ptp(f[:, 0])
                    if all(np.linalg.norm(c - g[ALIGN].mean(0)) > 0.3 * fw for g in found):
                        found.append(f)
        return found

    def near_face(det, rgb, centre, fw):
        """Look in a square about three face-widths wide around `centre` (fast, and the face fills the input)."""
        H, W = rgb.shape[:2]
        fs = detect(det, rgb, square(centre, max(3.2 * fw, 192), W, H))
        return min(fs, key=lambda f: np.linalg.norm(f[ALIGN].mean(0) - centre)) if fs else None

    W, H, fps = meta(a.edit)
    rs, re_ = reader(a.src, W, H, fps), reader(a.edit, W, H, fps)
    wr = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", f"{fps}", "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "slow",
                           "-pix_fmt", "yuv420p", "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
    M_s = oval_s = None
    last_center = last_fw = None
    lost = 0
    stats = {"frames": 0, "pasted": 0, "held": 0, "skipped": 0, "reacquired": 0, "errs": []}
    dbg = None
    for src, edit in zip(frames(rs, W, H), frames(re_, W, H)):
        stats["frames"] += 1
        s = near_face(det_src, src, last_center, last_fw) if last_center is not None else None
        if s is None:                                    # first frame, a cut, or the face was lost: search again
            fs = search(det_src, src)
            s = pick(fs, a.face, src.shape) if fs else None
            if s is not None:
                M_s = oval_s = None                      # never smooth across a cut
                stats["reacquired"] += 1
        d = near_face(det_edit, edit, s[ALIGN].mean(0), np.ptp(s[:, 0])) if s is not None else None
        if s is not None and d is not None:
            last_center, last_fw = s[ALIGN].mean(0), np.ptp(s[:, 0])
            M, _ = cv2.estimateAffinePartial2D(s[ALIGN], d[ALIGN], method=cv2.LMEDS)
            if M is not None and np.linalg.norm(d[ALIGN].mean(0) - last_center) < 0.25 * last_fw + 8:
                oval = d[FACE_OVAL]
                k = a.smooth
                M_s = M if M_s is None else k * M_s + (1 - k) * M
                oval_s = oval if oval_s is None else k * oval_s + (1 - k) * oval
                s_on_d = np.hstack([s, np.ones((len(s), 1), np.float32)]) @ M.T
                stats["errs"].append(float(np.linalg.norm(s_on_d[ALIGN] - d[ALIGN], axis=1).mean()))
                lost = 0
                stats["pasted"] += 1
            else:
                lost += 1
        else:
            lost += 1
            if s is None:
                last_center = None
        if M_s is None or lost > a.hold:
            if lost > a.hold:
                M_s = oval_s = None
            stats["skipped"] += 1
            wr.stdin.write(edit.tobytes())
            continue
        if lost:
            stats["held"] += 1
        c = oval_s.mean(0)
        ov = (oval_s - c) * a.grow + c
        mask = np.zeros((H, W), np.float32)
        cv2.fillConvexPoly(mask, ov.astype(np.int32), 1.0)
        fw = np.ptp(ov[:, 0])
        kk = max(1.0, fw * a.feather)
        mask = cv2.erode(mask, np.ones((int(kk) | 1, int(kk) | 1), np.uint8))
        mask = cv2.GaussianBlur(mask, (0, 0), kk)
        warped = cv2.warpAffine(src, M_s, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        warped = color_match(warped, edit, mask, a.color)
        out = (edit.astype(np.float32) * (1 - mask[..., None]) + warped.astype(np.float32) * mask[..., None])
        out = out.clip(0, 255).astype(np.uint8)
        wr.stdin.write(out.tobytes())
        if a.debug and dbg is None and stats["pasted"] > 3 and not lost:
            x0, y0 = np.maximum(ov.min(0) - fw * 0.5, 0).astype(int)
            x1, y1 = np.minimum(ov.max(0) + fw * 0.5, [W, H]).astype(int)
            tile = lambda im: cv2.resize(im[y0:y1, x0:x1], (360, int(360 * (y1 - y0) / max(1, x1 - x0))))
            dbg = np.hstack([tile(src), tile(edit), tile(out)])   # source | recast | recast + real face
    wr.stdin.close()
    wr.wait()
    rs.kill(); re_.kill()
    if a.debug and dbg is not None:
        Path(a.debug).parent.mkdir(parents=True, exist_ok=True)
        cv2.imwrite(a.debug, cv2.cvtColor(dbg, cv2.COLOR_RGB2BGR))
    errs = stats.pop("errs")
    stats.update(out=a.out, mean_align_err_px=round(float(np.mean(errs)), 1) if errs else None,
                 debug=a.debug if dbg is not None else None, ok=wr.returncode == 0)
    print(json.dumps(stats))


if __name__ == "__main__":
    main()
