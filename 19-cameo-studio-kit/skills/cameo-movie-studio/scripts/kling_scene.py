"""One cameo scene with Kling 4.5 (image to video) on fal.ai: start picture + optional end picture.

  python kling_scene.py --start keyframes/k1.png [--end keyframes/k2.png] --prompt-file prompts/s1.txt \
                        --duration 6 [--res 1080p|480p] --out scenes/s1_raw.mp4 [--yes] [--resume ID]

Fix 2 (a guest who turns up as a stranger): Kling never sees a photo of the star. When someone walks IN, give an
       --end picture that already shows their real face, so Kling only fills in the walk between the two.
Fix 6 (frozen guests): when people only stand beside you, give ONLY --start. The same people in the same pose at
       both ends makes Kling hold them still like wax figures. This script refuses an end picture that is the
       same file as the start, and warns when the two look nearly identical. Then run motion_check.py.

In the prompt, call the start picture @image_1 and the end picture @image_2, describe people by their looks
(never by name), write your real light and the sounds, and add small living movements for every guest.

Price (fal list price, 22 Dec 2026): about $0.246 a second at 1080p, $0.066 at 480p (a cheap draft). The script
prints the price and stops unless you pass --yes, so nothing is spent by accident.
Writes <out> and <out>.fal.json. Exit 0 ok, 3 refused by a content checker, 2 other error, 4 waiting for --yes.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import falq  # noqa: E402

EP = "kling/v4.5-preview/image-to-video"
RATE = {"1080p": 0.246, "480p": 0.066}


def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest() if not str(p).startswith("http") else str(p)


def near_identical(a, b):
    """True when two local pictures are almost the same (mean abs difference on a small grey copy < 4/255)."""
    try:
        import cv2
        import numpy as np
    except ImportError:
        return False
    ia, ib = cv2.imread(str(a), cv2.IMREAD_GRAYSCALE), cv2.imread(str(b), cv2.IMREAD_GRAYSCALE)
    if ia is None or ib is None:
        return False
    ia, ib = cv2.resize(ia, (96, 170)), cv2.resize(ib, (96, 170))
    return float(np.abs(ia.astype(float) - ib.astype(float)).mean()) < 4.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", required=True)
    ap.add_argument("--end")
    ap.add_argument("--prompt-file", required=True)
    ap.add_argument("--duration", type=int, default=6)
    ap.add_argument("--res", default="1080p", choices=RATE)
    ap.add_argument("--out", required=True)
    ap.add_argument("--yes", action="store_true", help="you saw the price and want to spend it")
    ap.add_argument("--resume", help="request id of a job already submitted: poll it, don't pay again")
    a = ap.parse_args()

    if not 3 <= a.duration <= 45:
        falq.die("Kling 4.5 makes 3-45 s; 5-8 s per scene works best (6 is the default)")
    prompt = Path(a.prompt_file).read_text(encoding="utf-8").strip()
    if a.end and "@image_2" not in prompt:
        falq.die("with an end picture, the prompt must say where it ends: '... exactly as in @image_2'")
    if a.end and digest(a.start) == digest(a.end):
        falq.die("start and end are the same picture: Kling will freeze everyone (fix 6). Give only --start for "
                 "a 'standing beside' moment and ask for small living movements in the prompt.")
    warn = None
    if a.end and not str(a.start).startswith("http") and not str(a.end).startswith("http") \
            and near_identical(a.start, a.end):
        warn = "start and end pictures are nearly identical: expect frozen guests (fix 6). Consider --start only."
    usd = round(RATE[a.res] * a.duration, 2)
    if not a.yes and not a.resume:
        print(json.dumps({"price_usd": usd, "seconds": a.duration, "res": a.res, "warning": warn,
                          "next": "run again with --yes to make it"}))
        sys.exit(4)
    key = falq.fal_key()
    ups = [] if a.resume else [falq.upload(a.start, key)] + ([falq.upload(a.end, key)] if a.end else [])
    payload = {"prompt": prompt, "duration": a.duration, "resolution": a.res}
    if ups:
        payload["start_image_url"] = ups[0][0]
    if len(ups) > 1:
        payload["end_image_url"] = ups[1][0]
    status, res, rid = falq.run(EP, payload, key, resume=a.resume)
    for u, mine in ups:
        if mine:
            falq.delete(u, key)
    out = Path(a.out)
    rec = {"endpoint": EP, "start": a.start, "end": a.end, "duration": a.duration, "res": a.res, "est_usd": usd,
           "request_id": rid, "status": status, "warning": warn, "prompt": prompt}
    if status == "ok":
        url = (res.get("video") or {}).get("url")
        if not url or not falq.download(url, out):
            rec["status"] = "download_failed"
        else:
            rec["output"] = str(out)
    else:
        rec["error"] = res if isinstance(res, str) else json.dumps(res)[:800]
    Path(str(out) + ".fal.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in rec.items() if k != "prompt"}))
    sys.exit(0 if rec["status"] == "ok" else 3 if status == "blocked" else 2)


if __name__ == "__main__":
    main()
