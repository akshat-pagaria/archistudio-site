# 10 ready Reels

Made by `build_kit.py`: don't edit by hand. The formats come from `research.md`: what the most-viewed architecture creators on Instagram actually post (Dec 2026).

For each clip: start a new Gemini chat on your personal account, choose **Create video**, attach the file listed, paste the prompt in the grey box, generate. Then join with the **Join with** line (it adds the real board, sketch or site, and the end card). Add the **on-screen text** and a trending sound in Instagram. See `checklist.md`.

**The four formats**

- **Studio moment**: one silent clip of Lena doing something real, one big line of on-screen text, a trending sound. The most-viewed format among architecture students, and the safest for AI (no lip-sync)
- **Split screen**: the real board or site fills the top half, Lena explains in the bottom half. Show It Better's top format
- **Selfie story**: Lena talks to the camera in two clips; the second is a split screen with the real board or site on top
- **Skit**: Lena and her studio-mate Theo, one short line each

**Mix:** 4 studio moments, 3 split screens, 2 selfie stories, 1 skit. 2 of the 10 are **jabs**: they sell nothing in the video and give a useful list in the caption (the top student creators mostly post these). **Start with 2, 4 and 5.**

| # | Title | Format | Sells? | Angle | On-screen hook (add in Instagram) |
|---|---|---|---|---|---|
| 1 | Jury at nine | story | yes | Jury panic the night before | jury at 9am. board: not started |
| 2 | The model took three weeks | moment | yes | Hours go to the model, not the board | the model: three weeks |
| 3 | Line weights at 3am | moment | jab | Jab: a joke students send to classmates | pov: it's 3am and you're arguing with yourself about line weights |
| 4 | Five guides before jury | moment | jab | Jab: a list people save | pov: you skipped three all-nighters with these 5 guides |
| 5 | Stop redrawing your hero view | split | yes | Call-out hook, the result on screen (Transform) | architecture students: stop redrawing your hero view at 3am |
| 6 | But my board looks so empty | moment | yes | A student's own complaint, in quotes | "but my board looks so empty" |
| 7 | 48 hours to jury | split | yes | The 48-hour jury plan | 48 hours to jury: the plan |
| 8 | Who designed your board? | story | yes | "My tutor asked who designed my board" | my tutor asked who designed my board |
| 9 | Is that allowed? | skit | yes | Studio skit the night before jury | 11pm in studio, jury at 9 |
| 10 | Paid once | split | yes | Price and the free redo | what my jury board cost (not counting sleep) |

Every line was checked against `seo/facts.md`. Don't add claims (speed beyond "about 5 to 7 minutes", grades, user numbers, reviews, a free trial) that aren't there.

**The real cards.** Gemini can't draw a real board; it would invent garbled drawings and text. So the video never shows a screen or a board. `make_ad.sh` adds the **real** Law Garden sample or the real site as a split screen or a full-screen card. The board and sketch cards say they're a sample project shared with permission; the screen card is the real website. Lena never says "this is my board" while a board card is up.

---

## 1. Jury at nine (story)

**Angle:** Jury panic the night before  
**Attach to every clip:** `social/ugc/refs/lena-front.jpg`  
**Join with:** `social/ugc/make_ad.sh clip1.mp4 clip2.mp4 --tight --split 2:board -o ad-01.mp4`

**On-screen text** (Instagram's text tool, big, centred, upper third):

- over clip 1: "jury at 9am. board: not started"
- over clip 2: "(split screen, no text needed: the board is the text)"

### Clip 1 (20 words)

```text
Lena: a 23-year-old woman, a third-year architecture student. Light-medium skin with a warm undertone, dark brown eyes, straight black hair cut in a chin-length bob with a blunt fringe, round thin black metal glasses, a small silver hoop in each ear, no makeup. She wears an oversized black crewneck sweater with no logo, sleeves pushed up to the elbows. Same face, hair, glasses and outfit as in the reference photo. Lena's voice: low-mid pitch, calm and dry, a little tired, General American accent, deadpan humour, speaks clearly and not too fast.

The drawings: loose pencil sketches on white paper and yellow trace, grey printed plans and a small white card model. Keep them at an angle or softly out of focus; never zoom in on them and never show readable writing.

Scene: a university architecture studio late at night, long shared desks with green cutting mats, white foam and card models, rolls of yellow trace paper, desk lamps on, the rest of the studio dark behind her. She leans close to the camera, exhausted, then tilts the phone to show the messy desk of sketches and models behind her and tilts it back to her face.

Dialogue, in this order, lips in sync: Lena says to the camera: "It's ten p.m., my jury is at nine, and my drawings are six separate files that have never met."

Style: vertical 9:16 smartphone selfie video, filmed on a phone's front camera held at arm's length, small natural hand shake, phone auto-exposure, real light from lamps or windows. A real, lived-in place with a little clutter, not a set. Natural skin texture with pores and small imperfections, nothing airbrushed. Casual, unscripted delivery: tiny pauses, she glances away from the lens for a moment, one small dry smile. One continuous take.

Audio: only the spoken lines, recorded on a phone mic in a room, faint room tone. No music. No subtitles, no captions, no on-screen text, no logos, no watermark.
```

### Clip 2 (22 words)  
**Split screen:** the top half shows the real sample's loose sheets, then the A1 board Archi Studio made from them

```text
Lena: a 23-year-old woman, a third-year architecture student. Light-medium skin with a warm undertone, dark brown eyes, straight black hair cut in a chin-length bob with a blunt fringe, round thin black metal glasses, a small silver hoop in each ear, no makeup. She wears an oversized black crewneck sweater with no logo, sleeves pushed up to the elbows. Same face, hair, glasses and outfit as in the reference photo. Lena's voice: low-mid pitch, calm and dry, a little tired, General American accent, deadpan humour, speaks clearly and not too fast.

The laptop: a plain silver laptop with no logo. Its screen always faces away from the camera or is seen only from a steep side angle; never show what is on the screen.

Scene: a university architecture studio late at night, long shared desks with green cutting mats, white foam and card models, rolls of yellow trace paper, desk lamps on, the rest of the studio dark behind her. Calmer now, she sits back next to her open laptop, points up toward the top of the frame, then looks back at the lens with a small dry smile.

Dialogue, in this order, lips in sync: Lena says to the camera: "About seven minutes after paying: an A one board and a jury deck from your drawings. Archi Studio A I dot com."

Style: vertical 9:16 smartphone selfie video, filmed on a phone's front camera held at arm's length, small natural hand shake, phone auto-exposure, real light from lamps or windows. A real, lived-in place with a little clutter, not a set. Natural skin texture with pores and small imperfections, nothing airbrushed. Casual, unscripted delivery: tiny pauses, she glances away from the lens for a moment, one small dry smile. One continuous take.

Framing: keep her head and shoulders in the upper half of the frame with a little space above her head; the lower half can be her sweater and the desk.

Audio: only the spoken lines, recorded on a phone mic in a room, faint room tone. No music. No subtitles, no captions, no on-screen text, no logos, no watermark.
```

**Instagram caption:**

> Six loose files the night before jury? Upload your plans, sections, sketches and model photos, answer a few questions, and about 5 to 7 minutes after you pay you get an A1 board and a matching jury deck. Still editable. Then check every label and go to sleep.
>
> Link in bio: archistudioai.com
>
> #archstudent #architecturestudent #juryday

*Comment-for-the-link version* (stronger, but you answer the DMs): replace the "link in bio" line with "Comment BOARD and we'll send you the link."

---

## 2. The model took three weeks (moment)

**Angle:** Hours go to the model, not the board  
**Attach to every clip:** `social/ugc/refs/lena-front.jpg`  
**Join with:** `social/ugc/make_ad.sh clip1.mp4 card:board -o ad-02.mp4`

**On-screen text** (Instagram's text tool, big, centred, upper third):

- over clip 1: "the model: three weeks"
- over the board card: "the board: about seven minutes"

### Clip 1 (silent, about 8-10 s)

```text
Lena: a 23-year-old woman, a third-year architecture student. Light-medium skin with a warm undertone, dark brown eyes, straight black hair cut in a chin-length bob with a blunt fringe, round thin black metal glasses, a small silver hoop in each ear, no makeup. She wears an oversized black crewneck sweater with no logo, sleeves pushed up to the elbows. Same face, hair, glasses and outfit as in the reference photo.

The drawings: loose pencil sketches on white paper and yellow trace, grey printed plans and a small white card model. Keep them at an angle or softly out of focus; never zoom in on them and never show readable writing.

Scene: a university architecture studio late at night, long shared desks with green cutting mats, white foam and card models, rolls of yellow trace paper, desk lamps on, the rest of the studio dark behind her. Late at night she leans over a small white card model and glues one tiny piece into place with tweezers, very carefully, then sits back slowly and just stares at it.

Nobody speaks in this clip.

Style: vertical 9:16 phone video propped on a desk or held by a friend a little way off, a candid moment, not a selfie: she doesn't look at the camera for most of the clip. Small natural movements, phone auto-exposure, real light from desk lamps or windows, a real lived-in place with a little clutter, not a set. Natural skin texture, nothing airbrushed. One continuous take.

Audio: only natural room sound (paper, a pencil, a desk lamp's hum), recorded on a phone. Nobody speaks. No music. No subtitles, no captions, no on-screen text, no logos, no watermark.
```

**Instagram caption:**

> Spend the weeks on the model and the design. Archi Studio lays out the A1 board and the jury deck from your own drawings and model photos, about 5 to 7 minutes after you pay. The card in this Reel is our real sample project, shared with the student's permission.
>
> Link in bio: archistudioai.com
>
> #archstudent #architecturemodel #architectureschool

*Comment-for-the-link version* (stronger, but you answer the DMs): replace the "link in bio" line with "Comment BOARD and we'll send you the link."

---

## 3. Line weights at 3am (moment, jab)

**Angle:** Jab: a joke students send to classmates  
**Attach to every clip:** `social/ugc/refs/lena-front.jpg`  
**Join with:** `social/ugc/make_ad.sh clip1.mp4 --no-end -o ad-03.mp4`

**On-screen text** (Instagram's text tool, big, centred, upper third):

- over clip 1: "pov: it's 3am and you're arguing with yourself about line weights"

### Clip 1 (silent, about 8-10 s)

```text
Lena: a 23-year-old woman, a third-year architecture student. Light-medium skin with a warm undertone, dark brown eyes, straight black hair cut in a chin-length bob with a blunt fringe, round thin black metal glasses, a small silver hoop in each ear, no makeup. She wears an oversized black crewneck sweater with no logo, sleeves pushed up to the elbows. Same face, hair, glasses and outfit as in the reference photo.

The drawings: loose pencil sketches on white paper and yellow trace, grey printed plans and a small white card model. Keep them at an angle or softly out of focus; never zoom in on them and never show readable writing.

Scene: Lena's small apartment desk by a window at night, a warm desk lamp on, a cutting mat, pencil sketches and trace paper pinned to the wall behind her, a mug of cold coffee. She leans very close to a drawing with a fine pen, hesitates, pulls back, leans in again, then slowly lowers her forehead onto the desk and stays there.

Nobody speaks in this clip.

Style: vertical 9:16 phone video propped on a desk or held by a friend a little way off, a candid moment, not a selfie: she doesn't look at the camera for most of the clip. Small natural movements, phone auto-exposure, real light from desk lamps or windows, a real lived-in place with a little clutter, not a set. Natural skin texture, nothing airbrushed. One continuous take.

Audio: only natural room sound (paper, a pencil, a desk lamp's hum), recorded on a phone. Nobody speaks. No music. No subtitles, no captions, no on-screen text, no logos, no watermark.
```

**Instagram caption:**

> Line weights, the 3am version, so you can sleep:
> 1. Heaviest line where the plan or section is cut.
> 2. Lighter for what you see beyond.
> 3. Lightest for floor patterns and furniture.
> 4. Same poché on every drawing.
> 5. One accent colour, used for one thing.
> The full guide, How to present plans and sections, is free on archistudioai.com/guides
>
> Free guides: link in bio
>
> #archstudent #architecturestudent #architecturedrawing

*Comment-for-the-link version* (stronger, but you answer the DMs): replace the "link in bio" line with "Comment GUIDE and we'll send you the link."

---

## 4. Five guides before jury (moment, jab)

**Angle:** Jab: a list people save  
**Attach to every clip:** `social/ugc/refs/lena-front.jpg`  
**Join with:** `social/ugc/make_ad.sh clip1.mp4 --no-end -o ad-04.mp4`

**On-screen text** (Instagram's text tool, big, centred, upper third):

- over clip 1: "pov: you skipped three all-nighters with these 5 guides"

### Clip 1 (silent, about 8-10 s)

```text
Lena: a 23-year-old woman, a third-year architecture student. Light-medium skin with a warm undertone, dark brown eyes, straight black hair cut in a chin-length bob with a blunt fringe, round thin black metal glasses, a small silver hoop in each ear, no makeup. She wears an oversized black crewneck sweater with no logo, sleeves pushed up to the elbows. Same face, hair, glasses and outfit as in the reference photo.

Scene: a campus path between concrete and brick buildings in the early morning, overcast daylight. Lena walks calmly toward the studio building in the morning with a coffee in one hand and a black drawing tube over her shoulder, the camera following a little behind and beside her.

Nobody speaks in this clip.

Style: vertical 9:16 phone video propped on a desk or held by a friend a little way off, a candid moment, not a selfie: she doesn't look at the camera for most of the clip. Small natural movements, phone auto-exposure, real light from desk lamps or windows, a real lived-in place with a little clutter, not a set. Natural skin texture, nothing airbrushed. One continuous take.

Audio: only natural room sound (paper, a pencil, a desk lamp's hum), recorded on a phone. Nobody speaks. No music. No subtitles, no captions, no on-screen text, no logos, no watermark.
```

**Instagram caption:**

> Save this for the week before jury:
> 1. What jurors look for: one idea, drawings that prove it, an answer to the site.
> 2. Jury prep in 48 hours: freeze the design, finish drawings, lay out, plot early, rehearse, sleep.
> 3. How to lay out an A1 board: margins, a column grid, a reading order.
> 4. Photograph your model with a phone: plain backdrop, one low side light.
> 5. Fonts and colours for boards: one family, four sizes, one accent colour.
> All free on archistudioai.com/guides
>
> Free guides: link in bio
>
> #archstudent #architectureschool #juryprep

*Comment-for-the-link version* (stronger, but you answer the DMs): replace the "link in bio" line with "Comment GUIDES and we'll send you the link."

---

## 5. Stop redrawing your hero view (split)

**Angle:** Call-out hook, the result on screen (Transform)  
**Attach to every clip:** `social/ugc/refs/lena-front.jpg`  
**Join with:** `social/ugc/make_ad.sh clip1.mp4 --tight --split 1:sketch -o ad-05.mp4`

**On-screen text** (Instagram's text tool, big, centred, upper third):

- over clip 1: "architecture students: stop redrawing your hero view at 3am"

### Clip 1 (20 words)  
**Split screen:** the top half shows the real sample's pencil sketch, then the hero view Archi Studio made from it

```text
Lena: a 23-year-old woman, a third-year architecture student. Light-medium skin with a warm undertone, dark brown eyes, straight black hair cut in a chin-length bob with a blunt fringe, round thin black metal glasses, a small silver hoop in each ear, no makeup. She wears an oversized black crewneck sweater with no logo, sleeves pushed up to the elbows. Same face, hair, glasses and outfit as in the reference photo. Lena's voice: low-mid pitch, calm and dry, a little tired, General American accent, deadpan humour, speaks clearly and not too fast.

The laptop: a plain silver laptop with no logo. Its screen always faces away from the camera or is seen only from a steep side angle; never show what is on the screen.

Scene: Lena's small apartment desk by a window at night, a warm desk lamp on, a cutting mat, pencil sketches and trace paper pinned to the wall behind her, a mug of cold coffee. She talks to the camera, points up toward the top of the frame at the start, then shrugs.

Dialogue, in this order, lips in sync: Lena says to the camera: "Architecture students, stop redrawing your hero view at three a.m. Transform redraws your sketch as a proper hero view."

Style: vertical 9:16 smartphone selfie video, filmed on a phone's front camera held at arm's length, small natural hand shake, phone auto-exposure, real light from lamps or windows. A real, lived-in place with a little clutter, not a set. Natural skin texture with pores and small imperfections, nothing airbrushed. Casual, unscripted delivery: tiny pauses, she glances away from the lens for a moment, one small dry smile. One continuous take.

Framing: keep her head and shoulders in the upper half of the frame with a little space above her head; the lower half can be her sweater and the desk.

Audio: only the spoken lines, recorded on a phone mic in a room, faint room tone. No music. No subtitles, no captions, no on-screen text, no logos, no watermark.
```

**Instagram caption:**

> Transform ($9.34) makes up to 15 new images from your own drawings: a hero view, plans and sections redrawn, diagrams in the same family. On screen: our real sample, a student's pencil sketch and the hero view made from it, shared with permission.
>
> Link in bio: archistudioai.com
>
> #archstudent #architecturesketch #architecturestudent

*Comment-for-the-link version* (stronger, but you answer the DMs): replace the "link in bio" line with "Comment HERO and we'll send you the link."

---

## 6. But my board looks so empty (moment)

**Angle:** A student's own complaint, in quotes  
**Attach to every clip:** `social/ugc/refs/lena-front.jpg`  
**Join with:** `social/ugc/make_ad.sh clip1.mp4 card:board -o ad-06.mp4`

**On-screen text** (Instagram's text tool, big, centred, upper third):

- over clip 1: ""but my board looks so empty""
- over the board card: "loose sheets in. one A1 board out."

### Clip 1 (silent, about 8-10 s)

```text
Lena: a 23-year-old woman, a third-year architecture student. Light-medium skin with a warm undertone, dark brown eyes, straight black hair cut in a chin-length bob with a blunt fringe, round thin black metal glasses, a small silver hoop in each ear, no makeup. She wears an oversized black crewneck sweater with no logo, sleeves pushed up to the elbows. Same face, hair, glasses and outfit as in the reference photo.

The drawings: loose pencil sketches on white paper and yellow trace, grey printed plans and a small white card model. Keep them at an angle or softly out of focus; never zoom in on them and never show readable writing.

Scene: a university architecture studio's pin-up wall late in the evening, cork boards, push pins, a few sheets pinned up softly out of focus, desk lamps behind her. She pins one large, almost empty sheet to the cork board, steps back, tilts her head, and crosses her arms. The sheet stays softly out of focus.

Nobody speaks in this clip.

Style: vertical 9:16 phone video propped on a desk or held by a friend a little way off, a candid moment, not a selfie: she doesn't look at the camera for most of the clip. Small natural movements, phone auto-exposure, real light from desk lamps or windows, a real lived-in place with a little clutter, not a set. Natural skin texture, nothing airbrushed. One continuous take.

Audio: only natural room sound (paper, a pencil, a desk lamp's hum), recorded on a phone. Nobody speaks. No music. No subtitles, no captions, no on-screen text, no logos, no watermark.
```

**Instagram caption:**

> An empty board is usually a layout problem, not a design problem. Archi Studio lines up your plans, sections, sketches and model photos on one A1 board with captions, labels, scale bars and north, plus a matching jury deck. On screen: our real sample, shared with the student's permission.
>
> Link in bio: archistudioai.com
>
> #archstudent #presentationboard #architecturestudent

*Comment-for-the-link version* (stronger, but you answer the DMs): replace the "link in bio" line with "Comment BOARD and we'll send you the link."

---

## 7. 48 hours to jury (split)

**Angle:** The 48-hour jury plan  
**Attach to every clip:** `social/ugc/refs/lena-front.jpg`  
**Join with:** `social/ugc/make_ad.sh clip1.mp4 --tight --split 1:screen -o ad-07.mp4`

**On-screen text** (Instagram's text tool, big, centred, upper third):

- over clip 1: "48 hours to jury: the plan"

### Clip 1 (16 words)  
**Split screen:** the top half shows the live archistudioai.com home page, scrolling from "Drop your sheets here" down to the board

```text
Lena: a 23-year-old woman, a third-year architecture student. Light-medium skin with a warm undertone, dark brown eyes, straight black hair cut in a chin-length bob with a blunt fringe, round thin black metal glasses, a small silver hoop in each ear, no makeup. She wears an oversized black crewneck sweater with no logo, sleeves pushed up to the elbows. Same face, hair, glasses and outfit as in the reference photo. Lena's voice: low-mid pitch, calm and dry, a little tired, General American accent, deadpan humour, speaks clearly and not too fast.

The laptop: a plain silver laptop with no logo. Its screen always faces away from the camera or is seen only from a steep side angle; never show what is on the screen.

Scene: a university architecture studio late at night, long shared desks with green cutting mats, white foam and card models, rolls of yellow trace paper, desk lamps on, the rest of the studio dark behind her. Sitting at her studio desk, she points up toward the top of the frame, then counts on her fingers.

Dialogue, in this order, lips in sync: Lena says to the camera: "Forty-eight hours to jury. Day one: finish the drawings. Day two: upload everything, then rehearse."

Style: vertical 9:16 smartphone selfie video, filmed on a phone's front camera held at arm's length, small natural hand shake, phone auto-exposure, real light from lamps or windows. A real, lived-in place with a little clutter, not a set. Natural skin texture with pores and small imperfections, nothing airbrushed. Casual, unscripted delivery: tiny pauses, she glances away from the lens for a moment, one small dry smile. One continuous take.

Framing: keep her head and shoulders in the upper half of the frame with a little space above her head; the lower half can be her sweater and the desk.

Audio: only the spoken lines, recorded on a phone mic in a room, faint room tone. No music. No subtitles, no captions, no on-screen text, no logos, no watermark.
```

**Instagram caption:**

> 48 hours to jury:
> Day 1: freeze the design. Finish the drawings. Stop redrawing the plan.
> Day 2: lay out the board and deck, check every label, rehearse twice, sleep.
> Archi Studio does the layout part from your drawings, about 5 to 7 minutes after you pay.
>
> Link in bio: archistudioai.com
>
> #archstudent #juryprep #architecturestudent

*Comment-for-the-link version* (stronger, but you answer the DMs): replace the "link in bio" line with "Comment PLAN and we'll send you the link."

---

## 8. Who designed your board? (story)

**Angle:** "My tutor asked who designed my board"  
**Attach to every clip:** `social/ugc/refs/lena-front.jpg`  
**Join with:** `social/ugc/make_ad.sh clip1.mp4 clip2.mp4 --tight --split 2:screen -o ad-08.mp4`

**On-screen text** (Instagram's text tool, big, centred, upper third):

- over clip 1: "my tutor asked who designed my board"

### Clip 1 (16 words)

```text
Lena: a 23-year-old woman, a third-year architecture student. Light-medium skin with a warm undertone, dark brown eyes, straight black hair cut in a chin-length bob with a blunt fringe, round thin black metal glasses, a small silver hoop in each ear, no makeup. She wears an oversized black crewneck sweater with no logo, sleeves pushed up to the elbows. Same face, hair, glasses and outfit as in the reference photo. Lena's voice: low-mid pitch, calm and dry, a little tired, General American accent, deadpan humour, speaks clearly and not too fast.

Scene: a school corridor in the morning outside a review room, a row of empty chairs, pin-up boards on the wall softly out of focus behind her. She films herself just outside the review room, eyebrows raised, glancing back at the door once.

Dialogue, in this order, lips in sync: Lena says to the camera: "My tutor just asked who designed my board. Like it was some kind of trick question."

Style: vertical 9:16 smartphone selfie video, filmed on a phone's front camera held at arm's length, small natural hand shake, phone auto-exposure, real light from lamps or windows. A real, lived-in place with a little clutter, not a set. Natural skin texture with pores and small imperfections, nothing airbrushed. Casual, unscripted delivery: tiny pauses, she glances away from the lens for a moment, one small dry smile. One continuous take.

Audio: only the spoken lines, recorded on a phone mic in a room, faint room tone. No music. No subtitles, no captions, no on-screen text, no logos, no watermark.
```

### Clip 2 (19 words)  
**Split screen:** the top half shows the live archistudioai.com home page, scrolling from "Drop your sheets here" down to the board

```text
Lena: a 23-year-old woman, a third-year architecture student. Light-medium skin with a warm undertone, dark brown eyes, straight black hair cut in a chin-length bob with a blunt fringe, round thin black metal glasses, a small silver hoop in each ear, no makeup. She wears an oversized black crewneck sweater with no logo, sleeves pushed up to the elbows. Same face, hair, glasses and outfit as in the reference photo. Lena's voice: low-mid pitch, calm and dry, a little tired, General American accent, deadpan humour, speaks clearly and not too fast.

Scene: a school corridor in the morning outside a review room, a row of empty chairs, pin-up boards on the wall softly out of focus behind her. She shrugs, points up toward the top of the frame, then looks straight into the lens.

Dialogue, in this order, lips in sync: Lena says to the camera: "I did. I designed the building. Archi Studio just laid out my drawings. Archi Studio A I dot com."

Style: vertical 9:16 smartphone selfie video, filmed on a phone's front camera held at arm's length, small natural hand shake, phone auto-exposure, real light from lamps or windows. A real, lived-in place with a little clutter, not a set. Natural skin texture with pores and small imperfections, nothing airbrushed. Casual, unscripted delivery: tiny pauses, she glances away from the lens for a moment, one small dry smile. One continuous take.

Framing: keep her head and shoulders in the upper half of the frame with a little space above her head; the lower half can be her sweater and the desk.

Audio: only the spoken lines, recorded on a phone mic in a room, faint room tone. No music. No subtitles, no captions, no on-screen text, no logos, no watermark.
```

**Instagram caption:**

> Your design, your drawings: Archi Studio only composes the A1 board and the jury deck from them. Check your school's rules on AI use, and check every label before you present.
>
> Link in bio: archistudioai.com
>
> #archstudent #architectureschool #architecturestudent

*Comment-for-the-link version* (stronger, but you answer the DMs): replace the "link in bio" line with "Comment BOARD and we'll send you the link."

---

## 9. Is that allowed? (skit)

**Angle:** Studio skit the night before jury  
**Attach to every clip:** `social/ugc/refs/lena-theo.jpg` (or `lena-front.jpg` + `theo-front.jpg`)  
**Join with:** `social/ugc/make_ad.sh clip1.mp4 clip2.mp4 card:screen --tight -o ad-09.mp4`

**On-screen text** (Instagram's text tool, big, centred, upper third):

- over clip 1: "11pm in studio, jury at 9"
- over the screen card: "the honest answer: it's your design"

### Clip 1 (16 words)

```text
Lena: a 23-year-old woman, a third-year architecture student. Light-medium skin with a warm undertone, dark brown eyes, straight black hair cut in a chin-length bob with a blunt fringe, round thin black metal glasses, a small silver hoop in each ear, no makeup. She wears an oversized black crewneck sweater with no logo, sleeves pushed up to the elbows. Same face, hair, glasses and outfit as in the reference photo. Lena's voice: low-mid pitch, calm and dry, a little tired, General American accent, deadpan humour, speaks clearly and not too fast. Theo: Lena's studio-mate, a 24-year-old man, also an architecture student. Warm brown skin, short black curly hair, a neat short beard, a rust-orange corduroy overshirt over a white t-shirt. Same face, hair and outfit as in his reference photo. Theo's voice: bright, quick and a little panicky, General American accent.

The drawings: loose pencil sketches on white paper and yellow trace, grey printed plans and a small white card model. Keep them at an angle or softly out of focus; never zoom in on them and never show readable writing.

Scene: a university architecture studio late at night, long shared desks with green cutting mats, white foam and card models, rolls of yellow trace paper, desk lamps on, the rest of the studio dark behind her. Theo rushes up to Lena's desk holding a half-cut card model. Lena sits calmly in front of her drawings.

Dialogue, in this order, lips in sync: Theo says: "Jury's at nine. Where's your board?" Then Lena says: "Right now it's six loose files. Give me ten minutes."

Style: vertical 9:16 phone video, propped up against a desk lamp or held by a friend, slightly off-level, real light, a real lived-in architecture studio or apartment, not a set. Natural skin texture, nothing airbrushed. Casual, overlapping, unscripted feel. One continuous take.

Audio: only the spoken lines, recorded on a phone mic in a room, faint room tone. No music. No subtitles, no captions, no on-screen text, no logos, no watermark.
```

### Clip 2 (22 words)

```text
Lena: a 23-year-old woman, a third-year architecture student. Light-medium skin with a warm undertone, dark brown eyes, straight black hair cut in a chin-length bob with a blunt fringe, round thin black metal glasses, a small silver hoop in each ear, no makeup. She wears an oversized black crewneck sweater with no logo, sleeves pushed up to the elbows. Same face, hair, glasses and outfit as in the reference photo. Lena's voice: low-mid pitch, calm and dry, a little tired, General American accent, deadpan humour, speaks clearly and not too fast. Theo: Lena's studio-mate, a 24-year-old man, also an architecture student. Warm brown skin, short black curly hair, a neat short beard, a rust-orange corduroy overshirt over a white t-shirt. Same face, hair and outfit as in his reference photo. Theo's voice: bright, quick and a little panicky, General American accent.

The laptop: a plain silver laptop with no logo. Its screen always faces away from the camera or is seen only from a steep side angle; never show what is on the screen.

Scene: a university architecture studio late at night, long shared desks with green cutting mats, white foam and card models, rolls of yellow trace paper, desk lamps on, the rest of the studio dark behind her. Lena turns to Theo beside her laptop. Theo leans in, frowning. Lena speaks most of the clip; Theo's line is short.

Dialogue, in this order, lips in sync: Lena says: "A one board and a jury deck. I just check every label." Then Theo says: "Wait, is that allowed?" Then Lena says: "My design. Check your school's rules."

Style: vertical 9:16 phone video, propped up against a desk lamp or held by a friend, slightly off-level, real light, a real lived-in architecture studio or apartment, not a set. Natural skin texture, nothing airbrushed. Casual, overlapping, unscripted feel. One continuous take.

Audio: only the spoken lines, recorded on a phone mic in a room, faint room tone. No music. No subtitles, no captions, no on-screen text, no logos, no watermark.
```

**Instagram caption:**

> It composes your own drawings into an A1 board and a jury deck. The design stays yours, you check every label, and your school's rules on AI come first.
>
> Link in bio: archistudioai.com
>
> #archstudent #studiolife #juryday

*Comment-for-the-link version* (stronger, but you answer the DMs): replace the "link in bio" line with "Comment BOARD and we'll send you the link."

---

## 10. Paid once (split)

**Angle:** Price and the free redo  
**Attach to every clip:** `social/ugc/refs/lena-front.jpg`  
**Join with:** `social/ugc/make_ad.sh clip1.mp4 --tight --split 1:screen -o ad-10.mp4`

**On-screen text** (Instagram's text tool, big, centred, upper third):

- over clip 1: "what my jury board cost (not counting sleep)"

### Clip 1 (22 words)  
**Split screen:** the top half shows the live archistudioai.com home page, scrolling from "Drop your sheets here" down to the board

```text
Lena: a 23-year-old woman, a third-year architecture student. Light-medium skin with a warm undertone, dark brown eyes, straight black hair cut in a chin-length bob with a blunt fringe, round thin black metal glasses, a small silver hoop in each ear, no makeup. She wears an oversized black crewneck sweater with no logo, sleeves pushed up to the elbows. Same face, hair, glasses and outfit as in the reference photo. Lena's voice: low-mid pitch, calm and dry, a little tired, General American accent, deadpan humour, speaks clearly and not too fast.

Scene: Lena on a worn couch in soft daylight, a knitted blanket, a closed silver laptop beside her, a mug on the side table. Relaxed on the couch, she points up toward the top of the frame, then pulls the blanket over her knees.

Dialogue, in this order, lips in sync: Lena says to the camera: "Six forty-nine, paid once, no subscription. Not jury-ready? Free redo or your money back. Archi Studio A I dot com."

Style: vertical 9:16 smartphone selfie video, filmed on a phone's front camera held at arm's length, small natural hand shake, phone auto-exposure, real light from lamps or windows. A real, lived-in place with a little clutter, not a set. Natural skin texture with pores and small imperfections, nothing airbrushed. Casual, unscripted delivery: tiny pauses, she glances away from the lens for a moment, one small dry smile. One continuous take.

Framing: keep her head and shoulders in the upper half of the frame with a little space above her head; the lower half can be her sweater and the desk.

Audio: only the spoken lines, recorded on a phone mic in a room, faint room tone. No music. No subtitles, no captions, no on-screen text, no logos, no watermark.
```

**Instagram caption:**

> From $6.49, paid once, no subscription. Not jury-ready? One free redo or your money back within 7 days. Transform, with up to 15 new images, is $9.34.
>
> Link in bio: archistudioai.com
>
> #archstudent #architecturestudent #juryday

*Comment-for-the-link version* (stronger, but you answer the DMs): replace the "link in bio" line with "Comment BOARD and we'll send you the link."

---

## 10 more hooks to test

Use one as the on-screen text of a studio moment, or as Lena's first line of a story (keep it under 20 words, numbers as words). Changing only the hook is the cheapest test there is.

1. "POV: it's midnight, jury is at nine, and your A1 sheet is still a blank artboard."
2. ""But my plans look so flat""
3. "These 5 guides got me through third-year juries."
4. "Architecture students: stop aligning text boxes at 4am."
5. "Every architecture student has this folder: final, final two, final actual."
6. "Things architecture school doesn't teach you: layout eats more hours than design."
7. "POV: your model photos were taken on your bedsheet with the phone flash."
8. "Nobody told me the jury also wants slides."
9. "Pencil people, you're safe. Your sketch is still the work."
10. "The studio is empty, jury is at nine, and I'm weirdly calm."
