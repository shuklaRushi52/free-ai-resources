"""Cut yourself out of a video with RobustVideoMatting, then blur, replace or put text behind you. No green screen.

    python matte.py IN.mp4 OUT.mp4 --bg blur [--blur 25]
    python matte.py IN.mp4 OUT.mp4 --bg room.jpg            # a photo (or a Blender render) behind you
    python matte.py IN.mp4 OUT.mp4 --bg blur --text "FREE"   # big text that sits behind you
    python matte.py IN.mp4 OUT.mp4 --bg keep --alpha-out alpha.mkv   # only save the matte (for plate.py)
Options: --start S --duration D (test a few seconds first), --variant resnet50|mobilenetv3, --cpu.

Run with the scene venv. Needs FVS_HOME/repos/RobustVideoMatting and FVS_HOME/models/rvm_<variant>.pth.
"""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).parent))
from fvs_io import path_of, probe, reader, writer  # noqa: E402

sys.path.insert(0, str(path_of("rvm_repo")))


def text_layer(w, h, text):
    from PIL import Image, ImageDraw, ImageFont
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    size = int(h * 0.22)
    for name in ("arialbd.ttf", "Arial Bold.ttf", "DejaVuSans-Bold.ttf", "Helvetica.ttc"):
        try:
            font = ImageFont.truetype(name, size)
            break
        except OSError:
            font = ImageFont.load_default()
    while d.textlength(text, font=font) > w * 0.9 and size > 20:
        size = int(size * 0.9)
        font = font.font_variant(size=size) if hasattr(font, "font_variant") else font
    tw = d.textlength(text, font=font)
    d.text(((w - tw) / 2, h * 0.18), text, font=font, fill=(255, 255, 255, 235))
    a = np.asarray(img).astype(np.float32) / 255
    return a[..., :3] * 255, a[..., 3:]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--bg", default="blur", help="blur | keep | path to an image")
    ap.add_argument("--blur", type=float, default=25)
    ap.add_argument("--text")
    ap.add_argument("--alpha-out")
    ap.add_argument("--variant", default="resnet50", choices=["resnet50", "mobilenetv3"])
    ap.add_argument("--start", type=float)
    ap.add_argument("--duration", type=float)
    ap.add_argument("--cpu", action="store_true")
    a = ap.parse_args()

    from model import MattingNetwork
    dev = "cpu" if a.cpu or not torch.cuda.is_available() else "cuda"
    w, h, fps = probe(a.src)
    net = MattingNetwork(a.variant).eval().to(dev)
    net.load_state_dict(torch.load(path_of("models") / f"rvm_{a.variant}.pth", map_location=dev))
    half = dev == "cuda"
    if half:
        net = net.half()
    ratio = min(1.0, 512 / max(w, h))  # RVM's advice: about 512 px on the long edge for the coarse pass

    bg_img = None
    if a.bg not in ("blur", "keep"):
        bg_img = cv2.cvtColor(cv2.imread(a.bg), cv2.COLOR_BGR2RGB)
        s = max(w / bg_img.shape[1], h / bg_img.shape[0])  # cover, then centre-crop
        bg_img = cv2.resize(bg_img, (int(bg_img.shape[1] * s + 1), int(bg_img.shape[0] * s + 1)), interpolation=cv2.INTER_AREA)
        y0, x0 = (bg_img.shape[0] - h) // 2, (bg_img.shape[1] - w) // 2
        bg_img = bg_img[y0:y0 + h, x0:x0 + w].astype(np.float32)
    txt = text_layer(w, h, a.text) if a.text else None

    out = None if a.bg == "keep" else writer(a.out, w, h, fps, a.src, a.start, a.duration)
    aw = writer(a.alpha_out, w, h, fps, None, None, None, gray=True) if a.alpha_out else None
    rec, n = [None] * 4, 0
    with torch.no_grad():
        for fr in reader(a.src, w, h, fps, a.start, a.duration):
            t = torch.from_numpy(fr).to(dev).permute(2, 0, 1)[None, None].float() / 255
            fgr, pha, *rec = net(t.half() if half else t, *rec, downsample_ratio=ratio)
            al = pha[0, 0, 0].float().clamp(0, 1).cpu().numpy()[..., None]
            if aw:
                aw.stdin.write((al[..., 0] * 255 + 0.5).astype(np.uint8).tobytes())
            if out:
                src = fr.astype(np.float32)
                if bg_img is not None:
                    bg = bg_img.copy()
                else:  # blur the room with the person masked out, so no halo of you smears into it
                    k = 0
                    room = 1 - al
                    num = cv2.GaussianBlur(src * room, (k, k), a.blur)
                    den = cv2.GaussianBlur(room, (k, k), a.blur)[..., None] + 1e-4
                    bg = num / den
                if txt is not None:
                    bg = bg * (1 - txt[1]) + txt[0] * txt[1]
                comp = src * al + bg * (1 - al)
                out.stdin.write(np.clip(comp, 0, 255).astype(np.uint8).tobytes())
            n += 1
    for p in (out, aw):
        if p:
            p.stdin.close()
            p.wait()
    print(json.dumps({"out": a.out if out else None, "alpha": a.alpha_out, "frames": n, "size": f"{w}x{h}", "device": dev}))


if __name__ == "__main__":
    main()
