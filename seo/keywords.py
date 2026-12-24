"""Keyword research for the blog bot: find long-tail queries students really type, and measure how contested they are.

  1. expand     real searches from Google autocomplete (Bing as fallback), from a rotating list of seeds
  2. filter     on topic, at least 3 words, not a repeat of a guide or a queued query
  3. check      one web search per query; the result list itself (titles + addresses, read from the search tool's raw
                output, not from what the model says about it) is scored 0-100 for competition by serp_competition()
  4. rank       low competition first, weighted by our priority; anything above MAX_COMPETITION is not written
  5. de-dupe    claude-seo's serp_overlap.py: a query whose results are the same as a published guide's is dropped

No paid tool and no API key: searches run on the Claude subscription. The score says how directly the current results
answer the query. It is an estimate, not Google's own difficulty number, and there are no search volumes here.
"""
from __future__ import annotations

import datetime as dt
import json
import re
import subprocess
import sys
import urllib.parse
from pathlib import Path

VENDOR = Path(__file__).resolve().parent / "claude-seo"
MAX_COMPETITION = 45     # above this the results already answer the query well: leave it
CHECKS_PER_RUN = 10      # web searches per run
RECHECK_DAYS = 90
BROWSER_UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) "
              "Chrome/131.0.0.0 Safari/537.36")

SEEDS = [
    "site analysis sheet", "site analysis diagram", "site analysis architecture", "sun path diagram", "bubble diagram architecture",
    "zoning diagram architecture", "circulation diagram architecture", "massing diagram architecture", "figure ground map",
    "architecture case study sheet", "precedent study architecture", "architecture concept statement", "architecture concept sheet",
    "architecture concept diagram", "architecture presentation board", "architecture sheet layout", "architecture sheet composition",
    "architecture competition board", "interior design presentation board", "landscape architecture presentation board",
    "urban design presentation board", "architecture jury", "architecture final review", "architecture thesis sheets",
    "architecture thesis book", "architecture thesis report", "architecture student portfolio", "architecture internship portfolio",
    "first year architecture portfolio", "masters architecture portfolio", "architecture portfolio table of contents",
    "architecture resume", "architecture cover letter", "sketch to cad", "convert hand drawn floor plan to", "convert image to dwg",
    "sketch to render ai", "ai for architecture students", "ai site analysis", "render floor plan", "render section photoshop",
    "exploded axonometric", "section perspective", "architecture elevation rendering", "architecture entourage",
    "architecture collage", "architecture line weights", "architecture fonts", "architecture color palette",
    "architecture site model", "architecture model making", "rhino to illustrator", "revit presentation", "sketchup layout architecture",
]
ON_TOPIC = re.compile(r"architect|site analysis|site plan|site model|bubble diagram|zoning diagram|sun path|figure ground|"
                      r"floor ?plan|axonometric|section perspective|presentation board|to (cad|dwg|autocad|dxf)|sketch to render|"
                      r"\brhino\b|\brevit\b|sketchup|line ?weight")
OFF_TOPIC = re.compile(r"software architecture|enterprise|solution architect|data architect|cloud|network|computer|syllabus|\bexams?\b|"
                       r"\bjobs?\b|salary|schedule|committee|\blego\b|\bkits?\b|near me|crack|torrent|login|price|\bcost|coupon|"
                       r"reddit|pinterest|quora|issuu|\b20(1\d|2[0-5])\b|landscape lighting|minecraft|\bsims\b|\bbible\b|\bheart\b|for sale|"
                       # a written guide can't be a file or a tool
                       r"\btemplates?\b|\bpdf\b|\bdownload\b|\bpsd\b|\bpng\b|\bvectors?\b|\bapk\b|\bgenerators?\b|\bmaker\b|"
                       r"\bonline\b|\bwebsites?\b|\bapp\b|\bsoftware\b")
STOP = set("a an and are as at be by do for from how i in into is it my of on or our that the their this to using what when "
           "which who why with without you your vs best good make making made get architecture architectural architect "
           "architects architecturally students student explained guide".split())
STRONG = ("adobe.com", "autodesk.com", "archdaily.com", "architizer.com", "canva.com", "wikipedia.org", "dezeen.com",
          "illustrarch.com", "coursera.org", "indeed.com", "sketchup.com", "rhino3d.com", "firstinarchitecture.co.uk",
          "visualizingarchitecture.com", "lifeofanarchitect.com", "re-thinkingthefuture.com", "miro.com", "chaos.com")
WEAK = ("pinterest.", "reddit.com", "quora.com", "fiverr.com", "upwork.com", "etsy.com", "scribd.com", "issuu.com",
        "slideshare.net", "behance.net", "youtube.com", "facebook.com", "instagram.com", "tiktok.com", "medium.com",
        "academia.edu", "coursehero.com", "studocu.com", "amazon.", "udemy.com", "freepik.com", "dreamstime.com")


def stem(w: str) -> str:
    for suf in ("ings", "ing", "ies", "es", "ed", "s"):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            w = w[: -len(suf)] + ("y" if suf == "ies" else "")
            break
    return w[:-1] if w.endswith("e") and len(w) > 4 else w


def tokens(text: str) -> set[str]:
    return {stem(w) for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP and len(w) > 1}


def coverage(query: str, text: str) -> float:
    """Share of the query's own words (not 'architecture', not 'how to') that appear in the text."""
    q = tokens(query)
    return len(q & tokens(text)) / len(q) if q else 0.0


def same_query(a: str, b: str) -> bool:
    x, y = tokens(a), tokens(b)
    return bool(x and y) and len(x & y) / len(x | y) >= 0.75


# ------------------------------------------------------------------ 1-2. expand and filter

def week_seeds(n: int = 18) -> list[str]:
    start = (dt.date.today().toordinal() * n // 2) % len(SEEDS)
    return [SEEDS[(start + i) % len(SEEDS)] for i in range(n)]


def suggestions(seed: str, get) -> list[str]:
    q = urllib.parse.quote(seed)
    for url in (f"https://suggestqueries.google.com/complete/search?client=firefox&hl=en&gl=us&q={q}",
                f"https://api.bing.com/osjson.aspx?mkt=en-US&query={q}"):
        try:
            got = [s.strip().lower() for s in json.loads(get(url, BROWSER_UA))[1]]
            if got:
                return got
        except Exception:
            continue
    return []


def is_candidate(q: str, known: list[str]) -> bool:
    return (3 <= len(q.split()) <= 9 and q.isascii() and bool(ON_TOPIC.search(q)) and not OFF_TOPIC.search(q)
            and len(tokens(q)) >= 1 and not any(same_query(q, k) for k in known))


def discover(topics: dict, guide_titles: list[str], get, today: str, limit: int = 25) -> list[str]:
    """New real searches -> the backlog, as priority 1 until a search check says more."""
    known = [t["query"] for t in topics["items"]] + guide_titles
    added: list[str] = []
    for seed in week_seeds():
        for s in suggestions(seed, get)[:10]:
            if len(added) >= limit:
                return added
            if s != seed and is_candidate(s, known):
                topics["items"].append({"query": s, "cluster": "signals", "status": "pending", "priority": 1,
                                        "source": "autocomplete", "added": today})
                known.append(s)
                added.append(s)
    return added


# ------------------------------------------------------------------ 3. check the competition

def parse_searches(stream: str) -> dict[str, list[dict]]:
    """The Claude CLI's stream-json output -> {query: [{title, url}]}, from the search tool's own results."""
    asked: dict[str, str] = {}
    out: dict[str, list[dict]] = {}
    for line in stream.splitlines():
        try:
            d = json.loads(line)
        except ValueError:
            continue
        if d.get("type") not in ("assistant", "user"):
            continue
        content = d.get("message", {}).get("content")
        for b in content if isinstance(content, list) else []:
            if not isinstance(b, dict):
                continue
            if b.get("type") == "tool_use" and b.get("name") == "WebSearch":
                asked[b["id"]] = str(b.get("input", {}).get("query", "")).strip().lower()
            elif b.get("type") == "tool_result" and b.get("tool_use_id") in asked:
                text = b.get("content")
                if isinstance(text, list):
                    text = " ".join(x.get("text", "") for x in text if isinstance(x, dict))
                rows: list[dict] = []
                for m in re.finditer(r"Links: (?=\[)", text or ""):
                    try:
                        rows += json.JSONDecoder().raw_decode(text[m.end():])[0]
                    except ValueError:
                        pass
                seen, uniq = set(), []
                for r in rows:
                    if isinstance(r, dict) and str(r.get("url", "")).startswith("http") and r["url"] not in seen:
                        seen.add(r["url"])
                        uniq.append({"title": str(r.get("title", "")), "url": r["url"]})
                if uniq:
                    out[asked[b["tool_use_id"]]] = uniq
    return out


def result_strength(query: str, r: dict) -> float:
    """0 = this result doesn't answer the query, 1 = a strong site with a page made for it."""
    u = urllib.parse.urlsplit(r["url"].lower())
    text = f"{r['title']} {urllib.parse.unquote(u.path)}"
    cov = coverage(query, text)
    fit = 1.0 if cov >= 0.99 else 0.6 if cov >= 0.66 else 0.2 if cov >= 0.5 else 0.0
    if not ON_TOPIC.search(f"{text} {u.netloc}".replace("-", " ").lower()):
        fit *= 0.4      # right words, other subject (software architecture, business templates)
    site = 1.0 if any(u.netloc.endswith(s) for s in STRONG) else 0.3 if any(s in u.netloc for s in WEAK) else 0.75
    if u.path.endswith((".pdf", ".docx", ".ppt", ".pptx")):
        site = min(site, 0.4)
    return fit * site


def serp_competition(query: str, results: list[dict]) -> int | None:
    """0 (nobody answers it) to 100 (strong sites with a page for exactly this). None: too few results to judge."""
    top = [r for r in results if "archistudioai.com" not in r["url"] and "findgreatarchitecture.com" not in r["url"]][:10]
    if len(top) < 5:
        return None
    # A handful of good answers is enough to make a query hard, so the best five count, not the average of all ten.
    best = sorted((result_strength(query, r) for r in top), reverse=True)[:5]
    return round(100 * sum(best) / 5)


def fresh(t: dict) -> bool:
    c = t.get("checked")
    return bool(c) and (dt.date.today() - dt.date.fromisoformat(c)).days < RECHECK_DAYS


def opportunity(t: dict) -> float:
    return (100 - t.get("competition", 100)) * (0.7 + 0.15 * t.get("priority", 1))


def check(topics: dict, search, today: str, n: int = CHECKS_PER_RUN) -> int:
    """Search the next n unchecked queries (highest priority first) and store results + score on the topic."""
    todo = sorted((t for t in topics["items"] if t["status"] == "pending" and not fresh(t)),
                  key=lambda t: -t.get("priority", 1))[:n]
    if not todo:
        return 0
    got = search([t["query"] for t in todo])
    done = 0
    for t in todo:
        rows = got.get(t["query"].lower())
        score = serp_competition(t["query"], rows) if rows else None
        if score is None:
            continue
        t.update({"competition": score, "checked": today, "serp": [r["url"] for r in rows[:10]]})
        done += 1
    return done


# ------------------------------------------------------------------ 4-5. rank and de-dupe

def drop_overlaps(topics: dict) -> list[str]:
    """claude-seo's serp_overlap.py: 7+ shared results out of 10 with a published guide = the same page to Google."""
    done = [t for t in topics["items"] if t["status"] == "done" and len(t.get("serp", [])) >= 5]
    pend = sorted((t for t in topics["items"] if t["status"] == "pending" and len(t.get("serp", [])) >= 5),
                  key=opportunity, reverse=True)[:20]
    if not pend or len(done) + len(pend) < 2:
        return []
    payload = {"serps": [{"keyword": t["query"], "urls": t["serp"]} for t in done + pend]}
    r = subprocess.run([sys.executable, str(VENDOR / "scripts" / "serp_overlap.py"), "-"], input=json.dumps(payload),
                       capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        raise RuntimeError(f"serp_overlap.py: {(r.stderr or r.stdout)[-300:]}")
    m = json.loads(r.stdout)["serp_matrix"]
    names, rows = m["keywords"], m["scores"]
    if names != [s["keyword"] for s in payload["serps"]]:
        raise RuntimeError("serp_overlap.py returned the queries in another order")
    dropped, kept = [], list(range(len(done)))
    for i, t in enumerate(pend, start=len(done)):   # best first, so of two twins the better one stays
        twin = next((k for k in kept if (rows[i][k] or 0) >= 7), None)
        if twin is None:
            kept.append(i)
        else:
            t.update({"status": "skipped", "note": f"same search results as: {names[twin]}"})
            dropped.append(t["query"])
    return dropped


def shortlist(topics: dict, n: int = 8) -> list[dict]:
    ok = [t for t in topics["items"] if t["status"] == "pending" and t.get("competition") is not None
          and t["competition"] <= MAX_COMPETITION and not t.get("failed")]
    return sorted(ok, key=opportunity, reverse=True)[:n]
