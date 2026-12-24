"""Each guide's own share picture, guides/<slug>/og.jpg (1200 x 630): the guide's title on cream, beside one of the
sample project's drawings. Links shared in chats, on Pinterest or in AI answers then show what the guide is about,
instead of the same picture for every guide. The words never sit on the drawing.

    python3 tools/make_guide_og.py                 every guide that has none yet
    python3 tools/make_guide_og.py SLUG [SLUG...]   these guides (made again)
    python3 tools/make_guide_og.py --all           all of them again

Needs Playwright with Chromium, and the internet for the two typefaces. It also points the page's og:image, its alt
text and the Article data at the new picture; nothing else on the page changes.
"""
import hashlib, html, io, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GUIDES, SITE, SHARED = ROOT / "guides", "https://archistudioai.com", "https://archistudioai.com/og.jpg?v=3"
# Guides whose text has no picture of the project: the drawing that fits the subject best.
FALLBACK = [("floor-plan", "/sample/deck/s09-plan.jpg"), ("section", "/sample/deck/s10-section.jpg"), ("question", "/sample/deck/s10-section.jpg"),
            ("thesis", "/sample/deck/s07-model-roof.jpg"), ("brief", "/sample/raw/sheet-1.jpg"), ("site", "/sample/deck/s04-site.jpg"),
            ("model", "/sample/deck/s07-model-fabric.jpg"), ("sketch", "/sample/deck/s05-sk1.jpg"), ("", "/sample/thumbs/board.jpg")]
# Guides where the first picture is not the one that says it best. (The site guide's maps need their OpenStreetMap credit beside them.)
PICK = {"how-to-present-site-analysis": "/sample/deck/s04-site.jpg",
        "architecture-concept-diagram-ideas": "/guides/architecture-concept-diagram-ideas/concept-diagram-massing-moves.webp",
        "architecture-jury-presentation-slides": "/guides/architecture-jury-presentation-slides/architecture-jury-presentation-12-slide-outline.webp",
        "architecture-jury-presentation-tips": "/guides/architecture-jury-presentation-tips/architecture-jury-talk-timeline.webp",
        "architecture-jury-presentation-ideas": "/guides/architecture-jury-presentation-ideas/architecture-jury-room-setup.webp"}
NAMES = {"architecture-design-brief-example-marked-up.webp": "a one-page brief with its requirements highlighted", "architecture-concept-three-findings.webp": "an empty plot with three findings marked on it",
         "concept-diagram-massing-moves.webp": "four small massing diagrams of one building", "check-ai-render-against-your-model.webp": "a model view beside an AI version with three changes circled",
         "architecture-jury-presentation-12-slide-outline.webp": "a 12-slide outline", "architecture-jury-talk-timeline.webp": "an eight-minute talk drawn as a timeline",
         "architecture-jury-room-setup.webp": "a plan of a jury room", "check-plan-against-section.webp": "a plan checked against its section",
         "architecture-sheet-sizes-compared.webp": "A sizes beside US ARCH sizes, to scale", "how-to-light-an-architecture-model-for-photos.webp": "a plan of a model lit from one side",
         "board.jpg": "the finished A1 presentation board", "s09-plan.jpg": "a floor plan", "s10-section.jpg": "a section drawing",
         "section.jpg": "a section drawing", "plan.jpg": "a floor plan", "s04-site.jpg": "a site plan", "sheet-1.jpg": "a hand-drawn site map",
         "free-a1-architecture-board-template.webp": "the free A1 templates, a portrait and a landscape grid", "s11-axo.jpg": "an exploded axonometric drawing", "s07-model-fabric.jpg": "a study model in fabric", "s07-model-roof.jpg": "a photo of the study model"}
CSS = """
*{box-sizing:border-box;margin:0}body{width:1200px;height:630px;background:#FFF6EA;color:#1B1A17;font-family:'DM Sans',sans-serif;
display:grid;grid-template-columns:592px 1fr;overflow:hidden}
.t{padding:56px 0 48px 60px;display:flex;flex-direction:column}
.k{align-self:flex-start;background:#CFF25A;border:3px solid #1B1A17;border-radius:999px;padding:7px 20px;font-weight:700;font-size:22px}
h1{font-family:'Bricolage Grotesque';font-weight:800;letter-spacing:-.028em;line-height:1.03;margin:auto 0;text-wrap:balance}
.l{font-family:'Bricolage Grotesque';font-weight:800;font-size:27px;display:flex;align-items:center;gap:12px}
.l i{display:grid;place-items:center;width:36px;height:36px;background:#FF5A36;border:3px solid #1B1A17;border-radius:10px;font-style:normal;font-size:19px}
.p{display:grid;place-items:center;padding:44px 52px 50px 34px;min-width:0;min-height:0}
.p img{max-width:100%;max-height:530px;border:4px solid #1B1A17;border-radius:14px;box-shadow:11px 11px 0 #1B1A17;background:#fff;display:block}
"""
FIT = """async()=>{await document.fonts.load("800 60px 'Bricolage Grotesque'");await document.fonts.ready;
const h=document.querySelector('h1');let s=80;const fit=()=>{h.style.fontSize=s+'px';return h.scrollWidth<=h.clientWidth+1&&h.offsetHeight<=390};
while(s>40&&!fit())s-=2;return [s,h.offsetHeight,document.fonts.check("800 60px 'Bricolage Grotesque'")]}"""


def picture(slug, page):
    if slug in PICK:
        return PICK[slug]
    a = page.find("</aside>", page.find("gcta-top")); body = page[a:page.find('class="gfaq"')]
    for src in re.findall(r'<img[^>]*src="(/(?:sample|guides)/[^"]+)"', body):
        if "/gallery/" not in src:                      # other people's boards need their credit beside them
            return src.replace("/board/section.jpg", "/deck/s10-section.jpg")   # the board's strip is too thin here
    return next(p for k, p in FALLBACK if k in slug)


def main(args):
    from playwright.sync_api import sync_playwright
    slugs = [a for a in args if not a.startswith("-")] or [p.parent.name for p in sorted(GUIDES.glob("*/index.html"))
                                                           if "--all" in args or not (p.parent / "og.jpg").exists()]
    if not slugs:
        return print("every guide has its share picture")
    with sync_playwright() as pw:
        b = pw.chromium.launch(); pg = b.new_page(viewport={"width": 1200, "height": 630})
        for slug in slugs:
            f = GUIDES / slug / "index.html"; t = f.read_text(encoding="utf-8")
            title = html.unescape(re.search(r"<title>(.*?)</title>", t, re.S).group(1)).split(" · Archi Studio")[0].strip()
            src = picture(slug, t); esc = lambda s: html.escape(s, quote=False)
            doc = (f'<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,800&family=DM+Sans:wght@700&display=block">'
                   f'<style>{CSS}</style><div class="t"><span class="k">Free guide</span><h1>{esc(title)}</h1><div class="l"><i>✦</i>Archi Studio</div></div>'
                   f'<div class="p"><img src="{(ROOT / src.lstrip("/")).as_uri()}"></div>')
            tmp = GUIDES / slug / ".og.html"; tmp.write_text(doc, encoding="utf-8")
            try:
                pg.goto(tmp.as_uri(), wait_until="networkidle"); size, height, font = pg.evaluate(FIT)
                if not font or height > 390:
                    raise RuntimeError(f"{slug}: typeface missing or title too long ({size}px, {height}px high)")
                shot = pg.screenshot(type="jpeg", quality=84)
            finally:
                tmp.unlink()
            (GUIDES / slug / "og.jpg").write_bytes(shot)
            url = f"{SITE}/guides/{slug}/og.jpg?v={hashlib.sha1(shot).hexdigest()[:8]}"
            alt = f'"{title}": the guide\'s title beside {NAMES.get(src.split("/")[-1], "a drawing")}' + (" from a student project" if src.startswith("/sample/") else "")
            old = re.search(r'<meta property="og:image" content="([^"]*)">', t).group(1)
            n = t.replace(f'<meta property="og:image" content="{old}">', f'<meta property="og:image" content="{url}">')
            n = re.sub(r'<meta property="og:image:alt" content="[^"]*">', lambda _: f'<meta property="og:image:alt" content="{html.escape(alt)}">', n, count=1)
            n = re.sub(r'(<meta name="twitter:image" content=")[^"]*', lambda m: m.group(1) + url, n)

            def data(m):
                d = json.loads(m.group(1))
                if d.get("@type") != "Article":
                    return m.group(0)
                d["image"] = [i for i in d["image"] if i != SHARED and f"/guides/{slug}/og.jpg" not in i] + [url]
                return f'<script type="application/ld+json">{json.dumps(d, ensure_ascii=False)}</script>'
            n = re.sub(r'<script type="application/ld\+json">(.*?)</script>', data, n, flags=re.S)
            f.write_text(n, encoding="utf-8"); print(slug, f"{size}px", f"{len(shot) // 1024} KB", src)
        b.close()


if __name__ == "__main__":
    main(sys.argv[1:])
