"""Blog pipeline for archistudioai.com/guides/: three researched guides a week, with nobody in the loop.

Runs in GitHub Actions (.github/workflows/daily-guide.yml) on Monday, Wednesday and Friday nights; the nights after are
catch-ups that stop at once unless the guide before them is missing (--if-due).

  1. research  seo/keywords.py: real searches from autocomplete (+ Search Console when connected) refill the backlog, and
               the next queries are searched and scored for competition. Only low-competition queries go on
  2. plan      Claude ranks the shortlist and picks three: today's query and two spares
  3. brief     claude-seo's content-brief method (seo/claude-seo/): read what ranks, find what it leaves out, outline
  4. write     Claude writes seo/drafts/<slug>.html (an HTML fragment) from the brief, and links to it from 2-3 older
               guides. The pipeline wraps the fragment in the page template of a live guide -> guides/<slug>/index.html
  5. check     code checks (structure, length, FAQ, keyword placement, links, prices, scope), claude-seo's
               content_quality.py, then a second Claude review; the writer fixes what they list (4 tries). If a query
               still fails, the next spare is written instead. A guide that fails is never published
  6. publish   guides/index.html, sitemap.xml, llms.txt; commit, push to main (GitHub Pages), IndexNow, summary

    python3 seo/pipeline.py                 # the real thing (commits and pushes; CI only)
    python3 seo/pipeline.py --dry-run       # research + write + check: no commit, push, IndexNow or email
    python3 seo/pipeline.py --research-only # refresh the backlog scores and print the shortlist
    python3 seo/pipeline.py --query "..."   # write this backlog query
    python3 seo/pipeline.py --mode refresh  # expand a weak guide instead (needs Search Console data)
    python3 seo/pipeline.py --render-only <slug>   # re-render guides/<slug>/ from seo/drafts/<slug>.html (debug)

Claude runs through the Claude Code CLI (`claude -p`) on the owner's subscription: CLAUDE_CODE_OAUTH_TOKEN in CI
(from `claude setup-token`), the local login on a laptop. An Anthropic API key is never used: ANTHROPIC_API_KEY is
removed from the CLI's environment so nothing can bill the API by accident.

Env: CLAUDE_CODE_OAUTH_TOKEN, RESEND_API_KEY + NOTIFY_EMAIL (+ SEO_FROM), or GMAIL_ADDRESS + GMAIL_APP_PASSWORD,
GSC_SERVICE_ACCOUNT_JSON + GSC_SITE, SEO_WRITER_MODEL / SEO_REVIEW_MODEL.
"""
from __future__ import annotations

import argparse
import datetime as dt
import difflib
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import keywords as kw  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SEO = ROOT / "seo"
GUIDES = ROOT / "guides"
DRAFTS = SEO / "drafts"
TOPICS = SEO / "topics.json"
IMAGES = SEO / "images.json"
SITE = "https://archistudioai.com"
HOST = "archistudioai.com"
REF_SLUG = "architecture-jury-presentation-tips"   # the live guide whose page template every new guide copies
TODAY = dt.date.today().isoformat()
WRITER_MODEL = os.environ.get("SEO_WRITER_MODEL", "opus")
REVIEW_MODEL = os.environ.get("SEO_REVIEW_MODEL", "sonnet")
MAX_TRIES = 4
MAX_LINKS = 3             # links to other sites; a topic in seo/topics.json can ask for more with "max_links"
MAX_TOPICS = 3            # today's query + two spares
LAST_START_MINUTES = 70   # no new topic after this many minutes, so the run ends inside the workflow's time limit
MIN_FACTS = 4             # facts the editor must verify itself before a guide can pass
MIN_QUALITY = 70          # claude-seo content_quality.py, 0-100 (the live guides score 77-97)
WORDS_MIN, WORDS_MAX = 1100, 1950  # hard gate; the writer aims for 1,300-1,650
GROUPS = ["Boards", "Drawings", "Juries", "Decks", "Portfolios", "Tools"]
ALLOWED_PRICES = {"$6.49", "$9.34", "US$6.49", "US$9.34", "₹499", "₹749", "$14.49", "US$14.49"}   # 14.49 = AI Portfolio Generator
BANNED = ["in today's", "delve", "unlock", "game-changer", "game changer", "seamless", "effortless", "elevate your",
          "revolutioniz", "revolutionis", "look no further", "in this article, we", "in this guide, we", "ultimate guide",
          "fast-paced world", "whether you're a seasoned"]
ALLOWED_TAGS = {"p", "h2", "h3", "ul", "ol", "li", "b", "strong", "em", "i", "a", "table", "caption", "thead", "tbody",
                "tr", "th", "td", "figure", "section", "br", "code", "div"}
UA = "Mozilla/5.0 (compatible; ArchiStudioGuideBot/1.0; +https://archistudioai.com/guides/)"
IN_CI = os.environ.get("GITHUB_ACTIONS") == "true"
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]


def log(*a) -> None:
    print(f"[{dt.datetime.now():%H:%M:%S}]", *a, flush=True)


# ------------------------------------------------------------------ helpers

def http_get(url: str, timeout: int = 20, ua: str | None = None) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": ua or UA, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def http_json(url: str, data: dict, headers: dict, timeout: int = 30) -> tuple[int, str]:
    req = urllib.request.Request(url, data=json.dumps(data).encode(), method="POST",
                                 headers={"Content-Type": "application/json; charset=utf-8", "User-Agent": UA, **headers})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read().decode(errors="replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode(errors="replace")


def claude(prompt: str, model: str, tools: str, timeout: int = 2400, stream: bool = False) -> str:
    """One headless Claude Code run on the subscription. Never an API key."""
    if IN_CI and not os.environ.get("CLAUDE_CODE_OAUTH_TOKEN"):
        raise SystemExit("CLAUDE_CODE_OAUTH_TOKEN is not set (run `claude setup-token` and add it as a repo secret)")
    env = {k: v for k, v in os.environ.items()
           if k not in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "CLAUDE_CODE_USE_BEDROCK", "CLAUDE_CODE_USE_VERTEX")}
    args = [shutil.which("claude") or "claude", "-p", "--output-format", "stream-json" if stream else "text", "--model", model,
            "--tools", tools, "--allowedTools", tools, "--permission-mode", "acceptEdits",
            "--strict-mcp-config", "--disable-slash-commands", "--setting-sources", "project",
            "--no-session-persistence"] + (["--verbose"] if stream else [])
    r = subprocess.run(args, input=prompt, capture_output=True, text=True, cwd=ROOT, timeout=timeout, env=env)
    if r.returncode != 0:
        raise RuntimeError(f"claude exited {r.returncode}: {(r.stderr or r.stdout)[-800:]}")
    return r.stdout.strip()


def parse_json(text: str) -> dict:
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        raise ValueError(f"no JSON in: {text[:300]}")
    return json.loads(m.group(0))


def strip_tags(s: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", " ", s))


def inline_text(s: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()


def words(fragment: str) -> int:
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’-]*", strip_tags(fragment)))


def human_date(iso: str) -> str:
    d = dt.date.fromisoformat(iso)
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}"


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def git(*args: str, check: bool = True) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=check).stdout


def ld_blocks(page: str) -> list[str]:
    return re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)


# ------------------------------------------------------------------ existing guides

def guide_slugs() -> list[str]:
    return sorted(p.parent.name for p in GUIDES.glob("*/index.html"))


def guide_info(slug: str) -> dict:
    page = (GUIDES / slug / "index.html").read_text(encoding="utf-8")
    h1 = re.search(r'<h1 class="big">(.*?)</h1>', page, re.S)
    desc = re.search(r'<meta name="description" content="([^"]*)"', page)
    kick = re.search(r'<p class="kicker">Guide · ([^<]+)</p>', page)
    art = next((json.loads(b) for b in ld_blocks(page) if '"Article"' in b), {})
    return {"slug": slug, "title": html.unescape(strip_tags(h1.group(1)).strip()) if h1 else slug,
            "description": html.unescape(desc.group(1)) if desc else "", "group": kick.group(1) if kick else "",
            "published": art.get("datePublished", ""), "modified": art.get("dateModified", "")}


def existing_guides() -> list[dict]:
    return [guide_info(s) for s in guide_slugs()]


# ------------------------------------------------------------------ signals

# How students phrase it (24 Dec 2026 check of ~8,400 suggestions): "sheet", "examples", "ai", "template", then "how to".
def web_search(queries: list[str]) -> dict[str, list[dict]]:
    """Result lists for many queries, on the subscription. Read from the search tool's output, not Claude's summary."""
    def one(chunk: list[str]) -> dict[str, list[dict]]:
        prompt = ("Run the WebSearch tool once for each of these queries, exactly as written, then reply with the word "
                  "DONE. Do nothing else.\n" + "\n".join(chunk))
        try:
            return kw.parse_searches(claude(prompt, REVIEW_MODEL, "WebSearch", timeout=400, stream=True))
        except Exception as e:
            log("search batch failed:", e)
            return {}
    out: dict[str, list[dict]] = {}
    with ThreadPoolExecutor(3) as ex:
        for got in ex.map(one, [queries[i:i + 5] for i in range(0, len(queries), 5)]):
            out.update(got)
    return out


def research(topics: dict, gsc: list[dict]) -> list[dict]:
    """Refill the backlog, score the next queries, and return the low-competition shortlist (best first)."""
    titles = [g["title"] for g in existing_guides()]
    known = [t["query"] for t in topics["items"]] + titles
    for r in sorted(gsc, key=lambda r: -r["impressions"]):   # searches Google already shows us for, without a good page
        q = r["query"].lower()
        if r["position"] > 8 and r["impressions"] >= 5 and kw.is_candidate(q, known):
            topics["items"].append({"query": q, "cluster": "signals", "status": "pending", "priority": 3,
                                    "source": "search console", "added": TODAY})
            known.append(q)
    new = kw.discover(topics, titles, lambda url, ua: http_get(url, timeout=10, ua=ua), TODAY)
    log(f"new searches from autocomplete: {len(new)}", new[:8])
    for _ in range(3):
        log("searches checked:", kw.check(topics, web_search, TODAY))
        if len(kw.shortlist(topics)) >= 4:
            break
    try:
        log("dropped, same results as another guide or query:", kw.drop_overlaps(topics) or "none")
    except Exception as e:
        log("overlap check failed (not fatal):", e)
    short = kw.shortlist(topics)
    for t in short:
        log(f"  competition {t['competition']:>3}/100  priority {t.get('priority', 1)}  {t['query']}")
    return short


def search_console() -> list[dict]:
    raw = os.environ.get("GSC_SERVICE_ACCOUNT_JSON")
    if not raw:
        return []
    try:
        from google.auth.transport.requests import Request
        from google.oauth2 import service_account
        creds = service_account.Credentials.from_service_account_info(
            json.loads(raw), scopes=["https://www.googleapis.com/auth/webmasters.readonly"])
        creds.refresh(Request())
        site = urllib.parse.quote(os.environ.get("GSC_SITE") or f"sc-domain:{HOST}", safe="")
        end = dt.date.today() - dt.timedelta(days=2)
        status, body = http_json(f"https://www.googleapis.com/webmasters/v3/sites/{site}/searchAnalytics/query",
                                 {"startDate": (end - dt.timedelta(days=28)).isoformat(), "endDate": end.isoformat(),
                                  "dimensions": ["query", "page"], "rowLimit": 1000},
                                 {"Authorization": f"Bearer {creds.token}"})
        if status != 200:
            log("search console", status, body[:300])
            return []
        return [{"query": r["keys"][0], "page": r["keys"][1], "impressions": r["impressions"], "clicks": r["clicks"],
                 "position": round(r["position"], 1)} for r in json.loads(body).get("rows", [])]
    except Exception as e:
        log("search console failed", e)
        return []


# ------------------------------------------------------------------ plan

def slugify(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:60].strip("-")


def pick_related(choice: dict, guides: list[dict]) -> list[str]:
    have = {g["slug"] for g in guides}
    rel = [s for s in choice.get("related", []) if s in have][:4]
    if len(rel) < 3:  # top up from the same index group, then anything
        for g in [g for g in guides if g["group"] == choice["group"]] + guides:
            if g["slug"] not in rel and len(rel) < 3:
                rel.append(g["slug"])
    return rel


def plan_new(topics: dict, gsc: list[dict], short: list[dict]) -> list[dict]:
    """The shortlist -> up to MAX_TOPICS assignments, best first."""
    guides = existing_guides()
    gsc_q = sorted(({"q": r["query"], "imp": r["impressions"], "pos": r["position"]} for r in gsc),
                   key=lambda r: -r["imp"])[:60]
    prompt = (SEO / "prompts" / "plan.md").read_text(encoding="utf-8").format(
        existing="\n".join(f"- {g['title']} (/guides/{g['slug']}/, group {g['group']})" for g in guides),
        shortlist="\n".join(f"- {t['query']} | competition {t['competition']}/100 | priority {t.get('priority', 1)} | "
                            f"found in: {t.get('source', '?')}\n    ranking now: " + " , ".join(t.get("serp", [])[:5])
                            for t in short),
        gsc=json.dumps(gsc_q), groups=", ".join(GROUPS), n=MAX_TOPICS)
    by_query = {t["query"].lower(): t for t in short}
    picks: list[dict] = []
    try:
        res = parse_json(claude(prompt, REVIEW_MODEL, "Read,Glob,Grep", timeout=900))
        for c in res.get("reject", []):
            t = by_query.pop(str(c.get("query", "")).strip().lower(), None)
            if t:
                t.update({"status": "skipped", "note": "planner: " + str(c.get("why", ""))[:200]})
                log("rejected:", t["query"], "|", t["note"])
        for c in res.get("picks", []):
            t = by_query.pop(str(c.get("query", "")).strip().lower(), None)
            if t:
                picks.append({**c, "query": t["query"], "cluster": t["cluster"]})
    except Exception as e:
        log("planner failed, using the shortlist order:", e)
    for t in by_query.values():    # spares, in shortlist order
        picks.append({"query": t["query"], "cluster": t["cluster"], "angle":
                      "Answer the question more concretely than the current top results."})
    taken: set[str] = set()
    for c in picks:
        slug = slugify(str(c.get("slug") or c["query"]))
        while (GUIDES / slug).exists() or slug in taken:
            slug = (slug[:54] + "-guide").strip("-") if not slug.endswith("-guide") else slug + "-2"
        taken.add(slug)
        topic = next((t for t in topics["items"] if t["query"] == c["query"]), {})
        c["max_links"] = topic.get("max_links", MAX_LINKS)
        if notes := topic.get("notes"):
            c["angle"] = f"{c.get('angle') or ''} Notes from the research (check each before using it): {notes}".strip()
        c.update({"mode": "new", "slug": slug, "angle": c.get("angle") or "",
                  "group": c.get("group") if c.get("group") in GROUPS else "Drawings"})
        c["related"] = pick_related(c, guides)
    return picks[:MAX_TOPICS]


def asked_for(topics: dict) -> list[dict]:
    """The topic marked "next": 1, 2, 3 ... in seo/topics.json (lowest first), written before anything from the shortlist.
    For topics with a date on them, such as application deadlines. Its "notes" (sources, dates) go to the writer."""
    marked = [t for t in topics["items"] if t.get("next") and t.get("status") == "pending"]
    for t in marked:
        t.setdefault("competition", -1)
    return sorted(marked, key=lambda t: t["next"])[:1]


def make_brief(choice: dict) -> str:
    """claude-seo's content-brief method -> seo/drafts/<slug>.brief.md. Returns a problem, or ''."""
    f = DRAFTS / f"{choice['slug']}.brief.md"
    f.unlink(missing_ok=True)
    prompt = (SEO / "prompts" / "brief.md").read_text(encoding="utf-8").format(
        query=choice["query"], angle=choice["angle"], slug=choice["slug"], group=choice["group"], today=TODAY,
        related=", ".join(choice["related"]), min=WORDS_MIN, max=WORDS_MAX)
    try:
        claude(prompt, WRITER_MODEL, "Read,Write,Glob,Grep,WebSearch,WebFetch", timeout=1500)
    except Exception as e:
        return f"brief failed: {e}"
    text = f.read_text(encoding="utf-8") if f.exists() else ""
    missing = [h for h in ("Search Intent", "Competitor Analysis", "Content Gaps", "Winning Outline", "Information Gain")
               if h.lower() not in text.lower()]
    if len(text.split()) < 300 or missing:
        return f"the brief is missing or incomplete ({len(text.split())} words, no: {missing})"
    return ""


def plan_refresh(topics: dict, gsc: list[dict]) -> dict | None:
    """--mode refresh: the guide with the most impressions at average position 8-30, not refreshed in the last 30 days."""
    pages: dict[str, dict] = {}
    for r in gsc:
        m = re.search(r"/guides/([a-z0-9-]+)/", r["page"])
        if not m or not (GUIDES / m.group(1) / "index.html").exists():
            continue
        p = pages.setdefault(m.group(1), {"imp": 0, "pos_w": 0.0, "queries": []})
        p["imp"] += r["impressions"]
        p["pos_w"] += r["position"] * r["impressions"]
        p["queries"].append((r["impressions"], f"{r['query']} ({r['impressions']} impressions, position {r['position']})"))
    refreshed = topics.setdefault("refreshed", {})
    best = None
    for slug, p in pages.items():
        pos = p["pos_w"] / max(p["imp"], 1)
        last = refreshed.get(slug)
        if 8 <= pos <= 30 and p["imp"] >= 30 and (not last or (dt.date.today() - dt.date.fromisoformat(last)).days > 30):
            if not best or p["imp"] > best["imp"]:
                best = {"slug": slug, "imp": p["imp"], "queries": [q for _, q in sorted(p["queries"], reverse=True)][:15]}
    if not best:
        return None
    info = guide_info(best["slug"])
    rel_html = re.search(r'<nav class="related".*?</nav>', (GUIDES / best["slug"] / "index.html").read_text(encoding="utf-8"), re.S)
    related = re.findall(r'href="\.\./([a-z0-9-]+)/"', rel_html.group(0)) if rel_html else []
    return {"mode": "refresh", "slug": best["slug"], "query": best["queries"][0].split(" (")[0], "cluster": "refresh",
            "group": info["group"] or "Drawings", "queries": best["queries"], "related": related,
            "angle": "Expand this guide so it fully answers the queries it already appears for."}


# ------------------------------------------------------------------ draft <-> page

def read_draft(slug: str) -> tuple[dict, str]:
    raw = (DRAFTS / f"{slug}.html").read_text(encoding="utf-8")
    m = re.match(r"\s*<!--meta\s*(\{.*?\})\s*-->", raw, re.S)
    if not m:
        raise ValueError("the draft must start with the <!--meta {...} --> block")
    return json.loads(m.group(1)), raw[m.end():].strip()


def split_fragment(frag: str) -> tuple[str, str, list[tuple[str, str]]]:
    """-> (lede inner html, body html, [(question, answer html)])."""
    m = re.search(r'<p class="lede">(.*?)</p>', frag, re.S)
    lede = m.group(1).strip() if m else ""
    rest = frag[m.end():] if m else frag
    f = re.search(r'<section class="gfaq"[^>]*>(.*?)</section>', rest, re.S)
    faq: list[tuple[str, str]] = []
    if f:
        for q, a in re.findall(r"<h3>(.*?)</h3>\s*<p>(.*?)</p>", f.group(1), re.S):
            faq.append((q.strip(), a.strip()))
        body = rest[:f.start()].strip()
    else:
        body = rest.strip()
    return lede, body, faq


def expand_figures(body: str, catalog: dict[str, dict]) -> str:
    def one(m: re.Match) -> str:
        src, cap = m.group(1), m.group(2).strip()
        img = catalog.get(src)
        if not img:
            return m.group(0)  # left as is; code_checks reports it
        ratio = img["width"] / img["height"]
        tall = " tall" if ratio < 1 else ""
        return (f'<figure class="gfig{tall}"><div class="gfig-pics" style="--cols:minmax(0,{ratio:.3f}fr)">'
                f'<img src="{src}" width="{img["width"]}" height="{img["height"]}" loading="lazy" decoding="async" '
                f'alt="{esc(img["alt"])}"></div><figcaption>{cap}</figcaption></figure>')
    return re.sub(r'<figure data-src="([^"]+)"\s*>(.*?)</figure>', one, body, flags=re.S)


def label_tables(body: str) -> str:
    """data-th="<column>" on every cell: phones show each table row as a labelled block (guides.css)."""
    def table(m: re.Match) -> str:
        tab = m.group(0)
        head = re.search(r"<thead>.*?</thead>", tab, re.S)
        cols = [strip_tags(c).strip() for c in re.findall(r"<th[^>]*>(.*?)</th>", head.group(0), re.S)] if head else []

        def row(r: re.Match) -> str:
            n = -1

            def cell(c: re.Match) -> str:
                nonlocal n
                n += 1
                if c.group(1) != "td" or n >= len(cols) or not cols[n]:
                    return c.group(0)
                attrs = re.sub(r'\s*data-th="[^"]*"', "", c.group(2))
                return f'<td{attrs} data-th="{html.escape(html.unescape(cols[n]), quote=True)}">'
            return re.sub(r"<(td|th)\b([^>]*)>", cell, r.group(0))
        return re.sub(r"<tr\b.*?</tr>", lambda r: row(r) if "<td" in r.group(0) else r.group(0), tab, flags=re.S)
    return re.sub(r'<table class="gtable">.*?</table>', table, body, flags=re.S)


def page_to_draft(slug: str) -> str:
    """For a refresh: the live page's guide text as a draft fragment (figures kept verbatim)."""
    page = (GUIDES / slug / "index.html").read_text(encoding="utf-8")
    info = guide_info(slug)
    title_tag = html.unescape(re.search(r"<title>(.*?)</title>", page, re.S).group(1))
    og_alt = re.search(r'<meta property="og:image:alt" content="([^"]*)"', page)
    meta = {"title": info["title"], "seo_title": title_tag, "description": info["description"],
            "og_alt": html.unescape(og_alt.group(1)) if og_alt else ""}
    lede = re.search(r'<p class="lede">(.*?)</p>', page, re.S).group(1)
    body = page.split('<aside class="gcta gcta-top"', 1)[1].split("</aside>", 1)[1]
    body = body.split('<section class="gfaq"', 1)[0].strip()
    f = re.search(r'<section class="gfaq".*?</section>', page, re.S).group(0)
    qa = re.findall(r"<h3>(.*?)</h3><p>(.*?)</p>", f, re.S)
    faq = "\n".join(f"<h3>{q}</h3>\n<p>{a}</p>" for q, a in qa)
    return (f"<!--meta\n{json.dumps(meta, ensure_ascii=False)}\n-->\n<p class=\"lede\">{lede}</p>\n{body}\n"
            f"<section class=\"gfaq\">\n{faq}\n</section>\n")


def render(slug: str, meta: dict, frag: str, group: str, related: list[str], published: str, modified: str) -> str:
    """The new page = the reference guide's page with every guide-specific part replaced."""
    ref = (GUIDES / REF_SLUG / "index.html").read_text(encoding="utf-8")
    catalog = {i["src"]: i for i in json.loads(IMAGES.read_text(encoding="utf-8"))}
    lede, body, faq = split_fragment(frag)
    body = label_tables(expand_figures(body, catalog))
    url = f"{SITE}/guides/{slug}/"
    title, seo_title, desc = meta["title"].strip(), meta["seo_title"].strip(), meta["description"].strip()
    og_alt = (meta.get("og_alt") or "").strip() or "A student's rough drawing sheets beside the finished A1 presentation board made from them"

    def sub1(pattern: str, repl: str, s: str) -> str:
        out, n = re.subn(pattern, lambda _m: repl, s, count=1, flags=re.S)
        if n != 1:
            raise RuntimeError(f"template changed: no match for {pattern[:60]}")
        return out

    p = ref
    p = sub1(r"<title>.*?</title>", f"<title>{esc(seo_title)}</title>", p)
    p = sub1(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{esc(desc)}">', p)
    p = sub1(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">', p)
    p = sub1(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{esc(seo_title)}">', p)
    p = sub1(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{esc(desc)}">', p)
    p = sub1(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">', p)
    p = sub1(r'<meta property="og:image" content="[^"]*">', f'<meta property="og:image" content="{SITE}/og.jpg?v=3">', p)   # its own picture comes later: share_picture()
    p = sub1(r'<meta property="og:image:alt" content="[^"]*">', f'<meta property="og:image:alt" content="{html.escape(og_alt, quote=False).replace(chr(34), "&quot;")}">', p)

    # JSON-LD: Article (author/publisher kept from the reference), BreadcrumbList, FAQPage
    blocks = ld_blocks(p)
    art = json.loads(next(b for b in blocks if '"@type": "Article"' in b))
    imgs = list(dict.fromkeys(SITE + s for s in re.findall(r'<img src="(/[^"]+)"', body)))
    art.update({"headline": strip_tags(title).strip(), "description": desc,
                "image": imgs + [f"{SITE}/og.jpg?v=3"],
                "url": url, "mainEntityOfPage": url, "datePublished": published, "dateModified": modified})
    crumbs = json.loads(next(b for b in blocks if '"BreadcrumbList"' in b))
    crumbs["itemListElement"][-1].update({"name": strip_tags(title).strip(), "item": url})
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": inline_text(q),
         "acceptedAnswer": {"@type": "Answer", "text": inline_text(a)}} for q, a in faq]}
    new_ld = [art, crumbs, faq_ld]
    p = re.sub(r'(<script type="application/ld\+json">.*?</script>\n?)+',
               lambda _m: "".join(f'<script type="application/ld+json">{json.dumps(o, ensure_ascii=False)}</script>\n' for o in new_ld),
               p, count=1, flags=re.S)

    p = sub1(r"<!-- Made from .*? -->", "<!-- Written by the guide bot (seo/pipeline.py). Edit this file directly; a refresh re-renders it. -->", p)
    p = sub1(r'<p class="kicker">Guide · [^<]*</p>', f'<p class="kicker">Guide · {esc(group)}</p>', p)
    p = sub1(r'<h1 class="big">.*?</h1>', f'<h1 class="big">{esc(strip_tags(title).strip())}</h1>', p)
    p = sub1(r'<p class="lede">.*?</p>', f'<p class="lede">{lede}</p>', p)
    byline = f'<p class="byline">By <a href="../../about/">Archi Studio</a> · <a href="../../how-we-make-our-guides/">How we make our guides</a> · Updated <time datetime="{modified}">{human_date(modified)}</time>'
    if published != modified:
        byline += f' · first published <time datetime="{published}">{human_date(published)}</time>'
    p = sub1(r'<p class="byline">.*?</p>', byline + "</p>", p)

    # body + FAQ: everything between the top call-to-action box and the closing one
    head, rest = p.split('<aside class="gcta gcta-top"', 1)
    top_box, after_top = rest.split("</aside>", 1)
    _, end_and_after = after_top.split('<aside class="gcta gcta-end"', 1)
    faq_html = ('<section class="gfaq" aria-labelledby="faq"><h2 id="faq">Questions students ask</h2>'
                + "".join(f"<h3>{q}</h3><p>{a}</p>" for q, a in faq) + "</section>")
    p = (head + '<aside class="gcta gcta-top"' + top_box + "</aside>\n" + body.strip() + "\n" + faq_html + "\n"
         + '<aside class="gcta gcta-end"' + end_and_after)

    infos = {g["slug"]: g for g in existing_guides()}
    rel = "".join(f'<li><a href="../{s}/">{esc(infos[s]["title"])}</a></li>' for s in related if s in infos)
    p = sub1(r'<nav class="related" aria-labelledby="rel">.*?</nav>',
             f'<nav class="related" aria-labelledby="rel"><h2 id="rel">Related guides</h2><ul>{rel}</ul></nav>', p)
    # analytics labels on the call-to-action boxes and the bottom bar
    p = p.replace(f"/{REF_SLUG}\"", f"/{slug}\"").replace(f" · {REF_SLUG}\"", f" · {slug}\"")
    if slug != REF_SLUG and re.search(rf'data-goatcounter-[a-z]+="[^"]*{REF_SLUG}', p):
        raise RuntimeError("the reference guide's analytics labels are still on the rendered page")
    return p


# ------------------------------------------------------------------ checks

def link_target(href: str, page_dir: Path) -> Path | None:
    """The repo file a site link points at, or None for external/anchor links."""
    if href.startswith(("http://", "https://", "mailto:", "#")):
        return None
    path = urllib.parse.urlparse(href).path
    target = (ROOT / path.lstrip("/")) if path.startswith("/") else (page_dir / path)
    target = Path(os.path.normpath(target))
    return target / "index.html" if (path.endswith("/") or path == "") else target


def file_hashes() -> dict[str, str]:
    out = {}
    for p in ROOT.rglob("*"):
        rel = p.relative_to(ROOT).as_posix()
        if p.is_file() and not rel.startswith((".git/", ".claude/", "node_modules/", "seo/drafts/")) and "__pycache__" not in rel:
            out[rel] = hashlib.sha1(p.read_bytes()).hexdigest()
    return out


CTA_LINK = {False: '<a href="/?ref=guides-text">Archi Studio</a>', True: '<a href="/portfolio-builder/?ref=guides-text">AI Portfolio Generator</a>'}


def draft_checks(choice: dict, meta: dict, frag: str, original_page: str = "") -> list[str]:
    probs: list[str] = []
    slug = choice["slug"]
    for k in ("title", "seo_title", "description"):
        if not str(meta.get(k, "")).strip():
            probs.append(f"the meta block is missing '{k}'")
    if len(meta.get("title", "")) > 90:
        probs.append("title is over 90 characters")
    if len(meta.get("seo_title", "")) > 60:
        probs.append(f"seo_title is {len(meta.get('seo_title', ''))} characters; keep it to 60 or fewer")
    if not 120 <= len(meta.get("description", "")) <= 165:
        probs.append(f"description is {len(meta.get('description', ''))} characters; make it 130-160")

    lede, body, faq = split_fragment(frag)
    if not lede:
        probs.append('start with an answer-first <p class="lede"> of 2-3 sentences')
    else:
        n_sent = len(re.findall(r"[.!?](\s|$)", strip_tags(lede).strip()))
        if not 2 <= n_sent <= 3:
            probs.append(f"the lede has {n_sent} sentences; make it 2-3 that answer the query directly")
    n = words(lede) + words(body) + sum(words(q) + words(a) for q, a in faq)
    lo, hi = (WORDS_MIN, WORDS_MAX) if choice.get("mode") != "refresh" else (max(WORDS_MIN, choice.get("_words", 0)), 2400)
    if not lo <= n <= hi:
        probs.append(f"the guide is {n} words (lede + body + FAQ); it must be {lo}-{hi}")
    if len(re.findall(r"<h2[ >]", body)) < 4:
        probs.append("use at least 4 <h2> sections")
    if "<h1" in frag:
        probs.append("don't use <h1>; the page already has the title")
    if not 3 <= len(faq) <= 5:
        probs.append(f'the FAQ has {len(faq)} questions; write 3-5 as <h3> + one <p> inside <section class="gfaq">')
    for q, a in faq:
        if "<a " in a:
            probs.append(f"no links inside FAQ answers ({strip_tags(q).strip()[:50]})")
        if not 2 <= len(re.findall(r"[.!?](\s|$)", strip_tags(a).strip())) <= 5:
            probs.append(f"FAQ answer to '{strip_tags(q).strip()[:50]}' should be 2-4 sentences")

    # markup: allowed tags, no classes/styles except the listed ones (figures already on the live page are kept)
    check_frag = frag.split("-->", 1)[1] if frag.lstrip().startswith("<!--meta") else frag
    for fig in re.findall(r'<figure class="gfig.*?</figure>', check_frag, re.S):
        if original_page and fig in original_page:
            check_frag = check_frag.replace(fig, "")
    for tag, attrs in re.findall(r"<([a-zA-Z0-9]+)([^>]*)>", check_frag):
        t = tag.lower()
        if t not in ALLOWED_TAGS:
            probs.append(f"<{t}> isn't allowed in the guide")
        for cls in re.findall(r'class="([^"]*)"', attrs):
            if cls not in ("lede", "gfaq", "gtable", "gtable-wrap"):
                probs.append(f'class="{cls}" isn\'t allowed')
        if re.search(r"\s(style|on\w+|id)=", attrs, re.I):
            probs.append(f"<{t}> has a style, id or event attribute; remove it")
        if t == "div" and 'class="gtable-wrap"' not in attrs:
            probs.append('the only allowed <div> is <div class="gtable-wrap"> around a table')
    if len(set(probs)) != len(probs):
        probs = list(dict.fromkeys(probs))

    low = strip_tags(frag).lower()
    for b in BANNED:
        if b in low:
            probs.append(f"remove the phrase '{b}'")
    for price in set(re.findall(r"(?:US)?\$\s?\d[\d,]*(?:\.\d+)?|₹\s?\d[\d,]*", strip_tags(frag))):
        if price.replace(" ", "") not in ALLOWED_PRICES:
            probs.append(f"price {price} isn't in seo/facts.md; remove it")

    # links
    hrefs = re.findall(r'<a [^>]*href="([^"]+)"', frag)
    cta = [h for h in hrefs if h.startswith(("/?ref=", "/portfolio-builder/")) or h in ("/", "../../")]
    pf = "portfolio" in slug   # guides about portfolios send people to that tool (tools/site_nav.py does the same for the boxes)
    if choice.get("mode") != "refresh" and len(cta) != 1:
        probs.append(f'write exactly one in-text call to action, {CTA_LINK[pf]} (found {len(cta)})')
    elif choice.get("mode") != "refresh" and cta[0].startswith("/portfolio-builder/") != pf:
        probs.append(f"this guide's in-text call to action must be {CTA_LINK[pf]}")
    guides_linked = {m for h in hrefs for m in re.findall(r"^\.\./([a-z0-9-]+)/$", h)}
    if choice.get("mode") != "refresh" and not 2 <= len(guides_linked) <= 4:
        probs.append(f"link to 2-4 existing guides in the body as ../<slug>/ (found {len(guides_linked)})")
    page_dir = GUIDES / slug
    for h in hrefs:
        if HOST in h:
            probs.append(f"use a relative link instead of {h}")
            continue
        tgt = link_target(h, page_dir)
        if tgt is not None and not tgt.exists():
            probs.append(f"link {h} doesn't resolve to a page on the site")
    external = [h for h in hrefs if h.startswith("http") and HOST not in h]
    if len(external) > (most := choice.get("max_links", MAX_LINKS)) and choice.get("mode") != "refresh":
        probs.append(f"use at most {most} external links")
    for h in external:
        try:
            http_get(h, timeout=15)
        except urllib.error.HTTPError as e:
            if e.code in (404, 410):
                probs.append(f"external link {h} returns {e.code}")
        except Exception:
            pass  # many sites block bots; only hard 404s fail
    catalog = {i["src"] for i in json.loads(IMAGES.read_text(encoding="utf-8"))}
    for src in re.findall(r'<figure data-src="([^"]+)"', frag):
        if src not in catalog:
            probs.append(f"image {src} isn't in seo/images.json")
    if len(re.findall(r"<figure data-src=", frag)) > 2:
        probs.append("use at most 2 images")
    if choice.get("mode") != "refresh":
        if not re.search(r"<table|<figure data-src=", frag):
            probs.append("show something, not only text: add a comparison or worked-example table, or a picture from seo/images.json")
        # claude-seo's keyword-density.md: the query belongs in the title, H1, description and first 100 words
        first = " ".join(strip_tags(lede + " " + body).split()[:100])
        for name, text in (("title", meta.get("title", "")), ("seo_title", meta.get("seo_title", "")),
                           ("description", meta.get("description", "")), ("first 100 words", first)):
            if kw.coverage(choice["query"], text) < 0.6:
                probs.append(f'the {name} should use the words of the search query "{choice["query"]}" naturally')
    return probs


def quality_checks(frag: str) -> list[str]:
    """claude-seo's content_quality.py on the guide's own text: filler, AI-sounding patterns, repetition."""
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "draft.html"
        f.write_text(f"<html><body><article>{frag}</article></body></html>", encoding="utf-8")
        r = subprocess.run([sys.executable, str(kw.VENDOR / "scripts" / "content_quality.py"), str(f), "--json"],
                           capture_output=True, text=True, timeout=120)
    try:
        res = json.loads(r.stdout)
        score = float(res["overall_quality"])
    except Exception:
        raise RuntimeError(f"content_quality.py did not run: {(r.stderr or r.stdout)[-300:]}")
    log(f"claude-seo content quality: {score:.0f}/100")
    if score >= MIN_QUALITY:
        return []
    detail = {k: v for k, v in res.items() if k not in ("text", "source", "file")}
    return [f"claude-seo content quality is {score:.0f}/100, needs {MIN_QUALITY}: cut filler, stock phrases and repetition. "
            f"Details: {json.dumps(detail)[:900]}"]


def page_checks(slug: str) -> list[str]:
    """The rendered page: head tags, schema and every local link/image resolve."""
    probs: list[str] = []
    f = GUIDES / slug / "index.html"
    page = f.read_text(encoding="utf-8")
    url = f"{SITE}/guides/{slug}/"
    for needle in (f'<link rel="canonical" href="{url}">', f'<meta property="og:url" content="{url}">',
                   '<script src="../../analytics.js"></script>', '<meta name="description" content="'):
        if needle not in page:
            probs.append(f"page is missing {needle[:60]}")
    types = []
    for b in ld_blocks(page):
        try:
            types.append(json.loads(b)["@type"])
        except Exception as e:
            probs.append(f"invalid JSON-LD: {e}")
    if sorted(types) != ["Article", "BreadcrumbList", "FAQPage"]:
        probs.append(f"JSON-LD types are {types}")
    art = next((json.loads(b) for b in ld_blocks(page) if '"Article"' in b), {})
    if not (art.get("datePublished") and art.get("dateModified")):
        probs.append("Article schema needs datePublished and dateModified")
    for h in re.findall(r'(?:href|src)="([^"]+)"', page):
        if h.startswith(("https://fonts.", "http")):
            continue
        tgt = link_target(h.split("?")[0] if not h.startswith("/?") else "/", f.parent)
        if tgt is not None and not tgt.exists():
            probs.append(f"{h} on the page doesn't resolve")
    return list(dict.fromkeys(probs))


def scope_checks(slug: str, before: dict[str, str], guide_pages_before: dict[str, str], mode: str) -> list[str]:
    """Only the draft, and one link in each of 2-3 older guides, may change."""
    probs: list[str] = []
    after = file_hashes()
    changed = {k for k in set(before) | set(after) if before.get(k) != after.get(k)}
    allowed = {f"guides/{slug}/index.html"}
    linked_from = []
    for rel in sorted(changed - allowed):
        m = re.fullmatch(r"guides/([a-z0-9-]+)/index\.html", rel)
        if not m or rel not in guide_pages_before:
            probs.append(f"{rel} was changed or created; only write seo/drafts/{slug}.html and link edits in older guides")
            continue
        old, new = guide_pages_before[rel], (ROOT / rel).read_text(encoding="utf-8")
        if old.split("<body", 1)[0] != new.split("<body", 1)[0]:
            probs.append(f"{rel}: the <head> was changed; revert it")
        if f'href="../{slug}/"' not in new:
            probs.append(f"{rel} was changed without adding a link to ../{slug}/; revert it")
        sm = difflib.SequenceMatcher(None, strip_tags(old).split(), strip_tags(new).split(), autojunk=False)
        removed = sum(i2 - i1 for op, i1, i2, _, _ in sm.get_opcodes() if op in ("delete", "replace"))
        added = sum(j2 - j1 for op, _, _, j1, j2 in sm.get_opcodes() if op in ("insert", "replace"))
        if removed > 6 or added > 40:
            probs.append(f"{rel}: only add one link or one short sentence (removed {removed} words, added {added})")
        for sect in ("gfaq", "related", "gcta"):
            pat = rf'<(?:section|nav|aside) class="{sect}[^"]*".*?</(?:section|nav|aside)>'
            if re.findall(pat, old, re.S) != re.findall(pat, new, re.S):
                probs.append(f"{rel}: don't edit the {sect} block; put the link in a body paragraph")
        linked_from.append(m.group(1))
    if mode != "refresh" and not 2 <= len(linked_from) <= 3:
        probs.append(f"add a link to the new guide from 2-3 related existing guides (now {len(linked_from)})")
    return probs


def review(choice: dict) -> list[str]:
    note = ""
    if choice.get("mode") == "refresh":
        note = "This is a REFRESH of an existing guide: judge the whole guide as it now reads."
    prompt = (SEO / "prompts" / "review.md").read_text(encoding="utf-8").format(
        slug=choice["slug"], query=choice["query"], mode_note=note, n_facts=MIN_FACTS)
    for _ in range(2):
        try:
            res = parse_json(claude(prompt, REVIEW_MODEL, "Read,Glob,Grep,WebSearch,WebFetch", timeout=1500))
        except Exception as e:
            return [f"review could not run: {e}"]
        checked = [c for c in res.get("checked", []) if isinstance(c, dict) and c.get("fact") and c.get("how")]
        log("review:", res.get("summary", ""), "| facts checked:", json.dumps(checked, ensure_ascii=False)[:1500])
        wrong = [f"wrong fact: {c['fact']} ({c['how']})" for c in checked if c.get("ok") is False]
        if wrong:
            return wrong + [str(p) for p in res.get("problems", [])]
        if res.get("pass") is not True or len(checked) >= MIN_FACTS:
            break
        log("the editor passed it without checking enough facts; asking again")
    else:
        return [f"the editor could not verify {MIN_FACTS} facts; state facts a reader can check, with a source link where it helps"]
    if res.get("pass") is True:
        return []
    return [str(p) for p in res.get("problems", [])] or ["the editor rejected the draft without details"]


# ------------------------------------------------------------------ index files

def update_guides_index(slug: str, title: str, desc: str, group: str) -> None:
    f = GUIDES / "index.html"
    page = f.read_text(encoding="utf-8")
    card = f'<li class="card"><h3><a href="{slug}/">{esc(title)}</a></h3><p>{esc(desc)}</p></li>'
    gid = f't-{group.lower()}'
    m = re.search(rf'(<section class="ggroup" aria-labelledby="{gid}">.*?<ul class="glist">.*?)(</ul></section>)', page, re.S)
    if not m:
        raise RuntimeError(f"guides/index.html has no group {group}")
    page = page[:m.end(1)] + card + page[m.end(1):]
    blocks = ld_blocks(page)
    coll_raw = next(b for b in blocks if '"CollectionPage"' in b)
    coll = json.loads(coll_raw)
    coll["hasPart"].append({"@type": "Article", "headline": title, "url": f"{SITE}/guides/{slug}/"})
    page = page.replace(coll_raw, json.dumps(coll, ensure_ascii=False), 1)
    f.write_text(page, encoding="utf-8")


def update_sitemap(slugs_lastmod: dict[str, str]) -> None:
    f = ROOT / "sitemap.xml"
    xml = f.read_text(encoding="utf-8")
    for path, lastmod in slugs_lastmod.items():
        loc = f"{SITE}{path}"
        pat = rf"(<url><loc>{re.escape(loc)}</loc><lastmod>)[^<]*(</lastmod></url>)"
        if re.search(pat, xml):
            xml = re.sub(pat, rf"\g<1>{lastmod}\g<2>", xml)
        else:
            xml = xml.replace("</urlset>", f"  <url><loc>{loc}</loc><lastmod>{lastmod}</lastmod></url>\n</urlset>")
    f.write_text(xml, encoding="utf-8")


def share_picture(slug: str) -> list[str]:
    """The guide's own share picture (tools/make_guide_og.py). If it can't be made, the page keeps the site's shared one."""
    tool, pic = ROOT / "tools" / "make_guide_og.py", f"guides/{slug}/og.jpg"
    try:
        r = subprocess.run([sys.executable, str(tool), slug], cwd=ROOT, capture_output=True, text=True, timeout=180)
        if r.returncode == 0 and (ROOT / pic).exists():
            log("share picture:", r.stdout.strip())
            return [pic]
        log("no share picture, the shared one stays:", (r.stderr or r.stdout).strip()[-300:])
    except (OSError, subprocess.TimeoutExpired) as e:
        log("no share picture, the shared one stays:", e)
    return []


def stamp_menu() -> None:
    """The header tabs, footer and call-to-action boxes, with the site's own tools/site_nav.py."""
    tool = ROOT / "tools" / "site_nav.py"
    if tool.exists():
        r = subprocess.run([sys.executable, str(tool)], cwd=ROOT, capture_output=True, text=True, timeout=120)
        if r.returncode != 0:
            raise RuntimeError(f"tools/site_nav.py failed: {(r.stderr or r.stdout)[-500:]}")


def update_llms() -> list[str]:
    """Rebuild /llms.txt and /llms-full.txt from the pages with the site's own tools/make_llms.py."""
    tool = ROOT / "tools" / "make_llms.py"
    if not tool.exists():
        return []
    r = subprocess.run([sys.executable, str(tool)], cwd=ROOT, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"tools/make_llms.py failed: {(r.stderr or r.stdout)[-500:]}")
    return [f for f in ("llms.txt", "llms-full.txt") if git("status", "--porcelain", "--", f).strip()]


# ------------------------------------------------------------------ publish

def wait_live(url: str, minutes: int = 10) -> bool:
    """GitHub Pages takes a minute or two after the push; IndexNow engines fetch the URL soon after a ping."""
    deadline = dt.datetime.now() + dt.timedelta(minutes=minutes)
    while dt.datetime.now() < deadline:
        try:
            http_get(url, timeout=20)
            return True
        except Exception:
            subprocess.run(["sleep", "20"])
    return False


def indexnow(urls: list[str]) -> str:
    """The site's own tools/indexnow.sh (key file at the root); a built-in ping if the script is missing."""
    keys = [p for p in ROOT.glob("*.txt") if re.fullmatch(r"[0-9a-f]{32}\.txt", p.name)]
    if not keys:
        return "IndexNow skipped (no key file at the root)"
    live = "" if wait_live(urls[0]) else " (page not live yet when pinged)"
    script = ROOT / "tools" / "indexnow.sh"
    if script.exists():
        r = subprocess.run(["sh", str(script), *urls], cwd=ROOT, capture_output=True, text=True)
        return f"IndexNow (tools/indexnow.sh): {(r.stdout + r.stderr).strip().splitlines()[-1:] or ['no output']}{live}"
    status, _ = http_json("https://api.indexnow.org/indexnow",
                          {"host": HOST, "key": keys[0].stem, "keyLocation": f"{SITE}/{keys[0].name}", "urlList": urls}, {})
    return f"IndexNow HTTP {status}{live}"


def email(subject: str, text: str) -> None:
    """Resend first (sender SEO_FROM, default the address the Studio backend already sends from), Gmail as fallback."""
    to = os.environ.get("NOTIFY_EMAIL") or os.environ.get("GMAIL_ADDRESS")
    key = os.environ.get("RESEND_API_KEY")
    if key and to:
        sender = os.environ.get("SEO_FROM") or "Archi Studio guide bot <hello@findgreatarchitecture.com>"
        status, body = http_json("https://api.resend.com/emails",
                                 {"from": sender, "to": [to], "subject": subject, "text": text},
                                 {"Authorization": f"Bearer {key}"})
        log("email via Resend", status, body[:200] if status >= 300 else "")
        if status < 300:
            return
    gmail, app_pw = os.environ.get("GMAIL_ADDRESS"), os.environ.get("GMAIL_APP_PASSWORD")
    if gmail and app_pw and to:
        import smtplib
        from email.message import EmailMessage
        msg = EmailMessage()
        msg["From"], msg["To"], msg["Subject"] = gmail, to, subject
        msg.set_content(text)
        try:
            with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=30) as smtp:
                smtp.login(gmail, app_pw)
                smtp.send_message(msg)
            log("email sent via Gmail")
        except Exception as e:
            log("gmail send failed", e)
        return
    log("email skipped (set RESEND_API_KEY + NOTIFY_EMAIL, or GMAIL_ADDRESS + GMAIL_APP_PASSWORD)\n" + subject + "\n" + text)


def run_url() -> str:
    if IN_CI:
        return f"{os.environ.get('GITHUB_SERVER_URL')}/{os.environ.get('GITHUB_REPOSITORY')}/actions/runs/{os.environ.get('GITHUB_RUN_ID')}"
    return "(local run)"


def push_with_retry() -> None:
    for i in range(3):
        try:
            git("pull", "--rebase", "origin", "main")
            git("push", "origin", "HEAD:main")
            return
        except subprocess.CalledProcessError as e:
            log("push failed, retrying:", (e.stderr or "")[-300:])
    raise RuntimeError("could not push to main")


# ------------------------------------------------------------------ main

def write_guide(choice: dict) -> tuple[list[str], dict, dict[str, str], str]:
    """Brief, write, check and fix one guide. -> (problems left, meta, the older guides before, publish date).
    With problems left, every file is back as it was."""
    slug = choice["slug"]
    DRAFTS.mkdir(exist_ok=True)
    snap = Path(tempfile.mkdtemp()) / "site"
    shutil.copytree(ROOT, snap, ignore=shutil.ignore_patterns(".git", ".claude", "node_modules", "drafts", "__pycache__"))
    before = file_hashes()
    guide_pages_before = {f"guides/{s}/index.html": (GUIDES / s / "index.html").read_text(encoding="utf-8") for s in guide_slugs()}

    def restore(keep_guides: bool = False) -> None:
        """Put back every file the run changed (only files outside guides/ when keep_guides)."""
        now = file_hashes()
        for rel in set(before) | set(now):
            if before.get(rel) == now.get(rel) or (keep_guides and rel.startswith("guides/")):
                continue
            if rel in before:
                (ROOT / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(snap / rel, ROOT / rel)
            else:
                (ROOT / rel).unlink(missing_ok=True)
        if not keep_guides and choice["mode"] != "refresh" and (GUIDES / slug).exists():
            shutil.rmtree(GUIDES / slug)

    draft = DRAFTS / f"{slug}.html"
    original_page = ""
    published = TODAY
    if choice["mode"] == "refresh":
        original_page = (GUIDES / slug / "index.html").read_text(encoding="utf-8")
        published = guide_info(slug)["published"] or TODAY
        draft.write_text(page_to_draft(slug), encoding="utf-8")
        choice["_words"] = (lambda l, b, f: words(l) + words(b) + sum(words(q) + words(a) for q, a in f))(
            *split_fragment(read_draft(slug)[1]))
        mode_note = ("THIS IS A REFRESH, not a new guide. `seo/drafts/{slug}.html` already holds the live guide's text "
                     "(existing <figure class=\"gfig\"> blocks may stay exactly as they are). It ranks on page 1-3 of Google "
                     "but not high enough. Expand and improve it so it fully answers these queries it already appears for:\n- "
                     + "\n- ".join(choice["queries"]) +
                     "\nKeep its title meaning, keep every existing internal link, keep the existing in-text call to action "
                     "(don't add a second), and make it longer, not shorter (up to 2,400 words). "
                     "Skip the 'internal links from older guides' step.").replace("{slug}", slug)
    else:
        if draft.exists():
            draft.unlink()
        problem = make_brief(choice) and make_brief(choice)   # one retry
        if problem:
            log(problem)
            restore()
            return [problem], {}, {}, published
        restore()   # the brief may only write its own file in seo/drafts/
        mode_note = (f"This is a NEW guide. Its content brief is `seo/drafts/{slug}.brief.md`: read it first and follow its "
                     "outline, keyword placement and information gain. If the brief and these instructions disagree, "
                     "these instructions win.")
    prompt = (SEO / "prompts" / "write.md").read_text(encoding="utf-8").format(
        query=choice["query"], cluster=choice["cluster"], angle=choice["angle"], slug=slug, group=choice["group"],
        max_links=choice.get("max_links", MAX_LINKS),
        related=", ".join(f"../{s}/" for s in choice["related"]), today=TODAY, mode_note=mode_note)

    problems: list[str] = []
    meta: dict = {}
    for attempt in range(1, MAX_TRIES + 1):
        p = prompt if attempt == 1 else (
            prompt + f"\n\n## Fix these problems (attempt {attempt} of {MAX_TRIES})\n"
            f"The draft at seo/drafts/{slug}.html (rendered to guides/{slug}/index.html, which you must not edit) failed "
            "checks. Edit the draft (and the link edits in older guides if needed) to fix every item, keeping what "
            "already works:\n- " + "\n- ".join(problems))
        log(f"writing, attempt {attempt}")
        page_file = GUIDES / slug / "index.html"
        if choice["mode"] == "refresh":
            page_file.write_text(original_page, encoding="utf-8")
        elif page_file.exists():
            shutil.rmtree(page_file.parent)  # the writer only edits the draft; the page is always re-rendered
        try:
            claude(p, WRITER_MODEL, "Read,Write,Edit,Glob,Grep,WebSearch,WebFetch")
        except Exception as e:
            problems = [f"writer failed: {e}"]
            log(problems[0])
            continue
        if not draft.exists():
            problems = [f"the draft seo/drafts/{slug}.html was not written"]
            log(problems[0])
            continue
        try:
            meta, frag = read_draft(slug)
        except Exception as e:
            problems = [f"the draft can't be read: {e}"]
            log(problems[0])
            continue
        problems = draft_checks(choice, meta, frag, original_page)
        if not problems:
            page_file.parent.mkdir(exist_ok=True)
            try:
                page_file.write_text(render(slug, meta, frag, choice["group"], choice["related"], published, TODAY),
                                     encoding="utf-8")
                problems = page_checks(slug)
            except Exception as e:
                problems = [f"rendering failed: {e}"]
        if not problems:
            problems = quality_checks(frag)
        problems += scope_checks(slug, before, guide_pages_before, choice["mode"])
        log("code checks:", problems or "pass")
        if not problems:
            problems = review(choice)
            log("review problems:", problems or "none")
        if not problems:
            break
        restore(keep_guides=True)  # out-of-scope edits are reported above and undone before the next try

    if problems:
        restore()
    return problems, meta, guide_pages_before, published


def last_published(topics: dict) -> str:
    return max((t["published"] for t in topics["items"] if t.get("published")), default="")


def is_due(topics: dict) -> bool:
    """Not within a day of the last new guide, so a catch-up night does nothing when the night before worked."""
    last = last_published(topics)
    return not last or (dt.date.today() - dt.date.fromisoformat(last)).days >= 2


def save_topics(topics: dict, message: str) -> None:
    """Keep what the run learned (scores, new searches, failures) even when no guide is published."""
    TOPICS.write_text(json.dumps(topics, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    if not IN_CI:
        return
    git("add", "seo/topics.json")
    git("commit", "-m", message, check=False)
    try:
        push_with_retry()
    except Exception as e:
        log(e)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--if-due", action="store_true", help="stop unless the last guide is 2+ days old")
    ap.add_argument("--research-only", action="store_true")
    ap.add_argument("--query", help="write this backlog query instead of choosing one")
    ap.add_argument("--mode", choices=["auto", "new", "refresh"], default="auto")
    ap.add_argument("--render-only", metavar="SLUG")
    args = ap.parse_args()

    if args.render_only:
        meta, frag = read_draft(args.render_only)
        (GUIDES / args.render_only).mkdir(exist_ok=True)
        (GUIDES / args.render_only / "index.html").write_text(
            render(args.render_only, meta, frag, meta.get("group", "Drawings"), meta.get("related", []), TODAY, TODAY), encoding="utf-8")
        print(page_checks(args.render_only) or "page checks pass")
        return 0

    started = time.monotonic()
    topics = json.loads(TOPICS.read_text(encoding="utf-8"))
    if args.if_due and not is_due(topics):
        log(f"nothing to do: the last guide went out on {last_published(topics)}")
        return 0
    gsc = search_console()
    log(f"search console rows: {len(gsc)}")

    choices: list[dict] = []
    if args.mode == "refresh":
        c = plan_refresh(topics, gsc)
        if not c:
            log("no guide to refresh (needs Search Console data)")
            return 0
        choices = [c]
    elif args.query:
        t = next((t for t in topics["items"] if t["query"].lower() == args.query.lower()), None)
        if not t:
            raise SystemExit(f"{args.query!r} isn't in seo/topics.json")
        choices = plan_new(topics, gsc, [{"competition": -1, **t}])
    else:
        short = research(topics, gsc)
        if args.research_only:
            TOPICS.write_text(json.dumps(topics, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
            return 0
        choices = plan_new(topics, gsc, first) if (first := asked_for(topics)) else []
        choices += plan_new(topics, gsc, [t for t in short if t not in first])[:MAX_TOPICS - len(choices)] if short else []
    if not choices:
        if not args.dry_run:
            save_topics(topics, "Guide bot: backlog update, no low-competition query found")
        log("FAILED: no low-competition query to write about (did the searches run?)")
        return 1

    problems: list[str] = ["nothing was tried"]
    for n, choice in enumerate(choices):
        if n and time.monotonic() - started > LAST_START_MINUTES * 60:
            log("no time left for another topic")
            break
        log(f"topic {n + 1}:", json.dumps({k: choice.get(k) for k in ("mode", "query", "slug", "group", "related")}))
        try:
            problems, meta, guide_pages_before, published = write_guide(choice)
        except RuntimeError as e:      # a check itself broke: never publish past it
            log("FAILED:", e)
            raise
        if not problems:
            break
        log(f"not published: {choice['query']}. Last problems:\n- " + "\n- ".join(problems))
        for t in topics["items"]:
            if t["query"] == choice["query"]:
                t["failed"] = t.get("failed", 0) + 1
                t["note"] = "failed checks: " + problems[0][:200]
    if problems:
        if not args.dry_run:
            save_topics(topics, f"Guide bot: no guide, {choice['query']} failed checks")
            email("Guide bot: no guide this time",
                  f"{len(choices)} topics failed the checks, so nothing was published. The next night tries again.\n\n"
                  "Last problems:\n- " + "\n- ".join(problems) + f"\n\nRun: {run_url()}")
        log("FAILED; nothing published.")
        return 1
    slug, draft = choice["slug"], DRAFTS / f"{choice['slug']}.html"

    # success: index files
    info = guide_info(slug)
    url = f"{SITE}/guides/{slug}/"
    linked_from = sorted(re.fullmatch(r"guides/([a-z0-9-]+)/index\.html", k).group(1)
                         for k, v in guide_pages_before.items()
                         if k != f"guides/{slug}/index.html" and (ROOT / k).read_text(encoding="utf-8") != v)
    lastmods = {f"/guides/{slug}/": TODAY, "/guides/": TODAY}
    if choice["mode"] == "refresh":
        topics.setdefault("refreshed", {})[slug] = TODAY
    else:
        update_guides_index(slug, info["title"], info["description"], choice["group"])
        hit = False
        for t in topics["items"]:
            if t["query"].lower() == choice["query"].lower():
                t.update({"status": "done", "slug": slug, "published": TODAY})
                hit = True
        if not hit:
            topics["items"].append({"query": choice["query"], "cluster": choice["cluster"], "status": "done",
                                    "slug": slug, "published": TODAY, "source": "planner"})
    update_sitemap(lastmods)
    try:
        stamp_menu()
        llms = update_llms()
    except Exception as e:
        llms = []
        log(e)
    TOPICS.write_text(json.dumps(topics, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    pics = share_picture(slug)

    _, frag = read_draft(slug)
    lede, body, faq = split_fragment(frag)
    n_words = words(lede) + words(body) + sum(words(q) + words(a) for q, a in faq)
    summary = (f"{'Updated' if choice['mode'] == 'refresh' else 'New'} guide: {info['title']}\n{url}\n\n"
               f"Target query: {choice['query']}\nTitle tag: {meta.get('seo_title')}\nDescription: {info['description']}\n"
               f"Words: {n_words}\nLinked from: {', '.join(linked_from) or '-'}\n"
               f"Index: guides/index.html, sitemap.xml{', ' + ', '.join(llms) if llms else ''}\n"
               f"Competition when chosen: {next((t.get('competition') for t in topics['items'] if t['query'] == choice['query']), '-')}/100\n"
               "Checks: passed code checks, claude-seo quality and the editor review against seo/facts.md\n")
    if args.dry_run:
        log("DRY RUN: nothing committed, pushed, pinged or emailed. Summary:\n" + summary)
        return 0
    if not IN_CI:
        log("not in GitHub Actions: leaving the changes uncommitted.\n" + summary)
        return 0

    files = [f"guides/{slug}/index.html", "guides/index.html", "sitemap.xml", "seo/topics.json"] + \
            [f"guides/{s}/index.html" for s in linked_from] + llms + pics
    git("add", "--", *files)
    git("commit", "-m", f"{'Refresh' if choice['mode'] == 'refresh' else 'New'} guide: {info['title']}\n\n"
        f"Target query: {choice['query']}\nWritten and checked by seo/pipeline.py (guide bot).")
    push_with_retry()
    ping = indexnow([url, f"{SITE}/guides/", f"{SITE}/sitemap.xml"] + [f"{SITE}/guides/{s}/" for s in linked_from])
    email(f"Guide bot: {info['title']}", summary + f"{ping}\nRun: {run_url()}")
    log("published", url, ping)
    return 0


if __name__ == "__main__":
    sys.exit(main())
