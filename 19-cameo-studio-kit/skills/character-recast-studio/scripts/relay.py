"""Fix 7, the relay: one take of you saying one long sentence, a different character for each part, your voice kept.

  1. python relay.py split take.mp4 --parts 5 --out-dir relay [--characters "Loki,Iron Man,..."]
         finds your pauses (ffmpeg silencedetect, trying a few loudness levels), splits in the middle of the N-1 best pauses so every part is at
         least 2 s, cuts each part with 0.4 s of handle on both sides (so the model sees the motion run in and out),
         and writes relay/relay.json + relay/partNN.mp4 + relay/partNN_24.mp4 (a 24 fps copy for the alignment).
         Check the printed parts against what you said; move a split with --at 5.36,8.58,... if one is off.
  2. For each part, run the recast (one character per part, one job each):
         python recast.py run --video relay/part01.mp4 --refs <pictures> --prompt-file relay/part01.txt --out relay/part01
     Preview the first handover (parts 1 and 2) before paying for the rest.
  3. python relay.py assemble relay/relay.json --out relay/relay_final.mp4
         aligns each part's raw.mp4 against its 24 fps copy (the models return 24 fps; aligning at 24 keeps repeats
         to 0-4 frames instead of one in five), trims the handles, joins the parts in order, lays your original take's
         sound under the whole sentence (unbroken, so the lips match) and evens the loudness to -14 LUFS.

Why the pauses matter: a cut in the middle of a word makes the handover look like a glitch. Standard library only;
ffmpeg on PATH (or FFMPEG).
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recast as rc  # noqa: E402

HANDLE = 0.4
MIN_PART = 2.0


def silences(src, noise, min_gap):
    err = subprocess.run([rc.FF, "-hide_banner", "-i", str(src), "-map", "0:a:0", "-af",
                          f"silencedetect=noise={noise}:d={min_gap}", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", err)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    return list(zip(starts, ends))


def speech_bounds(gaps, dur, min_run=0.4):
    """Where speech starts and ends: the first and last stretch of sound that lasts at least min_run seconds
    (a tap on the phone or a breath at the very end doesn't count)."""
    runs, t = [], 0.0
    for s, e in gaps:
        if s - t > 0:
            runs.append((t, s))
        t = max(t, e)
    if dur - t > 0:
        runs.append((t, dur))
    long_runs = [r for r in runs if r[1] - r[0] >= min_run] or runs or [(0.0, dur)]
    return long_runs[0][0], long_runs[-1][1]


def choose(gaps, first, last, n):
    """Pick n-1 inner pauses: longest first, skipping any that would leave a part shorter than MIN_PART."""
    inner = [(e - s, (s + e) / 2) for s, e in gaps if s > first + 0.2 and e < last - 0.2]
    picked = []
    for length, mid in sorted(inner, reverse=True):
        cand = sorted(picked + [mid])
        edges = [first] + cand + [last]
        if all(b - a >= MIN_PART for a, b in zip(edges, edges[1:])):
            picked = cand
        if len(picked) == n - 1:
            break
    return picked


def cmd_split(a):
    meta = rc.info(a.take)
    if not meta["audio"]:
        rc.die("the take has no sound; the relay is split at the pauses in your voice")
    tries = [(a.noise, a.min_gap)] if (a.noise or a.min_gap) else \
        [("-30dB", 0.15), ("-25dB", 0.15), ("-35dB", 0.12), ("-20dB", 0.15)]
    for noise, gap in tries:
        gaps = silences(a.take, noise or "-30dB", gap or 0.15)
        first, last = speech_bounds(gaps, meta["duration"])
        if a.speech:
            first, last = (float(x) for x in a.speech.split(","))
        splits = sorted(float(x) for x in a.at.split(",")) if a.at else choose(gaps, first, last, a.parts)
        if len(splits) == a.parts - 1:
            break
    if len(splits) != a.parts - 1:
        rc.die(f"found {len(splits)} usable pauses for {a.parts} parts (pauses: "
               f"{[[round(s, 2), round(e, 2)] for s, e in gaps]}). Pause longer between parts, or give the splits "
               f"with --at 5.4,8.6,... (seconds)")
    chars = [c.strip() for c in (a.characters or "").split(",") if c.strip()]
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    edges = [first] + splits + [last]
    parts = []
    for i, (s, e) in enumerate(zip(edges, edges[1:]), 1):
        c0, c1 = max(0.0, s - HANDLE), min(meta["duration"], e + HANDLE)
        clip, clip24 = out / f"part{i:02d}.mp4", out / f"part{i:02d}_24.mp4"
        rc.run_ff(["-ss", f"{c0:.3f}", "-i", str(a.take), "-t", f"{c1 - c0:.3f}", "-map", "0:v:0", "-map", "0:a?",
                   "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-pix_fmt", "yuv420p",
                   "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(clip)])
        rc.run_ff(["-i", str(clip), "-vf", "fps=24", "-c:v", "libx264", "-crf", "14", "-preset", "slow",
                   "-pix_fmt", "yuv420p", "-an", str(clip24)])
        parts.append({"n": i, "character": chars[i - 1] if i <= len(chars) else None, "start": round(s, 3),
                      "end": round(e, 3), "cut": [round(c0, 3), round(c1, 3)],
                      "handle_in": round(s - c0, 3), "handle_out": round(c1 - e, 3),
                      "clip": str(clip), "clip24": str(clip24), "run_dir": str(out / f"part{i:02d}")})
    rec = {"take": str(Path(a.take).resolve()), "handle": HANDLE, "speech": [round(first, 3), round(last, 3)],
           "silence_settings": [noise, gap],
           "pauses": [[round(s, 3), round(e, 3)] for s, e in gaps], "parts": parts}
    (out / "relay.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
    print(json.dumps({"relay": str(out / "relay.json"),
                      "parts": [[p["n"], p["start"], p["end"], round(p["end"] - p["start"], 2), p["character"]]
                                for p in parts]}))


def cmd_assemble(a):
    rec = json.loads(Path(a.relay).read_text(encoding="utf-8"))
    trimmed, report = [], []
    for p in rec["parts"]:
        d = Path(p["run_dir"])
        raw = d / "raw.mp4"
        if not raw.exists():
            rc.die(f"part {p['n']}: {raw} is missing; run recast.py run for this part first")
        al = d / "aligned24.mp4"
        res = rc.align(p["clip24"], raw, al)
        m = rc.info(al)
        t0, t1 = p["handle_in"], m["duration"] - p["handle_out"]
        tr = d / "trimmed.mp4"
        rc.run_ff(["-i", str(al), "-vf", f"trim=start={t0:.4f}:end={t1:.4f},setpts=PTS-STARTPTS", "-an",
                   "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-pix_fmt", "yuv420p", str(tr)])
        trimmed.append(str(tr))
        report.append({"n": p["n"], "character": p.get("character"), "lag_frames": res.get("residual_lag_frames"),
                       "warning": res.get("warning")})
    joined = Path(a.out).with_name(Path(a.out).stem + "_joined.mp4")
    first = rec["parts"][0]["start"]

    class J:  # the arguments recast.py join expects
        parts, audio_from, audio_start, out = trimmed, rec["take"], first, str(joined)
    rc.cmd_join(J)
    rc.run_ff(["-i", str(joined), "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac",
               "-b:a", "192k", "-movflags", "+faststart", a.out])
    joined.unlink(missing_ok=True)
    print(json.dumps({"out": a.out, "parts": report,
                      "next": "smooth each part to 60 fps BEFORE joining if you want 60 fps (never across a cut)"}))


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("split")
    s.add_argument("take")
    s.add_argument("--parts", type=int, required=True)
    s.add_argument("--out-dir", required=True)
    s.add_argument("--characters")
    s.add_argument("--min-gap", type=float, help="shortest pause to count, seconds (default: tries 0.12-0.15)")
    s.add_argument("--noise", help="what counts as silence, e.g. -30dB (default: tries -30, -25, -35, -20 dB)")
    s.add_argument("--speech", help="start,end of the sentence in seconds, if the automatic bounds are off")
    s.add_argument("--at", help="your own split times in seconds, comma-separated (overrides the pause finder)")
    s = sp.add_parser("assemble")
    s.add_argument("relay")
    s.add_argument("--out", required=True)
    a = ap.parse_args()
    {"split": cmd_split, "assemble": cmd_assemble}[a.cmd](a)


if __name__ == "__main__":
    main()
