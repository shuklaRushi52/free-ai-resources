"""Apply an approved cut list: keep only the keep_segments, with tiny audio fades so cuts don't click.

    python apply_cuts.py INPUT.mp4 NAME.cutlist.json OUT.mp4 [--voice CLEAN.wav] [--fps 30]

--voice swaps in a cleaned voice track (same length as INPUT, e.g. from DeepFilterNet).
Needs only Python and FFmpeg on PATH (or FFMPEG=/path/to/ffmpeg).
"""
import argparse
import json
import os
import subprocess

_HOME = os.path.expanduser(os.environ.get("FVS_HOME", "~/free-video-stack"))
_CFG = os.path.join(_HOME, "stack.json")
FFMPEG = os.environ.get("FFMPEG") or (json.load(open(_CFG)).get("ffmpeg", "ffmpeg") if os.path.exists(_CFG) else "ffmpeg")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("cutlist")
    ap.add_argument("out")
    ap.add_argument("--voice")
    ap.add_argument("--fps", type=float, default=30)
    a = ap.parse_args()

    keeps = json.load(open(a.cutlist, encoding="utf-8"))["keep_segments"]
    snap = lambda t: round(round(t * a.fps) / a.fps, 4)  # cut on whole frames so picture and sound stay in sync
    ain = 1 if a.voice else 0
    parts, chain = [], ""
    for i, (s, e) in enumerate(keeps):
        s, e = snap(s), snap(e)
        d, f = e - s, 0.012
        parts.append(f"[0:v]trim={s}:{e},setpts=PTS-STARTPTS[v{i}]")
        parts.append(f"[{ain}:a]atrim={s}:{e},asetpts=PTS-STARTPTS,afade=t=in:d={f},"
                     f"afade=t=out:st={max(d - f, 0):.4f}:d={f}[a{i}]")
        chain += f"[v{i}][a{i}]"
    parts.append(f"{chain}concat=n={len(keeps)}:v=1:a=1[vc][a]")
    parts.append(f"[vc]fps={a.fps:g}[v]")  # constant frame rate for editors and players
    cmd = [FFMPEG, "-hide_banner", "-y", "-i", a.input] + (["-i", a.voice] if a.voice else [])
    cmd += ["-filter_complex", ";".join(parts), "-map", "[v]", "-map", "[a]",
            "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.out]
    subprocess.run(cmd, check=True)
    print(f"wrote {a.out}: {len(keeps)} segments, {sum(snap(e) - snap(s) for s, e in keeps):.1f} s")


if __name__ == "__main__":
    main()
