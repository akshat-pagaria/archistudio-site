"""Daily Archi Studio carousel: write -> design -> check -> post to Instagram, the Facebook Page and X.

Runs in GitHub Actions every day (.github/workflows/daily-carousel.yml), after the nightly guide:

  1. pick     jab, jab, jab, right hook: three value carousels (one per guide, newest guide first, then the back
              catalogue), then one product carousel (social/product_topics.json). No topic twice within 30 days.
  2. write    Claude (claude -p, the owner's subscription, never an API key) writes the slide script + captions as
              JSON from the guide or the product brief, with seo/facts.md as the only source about the product.
  3. design   social/render.py renders 1080 x 1350 JPEG slides in headless Chrome from social/slides.css.
  4. check    text limits, prices and claims vs facts.md, India-first wording, topic reuse, slide count, caption
              lengths per platform, text size >= 30 px, nothing within 80 px of an edge, no overflow, real JPEGs
              under the platform limits, then a second Claude pass against facts.md. Up to 3 writes; if it still
              fails, nothing is posted and an email says why.
  5. post     each platform only if its switch (IG_ENABLED / FB_ENABLED / X_ENABLED) is on and its keys exist.
              Instagram fetches the slides from public URLs: an orphan branch `social-media` served by
              raw.githubusercontent.com (CAROUSEL_MEDIA_HOST=pages puts them on archistudioai.com/social/media/).
  6. record   post ids go to social/state.json (committed to main); a weekly run pulls reach, saves and shares into
              social/insights.json, and the best performers steer later scripts.

    python3 social/carousel.py run --dry-run                # write + render + check only (nothing posted)
    python3 social/carousel.py run --script s.json --dry-run --no-review --chrome   # render/check a given script
    python3 social/carousel.py run                          # the real thing (CI)
    python3 social/carousel.py insights                     # weekly numbers -> social/insights.json
    python3 social/carousel.py check-accounts               # are the tokens and switches right? posts nothing
"""
from __future__ import annotations

import argparse
import datetime as dt
import difflib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOCIAL = ROOT / "social"
sys.path.insert(0, str(ROOT / "seo"))
sys.path.insert(0, str(SOCIAL))
import pipeline as gp  # noqa: E402  (the guide bot: claude(), email(), git helpers, existing_guides())
import platforms as pf  # noqa: E402
import render as rd  # noqa: E402

STATE = SOCIAL / "state.json"
INSIGHTS = SOCIAL / "insights.json"
OUTROOT = SOCIAL / "out"
SITE = "https://archistudioai.com"
REPO = os.environ.get("GITHUB_REPOSITORY") or "akshatpagariya909-svg/archistudio-site"
MEDIA_BRANCH = "social-media"
WRITER_MODEL = os.environ.get("CAROUSEL_WRITER_MODEL", "opus")
REVIEW_MODEL = os.environ.get("CAROUSEL_REVIEW_MODEL", "sonnet")
TODAY = dt.datetime.now(dt.timezone.utc).date().isoformat()
REUSE_DAYS = 30
TRIES = 3
log = gp.log

# ------------------------------------------------------------------ limits
SLIDES_MIN, SLIDES_MAX = 6, 10
MIN_FONT_PX = 30           # on a 1080 px slide; a phone shows it at about 11 pt
EDGE_PX = 80
IG_CAPTION_MAX, FB_MAX, X_MAX = 2200, 5000, 280
IG_FILE_MAX, X_FILE_MAX = 8 * 1024 * 1024, 5 * 1024 * 1024
LIMITS = {  # field -> max characters (10% grace is allowed for the writer's counting)
    "hook": {"kicker": 24, "title": 60, "sub": 90},
    "point": {"title": 55, "body": 190, "tip": 120, "tip_label": 20},
    "list": {"title": 55},
    "compare": {"title": 55, "bad": 110, "good": 110, "bad_label": 20, "good_label": 20},
    "statement": {"text": 80, "sub": 90},
    "image": {"title": 50, "caption": 110},
    "beforeafter": {"title": 50, "caption": 110},
    "gallery": {"title": 50, "caption": 110},
    "cta": {"title": 40, "body": 110},
}
REQUIRED = {"hook": ["title"], "point": ["title", "body"], "list": ["title", "items"], "compare": ["title", "bad", "good"],
            "statement": ["text"], "image": ["title", "image"], "beforeafter": ["title", "before", "after"],
            "gallery": ["title", "images"], "cta": ["title"]}
OK_PRICES = {"$6.49", "$9.34", "US$6.49", "US$9.34"}
INDIA = re.compile(r"₹|\bindian?\b|\bGST\b|\blakhs?\b|\bcrores?\b|\brupees?\b|\bINR\b|\bIST\b|ahmedabad|\bCEPT\b", re.I)
CLAIMS = [  # things facts.md says never exist
    (r"\bfree (trial|preview|tier|version|plan|sample board)\b", "a free trial/preview/tier (there is none)"),
    (r"(?<!no )(?<!without )(?<!no monthly )\bsubscription\b", "a subscription (it is one payment per project)"),
    (r"\b(discount|coupon|promo code|student code)s?\b", "discounts or codes (none exist)"),
    (r"\b\d[\d,.]*\s*k?\+?\s*(students|users|architects|customers|boards made|happy)\b", "user or usage numbers"),
    (r"\b(customer|user|student|5[- ]star|glowing|rave) reviews?\b|\brated \d|\bratings?\b|\btestimonials?\b|\btrusted by\b|\baward[- ]winning\b",
     "reviews, ratings or awards"),  # "a design review" is fine
    (r"\b(revit|rhino|sketchup|autocad) (plugin|integration)\b|\bplugins?\b", "plugins or integrations"),
    (r"\b(A0|A2|A3|ARCH ?D|24 ?[x×] ?36)\b[^.]{0,30}\b(board|output|export)s? (from|by|with) Archi Studio", "sizes other than A1"),
    (r"\bwe (print|plot|ship)\b|\bprinted and (shipped|delivered)\b", "printing or shipping"),
    (r"\b(in|under|within) (\d+|a few|one|two|three|ten|60) (seconds?|minutes?)\b", "a speed claim (facts.md: about 5 to 7 minutes)"),
]
SPEED_OK = re.compile(r"\b(5|five) (to|-|–) (7|seven) minutes\b", re.I)
GENERIC_TAGS = {"#love", "#instagood", "#follow", "#like4like", "#photooftheday", "#viral", "#explore", "#fyp", "#reels"}
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-⛿✀-➿]")


# ------------------------------------------------------------------ small helpers

def load(p: Path, default):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default


def save(p: Path, data) -> None:
    p.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def days_ago(iso: str) -> int:
    return (dt.date.fromisoformat(TODAY) - dt.date.fromisoformat(iso[:10])).days


def catalog() -> dict[str, dict]:
    return {x["src"]: x for x in load(SOCIAL / "images.json", {"images": []})["images"]}


def posted(posts: list[dict]) -> list[dict]:
    """Posts that reached at least one platform (dry runs and failed days don't count)."""
    return [p for p in posts if any(reached(v) for v in (p.get("platforms") or {}).values())]


def reached(v: dict) -> bool:
    """A platform counts once it has a post id, or (X in browser mode) once the post was made for the Mac to send."""
    return "id" in v or v.get("made") == "browser"


def slide_images(s: dict) -> list[str]:
    return [x for x in [s.get("image"), s.get("before"), s.get("after"), *(s.get("images") or [])] if x]


def slide_texts(script: dict) -> list[str]:
    out = []
    for s in script.get("slides", []):
        for k, v in s.items():
            if k in ("type", "image", "images", "before", "after", "bg", "num"):
                continue
            out.extend(v if isinstance(v, list) else [v])
    return [str(x) for x in out if x]


# ------------------------------------------------------------------ 1. pick

def choose_kind(posts: list[dict]) -> str:
    kinds = [p["kind"] for p in posted(posts)][-3:]
    return "product" if len(kinds) == 3 and all(k == "value" for k in kinds) else "value"


def choose_topic(kind: str, posts: list[dict], force_key: str | None = None) -> dict:
    done = posted(posts)
    last_used = {}
    for p in done:
        last_used[p["topic_key"]] = max(last_used.get(p["topic_key"], ""), p["date"])
    fresh = lambda key: key not in last_used
    allowed = lambda key: key not in last_used or days_ago(last_used[key]) >= REUSE_DAYS
    if kind == "value":
        guides = sorted(gp.existing_guides(), key=lambda g: g.get("published", ""), reverse=True)
        cands = [{"key": f"guide:{g['slug']}", "kind": "value", **g} for g in guides]
    else:
        cands = [{"kind": "product", **t} for t in load(SOCIAL / "product_topics.json", {"topics": []})["topics"] if not t.get("skip")]
    if force_key:
        for c in cands:
            if c["key"] == force_key:
                return c
        raise SystemExit(f"no {kind} topic {force_key!r}")
    for c in cands:                      # newest guide / first product topic never posted
        if fresh(c["key"]):
            return c
    ok = [c for c in cands if allowed(c["key"])]
    if not ok:
        raise RuntimeError(f"every {kind} topic was posted in the last {REUSE_DAYS} days")
    return min(ok, key=lambda c: last_used[c["key"]])   # the one rested longest


# ------------------------------------------------------------------ 2. write

def images_text(srcs: list[str], cat: dict[str, dict]) -> str:
    return "\n".join(f"- `{s}` ({cat[s]['stage']}, project {cat[s]['project']}): {cat[s]['alt']}" for s in srcs if s in cat) or "(none)"


def brief(topic: dict) -> tuple[str, list[str]]:
    """Today's brief for the writer, and the pictures it may use."""
    cat = catalog()
    if topic["kind"] == "value":
        text = (f"Pillar guide: `guides/{topic['slug']}/index.html`, \"{topic['title']}\" ({SITE}/guides/{topic['slug']}/).\n"
                f"Read that file first (Read tool). Turn its most useful, most save-worthy part into the carousel: the "
                f"part a student would screenshot or send to a classmate. Stay inside what the guide says (simplify, "
                f"never invent). Value carousels usually need no pictures; use one only if it truly teaches the point.")
        return text, list(cat)
    text = (f"Product carousel (the right hook). Angle: {topic['angle']}\n"
            f"Use 2-5 of today's pictures (image / beforeafter slides) and keep the text short; let the pictures do "
            f"the selling. End with a soft cta. A price is allowed only if the angle is about prices.")
    return text, [s for s in topic.get("images", []) if s in cat]


def winners_text() -> str:
    rows = load(INSIGHTS, {}).get("top", [])[:5]
    if not rows:
        return ""
    lines = [f"- \"{r.get('title')}\" ({r.get('kind')}): {r.get('saved', 0)} saves, {r.get('shares', 0)} shares" for r in rows]
    return "## What worked best so far (lean towards what made these save-worthy)\n\n" + "\n".join(lines)


def write(topic: dict, posts: list[dict], problems: list[str], previous: dict | None) -> dict:
    text, srcs = brief(topic)
    recent = [f"- {p['date']}: {p.get('title')} (hook: {p.get('hook')})" for p in posted(posts)[-20:]] or ["(nothing yet)"]
    fix = ""
    if problems:
        fix = ("## Your previous script failed these checks. Fix every one and return the whole corrected JSON\n\n"
               + "\n".join(f"- {x}" for x in problems) + "\n\nPrevious script:\n```json\n"
               + json.dumps(previous, ensure_ascii=False, indent=1) + "\n```")
    prompt = (SOCIAL / "prompts" / "write.md").read_text(encoding="utf-8").format(
        kind=topic["kind"], source=topic["key"], brief=text, facts=(ROOT / "seo" / "facts.md").read_text(encoding="utf-8"),
        images=images_text(srcs, catalog()), recent="\n".join(recent), winners=winners_text(), problems=fix)
    out = gp.claude(prompt, WRITER_MODEL, "Read,Glob,Grep", timeout=1200)
    return gp.parse_json(out)


# ------------------------------------------------------------------ 3-4. render and check

def text_checks(script: dict, topic: dict, posts: list[dict]) -> list[str]:
    errs = []
    cat = catalog()
    allowed_imgs = set(brief(topic)[1])
    slides = script.get("slides") or []
    if not SLIDES_MIN <= len(slides) <= SLIDES_MAX:
        errs.append(f"{len(slides)} slides; need {SLIDES_MIN}-{SLIDES_MAX}")
    if slides and slides[0].get("type") != "hook":
        errs.append("slide 1 must be the hook")
    if slides and slides[-1].get("type") != "cta":
        errs.append("the last slide must be the cta")
    if sum(s.get("type") == "statement" for s in slides) > 1:
        errs.append("more than one statement slide")
    for i, s in enumerate(slides, 1):
        t = s.get("type")
        if t not in LIMITS:
            errs.append(f"slide {i}: unknown type {t!r}")
            continue
        for f in REQUIRED[t]:
            if not s.get(f):
                errs.append(f"slide {i} ({t}): missing {f}")
        for f, mx in LIMITS[t].items():
            v = re.sub(r"\*", "", str(s.get(f) or ""))
            if len(v) > mx * 1.1:
                errs.append(f"slide {i} ({t}): {f} is {len(v)} characters, max {mx}")
        if t == "list":
            items = s.get("items") or []
            if not 3 <= len(items) <= 5:
                errs.append(f"slide {i}: {len(items)} list items; need 3-5")
            errs += [f"slide {i}: list item {k + 1} is {len(x)} characters, max 60" for k, x in enumerate(items) if len(str(x)) > 66]
        if (t in ("point", "list", "compare", "statement") or i > 1 and t == "hook") and topic["kind"] == "value" and i < len(slides):
            if re.search(r"archi ?studio", " ".join(str(v) for v in s.values()), re.I):
                errs.append(f"slide {i}: value carousels mention Archi Studio only on the last slide")
        if t == "gallery" and not 2 <= len(s.get("images") or []) <= 4:
            errs.append(f"slide {i}: a gallery shows 2-4 pictures")
        for src in slide_images(s):
            if src not in cat or src not in allowed_imgs:
                errs.append(f"slide {i}: picture {src} is not in today's allowed list")
            elif not (ROOT / src.lstrip("/")).exists():
                errs.append(f"slide {i}: picture {src} is missing from the site")
        if t == "beforeafter" and s.get("before") in cat and s.get("after") in cat:
            b, a = cat[s["before"]], cat[s["after"]]
            if b["stage"] != "before" or a["stage"] == "before" or b["project"] != a["project"]:
                errs.append(f"slide {i}: before/after must be a 'before' and an 'after' picture of the same project")
        if any(EMOJI.search(str(v)) for v in s.values() if isinstance(v, str)):
            errs.append(f"slide {i}: no emojis on slides")

    caption, x_text = str(script.get("caption") or ""), str(script.get("x_text") or "")
    if not 300 <= len(caption) <= 1600:
        errs.append(f"caption is {len(caption)} characters; need 400-1,400")
    if re.search(r"https?://|archistudioai\.com|#\w", caption):
        errs.append("caption must not contain links, the web address or hashtags (the bot adds them)")
    if topic["kind"] == "value" and re.search(r"archi ?studio|jury board|jury deck|turn the drawings", caption, re.I):
        errs.append("value carousels: the caption must not mention Archi Studio or the tool (the bot adds one line about it)")
    if not 20 <= len(x_text) <= 210:
        errs.append(f"x_text is {len(x_text)} characters; need up to 200")
    if re.search(r"https?://|#\w", x_text):
        errs.append("x_text must not contain links or hashtags")
    tags = script.get("hashtags") or []
    if not 3 <= len(tags) <= 5:
        errs.append(f"{len(tags)} hashtags; need 3-5")
    for t in tags:
        if not re.fullmatch(r"#[a-z0-9_]{3,40}", str(t)) or str(t) in GENERIC_TAGS:
            errs.append(f"hashtag {t!r} is not allowed (lower case, letters/digits, nothing generic)")

    everything = "\n".join(slide_texts(script) + [caption, x_text, str(script.get("title") or "")])
    prices = re.findall(r"(?:US)?\$\s?\d[\d,.]*\d|₹\s?\d[\d,.]*|\b\d+(?:\.\d+)?\s?(?:USD|dollars|euros?|pounds)\b", everything)
    for p in prices:
        p = p.replace(" ", "")
        if topic["kind"] == "value":
            errs.append(f"price {p} on a value carousel (prices only on product carousels)")
        elif p not in OK_PRICES:
            errs.append(f"price {p} is not an Archi Studio price ($6.49 or $9.34)")
    if m := INDIA.search(everything):
        errs.append(f"India-first wording: {m.group(0)!r} (the audience is global)")
    for pat, what in CLAIMS:
        for m in re.finditer(pat, everything, re.I):
            if ("speed" in what or "numbers" in what) and topic["kind"] == "value":
                continue   # "a board is read in 10 seconds", "a jury sees 30 students": advice, not product claims
            if "speed" in what and SPEED_OK.search(everything[max(0, m.start() - 20):m.end() + 20]):
                continue
            errs.append(f"claim not in facts.md: {m.group(0)!r} ({what})")
    for w in gp.BANNED:
        if w in everything.lower():
            errs.append(f"banned phrase: {w!r}")

    recent = [p for p in posted(posts) if days_ago(p["date"]) < REUSE_DAYS]
    if any(p["topic_key"] == topic["key"] for p in recent):
        errs.append(f"topic {topic['key']} was already posted in the last {REUSE_DAYS} days")
    hook = str((slides[0] if slides else {}).get("title") or "").lower()
    for p in recent:
        if hook and difflib.SequenceMatcher(None, hook, str(p.get("hook") or "").lower()).ratio() > 0.75:
            errs.append(f"hook is almost the same as {p['date']}'s ({p.get('hook')!r})")
    return list(dict.fromkeys(errs))


def layout_checks(measures: list[dict]) -> list[str]:
    errs = []
    for i, m in enumerate(measures, 1):
        if not (m["fonts"]["display"] and m["fonts"]["body"]):
            errs.append(f"slide {i}: brand fonts did not load (would render in a fallback font)")
        if m["overflow"]:
            errs.append(f"slide {i}: text does not fit even at {int(m['k'] * 100)}% size; shorten it")
        small = sorted({round(t["size"]) for t in m["texts"] if t["size"] < MIN_FONT_PX})
        if small:
            errs.append(f"slide {i}: text smaller than {MIN_FONT_PX}px ({small})")
        for b in m["texts"] + m["boxes"]:
            if b["x0"] < EDGE_PX or b["y0"] < EDGE_PX or b["x1"] > rd.W - EDGE_PX or b["y1"] > rd.H - EDGE_PX:
                errs.append(f"slide {i}: {b.get('text') or b.get('cls')!r} is within {EDGE_PX}px of the edge")
                break
        for im in m["imgs"]:
            if not im["ok"]:
                errs.append(f"slide {i}: picture {im['src']} did not load")
            elif im["h"] < 280:
                errs.append(f"slide {i}: picture {im['src']} is too small ({int(im['h'])}px tall); cut text on that slide")
    return errs


def file_checks(files: list[Path]) -> list[str]:
    from PIL import Image, ImageStat
    errs = []
    for f in files:
        b = f.read_bytes()
        if b[:3] != b"\xff\xd8\xff":
            errs.append(f"{f.name}: not a JPEG")
            continue
        im = Image.open(f)
        if im.format != "JPEG" or im.size != (rd.W, rd.H) or im.mode != "RGB":
            errs.append(f"{f.name}: {im.format} {im.size} {im.mode}; need JPEG 1080x1350 RGB")
        if len(b) > min(IG_FILE_MAX, X_FILE_MAX):
            errs.append(f"{f.name}: {len(b) // 1024} KB, over the 5 MB limit")
        if len(b) < 15_000 or max(ImageStat.Stat(im.convert("L")).stddev) < 4:
            errs.append(f"{f.name}: looks blank")
    return errs


def review(script: dict, topic: dict) -> list[str]:
    src = (f"It was made from the guide guides/{topic['slug']}/index.html; read it (Read tool) to check the advice."
           if topic["kind"] == "value" else f"It is a product carousel. Brief: {topic.get('angle')}")
    prompt = (SOCIAL / "prompts" / "review.md").read_text(encoding="utf-8").format(
        source_note=src, facts=(ROOT / "seo" / "facts.md").read_text(encoding="utf-8"),
        images=images_text(list(catalog()), catalog()), script=json.dumps(script, ensure_ascii=False, indent=1))
    res = gp.parse_json(gp.claude(prompt, REVIEW_MODEL, "Read,Glob,Grep", timeout=900))
    return [] if res.get("ok") else [f"review: {p}" for p in (res.get("problems") or ["failed without a reason"])]


# ------------------------------------------------------------------ captions per platform

def link(ref: str, topic: dict) -> str:
    path = f"/guides/{topic['slug']}/" if topic["kind"] == "value" else "/"
    return f"{SITE}{path}?ref={ref}"


def credits(script: dict) -> str:
    cat = catalog()
    used = {x for s in script["slides"] for x in slide_images(s)}
    lines = sorted({cat[u]["credit"] for u in used if u in cat and cat[u]["credit"]})
    return ("Test project. " + " ".join(lines) + " Adapted under the same licences.") if lines else ""


def x_weight(text: str) -> int:
    """X counts every URL as 23 and most emoji / CJK as 2."""
    n = 0
    for part in re.split(r"(https?://\S+)", text):
        if part.startswith("http"):
            n += 23
        else:
            n += sum(2 if ord(c) > 0x10FF else 1 for c in part)
    return n


def captions(script: dict, topic: dict) -> dict[str, str]:
    body = script["caption"].strip()
    cr = credits(script)
    tags = " ".join(script["hashtags"])
    if topic["kind"] == "value":
        ig_cta = "The full guide, and a tool that turns your drawings into a jury board: link in bio · archistudioai.com/?ref=ig"
        fb_cta = f"The full guide: {link('fb', topic)}"
    else:
        ig_cta = "Make yours: link in bio · archistudioai.com/?ref=ig"
        fb_cta = f"Make yours: {link('fb', topic)}"
    ig = "\n\n".join(x for x in (body, ig_cta, cr, tags) if x)
    fb = "\n\n".join(x for x in (body, fb_cta, cr) if x)
    x = f"{script['x_text'].strip()}\n\n{link('x', topic)}"
    return {"ig": ig, "fb": fb, "x": x}


def caption_checks(caps: dict[str, str]) -> list[str]:
    errs = []
    if len(caps["ig"]) > IG_CAPTION_MAX:
        errs.append(f"Instagram caption is {len(caps['ig'])} characters, max {IG_CAPTION_MAX}")
    if not 3 <= len(re.findall(r"(?<!\w)#\w+", caps["ig"])) <= 5:
        errs.append("Instagram caption must carry 3-5 hashtags")
    if len(caps["fb"]) > FB_MAX:
        errs.append(f"Facebook text is {len(caps['fb'])} characters")
    if x_weight(caps["x"]) > X_MAX:
        errs.append(f"X text counts {x_weight(caps['x'])} of {X_MAX}")
    for k, ref in (("ig", "ref=ig"), ("fb", "ref=fb"), ("x", "ref=x")):
        if ref not in caps[k]:
            errs.append(f"{k} text is missing its ?{ref} link")
    return errs


def x_images(script: dict, files: list[Path]) -> list[Path]:
    """Up to 4 slides for X, skipping pictures whose photo credits only fit in a long caption."""
    cat = catalog()
    ok = [f for s, f in zip(script["slides"], files)
          if not any(cat.get(x, {}).get("credit") for x in slide_images(s))]
    pick = ok[:3] + [files[-1]] if files[-1] in ok and len(ok) > 4 else ok[:4]
    return pick


# ------------------------------------------------------------------ 5. host and post

def wait_url(url: str, minutes: int = 10) -> bool:
    for _ in range(minutes * 4):
        try:
            req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": gp.UA})
            with urllib.request.urlopen(req, timeout=20) as r:
                if r.status == 200 and "image/jpeg" in r.headers.get("Content-Type", ""):
                    return True
        except Exception:
            pass
        time.sleep(15)
    return False


def host_images(files: list[Path], folder: str) -> list[str]:
    """Put today's slides at public URLs for Instagram to fetch."""
    mode = (os.environ.get("CAROUSEL_MEDIA_HOST") or "raw").lower()
    if mode == "pages":
        dest = SOCIAL / "media" / folder
        dest.mkdir(parents=True, exist_ok=True)
        for f in files:
            shutil.copy2(f, dest / f.name)
        gp.git("add", str(dest))
        gp.git("commit", "-m", f"Carousel slides {folder}")
        gp.push_with_retry()
        urls = [f"{SITE}/social/media/{folder}/{f.name}" for f in files]
    else:
        # an orphan branch holding only today's slides, force-pushed: no history piles up in the site repo
        tmp = Path(tempfile.mkdtemp(prefix="carousel-media-"))
        shutil.rmtree(tmp)
        gp.git("worktree", "add", "--detach", str(tmp), "HEAD")
        try:
            run = lambda *a: subprocess.run(["git", *a], cwd=tmp, check=True, capture_output=True, text=True)
            run("switch", "--orphan", f"{MEDIA_BRANCH}-tmp")
            (tmp / folder).mkdir(parents=True)
            for f in files:
                shutil.copy2(f, tmp / folder / f.name)
            (tmp / "README.md").write_text("Today's carousel slides for Instagram to fetch. Replaced every day; see social/README.md on main.\n")
            run("add", "-A")
            run("commit", "-m", f"Carousel slides {folder}")
            run("push", "--force", "origin", f"HEAD:refs/heads/{MEDIA_BRANCH}")
        finally:
            gp.git("worktree", "remove", "--force", str(tmp), check=False)
            gp.git("branch", "-D", f"{MEDIA_BRANCH}-tmp", check=False)
        urls = [f"https://raw.githubusercontent.com/{REPO}/{MEDIA_BRANCH}/{folder}/{f.name}" for f in files]
    for u in urls:
        if not wait_url(u):
            raise RuntimeError(f"slide not reachable as a JPEG: {u}")
    return urls


def switches() -> dict[str, bool]:
    return {"ig": pf.enabled("IG"), "fb": pf.enabled("FB"), "x": pf.enabled("X")}


def post_all(on: dict[str, bool], files: list[Path], script: dict, caps: dict[str, str], folder: str, only: set[str]) -> dict:
    results: dict[str, dict] = {}
    meta = pf.Meta() if (on["ig"] or on["fb"]) else None
    if on["ig"] and "ig" in only:
        try:
            urls = host_images(files, folder)
            results["ig"] = meta.post_instagram(urls, caps["ig"])
        except Exception as e:
            results["ig"] = {"error": pf.scrub(e)[:500]}
    if on["fb"] and "fb" in only:
        try:
            results["fb"] = meta.post_facebook(files, caps["fb"])
        except Exception as e:
            results["fb"] = {"error": pf.scrub(e)[:500]}
    if on["x"] and "x" in only:
        try:
            results["x"] = pf.X().post(caps["x"], x_images(script, files))
        except Exception as e:
            results["x"] = {"error": pf.scrub(e)[:500]}
    return results


def uses_ai_images(script: dict) -> bool:
    """True when a slide shows a picture Archi Studio made (sample 'after' boards, test boards): X's 'Made with AI' label."""
    cat = catalog()
    return any(cat.get(x, {}).get("stage") in ("after", "test board") for s in script["slides"] for x in slide_images(s))


def make_x(script: dict, files: list[Path], caps: dict[str, str], topic: dict, out: Path) -> dict:
    """X in browser mode: put the 4 slides and the text in out/x/ (part of the run's 'carousel' artifact).
    social/x_poster.py on the owner's Mac picks it up and posts it through X's composer in Chrome."""
    xdir = out / "x"
    xdir.mkdir(exist_ok=True)
    names = []
    for i, f in enumerate(x_images(script, files), 1):
        shutil.copy(f, xdir / f"x{i}.jpg")
        names.append(f"x{i}.jpg")
    (xdir / "x.txt").write_text(caps["x"], encoding="utf-8")
    info = {"date": TODAY, "run_id": os.environ.get("GITHUB_RUN_ID", "local"), "topic_key": topic["key"],
            "title": script.get("title"), "text": caps["x"], "images": names, "ai_images": uses_ai_images(script)}
    save(xdir / "x.json", info)
    return {"made": "browser", "images": len(names), "ai_images": info["ai_images"], "run_id": info["run_id"]}


def push_state() -> None:
    """Push the state commit to the branch this run checked out (main for the daily run; a test branch for a test)."""
    branch = os.environ.get("CAROUSEL_BRANCH") or "main"
    for _ in range(3):
        try:
            gp.git("pull", "--rebase", "origin", branch)
            gp.git("push", "origin", f"HEAD:{branch}")
            return
        except subprocess.CalledProcessError as e:
            log("push failed, retrying:", (e.stderr or "")[-300:])
    raise RuntimeError(f"could not push to {branch}")


# ------------------------------------------------------------------ commands

def summary_md(topic: dict, script: dict, caps: dict, results: dict, problems: list[str]) -> str:
    lines = [f"## Carousel {TODAY}: {script.get('title', topic['key'])}", f"Kind: {topic['kind']} · topic `{topic['key']}`", ""]
    for k, v in results.items():
        if v.get("made") == "browser":
            lines.append(f"- **{k}**: made for the Mac to post through Chrome ({v.get('images')} slides)")
            continue
        lines.append(f"- **{k}**: " + (v.get("url") or v.get("id", "") if "id" in v else f"FAILED: {v.get('error')}"))
    if problems:
        lines += ["", "**Checks failed:**"] + [f"- {p}" for p in problems]
    lines += ["", "### Instagram caption", "```", caps.get("ig", ""), "```", "### X", "```", caps.get("x", ""), "```"]
    return "\n".join(lines)


def cmd_run(a) -> int:
    state = load(STATE, {"posts": []})
    posts = state["posts"]
    on = switches()
    browser = pf.x_browser()
    only = set((a.only or "ig,fb,x").split(","))
    if not a.dry_run:
        if not any(on.values()) and not (browser and "x" in only):
            log("No platform is switched on (IG_ENABLED / FB_ENABLED / X_ENABLED, or X_MODE=browser). Nothing to do.")
            return 0
        done_today = {k for p in posted(posts) if p["date"] == TODAY for k, v in p["platforms"].items() if reached(v)}
        if done_today and not a.force and (not a.only or only & done_today):
            log(f"Already posted today ({TODAY}) to {sorted(done_today)}. To retry a platform that failed, "
                f"use --only with just that platform (it gets a fresh carousel), or --force.")
            return 0

    kind = a.kind if a.kind in ("value", "product") else choose_kind(posts)
    topic = choose_topic(kind, posts, a.topic)
    log(f"today: {kind} carousel from {topic['key']}")
    out = Path(a.out).resolve() if a.out else OUTROOT / TODAY
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)

    script, problems = None, []
    for attempt in range(1, (1 if a.script else TRIES) + 1):
        script = json.loads(Path(a.script).read_text(encoding="utf-8")) if a.script else write(topic, posts, problems, script)
        save(out / "script.json", script)
        problems = text_checks(script, topic, posts)
        caps = captions(script, topic) if not problems else {}
        if caps:
            problems += caption_checks(caps)
        files: list[Path] = []
        if not problems:
            measures = rd.render(json.loads(json.dumps(script)), out, catalog(), chrome_channel="chrome" if a.chrome else None)
            files = [out / m["file"] for m in measures]
            problems += layout_checks(measures) + file_checks(files)
        if not problems and not a.no_review:
            problems += review(script, topic)
        log(f"try {attempt}: " + ("all checks passed" if not problems else f"{len(problems)} problems:\n  - " + "\n  - ".join(problems)))
        if not problems:
            break

    try:
        caps = captions(script, topic) if script else {}
    except Exception:
        caps = {}
    if files:
        rd.contact_sheet(out, [f.name for f in files], out / "preview.jpg")
    (out / "captions.txt").write_text("\n\n".join(f"=== {k} ===\n{v}" for k, v in caps.items()), encoding="utf-8")

    results: dict = {}
    if not problems and not a.dry_run:
        results = post_all(on, files, script, caps, f"{TODAY}-{os.environ.get('GITHUB_RUN_ID', 'local')}", only)
        if browser and "x" in only:
            results["x"] = make_x(script, files, caps, topic, out)
        posts.append({"date": TODAY, "kind": kind, "topic_key": topic["key"], "title": script.get("title"),
                      "hook": script["slides"][0].get("title"), "slides": len(files), "platforms": results,
                      "run": gp.run_url()})
        save(STATE, state)
        if gp.IN_CI:
            gp.git("add", str(STATE))
            gp.git("commit", "-m", f"Carousel {TODAY}: {script.get('title', topic['key'])[:60]}", check=False)
            push_state()
    save(out / "report.json", {"date": TODAY, "kind": kind, "topic": topic["key"], "problems": problems, "results": results,
                               "switches": on, "dry_run": a.dry_run})
    md = summary_md(topic, script or {}, caps, results, problems)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as fh:
            fh.write(md + "\n")
    failed = [k for k, v in results.items() if "error" in v]
    if not a.dry_run:
        if problems:
            gp.email(f"Carousel NOT posted {TODAY}: checks failed", md + f"\n\nRun: {gp.run_url()}\nNothing was posted today.")
        elif failed:
            gp.email(f"Carousel {TODAY}: {', '.join(failed)} failed", md + f"\n\nRun: {gp.run_url()}")
        elif (os.environ.get("CAROUSEL_EMAIL") or "all") == "all":
            gp.email(f"Carousel posted {TODAY}: {script.get('title')}", md + f"\n\nRun: {gp.run_url()}")
    log(f"done; files in {out}")
    return 1 if problems or failed else 0


def cmd_insights(a) -> int:
    state = load(STATE, {"posts": []})
    meta = pf.Meta() if (os.environ.get("META_PAGE_TOKEN") or os.environ.get("IG_TOKEN")) else None
    rows = []
    for p in posted(state["posts"]):
        if days_ago(p["date"]) > 120:
            continue
        row = {"date": p["date"], "kind": p["kind"], "topic_key": p["topic_key"], "title": p.get("title")}
        for k, getter in (("ig", "ig_insights"), ("fb", "fb_insights")):
            pid = (p["platforms"].get(k) or {}).get("id")
            if pid and meta:
                try:
                    row[k] = getattr(meta, getter)(pid)
                except Exception as e:
                    row[k] = {"error": pf.scrub(e)[:200]}
        rows.append(row)
    num = lambda r, k, f: (r.get(k) or {}).get(f) or 0
    for r in rows:
        r["saved"] = num(r, "ig", "saved")
        r["shares"] = num(r, "ig", "shares") + num(r, "fb", "shares")
        r["reach"] = num(r, "ig", "reach") + num(r, "fb", "post_impressions_unique")
    by_kind = {}
    for k in ("value", "product"):
        rs = [r for r in rows if r["kind"] == k]
        if rs:
            by_kind[k] = {f: round(sum(r[f] for r in rs) / len(rs), 1) for f in ("reach", "saved", "shares")} | {"posts": len(rs)}
    top = sorted(rows, key=lambda r: (r["saved"] + r["shares"], r["reach"]), reverse=True)[:10]
    save(INSIGHTS, {"updated": TODAY, "how": "reach = IG accounts reached + FB people reached; saved = IG saves; shares = IG + FB shares. "
                    "Averages per post by kind. 'top' feeds the writer.", "by_kind": by_kind,
                    "top": [{f: r[f] for f in ("date", "title", "kind", "topic_key", "reach", "saved", "shares")} for r in top],
                    "posts": rows})
    if meta:
        try:
            new = meta.refresh_ig_token()
            if new and os.environ.get("SECRETS_PAT"):
                subprocess.run(["gh", "secret", "set", "IG_TOKEN", "--repo", REPO], input=new, text=True, check=True,
                               env={**os.environ, "GH_TOKEN": os.environ["SECRETS_PAT"]}, capture_output=True)
                log("IG token refreshed and saved")
            elif new:
                gp.email("Instagram token changed: please update IG_TOKEN",
                         "The weekly refresh got a new Instagram token but has no SECRETS_PAT to save it. Run the setup step again.")
            else:
                log("IG token refreshed (or not needed)")
        except Exception as e:
            gp.email("Instagram token refresh failed", f"{pf.scrub(e)}\n\nRun: {gp.run_url()}")
    if gp.IN_CI:
        gp.git("add", str(INSIGHTS))
        gp.git("commit", "-m", f"Carousel insights {TODAY}", check=False)
        gp.push_with_retry()
    log(json.dumps(by_kind))
    return 0


def cmd_check(a) -> int:
    on = switches()
    print("switches:", json.dumps(on))
    ok = True
    if os.environ.get("META_PAGE_TOKEN") or os.environ.get("IG_TOKEN"):
        try:
            print("meta:", json.dumps(pf.Meta().whoami()))
        except Exception as e:
            ok = False
            print("meta: FAILED", pf.scrub(e))
    else:
        print("meta: no META_PAGE_TOKEN / IG_TOKEN yet")
    if on["x"]:   # a paid read ($0.01); only once X is switched on
        try:
            print("x:", json.dumps(pf.X().whoami()))
        except Exception as e:
            ok = False
            print("x: FAILED", pf.scrub(e))
    else:
        print("x: switched off (not checked: every X API call costs money)")
    return 0 if ok else 1


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--dry-run", action="store_true", help="write, render and check; post nothing, commit nothing, email nothing")
    r.add_argument("--script", help="use this script JSON instead of asking Claude")
    r.add_argument("--kind", choices=["auto", "value", "product"], default="auto")
    r.add_argument("--topic", help="force a topic key, e.g. guide:a1-sheet-layout-ideas")
    r.add_argument("--out", help="output folder (default social/out/<date>)")
    r.add_argument("--only", help="comma list of platforms to post to (ig,fb,x)")
    r.add_argument("--force", action="store_true", help="post even if today already has a post")
    r.add_argument("--no-review", action="store_true", help="skip the second Claude pass")
    r.add_argument("--chrome", action="store_true", help="render with the installed Google Chrome (local)")
    sub.add_parser("insights")
    sub.add_parser("check-accounts")
    a = ap.parse_args()
    return {"run": cmd_run, "insights": cmd_insights, "check-accounts": cmd_check}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
