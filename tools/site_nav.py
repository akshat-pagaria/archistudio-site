#!/usr/bin/env python3
"""One place for how people find and move between Archi Studio's tools (owner, 24 Dec 2026).

    python3 tools/site_nav.py          write the menu, footer, tool cards and links into every page
    python3 tools/site_nav.py --check  change nothing; exit 1 if a page is out of date

To launch a tool: put its page in the site, set live=True below, run this. Tabs, footer, /tools/, pricing and the
"next" cards all follow. A tool that isn't live is never mentioned anywhere.

The journey: find (tabs on every page, one page per tool) -> work (nav.js hides the tabs and everything but the
form; the board tool's own screens already do) -> finished (the tabs come back, with one useful next tool).
"""
import hashlib, json, os, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Names (owner, 24 Dec 2026): "AI <what it makes> Generator". Tabs keep the short word so four fit on a phone.
# Most used first: the order of the tabs, the footer and the shelf.
TOOLS = [
    dict(key="board", live=True, tab="AI Board", name="AI Board Generator", path="", color="lime", when="Jury week",
         price="from $6.49", time="5–7 min", out="Your messy drawings in, an A1 board and a matching jury deck out. Still editable.",
         img="student-boards/P-014_deck_014.webp", size=(1200, 849), alt="An A1 presentation board made with the AI Board Generator",
         next_h="Jury coming up?", next_p="Turn the same drawings into an A1 board and a matching jury deck.",
         plans=[("Polish", "6.49", "One A1 board and one jury deck. Your drawings cleaned up and lined up, up to 10 new images made by AI, captions, labels, scale bars and north."),
                ("Transform", "9.34", "One A1 board and one jury deck. Everything in Polish, with up to 15 new images: hero view, plans and sections redrawn, new diagrams in the same family.")]),
    dict(key="portfolio", live=True, tab="AI Portfolio", name="AI Portfolio Generator", path="portfolio-builder/", color="lilac", when="Applications",
         price="$14.49", time="5–10 min", out="Your project folders in, a print-ready portfolio out, laid out and written up, with a short version to send to firms.",
         img="portfolio-builder/samples/card.webp", size=(1200, 849),
         alt="Four pages from a demo portfolio made with the AI Portfolio Generator: the cover, a project opener with a view inside a library, a floor plan, and a section with an elevation",
         next_h="Put this project in your portfolio", next_p="Add it to the rest of your studio work and get a laid-out book, ready to check and send.",
         plans=[("One portfolio", "14.49", "One portfolio of up to 30 pages, A4 landscape: a screen PDF, a print PDF with bleed and a 5-page work sample.")]),
    dict(key="site", live=False, tab="AI Site Analysis", name="AI Site Analysis", path="site-analysis/", color="coral", when="Site visit",
         price="$5.99", time="3 min", out="Any address in, 16 A3 sheets out: sun, shadow, wind, walking and the landmarks around you.",
         img="site-analysis/samples/london-opportunities.webp", size=(1400, 990), alt="A site analysis sheet: opportunities and constraints, South Bank, London",
         next_h="Starting a new site?", next_p="Type the address and get 16 A3 sheets on sun, wind, noise and views.",
         plans=[("One site", "5.99", "One site: 16 A3 sheets as PDF, plus SVG and DXF.")]),
    dict(key="cad", live=False, tab="AI Sketch to CAD", name="AI Sketch to CAD", path="sketch-to-cad/", color="sun", when="First plans",
         price="$2.49", time="2 min", out="A phone photo of your hand sketch in, a layered DXF at true scale out, with an A3 sheet and room areas.",
         img="sketch-to-cad/samples/card.webp", size=(1200, 702), alt="A drawing sheet made from a pencil sketch: hatched walls, rooms named with their areas, notes and a title block",
         next_h="Still sketching plans by hand?", next_p="Photograph the sketch and get clean walls, doors and windows in CAD layers.",
         plans=[("One plan", "2.49", "One plan: a layered DXF at true scale, an A3 sheet and room areas.")]),
]
# After finishing with one tool, what helps next (the first live one or two are shown).
NEXT = {"board": ["portfolio", "site"], "portfolio": ["board", "cad"], "site": ["board", "cad"], "cad": ["board", "site"]}
# Guides about another tool's job send people to that tool; every other guide sends them to the board tool.
GUIDE_TOOL = {"how-to-make-an-architecture-portfolio": "portfolio", "architecture-portfolio-vs-jury-board": "portfolio",
              "how-to-present-site-analysis": "site"}
GUIDE_CTA = {
    "portfolio": dict(go="Make a portfolio", img="/portfolio-builder/samples/share.jpg", alt="Three pages of a portfolio laid out by the AI Portfolio Generator",
                      top="Project folders → print-ready portfolio", end="Application due? Get your portfolio laid out.",
                      sub="The AI Portfolio Generator sorts your renders, drawings and CV into projects and lays out a book of up to 30 pages, with a 5-page work sample. US$14.49, one payment. If we can't make it, you get a full refund.",
                      btn="Start · $14.49", small="Pay once · ready in 5–10 minutes"),
}
PAPER = "#FCF7EE"   # app.css --paper; the browser's own bar takes this colour on every page
BY = {t["key"]: t for t in TOOLS}
LIVE = [t for t in TOOLS if t["live"]]


def href(up, path):
    return (up + path) or "./"


def tabs(up, cur):
    return '<nav class="tabs" aria-label="Tools">' + "".join(
        f'<a class="tab c-{t["color"]}" href="{href(up, t["path"])}"' + (' aria-current="page"' if t["key"] == cur else "") + f'><span class="tab-l">{t["name"]}</span><span class="tab-s">{t["tab"]}</span></a>'
        for t in LIVE) + "</nav>"


def links(up, here):
    return '<nav class="llinks hide-phone" aria-label="Site">' + "".join(
        f'<a href="{up}{p}"' + (' aria-current="page"' if here == k else "") + f">{n}</a>"
        for k, p, n in (("guides", "guides/", "Guides"), ("pricing", "pricing/", "Pricing"))) + "</nav>"


def foot_rows(up):
    a = lambda p, n: f'<a class="link" href="{href(up, p)}">{n}</a>'
    # no dots between the links: on a phone they wrapped onto a line of their own (26 Dec 2026); the gap does the job
    return ('<p class="row foot-tools"><b>Tools</b>' + "".join(a(t["path"], t["name"]) for t in LIVE) + a("tools/", "All tools") + "</p>"
            '<p class="row">' + "".join(a(p, n) for p, n in (("guides/", "Guides"), ("pricing/", "Pricing"), ("about/", "About"),
                                                             ("terms/", "Terms"), ("privacy/", "Privacy"), ("refund/", "Refund policy"))) + "</p>")


def mini(up, t, ref):
    q = f'?ref={ref}'
    return (f'<a class="nx c-{t["color"]}" href="{up}{t["path"]}{q}"><img src="{up}{t["img"]}" width="{t["size"][0]}" height="{t["size"][1]}" alt="" loading="lazy">'
            f'<span class="nx-t"><small>{t["name"]}</small><b>{t["next_h"]}</b><span>{t["next_p"]}</span><em>{t["price"]}</em></span><i aria-hidden="true">→</i></a>')


def others(cur, n):
    return [BY[k] for k in NEXT[cur] if BY[k]["live"]][:n]


def next_cards(up, cur):
    """Shown once the work is finished, never before."""
    o = others(cur, 2)
    return '<section class="nextup" aria-label="Next"><p class="kicker">Next</p>' + "".join(mini(up, t, f"next-{cur}") for t in o) + "</section>" if o else ""


def more(up, cur):
    """Near the foot of each tool's own page: why the studio exists, and its other tools."""
    o = [t for t in LIVE if t["key"] != cur]
    if not o:
        return ""
    return ('<section class="wrap more" id="more"><p class="big hd">More designing. <span class="hl">Less formatting.</span></p>'
            '<p class="lede">Archi Studio does the computer work around your project, so your hours go into the design.</p>'
            '<div class="nxs">' + "".join(mini(up, t, f"more-{cur}") for t in o) + "</div></section>")


def shelf(up):
    return '<ul class="ts-shelf">\n' + "\n".join(
        f'    <li><a class="ts-tool" href="{href(up, t["path"])}">\n'
        f'      <div class="ts-ph b-{t["color"]}"><span class="ts-tag">{t["when"]}</span><img src="{up}{t["img"]}" width="{t["size"][0]}" height="{t["size"][1]}" alt="{t["alt"]}"></div>\n'
        f'      <div class="ts-bd"><h2>{t["name"]}</h2><p>{t["out"]}</p>\n'
        f'        <div class="ts-row"><span class="ts-chip {t["color"]}">{t["price"]}</span><span class="ts-chip">{t["time"]}</span><span class="ts-go">Open <i aria-hidden="true">→</i></span></div></div></a></li>'
        for t in LIVE) + "\n  </ul>"


def price_cards(up):
    """/pricing/: one card per thing you can buy, in the tools' order. Each card says what it is, what it costs, what
    you get and where to start (owner, 26 Dec 2026: the table became cards with a button). tools/make_llms.py reads the
    prices from data-plan and data-price here."""
    out = []
    for t in LIVE:
        many = len(t["plans"]) > 1
        for plan, usd, text in t["plans"]:
            label = t["name"] + (", " + plan if many else "")
            out.append(
                f'<li class="pc c-{t["color"]}" data-plan="{label}" data-price="US${usd}"><p class="pc-tool">{t["name"]}</p>'
                f'<h2 class="pc-name">{plan}</h2><p class="pc-price"><b>${usd}</b><span>US dollars · pay once</span></p>'
                f'<p class="pc-get">{text}</p><p class="pc-meta">Ready in {t["time"]}</p>'
                f'<a class="btn on pc-go" href="{href(up, t["path"])}?ref=pricing">{"Start with " + plan if many else "Start"}<i aria-hidden="true">→</i></a></li>')
    return '<ul class="pcs">' + "".join(out) + "</ul>"


def sub(pat, new, s, what, need=True):
    s2, n = re.subn(pat, lambda m: new(m) if callable(new) else new, s, flags=re.S)
    if need and not n:
        raise SystemExit(f"{what}: nothing matched {pat[:50]}")
    return s2


def mark(name, body, s, what, need=False):
    return sub(rf"(<!-- nav:{name} -->).*?(<!-- /nav:{name} -->)", lambda m: m[1] + body + m[2], s, what, need)


def page(rel, s, ver):
    up = "../" * rel.count("/")
    top = rel.split("/")[0]
    cur = next((t["key"] for t in TOOLS if t["path"] and rel == t["path"] + "index.html"), "board" if rel == "index.html" else None)
    slug = rel.split("/")[1] if rel.startswith("guides/") and rel.count("/") == 2 else None
    tool = GUIDE_TOOL.get(slug) or ("portfolio" if slug and "portfolio" in slug else None)   # new guides by the blog bot
    tool = tool if tool and BY[tool]["live"] and tool in GUIDE_CTA else None

    def header(m):
        h = m[0]
        logo = re.search(r'<a class="logo".*?</a>', h, re.S)[0]
        share = (re.search(r'<button type="button" class="fga-share".*?</button>', h, re.S) or [""])[0]
        if rel == "index.html":
            cta = ""
        elif cur:
            cta = '<a class="btn small on" href="#make" data-nav="start">Start</a>'
        elif slug or rel == "guides/index.html":
            cta = (f'<a class="btn small on" href="{up}{BY[tool]["path"]}?ref=guides-nav">{GUIDE_CTA[tool]["go"]}</a>' if tool
                   else f'<a class="btn small on" href="{up}?ref=guides-nav#upload">Make a board</a>')
        else:
            cta = ""
        here = "guides" if top == "guides" else "pricing" if top == "pricing" else None
        return '<header class="top lnav">' + logo + tabs(up, cur) + '<span class="spacer"></span>' + links(up, here) + cta + share + "</header>"

    s = sub(r'<header class="top lnav">.*?</header>', header, s, rel, need=False)
    s = sub(r'(<footer class="lfoot wrap">.*?</p>)\s*<p class="row.*?(?=\s*</footer>)', lambda m: m[1] + foot_rows(up), s, rel, need=False)
    s = re.sub(r'(<meta name="theme-color" content=")#[0-9A-Fa-f]{6}(")', r"\g<1>" + PAPER + r"\2", s)
    # ab.js (A/B tests and time-on-page) sits right after analytics.js on every page that counts visits
    s = re.sub(r'(<script src="(/|(?:\.\./)*)analytics\.js"></script>)(?:\s*<script src="(?:/|(?:\.\./)*)ab\.js[^"]*"></script>)?',
               lambda m: m[1] + '\n<script src="' + m[2] + "ab.js?v=" + ver["ab.js"] + '"></script>', s)
    s = re.sub(r"app\.css\?v=[0-9a-z]+", "app.css?v=" + ver["app.css"], s)
    s = re.sub(r"(?<!\w)app\.js\?v=[0-9a-z]+", "app.js?v=" + ver["app.js"], s)
    s = re.sub(r"nav\.js(\?v=[0-9a-z]+)?\"", "nav.js?v=" + ver["nav.js"] + '"', s)
    s = re.sub(r"guides\.css\?v=[0-9a-z]+", "guides.css?v=" + ver["guides/guides.css"], s)
    s = re.sub(r"tools\.css(\?v=[0-9a-z]+)?\"", "tools.css?v=" + ver["tools/tools.css"] + '"', s)
    if cur:
        s = mark("more", more(up, cur), s, rel, True)
        s = mark("next", next_cards(up, cur), s, rel, True)
    if rel == "index.html":
        s = mark("foot", foot_rows(up), s, rel, True)
    if rel == "tools/index.html":
        s = mark("shelf", shelf(up), s, rel, True)
    if rel == "pricing/index.html":
        s = mark("prices", price_cards(up), s, rel, True)
    if tool:
        c = GUIDE_CTA[tool]
        for end in ("top", "end"):
            def box(m):
                b = m[0]
                b = re.sub(r'<img class="gcta-pic" src="[^"]*"', f'<img class="gcta-pic" src="{c["img"]}"', b)
                b = re.sub(r'alt="[^"]*"', f'alt="{c["alt"]}"', b, count=1)
                b = re.sub(r'<p class="gcta-hd">.*?</p>', f'<p class="gcta-hd">{c[end]}</p>', b, flags=re.S)
                b = re.sub(r'<p class="gcta-sub">.*?</p>', f'<p class="gcta-sub">{c["sub"]}</p>', b, flags=re.S)
                b = re.sub(r'<a class="btn shiny" href="[^"]*"', f'<a class="btn shiny" href="/{BY[tool]["path"]}?ref=guides-{end}"', b)
                return re.sub(r'<span class="cta"><b>.*?</b><small>.*?</small>', f'<span class="cta"><b>{c["btn"]}</b><small>{c["small"]}</small>', b, flags=re.S)
            s = sub(rf'<aside class="gcta gcta-{end}".*?</aside>', box, s, rel)
    return s


def main():
    check = "--check" in sys.argv
    ver = {f: hashlib.md5((ROOT / f).read_bytes()).hexdigest()[:8] for f in ("app.css", "app.js", "nav.js", "ab.js", "guides/guides.css", "tools/tools.css")}
    stale = []
    for p in sorted(ROOT.rglob("*.html")):
        rel = p.relative_to(ROOT).as_posix()
        if rel.startswith((".", "social/", "seo/", "sample/")) or "/node_modules/" in rel:
            continue
        old = p.read_text(encoding="utf-8")
        new = page(rel, old, ver)
        if new != old:
            stale.append(rel)
            if not check:
                p.write_text(new, encoding="utf-8")
    print(("out of date: " if check else "updated: ") + (", ".join(stale) or "nothing"))
    if check and stale:
        sys.exit(1)


if __name__ == "__main__":
    main()
