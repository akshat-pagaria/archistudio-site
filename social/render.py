"""Turn a carousel script (JSON) into 1080 x 1350 JPEG slides with headless Chrome, and measure them.

Each slide is plain HTML + social/slides.css (the site's look). After the fonts load, a small script shrinks the
slide's text (the --k factor, down to 0.72) until nothing overflows. Then the page measures itself: every piece of
text and every picture is reported with its box and font size, so carousel.py can fail the post if text is too small,
too close to an edge, cut off, or a picture did not load.

    python3 social/render.py script.json out/      # render only (debug)
"""
from __future__ import annotations

import html
import io
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSS = (ROOT / "social" / "slides.css").read_text(encoding="utf-8")
W, H = 1080, 1350
FONTS = ("https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,800"
         "&family=DM+Sans:opsz,wght@9..40,400;9..40,500;9..40,700&family=JetBrains+Mono:wght@500;600&display=block")


def esc(s: str) -> str:
    return html.escape(str(s or ""), quote=True)


def rich(s: str) -> str:
    """Escape, then *words* -> highlighter mark."""
    return re.sub(r"\*([^*]+)\*", r"<mark>\1</mark>", esc(s))


def img_url(src: str) -> str:
    return (ROOT / src.lstrip("/")).resolve().as_uri()


def picture(src: str, tag: str = "") -> str:
    chip = f'<span class="chip white">{esc(tag)}</span>' if tag else ""
    return f'<div class="pic c"><img src="{img_url(src)}" alt="">{chip}</div>'


def slide_html(s: dict, i: int, n: int, images: dict[str, dict]) -> str:
    t = s.get("type")
    bg = s.get("bg") if s.get("bg") in ("coral", "lime", "ink") else ""
    cls, inner, extra = t, "", ""
    if t == "hook":
        kicker = f'<span class="chip">{esc(s["kicker"])}</span>' if s.get("kicker") else ""
        sub = f'<p class="sub">{rich(s["sub"])}</p>' if s.get("sub") else ""
        inner = f'{kicker}<h1>{rich(s["title"])}</h1>{sub}'
        extra = '<div class="swipe c">Swipe <span>→</span></div>'
    elif t == "point":
        tip = (f'<div class="card"><span class="label">{esc(s.get("tip_label") or "Try this")}</span>'
               f'<p class="body">{rich(s["tip"])}</p></div>') if s.get("tip") else ""
        inner = f'<div class="num">{esc(s.get("num", ""))}</div><h2>{rich(s["title"])}</h2><p class="body">{rich(s.get("body", ""))}</p>{tip}'
    elif t == "list":
        items = "".join(f'<div class="item"><b>{k + 1}</b><span>{rich(x)}</span></div>' for k, x in enumerate(s.get("items", [])))
        inner = f'<h2>{rich(s["title"])}</h2><div class="items">{items}</div>'
    elif t == "compare":
        inner = (f'<h2>{rich(s["title"])}</h2>'
                 f'<div class="card bad"><span class="label">{esc(s.get("bad_label") or "Instead of")}</span><p class="body">{rich(s["bad"])}</p></div>'
                 f'<div class="card good"><span class="label">{esc(s.get("good_label") or "Do this")}</span><p class="body">{rich(s["good"])}</p></div>')
    elif t == "statement":
        bg = bg or "lime"
        sub = f'<p class="sub">{rich(s["sub"])}</p>' if s.get("sub") else ""
        inner = f'<h1>{rich(s["text"])}</h1>{sub}'
    elif t == "image":
        meta = images.get(s["image"], {})
        cap = f'<p class="cap">{rich(s["caption"])}</p>' if s.get("caption") else ""
        credit = '<p class="credit">Photos: Wikimedia Commons, CC BY / BY-SA. Full credits in the caption.</p>' if meta.get("credit") else ""
        inner = f'<h2>{rich(s["title"])}</h2>{picture(s["image"], meta.get("tag", ""))}{cap}{credit}'
    elif t == "gallery":
        cap = f'<p class="cap">{rich(s["caption"])}</p>' if s.get("caption") else ""
        pics = "".join(picture(src) for src in s.get("images", [])[:4])
        credit = ('<p class="credit">Photos: Wikimedia Commons, CC BY / BY-SA. Full credits in the caption.</p>'
                  if any(images.get(x, {}).get("credit") for x in s.get("images", [])) else "")
        inner = f'<h2>{rich(s["title"])}</h2><div class="grid n{min(4, len(s.get("images", [])))}">{pics}</div>{cap}{credit}'
    elif t == "beforeafter":
        cap = f'<p class="cap">{rich(s["caption"])}</p>' if s.get("caption") else ""
        inner = (f'<h2>{rich(s["title"])}</h2><div class="pair">{picture(s["before"], "Before")}'
                 f'{picture(s["after"], "After")}</div>{cap}')
        inner = inner.replace('<span class="chip white">After</span>', '<span class="chip">After</span>')
    elif t == "cta":
        body = f'<p class="sub">{rich(s["body"])}</p>' if s.get("body") else ""
        asks = "".join(f'<span class="chip white">{esc(a)}</span>' for a in (s.get("asks") or ["Save this", "Send it to your studio"]))
        inner = f'<h1>{rich(s["title"])}</h1>{body}<div class="url c">archistudioai.com</div><div class="asks">{asks}</div>'
    else:
        raise ValueError(f"unknown slide type {t!r}")
    return f"""<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="{FONTS}"><style>{CSS}</style></head>
<body><div class="slide {cls} {bg}"><div class="frame">{inner}</div>{extra}
<div class="foot c"><span class="brand"><i>✦</i>Archi Studio</span><span class="count">{i}/{n}</span></div></div></body></html>"""


FIT_AND_MEASURE = r"""
async () => {
  await document.fonts.ready;
  await Promise.all([...document.images].map(im => im.complete ? 0 : new Promise(r => { im.onload = im.onerror = r; })));
  const root = document.documentElement, frame = document.querySelector('.frame');
  const over = () => frame.scrollHeight > frame.clientHeight + 1 || frame.scrollWidth > frame.clientWidth + 1 ||
    [...frame.querySelectorAll('.pic')].some(p => p.getBoundingClientRect().height < 300);
  let k = 1;
  while (over() && k > 0.72) { k = Math.round((k - 0.03) * 100) / 100; root.style.setProperty('--k', k); }
  const texts = [];
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const n = walker.currentNode; if (!n.textContent.trim()) continue;
    const range = document.createRange(); range.selectNodeContents(n);
    const r = range.getBoundingClientRect(); const cs = getComputedStyle(n.parentElement);
    if (r.width === 0 || cs.visibility === 'hidden') continue;
    texts.push({ text: n.textContent.trim().slice(0, 40), size: parseFloat(cs.fontSize), x0: r.left, y0: r.top, x1: r.right, y1: r.bottom });
  }
  const boxes = [...document.querySelectorAll('.c, .pic, .card, .item, .chip, h1, h2, p')].map(e => {
    const r = e.getBoundingClientRect(); return { cls: e.className, x0: r.left, y0: r.top, x1: r.right, y1: r.bottom }; });
  const imgs = [...document.images].map(im => ({ src: im.src.split('/').slice(-2).join('/'), ok: im.complete && im.naturalWidth > 0, h: im.getBoundingClientRect().height }));
  const fonts = { display: document.fonts.check('800 40px "Bricolage Grotesque"'), body: document.fonts.check('400 40px "DM Sans"') };
  const frameBox = frame.getBoundingClientRect();
  return { k, overflow: over(), texts, boxes, imgs, fonts, frame: { y1: frameBox.bottom } };
}
"""


def render(script: dict, out: Path, images: dict[str, dict], chrome_channel: str | None = None) -> list[dict]:
    """Render every slide to out/NN.jpg. Returns one measurement dict per slide."""
    from playwright.sync_api import sync_playwright
    from PIL import Image

    out.mkdir(parents=True, exist_ok=True)
    slides = script["slides"]
    n = len(slides)
    num = 0
    measures = []
    with sync_playwright() as p:
        browser = p.chromium.launch(channel=chrome_channel) if chrome_channel else p.chromium.launch()
        page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        for i, s in enumerate(slides, 1):
            if s.get("type") == "point":
                num += 1
                s.setdefault("num", num)
            doc = out / f"{i:02d}.html"
            doc.write_text(slide_html(s, i, n, images), encoding="utf-8")
            page.goto(doc.as_uri(), wait_until="networkidle")
            m = page.evaluate(FIT_AND_MEASURE)
            png = page.screenshot(type="png", clip={"x": 0, "y": 0, "width": W, "height": H})
            Image.open(io.BytesIO(png)).convert("RGB").save(out / f"{i:02d}.jpg", "JPEG", quality=90, optimize=True, progressive=False)
            doc.unlink()
            m["file"] = f"{i:02d}.jpg"
            measures.append(m)
        browser.close()
    return measures


def contact_sheet(out: Path, files: list[str], dest: Path) -> None:
    """All slides side by side (for the email, the run summary and the owner)."""
    from PIL import Image
    tw, th, gap, cols = 360, 450, 24, min(5, len(files))
    rows = (len(files) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw + (cols + 1) * gap, rows * th + (rows + 1) * gap), "#EDE4D3")
    for k, f in enumerate(files):
        im = Image.open(out / f).convert("RGB").resize((tw, th))
        sheet.paste(im, (gap + (k % cols) * (tw + gap), gap + (k // cols) * (th + gap)))
    sheet.save(dest, "JPEG", quality=85)


if __name__ == "__main__":
    script = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    cat = {x["src"]: x for x in json.loads((ROOT / "social" / "images.json").read_text())["images"]}
    o = Path(sys.argv[2])
    ms = render(script, o, cat, chrome_channel=(sys.argv[3] if len(sys.argv) > 3 else None))
    contact_sheet(o, [m["file"] for m in ms], o / "preview.jpg")
    print(json.dumps([{k: m[k] for k in ("file", "k", "overflow", "fonts")} for m in ms], indent=1))
