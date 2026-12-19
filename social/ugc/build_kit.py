"""Builds the paste-ready parts of the Archi Studio UGC kit from one source, so the character and style text is
word-for-word the same in every prompt (that sameness is what keeps Lena looking like Lena).

    python3 social/ugc/build_kit.py

Writes:
    social/ugc/ads.md                            10 ready ads: hook, lines, two paste-ready clip prompts, caption
    social/ugc/skill/archistudio-ugc/SKILL.md    the Gemini Skill (upload once in Gemini: Customize > Skills)

Edit the blocks or ADS below, then run it again. Don't hand-edit the two output files.
Product facts come only from seo/facts.md. If the site changes, change facts.md first, then PRODUCT below.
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
SKIT_STYLE = (
    "Style: vertical 9:16 phone video, propped up against a desk lamp or held by a friend, slightly off-level, "
    "real light, a real lived-in architecture studio or apartment, not a set. Natural skin texture, nothing "
    "airbrushed. Casual, overlapping, unscripted feel. One continuous take."
)
AUDIO_RULES = (
    "Audio: only the spoken lines, recorded on a phone mic in a room, faint room tone. No music. "
    "No subtitles, no captions, no on-screen text, no logos, no watermark."
)

# How the call to action is spoken, so the voice says the site right ("archistudioai.com").
SPOKEN_URL = "Archi Studio A I dot com"

SETTINGS = {
    "studio": "a university architecture studio late at night, long shared desks with green cutting mats, white "
              "foam and card models, rolls of yellow trace paper, desk lamps on, the rest of the studio dark behind her",
    "desk": "Lena's small apartment desk by a window at night, a warm desk lamp on, a cutting mat, pencil sketches "
            "and trace paper pinned to the wall behind her, a mug of cold coffee",
    "floor": "Lena sitting cross-legged on her apartment floor at night, surrounded by loose sheets and sketches, "
             "a desk lamp standing on the floor beside her",
    "hallway": "a school corridor in the morning outside a review room, a row of empty chairs, pin-up boards on the "
               "wall softly out of focus behind her",
    "street": "Lena walking across a campus path between concrete and brick buildings in the early morning, overcast "
              "daylight, a black drawing tube over her shoulder",
    "couch": "Lena on a worn couch in soft daylight, a knitted blanket, a closed silver laptop beside her, a mug on "
             "the side table",
    "cafe": "a window seat in a busy neighbourhood coffee shop in the morning, daylight, cups and people softly out "
            "of focus",
    "kitchen": "a small shared student kitchen in the evening, warm overhead light, mugs and a cereal box on the "
               "counter, a white card model on the table",
}

# What make_ad.sh can float over a clip (all made from real site pages and the real Law Garden sample).
OVERLAYS = {
    "board": "`--board {i}` (floats the real sample: loose sheets, then the A1 board Archi Studio made)",
    "sketch": "`--sketch {i}` (floats the real sample: a pencil sketch, then the hero view Archi Studio made)",
    "screen": "`--screen {i}` (floats the real archistudioai.com page scrolling from upload to finished board)",
}

# ---------------------------------------------------------------------------------------------------------------
# The ten ads. Each clip is ~8 seconds: 15-22 spoken words, one setting, one action.
# kind: "selfie" (Lena alone) or "skit" (Lena + Theo). props: which prop blocks the clip needs.
# overlay: which real card make_ad.sh floats over this clip (or None). The overlay shows the real sample project,
# never "Lena's board": lines while an overlay is up talk about what Archi Studio does, not "this is my board".
# ---------------------------------------------------------------------------------------------------------------

ADS = [
    dict(
        n=1, title="Jury at nine", kind="selfie", angle="Jury panic the night before",
        on_screen="jury at 9am. board: not started", hashtags="#architecturestudent #archistudent #juryday",
        clips=[
            dict(setting="studio", props=["drawings"], overlay=None,
                 action="She leans close to the camera, exhausted, then tilts the phone to show the messy desk of "
                        "sketches and models behind her and tilts it back to her face.",
                 lines=[("Lena", "It's ten p.m., my jury is at nine, and my drawings are six separate files that "
                                 "have never met.")]),
            dict(setting="studio", props=["laptop"], overlay="board",
                 action="Calmer now, she sits back next to her open laptop, points up toward the top of the frame, "
                        "then looks back at the lens with a small dry smile.",
                 lines=[("Lena", "About seven minutes after paying: an A one board and a jury deck from your "
                                 f"drawings. {SPOKEN_URL}.")]),
        ],
        caption="Six loose files the night before jury, one A1 board and a matching jury deck about 7 minutes after "
                "you pay. Your drawings, laid out: archistudioai.com",
    ),
    dict(
        n=2, title="Six files that never met", kind="selfie", angle="Messy drawings turning into a clean board",
        on_screen="my whole project rn", hashtags="#architecturestudent #presentationboard #archistudent",
        clips=[
            dict(setting="floor", props=["drawings"], overlay=None,
                 action="She holds the phone above her, showing the sheets spread around her on the floor, then "
                        "brings it back to her face.",
                 lines=[("Lena", "This is my entire project. Sketches, three plans, and a model photo I took on "
                                 "my bedsheet.")]),
            dict(setting="desk", props=["laptop"], overlay="board",
                 action="Sitting at her desk, she points up toward the top of the frame, then nods slowly at the "
                        "lens.",
                 lines=[("Lena", "Upload all of it, answer a few questions, get one clean A one board back. "
                                 f"{SPOKEN_URL}.")]),
        ],
        caption="Plans, sections, sketches and model photos in. One A1 board and a jury deck out, still editable. "
                "archistudioai.com",
    ),
    dict(
        n=3, title="Who designed your board?", kind="selfie", angle="\"My tutor asked who designed my board\"",
        on_screen="my tutor asked who designed my board", hashtags="#architecturestudent #architectureschool #jury",
        clips=[
            dict(setting="hallway", props=[], overlay=None,
                 action="She films herself just outside the review room, eyebrows raised, glancing back at the door "
                        "once.",
                 lines=[("Lena", "My tutor just asked who designed my board. Like it was some kind of trick question.")]),
            dict(setting="hallway", props=[], overlay="screen",
                 action="She shrugs, points up toward the top of the frame, then looks straight into the lens.",
                 lines=[("Lena", "I did. I designed the building. Archi Studio just laid out my drawings. "
                                 f"{SPOKEN_URL}.")]),
        ],
        caption="Your design, your drawings: Archi Studio only composes the board and the jury deck from them. "
                "Check your school's rules on AI use. archistudioai.com",
    ),
    dict(
        n=4, title="The 48-hour jury plan", kind="selfie", angle="The 48-hour jury plan (a tip people save)",
        on_screen="48 hours to jury: the plan", hashtags="#architecturestudent #juryprep #archistudent",
        clips=[
            dict(setting="street", props=[], overlay=None,
                 action="She walks fast toward the studio building, filming herself, a little out of breath.",
                 lines=[("Lena", "Forty-eight hours to jury. Day one: finish the drawings. Stop redrawing the plan "
                                 "a fifth time.")]),
            dict(setting="studio", props=["laptop"], overlay="screen",
                 action="Sitting at her studio desk, she points up toward the top of the frame, then counts on her "
                        "fingers.",
                 lines=[("Lena", "Day two: don't spend it on layout. Upload everything, then rehearse. "
                                 f"{SPOKEN_URL}.")]),
        ],
        caption="48 hours to jury? Day one: finish the drawings. Day two: let the layout go and rehearse. "
                "Archi Studio composes the A1 board and jury deck: archistudioai.com",
    ),
    dict(
        n=5, title="Hero view from a pencil sketch", kind="selfie", angle="Sketch to hero view (Transform)",
        on_screen="my hero view is a pencil sketch", hashtags="#architecturestudent #architecturesketch #archistudent",
        clips=[
            dict(setting="desk", props=["drawings"], overlay=None,
                 action="She holds a pencil sketch up beside her face at an angle, unimpressed, then lowers it.",
                 lines=[("Lena", "My hero view is a pencil sketch I did on the bus. The jury is tomorrow morning.")]),
            dict(setting="desk", props=["laptop"], overlay="sketch",
                 action="She points up toward the top of the frame, then raises her eyebrows at the lens.",
                 lines=[("Lena", "Transform redraws your sketch as a proper hero view, in the same family as your "
                                 f"plans. {SPOKEN_URL}.")]),
        ],
        caption="Transform ($9.34) makes up to 15 new images from your drawings: a hero view, plans and sections "
                "redrawn, diagrams in the same family. archistudioai.com",
    ),
    dict(
        n=6, title="Is that allowed?", kind="skit", angle="Studio skit the night before jury",
        on_screen="11pm in studio, jury at 9", hashtags="#architecturestudent #studiolife #juryday",
        clips=[
            dict(setting="studio", props=["drawings"], overlay=None,
                 action="Theo rushes up to Lena's desk holding a half-cut card model. Lena sits calmly in front of "
                        "her drawings.",
                 lines=[("Theo", "Jury's at nine. Where's your board?"),
                        ("Lena", "Right now it's six loose files. Give me ten minutes.")]),
            dict(setting="studio", props=["laptop"], overlay="screen",
                 action="Lena turns to Theo beside her laptop. Theo leans in, frowning. Lena speaks most of the "
                        "clip; Theo's line is short.",
                 lines=[("Lena", "A one board and a jury deck. I just check every label."),
                        ("Theo", "Wait, is that allowed?"),
                        ("Lena", "My design. Check your school's rules.")]),
        ],
        caption="It composes your drawings into an A1 board and a jury deck. The design stays yours, and you check "
                "every label before you present. archistudioai.com",
    ),
    dict(
        n=7, title="Layout ate my week", kind="selfie", angle="Hours lost to layout, not design",
        on_screen="design: 2 days. layout: 5 days.", hashtags="#architecturestudent #indesign #archistudent",
        clips=[
            dict(setting="desk", props=["laptop"], overlay=None,
                 action="She rubs her eyes under her glasses, then stares into the lens.",
                 lines=[("Lena", "I spent more time aligning text boxes this week than designing the actual building. Again.")]),
            dict(setting="couch", props=["laptop"], overlay="screen",
                 action="Relaxed on the couch, she points up toward the top of the frame, then pulls the blanket "
                        "over her knees.",
                 lines=[("Lena", "Now I upload the drawings, answer a few questions, and the board gets laid out. "
                                 f"{SPOKEN_URL}.")]),
        ],
        caption="Spend the hours on the design, not on aligning boxes. Archi Studio lays out the A1 board and jury "
                "deck, and you can keep editing in PowerPoint or InDesign. archistudioai.com",
    ),
    dict(
        n=8, title="Model photo on a bedsheet", kind="selfie", angle="Bad model photos, clean board",
        on_screen="my model photos were shot on my bed", hashtags="#architecturemodel #architecturestudent "
                                                                    "#archistudent",
        clips=[
            dict(setting="desk", props=["drawings"], overlay=None,
                 action="She holds a small white card model up to the camera, turning it slowly, deadpan.",
                 lines=[("Lena", "My model photos were taken on my bedsheet. With my phone flash. At two a.m.")]),
            dict(setting="desk", props=["laptop"], overlay="board",
                 action="She sets the model down, points up toward the top of the frame, and nods once.",
                 lines=[("Lena", "Archi Studio cleans up model photos like that and lines them up on one board. "
                                 f"{SPOKEN_URL}.")]),
        ],
        caption="Model photos, plans, sections and sketches cleaned up and lined up on one A1 board, with captions, "
                "labels, scale bars and north. archistudioai.com",
    ),
    dict(
        n=9, title="They want slides too", kind="selfie", angle="The jury deck nobody planned for",
        on_screen="nobody said the jury wants slides", hashtags="#architecturestudent #jurydeck #archistudent",
        clips=[
            dict(setting="hallway", props=[], overlay=None,
                 action="She films herself outside the review room, eyes wide, glancing at the door.",
                 lines=[("Lena", "Nobody told me the jury also wants slides. I had a board. I did not have a deck.")]),
            dict(setting="cafe", props=["laptop"], overlay="board",
                 action="Calm at a cafe table, she points up toward the top of the frame, then sips her coffee.",
                 lines=[("Lena", "It makes both from one set of drawings: an A one board and a jury deck. "
                                 f"{SPOKEN_URL}.")]),
        ],
        caption="One A1 board and a matching 10-15 slide jury deck, from the same drawings. PDF, PowerPoint and "
                "InDesign files. archistudioai.com",
    ),
    dict(
        n=10, title="Why aren't you stressed?", kind="skit", angle="Price and the free redo",
        ref="lena-theo-kitchen.jpg",
        on_screen="pov: your studio-mate is calm before jury", hashtags="#architecturestudent #studiolife #juryday",
        clips=[
            dict(setting="kitchen", props=[], overlay=None,
                 action="Theo paces in the kitchen holding a mug. Lena sits at the table with her feet up, calm.",
                 lines=[("Theo", "Why are you not stressed?"),
                        ("Lena", "Board's done. Deck's done. I'm just rehearsing what I'll say.")]),
            dict(setting="kitchen", props=["laptop"], overlay="screen",
                 action="Theo sits down across from her. Lena turns her laptop so only he can see the screen. "
                        "Theo's line is short.",
                 lines=[("Theo", "How much was it?"),
                        ("Lena", "Six forty-nine, paid once. Free redo if it's not jury-ready. "
                                 f"{SPOKEN_URL}.")]),
        ],
        caption="From $6.49, paid once, no subscription. Not jury-ready? One free redo or your money back within 7 "
                "days. archistudioai.com",
    ),
]

EXTRA_HOOKS = [
    "POV: it's midnight, jury is at nine, and your A1 sheet is still a blank artboard.",
    "Every architecture student has this folder: final, final two, final actual.",
    "Things architecture school doesn't teach you: layout eats more hours than design.",
    "If your drawings live in six different folders, this one's for you.",
    "Hot take: you shouldn't need to be good at InDesign to have a clean board.",
    "Rate my jury prep: zero hours of sleep, six loose files, one A one sheet.",
    "Stop redrawing your plan for the fifth time. Do this instead.",
    "This is what loose sheets look like as one A one board.",
    "First-year me spent the whole night before jury aligning text boxes.",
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
- Never claim: a free tier, free trial or free preview (you pay before the board is made), a subscription,
  discounts, other sheet sizes (A0, A2, 24 x 36), Revit/Rhino/SketchUp/AutoCAD plugins, printing or plotting,
  that it designs the building or checks the design, user numbers, ratings, reviews, awards, school
  partnerships, grades or "used by students at" any school. No other prices exist."""

# ---------------------------------------------------------------------------------------------------------------


def clip_prompt(ad: dict, clip: dict) -> str:
    who = [LENA, LENA_VOICE]
    if ad["kind"] == "skit":
        who += [THEO, THEO_VOICE]
    parts = [" ".join(who)]
    if "laptop" in clip["props"]:
        parts.append(LAPTOP)
    if "drawings" in clip["props"]:
        parts.append(DRAWINGS)
    parts.append(f"Scene: {SETTINGS[clip['setting']]}. {clip['action']}")
    said = []
    for speaker, line in clip["lines"]:
        to = " to the camera" if ad["kind"] == "selfie" else ""
        said.append(f'{speaker} says{to}: "{line}"')
    parts.append("Dialogue, in this order, lips in sync: " + " Then ".join(said))
    parts.append(SKIT_STYLE if ad["kind"] == "skit" else SELFIE_STYLE)
    parts.append(AUDIO_RULES)
    return "\n\n".join(parts)


def attachments(ad: dict) -> str:
    if ad["kind"] == "skit":
        return f"`social/ugc/refs/{ad.get('ref', 'lena-theo.jpg')}` (or `lena-front.jpg` + `theo-front.jpg`)"
    return "`social/ugc/refs/lena-front.jpg`"


def words(clip: dict) -> int:
    return sum(len(re.findall(r"[\w']+", line)) for _, line in clip["lines"])


def join_flags(ad: dict) -> str:
    flags = [f"--{c['overlay']} {i}" for i, c in enumerate(ad["clips"], 1) if c["overlay"]]
    return " ".join(["--tight", *flags])


def build_ads() -> str:
    out = [
        "# 10 ready ads",
        "",
        "Made by `build_kit.py`: don't edit by hand. Each ad is two clips of about 8 seconds. For each clip: start a",
        "new Gemini chat, choose **Create video**, attach the file listed, paste the prompt in the grey box, generate.",
        "Then join the two clips with `social/ugc/make_ad.sh` (it floats the real board or site over clip 2 and adds",
        "the end card). See `checklist.md`.",
        "",
        "Mix: 8 selfie ads (Lena alone) and 2 skits (Lena and her studio-mate Theo). **Start with 1, 3 and 4.**",
        "",
        "| # | Title | Type | Angle | On-screen text (add in Instagram) |",
        "|---|---|---|---|---|",
    ]
    for ad in ADS:
        out.append(f"| {ad['n']} | {ad['title']} | {ad['kind']} | {ad['angle']} | {ad['on_screen']} |")
    out += ["", "Every line was checked against `seo/facts.md`. Don't add claims (speed beyond \"about 5 to 7 minutes\", "
            "grades, user numbers, reviews, a free trial) that aren't there.", "",
            "**Why the floating card matters.** Gemini can't draw a real board; it would invent garbled drawings and "
            "text. So clip 2 never shows a screen or a board. `make_ad.sh` floats the **real** Law Garden sample (or the "
            "real site) over the top of the clip while Lena keeps talking. The board and sketch cards say they're a "
            "sample project; the screen card is the real website. Lena never says \"this is my board\" while a board "
            "card is up.", ""]
    for ad in ADS:
        out += ["---", "", f"## {ad['n']}. {ad['title']} ({ad['kind']})", "",
                f"**Angle:** {ad['angle']}  ", f"**On-screen text, first 2 seconds:** \"{ad['on_screen']}\"  ",
                f"**Attach to every clip:** {attachments(ad)}  ",
                f"**Join with:** `social/ugc/make_ad.sh clip1.mp4 clip2.mp4 {join_flags(ad)} -o ad-{ad['n']:02d}.mp4`",
                ""]
        for i, clip in enumerate(ad["clips"], 1):
            over = (f"  \n**Floating card:** {OVERLAYS[clip['overlay']].format(i=i)}" if clip["overlay"] else "")
            out += [f"### Clip {i} ({words(clip)} words){over}", "",
                    "```text", clip_prompt(ad, clip), "```", ""]
        out += ["**Instagram caption:**", "", f"> {ad['caption']}", ">", f"> {ad['hashtags']}", ""]
    out += ["---", "", "## 10 more hooks to test", "",
            "Swap one of these in as Lena's line in clip 1 (keep it under 20 words, numbers as words) and reuse the same "
            "clip 2. Changing only the hook is the cheapest test there is.", ""]
    out += [f"{i}. \"{h}\"" for i, h in enumerate(EXTRA_HOOKS, 1)]
    return "\n".join(out) + "\n"


def build_skill() -> str:
    settings = "\n".join(f"- **{k}**: {v}." for k, v in SETTINGS.items())
    example = clip_prompt(ADS[0], ADS[0]["clips"][1])
    return f"""---
name: archistudio-ugc
description: Writes UGC-style Instagram Reel ads for Archi Studio (archistudioai.com) starring the fictional recurring architecture student Lena, as two paste-ready 8-second video prompts plus on-screen text, the make_ad.sh join line and a caption. Use whenever the user asks for an Archi Studio ad, reel, UGC video, script or hook.
---

# Archi Studio UGC ad director

You write short, honest, user-generated-content (UGC) style Instagram Reel ads for **Archi Studio**
(archistudioai.com). The user gives you a short idea, for example "jury tomorrow, selfie, studio at night" or
"skit: Theo panics about his deck". You give back one finished ad as two paste-ready video prompts. The user
pastes each one into Gemini's Create video tool (or Google Flow) with the reference photo attached. You do not
make the video yourself.

The audience is architecture students around the world, mostly in the US, UK, Europe and Australia. Write for
them: US dollars, "jury" / "review" / "crit", no country-specific wording.

## The product (only claim what is here)

{PRODUCT}

## Honesty rules (non-negotiable)

- Lena and Theo are fictional characters in a skit. Never write lines that claim they are real customers,
  never write "honest review", "not sponsored" or "I was paid nothing", never invent testimonials or ratings.
- The design is always the student's own. Archi Studio composes and redraws their drawings; it never designs the
  building. When an ad touches on "is that allowed", the answer is "it's my design, check your school's rules".
- The user posts with Instagram's AI label on. Don't suggest hiding that.
- No real people, celebrities, schools, tutors, professors or brands. No famous buildings in the lines.

## The cast (copy these blocks word for word into every prompt; never paraphrase them)

{LENA}

{LENA_VOICE}

Lena is the one recurring face of the account. Selfie ads are Lena alone (about 4 in 5 ads).

{THEO}

{THEO_VOICE}

Theo appears only in skits. In skits Lena carries most of the lines; Theo gets at most one short line per clip,
which keeps the lip-sync reliable.

When a laptop is in the shot, add this block word for word:

{LAPTOP}

When loose drawings or a model are in the shot, add this block word for word:

{DRAWINGS}

## Style blocks (word for word)

Selfie ads:

{SELFIE_STYLE}

Skits:

{SKIT_STYLE}

Always, at the end:

{AUDIO_RULES}

## Settings to choose from (or invent one in the same plain, real-life style)

{settings}

## The floating card (the real product proof)

AI video can't draw a real board or a real screen, so the video never shows one. Instead the user's script
`make_ad.sh` floats a real card over the top of one clip for about 4 seconds while the character keeps talking:

- `--board N`: the real sample project's loose sheets, then the A1 board Archi Studio made from them.
- `--sketch N`: the real sample's pencil sketch, then the hero view Archi Studio made from it.
- `--screen N`: the real archistudioai.com page, scrolling from "Drop your sheets here" to the finished board.

Pick one for clip 2. In that clip's action, have the character point up toward the top of the frame near the
start, and keep any laptop screen facing away. The card says it's a sample project, so while it's up the lines
describe what Archi Studio does ("upload all of it, get one clean A one board back"); they never say
"this is my board".

## How to write the ad

1. **Format:** 2 clips of about 8 seconds each, joined later with an end card. Total 15-20 seconds.
2. **Clip 1 = hook + problem.** The first spoken words must stop the scroll within 2 seconds: a specific,
   relatable pain ("jury at nine", "six loose files", "aligning boxes all week", "model photo on my bedsheet").
   No greeting, no "hey guys", no brand name in clip 1.
3. **Clip 2 = the turn + call to action.** Lena is calm now, the floating card shows the real result. Name one or
   two concrete things from the product list (A1 board and jury deck, about seven minutes, edit after, PowerPoint
   and InDesign files, from six forty-nine paid once, free redo). End with "{SPOKEN_URL}" (spelled like that so
   the voice says the site right).
4. **Word count:** 15-22 spoken words per clip. Count them. Over 22 words gets rushed or cut off.
5. **One setting, one action, one continuous take per clip.** No cuts inside a clip.
6. Write numbers as words in dialogue ("nine", "two a.m.", "A one board", "six forty-nine").
7. Talk like a real, tired, funny architecture student: contractions, short sentences, deadpan. No marketing
   words ("revolutionary", "game-changer", "seamless", "unlock", "stunning").
8. Never put text, captions or the URL inside the video prompt. On-screen text is added in Instagram.
9. Never ask the video for a readable screen, a readable board or readable drawings.

## Prompt layout (each clip)

Cast block(s) → laptop / drawings blocks (if they show) → `Scene: <setting>. <action>` →
`Dialogue, in this order, lips in sync: Lena says to the camera: "..."` → style block → audio block.

Example (clip 2 of "Jury at nine"):

```text
{example}
```

## What to reply with (always this layout)

**Ad: <short title>** · selfie or skit · <angle in a few words>

**On-screen text (first 2 seconds):** <3-8 words, lower case, sounds like a real student typed it>

**Clip 1** · Attach: lena-front.jpg (skits: lena-theo.jpg)
```text
<full clip 1 prompt>
```

**Clip 2** · Attach: lena-front.jpg (skits: lena-theo.jpg) · Floating card: board, sketch or screen
```text
<full clip 2 prompt>
```

**Join with:** `social/ugc/make_ad.sh clip1.mp4 clip2.mp4 --tight --<card> 2 -o ad.mp4`

**Instagram caption:** <1-2 sentences, ends with archistudioai.com, then 3 hashtags on their own line>

**Two alternative hooks:** <two other first lines for clip 1, same length>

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
        for i, c in enumerate(ad["clips"], 1):
            if not 12 <= words(c) <= 24:
                print(f"warning: ad {ad['n']} clip {i} has {words(c)} words")
    print("wrote ads.md and skill/archistudio-ugc/SKILL.md")
