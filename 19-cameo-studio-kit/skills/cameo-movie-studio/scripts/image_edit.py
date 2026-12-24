"""Edit a photo on fal.ai: change the room (fix 1), add a star, remove someone, make an end frame (fix 2).

  python image_edit.py --images me.jpg [star.jpg ...] --prompt-file p.txt --out keyframes/k1.png
                       [--engine gpt-image-2|nano-banana|qwen] [--versions 2] [--aspect 9:16] [--quality medium]

--images   the first picture is the one being edited (your photo or the last keyframe); the rest are references
           (a star's real photo). Local files or https links (for example an upload.wikimedia.org JPEG).
--versions how many versions to make (1-4). Make 2 and look at both: the best one is not always the obvious one.
--engine   gpt-image-2 (default, best at keeping a real person unchanged), nano-banana (cheapest, flat $0.04),
           qwen (Qwen-Image-Edit 2511; use it when another engine refuses a character).
Writes <out>, or <out>_v1.png, <out>_v2.png ... for several versions, plus <out>.json with the request and the
price class. Exit 0 ok, 3 refused by a content checker (switch engine, don't reword), 2 other error.
After this, ALWAYS run facepaste.py so your real face is back in the picture (fix 3).
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import falq  # noqa: E402

ENGINES = {
    "gpt-image-2": "openai/gpt-image-2/edit",
    "nano-banana": "fal-ai/nano-banana/edit",
    "qwen": "fal-ai/qwen-image-edit-2511",
}
PRICE_NOTE = {
    "gpt-image-2": "billed by image tokens; medium quality is cheaper than high (fal shows the exact charge)",
    "nano-banana": "$0.0398 per image",
    "qwen": "$0.03 per megapixel (about $0.04 for a 864x1536 picture)",
}
QWEN_SIZE = {"9:16": {"width": 864, "height": 1536}, "16:9": {"width": 1536, "height": 864},
             "1:1": {"width": 1024, "height": 1024}}
GPT_SIZE = {"9:16": {"width": 1024, "height": 1536}, "16:9": {"width": 1536, "height": 1024},
            "1:1": {"width": 1024, "height": 1024}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--images", nargs="+", required=True)
    ap.add_argument("--prompt-file", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--engine", default="gpt-image-2", choices=ENGINES)
    ap.add_argument("--versions", type=int, default=2)
    ap.add_argument("--aspect", default="9:16", choices=["9:16", "16:9", "1:1", "auto"])
    ap.add_argument("--quality", default="medium", choices=["low", "medium", "high"], help="gpt-image-2 only")
    ap.add_argument("--resume", help="request id of a job already submitted: fetch it, don't pay again")
    a = ap.parse_args()

    prompt = Path(a.prompt_file).read_text(encoding="utf-8").strip()
    if len(prompt) < 20:
        falq.die("the prompt is too short; use a template from guest-list-prompts.md")
    n = max(1, min(4, a.versions))
    key = falq.fal_key()
    ups = [] if a.resume else [falq.upload(p, key) for p in a.images]
    urls = [u for u, _ in ups]
    if a.engine == "gpt-image-2":
        payload = {"prompt": prompt, "image_urls": urls, "num_images": n, "quality": a.quality,
                   "output_format": "png", "image_size": GPT_SIZE.get(a.aspect, "auto")}
    elif a.engine == "nano-banana":
        payload = {"prompt": prompt, "image_urls": urls, "num_images": n, "output_format": "png",
                   "aspect_ratio": "auto" if a.aspect == "auto" else a.aspect}
    else:
        payload = {"prompt": prompt, "image_urls": urls, "num_images": n, "output_format": "png"}
        if a.aspect in QWEN_SIZE:
            payload["image_size"] = QWEN_SIZE[a.aspect]
    status, res, rid = falq.run(ENGINES[a.engine], payload, key, resume=a.resume)
    for u, mine in ups:
        if mine:
            falq.delete(u, key)
    out = Path(a.out)
    rec = {"engine": a.engine, "endpoint": ENGINES[a.engine], "images": a.images, "versions": n,
           "price": PRICE_NOTE[a.engine], "request_id": rid, "status": status, "prompt": prompt, "files": []}
    if status == "ok":
        imgs = res.get("images") or []
        for i, im in enumerate(imgs):
            dst = out if len(imgs) == 1 else out.with_name(f"{out.stem}_v{i + 1}{out.suffix or '.png'}")
            if falq.download(im["url"], dst):
                rec["files"].append(str(dst))
        if not rec["files"]:
            rec["status"] = "no_image"
    else:
        rec["error"] = res if isinstance(res, str) else json.dumps(res)[:800]
    Path(str(out) + ".json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
    print(json.dumps({k: rec[k] for k in ("status", "engine", "files", "price", "request_id")}))
    sys.exit(0 if rec["status"] == "ok" else 3 if status == "blocked" else 2)


if __name__ == "__main__":
    main()
