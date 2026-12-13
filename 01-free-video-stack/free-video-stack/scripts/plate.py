"""Make a clean plate: your room with you (and anything you list) removed, filled by LaMa through IOPaint.

    python matte.py IN.mp4 unused.mp4 --bg keep --alpha-out alpha.mkv      # step 1: the matte
    python plate.py IN.mp4 alpha.mkv plate.png [--remove x,y,w,h ...] [--samples 60]

How it works: over ~60 frames from a locked-off camera, every pixel's median is taken only from frames where
you are not covering it. Pixels you covered the whole time, plus each --remove box (e.g. a messy shelf),
are filled with LaMa. Writes plate.png and plate.mask.png (what was filled). Phone must not move.
Run with the scene venv (IOPaint installed there; first run downloads big-lama, ~200 MB;
"iopaint_model_dir" in stack.json reuses a folder that already has it).
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from fvs_io import cfg_get, probe, reader  # noqa: E402

IOPAINT = shutil.which("iopaint") or str(Path(sys.executable).with_name("iopaint.exe" if os.name == "nt" else "iopaint"))


def lama(img_rgb, mask, device):
    tmp = Path(tempfile.mkdtemp(prefix="lama_"))
    try:
        cv2.imwrite(str(tmp / "img.png"), cv2.cvtColor(img_rgb, cv2.COLOR_RGB2BGR))
        cv2.imwrite(str(tmp / "mask.png"), mask)
        subprocess.run([IOPAINT, "run", "--model=lama", f"--device={device}", f"--image={tmp / 'img.png'}",
                        f"--mask={tmp / 'mask.png'}", f"--output={tmp / 'out'}"]
                       + ([f"--model-dir={cfg_get('iopaint_model_dir')}"] if cfg_get("iopaint_model_dir") else []),
                       check=True)
        return cv2.cvtColor(cv2.imread(str(tmp / "out" / "img.png")), cv2.COLOR_BGR2RGB)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("alpha")
    ap.add_argument("out")
    ap.add_argument("--remove", nargs="*", default=[], help="boxes x,y,w,h in video pixels")
    ap.add_argument("--samples", type=int, default=60)
    ap.add_argument("--device", default="cuda", help="cuda | cpu | mps")
    a = ap.parse_args()

    w, h, fps = probe(a.src)
    frames = sum(1 for _ in reader(a.alpha, w, h, fps))  # alpha is small and lossless: cheap to count
    step = max(1, frames // a.samples)
    kern = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (max(5, w // 40) | 1,) * 2)
    imgs, valid = [], []
    for i, (fr, al) in enumerate(zip(reader(a.src, w, h, fps), reader(a.alpha, w, h, fps))):
        if i % step:
            continue
        person = cv2.dilate((al[..., 0] > 8).astype(np.uint8), kern)  # a margin so hair edges don't leak in
        imgs.append(fr)
        valid.append(person == 0)
    imgs, valid = np.stack(imgs), np.stack(valid)

    plate = np.zeros((h, w, 3), np.uint8)
    for r0 in range(0, h, 128):  # masked median, in strips to keep memory low
        blk = imgs[:, r0:r0 + 128].astype(np.uint16)
        vm = valid[:, r0:r0 + 128]
        blk[~vm] = 999  # covered samples sort to the end
        blk.sort(axis=0)
        cnt = vm.sum(axis=0)
        idx = np.maximum((cnt - 1) // 2, 0)[None, ..., None].repeat(3, axis=-1)
        med = np.take_along_axis(blk, idx, axis=0)[0]
        med[cnt == 0] = 0
        plate[r0:r0 + 128] = med.astype(np.uint8)

    hole = (~valid.any(axis=0)).astype(np.uint8) * 255
    for box in a.remove:
        x, y, bw, bh = (int(v) for v in box.split(","))
        hole[y:y + bh, x:x + bw] = 255
    hole = cv2.dilate(hole, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    if hole.any():
        plate = lama(plate, hole, a.device)
    cv2.imwrite(a.out, cv2.cvtColor(plate, cv2.COLOR_RGB2BGR))
    cv2.imwrite(str(Path(a.out).with_suffix(".mask.png")), hole)
    print(f"plate: {a.out}  ({len(imgs)} frames sampled, {100 * (hole > 0).mean():.1f}% filled by LaMa)")


if __name__ == "__main__":
    main()
