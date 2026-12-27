#!/usr/bin/env python3
"""Founder Reels: cut the owner's own phone clips (filmed off the laptop, talking) into short split-screen Reels.

Layout, 1080 x 1920:  hook bar (top)  |  sharp product picture  |  caption bar  |  the owner's own footage.
All text sits in bars, never on a picture (owner's rule). The voice is the owner's own, cut and levelled.

    python3 social/ugc/founder.py            # build every Reel
    python3 social/ugc/founder.py board      # build one

Needs the raw clips in ~/Downloads (IMG_5386.MOV, IMG_5387.MOV) and a transcript with word times
(mlx_whisper --word-timestamps True --output-format json) in social/ugc/founder/. Output: ~/Desktop/archistudio-reels/founder/.
"""
import json, os, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image

HERE = Path(__file__).parent
RAW = Path.home() / "Downloads"
DATA = HERE / "founder"   # transcripts with word times + screenshots of the live pages (27 Dec 2026)
OUT = Path.home() / "Desktop" / "archistudio-reels" / "founder"
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
FPS = 30
W, H = 1080, 1920
HOOK_H, TOP_Y, TOP_H, CAP_Y, CAP_H, BOT_Y, BOT_H = 250, 250, 760, 1010, 160, 1170, 750
INK = (27, 26, 23)
FONTS = ('<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,800&family=DM+Sans:opsz,'
         'wght@9..40,500;9..40,700;9..40,800&family=JetBrains+Mono:wght@600&display=swap" rel="stylesheet">')

SITE_B = DATA / "site-board.png"      # 1440 px wide
SITE_P = DATA / "site-portfolio.png"
BEFORE, AFTER = HERE / "assets" / "board-before.png", HERE / "assets" / "board-after.png"

# seg = (first word, last word) of the transcript, in the order they play.
# top = (word index where this picture starts, picture, box at start, box at end); boxes are x0,y0,x1,y1 at 1080:760.
# foot = per seg: (footage start in the clip or None for "same as the voice", top edge of the crop, blur box or None).
REELS = {
    "board": dict(
        clip="IMG_5386.MOV", tr="a5386.json",
        hook="I’m an architect. I built this for<br><em>the night before your jury.</em>",
        segs=[(96, 106), (7, 17), (113, 130), (70, 77), (133, 148)],
        fix={127: "jury-ready", 128: "", 14: "architecture"},
        lime={100, 101, 127, 77, 138, 146},
        top=[(96, BEFORE, (0, 40, 824, 620), (0, 330, 824, 910)),
             (7, SITE_B, (130, 0, 1230, 774), (160, 30, 1220, 776)),
             (113, BEFORE, (0, 20, 824, 600), (60, 60, 764, 555)),
             (124, AFTER, (0, 40, 824, 620), (0, 420, 824, 1000)),
             (70, AFTER, (30, 60, 794, 598), (110, 110, 714, 535)),
             (133, SITE_B, (160, 640, 1280, 1428), (200, 700, 1240, 1432))],
        foot=[(None, 670, None), (11.0, 600, None), (None, 710, None), (36.0, 660, None), (None, 690, None)],
        end=dict(fine="FILMED BY THE ARCHITECT WHO BUILT IT"),
    ),
    "board-short": dict(   # same clip, 12 seconds, a different first line: to test hooks against each other
        clip="IMG_5386.MOV", tr="a5386.json",
        hook="Architecture students: stop giving<br><em>jury night to board layout.</em>",
        segs=[(96, 106), (113, 130)],
        fix={127: "jury-ready", 128: ""},
        lime={100, 101, 127},
        top=[(96, BEFORE, (0, 40, 824, 620), (0, 330, 824, 910)),
             (113, BEFORE, (0, 20, 824, 600), (60, 60, 764, 555)),
             (124, AFTER, (0, 40, 824, 620), (0, 420, 824, 1000))],
        foot=[(None, 670, None), (None, 710, None)],
        end=dict(fine="FILMED BY THE ARCHITECT WHO BUILT IT"),
    ),
    "portfolio": dict(
        clip="IMG_5387.MOV", tr="a5387.json",
        hook="10 projects. 10 separate PDFs.<br><em>One portfolio to send.</em>",
        segs=[(32, 47), (48, 64), (65, 65), (66, 69), (12, 18), (84, 97), (98, 101), (106, 107)],
        fix={},
        lime={36, 44, 54, 55, 56, 67, 69, 17, 18, 101},
        top=[(32, "card:p1", None, None), (48, "card:p2", None, None),
             (12, SITE_P, (130, 50, 1270, 852), (150, 70, 1250, 844)),
             (84, SITE_P, (140, 420, 820, 898), (140, 440, 790, 897)),
             (98, "card:p3", None, None)],
        # crops start below the browser pop-ups at the top right of the screen, so none of them shows
        foot=[(None, 790, None), (None, 720, None), (None, 720, None), (None, 810, None), (None, 800, None),
              (None, 730, None), (47.0, 620, None), (49.3, 700, None)],
        end=dict(fine="PDF ONLY · READ EVERY PAGE BEFORE YOU SEND",
                 line="Your studio work.<br><span>Laid out as a portfolio.</span>",
                 rows=[("Drawings, renders and CV in", "Up to 150 files, as messy as they are"),
                       ("3 PDFs back in 5–10 minutes", "Screen, print and a 5-page work sample"),
                       ("$14.49, pay once", "No subscription"),
                       ("Can’t make it? Full refund", "Something wrong? Email within 7 days")]),
    ),
}


def run(cmd, **kw):
    subprocess.run(cmd, check=True, **kw)


def shot(html: str, w: int, h: int, out: Path, tmp: Path) -> Image.Image:
    page = tmp / (out.stem + ".html")
    page.write_text(html, encoding="utf-8")
    run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
         f"--window-size={w},{h}", "--virtual-time-budget=5000", f"--screenshot={out}", page.as_uri()],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90)
    return Image.open(out).convert("RGB")


def text_sprite(hook: str, chunks: list[str], tmp: Path) -> Image.Image:
    rows = "".join(f'<div class="cap"><span>{c}</span></div>' for c in chunks)
    html = f"""<!doctype html><html><head><meta charset="utf-8">{FONTS}<style>
    html,body{{margin:0;background:#1B1A17;width:{W}px}}
    .hook{{height:{HOOK_H}px;box-sizing:border-box;padding:34px 50px 0;display:flex;align-items:center;justify-content:center;text-align:center;
      font:800 60px/1.18 'Bricolage Grotesque',sans-serif;letter-spacing:-.02em;color:#FFF6EA}}
    .hook em{{font-style:normal;color:#1B1A17;background:#CFF25A;padding:0 14px 4px;border-radius:10px}}
    .cap{{height:{CAP_H}px;display:flex;align-items:center;justify-content:center;font:800 68px/1 'DM Sans',sans-serif;letter-spacing:-.02em;color:#FFF6EA}}
    .cap b{{color:#CFF25A;font-weight:800}}
    </style></head><body><div class="hook"><div>{hook}</div></div>{rows}</body></html>"""
    return shot(html, W, HOOK_H + CAP_H * max(1, len(chunks)), tmp / "sprite.png", tmp)


CARD_CSS = """html,body{margin:0;width:1080px;height:760px;background:#FFF6EA;overflow:hidden;font-family:'DM Sans',sans-serif;color:#1B1A17}
 body{background-image:radial-gradient(#1b1a1714 2px,transparent 2px);background-size:26px 26px}
 .k{position:absolute;left:54px;top:40px;font:600 26px/1 'JetBrains Mono',monospace;letter-spacing:.08em;background:#1B1A17;color:#FFF6EA;padding:12px 18px;border-radius:999px}
 .k.g{background:#CFF25A;color:#1B1A17;border:4px solid #1B1A17}
 .f{position:absolute;width:150px;height:190px;background:#fff;border:5px solid #1B1A17;border-radius:16px;box-shadow:7px 7px 0 #1B1A17;box-sizing:border-box;padding:14px 10px}
 .f i{display:inline-block;font:800 22px/1 'DM Sans';font-style:normal;background:#FF5A36;border:3px solid #1B1A17;border-radius:8px;padding:5px 8px}
 .f u{display:block;text-decoration:none;height:9px;border-radius:5px;background:#1b1a1722;margin-top:11px}
 .f s{position:absolute;left:8px;right:8px;bottom:12px;text-decoration:none;font:600 15px/1.1 'JetBrains Mono',monospace;word-break:break-all}
 .arrow{position:absolute;font:800 120px/1 'DM Sans';color:#1B1A17}
 .book{position:absolute;width:300px;height:400px;background:#CFF25A;border:7px solid #1B1A17;border-radius:22px;box-shadow:12px 12px 0 #1B1A17;box-sizing:border-box;padding:30px 26px}
 .book b{display:block;font:800 46px/1.02 'Bricolage Grotesque',sans-serif;letter-spacing:-.02em}
 .book small{display:block;margin-top:14px;font:600 20px/1.3 'JetBrains Mono',monospace}
 .chips{position:absolute;left:54px;bottom:44px;display:flex;gap:14px}
 .chips span{font:700 30px/1 'DM Sans';background:#fff;border:4px solid #1B1A17;border-radius:999px;padding:12px 20px;box-shadow:5px 5px 0 #1B1A17}
 .rows{position:absolute;left:54px;right:54px;top:120px;background:#fff;border:6px solid #1B1A17;border-radius:28px;box-shadow:12px 12px 0 #1B1A17;padding:8px 34px}
 .r{display:flex;align-items:center;gap:22px;padding:22px 0;border-bottom:3px dashed #1b1a1730}.r:last-child{border:0}
 .r b{flex:none;width:52px;height:52px;border-radius:50%;background:#CFF25A;border:4px solid #1B1A17;box-sizing:border-box;display:grid;place-items:center;font:800 30px/1 'DM Sans'}
 .r div{font:700 40px/1.12 'DM Sans';letter-spacing:-.01em}.r small{display:block;font:500 28px/1.25 'DM Sans';color:#5E584E;margin-top:3px}"""
NAMES = ["studio-1", "housing-v7", "thesis", "site-model", "library", "pavilion", "urban", "school-2", "museum", "sketches"]
ROT = [-4, 3, -2, 5, -3, 2, -5, 3, -2, 4]


def files(x0, y0, sc, fade=1.0):
    out = ""
    for i, n in enumerate(NAMES):
        x, y = x0 + (i % 5) * 196 * sc, y0 + (i // 5) * 250 * sc
        out += (f'<div class="f" style="left:{x:.0f}px;top:{y:.0f}px;transform:scale({sc}) rotate({ROT[i]}deg);transform-origin:0 0;opacity:{fade}">'
                f'<i>PDF</i><u></u><u style="width:70%"></u><u style="width:85%"></u><s>{n}.pdf</s></div>')
    return out


def card(name: str, tmp: Path) -> Image.Image:
    if name == "p1":
        body = '<div class="k">10 PROJECTS · 10 SEPARATE PDFs</div>' + files(58, 150, 1.0)
    elif name == "p2":
        body = ('<div class="k">ONE FILE TO SEND</div>' + files(54, 190, 0.6) +
                '<div class="arrow" style="left:610px;top:270px">→</div>'
                '<div class="book" style="left:730px;top:130px"><b>Your portfolio</b><small>one PDF<br>all your projects</small></div>'
                '<div class="chips"><span>jobs</span><span>internships</span><span>master’s applications</span></div>')
    else:
        rows = [("3 PDFs come back", "Screen, print with bleed, and a 5-page work sample"),
                ("15 to 30 pages, A4 landscape", "From three to five projects"),
                ("Ready in 5 to 10 minutes", "You read every page before you send it"),
                ("$14.49, one payment", "No subscription")]
        body = ('<div class="k g">WHAT COMES BACK</div><div class="rows">' +
                "".join(f'<div class="r"><b>✓</b><div>{a}<small>{b}</small></div></div>' for a, b in rows) + "</div>")
    html = f'<!doctype html><html><head><meta charset="utf-8">{FONTS}<style>{CARD_CSS}</style></head><body>{body}</body></html>'
    return shot(html, 1080, 760, tmp / f"card-{name}.png", tmp)


def end_card(spec: dict, tmp: Path) -> Image.Image:
    html = (HERE / "cards" / "end-card.html").read_text(encoding="utf-8")
    html = html.replace("CHARACTERS ARE FICTIONAL · VIDEO MADE WITH AI", spec["fine"])
    if "line" in spec:
        html = html.replace("Messy drawings.<br><span>Jury-ready board.</span>", spec["line"])
        a = html.index('<div class="card">'); b = html.index('<div class="cta">')
        rows = "".join(f'<div class="row"><div class="tick"></div><div class="t">{x}<small>{y}</small></div></div>' for x, y in spec["rows"])
        html = html[:a] + f'<div class="card">{rows}</div>\n  ' + html[b:]
    return shot(html, W, H, tmp / "end.png", tmp)


def ease(u):
    return u * u * (3 - 2 * u)


def build(key: str) -> Path:
    r = REELS[key]
    tmp = Path(tempfile.mkdtemp())
    words = [w for s in json.loads((DATA / r["tr"]).read_text())["segments"] for w in s["words"]]
    clip = RAW / r["clip"]

    # 1. timeline: each seg's source in/out and where it lands
    segs, t = [], 0.0
    for a, b in r["segs"]:
        s = max(0.0, words[a]["start"] - 0.06)
        if a > 0: s = max(s, words[a - 1]["end"] - 0.02)
        e = words[b]["end"] + 0.12
        if b + 1 < len(words): e = min(e, max(words[b]["end"] + 0.03, words[b + 1]["start"] - 0.02))
        n = round((e - s) * FPS)
        segs.append(dict(a=a, b=b, s=s, dur=n / FPS, n=n, at=t)); t += n / FPS
    total_n = sum(x["n"] for x in segs)
    END_N = round(3.2 * FPS)

    def when(i):  # timeline time of transcript word i
        for x in segs:
            if x["a"] <= i <= x["b"]:
                return x["at"] + max(0.0, words[i]["start"] - x["s"])
        raise KeyError(i)

    # 2. captions: up to 3 words / 17 letters per chunk
    chunks = []
    for x in segs:
        cur = []
        def flush(nxt):
            if cur:
                chunks.append(dict(t=cur[0][0], html=" ".join(c[1] for c in cur))); cur.clear()
        for i in range(x["a"], x["b"] + 1):
            txt = r["fix"].get(i, words[i]["word"].strip())
            if not txt: continue
            plain = txt
            if i in r["lime"]: txt = f"<b>{txt}</b>"
            if cur and (len(cur) >= 3 or sum(len(c[2]) + 1 for c in cur) + len(plain) > 17):
                flush(i)
            cur.append((when(i), txt, plain))
            if plain[-1] in ".,?!":
                cur[-1] = (cur[-1][0], txt.replace(plain, plain.rstrip(",")), plain); flush(i)
        flush(None)
        chunks[-1]["seg_end"] = x["at"] + x["dur"]
    sprite = text_sprite(r["hook"], [c["html"] for c in chunks], tmp)
    hook_im = sprite.crop((0, 0, W, HOOK_H))
    cap_ims = [sprite.crop((0, HOOK_H + i * CAP_H, W, HOOK_H + (i + 1) * CAP_H)) for i in range(len(chunks))]

    # 3. top pictures
    tops = []
    for i, (wi, src, b0, b1) in enumerate(r["top"]):
        im = card(src[5:], tmp) if isinstance(src, str) else Image.open(src).convert("RGB")
        tops.append(dict(t=when(wi) if i else 0.0, im=im, b0=b0 or (0, 0, 1080, 760), b1=b1 or (30, 21, 1050, 739)))
    for i, tp in enumerate(tops):
        tp["end"] = tops[i + 1]["t"] if i + 1 < len(tops) else total_n / FPS

    # 4. base video (everything but the footage), piped frame by frame
    base = tmp / "base.mp4"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-pix_fmt", "yuv420p", str(base)],
                          stdin=subprocess.PIPE)
    bg = Image.new("RGB", (W, H), INK); bg.paste(hook_im, (0, 0))
    for f in range(total_n):
        tt = f / FPS
        tp = next(x for x in reversed(tops) if x["t"] <= tt + 1e-6)
        u = ease(min(1.0, (tt - tp["t"]) / max(0.001, tp["end"] - tp["t"])))
        box = tuple(a + (b - a) * u for a, b in zip(tp["b0"], tp["b1"]))
        fr = bg.copy()
        fr.paste(tp["im"].resize((W, TOP_H), Image.LANCZOS, box=box), (0, TOP_Y))
        ci = max((i for i, c in enumerate(chunks) if c["t"] <= tt + 0.04), default=None)
        if ci is not None: fr.paste(cap_ims[ci], (0, CAP_Y))
        ff.stdin.write(fr.tobytes())
    endim = end_card(r["end"], tmp)
    for f in range(END_N):
        z = 1 + 0.03 * f / END_N
        w2, h2 = W / z, H / z
        ff.stdin.write(endim.resize((W, H), Image.LANCZOS, box=((W - w2) / 2, (H - h2) / 2, (W + w2) / 2, (H + h2) / 2)).tobytes())
    ff.stdin.close(); ff.wait()

    # 5. footage strip + voice
    parts, aparts = [], []
    for i, x in enumerate(segs):
        fs, y0, blur = r["foot"][i]
        fs = x["s"] if fs is None else fs
        vf = f"crop=1080:{BOT_H}:0:{y0},fps={FPS},eq=gamma=1.12:contrast=1.06:saturation=1.12"
        if blur:
            bx, by, bw, bh = blur
            vf = (f"crop=1080:{BOT_H}:0:{y0},fps={FPS},split[m][p];[p]crop={bw}:{bh}:{bx}:{by},boxblur=22:3[q];"
                  f"[m][q]overlay={bx}:{by},eq=gamma=1.12:contrast=1.06:saturation=1.12")
        p = tmp / f"v{i}.mp4"
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{fs:.3f}", "-i", str(clip), "-frames:v", str(x["n"]), "-an",
             "-filter_complex" if blur else "-vf", vf, "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-pix_fmt", "yuv420p", str(p)])
        parts.append(p)
        ap = tmp / f"a{i}.wav"
        d = x["dur"]
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{x['s']:.3f}", "-t", f"{d:.4f}", "-i", str(clip), "-vn", "-ac", "1", "-ar", "48000",
             "-af", f"afade=t=in:d=0.02,afade=t=out:st={d - 0.03:.4f}:d=0.03", str(ap)])
        aparts.append(ap)
    (tmp / "v.txt").write_text("".join(f"file '{p}'\n" for p in parts))
    (tmp / "a.txt").write_text("".join(f"file '{p}'\n" for p in aparts))
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(tmp / "v.txt"), "-c", "copy", str(tmp / "foot.mp4")])
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(tmp / "a.txt"),
         "-af", f"highpass=f=90,afftdn=nf=-25,loudnorm=I=-15:TP=-1.5:LRA=11,apad=pad_dur={END_N / FPS}", "-ar", "48000", str(tmp / "voice.wav")])

    # 6. put it together
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / f"founder-{key}.mp4"
    tb = total_n / FPS
    run(["ffmpeg", "-v", "error", "-y", "-i", str(base), "-i", str(tmp / "foot.mp4"), "-i", str(tmp / "voice.wav"),
         "-filter_complex", f"[0:v][1:v]overlay=0:{BOT_Y}:enable='lt(t,{tb:.4f})':eof_action=pass[v]",
         "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", str(FPS),
         "-c:a", "aac", "-b:a", "160k", "-ac", "2", "-t", f"{tb + END_N / FPS:.3f}", "-movflags", "+faststart", str(out)])
    print(f"{out}  {tb + END_N / FPS:.1f}s  captions: " + " | ".join(c["html"] for c in chunks))
    return out


if __name__ == "__main__":
    for k in (sys.argv[1:] or list(REELS)):
        build(k)
