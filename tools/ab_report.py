#!/usr/bin/env python3
"""Read the A/B tests in ab.js and say, in plain words, how each one stands (owner, 26 Dec 2026).

    python3 tools/ab_report.py              every test in ab.js
    python3 tools/ab_report.py hero-facts   one test
    python3 tools/ab_report.py --site       time on page and reading depth for every page, last 30 days

The numbers are GoatCounter's (archistudio.goatcounter.com): visitors, counted without cookies. This reads them with
the read-only token in the Mac Keychain, the same one the daily SEO report uses. The owner adds it once:
    sh ~/FindGreatArchitecture/seo-hq/tools/setup_keys.sh goatcounter
The token is never printed and never written to a file.

How a result is judged (written down before any test started, so the rule can't bend to the result):
  - The main number is "start": of the visitors who saw a version, how many began the tool.
  - A test runs at least 14 full days, so both versions see every weekday twice.
  - No verdict before each version has 300 visitors AND the two versions have 40 starts between them.
  - B wins when the chance that B is truly better is 95% or more; A stays when it is 5% or less; in between, keep running.
    At the end date with no winner, A stays (the page as it was) and the test is logged as "no clear difference".
  - "checkout" and "paid" are watched as a guard: a version that starts more people but sells less does not win.
"""
import datetime as dt, json, random, re, subprocess, sys, time, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = "https://archistudio.goatcounter.com/api/v0"
GOALS = ["seen", "start", "checkout", "paid", "stay30", "read50"]
MIN_DAYS, MIN_SEEN, MIN_STARTS = 14, 300, 40


def token():
    r = subprocess.run(["security", "find-generic-password", "-a", "seo", "-s", "seo-goatcounter-archi", "-w"], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ""


def tests():
    """The TESTS list in ab.js is the one place a test is written."""
    js = (ROOT / "ab.js").read_text(encoding="utf-8")
    block = js[js.index("var TESTS = ["):js.index("];", js.index("var TESTS = ["))]
    return [dict(id=i, page=p, start=s, end=e) for i, p, s, e in
            re.findall(r"\{\s*id:\s*'([a-z0-9-]+)',\s*page:\s*'([a-z-]+)',\s*start:\s*'([0-9-]+)',\s*end:\s*'([0-9-]+)'\s*\}", block)]


def hits(tok, start, end):
    """Every counted path between two dates with its visitors: {path: visitors}. GoatCounter gives 100 at a time."""
    out, skip = {}, []
    while True:
        q = [("start", start + "T00:00:00Z"), ("end", end + "T23:59:59Z"), ("limit", "100")] + [("exclude_paths", str(i)) for i in skip]
        req = urllib.request.Request(API + "/stats/hits?" + urllib.parse.urlencode(q), headers={"Authorization": "Bearer " + tok})
        with urllib.request.urlopen(req, timeout=30) as r:
            j = json.load(r)
        rows = j.get("hits") or []
        for h in rows:
            out[h["path"].lstrip("/")] = h.get("count", 0)
            skip.append(h["path_id"])
        if not j.get("more") or not rows:
            return out
        time.sleep(0.3)


def chance_b_better(a_yes, a_all, b_yes, b_all, n=40000):
    """How likely B's true rate is above A's, given what was seen (two Beta curves, compared by drawing from each)."""
    rnd = random.Random(7)
    return sum(rnd.betavariate(1 + b_yes, 1 + b_all - b_yes) > rnd.betavariate(1 + a_yes, 1 + a_all - a_yes) for _ in range(n)) / n


def pct(y, n):
    return f"{100 * y / n:.1f}%" if n else "–"


def judge(t, counts, today):
    a, b = (dict((g, counts.get(f"ab/{t['id']}/{v}/{g}", 0)) for g in GOALS) for v in "AB")
    start, end = dt.date.fromisoformat(t["start"]), dt.date.fromisoformat(t["end"])
    days = max(0, (min(today, end) - start).days + (1 if today >= start else 0))
    lines = [f"Test: {t['id']}  (page: {t['page']}, {t['start']} to {t['end']}, day {days} of {(end - start).days + 1})",
             f"  {'':10}{'A (as it is)':>16}{'B (the change)':>18}"]
    for g in GOALS:
        if g == "seen":
            lines.append(f"  {'saw it':10}{a[g]:>16}{b[g]:>18}")
        else:
            lines.append(f"  {g:10}{str(a[g]) + '  ' + pct(a[g], a['seen']):>16}{str(b[g]) + '  ' + pct(b[g], b['seen']):>18}")
    if today < start:
        verdict = "Not started yet."
    elif days < MIN_DAYS or min(a["seen"], b["seen"]) < MIN_SEEN or a["start"] + b["start"] < MIN_STARTS:
        need = []
        if days < MIN_DAYS: need.append(f"{MIN_DAYS - days} more days")
        if min(a["seen"], b["seen"]) < MIN_SEEN: need.append(f"{MIN_SEEN - min(a['seen'], b['seen'])} more visitors on the smaller side")
        if a["start"] + b["start"] < MIN_STARTS: need.append(f"{MIN_STARTS - a['start'] - b['start']} more starts")
        verdict = "Too early to say. Needs " + ", ".join(need) + "."
        if today > end: verdict = "Ended without enough visitors to tell. Keep A; run it longer or test a bigger change."
    else:
        p = chance_b_better(a["start"], a["seen"], b["start"], b["seen"])
        sells_less = b["seen"] and a["seen"] and b["paid"] / b["seen"] < 0.8 * a["paid"] / a["seen"] and a["paid"] >= 5
        if p >= 0.95 and not sells_less: verdict = f"B wins: {min(p, 0.99):.0%} chance it is truly better at getting people started. Make B the page."
        elif p >= 0.95: verdict = f"B starts more people ({p:.0%}) but sells clearly less. Do not switch; look at why."
        elif p <= 0.05: verdict = f"A stays: only {max(p, 0.01):.0%} chance B is better. Drop B."
        elif today > end: verdict = f"Ended with no clear difference ({p:.0%} chance B is better). Keep A."
        else: verdict = f"No clear winner yet ({p:.0%} chance B is better). Keep running."
    return "\n".join(lines + ["  -> " + verdict])


def site(counts):
    pages = sorted({p.split("/")[2] for p in counts if p.startswith(("site/stay/", "site/read/"))})
    rows = ["Time on page and reading, last 30 days (visitors):", f"  {'page':22}{'stayed 30 s':>12}{'stayed 2 min':>14}{'read half':>11}"]
    for p in pages:
        rows.append(f"  {p:22}{counts.get(f'site/stay/{p}/30s', 0):>12}{counts.get(f'site/stay/{p}/2m', 0):>14}{counts.get(f'site/read/{p}/50', 0):>11}")
    return "\n".join(rows if pages else rows[:1] + ["  nothing counted yet"])


def main():
    tok = token()
    if not tok:
        sys.exit("No GoatCounter token in the Keychain yet. The owner adds it once:\n  sh ~/FindGreatArchitecture/seo-hq/tools/setup_keys.sh goatcounter")
    today = dt.datetime.now(dt.timezone.utc).date()
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--site" in sys.argv:
        print(site(hits(tok, (today - dt.timedelta(days=30)).isoformat(), today.isoformat())))
        return
    for t in tests():
        if args and t["id"] not in args:
            continue
        if today < dt.date.fromisoformat(t["start"]):
            print(judge(t, {}, today) + "\n")
            continue
        print(judge(t, hits(tok, t["start"], min(today.isoformat(), t["end"])), today) + "\n")


if __name__ == "__main__":
    main()
