"""Clean the voice in a clip with DeepFilterNet, keeping lip sync. Standard library + FFmpeg + deep-filter.

    python clean_voice.py INPUT.(mp4|wav|m4a) OUT_DIR [--preset natural|strong|max] [--mux]

Writes OUT_DIR/NAME.before.wav (the raw voice, 48 kHz mono) and OUT_DIR/NAME.after.wav (cleaned) to compare by ear,
and with --mux also OUT_DIR/NAME.clean.mp4: the original picture with the cleaned voice.
Presets set how much noise may be removed: natural 32 dB, strong 50 dB + post-filter, max 100 dB + post-filter.
It never changes your voice: no pitch shift, no re-synthesis.

Paths: FFMPEG and DEEP_FILTER environment variables, else FVS_HOME/stack.json, else "ffmpeg" on PATH and
FVS_HOME/tools/deep-filter[.exe]. Needs only the standard library.
"""
import argparse
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

WIN = os.name == "nt"
HOME = Path(os.environ.get("FVS_HOME", Path.home() / "free-video-stack")).expanduser()
CFG = json.loads((HOME / "stack.json").read_text(encoding="utf-8")) if (HOME / "stack.json").exists() else {}
FFMPEG = os.environ.get("FFMPEG") or CFG.get("ffmpeg", "ffmpeg")
DEEP = os.environ.get("DEEP_FILTER") or CFG.get("deep_filter", str(HOME / "tools" / ("deep-filter.exe" if WIN else "deep-filter")))
PRESETS = {"natural": ["-a", "32"], "strong": ["-a", "50", "--pf"], "max": ["-a", "100", "--pf"]}


def ff(*args):
    subprocess.run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y", *args], check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("out_dir")
    ap.add_argument("--preset", default="natural", choices=list(PRESETS))
    ap.add_argument("--mux", action="store_true", help="also write the video with the cleaned voice")
    a = ap.parse_args()

    src, out = Path(a.input), Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    before, after = out / f"{src.stem}.before.wav", out / f"{src.stem}.after.wav"
    # DeepFilterNet wants 48 kHz and refuses 24-bit integer WAV: hand it 16-bit (see gotchas.md)
    ff("-i", str(src), "-map", "0:a:0", "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", str(before))
    tmp = Path(tempfile.mkdtemp(prefix="dfn_"))
    try:
        # quiet phone audio: cut rumble below 75 Hz and bring speech to a healthy level before denoising
        prep = tmp / "in" / before.name
        prep.parent.mkdir()
        ff("-i", str(before), "-af", "highpass=f=75,loudnorm=I=-20:TP=-2:LRA=11", "-ar", "48000",
           "-c:a", "pcm_s16le", str(prep))
        subprocess.run([DEEP, "-D", *PRESETS[a.preset], "-o", str(tmp / "out"), str(prep)], check=True)
        shutil.move(str(tmp / "out" / before.name), after)  # -D compensates the model delay, so sync is kept
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"before: {before}\nafter:  {after}")
    if a.mux:
        clean = out / f"{src.stem}.clean.mp4"
        ff("-i", str(src), "-i", str(after), "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(clean))
        print(f"video:  {clean}")


if __name__ == "__main__":
    main()
