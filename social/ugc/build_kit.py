"""Builds the paste-ready parts of the Archi Studio UGC kit from one source, so the character and style text is
word-for-word the same in every prompt (that sameness is what keeps Lena looking like Lena).

    python3 social/ugc/build_kit.py

Writes:
    social/ugc/ads.md                            10 ready Reels: hook, clip prompts, join command, caption
    social/ugc/skill/archistudio-ugc/SKILL.md    the Gemini Skill (upload once in Gemini: Customize > Skills)

Edit the blocks or ADS below, then run it again. Don't hand-edit the two output files.
Product facts come only from seo/facts.md. If the site changes, change facts.md first, then PRODUCT below.
The formats and hooks follow research.md (what top architecture creators' Reels do, Dec 2026).
"""
from __future__ import annotations

import re
from pathlib import Path

HERE = Path(__file__).parent

# ---------------------------------------------------------------------------------------------------------------
# Fixed blocks. Change these only on purpose: every past and future ad depends on them.
# ---------------------------------------------------------------------------------------------------------------

LENA = (
    "Lena: a 23-year-old woman, a third-year architecture student. Light-medium skin with a warm undertone, dark "
    "brown eyes, straight black hair cut in a chin-length bob with a blunt fringe, round thin black metal glasses, "
    "a small silver hoop in each ear, no makeup. She wears an oversized black crewneck sweater with no logo, "
    "sleeves pushed up to the elbows. Same face, hair, glasses and outfit as in the reference photo."
)
LENA_VOICE = (
    "Lena's voice: low-mid pitch, calm and dry, a little tired, General American accent, deadpan humour, "
    "speaks clearly and not too fast."
)
THEO = (
    "Theo: Lena's studio-mate, a 24-year-old man, also an architecture student. Warm brown skin, short black curly "
    "hair, a neat short beard, a rust-orange corduroy overshirt over a white t-shirt. Same face, hair and outfit as "
    "in his reference photo."
)
THEO_VOICE = "Theo's voice: bright, quick and a little panicky, General American accent."
LAPTOP = (
    "The laptop: a plain silver laptop with no logo. Its screen always faces away from the camera or is seen only "
    "from a steep side angle; never show what is on the screen."
)
DRAWINGS = (
    "The drawings: loose pencil sketches on white paper and yellow trace, grey printed plans and a small white card "
    "model. Keep them at an angle or softly out of focus; never zoom in on them and never show readable writing."
)
SELFIE_STYLE = (
    "Style: vertical 9:16 smartphone selfie video, filmed on a phone's front camera held at arm's length, small "
    "natural hand shake, phone auto-exposure, real light from lamps or windows. A real, lived-in place with a little "
    "clutter, not a set. Natural skin texture with pores and small imperfections, nothing airbrushed. Casual, "
    "unscripted delivery: tiny pauses, she glances away from the lens for a moment, one small dry smile. "
    "One continuous take."
)
SPLIT_FRAMING = (
    "Framing: keep her head and shoulders in the upper half of the frame with a little space above her head; the "
    "lower half can be her sweater and the desk."
)
MOMENT_STYLE = (
    "Style: vertical 9:16 phone video propped on a desk or held by a friend a little way off, a candid moment, not a "
    "selfie: she doesn't look at the camera for most of the clip. Small natural movements, phone auto-exposure, real "
    "light from desk lamps or windows, a real lived-in place with a little clutter, not a set. Natural skin texture, "
    "nothing airbrushed. One continuous take."
)
SKIT_STYLE = (
    "Style: vertical 9:16 phone video, propped up against a desk lamp or held by a friend, slightly off-level, "
    "real light, a real lived-in architecture studio or apartment, not a set. Natural skin texture, nothing "
    "airbrushed. Casual, overlapping, unscripted feel. One continuous take."
)
AUDIO_RULES = (
    "Audio: only the spoken lines, recorded on a phone mic in a room, faint room tone. No music. "
    "No subtitles, no captions, no on-screen text, no logos, no watermark."
)
MOMENT_AUDIO = (
    "Audio: only natural room sound (paper, a pencil, a desk lamp's hum), recorded on a phone. Nobody speaks. "
    "No music. No subtitles, no captions, no on-screen text, no logos, no watermark."
)

# How the call to action is spoken, so the voice says the site right ("archistudioai.com").
SPOKEN_URL = "Archi Studio A I dot com"

SETTINGS = {
    "studio": "a university architecture studio late at night, long shared desks with green cutting mats, white "
              "foam and card models, rolls of yellow trace paper, desk lamps on, the rest of the studio dark behind her",
    "desk": "Lena's small apartment desk by a window at night, a warm desk lamp on, a cutting mat, pencil sketches "
            "and trace paper pinned to the wall behind her, a mug of cold coffee",
    "pinup": "a university architecture studio's pin-up wall late in the evening, cork boards, push pins, a few "
             "sheets pinned up softly out of focus, desk lamps behind her",
    "hallway": "a school corridor in the morning outside a review room, a row of empty chairs, pin-up boards on the "
               "wall softly out of focus behind her",
    "street": "a campus path between concrete and brick buildings in the early morning, overcast daylight",
    "couch": "Lena on a worn couch in soft daylight, a knitted blanket, a closed silver laptop beside her, a mug on "
             "the side table",
    "cafe": "a window seat in a busy neighbourhood coffee shop in the morning, daylight, cups and people softly out "
            "of focus",
    "kitchen": "a small shared student kitchen in the evening, warm overhead light, mugs and a cereal box on the "
               "counter, a white card model on the table",
}

CARDS = {
    "board": "the real sample's loose sheets, then the A1 board Archi Studio made from them",
    "sketch": "the real sample's pencil sketch, then the hero view Archi Studio made from it",
    "screen": "the live archistudioai.com home page, scrolling from \"Drop your sheets here\" down to the board",
}

FORMATS = {
    "moment": "**Studio moment**: one silent clip of Lena doing something real, one big line of on-screen text, a "
              "trending sound. The most-viewed format among architecture students, and the safest for AI (no lip-sync)",
    "split": "**Split screen**: the real board or site fills the top half, Lena explains in the bottom half. Show It "
             "Better's top format",
    "story": "**Selfie story**: Lena talks to the camera in two clips; the second is a split screen with the real "
             "board or site on top",
    "skit": "**Skit**: Lena and her studio-mate Theo, one short line each",
}

# ---------------------------------------------------------------------------------------------------------------
# The ten Reels. kind: moment / split / story / skit. sells: False = a "jab" that sells nothing in the video.
# parts: what make_ad.sh joins, in order: "clip" (a Gemini clip, in clips order) or "card:<kind>" (a real card,
# 4.5 s, full screen). split: (clip number, card) for a split screen. text: on-screen text to add in Instagram,
# one entry per part. The overlay or card always shows the real sample or site, never "Lena's board": while a board
# card is up, lines say what Archi Studio does, never "this is my board".
# ---------------------------------------------------------------------------------------------------------------

ADS = [
    dict(
        n=1, title="Jury at nine", kind="story", sells=True, angle="Jury panic the night before",
        parts=["clip", "clip"], split=(2, "board"), comment="BOARD",
        text=["jury at 9am. board: not started", "(split screen, no text needed: the board is the text)"],
        clips=[
            dict(setting="studio", props=["drawings"],
                 action="She leans close to the camera, exhausted, then tilts the phone to show the messy desk of "
                        "sketches and models behind her and tilts it back to her face.",
                 lines=[("Lena", "It's ten p.m., my jury is at nine, and my drawings are six separate files that "
                                 "have never met.")]),
            dict(setting="studio", props=["laptop"],
                 action="Calmer now, she sits back next to her open laptop, points up toward the top of the frame, "
                        "then looks back at the lens with a small dry smile.",
                 lines=[("Lena", "About seven minutes after paying: an A one board and a jury deck from your "
                                 f"drawings. {SPOKEN_URL}.")]),
        ],
        caption="Six loose files the night before jury? Upload your plans, sections, sketches and model photos, answer "
                "a few questions, and about 5 to 7 minutes after you pay you get an A1 board and a matching jury "
                "deck. Still editable. Then check every label and go to sleep.",
        hashtags="#archstudent #architecturestudent #juryday",
    ),
    dict(
        n=2, title="The model took three weeks", kind="moment", sells=True, angle="Hours go to the model, not the board",
        parts=["clip", "card:board"], comment="BOARD",
        text=["the model: three weeks", "the board: about seven minutes"],
        clips=[
            dict(setting="studio", props=["drawings"],
                 action="Late at night she leans over a small white card model and glues one tiny piece into place "
                        "with tweezers, very carefully, then sits back slowly and just stares at it.",
                 lines=[]),
        ],
        caption="Spend the weeks on the model and the design. Archi Studio lays out the A1 board and the jury deck from "
                "your own drawings and model photos, about 5 to 7 minutes after you pay. The card in this Reel is our "
                "real sample project, shared with the student's permission.",
        hashtags="#archstudent #architecturemodel #architectureschool",
    ),
    dict(
        n=3, title="Line weights at 3am", kind="moment", sells=False, angle="Jab: a joke students send to classmates",
        parts=["clip"], comment="GUIDE",
        text=["pov: it's 3am and you're arguing with yourself about line weights"],
        clips=[
            dict(setting="desk", props=["drawings"],
                 action="She leans very close to a drawing with a fine pen, hesitates, pulls back, leans in again, "
                        "then slowly lowers her forehead onto the desk and stays there.",
                 lines=[]),
        ],
        caption="Line weights, the 3am version, so you can sleep:\n1. Heaviest line where the plan or section is cut.\n"
                "2. Lighter for what you see beyond.\n3. Lightest for floor patterns and furniture.\n"
                "4. Same poché on every drawing.\n5. One accent colour, used for one thing.\n"
                "The full guide, How to present plans and sections, is free on archistudioai.com/guides",
        hashtags="#archstudent #architecturestudent #architecturedrawing",
    ),
    dict(
        n=4, title="Five guides before jury", kind="moment", sells=False, angle="Jab: a list people save",
        parts=["clip"], comment="GUIDES",
        text=["pov: you skipped three all-nighters with these 5 guides"],
        clips=[
            dict(setting="street", props=[],
                 action="Lena walks calmly toward the studio building in the morning with a coffee in one hand and a "
                        "black drawing tube over her shoulder, the camera following a little behind and beside her.",
                 lines=[]),
        ],
        caption="Save this for the week before jury:\n"
                "1. What jurors look for: one idea, drawings that prove it, an answer to the site.\n"
                "2. Jury prep in 48 hours: freeze the design, finish drawings, lay out, plot early, rehearse, sleep.\n"
                "3. How to lay out an A1 board: margins, a column grid, a reading order.\n"
                "4. Photograph your model with a phone: plain backdrop, one low side light.\n"
                "5. Fonts and colours for boards: one family, four sizes, one accent colour.\n"
                "All free on archistudioai.com/guides",
        hashtags="#archstudent #architectureschool #juryprep",
    ),
    dict(
        n=5, title="Stop redrawing your hero view", kind="split", sells=True,
        angle="Call-out hook, the result on screen (Transform)",
        parts=["clip"], split=(1, "sketch"), comment="HERO",
        text=["architecture students: stop redrawing your hero view at 3am"],
        clips=[
            dict(setting="desk", props=["laptop"],
                 action="She talks to the camera, points up toward the top of the frame at the start, then shrugs.",
                 lines=[("Lena", "Architecture students, stop redrawing your hero view at three a.m. Transform "
                                 "redraws your sketch as a proper hero view.")]),
        ],
        caption="Transform ($9.34) makes up to 15 new images from your own drawings: a hero view, plans and sections "
                "redrawn, diagrams in the same family. On screen: our real sample, a student's pencil sketch and the "
                "hero view made from it, shared with permission.",
        hashtags="#archstudent #architecturesketch #architecturestudent",
    ),
    dict(
        n=6, title="But my board looks so empty", kind="moment", sells=True, angle="A student's own complaint, in quotes",
        parts=["clip", "card:board"], comment="BOARD",
        text=["\"but my board looks so empty\"", "loose sheets in. one A1 board out."],
        clips=[
            dict(setting="pinup", props=["drawings"],
                 action="She pins one large, almost empty sheet to the cork board, steps back, tilts her head, and "
                        "crosses her arms. The sheet stays softly out of focus.",
                 lines=[]),
        ],
        caption="An empty board is usually a layout problem, not a design problem. Archi Studio lines up your plans, "
                "sections, sketches and model photos on one A1 board with captions, labels, scale bars and north, "
                "plus a matching jury deck. On screen: our real sample, shared with the student's permission.",
        hashtags="#archstudent #presentationboard #architecturestudent",
    ),
    dict(
        n=7, title="48 hours to jury", kind="split", sells=True, angle="The 48-hour jury plan",
        parts=["clip"], split=(1, "screen"), comment="PLAN",
        text=["48 hours to jury: the plan"],
        clips=[
            dict(setting="studio", props=["laptop"],
                 action="Sitting at her studio desk, she points up toward the top of the frame, then counts on her "
                        "fingers.",
                 lines=[("Lena", "Forty-eight hours to jury. Day one: finish the drawings. Day two: upload "
                                 "everything, then rehearse.")]),
        ],
        caption="48 hours to jury:\nDay 1: freeze the design. Finish the drawings. Stop redrawing the plan.\n"
                "Day 2: lay out the board and deck, check every label, rehearse twice, sleep.\n"
                "Archi Studio does the layout part from your drawings, about 5 to 7 minutes after you pay.",
        hashtags="#archstudent #juryprep #architecturestudent",
    ),
    dict(
        n=8, title="Who designed your board?", kind="story", sells=True, angle="\"My tutor asked who designed my board\"",
        parts=["clip", "clip"], split=(2, "screen"), comment="BOARD",
        text=["my tutor asked who designed my board", ""],
        clips=[
            dict(setting="hallway", props=[],
                 action="She films herself just outside the review room, eyebrows raised, glancing back at the door "
                        "once.",
                 lines=[("Lena", "My tutor just asked who designed my board. Like it was some kind of trick question.")]),
            dict(setting="hallway", props=[],
                 action="She shrugs, points up toward the top of the frame, then looks straight into the lens.",
                 lines=[("Lena", "I did. I designed the building. Archi Studio just laid out my drawings. "
                                 f"{SPOKEN_URL}.")]),
        ],
        caption="Your design, your drawings: Archi Studio only composes the A1 board and the jury deck from them. "
                "Check your school's rules on AI use, and check every label before you present.",
        hashtags="#archstudent #architectureschool #architecturestudent",
    ),
    dict(
        n=9, title="Is that allowed?", kind="skit", sells=True, angle="Studio skit the night before jury",
        parts=["clip", "clip", "card:screen"], comment="BOARD",
        text=["11pm in studio, jury at 9", "", "the honest answer: it's your design"],
        clips=[
            dict(setting="studio", props=["drawings"],
                 action="Theo rushes up to Lena's desk holding a half-cut card model. Lena sits calmly in front of "
                        "her drawings.",
                 lines=[("Theo", "Jury's at nine. Where's your board?"),
                        ("Lena", "Right now it's six loose files. Give me ten minutes.")]),
            dict(setting="studio", props=["laptop"],
                 action="Lena turns to Theo beside her laptop. Theo leans in, frowning. Lena speaks most of the "
                        "clip; Theo's line is short.",
                 lines=[("Lena", "A one board and a jury deck. I just check every label."),
                        ("Theo", "Wait, is that allowed?"),
                        ("Lena", "My design. Check your school's rules.")]),
        ],
        caption="It composes your own drawings into an A1 board and a jury deck. The design stays yours, you check "
                "every label, and your school's rules on AI come first.",
        hashtags="#archstudent #studiolife #juryday",
        ref="lena-theo.jpg",
    ),
    dict(
        n=10, title="Paid once", kind="split", sells=True, angle="Price and the free redo",
        parts=["clip"], split=(1, "screen"), comment="BOARD",
        text=["what my jury board cost (not counting sleep)"],
        clips=[
            dict(setting="couch", props=[],
                 action="Relaxed on the couch, she points up toward the top of the frame, then pulls the blanket over "
                        "her knees.",
                 lines=[("Lena", "Six forty-nine, paid once, no subscription. Not jury-ready? Free redo or your money "
                                 f"back. {SPOKEN_URL}.")]),
        ],
        caption="From $6.49, paid once, no subscription. Not jury-ready? One free redo or your money back within 7 "
                "days. Transform, with up to 15 new images, is $9.34.",
        hashtags="#archstudent #architecturestudent #juryday",
    ),
]

EXTRA_HOOKS = [
    "POV: it's midnight, jury is at nine, and your A1 sheet is still a blank artboard.",
    "\"But my plans look so flat\"",
    "These 5 guides got me through third-year juries.",
    "Architecture students: stop aligning text boxes at 4am.",
    "Every architecture student has this folder: final, final two, final actual.",
    "Things architecture school doesn't teach you: layout eats more hours than design.",
    "POV: your model photos were taken on your bedsheet with the phone flash.",
    "Nobody told me the jury also wants slides.",
    "Pencil people, you're safe. Your sketch is still the work.",
    "The studio is empty, jury is at nine, and I'm weirdly calm.",
]

# What the Skill may say about the product. Only from seo/facts.md.
PRODUCT = """- Archi Studio (archistudioai.com) is an AI architecture presentation generator for architecture students.
  It turns the student's own plans, sections, elevations, sketches, renders and model photos into a jury-ready
  A1 presentation board and a matching 10-15 slide jury deck.
- How it works: upload your drawings (PNG, JPG, WebP or PDF), answer a few quick questions (what you're making,
  name, project title, location, program, how far AI should go, your concept in a few words), pay once. The board
  and deck are ready in about 5 to 7 minutes after you pay, and Archi Studio emails a link. Then edit in the
  browser (swap pictures, crop, fix any line) and download.
- Files: PDF, PowerPoint and InDesign. Keep editing in PowerPoint, Keynote, Google Slides, Canva or InDesign.
  Works on a phone; a laptop is easier for editing a big board.
- Polish, $6.49: one A1 board and one jury deck. Your drawings cleaned up and lined up, up to 10 new images
  made by AI, captions, labels, scale bars and north.
- Transform, $9.34: everything in Polish, with up to 15 new images: hero view, plans and sections redrawn, new
  diagrams in the same family.
- One payment per project, no subscription, nothing renews. Say "from six forty-nine" for the starting price.
- Not jury-ready? One free redo, or your money back within 7 days of getting your files.
- Uploads and results are kept 30 days, then deleted. Files are never sold or used to train AI.
- Free guides for students at archistudioai.com/guides (jury prep, A1 layout, plans and sections, model photos,
  fonts and colours, and more).
- Never claim: a free tier, free trial or free preview (you pay before the board is made), a subscription,
  discounts, other sheet sizes (A0, A2, 24 x 36), Revit/Rhino/SketchUp/AutoCAD plugins, printing or plotting,
  that it designs the building or checks the design, user numbers, ratings, reviews, awards, school
  partnerships, grades or "used by students at" any school. No other prices exist."""

# ---------------------------------------------------------------------------------------------------------------


def clip_prompt(ad: dict, clip: dict, i: int) -> str:
    talking = bool(clip["lines"])
    who = [LENA] + ([LENA_VOICE] if talking else [])
    if ad["kind"] == "skit":
        who += [THEO, THEO_VOICE]
    parts = [" ".join(who)]
    if "laptop" in clip["props"]:
        parts.append(LAPTOP)
    if "drawings" in clip["props"]:
        parts.append(DRAWINGS)
    parts.append(f"Scene: {SETTINGS[clip['setting']]}. {clip['action']}")
    if talking:
        said = []
        for speaker, line in clip["lines"]:
            to = " to the camera" if ad["kind"] != "skit" else ""
            said.append(f'{speaker} says{to}: "{line}"')
        parts.append("Dialogue, in this order, lips in sync: " + " Then ".join(said))
    else:
        parts.append("Nobody speaks in this clip.")
    if ad["kind"] == "skit":
        parts.append(SKIT_STYLE)
    elif ad["kind"] == "moment":
        parts.append(MOMENT_STYLE)
    else:
        parts.append(SELFIE_STYLE)
    if ad.get("split") and ad["split"][0] == i:
        parts.append(SPLIT_FRAMING)
    parts.append(AUDIO_RULES if talking else MOMENT_AUDIO)
    return "\n\n".join(parts)


def attachments(ad: dict) -> str:
    if ad["kind"] == "skit":
        return f"`social/ugc/refs/{ad.get('ref', 'lena-theo.jpg')}` (or `lena-front.jpg` + `theo-front.jpg`)"
    return "`social/ugc/refs/lena-front.jpg`"


def words(clip: dict) -> int:
    return sum(len(re.findall(r"[\w']+", line)) for _, line in clip["lines"])


def join_line(ad: dict) -> str:
    args, c = [], 0
    for p in ad["parts"]:
        if p == "clip":
            c += 1
            args.append(f"clip{c}.mp4")
        else:
            args.append(p)
    talking = any(cl["lines"] for cl in ad["clips"])
    if talking:
        args.append("--tight")
    if ad.get("split"):
        args.append(f"--split {ad['split'][0]}:{ad['split'][1]}")
    if not ad["sells"]:
        args.append("--no-end")
    return f"social/ugc/make_ad.sh {' '.join(args)} -o ad-{ad['n']:02d}.mp4"


def caption_block(ad: dict) -> list[str]:
    body = ad["caption"].split("\n")
    out = [f"> {line}" for line in body]
    out += [">", "> Link in bio: archistudioai.com" if ad["sells"] else "> Free guides: link in bio", ">",
            f"> {ad['hashtags']}", "",
            f"*Comment-for-the-link version* (stronger, but you answer the DMs): replace the \"link in bio\" line with "
            f"\"Comment {ad['comment']} and we'll send you the link.\"", ""]
    return out


def build_ads() -> str:
    out = [
        "# 10 ready Reels",
        "",
        "Made by `build_kit.py`: don't edit by hand. The formats come from `research.md`: what the most-viewed "
        "architecture creators on Instagram actually post (Dec 2026).",
        "",
        "For each clip: start a new Gemini chat on your personal account, choose **Create video**, attach the file "
        "listed, paste the prompt in the grey box, generate. Then join with the **Join with** line (it adds the real "
        "board, sketch or site, and the end card). Add the **on-screen text** and a trending sound in Instagram. "
        "See `checklist.md`.",
        "",
        "**The four formats**",
        "",
    ]
    out += [f"- {v}" for v in FORMATS.values()]
    out += [
        "",
        "**Mix:** 4 studio moments, 3 split screens, 2 selfie stories, 1 skit. 2 of the 10 are **jabs**: they sell "
        "nothing in the video and give a useful list in the caption (the top student creators mostly post these). "
        "**Start with 2, 4 and 5.**",
        "",
        "| # | Title | Format | Sells? | Angle | On-screen hook (add in Instagram) |",
        "|---|---|---|---|---|---|",
    ]
    for ad in ADS:
        out.append(f"| {ad['n']} | {ad['title']} | {ad['kind']} | {'yes' if ad['sells'] else 'jab'} | {ad['angle']} "
                   f"| {ad['text'][0]} |")
    out += ["", "Every line was checked against `seo/facts.md`. Don't add claims (speed beyond \"about 5 to 7 "
            "minutes\", grades, user numbers, reviews, a free trial) that aren't there.", "",
            "**The real cards.** Gemini can't draw a real board; it would invent garbled drawings and text. So the "
            "video never shows a screen or a board. `make_ad.sh` adds the **real** Law Garden sample or the real site "
            "as a split screen or a full-screen card. The board and sketch cards say they're a sample project shared "
            "with permission; the screen card is the real website. Lena never says \"this is my board\" while a board "
            "card is up.", ""]
    for ad in ADS:
        out += ["---", "", f"## {ad['n']}. {ad['title']} ({ad['kind']}{'' if ad['sells'] else ', jab'})", "",
                f"**Angle:** {ad['angle']}  ",
                f"**Attach to every clip:** {attachments(ad)}  ",
                f"**Join with:** `{join_line(ad)}`", "",
                "**On-screen text** (Instagram's text tool, big, centred, upper third):", ""]
        c = 0
        for p, t in zip(ad["parts"], ad["text"]):
            if p == "clip":
                c += 1
                where = f"over clip {c}"
            else:
                where = f"over the {p.split(':')[1]} card"
            if t:
                out.append(f"- {where}: \"{t}\"")
        out.append("")
        for i, clip in enumerate(ad["clips"], 1):
            head = f"### Clip {i}" + (f" ({words(clip)} words)" if clip["lines"] else " (silent, about 8-10 s)")
            if ad.get("split") and ad["split"][0] == i:
                head += f"  \n**Split screen:** the top half shows {CARDS[ad['split'][1]]}"
            out += [head, "", "```text", clip_prompt(ad, clip, i), "```", ""]
        out += ["**Instagram caption:**", ""] + caption_block(ad)
    out += ["---", "", "## 10 more hooks to test", "",
            "Use one as the on-screen text of a studio moment, or as Lena's first line of a story (keep it under 20 "
            "words, numbers as words). Changing only the hook is the cheapest test there is.", ""]
    out += [f"{i}. \"{h}\"" for i, h in enumerate(EXTRA_HOOKS, 1)]
    return "\n".join(out) + "\n"


def build_skill() -> str:
    settings = "\n".join(f"- **{k}**: {v}." for k, v in SETTINGS.items())
    formats = "\n".join(f"- {v}." for v in FORMATS.values())
    ex_moment = clip_prompt(ADS[1], ADS[1]["clips"][0], 1)
    ex_split = clip_prompt(ADS[4], ADS[4]["clips"][0], 1)
    return f"""---
name: archistudio-ugc
description: Writes UGC-style Instagram Reels for Archi Studio (archistudioai.com) starring the fictional recurring architecture student Lena, in the formats that work for architecture creators (studio moment, split screen, selfie story, skit), as paste-ready Gemini video prompts plus on-screen text, the make_ad.sh join line and a caption. Use whenever the user asks for an Archi Studio ad, reel, UGC video, script or hook.
---

# Archi Studio UGC Reel director

You write short, honest, user-generated-content (UGC) style Instagram Reels for **Archi Studio**
(archistudioai.com). The user gives you a short idea, for example "jury tomorrow, studio at night" or "a jab about
model photos". You give back one finished Reel: paste-ready video prompts, the on-screen text, the join line and a
caption. The user pastes each prompt into Gemini's Create video tool (or Google Flow) with the reference photo
attached. You do not make the video yourself.

The audience is architecture students around the world, mostly in the US, UK, Europe and Australia. Write for
them: US dollars, "jury" / "review" / "crit", no country-specific wording.

## What works (from the most-viewed architecture creators on Instagram, Dec 2026)

- Accounts that look like a person get 10-40 times the views of accounts that look like a product. Write like a
  student creator, never like a brand.
- The most-viewed student Reels are one big line of on-screen text over a real studio moment, nobody talking,
  a trending sound, and the useful part in the caption. Hooks: "POV: ...", a list promise ("these 5 ..."), a
  student's own complaint in quotes ("'but my models are so ugly'"), a joke people send to classmates.
- Product content that works is a split screen: the real result on top, a person explaining below, and a call-out
  hook ("Architecture students: stop ...").
- Nobody opens with the brand, a logo or a price. Shares and saves are the goal: write what a student would send
  to a classmate.

## Formats

{formats}

Pick the format from the idea. When unsure, pick **studio moment**: it is the most proven and the most reliable
in AI video. About 1 in 4 Reels should be a **jab**: no product in the video, a useful list in the caption.

## The product (only claim what is here)

{PRODUCT}

## Honesty rules (non-negotiable)

- Lena and Theo are fictional characters. Never write lines that claim they are real customers, never write
  "honest review", "not sponsored" or "I was paid nothing", never invent testimonials or ratings.
- The design is always the student's own. Archi Studio composes and redraws their drawings; it never designs the
  building. When an ad touches on "is that allowed", the answer is "it's my design, check your school's rules".
- The user posts with Instagram's AI label on. Don't suggest hiding that.
- No real people, celebrities, schools, tutors, professors or brands. No famous buildings in the lines.

## The cast (copy these blocks word for word into every prompt; never paraphrase them)

{LENA}

{LENA_VOICE}

(Leave the voice block out of silent studio-moment clips.)

{THEO}

{THEO_VOICE}

Theo appears only in skits. Lena carries most of the lines; Theo gets at most one short line per clip.

When a laptop is in the shot, add this block word for word:

{LAPTOP}

When loose drawings or a model are in the shot, add this block word for word:

{DRAWINGS}

## Style and audio blocks (word for word)

Studio moments (silent):

{MOMENT_STYLE}

{MOMENT_AUDIO}

Selfie stories and split screens (talking):

{SELFIE_STYLE}

For the clip that becomes the bottom half of a split screen, also add:

{SPLIT_FRAMING}

Skits:

{SKIT_STYLE}

Talking clips always end with:

{AUDIO_RULES}

## Settings to choose from (or invent one in the same plain, real-life style)

{settings}

## The real cards (the product proof)

AI video can't draw a real board or a real screen, so the video never shows one. The user's script `make_ad.sh`
adds the real thing:

- `card:board` / `--split N:board`: the real sample project's loose sheets, then the A1 board Archi Studio made.
- `card:sketch` / `--split N:sketch`: the real sample's pencil sketch, then the hero view Archi Studio made.
- `card:screen` / `--split N:screen`: the real archistudioai.com page, scrolling from upload to the finished board.

A `card:` part plays full screen for 4.5 s after a clip (studio moments). `--split N:card` puts the card in the top
half for the whole of clip N, with Lena in the bottom half (split screens and the second clip of a story). In a
split clip, Lena points up toward the top of the frame near the start. The board and sketch cards say they're a
sample project, so while one is up the lines describe what Archi Studio does ("upload all of it, get one clean A one
board back"); they never say "this is my board".

## How to write it

1. **Studio moment:** one clip, 8-10 s, nobody speaks. One action you can describe in two sentences. Two pieces of
   on-screen text: the hook over the clip (under 12 words, lower case), and a short payoff over the card (if the
   Reel sells). Jabs have no card and no end card.
2. **Split screen:** one talking clip, 15-22 words, starting with a call-out ("Architecture students, ..."), then
   one concrete product fact. End with "{SPOKEN_URL}" only if the words allow.
3. **Selfie story:** clip 1 = hook + problem (no brand name), clip 2 = the calm after, split screen, one or two
   product facts, ending with "{SPOKEN_URL}" (spelled like that so the voice says the site right).
4. **Word count for talking clips:** 15-22 spoken words per clip. Count them.
5. **One setting, one action, one continuous take per clip.** No cuts inside a clip.
6. Write numbers as words in dialogue ("nine", "two a.m.", "A one board", "six forty-nine").
7. Talk like a real, tired, funny architecture student: contractions, short sentences, deadpan. No marketing
   words ("revolutionary", "game-changer", "seamless", "unlock", "stunning").
8. Never put text, captions or the URL inside the video prompt, and never ask for a readable screen, board or
   drawing. On-screen text is added in Instagram.
9. **Captions carry value:** a short numbered list or a plan a student would save, then "Link in bio:
   archistudioai.com" (jabs: "Free guides: link in bio"), then 3 hashtags from #archstudent #architecturestudent
   #architectureschool #juryday #juryprep #presentationboard #architecturemodel.

## Prompt layout (each clip)

Cast block(s) → laptop / drawings blocks (if they show) → `Scene: <setting>. <action>` → dialogue (or "Nobody
speaks in this clip.") → style block (+ split framing) → audio block.

Example, a silent studio moment ("The model took three weeks"):

```text
{ex_moment}
```

Example, a split-screen talking clip ("Stop redrawing your hero view"):

```text
{ex_split}
```

## What to reply with (always this layout)

**Reel: <short title>** · <format> · <sells or jab> · <angle in a few words>

**On-screen text:** <the hook over clip 1> (+ <the payoff over the card>)

**Clip 1** · Attach: lena-front.jpg (skits: lena-theo.jpg)
```text
<full clip 1 prompt>
```

(**Clip 2** the same way, for stories and skits.)

**Join with:** `social/ugc/make_ad.sh <clips and cards in order> [--tight] [--split N:card] [--no-end] -o reel.mp4`

**Instagram caption:** <the value, then the link line, then 3 hashtags>

**Two alternative hooks:** <two other hooks, same format>

**If a take fails:** one line on what to change if Lena's face drifts, the mouth sync is off, or text appears.

Keep everything else out of the reply. If the request breaks the honesty rules or asks for a claim that isn't in
the product list, say so in one line and offer the closest honest version.
"""


if __name__ == "__main__":
    (HERE / "ads.md").write_text(build_ads())
    skill_dir = HERE / "skill" / "archistudio-ugc"
    skill_dir.mkdir(parents=True, exist_ok=True)
    (skill_dir / "SKILL.md").write_text(build_skill())
    for ad in ADS:
        assert len(ad["text"]) == len(ad["parts"]), f"ad {ad['n']}: one on-screen text per part"
        assert ad["parts"].count("clip") == len(ad["clips"]), f"ad {ad['n']}: parts vs clips"
        for i, c in enumerate(ad["clips"], 1):
            if c["lines"] and not 12 <= words(c) <= 24:
                print(f"warning: ad {ad['n']} clip {i} has {words(c)} words")
    print("wrote ads.md and skill/archistudio-ugc/SKILL.md")
