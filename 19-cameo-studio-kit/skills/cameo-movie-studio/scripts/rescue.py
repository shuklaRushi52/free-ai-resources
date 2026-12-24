"""Fix 5 (the high-five that missed): keep the clip up to the last good moment, remake only the rest.

Remaking the whole clip costs full price and can miss again. Instead:

  1. python rescue.py sheet scenes/s2_raw.mp4 --out review/s2-sheet.jpg [--from 2.0] [--to 6.0] [--every 2]
       a numbered contact sheet, so you can find the last good frame (hands still moving toward each other,
       nothing melted yet).
  2. python rescue.py cut scenes/s2_raw.mp4 --frame 71 --out-dir scenes/s2_rescue
       writes keep.mp4 (frames 0..71 with their sound) and start.png (frame 71, full quality).
  3. Make the new part with kling_scene.py: --start scenes/s2_rescue/start.png, an --end picture with the palms
     together (an image edit of start.png), a prompt that starts mid-movement ("their raised hands are already
     close; they finish the high-five with a clear clap ..."), and a short --duration (4-6 s).
  4. python rescue.py join scenes/s2_rescue/keep.mp4 scenes/s2_fix_raw.mp4 --out scenes/s2_fixed.mp4
       the new clip's first frame repeats start.png, so it is dropped; both parts are brought to the same size
       and frame rate, and the sound runs on. You can't see the join, because the new clip starts exactly where
       the old one stopped.

Needs ffmpeg on PATH (or FFMPEG); `sheet` also needs opencv-python and numpy.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

FF = os.environ.get("FFMPEG") or shutil.which("ffmpeg") or "ffmpeg"


def sh(args):
    r = subprocess.run([str(x) for x in args], capture_output=True, text=True)
    if r.returncode:
        sys.exit(json.dumps({"error": r.stderr[-800:]}))
    return r.stderr


def probe(src):
    txt = subprocess.run([FF, "-hide_banner", "-i", str(src), "-map", "0:v:0", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    w, h = map(int, re.search(r"Video:.*?, (\d{2,5})x(\d{2,5})", txt).groups())
    fps = float(re.search(r"([\d.]+) fps", txt).group(1))
    n = int(re.findall(r"frame=\s*(\d+)", txt)[-1])
    return {"w": w, "h": h, "fps": fps, "frames": n, "audio": "Audio:" in txt}


def cmd_sheet(a):
    import cv2  # pip install opencv-python numpy
    import numpy as np
    m = probe(a.src)
    f0 = int(a.start * m["fps"])
    f1 = int(a.end * m["fps"]) if a.end else m["frames"]
    tw = 216 if m["h"] > m["w"] else 320
    th = int(tw * m["h"] / m["w"])
    p = subprocess.Popen([FF, "-v", "error", "-i", a.src, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                         stdout=subprocess.PIPE)
    size, tiles, k = m["w"] * m["h"] * 3, [], 0
    while True:
        b = p.stdout.read(size)
        if len(b) < size:
            break
        if f0 <= k < f1 and (k - f0) % a.every == 0:
            t = cv2.resize(np.frombuffer(b, np.uint8).reshape(m["h"], m["w"], 3), (tw, th))
            cv2.putText(t, str(k), (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 3)
            cv2.putText(t, str(k), (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 1)
            tiles.append(t)
        k += 1
    p.wait()
    if not tiles:
        sys.exit(json.dumps({"error": "no frames in that range"}))
    while len(tiles) % 10:
        tiles.append(np.zeros_like(tiles[0]))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(a.out, np.vstack([np.hstack(tiles[r:r + 10]) for r in range(0, len(tiles), 10)]))
    print(json.dumps({"sheet": a.out, "note": "each tile shows its frame number in the clip; pass the last good "
                      "one to: rescue.py cut --frame N"}))


def cmd_cut(a):
    m = probe(a.src)
    k = a.frame
    if not 1 <= k < m["frames"]:
        sys.exit(json.dumps({"error": f"--frame must be 1..{m['frames'] - 1}"}))
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    sh([FF, "-v", "error", "-y", "-i", a.src, "-vf", f"select='eq(n\\,{k})'", "-frames:v", "1",
        "-fps_mode", "passthrough", out / "start.png"])
    t = (k + 1) / m["fps"]
    args = [FF, "-v", "error", "-y", "-i", a.src, "-vf", f"trim=end_frame={k + 1},setpts=PTS-STARTPTS"]
    if m["audio"]:
        args += ["-af", f"atrim=end={t:.4f},asetpts=PTS-STARTPTS", "-c:a", "aac", "-b:a", "192k"]
    else:
        args += ["-an"]
    sh(args + ["-c:v", "libx264", "-crf", "12", "-preset", "slow", "-pix_fmt", "yuv420p", out / "keep.mp4"])
    print(json.dumps({"keep": str(out / "keep.mp4"), "start": str(out / "start.png"), "kept_frames": k + 1,
                      "kept_seconds": round(t, 3)}))


def cmd_join(a):
    m1, m2 = probe(a.keep), probe(a.new)
    W, H, fps = m1["w"], m1["h"], m1["fps"]
    scale = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={fps},setsar=1"
    a1 = "[0:a]aresample=48000,aformat=channel_layouts=stereo[a0];" if m1["audio"] else \
        f"anullsrc=r=48000:cl=stereo,atrim=duration={m1['frames'] / fps:.4f}[a0];"
    t_skip = 1 / m2["fps"]
    a2 = (f"[1:a]atrim=start={t_skip:.4f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo[a1];"
          if m2["audio"] else f"anullsrc=r=48000:cl=stereo,atrim=duration={(m2['frames'] - 1) / m2['fps']:.4f}[a1];")
    fc = (f"[0:v]{scale},setpts=PTS-STARTPTS[v0];[1:v]trim=start_frame=1,setpts=PTS-STARTPTS,{scale}[v1];"
          f"{a1}{a2}[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]")
    sh([FF, "-v", "error", "-y", "-i", a.keep, "-i", a.new, "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart", a.out])
    m = probe(a.out)
    print(json.dumps({"out": a.out, "frames": m["frames"], "seconds": round(m["frames"] / m["fps"], 2),
                      "join_at_s": round(m1["frames"] / fps, 3)}))


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("sheet")
    s.add_argument("src")
    s.add_argument("--out", required=True)
    s.add_argument("--from", dest="start", type=float, default=0.0)
    s.add_argument("--to", dest="end", type=float)
    s.add_argument("--every", type=int, default=2)
    s = sp.add_parser("cut")
    s.add_argument("src")
    s.add_argument("--frame", type=int, required=True, help="the last good frame (0-based)")
    s.add_argument("--out-dir", required=True)
    s = sp.add_parser("join")
    s.add_argument("keep")
    s.add_argument("new")
    s.add_argument("--out", required=True)
    a = ap.parse_args()
    {"sheet": cmd_sheet, "cut": cmd_cut, "join": cmd_join}[a.cmd](a)


if __name__ == "__main__":
    main()
