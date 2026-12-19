#!/usr/bin/env python3
"""Mac side of X in browser mode (X_MODE=browser).

GitHub makes the day's X post (4 slides + text, in the run's "carousel" artifact). A scheduled task in the Claude
desktop app runs on the owner's Mac about 1.5 hours later. It uses this helper to fetch that post, then posts it
through X's own composer in Chrome (Claude in Chrome), then records the post here so the same run is never posted twice.

    python3 x_poster.py next [--branch main] [--to social/out/x-post]
                                                   # prints JSON: the post to make, or {"skip": "<why>"}
    python3 x_poster.py record --run ID --url URL  # after posting (or --status failed --note "...")
    python3 x_poster.py lock --who carousel        # take the shared Chrome-X lock (exit 1 if someone else holds it)
    python3 x_poster.py unlock --who carousel

Rules it enforces:
- only a run that started within the last 20 hours: a day the Mac was off is skipped, never posted late or doubled up;
- never the same run twice (log.jsonl);
- at most one X post a day from this bot.

Everything lives in ~/Library/Application Support/archistudio-carousel/ (no tokens: gh uses the owner's own login).
The lock (~/.claude/locks/chrome-x) is shared with any other session that drives X in the same Chrome.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO = "akshatpagariya909-svg/archistudio-site"
WORKFLOW = "daily-carousel.yml"
HOME = Path.home()
STORE = HOME / "Library" / "Application Support" / "archistudio-carousel"
LOG = STORE / "log.jsonl"
LOCK = HOME / ".claude" / "locks" / "chrome-x"
MAX_AGE_H = 20
STALE_LOCK_MIN = 90


def now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)


def gh(*args: str) -> str:
    return subprocess.run(["gh", *args], capture_output=True, text=True, check=True).stdout


def log_rows() -> list[dict]:
    if not LOG.exists():
        return []
    return [json.loads(l) for l in LOG.read_text(encoding="utf-8").splitlines() if l.strip()]


def out(obj: dict) -> int:
    print(json.dumps(obj, ensure_ascii=False, indent=1))
    return 0


def cmd_next(a) -> int:
    rows = log_rows()
    done_runs = {str(r["run_id"]) for r in rows if r.get("status") == "posted"}
    today = now().date().isoformat()
    if not a.allow_second and any(r.get("status") == "posted" and r.get("posted_at", "")[:10] == today for r in rows):
        return out({"skip": f"already posted on X today ({today}, UTC)"})
    runs = json.loads(gh("run", "list", "-R", REPO, "--workflow", WORKFLOW, "--branch", a.branch, "--limit", "10",
                         "--json", "databaseId,createdAt,status,conclusion,event"))
    fresh = [r for r in runs if r["status"] == "completed"
             and now() - dt.datetime.fromisoformat(r["createdAt"].replace("Z", "+00:00")) < dt.timedelta(hours=MAX_AGE_H)]
    if not fresh:
        return out({"skip": f"no finished carousel run on {a.branch} in the last {MAX_AGE_H} hours"})
    for r in fresh:  # newest first
        rid = str(r["databaseId"])
        if rid in done_runs:
            return out({"skip": f"run {rid} is already posted on X"})
        dest = STORE / "runs" / rid
        if not (dest / "ok").exists():
            if dest.exists():
                shutil.rmtree(dest)
            dest.mkdir(parents=True)
            try:
                gh("run", "download", rid, "-R", REPO, "-n", "carousel", "-D", str(dest))
            except subprocess.CalledProcessError:
                shutil.rmtree(dest)
                continue  # no artifact (e.g. insights run)
            (dest / "ok").write_text("")
        found = sorted(dest.glob("*/x/x.json"))
        if not found:
            continue  # dry run, checks failed, or X was not in browser mode
        info = json.loads(found[-1].read_text(encoding="utf-8"))
        # Chrome may only upload files from the session's own folder: copy the slides there (social/out/ is git-ignored)
        xdir = Path(a.to).resolve() / rid
        xdir.mkdir(parents=True, exist_ok=True)
        for n in info["images"]:
            shutil.copy(found[-1].parent / n, xdir / n)
        return out({"run_id": rid, "run_url": f"https://github.com/{REPO}/actions/runs/{rid}", "date": info["date"],
                    "title": info.get("title"), "topic_key": info.get("topic_key"), "text": info["text"],
                    "images": [str(xdir / n) for n in info["images"]], "ai_images": bool(info.get("ai_images"))})
    return out({"skip": f"no X post was made by the carousel runs of the last {MAX_AGE_H} hours"})


def cmd_record(a) -> int:
    STORE.mkdir(parents=True, exist_ok=True)
    row = {"run_id": str(a.run), "status": a.status, "url": a.url or "", "note": a.note or "",
           "posted_at": now().isoformat(timespec="seconds")}
    with LOG.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    return out(row)


def cmd_lock(a) -> int:
    LOCK.parent.mkdir(parents=True, exist_ok=True)
    info = LOCK / "owner.json"
    try:
        LOCK.mkdir()
    except FileExistsError:
        try:
            held = json.loads(info.read_text())
            age = now() - dt.datetime.fromisoformat(held["since"])
        except Exception:
            held, age = {}, dt.timedelta(minutes=STALE_LOCK_MIN + 1)
        if age < dt.timedelta(minutes=STALE_LOCK_MIN) and held.get("who") != a.who:
            print(json.dumps({"locked": False, "held_by": held.get("who"), "since": held.get("since")}))
            return 1
    info.write_text(json.dumps({"who": a.who, "since": now().isoformat(timespec="seconds"), "pid": os.getpid()}))
    print(json.dumps({"locked": True, "who": a.who}))
    return 0


def cmd_unlock(a) -> int:
    info = LOCK / "owner.json"
    try:
        held = json.loads(info.read_text())
    except Exception:
        held = {}
    if held and held.get("who") != a.who:
        print(json.dumps({"unlocked": False, "held_by": held.get("who")}))
        return 1
    shutil.rmtree(LOCK, ignore_errors=True)
    print(json.dumps({"unlocked": True}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("next")
    n.add_argument("--branch", default="main")
    n.add_argument("--to", default="social/out/x-post", help="where to copy the slides (inside the session's folder)")
    n.add_argument("--allow-second", action="store_true", help="test only: allow a second post the same day")
    r = sub.add_parser("record")
    r.add_argument("--run", required=True)
    r.add_argument("--url", default="")
    r.add_argument("--status", default="posted", choices=["posted", "failed", "skipped"])
    r.add_argument("--note", default="")
    for name in ("lock", "unlock"):
        p = sub.add_parser(name)
        p.add_argument("--who", required=True)
    a = ap.parse_args()
    return {"next": cmd_next, "record": cmd_record, "lock": cmd_lock, "unlock": cmd_unlock}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
