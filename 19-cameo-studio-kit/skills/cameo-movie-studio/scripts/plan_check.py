"""Check a cameo movie plan before anything is paid for, price it, and write the storyboard the user sees.

  python plan_check.py <movie folder>/plan.json            -> prints problems + quote, writes storyboard.md
  python plan_check.py plan.json --json                     -> same, machine-readable

What it checks (each rule exists because breaking it wasted a generation):
  * every scene starts on a keyframe; a continuous join starts on the previous scene's END keyframe
    (or "last:<prev scene id>", its real last frame), and stays in the same location
  * everyone on screen in a scene is in its start or end keyframe: Kling 4.5 takes no reference pictures,
    so a person who walks in from off-frame gets an invented face unless the END keyframe shows them
  * one spoken line per scene, short enough to be said in about half the clip (~2.5 words/s), max 12 words
  * fix 6: a scene whose start and end keyframes show the same people (a "standing beside" moment) freezes them;
    give it only a start keyframe
  * fix 1: a new place comes from editing the photo (a keyframe made from the location master), never from a
    background swapped behind a finished clip
  * voices: real public figures are never cloned (use Kling's own voice, described in the prompt, or no line);
    a personal person's voice needs their recorded consent
  * total length against the target, and the price in US dollars against your budget (default $5,
    set "budget_usd" in plan.json)
Plain python, standard library.
"""
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# fal list prices on 22 Dec 2026 (check the model pages; override them with "rates" in plan.json)
RATES = {"kling_1080p_per_s": 0.246, "kling_480p_per_s": 0.066, "image": 0.04}
GATE = 5.0
CLONE_OK = {"self", "personal"}


def words(t):
    return len(re.findall(r"[\w']+", t or ""))


def check(plan):
    errs, warns = [], []
    rates = {**RATES, **plan.get("rates", {})}
    cast = {c["id"]: c for c in plan.get("cast", [])}
    kf = {k["id"]: k for k in plan.get("keyframes", [])}
    locs = plan.get("locations", {})
    scenes = plan.get("scenes", [])
    if not scenes:
        errs.append("no scenes")

    for c in cast.values():
        v = str(c.get("voice", ""))
        kind = c.get("kind")
        if kind not in ("self", "personal", "public", "fictional"):
            errs.append(f"cast {c['id']}: kind must be self | personal | public | fictional")
        if kind == "public" and v.startswith(("clone", "voices/")):
            errs.append(f"cast {c['id']}: real public figure with a cloned voice; use native (described in the "
                        f"prompt) or none")
        if kind == "personal" and v.startswith(("clone", "voices/")) and not c.get("consent"):
            errs.append(f"cast {c['id']}: personal voice clone without recorded consent")
        if kind == "fictional" and v.startswith(("clone", "voices/")):
            errs.append(f"cast {c['id']}: fictional character cloned from an actor's voice; use native or none")

    for k in kf.values():
        for who in k.get("in_frame", []):
            if who not in cast:
                errs.append(f"keyframe {k['id']}: unknown cast id {who}")
        if k.get("location") and k["location"] not in locs:
            warns.append(f"keyframe {k['id']}: location {k['location']} not described in locations")
        if str(k.get("made_by", "")).lower() in ("bg-swap", "background-swap", "matte"):
            errs.append(f"keyframe {k['id']}: a background swapped behind a clip looks pasted on (fix 1); change "
                        f"the room in the photo with image_edit.py instead")

    total = 0.0
    prev = None
    for i, s in enumerate(scenes):
        sid = s["id"]
        src = s.get("source")
        if src:  # a real clip used as it is (e.g. a personal person's own selfie): no keyframes, no Kling cost
            d = float(src.get("out", 0)) - float(src.get("in", 0))
            s["duration"] = round(d, 2)
            total += d
            if d <= 0:
                errs.append(f"{sid}: source clip needs in < out")
            if not Path(src.get("clip", "")).exists():
                errs.append(f"{sid}: source clip not found: {src.get('clip')}")
            if i and s.get("join") == "continuous":
                errs.append(f"{sid}: a real clip can't join continuously; use a cut")
            for who in s.get("cast", []):
                if who not in cast:
                    errs.append(f"{sid}: unknown cast id {who}")
            prev = s
            continue
        d = float(s.get("duration", 6))
        total += d
        if not 3 <= d <= 15:
            warns.append(f"{sid}: {d}s; one beat reads best at 5-8 s (Kling takes 3-45 s)")
        st, en = s.get("start"), s.get("end")
        if not st:
            errs.append(f"{sid}: no start keyframe")
        elif not str(st).startswith("last:") and st not in kf:
            errs.append(f"{sid}: start keyframe {st} not in keyframes")
        if en and en not in kf:
            errs.append(f"{sid}: end keyframe {en} not in keyframes")
        join = s.get("join", "cut" if i else "first")
        if i == 0 and join not in ("first", None):
            warns.append(f"{sid}: first scene has join={join}; ignored")
        if i and join == "continuous":
            ok = (prev.get("end") and st == prev.get("end")) or st == f"last:{prev['id']}"
            if not ok:
                errs.append(f"{sid}: continuous join must start on {prev['id']}'s end keyframe "
                            f"({prev.get('end') or 'none set'}) or last:{prev['id']}")
            if s.get("location") != prev.get("location"):
                errs.append(f"{sid}: continuous join across locations ({prev.get('location')} -> {s.get('location')}); use a cut")
        if i and join == "cut" and s.get("transition") not in ("hard", "whip", "flash", "dip", "zoom", "blur"):
            warns.append(f"{sid}: cut without a transition (hard|whip|flash|dip|zoom|blur); assemble uses hard")
        if st in kf and en in kf and st != en and not s.get("source"):
            a_in, b_in = set(kf[st].get("in_frame", [])), set(kf[en].get("in_frame", []))
            if a_in == b_in and len(a_in) > 1 and not s.get("allow_same_cast_end"):
                warns.append(f"{sid}: start and end frames show the same people ({', '.join(sorted(a_in))}); "
                             f"if nobody enters or leaves, drop the end frame or they freeze (fix 6)")
        if st and st == en:
            errs.append(f"{sid}: the same keyframe at start and end freezes everyone (fix 6); give only a start")
        seen = set()
        for kid in (st, en):
            if kid in kf:
                seen |= set(kf[kid]["in_frame"])
        if str(st).startswith("last:"):
            p = next((x for x in scenes if x["id"] == st[5:]), None)
            if p and p.get("end") in kf:
                seen |= set(kf[p["end"]]["in_frame"])
            elif p:
                seen |= set(p.get("cast", []))
        for who in s.get("cast", []):
            if who not in cast:
                errs.append(f"{sid}: unknown cast id {who}")
            elif who not in seen:
                errs.append(f"{sid}: {who} is in the scene but in neither keyframe; Kling would invent the face. "
                            f"Put them in the end keyframe (walk-in) or the start keyframe")
        line = s.get("line")
        if line:
            n = words(line.get("text"))
            if n > 12:
                errs.append(f"{sid}: line has {n} words; Kling takes one short sentence (max ~12 words)")
            elif n > d / 2 * 2.5 + 1:
                warns.append(f"{sid}: line has {n} words for a {d}s clip; it may be rushed (aim <= {int(d / 2 * 2.5)})")
            if line.get("by") not in s.get("cast", []):
                errs.append(f"{sid}: line spoken by {line.get('by')} who is not in the scene's cast")
        prev = s

    # quote: keyframes still to make + every scene not yet generated
    new_imgs = [k for k in kf.values() if k.get("made_by") not in ("photo", "real") and not k.get("file")]
    todo = [s for s in scenes if not s.get("file") and not s.get("source")]
    per_s = lambda s: rates["kling_480p_per_s"] if s.get("res") == "480p" else rates["kling_1080p_per_s"]
    usd = len(new_imgs) * 2 * rates["image"]  # two versions of every picture
    usd += sum(float(s.get("duration", 6)) * per_s(s) for s in todo)
    usd += sum(float(s.get("retake_budget_usd", 0)) for s in scenes)
    gate = float(plan.get("budget_usd", GATE))
    tgt = plan.get("target_seconds")
    if tgt and abs(total - tgt) > max(3, 0.25 * tgt):
        warns.append(f"total {total:.0f}s vs target {tgt}s (joins shave ~0.05 s, whips ~0.35 s each)")
    return {"errors": errs, "warnings": warns, "seconds": round(total, 1), "scenes": len(scenes),
            "usd_quote": round(usd, 2), "budget_usd": gate,
            "over_gate": usd > gate, "new_images": len(new_imgs), "scenes_to_generate": len(todo)}


def storyboard(plan, res):
    cast = {c["id"]: c for c in plan.get("cast", [])}
    kf = {k["id"]: k for k in plan.get("keyframes", [])}
    nm = lambda ids: ", ".join(cast[i].get("name", i) for i in ids if i in cast)
    L = [f"# {plan.get('title', 'Cameo movie')}: storyboard", "",
         f"{plan.get('format', '9:16')} · {plan.get('mood', '')} · {res['seconds']} s planned "
         f"(target {plan.get('target_seconds', '?')} s) · {res['scenes']} scenes", "",
         "| # | Where | Who | What happens | Line | Join in | Start → end frame | s |",
         "|---|---|---|---|---|---|---|---|"]
    for i, s in enumerate(plan["scenes"]):
        line = s.get("line")
        ltxt = f"{cast.get(line['by'], {}).get('name', line['by'])}: \"{line['text']}\"" if line else ""
        join = "opens" if i == 0 else (s.get("join", "cut") + (f" ({s.get('transition')})" if s.get("join") != "continuous" else ""))
        fr = (f"real clip {s['source'].get('in')}–{s['source'].get('out')} s" if s.get("source")
              else f"{s.get('start', '?')} → {s.get('end') or 'free'}")
        L.append(f"| {s['id']} | {s.get('location', '')} | {nm(s.get('cast', []))} | {s.get('action', '')} | {ltxt} | "
                 f"{join} | {fr} | {s.get('duration', 6)} |")
    L += ["", "## Keyframes", "", "| Frame | Where | Who is in it | How it's made |", "|---|---|---|---|"]
    for k in kf.values():
        L.append(f"| {k['id']} | {k.get('location', '')} | {nm(k.get('in_frame', []))} | {k.get('made_by', '')}"
                 f"{' · ' + k['note'] if k.get('note') else ''} |")
    L += ["", "## Voices", ""]
    for c in cast.values():
        L.append(f"- **{c.get('name', c['id'])}** ({c.get('kind')}): {c.get('voice', 'none')}")
    L += ["", "## Cost", "",
          f"- fal.ai: about **${res['usd_quote']}** ({res['new_images']} new pictures x 2 versions, "
          f"{res['scenes_to_generate']} Kling 4.5 scenes at about ${RATES['kling_1080p_per_s']}/s at 1080p)",
          f"- {'Over' if res['over_gate'] else 'Under'} your ${res['budget_usd']:g} budget: "
          + ("wait for the user's yes." if res['over_gate'] else "show this and start once the user confirms "
             "the cast and places.")]
    return "\n".join(L) + "\n"


def main():
    path = Path(sys.argv[1])
    plan = json.load(open(path, encoding="utf-8"))
    res = check(plan)
    (path.parent / "storyboard.md").write_text(storyboard(plan, res), encoding="utf-8")
    if "--json" in sys.argv:
        print(json.dumps(res, indent=1))
        return
    for e in res["errors"]:
        print("ERROR  ", e)
    for w in res["warnings"]:
        print("warning", w)
    print(f"{res['scenes']} scenes, {res['seconds']} s; quote about ${res['usd_quote']} on fal.ai"
          + (" -> OVER the budget: show storyboard.md and wait for a yes" if res["over_gate"]
             else " -> under the budget"))
    print("storyboard:", path.parent / "storyboard.md")
    sys.exit(1 if res["errors"] else 0)


if __name__ == "__main__":
    main()
