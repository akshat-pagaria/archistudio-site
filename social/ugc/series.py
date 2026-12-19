"""The first 14 Archi Studio Reels: six formats, three a day, built from free Gemini stills, Flow clips and the real
Archi Studio cards. Every Reel has its on-screen text burned in, so it posts as-is on X, Facebook and Instagram.

    python3 social/ugc/series.py            build all 14 into ~/Desktop/archistudio-reels/series/
    python3 social/ugc/series.py 03 07      build only those
    python3 social/ugc/series.py --plan     only rewrite series.md (the posting plan and captions)

Needs ffmpeg and Google Chrome. Stills: social/ugc/stills/ (Nano Banana, college account). Clips: the two Flow clips in
~/Desktop/archistudio-reels/ (flow-clip-reel-02.mp4, flow-clip-reel-05.mp4); they're not in git (too big).
Every product claim is from seo/facts.md; tips are from our own guides; numbers in the trend Reel are from research.md.
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import urllib.parse
from pathlib import Path

HERE = Path(__file__).parent
STILLS = HERE / "stills"
CLIPS = Path.home() / "Desktop" / "archistudio-reels"
OUT = CLIPS / "series"
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
LINK = "archistudioai.com"

# beat = (start s, end s, style, text, y px[, extra query]) ; times are on the FINAL Reel (clip + card + end card).
# Full-screen cards: put card text at y=170 (above the card). End card starts after scene + card.
REELS = [
    # ---------------------------------------------------------------- day 1
    dict(id="01", day=1, fmt="Lena", title="The model took three weeks",
         bg=("clip", "flow-clip-reel-02.mp4"), dur=8, card="board", end="chars",
         beats=[(0.3, 8, "pill", "the model: three weeks", 330),
                (8.3, 12.5, "pill", "the board: about seven minutes", 170)],
         caption="Spend the weeks on the model and the design. Archi Studio lays out the A1 board and the jury deck "
                 "from your own drawings and model photos, about 5 to 7 minutes after you pay.\n\nOn screen: our real "
                 "sample project, shared with the student's permission. Lena is a fictional character; video made with AI.",
         tags="#archstudent #architecturemodel #architectureschool"),
    dict(id="02", day=1, fmt="Top-down", title="Six drawings, zero layout",
         bg=("still", "topdown-sheets.jpg"), dur=7, card="board", end="ai",
         beats=[(0.3, 3.6, "pill", "jury in 12 hours. you have: 6 loose drawings", 300),
                (3.6, 7, "pill", "and zero layout", 300),
                (7.3, 11.5, "pill", "loose sheets in. one A1 board out.", 170)],
         caption="Plans, sections, sketches, a site plan and model photos, all on separate sheets. Archi Studio lines them "
                 "up on one A1 board with captions, labels, scale bars and north, plus a matching 10 to 15 slide jury "
                 "deck. From $6.49, pay once.\n\nOn screen: our real sample project, shared with the student's permission.",
         tags="#archstudent #presentationboard #architecturestudent"),
    dict(id="03", day=1, fmt="Jury tips", title="What jurors look for",
         bg=("still", "review-room.jpg"), dur=12, card=None, end="ai",
         beats=[(0.3, 12, "pill", "what jurors actually look for", 260),
                (2.2, 12, "n", "one clear idea", 560, "n=1"),
                (4.4, 12, "n", "drawings that prove it", 720, "n=2"),
                (6.6, 12, "n", "an answer to the site", 880, "n=3"),
                (8.8, 12, "n", "you, thinking on your feet", 1040, "n=4")],
         caption="What jurors look for:\n1. One idea.\n2. Drawings that prove it.\n"
                 "3. An answer to the site.\n4. You, thinking on your feet when they push back.\n\nThe full guide is "
                 f"free: {LINK}/guides/what-architecture-jurors-look-for/",
         tags="#archstudent #juryday #architecturestudent"),
    # ---------------------------------------------------------------- day 2
    dict(id="04", day=2, fmt="FAQ", title="FAQ: what do I upload?",
         bg=("still", "2am-desk.jpg"), dim=True, dur=10, card="screen", end="ai",
         beats=[(0.3, 10, "q", "What do I upload?", 300),
                (2.0, 10, "a", "plans, sections, elevations", 620),
                (3.8, 10, "a", "sketches and site maps", 760),
                (5.6, 10, "a", "model photos", 900),
                (7.4, 10, "a", "as PNG, JPG, WebP or PDF", 1040),
                (10.3, 14.5, "pill", "the real site: drop your sheets here", 170)],
         caption="FAQ: what do I upload?\nYour own drawings: plans, sections, elevations, sketches, site maps and model "
                 "photos, as PNG, JPG, WebP or PDF. Then answer a few quick questions and pay once. About 5 to 7 minutes "
                 f"later you get an A1 board and a matching jury deck.\n\n{LINK}",
         tags="#archstudent #architecturestudent #presentationboard"),
    dict(id="05", day=2, fmt="Lena", title="Stop redrawing your hero view",
         bg=("clip", "flow-clip-reel-05.mp4"), tight=True, split="sketch", end="chars",
         beats=[(0, 7, "pill", "architecture students: stop redrawing your hero view at 3am", 975, "f=44")],
         caption="Transform ($9.34) makes up to 15 new images from your own drawings: a hero view, plans and sections "
                 "redrawn, diagrams in the same family.\n\nOn screen: our real sample, a student's pencil sketch and the "
                 "hero view made from it, shared with permission. Lena is a fictional character; video made with AI.",
         tags="#archstudent #architecturesketch #architecturestudent"),
    dict(id="06", day=2, fmt="Founder", title="Why I built Archi Studio",
         bg=("still", "empty-studio.jpg"), dur=14, card=None, end="ai",
         beats=[(0.3, 3.2, "pill", "I'm an architect. I trained at CEPT.", 330),
                (3.2, 6.4, "pill", "in school, the night before every review went to arranging drawings", 330),
                (6.4, 9.6, "pill", "not to the design. not to rehearsing the talk.", 330),
                (9.6, 14, "pill", "so I built Archi Studio: your drawings in, a jury board out", 330),
                (9.8, 14, "sign", "AKSHAT PAGARIA · FOUNDER", 1400)],
         caption="I'm Akshat, an architect trained at CEPT University, Ahmedabad. Archi Studio grew out of the boards and "
                 "juries of architecture school: the hours spent arranging drawings the night before a review are hours "
                 "not spent on the design or on rehearsing the talk.\n\nIt works from your drawings. It doesn't design "
                 "the building for you: the idea and the decisions stay yours.",
         tags="#architecturestudent #archstudent #architectureschool"),
    # ---------------------------------------------------------------- day 3
    dict(id="07", day=3, fmt="Top-down", title="Pencil sketch to hero view",
         bg=("still", "topdown-trace.jpg"), dur=7, card="sketch", end="ai",
         beats=[(0.3, 3.6, "pill", "your sketch at 2am", 300),
                (3.6, 7, "pill", "the jury wants a hero view by 9", 300),
                (7.3, 11.5, "pill", "pencil sketch in. hero view out.", 170)],
         caption="Keep your sketch. Transform redraws it as a proper hero view, in the same family as your plans and "
                 "sections, with up to 15 new images in all. $9.34, pay once.\n\nOn screen: our real sample, a student's "
                 "pencil sketch and the hero view made from it, shared with permission.",
         tags="#archstudent #architecturesketch #architecturedrawing"),
    dict(id="08", day=3, fmt="Jury tips", title="48 hours to jury",
         bg=("still", "2am-desk.jpg"), dur=13, card=None, end="ai",
         beats=[(0.3, 13, "pill", "48 hours to jury: the plan", 260),
                (2.0, 13, "n", "day 1: freeze the design", 520, "n=1"),
                (4.0, 13, "n", "finish the drawings", 670, "n=2"),
                (6.0, 13, "n", "day 2: lay out, plot early", 820, "n=3"),
                (8.0, 13, "n", "rehearse", 970, "n=4"),
                (10.0, 13, "n", "sleep both nights", 1120, "n=5")],
         caption="48 hours to jury:\nDay 1: freeze the design. Finish the drawings.\n"
                 "Day 2: lay out the board, plot early, rehearse.\nSleep both nights.\n\nThe full plan "
                 f"is free: {LINK}/guides/architecture-jury-preparation-48-hours/",
         tags="#archstudent #juryprep #architecturestudent"),
    dict(id="09", day=3, fmt="FAQ", title="FAQ: can I edit it after?",
         bg=("still", "topdown-sheets.jpg"), dim=True, dur=9, card="board", end="ai",
         beats=[(0.3, 9, "q", "Can I edit it after?", 300),
                (2.0, 9, "a", "yes, in the browser", 620),
                (3.8, 9, "a", "swap pictures, crop, fix any line", 760),
                (5.6, 9, "a", "then download PDF, PowerPoint or InDesign", 900),
                (9.3, 13.5, "pill", "the real sample board, fully editable", 170)],
         caption="FAQ: can I edit it after?\nYes. Swap pictures, crop, fix any line in the browser, then download PDF, "
                 "PowerPoint or InDesign files and keep going in PowerPoint, Keynote, Google Slides, Canva or InDesign.\n\n"
                 f"On screen: our real sample project, shared with the student's permission.\n\n{LINK}",
         tags="#archstudent #presentationboard #architecturestudent"),
    # ---------------------------------------------------------------- day 4
    dict(id="10", day=4, fmt="Top-down", title="Spend the hours on the model",
         bg=("still", "topdown-model.jpg"), dur=13, card=None, end="ai",
         beats=[(0.3, 3.5, "pill", "spend your hours here", 300),
                (3.5, 13, "pill", "then photograph it right:", 300),
                (4.8, 13, "n", "plain backdrop", 560, "n=1"),
                (6.6, 13, "n", "one low side light", 710, "n=2"),
                (8.4, 13, "n", "camera at eye height", 860, "n=3"),
                (10.2, 13, "n", "keep the verticals straight", 1010, "n=4")],
         caption="Model photos with just a phone:\n1. A plain backdrop.\n2. One low light from the side.\n"
                 "3. The camera at eye height.\n"
                 "4. Straight verticals.\n\nFull guide, free: "
                 f"{LINK}/guides/how-to-photograph-architecture-models/",
         tags="#archstudent #architecturemodel #modelmaking"),
    dict(id="11", day=4, fmt="Lena", title="Why aren't you panicking?",
         bg=("clip", "flow-clip-reel-05.mp4"), mute=True, dur=8, card="screen", end="chars",
         beats=[(0.3, 3.8, "pill", "my studio-mate: jury's at 9, why aren't you panicking?", 300),
                (3.8, 8, "pill", "me, who uploaded my drawings an hour ago:", 300),
                (8.3, 12.5, "pill", "the real site", 170)],
         caption="Upload your plans, sections, sketches and model photos, answer a few questions, pay once. About 5 to 7 "
                 "minutes later: an A1 board and a matching jury deck. Then check every label and go to sleep.\n\n"
                 "Lena is a fictional character; video made with AI.",
         tags="#archstudent #juryday #studiolife"),
    dict(id="12", day=4, fmt="Jury tips", title="Fonts and colours for boards",
         bg=("still", "materials.jpg"), dur=12, card=None, end="ai",
         beats=[(0.3, 12, "pill", "fonts + colours for your board", 260),
                (2.0, 12, "n", "one sans-serif family", 560, "n=1"),
                (4.0, 12, "n", "four sizes, two weights", 710, "n=2"),
                (6.0, 12, "n", "colours from your materials", 860, "n=3"),
                (8.0, 12, "n", "one accent, for one thing", 1010, "n=4")],
         caption="Fonts and colours for a presentation board:\n1. One sans-serif family.\n2. Four sizes, two weights.\n"
                 "3. Take the palette from your materials.\n4. One accent colour, used for one thing.\n\nFull guide, free: "
                 f"{LINK}/guides/architecture-presentation-fonts-and-colours/",
         tags="#archstudent #architecturegraphics #presentationboard"),
    # ---------------------------------------------------------------- day 5
    dict(id="13", day=5, fmt="FAQ", title="FAQ: is it allowed?",
         bg=("still", "review-room.jpg"), dim=True, dur=11, card=None, end="ai",
         beats=[(0.3, 11, "q", "Is it allowed at my school?", 300),
                (2.0, 11, "a", "it works from your own drawings", 640),
                (3.8, 11, "a", "it doesn't design the building", 780),
                (5.6, 11, "a", "you check every label", 920),
                (7.4, 11, "a", "and your school's rules on AI come first", 1060)],
         caption="FAQ: is it allowed?\nArchi Studio composes and redraws your own drawings into a board and a deck. It "
                 "doesn't design the building: the idea, the plans and the decisions stay yours, and a jury will still "
                 f"ask you about them. Check your school's rules on AI, and check every label.\n\n{LINK}",
         tags="#archstudent #architectureschool #architecturestudent"),
    dict(id="14", day=5, fmt="Trend", title="What architecture students watched most",
         bg=("montage", ["empty-studio.jpg", "topdown-model.jpg", "2am-desk.jpg", "topdown-trace.jpg",
                         "review-room.jpg", "topdown-sheets.jpg", "materials.jpg", "empty-studio.jpg"]),
         dur=13, card=None, end="ai",
         beats=[(0.3, 3.4, "pill", "we studied the most-watched architecture Reels of 2026", 300),
                (3.4, 6.6, "pill", "#1: a silent studio moment + one line of text", 300),
                (6.6, 9.8, "pill", "#2: the real result on screen, explained", 300),
                (9.8, 13, "pill", "so that's what we'll post here. follow for jury season.", 300)],
         caption="We read the latest Reels of the biggest architecture creators on Instagram. Two formats passed a million "
                 "views: a silent studio moment with one line of text (1.1M, 1.6M), and a split screen with the real "
                 "result on top and a person explaining it (1M). Talking to camera on its own did much worse.\n\nSo "
                 "that's what this account posts: real studio life, jury tips from our guides, and real boards.",
         tags="#archstudent #architecturestudent #architectureschool"),
]

TIMES = {1: "1 pm", 2: "5 pm", 3: "9 pm"}  # suggested posting times (US Eastern), 1st/2nd/3rd Reel of a day


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)


def overlay_png(tmp: Path, i: int, style: str, text: str, y: int, extra: str = "") -> Path:
    out = tmp / f"ov{i:02d}.png"
    q = f"?s={style}&y={y}&t={urllib.parse.quote(text)}" + (f"&{extra}" if extra else "")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                    "--window-size=1080,1920", "--default-background-color=00000000", "--virtual-time-budget=4000",
                    f"--screenshot={out}", (HERE / "cards" / "overlay.html").as_uri() + q],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return out


def still_scene(src: Path, dur: float, out: Path, dim: bool, zoom_in: bool = True) -> None:
    z = f"(1+0.08*t/{dur})" if zoom_in else f"(1.08-0.08*t/{dur})"
    vf = (f"scale=w='trunc(1080*{z}/2)*2':h='trunc(1920*{z}/2)*2':eval=frame,crop=1080:1920,setsar=1,fps=30")
    if dim:
        vf += ",boxblur=18:2,eq=brightness=-0.12:saturation=0.8"
    run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "30", "-t", str(dur), "-i", str(src),
         "-f", "lavfi", "-t", str(dur), "-i", "anullsrc=r=48000:cl=stereo", "-vf", vf + ",format=yuv420p",
         "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-c:a", "aac", "-shortest", str(out)])


def build(r: dict) -> Path:
    tmp = Path(tempfile.mkdtemp())
    kind, src = r["bg"]
    parts, flags = [], []
    if kind == "still":
        scene = tmp / "scene.mp4"
        still_scene(STILLS / src, r["dur"], scene, r.get("dim", False), zoom_in=int(r["id"]) % 2 == 0)
        parts.append(str(scene))
    elif kind == "montage":
        each = r["dur"] / len(src)
        lst = tmp / "m.txt"
        lines = []
        for k, s in enumerate(src):
            p = tmp / f"m{k}.mp4"
            still_scene(STILLS / s, each, p, False, zoom_in=k % 2 == 0)
            lines.append(f"file '{p}'")
        lst.write_text("\n".join(lines))
        scene = tmp / "scene.mp4"
        run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(scene)])
        parts.append(str(scene))
    else:
        clip = CLIPS / src
        if r.get("mute"):
            muted = tmp / "muted.mp4"
            run(["ffmpeg", "-v", "error", "-y", "-i", str(clip), "-an", "-c:v", "copy", str(muted)])
            clip = muted
        parts.append(str(clip))
        if r.get("tight"):
            flags.append("--tight")
        if r.get("split"):
            flags += ["--split", f"1:{r['split']}"]
    if r.get("card"):
        parts.append(f"card:{r['card']}")
    if r["end"] == "ai":
        flags.append("--end-ai")
    joined = tmp / "joined.mp4"
    run([str(HERE / "make_ad.sh"), *parts, *flags, "-o", str(joined)])
    # Burn in the on-screen text.
    ins, chain, last = ["-i", str(joined)], [], "0:v"
    for i, b in enumerate(r["beats"]):
        t0, t1, style, text, y = b[:5]
        png = overlay_png(tmp, i, style, text, y, b[5] if len(b) > 5 else "")
        ins += ["-i", str(png)]
        lbl = f"v{i}"
        chain.append(f"[{last}][{i + 1}:v]overlay=0:0:enable='between(t,{t0},{t1})'[{lbl}]")
        last = lbl
    chain.append(f"[{last}]format=yuv420p[v]")
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / f"reel-{r['id']}-{r['fmt'].lower().replace(' ', '-')}.mp4"
    run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(chain), "-map", "[v]", "-map", "0:a",
         "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-c:a", "copy", "-movflags", "+faststart", str(out)])
    return out


def plan() -> str:
    out = ["# The first 14 Reels: posting plan", "",
           "Made by `series.py`: don't edit by hand. Built files: `~/Desktop/archistudio-reels/series/`. Every Reel has "
           "its text burned in, so it posts as-is. Post on **X** (@archistudioai) and the **Facebook page** now, and on "
           "**Instagram** once @archistudioai is back from review. Turn on Instagram's AI label; on X and Facebook the "
           "caption says it.", "",
           "Three a day, five days, at about 1 pm, 5 pm and 9 pm US Eastern (evening in Europe, afternoon and evening "
           "in the US). Each day mixes formats, so after five days you can compare them.", "",
           "| Day | Time (ET) | # | Format | Reel |", "|---|---|---|---|---|"]
    seen: dict[int, int] = {}
    for r in REELS:
        seen[r["day"]] = seen.get(r["day"], 0) + 1
        out.append(f"| {r['day']} | {TIMES[seen[r['day']]]} | {r['id']} | {r['fmt']} | {r['title']} |")
    out += ["", "Formats: **Top-down** (hands and desks from above, no faces), **Lena** (the fictional student), "
            "**FAQ** (one question about Archi Studio), **Jury tips** (from our guides), **Founder** (Akshat's own "
            "story, from the About page), **Trend** (what the research found). After five days, compare views, "
            "**shares** and saves per format and make more of the winner.", ""]
    for r in REELS:
        foot = f"\n\n{r['tags']}"
        cta = "" if LINK in r["caption"] else f"\n\n{LINK}"
        out += ["---", "", f"## {r['id']}. {r['title']} ({r['fmt']}, day {r['day']})", "",
                "**On screen:** " + " / ".join(f"\"{b[3]}\"" for b in r["beats"]), "",
                "**Caption:**", "", "```text", r["caption"] + cta + foot, "```", ""]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    (HERE / "series.md").write_text(plan())
    if "--plan" in sys.argv:
        sys.exit()
    pick = [a for a in sys.argv[1:] if not a.startswith("-")]
    for r in REELS:
        if pick and r["id"] not in pick:
            continue
        print(f"reel {r['id']}: {build(r)}", flush=True)
