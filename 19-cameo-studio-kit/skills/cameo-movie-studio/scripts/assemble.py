"""Join cameo scenes into one movie: smooth 60 fps, invisible continuous joins, film cuts with transitions,
one even sound mix (scene sound + optional ambience bed + optional music, ducked under speech).

  python assemble.py movie.json [--only-prep] [--qa]      (pip install opencv-python numpy; ffmpeg on PATH or FFMPEG)

movie.json (the plan's "edit" part; paths relative to the movie folder):
{
  "format": "9:16",                       # or "16:9"
  "scenes": [
    {"id": "s1", "file": "scenes/s1_voiced.mp4", "in": 0.0, "out": null},
    {"id": "s2", "file": "scenes/s2.mp4", "join": "continuous"},      # same place, starts on s1's end keyframe
    {"id": "s3", "file": "scenes/s3_voiced.mp4", "join": "cut", "transition": "whip", "tdur": 0.35}
  ],
  "ambience": {"file": null, "gain_db": -26},          # optional bed under everything (room tone, city)
  "music": {"file": null, "start": 0, "at": 0, "rel_db": -11, "fade_in": 0.8, "fade_out": 1.5},  # null file = no music;
  # start = offset into the track, at = movie time the music comes in (e.g. when a star walks in)
          # level: measured, then set rel_db below the scenes' median loudness (tracks differ by 10+ dB);
          # "gain_db" instead forces a fixed gain. Ducked further under speech by a sidechain.
  "sfx": [{"file": "...wav", "at": 3.2, "gain_db": -6}],                  # optional extra hits, at = movie time
  "out": "movie.mp4"
}

Joins
  continuous  the next scene was generated from the previous scene's end keyframe (or its sharpest last frame), so
              the picture already lines up: drop its first frame, match its colour to where the last one ended
              (fading the correction out over 1.5 s), and dissolve 3 frames (50 ms) to hide any leftover jump.
  cut         a deliberate cut to a new place or time; transition = hard | whip | flash | dip | zoom | blur.
              whip = sideways slide smeared with motion blur, plus a whoosh. Scene sound crossfades over the transition.
Every scene is RIFE-smoothed to 60 fps on its own (interpolating across a cut would smear two shots together).
"""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

FF = os.environ.get("FFMPEG") or shutil.which("ffmpeg") or "ffmpeg"
PY_RIFE = os.environ.get("RIFE_PYTHON") or sys.executable  # a python that has rife-ncnn-vulkan-python, if any
HERE = Path(__file__).resolve().parent
WHOOSH = HERE.parent / "assets" / "whoosh.wav"  # made with ffmpeg on first use; swap in your own if you like


def ensure_whoosh():
    if not WHOOSH.exists():
        WHOOSH.parent.mkdir(parents=True, exist_ok=True)
        sh([FF, "-v", "error", "-y", "-f", "lavfi", "-i", "anoisesrc=d=0.45:color=pink:a=0.6:r=48000",
            "-af", "highpass=f=400,lowpass=f=5000,afade=t=in:d=0.22,afade=t=out:st=0.22:d=0.23", "-ac", "2", WHOOSH])
    return str(WHOOSH)
XFADE = {"whip": "slideleft", "flash": "fadewhite", "dip": "fadeblack", "zoom": "zoomin", "blur": "hblur",
         "continuous": "fade"}
CONT_FRAMES = 3


def sh(cmd, quiet=True):
    r = subprocess.run([str(c) for c in cmd], text=True, encoding="utf-8", errors="replace",
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if r.returncode != 0:
        print(r.stdout[-3000:])
        sys.exit(f"failed: {cmd[0]} {cmd[1] if len(cmd) > 1 else ''}")
    return r.stdout


def probe(path):
    info = sh([FF, "-hide_banner", "-i", path, "-map", "0:v:0", "-f", "null", "-"], quiet=True)
    n = int(re.findall(r"frame=\s*(\d+)", info)[-1])
    fps = float(re.search(r"(\d+(?:\.\d+)?) fps", info).group(1))
    w, h = map(int, re.search(r"Video:.*?(\d{3,5})x(\d{3,5})", info).groups())
    has_audio = "Audio:" in info
    return {"frames": n, "fps": fps, "w": w, "h": h, "audio": has_audio}


def read_frames(path, w, h, start=0, count=None):
    cmd = [FF, "-v", "error", "-i", path, "-vf", f"select='gte(n\\,{start})',scale={w}:{h}:flags=lanczos:force_original_aspect_ratio=increase,crop={w}:{h}",
           "-fps_mode", "passthrough"]
    if count:
        cmd += ["-frames:v", str(count)]
    cmd += ["-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=10 ** 8)
    sz = w * h * 3
    while True:
        b = p.stdout.read(sz)
        if len(b) < sz:
            break
        yield np.frombuffer(b, np.uint8).reshape(h, w, 3)
    p.wait()


def lab_stats(frames):
    lab = np.concatenate([cv2.cvtColor(f, cv2.COLOR_RGB2LAB).reshape(-1, 3).astype(np.float32)[::17] for f in frames])
    return lab.mean(0), lab.std(0) + 1e-3


def correct(frame, mu_s, sd_s, mu_t, sd_t, k):
    """Move frame's Lab stats from (mu_s, sd_s) toward (mu_t, sd_t) by k (0..1)."""
    if k <= 0.001:
        return frame
    lab = cv2.cvtColor(frame, cv2.COLOR_RGB2LAB).astype(np.float32)
    full = (lab - mu_s) * (sd_t / sd_s) + mu_t
    return cv2.cvtColor((lab * (1 - k) + full * k).clip(0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB)


def prep_scene(sc, i, prev, W, H, work):
    """Trim, scale to the canvas, colour-match a continuous join, RIFE to 60 fps. Returns the 60 fps file."""
    src = sc["path"]
    info = probe(src)
    fps = info["fps"]
    f_in = int(round(sc.get("in", 0) * fps))
    f_out = int(round(sc["out"] * fps)) if sc.get("out") else info["frames"]
    if sc.get("join") == "continuous" and i > 0:
        f_in += 1  # its first frame repeats the previous scene's last one
    n = f_out - f_in
    sc["_last"] = f_out - 1
    out60, aud, sigf = work / f"{sc['id']}_60.mp4", work / f"{sc['id']}.wav", work / f"{sc['id']}.sig"
    sig = json.dumps([str(src), os.path.getmtime(src), f_in, n, W, H, sc.get("join"),
                      prev and [prev["path"], os.path.getmtime(prev["path"]), prev["_last"]]])
    if out60.exists() and aud.exists() and sigf.exists() and sigf.read_text() == sig:
        sc["_v60"], sc["_wav"], sc["_dur"] = out60, aud, n / fps  # unchanged since the last run: reuse
        return sc
    mid = work / f"{sc['id']}_24.mkv"
    fix = None
    if sc.get("join") == "continuous" and prev is not None:
        tail = list(read_frames(prev["path"], W, H, start=max(0, prev["_last"] - 2), count=3))
        head = list(read_frames(src, W, H, start=f_in, count=3))
        fix = (*lab_stats(head), *lab_stats(tail))
    wr = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(fps), "-i", "-", "-c:v", "ffv1", "-level", "3", mid], stdin=subprocess.PIPE)
    ramp = int(1.5 * fps)
    for k, fr in enumerate(read_frames(src, W, H, start=f_in, count=n)):
        if fix is not None and k < ramp:
            fr = correct(fr, fix[0], fix[1], fix[2], fix[3], 1 - k / ramp)
        wr.stdin.write(np.ascontiguousarray(fr).tobytes())
    wr.stdin.close()
    wr.wait()
    # audio for exactly this span
    if info["audio"]:
        sh([FF, "-v", "error", "-y", "-ss", f"{f_in / fps:.4f}", "-t", f"{n / fps:.4f}", "-i", src, "-vn",
            "-ac", "2", "-ar", "48000", aud])
    else:
        sh([FF, "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", f"{n / fps:.4f}", aud])
    if fps >= 59:
        sh([FF, "-v", "error", "-y", "-i", mid, "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-pix_fmt",
            "yuv420p", out60])
    else:
        sh([PY_RIFE, HERE / "smooth60.py", mid, out60, "--no-audio"])
    mid.unlink(missing_ok=True)
    sigf.write_text(sig)
    sc["_v60"], sc["_wav"], sc["_dur"] = out60, aud, n / fps
    return sc


def loudness(wav):
    out = sh([FF, "-hide_banner", "-i", wav, "-af", "ebur128=framelog=quiet", "-f", "null", "-"])
    m = re.findall(r"I:\s+(-?\d+(?:\.\d+)?) LUFS", out)
    return float(m[-1]) if m else -40.0


def build(plan, root):
    W, H = (1080, 1920) if plan.get("format", "9:16") == "9:16" else (1920, 1080)
    work = root / "work_assemble"
    work.mkdir(exist_ok=True)
    scenes = plan["scenes"]
    prev = None
    for i, sc in enumerate(scenes):
        sc["path"] = str(root / sc["file"])
        prev = prep_scene(sc, i, prev, W, H, work)
        print(f"scene {sc['id']}: {sc['_dur']:.2f}s ready", flush=True)

    # even out scene loudness toward the median (±6 dB) before the joins
    lu = [loudness(sc["_wav"]) for sc in scenes]
    med = float(np.median([x for x in lu if x > -60] or [-23]))
    gains = [float(np.clip(med - x, -6, 6)) if x > -60 else 0.0 for x in lu]
    # a scene can pin its own level (e.g. a real clip whose sound must stay as recorded: "gain_db": 0)
    gains = [float(sc["gain_db"]) if "gain_db" in sc else g for sc, g in zip(scenes, gains)]

    # video + audio chains with offsets
    vin = "".join(f"[{i}:v]settb=AVTB,fps=60[v{i}];" for i in range(len(scenes)))
    ain = "".join(f"[{len(scenes) + i}:a]volume={g:.2f}dB[a{i}];" for i, g in enumerate(gains))
    chain_v, chain_a, t, cur_v, cur_a, cut_times, joins = "", "", scenes[0]["_dur"], "[v0]", "[a0]", [], []
    for i in range(1, len(scenes)):
        sc = scenes[i]
        kind = sc.get("join", "cut")
        tr = "continuous" if kind == "continuous" else sc.get("transition", "hard")
        td = CONT_FRAMES / 60 if kind == "continuous" else (0.0 if tr == "hard" else float(sc.get("tdur", 0.35)))
        if td <= 0:
            td = 1 / 60  # a 1-frame xfade is a clean hard cut and keeps one code path
            tr_x = "fade"
        else:
            tr_x = XFADE[tr]
        off = t - td
        blur = ""
        if kind != "continuous" and tr == "whip":  # a whip pan: the slide is smeared sideways, hardest mid-move
            blur = (f",avgblur=sizeX=18:sizeY=1:enable='between(t,{off:.4f},{off + td:.4f})'"
                    f",avgblur=sizeX=45:sizeY=1:enable='between(t,{off + td * 0.25:.4f},{off + td * 0.75:.4f})'")
        chain_v += f"{cur_v}[v{i}]xfade=transition={tr_x}:duration={td:.4f}:offset={off:.4f}{blur}[vx{i}];"
        # the sound crossfade must be exactly as long as the picture's, or sound and picture drift apart
        chain_a += f"{cur_a}[a{i}]acrossfade=d={td:.4f}:c1=tri:c2=tri[ax{i}];"
        cur_v, cur_a = f"[vx{i}]", f"[ax{i}]"
        joins.append(off + td / 2)
        t = off + sc["_dur"]
        if kind != "continuous" and tr == "whip":
            cut_times.append(off)
    total = t
    end = plan.get("ending") or {}
    efo = float(end.get("fade_out", 0))
    if efo > 0:  # the ending's dip to black (picture), the sound fades with it after the mix
        chain_v += f"{cur_v}fade=t=out:st={total - efo:.4f}:d={efo:.4f}[vend];"
        cur_v = "[vend]"
    inputs = [*[sc["_v60"] for sc in scenes], *[sc["_wav"] for sc in scenes]]
    idx = len(inputs)
    fc = vin + ain + chain_v + chain_a
    fc += f"{cur_a}asplit=2[scn][key];"
    mix = ["[scn]"]
    for ct in cut_times:  # whooshes on whip cuts
        inputs.append(ensure_whoosh())
        fc += f"[{idx}:a]adelay={int(max(0, ct - 0.12) * 1000)}:all=1,volume=-8dB[w{idx}];"
        mix.append(f"[w{idx}]")
        idx += 1
    for s in plan.get("sfx", []):
        inputs.append(str(root / s["file"]))
        fc += f"[{idx}:a]adelay={int(s['at'] * 1000)}:all=1,volume={s.get('gain_db', -6)}dB[x{idx}];"
        mix.append(f"[x{idx}]")
        idx += 1
    amb = plan.get("ambience") or {}
    if amb.get("file"):
        inputs.append(("-stream_loop", "-1", str(root / amb["file"])))  # looped bed
        fc += (f"[{idx}:a]atrim=0:{total:.3f},volume={amb.get('gain_db', -26)}dB,"
               f"afade=t=in:d=0.5,afade=t=out:st={total - 0.8:.3f}:d=0.8[amb];")
        mix.append("[amb]")
        idx += 1
    mus = plan.get("music") or {}
    if mus.get("file"):
        mpath = str(root / mus["file"])
        ms = float(mus.get("start", 0))
        at = max(0.0, float(mus.get("at", 0)))
        mlen = total - at
        if "gain_db" in mus:
            mg = float(mus["gain_db"])
        else:
            seg = work / "music_seg.wav"
            sh([FF, "-v", "error", "-y", "-ss", f"{ms:.3f}", "-t", f"{mlen:.3f}", "-i", mpath, "-ac", "2", seg])
            mg = (med + float(mus.get("rel_db", -11))) - loudness(seg)
        inputs.append(mpath)
        dl = int(round(at * 1000))
        fc += (f"[{idx}:a]atrim={ms:.3f}:{ms + mlen:.3f},asetpts=PTS-STARTPTS,volume={mg:.2f}dB,"
               f"afade=t=in:d={mus.get('fade_in', 0.8)},"
               f"afade=t=out:st={mlen - mus.get('fade_out', 1.5):.3f}:d={mus.get('fade_out', 1.5)}"
               + (f",adelay={dl}|{dl},apad=whole_dur={total:.3f}" if dl > 0 else "") + "[mraw];"
               f"[mraw][key]sidechaincompress=threshold=0.04:ratio=5:attack=15:release=350[mus];")
        mix.append("[mus]")
        idx += 1
    else:
        fc += "[key]anullsink;"
    fc += f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.0:LRA=11"
    fc += (f",afade=t=out:st={total - efo:.3f}:d={efo:.3f}[aout]" if efo > 0 else "[aout]")
    out = root / plan.get("out", "movie.mp4")
    args = [FF, "-v", "error", "-y"]
    for p in inputs:
        args += [*p[:-1], "-i", p[-1]] if isinstance(p, tuple) else ["-i", p]
    args += ["-filter_complex", fc, "-map", cur_v, "-map", "[aout]", "-c:v", "libx264", "-preset", "slow",
             "-crf", "16", "-pix_fmt", "yuv420p", "-r", "60", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
             "-movflags", "+faststart", out]
    sh(args)
    # one-pass loudnorm lands short of the target on clips under a minute: measure and trim to -14 LUFS
    # quiet films (room tone and one short line) lose level to the limiter, so trim up to 3 times
    for _ in range(3):
        lu_out = loudness(out)
        if abs(-14 - lu_out) <= 0.4:
            break
        tmp = out.with_name(out.stem + "_lu" + out.suffix)
        sh([FF, "-v", "error", "-y", "-i", out, "-map", "0:v", "-map", "0:a", "-c:v", "copy", "-af",
            f"volume={-14 - lu_out:.2f}dB,alimiter=limit=0.89:attack=3:release=60:level=disabled",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", tmp])
        os.replace(tmp, out)
    print(json.dumps({"out": str(out), "lufs": round(loudness(out), 1), "seconds": round(total, 2), "scenes": [sc["id"] for sc in scenes],
                      "joins_at": [round(j, 2) for j in joins], "scene_gain_db": [round(g, 1) for g in gains],
                      "music_gain_db": round(mg, 1) if mus.get("file") else None}))
    return out, scenes, joins


def qa(out, joins, root):
    """Contact sheet: 4 frames around every join, for checking jumps, colour steps and transitions."""
    info = probe(str(out))
    tile = (270, 480) if info["h"] > info["w"] else (480, 270)
    rows = []
    for jt in joins:
        tiles = []
        for dt in (-0.15, -0.03, 0.03, 0.15):
            f = max(0, int((jt + dt) * 60))
            fr = next(read_frames(str(out), *tile, start=f, count=1))
            tiles.append(fr)
        rows.append(np.hstack(tiles))
    if rows:
        cv2.imwrite(str(root / "qa_joins.jpg"), cv2.cvtColor(np.vstack(rows), cv2.COLOR_RGB2BGR))


def main():
    plan_path = Path(sys.argv[1]).resolve()
    plan = json.load(open(plan_path, encoding="utf-8"))
    root = plan_path.parent
    out, scenes, joins = build(plan, root)
    if "--qa" in sys.argv:
        qa(out, joins, root)


if __name__ == "__main__":
    main()
