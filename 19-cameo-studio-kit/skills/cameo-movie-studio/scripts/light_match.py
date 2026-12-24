"""Make an added character's light match the real person's light in a keyframe (fix 4, second half).

Fix 4 has two parts. First, ALWAYS describe your real light in the picture and video prompts ("soft, slightly cool
light from the front, one lamp, no studio lights"); usually that is enough. Second, when a guest still looks lit by
a lighting crew, this script grades ONLY the guest until their skin matches yours. Your face is never touched.

The image model tends to light an added star like a studio portrait: warmer, sharper and lit from above, while the
real person (a phone selfie) is soft, cooler and lit from the front. This grades only the added person so their face
matches the real person's face in the reference frame:

  * white balance (Lab a/b means of the face skin)
  * contrast (L standard deviation) and part of the brightness
  * light direction (top/bottom and left/right brightness ratios across the face)
  * softness (Gaussian blur until the Laplacian variance matches) plus matching grain

Usage (pip install mediapipe opencv-python numpy; the models download themselves on first use):
  python light_match.py --frame keyframes/kB.png --ref keyframes/kA-real.png --out keyframes/kB-lit.png \
      [--real-face left] [--debug review/light.jpg]

--frame  the edited keyframe with both people
--ref    the real, untouched frame of the person whose light is the target
--real-face  which face in --frame is the real person (left|right|middle|x,y; default left)
--guest      which other face to grade (default: the one farthest from the real person); run once per guest
Prints JSON with the before/after face stats.
"""
import argparse
import json
import os
import sys

import cv2
import mediapipe as mp
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from models import model_path  # noqa: E402

FACE_MODEL = model_path("face_landmarker.task")
SEG_MODEL = model_path("selfie_multiclass_256x256.tflite")


def faces(img):
    opts = mp.tasks.vision.FaceLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=FACE_MODEL), num_faces=4)
    with mp.tasks.vision.FaceLandmarker.create_from_options(opts) as lm:
        res = lm.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(img, cv2.COLOR_BGR2RGB)))
    h, w = img.shape[:2]
    out = [np.array([[p.x * w, p.y * h] for p in f], np.float32) for f in res.face_landmarks]
    return sorted(out, key=lambda p: p[:, 0].mean())  # left to right


_SEG = []


def person_mask(img):
    if not _SEG:  # one segmenter for the whole run: creating a second one crashes mediapipe 1.3.0
        opts = mp.tasks.vision.ImageSegmenterOptions(
            base_options=mp.tasks.BaseOptions(model_asset_path=SEG_MODEL), output_category_mask=True)
        _SEG.append(mp.tasks.vision.ImageSegmenter.create_from_options(opts))
    res = _SEG[0].segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(img, cv2.COLOR_BGR2RGB)))
    cat = np.squeeze(res.category_mask.numpy_view()).copy()  # a view into memory mediapipe frees later
    return cat  # 0 background, 1 hair, 2 body skin, 3 face skin, 4 clothes, 5 other


def hull_mask(shape, pts, grow=1.0):
    c = pts.mean(0)
    p = ((pts - c) * grow + c).astype(np.int32)
    m = np.zeros(shape[:2], np.float32)
    cv2.fillConvexPoly(m, cv2.convexHull(p), 1.0)
    return m


def stats(img, m, cat=None):
    """Light of a face: measured on face skin only (a beard or eyes would read as extra contrast)."""
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    sel = m > 0.5
    if cat is not None and (sel & (cat == 3)).sum() > 500:
        sel = sel & (cat == 3)
    L, a, b = lab[..., 0][sel], lab[..., 1][sel], lab[..., 2][sel]
    ys, xs = np.nonzero(sel)
    g = lab[..., 0]
    ymid, xmid = ys.mean(), xs.mean()
    top = g[sel & (np.arange(g.shape[0])[:, None] < ymid)].mean()
    bot = g[sel & (np.arange(g.shape[0])[:, None] >= ymid)].mean()
    lef = g[sel & (np.arange(g.shape[1])[None, :] < xmid)].mean()
    rig = g[sel & (np.arange(g.shape[1])[None, :] >= xmid)].mean()
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    gray = cv2.cvtColor(img[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY)
    face_w = x1 - x0
    sharp = cv2.Laplacian(cv2.resize(gray, (256, int(256 * gray.shape[0] / max(1, gray.shape[1])))),
                          cv2.CV_64F).var()  # measured at a fixed face width so sizes compare
    return {"L": float(L.mean()), "Lsd": float(L.std()), "a": float(a.mean()), "b": float(b.mean()),
            "tb": float(bot / max(top, 1)), "lr": float(rig / max(lef, 1)), "sharp": float(sharp),
            "box": [int(x0), int(y0), int(x1), int(y1)], "w": int(face_w)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frame", required=True)
    ap.add_argument("--ref", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--real-face", default="left",
                    help="which face in --frame is the real person: left | right | middle | x,y (0-1 of the frame)")
    ap.add_argument("--guest", help="which other face to grade: left | right | x,y (default: the one farthest from "
                                    "the real person). Two guests: run it twice, once per guest")
    ap.add_argument("--ab", type=float, default=0.35,
                    help="how far to move the face colour (0-1); kept low because skin tones differ between people")
    ap.add_argument("--lum", type=float, default=0.5, help="how far to move the brightness (0-1)")
    ap.add_argument("--debug")
    a = ap.parse_args()

    img = cv2.imread(a.frame)
    ref = cv2.imread(a.ref)
    rf = faces(ref)
    ff = faces(img)
    if not rf or len(ff) < 2:
        sys.exit(f"need 1 face in --ref and 2 in --frame (got {len(rf)} and {len(ff)})")
    H0, W0 = img.shape[:2]

    def pick_face(cands, how):
        if how == "left":
            return cands[0]
        if how == "right":
            return cands[-1]
        if how == "middle":
            return cands[len(cands) // 2]
        x, y = (float(v) for v in how.split(","))
        return min(cands, key=lambda f: float(np.linalg.norm(f.mean(0) - [x * W0, y * H0])))

    real = pick_face(ff, a.real_face)
    others = [f for f in ff if f is not real]
    other = pick_face(others, a.guest) if a.guest else \
        max(others, key=lambda f: abs(float(f.mean(0)[0]) - float(real.mean(0)[0])))

    cat_ref, cat = person_mask(ref), person_mask(img)
    s_ref = stats(ref, hull_mask(ref.shape, rf[0], 0.9), cat_ref)
    s_tgt = stats(img, hull_mask(img.shape, other, 0.9), cat)

    # the other person's region: person pixels closer to their face than to the real person's face, with the
    # distance to each face's edge measured in face widths (so a big head keeps all of its own hair)
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    hr, ho = hull_mask(img.shape, real), hull_mask(img.shape, other)
    wr = np.ptp(real[:, 0])
    wo = np.ptp(other[:, 0])
    dr = cv2.distanceTransform((1 - hr).astype(np.uint8), cv2.DIST_L2, 5) / wr
    do = cv2.distanceTransform((1 - ho).astype(np.uint8), cv2.DIST_L2, 5) / wo
    m = ((cat > 0) & (do < dr)).astype(np.float32)
    m = np.maximum(m, hull_mask(img.shape, other, 1.2))
    m *= 1 - cv2.dilate(hull_mask(img.shape, real, 1.2), np.ones((31, 31), np.uint8))
    fw = max(9, int(s_tgt["w"] * 0.08) | 1)
    m = cv2.GaussianBlur(m, (fw, fw), 0)

    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    L, A, B = lab[..., 0], lab[..., 1], lab[..., 2]
    # contrast + part of the brightness
    k = float(np.clip(s_ref["Lsd"] / max(s_tgt["Lsd"], 1e-3), 0.8, 1.0))  # soften a studio look, never flatten
    L2 = (L - s_tgt["L"]) * k + s_tgt["L"] + (s_ref["L"] - s_tgt["L"]) * a.lum
    # light direction across the other face: a smooth gain ramp so its bottom/top and right/left ratios match
    x0, y0, x1, y1 = s_tgt["box"]
    ty = np.clip((yy - y0) / max(1, y1 - y0), 0, 1)
    tx = np.clip((xx - x0) / max(1, x1 - x0), 0, 1)
    gy = float(np.clip(s_ref["tb"] / max(s_tgt["tb"], 1e-3), 0.85, 1.18))
    gx = float(np.clip(s_ref["lr"] / max(s_tgt["lr"], 1e-3), 0.85, 1.18))
    ramp = (1 + (gy - 1) * (ty - 0.5)) * (1 + (gx - 1) * (tx - 0.5))
    L2 = L2 * ramp
    # hair and beard stay as dark as they are: the light change fades out on dark pixels
    wL = np.clip((L - 60) / 60, 0, 1)
    L2 = L + (L2 - L) * wL
    A2 = A + (s_ref["a"] - s_tgt["a"]) * a.ab
    B2 = B + (s_ref["b"] - s_tgt["b"]) * a.ab
    graded = cv2.cvtColor(np.clip(np.dstack([L2, A2, B2]), 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)

    # softness: blur until the face's fine detail matches the real face, then the same grain
    best, sig = graded, 0.0
    for s in np.arange(0.4, 4.01, 0.2):
        bl = cv2.GaussianBlur(graded, (0, 0), s)
        if stats(bl, hull_mask(img.shape, other, 0.9), cat)["sharp"] <= s_ref["sharp"] * 1.1:
            best, sig = bl, float(s)
            break
    else:
        best, sig = cv2.GaussianBlur(graded, (0, 0), 4.0), 4.0
    if sig > 0:
        noise = np.random.default_rng(7).normal(0, 2.2, best.shape).astype(np.float32)
        best = np.clip(best.astype(np.float32) + noise, 0, 255).astype(np.uint8)

    out = (img.astype(np.float32) * (1 - m[..., None]) + best.astype(np.float32) * m[..., None]).astype(np.uint8)
    cv2.imwrite(a.out, out)
    sys.stdout.flush()
    s_after = stats(out, hull_mask(out.shape, other, 0.9), cat)
    if a.debug:
        vis = (np.dstack([m * 255] * 3)).astype(np.uint8)
        small = lambda x: cv2.resize(x, (360, int(360 * x.shape[0] / x.shape[1])))
        cv2.imwrite(a.debug, np.hstack([small(img), small(vis), small(out)]))
    keys = ("L", "Lsd", "a", "b", "tb", "lr", "sharp")
    print(json.dumps({"ref_face": {k: round(s_ref[k], 2) for k in keys},
                      "before": {k: round(s_tgt[k], 2) for k in keys},
                      "after": {k: round(s_after[k], 2) for k in keys}, "blur_sigma": sig, "out": a.out}))


if __name__ == "__main__":
    main()
