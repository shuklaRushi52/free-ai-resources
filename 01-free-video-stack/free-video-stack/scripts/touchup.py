"""Light only you: a gentle fill light on your face, less shine, light skin smoothing. Never reshapes anything.

    python touchup.py IN.mp4 OUT.mp4 [--preset natural|lowlight|off] [--start S --duration D] [--compare cmp.mp4]

MediaPipe finds your face skin (selfie multiclass segmenter) and your eyes, brows and lips (face landmarker);
those features and your beard/hair are left untouched. Runs on CPU. Test 5 seconds first with --duration 5.
--preset lowlight keeps a dark, coloured-light look as shot (no brightening of the room, small face lift only).
Run with the face venv. Needs FVS_HOME/models/face_landmarker.task and selfie_multiclass_256x256.tflite.
"""
import argparse
import os
import subprocess
import sys
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision

sys.path.insert(0, str(Path(__file__).parent))
from fvs_io import FFMPEG, path_of, probe, reader  # noqa: E402

#            lift  target  shine  skin  sharpen
PRESETS = {"natural": (0.6, 0.50, 0.45, 0.30, 0.25), "lowlight": (0.25, 0.38, 0.35, 0.25, 0.20), "off": (0, 0, 0, 0, 0)}


def feature_indices():
    C = vision.FaceLandmarksConnections
    sets = []
    for name in ("FACE_LANDMARKS_LEFT_EYE", "FACE_LANDMARKS_RIGHT_EYE", "FACE_LANDMARKS_LEFT_EYEBROW",
                 "FACE_LANDMARKS_RIGHT_EYEBROW", "FACE_LANDMARKS_LIPS"):
        conns = getattr(C, name, [])
        sets.append(sorted({c.start for c in conns} | {c.end for c in conns}))
    return sets


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--preset", default="natural", choices=list(PRESETS))
    ap.add_argument("--start", type=float)
    ap.add_argument("--duration", type=float)
    ap.add_argument("--compare", help="also write a side-by-side before | after")
    a = ap.parse_args()
    lift, target, shine, skin_amt, sharpen = PRESETS[a.preset]

    w, h, fps = probe(a.src)
    base = lambda f: mpt.BaseOptions(model_asset_path=str(path_of("models") / f))
    seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
        base_options=base("selfie_multiclass_256x256.tflite"), running_mode=vision.RunningMode.VIDEO,
        output_confidence_masks=True, output_category_mask=False))
    lmk = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
        base_options=base("face_landmarker.task"), running_mode=vision.RunningMode.VIDEO, num_faces=1))
    feats = feature_indices()

    cmd = [FFMPEG, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-"]
    cmd += (["-ss", str(a.start)] if a.start else []) + ["-i", a.src] + (["-t", str(a.duration)] if a.duration else [])
    cmd += ["-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "copy",
            "-shortest", "-movflags", "+faststart", a.out]
    out = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    cmp = None
    if a.compare:
        cmp = subprocess.Popen([FFMPEG, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{2 * w}x{h}",
                                "-r", str(fps), "-i", "-", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", a.compare],
                               stdin=subprocess.PIPE)
    gain_s = 1.0
    for i, fr in enumerate(reader(a.src, w, h, fps, a.start, a.duration)):
        ts = int(i * 1000 / fps)
        img = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(fr))
        masks = seg.segment_for_video(img, ts).confidence_masks
        face = cv2.resize(masks[3].numpy_view(), (w, h))  # class 3 = face skin
        r = lmk.detect_for_video(img, ts)
        if r.face_landmarks:  # keep eyes, brows and lips exactly as they are
            pts = np.array([[p.x * w, p.y * h] for p in r.face_landmarks[0]], np.float32)
            keep = np.zeros((h, w), np.uint8)
            for idx in feats:
                if idx:
                    cv2.fillConvexPoly(keep, cv2.convexHull(pts[idx]).astype(np.int32), 255)
            keep = cv2.dilate(keep, np.ones((max(3, w // 200),) * 2, np.uint8))
            face = face * (1 - keep / 255.0)
        soft = cv2.GaussianBlur(face, (0, 0), max(4, w / 60))[..., None].astype(np.float32)
        f = fr.astype(np.float32) / 255
        lin = f ** 2.2
        luma = (0.2126 * lin[..., 0] + 0.7152 * lin[..., 1] + 0.0722 * lin[..., 2]) ** (1 / 2.2)
        sel = face > 0.5
        if lift and sel.sum() > 500:  # fill light: lift the face toward a target, smoothed over time so it never pumps
            g = float(np.clip(target / max(np.median(luma[sel]), 1e-3), 1.0, 1.0 + lift))
            gain_s = 0.92 * gain_s + 0.08 * g
            lin = lin * (1 + (gain_s - 1) * soft)
        f = np.clip(lin, 0, 1) ** (1 / 2.2)
        if shine and sel.sum() > 500:  # pull oily hot-spots back toward the skin tone
            hi = np.percentile(luma[sel], 97)
            hot = np.clip((luma - hi) / max(1 - hi, 1e-3), 0, 1)[..., None] * (face[..., None] > 0.5)
            local = cv2.GaussianBlur(f, (0, 0), max(3, w / 150))
            f = f * (1 - shine * hot) + local * (shine * hot)
        if skin_amt:  # smooth skin only, then put fine texture back so it doesn't look plastic
            smooth = cv2.bilateralFilter((f * 255).astype(np.uint8), 9, 30, 7).astype(np.float32) / 255
            detail = f - cv2.GaussianBlur(f, (0, 0), 1.2)
            m = (face[..., None] * skin_amt).astype(np.float32)
            f = f * (1 - m) + (smooth + 0.5 * detail) * m
        if sharpen:  # crisp everything except the smoothed skin
            blur = cv2.GaussianBlur(f, (0, 0), 1.0)
            f = f + sharpen * (f - blur) * (1 - face[..., None] * 0.8)
        res = np.clip(f * 255, 0, 255).astype(np.uint8)
        out.stdin.write(res.tobytes())
        if cmp:
            cmp.stdin.write(np.hstack([fr, res]).tobytes())
    for p in (out, cmp):
        if p:
            p.stdin.close()
            p.wait()
    print(f"wrote {a.out}" + (f" and {a.compare}" if cmp else ""))


if __name__ == "__main__":
    main()
