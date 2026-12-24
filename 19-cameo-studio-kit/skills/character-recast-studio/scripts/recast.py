"""Character recast: swap people/characters/objects in an existing clip with fal video-edit models.

Standard library only (any Python 3.10+). Network goes through curl (it ships with Windows 10/11, macOS and Linux),
which also avoids Python SSL-certificate problems on some installs. The fal key is read from FAL_KEY in the
environment (on Windows also the user environment set with `setx FAL_KEY "..."`), passed to curl on stdin, never
printed and never put on a command line. ffmpeg comes from PATH, or set FFMPEG to its full path.

Subcommands
  probe  SRC [--review DIR]                 size, fps, length, audio, letterbox, shot cuts + a 1 fps contact sheet
  cut    SRC --start S --end E --out OUT [--engine happywan|prime|kling4]
                                            frame-accurate re-encode of one window, checked against the engine limit
  refs   IMG [IMG ...] --outdir DIR         reference pictures -> JPEG, long side <= 1280 (names keep their order)
  quote  --seconds N [--res 1080p]          price per engine, list and today's (HappyWan 50% off until 2027-01-14)
  run    --engine E --video CLIP --refs ... --prompt-file P --out DIR [--res 1080p] [--keep-uploads] [--approved] [--resume ID]
                                            PAID. Clips over 10.5 s need --approved (the user's yes to the full run)
                                            upload -> queue -> poll -> download raw.mp4 + run.json -> align -> aligned.mp4
                                            exit 0 ok, 3 blocked by a content checker (use the fallback), 2 other error
  align  --src CLIP --edit RAW --out ALIGNED
                                            retime the edit onto the source's timeline (the models drop or add frames:
                                            240 -> 237 in the test, ~0.5 s off the beat by 45 s). Anchored on matching
                                            shot cuts, linear in between; reports any lag left (motion check)
  finish --src CLIP --edit RAW --out FINAL [--format 16:9|as-is|9:16-letterbox|9:16-blur|9:16-crop] [--inner-aspect 1.48]
         [--review DIR] [--model-audio]
                                            original audio back, format, distinct-frame count, compare video + pairs
  join   --parts A B ... --audio-from SRC --out OUT [--audio-start S]
                                            join recast segments in order and lay the source's audio under them
"""
import argparse
import datetime as dt
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

FF = os.environ.get("FFMPEG") or shutil.which("ffmpeg") or "ffmpeg"
CURL = shutil.which("curl") or "curl"
FONT_CANDIDATES = [os.environ.get("LABEL_FONT", ""), "C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/arial.ttf",
                   "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/Library/Fonts/Arial Bold.ttf",
                   "/System/Library/Fonts/Helvetica.ttc", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                   "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf"]
FONT = next((f for f in FONT_CANDIDATES if f and os.path.exists(f)), None)

ENGINES = {
    "happywan": {"endpoint": "alibaba/happy-wan/edit-video", "max_s": 45.0, "min_s": 2.0,
                 "res": ["480p", "720p", "1080p"]},
    "prime": {"endpoint": "alibaba/happy-wan/prime/edit-video", "max_s": 45.0, "min_s": 2.0,
              "res": ["480p", "720p", "1080p", "4k"]},
    "kling4": {"endpoint": "kling/v4/video-to-video/edit", "max_s": 30.0, "min_s": 3.0,
               "res": ["720p", "1080p", "4k"]},
}
# fal list prices, read 2026-12-20 from https://fal.ai/models/<endpoint>/llms.txt
HW_RATE = {"480p": 0.05, "720p": 0.10, "1080p": 0.20}                       # output AND source, same rate
PR_OUT = {"480p": 0.068, "720p": 0.14, "1080p": 0.28, "4k": 0.51}
PR_SRC = {"480p": 0.0408, "720p": 0.084, "1080p": 0.168, "4k": 0.31}
KL_RATE = {"720p": 0.094, "1080p": 0.141, "4k": 0.329}                      # billable = max(src+out, 2*out)
HW_DISCOUNT_END = dt.datetime(2027, 1, 14, tzinfo=dt.timezone.utc)


def die(msg, code=2):
    print(json.dumps({"error": msg}))
    sys.exit(code)


# ---------------------------------------------------------------- media helpers
def info(path):
    err = subprocess.run([FF, "-hide_banner", "-i", str(path)], capture_output=True, text=True).stderr
    d = re.search(r"Duration: (\d+):(\d+):([\d.]+)", err)
    v = re.search(r"Video:.*?, (\d{2,5})x(\d{2,5})", err)
    f = re.search(r"([\d.]+) fps", err)
    if not (d and v):
        die(f"cannot read video: {path}")
    dur = int(d.group(1)) * 3600 + int(d.group(2)) * 60 + float(d.group(3))
    rot = re.search(r"rotation of (-?[\d.]+)", err) or re.search(r"rotate\s*:\s*(-?\d+)", err)
    w, h = int(v.group(1)), int(v.group(2))
    if rot and abs(float(rot.group(1))) in (90.0, 270.0):
        w, h = h, w
    return {"duration": round(dur, 3), "width": w, "height": h, "fps": float(f.group(1)) if f else None,
            "audio": "Audio:" in err}


def active_area(path, duration):
    """w:h:x:y of the picture inside black bars, or None when there are no bars."""
    err = subprocess.run([FF, "-hide_banner", "-ss", f"{min(5, duration / 3):.2f}", "-i", str(path), "-t", "6",
                          "-vf", "cropdetect=24:2:0", "-f", "null", "-"], capture_output=True, text=True).stderr
    crops = re.findall(r"crop=(\d+):(\d+):(\d+):(\d+)", err)
    if not crops:
        return None
    w, h, x, y = map(int, crops[-1])
    full = info(path)
    if w >= full["width"] - 8 and h >= full["height"] - 8:
        return None
    return f"{w}:{h}:{x}:{y}"


def run_ff(args, cwd=None):
    r = subprocess.run([FF, "-hide_banner", "-v", "error", "-y", *args], capture_output=True, text=True, cwd=cwd)
    if r.returncode:
        die("ffmpeg failed: " + r.stderr.strip()[-600:])


def label_font(dirpath):
    """drawtext cannot take a Windows drive path inside a filtergraph; use a copy in the working folder."""
    dst = Path(dirpath) / "_lbl.ttf"
    if not FONT:
        die("no font found for the labels: set LABEL_FONT to any .ttf file")
    if not dst.exists():
        shutil.copy(FONT, dst)
    return dst


def distinct_frames(path):
    err = subprocess.run([FF, "-hide_banner", "-i", str(path), "-map", "0:v:0", "-vf", "mpdecimate", "-f", "null",
                          "-"], capture_output=True, text=True).stderr
    tot = subprocess.run([FF, "-hide_banner", "-i", str(path), "-map", "0:v:0", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    a = re.findall(r"frame=\s*(\d+)", err)
    b = re.findall(r"frame=\s*(\d+)", tot)
    return (int(a[-1]) if a else None), (int(b[-1]) if b else None)


# ---------------------------------------------------------------- timing alignment
def cuts_of(path, thr=0.3):
    err = subprocess.run([FF, "-hide_banner", "-i", str(path), "-map", "0:v:0", "-vf",
                          f"select='gt(scene,{thr})',showinfo", "-f", "null", "-"], capture_output=True, text=True).stderr
    return [float(t) for t in re.findall(r"pts_time:([\d.]+)", err)]


def motion(path, fps):
    """Mean absolute change between neighbouring frames, on a 32x18 grey thumbnail: the clip's motion rhythm, which
    survives a recast (the steps and cuts stay even though every pixel is redrawn)."""
    r = subprocess.run([FF, "-v", "error", "-i", str(path), "-map", "0:v:0", "-vf",
                        f"fps={fps},scale=32:18,format=gray", "-f", "rawvideo", "-"], capture_output=True)
    b, n = r.stdout, 32 * 18
    frames = [b[i:i + n] for i in range(0, len(b) - n + 1, n)]
    return [0.0] + [sum(abs(x - y) for x, y in zip(f1, f0)) / n for f0, f1 in zip(frames, frames[1:])]


def best_lag(a, b, centre, win=48, max_lag=6):
    """Lag (frames) of b against a around `centre`: positive = b is late. None when the window has no motion."""
    def corr(x, y):
        mx, my = sum(x) / len(x), sum(y) / len(y)
        vx = sum((v - mx) ** 2 for v in x) ** 0.5
        vy = sum((v - my) ** 2 for v in y) ** 0.5
        return None if vx < 1e-6 or vy < 1e-6 else sum((p - mx) * (q - my) for p, q in zip(x, y)) / (vx * vy)
    lo = max(max_lag, centre - win // 2)
    hi = min(len(a) - max_lag, centre + win // 2)
    if hi - lo < 12:
        return None
    x = a[lo:hi]
    best = None
    for lag in range(-max_lag, max_lag + 1):
        if lo + lag < 0 or hi + lag > len(b):
            continue
        c = corr(x, b[lo + lag:hi + lag])
        if c is not None and (best is None or c > best[1]):
            best = (lag, c)
    return best[0] if best and best[1] > 0.3 else None


def align(src, edit, out):
    s, e = info(src), info(edit)
    fps = s["fps"] or 24
    sc, ec = cuts_of(src), cuts_of(edit)
    anchors = [(0.0, 0.0)]
    for t in sc:
        near = [u for u in ec if abs(u - t) < 0.4 and u > anchors[-1][1] + 0.2]
        if near and t > anchors[-1][0] + 0.2:
            anchors.append((t, min(near, key=lambda u: abs(u - t))))
    anchors.append((s["duration"], e["duration"]))
    chains, labels = [], []
    for k, ((s0, e0), (s1, e1)) in enumerate(zip(anchors, anchors[1:])):
        f = (s1 - s0) / max(e1 - e0, 1e-3)
        chains.append(f"[0:v]trim=start={e0:.4f}:end={e1:.4f},setpts=(PTS-STARTPTS)*{f:.6f}[v{k}]")
        labels.append(f"[v{k}]")
    graph = ";".join(chains) + ";" + "".join(labels) + f"concat=n={len(labels)}:v=1:a=0,fps={fps},setsar=1[v]"
    run_ff(["-i", str(edit), "-filter_complex", graph, "-map", "[v]", "-t", f"{s['duration']:.3f}", "-c:v",
            "libx264", "-crf", "14", "-preset", "slow", "-pix_fmt", "yuv420p", "-an", "-movflags", "+faststart",
            str(out)])
    ms, mo = motion(src, fps), motion(out, fps)
    n = min(len(ms), len(mo))
    lags = {f"{int(q * 100)}%": best_lag(ms[:n], mo[:n], int(n * q)) for q in (0.15, 0.5, 0.85)}
    res = {"aligned": str(out), "src_s": s["duration"], "edit_s": e["duration"],
           "anchors": [[round(x, 3), round(y, 3)] for x, y in anchors],
           "stretch": [round((s1 - s0) / max(e1 - e0, 1e-3), 4) for (s0, e0), (s1, e1) in zip(anchors, anchors[1:])],
           "residual_lag_frames": lags}
    bad = [v for v in lags.values() if v not in (None, 0, 1, -1)]
    if bad:
        res["warning"] = "motion check still sees a lag of 2+ frames: look at compare.mp4 before using it"
    return res


def cmd_align(a):
    print(json.dumps(align(a.src, a.edit, a.out), indent=1))


# ---------------------------------------------------------------- probe / cut / refs / quote
def cmd_probe(a):
    src = Path(a.src)
    meta = info(src)
    err = subprocess.run([FF, "-hide_banner", "-i", str(src), "-map", "0:v:0", "-vf",
                          "select='gt(scene,0.32)',showinfo", "-f", "null", "-"], capture_output=True, text=True).stderr
    cuts = [round(float(t), 2) for t in re.findall(r"pts_time:([\d.]+)", err)]
    meta["active_area"] = active_area(src, meta["duration"])   # w:h:x:y of the picture inside any black bars
    meta["cuts"] = cuts
    shots, prev = [], 0.0
    for t in cuts + [meta["duration"]]:
        shots.append([round(prev, 2), round(t, 2)])
        prev = t
    meta["shots"] = shots
    if a.review:
        rv = Path(a.review)
        rv.mkdir(parents=True, exist_ok=True)
        n = max(1, min(48, math.ceil(meta["duration"])))
        rows = math.ceil(n / 6)
        label_font(rv)
        run_ff(["-i", str(src.resolve()), "-vf",
                f"fps={n / meta['duration']:.5f},scale=384:-2,"
                "drawtext=fontfile=_lbl.ttf:text='%{pts\\:hms}':x=6:y=6:fontsize=20:fontcolor=yellow:box=1:boxcolor=black,"
                f"tile=6x{rows}", "-frames:v", "1", "sheet.jpg"], cwd=str(rv))
        (rv / "_lbl.ttf").unlink(missing_ok=True)
        meta["sheet"] = str(rv / "sheet.jpg")
    print(json.dumps(meta, indent=1))


def cmd_cut(a):
    eng = ENGINES[a.engine]
    length = a.end - a.start
    if not eng["min_s"] <= length <= eng["max_s"]:
        die(f"{length:.2f} s is outside {a.engine}'s {eng['min_s']}-{eng['max_s']} s per pass; split at a cut")
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    run_ff(["-ss", f"{a.start:.3f}", "-i", a.src, "-t", f"{length:.3f}", "-map", "0:v:0", "-map", "0:a?",
            "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.out])
    print(json.dumps({"out": a.out, **info(a.out)}))


def cmd_refs(a):
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    done = []
    for i, img in enumerate(a.images, 1):
        dst = out / f"ref{i:02d}_{Path(img).stem}.jpg"
        run_ff(["-i", img, "-vf", "scale='if(gt(iw,ih),min(1280,iw),-2)':'if(gt(iw,ih),-2,min(1280,ih))'",
                "-q:v", "3", str(dst)])
        done.append(str(dst))
    print(json.dumps({"refs": done}))


def price(engine, seconds, res, when=None):
    when = when or dt.datetime.now(dt.timezone.utc)
    if engine == "happywan":
        lst = 2 * seconds * HW_RATE[res]
        now = lst / 2 if when < HW_DISCOUNT_END else lst
    elif engine == "prime":
        lst = seconds * (PR_OUT[res] + PR_SRC[res])
        now = lst / 2 if when < HW_DISCOUNT_END else lst
    else:
        lst = 2 * seconds * KL_RATE[res]          # an edit's output = its input, so billable = 2 x seconds
        now = lst
    return round(lst, 2), round(now, 2)


def cmd_quote(a):
    rows = {}
    for e in ENGINES:
        if a.res in ENGINES[e]["res"]:
            lst, now = price(e, a.seconds, a.res)
            parts = math.ceil(a.seconds / ENGINES[e]["max_s"])
            rows[e] = {"list_usd": lst, "today_usd": now, "passes": parts}
            if parts > 1:
                rows[e]["note"] = f"over {ENGINES[e]['max_s']:.0f} s per pass: {parts} parts cut at shot changes"
    print(json.dumps({"seconds": a.seconds, "res": a.res, "prices": rows,
                      "note": "HappyWan/Prime 50% off on fal until 2027-01-14 00:00 UTC; Kling bills input+output"}))


# ---------------------------------------------------------------- fal over curl
def fal_key():
    key = os.environ.get("FAL_KEY", "").strip()
    if not key and os.name == "nt":
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
                key = str(winreg.QueryValueEx(k, "FAL_KEY")[0]).strip()
        except OSError:
            key = ""
    if not key:
        die("FAL_KEY is not set. Create a key at https://fal.ai/dashboard/keys and set it in your own terminal "
            "(see SETUP.md). Never paste the key into a chat.")
    return key


def curl(method, url, key=None, body=None, upload=None, ctype=None, out=None, timeout=600):
    """Returns (http_status, text). The key goes in a curl config read from stdin."""
    cfg = []
    if key:
        cfg.append(f'header = "Authorization: Key {key}"')
    args = [CURL, "-sS", "-K", "-", "-X", method, "--max-time", str(timeout), "-w", "\n%{http_code}"]
    if body is not None:
        args += ["-H", "Content-Type: application/json", "--data-binary", "@-body-"]
    if upload is not None:
        args += ["-H", f"Content-Type: {ctype}", "--upload-file", str(upload)]
    if out is not None:
        args += ["-o", str(out)]
    tmp = None
    if body is not None:
        tmp = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8")
        json.dump(body, tmp)
        tmp.close()
        args[args.index("@-body-")] = "@" + tmp.name
    args.append(url)
    try:
        r = subprocess.run(args, input="\n".join(cfg) + "\n", capture_output=True, text=True)
    finally:
        if tmp:
            os.unlink(tmp.name)
    text, _, status = r.stdout.rpartition("\n")
    if r.returncode and not status.strip().isdigit():
        return 0, (r.stderr or r.stdout).strip()
    return int(status.strip() or 0), text


def fal_upload(path, key):
    p = Path(path)
    ctype = {".mp4": "video/mp4", ".mov": "video/quicktime", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
             ".png": "image/png", ".webp": "image/webp"}.get(p.suffix.lower(), "application/octet-stream")
    st, txt = curl("POST", "https://rest.fal.ai/storage/upload/initiate?storage_type=fal-cdn-v3", key,
                   body={"file_name": p.name, "content_type": ctype})
    if st != 200:
        die(f"fal upload initiate failed ({st}): {txt[:300]}")
    j = json.loads(txt)
    st, txt = curl("PUT", j["upload_url"], upload=str(p), ctype=ctype)
    if st not in (200, 201):
        die(f"fal upload PUT failed ({st}): {txt[:300]}")
    return j["file_url"]


def fal_delete(url, key):
    st, _ = curl("POST", "https://rest.fal.ai/storage/files/delete", key, body={"file_url": url})
    return st


def kling_prompt(text):
    """HappyWan says 'Video 1' / 'Image 2'; Kling 4.0 Edit wants '@Video1' / '@Image2'."""
    text = re.sub(r"\bVideo\s+(\d+)\b", r"@Video\1", text)
    return re.sub(r"\bImage\s+(\d+)\b", r"@Image\1", text)


def cmd_run(a):
    eng = ENGINES[a.engine]
    if a.res not in eng["res"]:
        die(f"{a.engine} has no {a.res}; options {eng['res']}")
    meta = info(a.video)
    if not eng["min_s"] <= meta["duration"] <= eng["max_s"] + 0.05:
        die(f"clip is {meta['duration']} s; {a.engine} takes {eng['min_s']}-{eng['max_s']} s per pass")
    if meta["duration"] > 10.5 and not a.approved:
        die(f"{meta['duration']} s is more than the 10 s preview. Pass --approved only after the user said yes to "
            "this full run and its price.")
    if a.engine == "kling4" and min(meta["width"], meta["height"]) < 700:
        die("Kling 4.0 Edit needs at least 700 px on both sides")
    prompt = Path(a.prompt_file).read_text(encoding="utf-8").strip()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    key = fal_key()
    t0 = time.time()
    if a.resume:  # poll a job that is already submitted: no upload, no new charge
        vurl, rurls = None, []
    else:
        print("uploading clip + refs to fal CDN", flush=True)
        vurl = fal_upload(a.video, key)
        rurls = [fal_upload(r, key) for r in (a.refs or [])]
    if a.engine == "kling4":
        payload = {"prompt": kling_prompt(prompt), "video_url": vurl, "resolution": a.res, "keep_audio": True}
        if a.aspect:
            payload["aspect_ratio"] = a.aspect
        if rurls:
            payload["image_urls"] = rurls
    else:
        payload = {"prompt": prompt, "video_url": vurl, "resolution": a.res, "audio": True}
        if rurls:
            payload["reference_image_urls"] = rurls
    lst, now = price(a.engine, meta["duration"], a.res)
    rec = {"engine": a.engine, "endpoint": eng["endpoint"], "video": str(a.video), "refs": a.refs or [],
           "seconds": meta["duration"], "res": a.res, "est_list_usd": lst, "est_today_usd": now,
           "started": dt.datetime.now().isoformat(timespec="seconds"), "prompt": payload["prompt"]}
    if a.resume:
        app = "/".join(eng["endpoint"].split("/")[:2])
        base = f"https://queue.fal.run/{app}/requests/{a.resume}"
        st, txt = 200, json.dumps({"request_id": a.resume, "status_url": base + "/status", "response_url": base})
        print("resuming", a.resume, flush=True)
    else:
        st, txt = curl("POST", f"https://queue.fal.run/{eng['endpoint']}", key, body=payload)
    if st not in (200, 201, 202):
        rec.update(status="submit_failed", http=st, error=txt[:800])
        finish_run(out, rec, key, [u for u in (vurl, *rurls) if u], a.keep_uploads)
        sys.exit(3 if "content_policy" in txt else 2)
    sub = json.loads(txt)
    rec["request_id"] = sub.get("request_id")
    print("submitted", rec["request_id"], flush=True)
    status_url, response_url = sub["status_url"], sub["response_url"]
    last = None
    while True:
        st, txt = curl("GET", status_url, key, timeout=120)
        # fal answers 202 while the job is queued or running, 200 once it is done
        try:
            s = json.loads(txt).get("status") if st in (200, 202) else f"http {st}"
        except ValueError:
            s = f"http {st}"
        if s != last:
            print(f"{time.time() - t0:5.0f}s {s}", flush=True)
            last = s
        if s == "COMPLETED":
            break
        if s not in ("IN_QUEUE", "IN_PROGRESS") and not str(s).startswith("http 5"):
            rec.update(status="failed", error=txt[:800])
            finish_run(out, rec, key, [u for u in (vurl, *rurls) if u], a.keep_uploads)
            sys.exit(2)
        if time.time() - t0 > 3600:
            rec.update(status="timeout")
            finish_run(out, rec, key, [u for u in (vurl, *rurls) if u], a.keep_uploads)
            sys.exit(2)
        time.sleep(15)
    st, txt = curl("GET", response_url, key, timeout=120)
    rec["elapsed_s"] = round(time.time() - t0)
    if st != 200:
        blocked = "content_policy" in txt or "flagged" in txt
        rec.update(status="blocked" if blocked else "error", http=st, error=txt[:800])
        finish_run(out, rec, key, [u for u in (vurl, *rurls) if u], a.keep_uploads)
        sys.exit(3 if blocked else 2)
    res = json.loads(txt)
    url = (res.get("video") or {}).get("url")
    if not url:
        rec.update(status="no_video", error=txt[:800])
        finish_run(out, rec, key, [u for u in (vurl, *rurls) if u], a.keep_uploads)
        sys.exit(2)
    st, _ = curl("GET", url, out=out / "raw.mp4", timeout=900)
    rec.update(status="ok" if st == 200 else f"download_http_{st}", output_url=url, output=str(out / "raw.mp4"),
               output_meta={k: (res.get("video") or {}).get(k) for k in ("width", "height", "fps", "duration")})
    if st == 200:
        rec["align"] = align(a.video, out / "raw.mp4", out / "aligned.mp4")
    finish_run(out, rec, key, [u for u in (vurl, *rurls) if u], a.keep_uploads)
    sys.exit(0 if st == 200 else 2)


def finish_run(out, rec, key, uploads, keep):
    if not keep:
        rec["uploads_deleted"] = [fal_delete(u, key) == 200 for u in uploads]
    (out / "run.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
    print(json.dumps({k: rec.get(k) for k in ("status", "engine", "request_id", "elapsed_s", "est_today_usd",
                                               "output", "align", "error")}), flush=True)


# ---------------------------------------------------------------- finish / join
def cmd_finish(a):
    src, edit = info(a.src), info(a.edit)
    if abs(src["duration"] - edit["duration"]) > 1.5 / (src["fps"] or 24):
        print(json.dumps({"warning": f"edit is {edit['duration']} s, source {src['duration']} s: "
                                     "use the aligned.mp4 from run (or run align) so the music stays on the beat"}))
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    review = Path(a.review) if a.review else out.parent / "review"
    review.mkdir(parents=True, exist_ok=True)
    W, H = 1080, 1920
    bars = active_area(a.edit, edit["duration"]) if a.format not in ("16:9", "as-is") else None
    inner = f"crop={bars}," if bars else ""                         # drop the film's black bars for 9:16
    if a.inner_aspect:                                              # 1.48 = the viral Shorts' frame
        inner += f"crop='min(iw,ih*{a.inner_aspect})':ih,"
    vf = {"16:9": "[0:v]null[v]", "as-is": "[0:v]null[v]",
          "9:16-letterbox": f"[0:v]{inner}scale={W}:-2,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:black,setsar=1[v]",
          "9:16-blur": f"[0:v]split[f][b];[b]scale=-2:{H},crop={W}:{H},boxblur=28:2,eq=brightness=-0.08[bg];"
                       f"[f]{inner}scale={W}:-2[fg];[bg][fg]overlay=0:(H-h)/2,setsar=1[v]",
          "9:16-crop": f"[0:v]crop='min(iw,ih*9/16)':ih,scale={W}:{H},setsar=1[v]"}[a.format]
    amap = ["-map", "0:a:0?"] if a.model_audio or not src["audio"] else ["-map", "1:a:0"]
    run_ff(["-i", a.edit, "-i", a.src, "-filter_complex", vf, "-map", "[v]", *amap, "-c:v", "libx264", "-crf", "15",
            "-preset", "slow", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest",
            "-movflags", "+faststart", str(out)])
    uniq, total = distinct_frames(a.edit)
    label_font(review)
    L = "fontfile=_lbl.ttf:fontsize=38:fontcolor=white:box=1:boxcolor=black@0.7:boxborderw=10:x=24:y=24"
    run_ff(["-i", str(Path(a.src).resolve()), "-i", str(Path(a.edit).resolve()), "-filter_complex",
            f"[0:v]scale=1280:720,setsar=1,fps=24,drawtext={L}:text='ORIGINAL'[a];"
            f"[1:v]scale=1280:720,setsar=1,fps=24,drawtext={L}:text='RECAST'[b];[a][b]vstack=2[v]",
            "-map", "[v]", "-map", "0:a:0?", "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-c:a", "aac",
            "-shortest", "compare.mp4"], cwd=str(review))
    pairs = []
    for i, f in enumerate((0.1, 0.3, 0.5, 0.7, 0.9)):
        t = f"{edit['duration'] * f:.2f}"
        p = f"pair{i}.png"
        run_ff(["-ss", t, "-i", str(Path(a.src).resolve()), "-ss", t, "-i", str(Path(a.edit).resolve()),
                "-filter_complex", "[0:v]scale=960:540,setsar=1[a];[1:v]scale=960:540,setsar=1[b];[a][b]hstack",
                "-frames:v", "1", p], cwd=str(review))
        pairs.append(p)
    run_ff([*sum((["-i", p] for p in pairs), []), "-filter_complex",
            "".join(f"[{i}:v]" for i in range(len(pairs))) + f"vstack={len(pairs)}", "pairs.jpg"], cwd=str(review))
    for p in pairs + ["_lbl.ttf"]:
        (review / p).unlink(missing_ok=True)
    print(json.dumps({"final": str(out), "format": a.format, "bars_cropped": bars, "edit": edit, "distinct_frames": uniq,
                      "total_frames": total, "compare": str(review / "compare.mp4"),
                      "pairs": str(review / "pairs.jpg"),
                      "audio": "model" if a.model_audio else ("source" if src["audio"] else "none")}, indent=1))


def cmd_join(a):
    metas = [info(p) for p in a.parts]
    W, H = metas[0]["width"], metas[0]["height"]
    fps = metas[0]["fps"] or 24
    ins = sum((["-i", p] for p in a.parts), [])
    chains = "".join(f"[{i}:v]scale={W}:{H},setsar=1,fps={fps}[v{i}];" for i in range(len(a.parts)))
    cat = "".join(f"[v{i}]" for i in range(len(a.parts))) + f"concat=n={len(a.parts)}:v=1:a=0[v]"
    total = sum(m["duration"] for m in metas)
    run_ff([*ins, "-ss", f"{a.audio_start:.3f}", "-i", a.audio_from, "-filter_complex", chains + cat,
            "-map", "[v]", "-map", f"{len(a.parts)}:a:0", "-t", f"{total:.3f}", "-c:v", "libx264", "-crf", "15",
            "-preset", "slow", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
            a.out])
    print(json.dumps({"out": a.out, "parts": len(a.parts), "seconds": round(total, 2)}))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = p.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("probe"); s.add_argument("src"); s.add_argument("--review")
    s = sp.add_parser("cut"); s.add_argument("src"); s.add_argument("--start", type=float, required=True)
    s.add_argument("--end", type=float, required=True); s.add_argument("--out", required=True)
    s.add_argument("--engine", default="happywan", choices=ENGINES)
    s = sp.add_parser("refs"); s.add_argument("images", nargs="+"); s.add_argument("--outdir", required=True)
    s = sp.add_parser("quote"); s.add_argument("--seconds", type=float, required=True)
    s.add_argument("--res", default="1080p")
    s = sp.add_parser("run"); s.add_argument("--engine", default="happywan", choices=ENGINES)
    s.add_argument("--video", required=True); s.add_argument("--refs", nargs="*")
    s.add_argument("--prompt-file", required=True); s.add_argument("--out", required=True)
    s.add_argument("--res", default="1080p"); s.add_argument("--keep-uploads", action="store_true")
    s.add_argument("--approved", action="store_true", help="the user OK'd this paid run (needed above 10.5 s)")
    s.add_argument("--resume", metavar="REQUEST_ID", help="poll an already-submitted fal job instead of submitting again")
    s.add_argument("--aspect", help="Kling only: output shape, e.g. 9:16, if it came back in the wrong shape")
    s = sp.add_parser("align"); s.add_argument("--src", required=True); s.add_argument("--edit", required=True)
    s.add_argument("--out", required=True)
    s = sp.add_parser("finish"); s.add_argument("--src", required=True); s.add_argument("--edit", required=True)
    s.add_argument("--out", required=True); s.add_argument("--review")
    s.add_argument("--format", default="16:9", choices=["16:9", "as-is", "9:16-letterbox", "9:16-blur", "9:16-crop"],
                   help="16:9 / as-is = keep the frame as it is (a 9:16 phone clip stays 9:16)")
    s.add_argument("--inner-aspect", type=float, help="crop the picture's sides to this w/h before a 9:16 letterbox/blur")
    s.add_argument("--model-audio", action="store_true", help="keep the model's audio instead of the source's")
    s = sp.add_parser("join"); s.add_argument("--parts", nargs="+", required=True)
    s.add_argument("--audio-from", required=True); s.add_argument("--audio-start", type=float, default=0.0)
    s.add_argument("--out", required=True)
    a = p.parse_args()
    {"probe": cmd_probe, "cut": cmd_cut, "refs": cmd_refs, "quote": cmd_quote, "run": cmd_run, "align": cmd_align,
     "finish": cmd_finish, "join": cmd_join}[a.cmd](a)


if __name__ == "__main__":
    main()
