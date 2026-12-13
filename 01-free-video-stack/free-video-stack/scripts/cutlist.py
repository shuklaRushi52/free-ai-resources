"""Transcribe a recording with faster-whisper and PROPOSE a cut list. Nothing is cut.

    python cutlist.py INPUT.(mp4|wav|...) [--model small|medium] [--min-pause 1.0] [--keep-pause 0.35]
                      [--prompt "Claude, FFmpeg, Remotion"] [--device auto|cuda|cpu]

Writes next to INPUT: NAME.words.json (every word with start/end), NAME.srt, NAME.cutlist.json.
The cut list has three kinds of proposals, each with a reason and the words around it:
  pause   silence longer than --min-pause, shortened to --keep-pause
  retake  a sentence you started again: the earlier take is proposed for removal, the later one kept
  filler  um / uh / erm on their own
Review it, then apply it with apply_cuts.py.
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

FILLERS = {"um", "uh", "erm", "uhm", "hmm"}


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


def add_cuda_dlls():
    """Windows + NVIDIA: make the CUDA 12 cuBLAS/cuDNN DLLs findable (gotchas.md #1), from
    1) the nvidia-cublas-cu12 / nvidia-cudnn-cu12 pip packages in this venv, and
    2) "cuda_dll_dir" in FVS_HOME/stack.json (for example a PyTorch install's torch/lib folder)."""
    if os.name != "nt":
        return
    dirs = []
    for sp in sys.path:
        nv = Path(sp) / "nvidia"
        if nv.is_dir():
            dirs += [d for d in nv.glob("*/bin") if d.is_dir()]
    home = Path(os.environ.get("FVS_HOME", Path.home() / "free-video-stack")).expanduser()
    try:
        extra = json.loads((home / "stack.json").read_text(encoding="utf-8")).get("cuda_dll_dir")
    except (OSError, ValueError):
        extra = None
    if extra and Path(extra).is_dir():
        dirs.append(Path(extra))
    for d in dirs:
        os.environ["PATH"] = str(d) + os.pathsep + os.environ["PATH"]
        try:
            os.add_dll_directory(str(d))
        except OSError:
            pass


def load_model(name, device):
    from faster_whisper import WhisperModel
    if device in ("auto", "cuda"):
        try:
            return WhisperModel(name, device="cuda", compute_type="int8_float16"), "cuda"
        except Exception as e:  # no NVIDIA GPU or no CUDA runtime
            if device == "cuda":
                raise
            print(f"GPU not usable ({e.__class__.__name__}); using CPU.")
    return WhisperModel(name, device="cpu", compute_type="int8"), "cpu"


def transcribe(model, src, prompt):
    segs, info = model.transcribe(str(src), word_timestamps=True, vad_filter=False,
                                  condition_on_previous_text=False, initial_prompt=prompt)
    return list(segs), info  # the CUDA libraries load here, not when the model is created


def srt_time(t):
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h):02}:{int(m):02}:{s:06.3f}".replace(".", ",")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("--model", default="small")
    ap.add_argument("--device", default="auto")
    ap.add_argument("--min-pause", type=float, default=1.0)
    ap.add_argument("--keep-pause", type=float, default=0.35)
    ap.add_argument("--prompt", default=None, help="names and terms Whisper should spell right")
    a = ap.parse_args()

    src = Path(a.input)
    add_cuda_dlls()
    model, dev = load_model(a.model, a.device)
    try:
        segs, info = transcribe(model, src, a.prompt)
    except RuntimeError as e:  # e.g. "Library cublas64_12.dll is not found or cannot be loaded"
        if dev != "cuda" or a.device == "cuda":
            raise
        print(f"GPU run failed ({str(e)[:80]}); falling back to CPU. See reference/gotchas.md #1.")
        model, dev = load_model(a.model, "cpu")
        segs, info = transcribe(model, src, a.prompt)
    print(f"transcribed on {dev}")
    sentences, words = [], []
    for s in segs:
        ws = [{"w": w.word.strip(), "s": round(w.start, 2), "e": round(w.end, 2)} for w in (s.words or [])]
        words += ws
        if ws:
            sentences.append({"s": ws[0]["s"], "e": ws[-1]["e"], "text": s.text.strip(), "words": ws})
    dur = round(info.duration, 2)

    cuts = []
    # pauses: gaps between words, plus the head and tail of the file
    edges = [(0.0, words[0]["s"], "start")] if words else []
    edges += [(words[i]["e"], words[i + 1]["s"], "mid") for i in range(len(words) - 1)]
    if words:
        edges.append((words[-1]["e"], dur, "end"))
    for g0, g1, where in edges:
        if g1 - g0 >= a.min_pause:
            keep = 0.15 if where != "mid" else a.keep_pause
            c0 = g0 + (0 if where == "start" else keep / 2)
            c1 = g1 - (0 if where == "end" else keep / 2)
            cuts.append({"type": "pause", "cut": [round(c0, 2), round(c1, 2)],
                         "reason": f"{g1 - g0:.1f} s of silence ({where})"})
    # retakes: a later sentence that restarts with the same 3+ words, within 45 s
    for i, s in enumerate(sentences):
        head = [norm(w["w"]) for w in s["words"][:4] if norm(w["w"])]
        if len(head) < 3:
            continue
        for t in sentences[i + 1:]:
            if t["s"] - s["s"] > 45:
                break
            th = [norm(w["w"]) for w in t["words"][:4] if norm(w["w"])]
            if th[:3] == head[:3]:
                cuts.append({"type": "retake", "cut": [round(s["s"] - 0.05, 2), round(t["s"] - 0.1, 2)],
                             "reason": f'"{s["text"][:60]}" is said again at {t["s"]:.1f} s; keep the later take'})
                break
    # fillers
    for w in words:
        if norm(w["w"]) in FILLERS:
            cuts.append({"type": "filler", "cut": [w["s"], w["e"]], "reason": f'filler "{w["w"]}"'})

    cuts.sort(key=lambda c: c["cut"][0])
    merged = []
    for c in cuts:  # a retake swallows the pauses inside it
        if merged and c["cut"][0] <= merged[-1]["cut"][1]:
            merged[-1]["cut"][1] = max(merged[-1]["cut"][1], c["cut"][1])
            merged[-1]["reason"] += "; " + c["reason"]
            continue
        merged.append(c)
    keeps, t = [], 0.0
    for c in merged:
        if c["cut"][0] > t:
            keeps.append([round(t, 2), c["cut"][0]])
        t = c["cut"][1]
    if t < dur:
        keeps.append([round(t, 2), dur])

    base = src.with_suffix("")
    Path(f"{base}.words.json").write_text(json.dumps({"duration": dur, "sentences": sentences}, indent=1), encoding="utf-8")
    with open(f"{base}.srt", "w", encoding="utf-8") as f:
        for n, s in enumerate(sentences, 1):
            f.write(f"{n}\n{srt_time(s['s'])} --> {srt_time(s['e'])}\n{s['text']}\n\n")
    out = {"source": src.name, "duration": dur, "device": dev, "status": "proposed - nothing cut yet",
           "cuts": [dict(id=i + 1, **c) for i, c in enumerate(merged)], "keep_segments": keeps,
           "estimated_output_duration": round(sum(b - a for a, b in keeps), 2)}
    Path(f"{base}.cutlist.json").write_text(json.dumps(out, indent=1), encoding="utf-8")

    print(f"{src.name}: {dur:.1f} s -> about {out['estimated_output_duration']:.1f} s after {len(merged)} proposed cuts")
    for c in out["cuts"]:
        print(f"  #{c['id']:<3} {c['type']:<7} {c['cut'][0]:7.2f}-{c['cut'][1]:7.2f}  {c['reason']}")


if __name__ == "__main__":
    main()
