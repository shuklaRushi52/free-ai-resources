"""Small fal.ai helper used by the cameo scripts. Standard library only.

- The key comes from the FAL_KEY environment variable (on Windows also from the user environment set with
  `setx FAL_KEY "..."`). It goes to curl through stdin, so it never shows up on a command line or in a log.
- Files go to fal's CDN first (fal can't read your disk), are used, and are deleted again afterwards.
- Jobs go through fal's queue: submit -> poll every 10 s -> fetch the result.

curl ships with Windows 10/11, macOS and Linux. ffmpeg is found on PATH, or set FFMPEG to its full path.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

CURL = shutil.which("curl") or "curl"


def ffmpeg():
    """Path to ffmpeg: the FFMPEG environment variable, else ffmpeg on PATH."""
    ff = os.environ.get("FFMPEG") or shutil.which("ffmpeg")
    if not ff:
        sys.exit("ffmpeg not found. Install it (see SETUP.md) or set FFMPEG to the full path of ffmpeg.")
    return ff


def die(msg, code=2):
    print(json.dumps({"error": msg}), flush=True)
    sys.exit(code)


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
        die("FAL_KEY is not set. Create a key at https://fal.ai/dashboard/keys and set it as an environment "
            "variable in your own terminal (see SETUP.md). Never paste the key into a chat.")
    return key


def curl(method, url, key=None, body=None, upload=None, ctype=None, out=None, timeout=600):
    """Returns (http_status, text). The key goes in a curl config read from stdin."""
    cfg = [f'header = "Authorization: Key {key}"'] if key else []
    args = [CURL, "-sS", "-L", "-K", "-", "-X", method, "--max-time", str(timeout), "-w", "\n%{http_code}"]
    tmp = None
    if body is not None:
        tmp = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8")
        json.dump(body, tmp)
        tmp.close()
        args += ["-H", "Content-Type: application/json", "--data-binary", "@" + tmp.name]
    if upload is not None:
        args += ["-H", f"Content-Type: {ctype}", "--upload-file", str(upload)]
    if out is not None:
        args += ["-o", str(out)]
    args.append(url)
    try:
        r = subprocess.run(args, input="\n".join(cfg) + "\n", capture_output=True, text=True)
    finally:
        if tmp:
            os.unlink(tmp.name)
    text, _, status = r.stdout.rpartition("\n")
    if not status.strip().isdigit():
        return 0, (r.stderr or r.stdout).strip()
    return int(status.strip()), text


CTYPES = {".mp4": "video/mp4", ".mov": "video/quicktime", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
          ".png": "image/png", ".webp": "image/webp"}


def upload(path, key):
    """Local file -> fal CDN URL. An https URL is passed through unchanged."""
    if str(path).startswith("http"):
        return str(path), False
    p = Path(path)
    if not p.exists():
        die(f"file not found: {p}")
    ctype = CTYPES.get(p.suffix.lower(), "application/octet-stream")
    st, txt = curl("POST", "https://rest.fal.ai/storage/upload/initiate?storage_type=fal-cdn-v3", key,
                   body={"file_name": p.name, "content_type": ctype})
    if st != 200:
        die(f"fal upload initiate failed ({st}): {txt[:300]}")
    j = json.loads(txt)
    st, txt = curl("PUT", j["upload_url"], upload=str(p), ctype=ctype)
    if st not in (200, 201):
        die(f"fal upload failed ({st}): {txt[:300]}")
    return j["file_url"], True


def delete(url, key):
    st, _ = curl("POST", "https://rest.fal.ai/storage/files/delete", key, body={"file_url": url})
    return st == 200


def run(endpoint, payload, key, resume=None, max_wait=3600):
    """Submit to fal's queue (or resume a request id), wait, return (status, result_json_or_error_text).
    status: ok | blocked | failed | timeout | submit_failed"""
    t0 = time.time()
    if resume:
        app = "/".join(endpoint.split("/")[:2])
        base = f"https://queue.fal.run/{app}/requests/{resume}"
        sub = {"request_id": resume, "status_url": base + "/status", "response_url": base}
    else:
        st, txt = curl("POST", f"https://queue.fal.run/{endpoint}", key, body=payload)
        if st not in (200, 201, 202):
            blocked = "content_policy" in txt or "moderat" in txt or "flagged" in txt
            return ("blocked" if blocked else "submit_failed"), txt[:800], None
        sub = json.loads(txt)
    rid = sub.get("request_id")
    print("submitted", rid, flush=True)
    last = None
    while True:
        st, txt = curl("GET", sub["status_url"], key, timeout=120)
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
            return "failed", txt[:800], rid
        if time.time() - t0 > max_wait:
            return "timeout", f"still running after {max_wait} s; resume with --resume {rid}", rid
        time.sleep(10)
    st, txt = curl("GET", sub["response_url"], key, timeout=120)
    if st != 200:
        blocked = "content_policy" in txt or "moderat" in txt or "flagged" in txt
        return ("blocked" if blocked else "failed"), txt[:800], rid
    return "ok", json.loads(txt), rid


def download(url, out):
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    st, _ = curl("GET", url, out=str(out), timeout=900)
    return st == 200 and Path(out).exists()
