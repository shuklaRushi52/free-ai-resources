"""Put the user's exact face back into a keyframe that an image model redrew.

Image edits (Qwen-Image-Edit, Nano Banana, GPT Image) often redraw the user's face slightly: warmer, sharper, a bit
off. This finds the face in both pictures with MediaPipe landmarks, aligns the source face onto the target with a
similarity transform (scale + rotation + shift, so it works when the framing changed), matches its colour to the
target's light, and blends only the face oval (forehead to chin), so the target's hair and background stay.

Fix 3 ("me, but my cousin"): run it after EVERY image edit. Needs: pip install mediapipe opencv-python numpy
(the face model downloads itself on first use, see models.py):
  python facepaste.py \
      --src  user_face_photo.jpg   --dst keyframe.png  --out keyframe_fixed.png \
      [--src-face largest|left|right|x,y] [--dst-face largest|left|right|x,y] [--color 0.6] [--debug dbg.jpg]

--src-face / --dst-face pick which face to use when there are several (a celebrity, a mask). "x,y" = the face
nearest that point (0-1 of width/height). Default: src largest; dst nearest the src face's relative position.
Prints JSON: faces found, scale, the mean landmark error after alignment (px).

How to read the result: align_err_px under about 4 = a clean fit. Around 6 or more, the edit changed the shape of
your head, and the pasted face can spill onto the person beside you: don't force it, make the picture again or use
it without the paste. On a face lit by two colours (blue from one side, warm from the other), lower --color to 0.3.
"""
import argparse
import json
import sys

import os

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from models import model_path  # noqa: E402

MODEL = None  # resolved on first use
# stable points for the transform: eye corners, nose bridge/tip, mouth corners, chin, forehead
ALIGN = [33, 133, 362, 263, 168, 1, 61, 291, 152, 10, 234, 454]
FACE_OVAL = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 148,
             176, 149, 150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109]


def landmarks(rgb):
    global MODEL
    MODEL = MODEL or model_path("face_landmarker.task")
    import mediapipe as mp
    from mediapipe.tasks import python as mpt
    from mediapipe.tasks.python import vision
    opts = vision.FaceLandmarkerOptions(base_options=mpt.BaseOptions(model_asset_path=MODEL), num_faces=6,
                                        min_face_detection_confidence=0.3, min_face_presence_confidence=0.3)
    with vision.FaceLandmarker.create_from_options(opts) as lm:
        res = lm.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb)))
    h, w = rgb.shape[:2]
    return [np.array([[p.x * w, p.y * h] for p in f], np.float32) for f in res.face_landmarks]


def pick(faces, how, shape, near=None):
    h, w = shape[:2]
    if not faces:
        return None
    centers = [f[ALIGN].mean(0) for f in faces]
    sizes = [np.ptp(f[:, 0]) * np.ptp(f[:, 1]) for f in faces]
    if how == "largest" or (how is None and near is None):
        return faces[int(np.argmax(sizes))]
    if how == "left":
        return faces[int(np.argmin([c[0] for c in centers]))]
    if how == "right":
        return faces[int(np.argmax([c[0] for c in centers]))]
    if how and "," in how:
        near = np.array([float(v) for v in how.split(",")]) * [w, h]
    return faces[int(np.argmin([np.linalg.norm(c - near) for c in centers]))]


def color_match(src, dst, mask, amount):
    """Shift src's Lab mean/std inside the mask toward dst's, by `amount` (0 = keep src, 1 = full match)."""
    s = cv2.cvtColor(src, cv2.COLOR_RGB2LAB).astype(np.float32)
    d = cv2.cvtColor(dst, cv2.COLOR_RGB2LAB).astype(np.float32)
    m = mask > 0.5
    out = s.copy()
    for c in range(3):
        ms, ss = s[..., c][m].mean(), s[..., c][m].std() + 1e-3
        md, sd = d[..., c][m].mean(), d[..., c][m].std() + 1e-3
        full = (s[..., c] - ms) * (sd / ss) + md
        out[..., c] = s[..., c] * (1 - amount) + full * amount
    return cv2.cvtColor(out.clip(0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--src", required=True); p.add_argument("--dst", required=True); p.add_argument("--out", required=True)
    p.add_argument("--src-face"); p.add_argument("--dst-face")
    p.add_argument("--color", type=float, default=0.6, help="how far to match the target's face light (0-1)")
    p.add_argument("--grow", type=float, default=1.04, help="scale the face oval mask around its centre")
    p.add_argument("--feather", type=float, default=0.035, help="mask feather, fraction of face width")
    p.add_argument("--debug")
    a = p.parse_args()

    src = cv2.cvtColor(cv2.imread(a.src), cv2.COLOR_BGR2RGB)
    dst = cv2.cvtColor(cv2.imread(a.dst), cv2.COLOR_BGR2RGB)
    fs, fd = landmarks(src), landmarks(dst)
    s = pick(fs, a.src_face or "largest", src.shape)
    if s is None or not fd:
        sys.exit(json.dumps({"error": "no face found", "src_faces": len(fs), "dst_faces": len(fd)}))
    rel = s[ALIGN].mean(0) / [src.shape[1], src.shape[0]]
    d = pick(fd, a.dst_face, dst.shape, near=rel * [dst.shape[1], dst.shape[0]])

    M, _ = cv2.estimateAffinePartial2D(s[ALIGN], d[ALIGN], method=cv2.LMEDS)
    H, W = dst.shape[:2]
    warped = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    s_on_d = np.hstack([s, np.ones((len(s), 1), np.float32)]) @ M.T
    err = float(np.linalg.norm(s_on_d[ALIGN] - d[ALIGN], axis=1).mean())

    # mask: the destination face oval (the target's own head shape), slightly grown, feathered
    oval = d[FACE_OVAL]
    c = oval.mean(0)
    oval = (oval - c) * a.grow + c
    mask = np.zeros((H, W), np.float32)
    cv2.fillConvexPoly(mask, oval.astype(np.int32), 1.0)
    fw = np.ptp(oval[:, 0])
    k = max(1.0, fw * a.feather)
    mask = cv2.erode(mask, np.ones((int(k) | 1, int(k) | 1), np.uint8))
    mask = cv2.GaussianBlur(mask, (0, 0), k)

    warped = color_match(warped, dst, mask, a.color)
    out = dst.astype(np.float32) * (1 - mask[..., None]) + warped.astype(np.float32) * mask[..., None]
    cv2.imwrite(a.out, cv2.cvtColor(out.clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
    if a.debug:
        x0, y0 = np.maximum(oval.min(0) - fw * 0.4, 0).astype(int)
        x1, y1 = np.minimum(oval.max(0) + fw * 0.4, [W, H]).astype(int)
        tile = lambda im: cv2.resize(im[y0:y1, x0:x1], (360, int(360 * (y1 - y0) / max(1, x1 - x0))))
        cv2.imwrite(a.debug, cv2.cvtColor(np.hstack([tile(dst), tile(out.clip(0, 255).astype(np.uint8))]), cv2.COLOR_RGB2BGR))
    print(json.dumps({"src_faces": len(fs), "dst_faces": len(fd), "scale": round(float(np.sqrt(abs(np.linalg.det(M[:, :2])))), 3),
                      "align_err_px": round(err, 1), "out": a.out}))


if __name__ == "__main__":
    main()
