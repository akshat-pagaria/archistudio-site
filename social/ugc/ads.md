# 10 ready ads

Made by `build_kit.py`: don't edit by hand. Each ad is two clips of about 8 seconds. For each clip: start a
new Gemini chat, choose **Create video**, attach the file listed, paste the prompt in the grey box, generate.
Then join the two clips with `social/ugc/make_ad.sh` (it floats the real board or site over clip 2 and adds
the end card). See `checklist.md`.

Mix: 8 selfie ads (Lena alone) and 2 skits (Lena and her studio-mate Theo). **Start with 1, 3 and 4.**

| # | Title | Type | Angle | On-screen text (add in Instagram) |
|---|---|---|---|---|
| 1 | Jury at nine | selfie | Jury panic the night before | jury at 9am. board: not started |
| 2 | Six files that never met | selfie | Messy drawings turning into a clean board | my whole project rn |
| 3 | Who designed your board? | selfie | "My tutor asked who designed my board" | my tutor asked who designed my board |
| 4 | The 48-hour jury plan | selfie | The 48-hour jury plan (a tip people save) | 48 hours to jury: the plan |
| 5 | Hero view from a pencil sketch | selfie | Sketch to hero view (Transform) | my hero view is a pencil sketch |
| 6 | Is that allowed? | skit | Studio skit the night before jury | 11pm in studio, jury at 9 |
| 7 | Layout ate my week | selfie | Hours lost to layout, not design | design: 2 days. layout: 5 days. |
| 8 | Model photo on a bedsheet | selfie | Bad model photos, clean board | my model photos were shot on my bed |
| 9 | They want slides too | selfie | The jury deck nobody planned for | nobody said the jury wants slides |
| 10 | Why aren't you stressed? | skit | Price and the free redo | pov: your studio-mate is calm before jury |

Every line was checked against `seo/facts.md`. Don't add claims (speed beyond "about 5 to 7 minutes", grades, user numbers, reviews, a free trial) that aren't there.

**Why the floating card matters.** Gemini can't draw a real board; it would invent garbled drawings and text. So clip 2 never shows a screen or a board. `make_ad.sh` floats the **real** Law Garden sample (or the real site) over the top of the clip while Lena keeps talking. The board and sketch cards say they're a sample project; the screen card is the real website. Lena never says "this is my board" while a board card is up.

---

## 1. Jury at nine (selfie)

**Angle:** Jury panic the night before  
**On-screen text, first 2 seconds:** "jury at 9am. board: not started"  
**Attach to every clip:** `social/ugc/refs/lena-front.jpg`  
**Join with:** `social/ugc/make_ad.sh clip1.mp4 clip2.mp4 --tight --board 2 -o ad-01.mp4`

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
**Floating card:** `--board 2` (floats the real sample: loose sheets, then the A1 board Archi Studio made)

```text
Lena: a 23-year-old woman, a third-year architecture student. Light-medium skin with a warm undertone, dark brown eyes, straight black hair cut in a chin-length bob with a blunt fringe, round thin black metal glasses, a small silver hoop in each ear, no makeup. She wears an oversized black crewneck sweater with no logo, sleeves pushed up to the elbows. Same face, hair, glasses and outfit as in the reference photo. Lena's voice: low-mid pitch, calm and dry, a little tired, General American accent, deadpan humour, speaks clearly and not too fast.

The laptop: a plain silver laptop with no logo. Its screen always faces away from the camera or is seen only from a steep side angle; never show what is on the screen.

Scene: a university architecture studio late at night, long shared desks with green cutting mats, white foam and card models, rolls of yellow trace paper, desk lamps on, the rest of the studio dark behind her. Calmer now, she sits back next to her open laptop, points up toward the top of the frame, then looks back at the lens with a small dry smile.

Dialogue, in this order, lips in sync: Lena says to the camera: "About seven minutes after paying: an A one board and a jury deck from your drawings. Archi Studio A I dot com."

Style: vertical 9:16 smartphone selfie video, filmed on a phone's front camera held at arm's length, small natural hand shake, phone auto-exposure, real light from lamps or windows. A real, lived-in place with a little clutter, not a set. Natural skin texture with pores and small imperfections, nothing airbrushed. Casual, unscripted delivery: tiny pauses, she glances away from the lens for a moment, one small dry smile. One continuous take.

Audio: only the spoken lines, recorded on a phone mic in a room, faint room tone. No music. No subtitles, no captions, no on-screen text, no logos, no watermark.
```

**Instagram caption:**

> Six loose files the night before jury, one A1 board and a matching jury deck about 7 minutes after you pay. Your drawings, laid out: archistudioai.com
>
> #architecturestudent #archistudent #juryday

---

## 2. Six files that never met (selfie)

**Angle:** Messy drawings turning into a clean board  
**On-screen text, first 2 seconds:** "my whole project rn"  
**Attach to every clip:** `social/ugc/refs/lena-front.jpg`  
**Join with:** `social/ugc/make_ad.sh clip1.mp4 clip2.mp4 --tight --board 2 -o ad-02.mp4`

### Clip 1 (17 words)

```text
Lena: a 23-year-old woman, a third-year architecture student. Light-medium skin with a warm undertone, dark brown eyes, straight black hair cut in a chin-length bob with a blunt fringe, round thin black metal glasses, a small silver hoop in each ear, no makeup. She wears an oversized black crewneck sweater with no logo, sleeves pushed up to the elbows. Same face, hair, glasses and outfit as in the reference photo. Lena's voice: low-mid pitch, calm and dry, a little tired, General American accent, deadpan humour, speaks clearly and not too fast.

The drawings: loose pencil sketches on white paper and yellow trace, grey printed plans and a small white card model. Keep them at an angle or softly out of focus; never zoom in on them and never show readable writing.

Scene: Lena sitting cross-legged on her apartment floor at night, surrounded by loose sheets and sketches, a desk lamp standing on the floor beside her. She holds the phone above her, showing the sheets spread around her on the floor, then brings it back to her face.

Dialogue, in this order, lips in sync: Lena says to the camera: "This is my entire project. Sketches, three plans, and a model photo I took on my bedsheet."

Style: vertical 9:16 smartphone selfie video, filmed on a phone's front camera held at arm's length, small natural hand shake, phone auto-exposure, real light from lamps or windows. A real, lived-in place with a little clutter, not a set. Natural skin texture with pores and small imperfections, nothing airbrushed. Casual, unscripted delivery: tiny pauses, she glances away from the lens for a moment, one small dry smile. One continuous take.

Audio: only the spoken lines, recorded on a phone mic in a room, faint room tone. No music. No subtitles, no captions, no on-screen text, no logos, no watermark.
```

### Clip 2 (21 words)  
**Floating card:** `--board 2` (floats the real sample: loose sheets, then the A1 board Archi Studio made)

```text
Lena: a 23-year-old woman, a third-year architecture student. Light-medium skin with a warm undertone, dark brown eyes, straight black hair cut in a chin-length bob with a blunt fringe, round thin black metal glasses, a small silver hoop in each ear, no makeup. She wears an oversized black crewneck sweater with no logo, sleeves pushed up to the elbows. Same face, hair, glasses and outfit as in the reference photo. Lena's voice: low-mid pitch, calm and dry, a little tired, General American accent, deadpan humour, speaks clearly and not too fast.

The laptop: a plain silver laptop with no logo. Its screen always faces away from the camera or is seen only from a steep side angle; never show what is on the screen.

Scene: Lena's small apartment desk by a window at night, a warm desk lamp on, a cutting mat, pencil sketches and trace paper pinned to the wall behind her, a mug of cold coffee. Sitting at her desk, she points up toward the top of the frame, then nods slowly at the lens.

Dialogue, in this order, lips in sync: Lena says to the camera: "Upload all of it, answer a few questions, get one clean A one board back. Archi Studio A I dot com."

Style: vertical 9:16 smartphone selfie video, filmed on a phone's front camera held at arm's length, small natural hand shake, phone auto-exposure, real light from lamps or windows. A real, lived-in place with a little clutter, not a set. Natural skin texture with pores and small imperfections, nothing airbrushed. Casual, unscripted delivery: tiny pauses, she glances away from the lens for a moment, one small dry smile. One continuous take.

Audio: only the spoken lines, recorded on a phone mic in a room, faint room tone. No music. No subtitles, no captions, no on-screen text, no logos, no watermark.
```

**Instagram caption:**

> Plans, sections, sketches and model photos in. One A1 board and a jury deck out, still editable. archistudioai.com
>
> #architecturestudent #presentationboard #archistudent

---

## 3. Who designed your board? (selfie)

**Angle:** "My tutor asked who designed my board"  
**On-screen text, first 2 seconds:** "my tutor asked who designed my board"  
**Attach to every clip:** `social/ugc/refs/lena-front.jpg`  
**Join with:** `social/ugc/make_ad.sh clip1.mp4 clip2.mp4 --tight --screen 2 -o ad-03.mp4`

### Clip 1 (16 words)

```text
Lena: a 23-year-old woman, a third-year architecture student. Light-medium skin with a warm undertone, dark brown eyes, straight black hair cut in a chin-length bob with a blunt fringe, round thin black metal glasses, a small silver hoop in each ear, no makeup. She wears an oversized black crewneck sweater with no logo, sleeves pushed up to the elbows. Same face, hair, glasses and outfit as in the reference photo. Lena's voice: low-mid pitch, calm and dry, a little tired, General American accent, deadpan humour, speaks clearly and not too fast.

Scene: a school corridor in the morning outside a review room, a row of empty chairs, pin-up boards on the wall softly out of focus behind her. She films herself just outside the review room, eyebrows raised, glancing back at the door once.

Dialogue, in this order, lips in sync: Lena says to the camera: "My tutor just asked who designed my board. Like it was some kind of trick question."

Style: vertical 9:16 smartphone selfie video, filmed on a phone's front camera held at arm's length, small natural hand shake, phone auto-exposure, real light from lamps or windows. A real, lived-in place with a little clutter, not a set. Natural skin texture with pores and small imperfections, nothing airbrushed. Casual, unscripted delivery: tiny pauses, she glances away from the lens for a moment, one small dry smile. One continuous take.

Audio: only the spoken lines, recorded on a phone mic in a room, faint room tone. No music. No subtitles, no captions, no on-screen text, no logos, no watermark.
```

### Clip 2 (19 words)  
**Floating card:** `--screen 2` (floats the real archistudioai.com page scrolling from upload to finished board)

```text
Lena: a 23-year-old woman, a third-year architecture student. Light-medium skin with a warm undertone, dark brown eyes, straight black hair cut in a chin-length bob with a blunt fringe, round thin black metal glasses, a small silver hoop in each ear, no makeup. She wears an oversized black crewneck sweater with no logo, sleeves pushed up to the elbows. Same face, hair, glasses and outfit as in the reference photo. Lena's voice: low-mid pitch, calm and dry, a little tired, General American accent, deadpan humour, speaks clearly and not too fast.

Scene: a school corridor in the morning outside a review room, a row of empty chairs, pin-up boards on the wall softly out of focus behind her. She shrugs, points up toward the top of the frame, then looks straight into the lens.

Dialogue, in this order, lips in sync: Lena says to the camera: "I did. I designed the building. Archi Studio just laid out my drawings. Archi Studio A I dot com."

Style: vertical 9:16 smartphone selfie video, filmed on a phone's front camera held at arm's length, small natural hand shake, phone auto-exposure, real light from lamps or windows. A real, lived-in place with a little clutter, not a set. Natural skin texture with pores and small imperfections, nothing airbrushed. Casual, unscripted delivery: tiny pauses, she glances away from the lens for a moment, one small dry smile. One continuous take.

Audio: only the spoken lines, recorded on a phone mic in a room, faint room tone. No music. No subtitles, no captions, no on-screen text, no logos, no watermark.
```

**Instagram caption:**

> Your design, your drawings: Archi Studio only composes the board and the jury deck from them. Check your school's rules on AI use. archistudioai.com
>
> #architecturestudent #architectureschool #jury

---

## 4. The 48-hour jury plan (selfie)

**Angle:** The 48-hour jury plan (a tip people save)  
**On-screen text, first 2 seconds:** "48 hours to jury: the plan"  
**Attach to every clip:** `social/ugc/refs/lena-front.jpg`  
**Join with:** `social/ugc/make_ad.sh clip1.mp4 clip2.mp4 --tight --screen 2 -o ad-04.mp4`

### Clip 1 (17 words)

```text
Lena: a 23-year-old woman, a third-year architecture student. Light-medium skin with a warm undertone, dark brown eyes, straight black hair cut in a chin-length bob with a blunt fringe, round thin black metal glasses, a small silver hoop in each ear, no makeup. She wears an oversized black crewneck sweater with no logo, sleeves pushed up to the elbows. Same face, hair, glasses and outfit as in the reference photo. Lena's voice: low-mid pitch, calm and dry, a little tired, General American accent, deadpan humour, speaks clearly and not too fast.

Scene: Lena walking across a campus path between concrete and brick buildings in the early morning, overcast daylight, a black drawing tube over her shoulder. She walks fast toward the studio building, filming herself, a little out of breath.

Dialogue, in this order, lips in sync: Lena says to the camera: "Forty-eight hours to jury. Day one: finish the drawings. Stop redrawing the plan a fifth time."

Style: vertical 9:16 smartphone selfie video, filmed on a phone's front camera held at arm's length, small natural hand shake, phone auto-exposure, real light from lamps or windows. A real, lived-in place with a little clutter, not a set. Natural skin texture with pores and small imperfections, nothing airbrushed. Casual, unscripted delivery: tiny pauses, she glances away from the lens for a moment, one small dry smile. One continuous take.

Audio: only the spoken lines, recorded on a phone mic in a room, faint room tone. No music. No subtitles, no captions, no on-screen text, no logos, no watermark.
```

### Clip 2 (17 words)  
**Floating card:** `--screen 2` (floats the real archistudioai.com page scrolling from upload to finished board)

```text
Lena: a 23-year-old woman, a third-year architecture student. Light-medium skin with a warm undertone, dark brown eyes, straight black hair cut in a chin-length bob with a blunt fringe, round thin black metal glasses, a small silver hoop in each ear, no makeup. She wears an oversized black crewneck sweater with no logo, sleeves pushed up to the elbows. Same face, hair, glasses and outfit as in the reference photo. Lena's voice: low-mid pitch, calm and dry, a little tired, General American accent, deadpan humour, speaks clearly and not too fast.

The laptop: a plain silver laptop with no logo. Its screen always faces away from the camera or is seen only from a steep side angle; never show what is on the screen.

Scene: a university architecture studio late at night, long shared desks with green cutting mats, white foam and card models, rolls of yellow trace paper, desk lamps on, the rest of the studio dark behind her. Sitting at her studio desk, she points up toward the top of the frame, then counts on her fingers.

Dialogue, in this order, lips in sync: Lena says to the camera: "Day two: don't spend it on layout. Upload everything, then rehearse. Archi Studio A I dot com."

Style: vertical 9:16 smartphone selfie video, filmed on a phone's front camera held at arm's length, small natural hand shake, phone auto-exposure, real light from lamps or windows. A real, lived-in place with a little clutter, not a set. Natural skin texture with pores and small imperfections, nothing airbrushed. Casual, unscripted delivery: tiny pauses, she glances away from the lens for a moment, one small dry smile. One continuous take.

Audio: only the spoken lines, recorded on a phone mic in a room, faint room tone. No music. No subtitles, no captions, no on-screen text, no logos, no watermark.
```

**Instagram caption:**

> 48 hours to jury? Day one: finish the drawings. Day two: let the layout go and rehearse. Archi Studio composes the A1 board and jury deck: archistudioai.com
>
> #architecturestudent #juryprep #archistudent

---

## 5. Hero view from a pencil sketch (selfie)

**Angle:** Sketch to hero view (Transform)  
**On-screen text, first 2 seconds:** "my hero view is a pencil sketch"  
**Attach to every clip:** `social/ugc/refs/lena-front.jpg`  
**Join with:** `social/ugc/make_ad.sh clip1.mp4 clip2.mp4 --tight --sketch 2 -o ad-05.mp4`

### Clip 1 (17 words)

```text
Lena: a 23-year-old woman, a third-year architecture student. Light-medium skin with a warm undertone, dark brown eyes, straight black hair cut in a chin-length bob with a blunt fringe, round thin black metal glasses, a small silver hoop in each ear, no makeup. She wears an oversized black crewneck sweater with no logo, sleeves pushed up to the elbows. Same face, hair, glasses and outfit as in the reference photo. Lena's voice: low-mid pitch, calm and dry, a little tired, General American accent, deadpan humour, speaks clearly and not too fast.

The drawings: loose pencil sketches on white paper and yellow trace, grey printed plans and a small white card model. Keep them at an angle or softly out of focus; never zoom in on them and never show readable writing.

Scene: Lena's small apartment desk by a window at night, a warm desk lamp on, a cutting mat, pencil sketches and trace paper pinned to the wall behind her, a mug of cold coffee. She holds a pencil sketch up beside her face at an angle, unimpressed, then lowers it.

Dialogue, in this order, lips in sync: Lena says to the camera: "My hero view is a pencil sketch I did on the bus. The jury is tomorrow morning."

Style: vertical 9:16 smartphone selfie video, filmed on a phone's front camera held at arm's length, small natural hand shake, phone auto-exposure, real light from lamps or windows. A real, lived-in place with a little clutter, not a set. Natural skin texture with pores and small imperfections, nothing airbrushed. Casual, unscripted delivery: tiny pauses, she glances away from the lens for a moment, one small dry smile. One continuous take.

Audio: only the spoken lines, recorded on a phone mic in a room, faint room tone. No music. No subtitles, no captions, no on-screen text, no logos, no watermark.
```

### Clip 2 (22 words)  
**Floating card:** `--sketch 2` (floats the real sample: a pencil sketch, then the hero view Archi Studio made)

```text
Lena: a 23-year-old woman, a third-year architecture student. Light-medium skin with a warm undertone, dark brown eyes, straight black hair cut in a chin-length bob with a blunt fringe, round thin black metal glasses, a small silver hoop in each ear, no makeup. She wears an oversized black crewneck sweater with no logo, sleeves pushed up to the elbows. Same face, hair, glasses and outfit as in the reference photo. Lena's voice: low-mid pitch, calm and dry, a little tired, General American accent, deadpan humour, speaks clearly and not too fast.

The laptop: a plain silver laptop with no logo. Its screen always faces away from the camera or is seen only from a steep side angle; never show what is on the screen.

Scene: Lena's small apartment desk by a window at night, a warm desk lamp on, a cutting mat, pencil sketches and trace paper pinned to the wall behind her, a mug of cold coffee. She points up toward the top of the frame, then raises her eyebrows at the lens.

Dialogue, in this order, lips in sync: Lena says to the camera: "Transform redraws your sketch as a proper hero view, in the same family as your plans. Archi Studio A I dot com."

Style: vertical 9:16 smartphone selfie video, filmed on a phone's front camera held at arm's length, small natural hand shake, phone auto-exposure, real light from lamps or windows. A real, lived-in place with a little clutter, not a set. Natural skin texture with pores and small imperfections, nothing airbrushed. Casual, unscripted delivery: tiny pauses, she glances away from the lens for a moment, one small dry smile. One continuous take.

Audio: only the spoken lines, recorded on a phone mic in a room, faint room tone. No music. No subtitles, no captions, no on-screen text, no logos, no watermark.
```

**Instagram caption:**

> Transform ($9.34) makes up to 15 new images from your drawings: a hero view, plans and sections redrawn, diagrams in the same family. archistudioai.com
>
> #architecturestudent #architecturesketch #archistudent

---

## 6. Is that allowed? (skit)

**Angle:** Studio skit the night before jury  
**On-screen text, first 2 seconds:** "11pm in studio, jury at 9"  
**Attach to every clip:** `social/ugc/refs/lena-theo.jpg` (or `lena-front.jpg` + `theo-front.jpg`)  
**Join with:** `social/ugc/make_ad.sh clip1.mp4 clip2.mp4 --tight --screen 2 -o ad-06.mp4`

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
**Floating card:** `--screen 2` (floats the real archistudioai.com page scrolling from upload to finished board)

```text
Lena: a 23-year-old woman, a third-year architecture student. Light-medium skin with a warm undertone, dark brown eyes, straight black hair cut in a chin-length bob with a blunt fringe, round thin black metal glasses, a small silver hoop in each ear, no makeup. She wears an oversized black crewneck sweater with no logo, sleeves pushed up to the elbows. Same face, hair, glasses and outfit as in the reference photo. Lena's voice: low-mid pitch, calm and dry, a little tired, General American accent, deadpan humour, speaks clearly and not too fast. Theo: Lena's studio-mate, a 24-year-old man, also an architecture student. Warm brown skin, short black curly hair, a neat short beard, a rust-orange corduroy overshirt over a white t-shirt. Same face, hair and outfit as in his reference photo. Theo's voice: bright, quick and a little panicky, General American accent.

The laptop: a plain silver laptop with no logo. Its screen always faces away from the camera or is seen only from a steep side angle; never show what is on the screen.

Scene: a university architecture studio late at night, long shared desks with green cutting mats, white foam and card models, rolls of yellow trace paper, desk lamps on, the rest of the studio dark behind her. Lena turns to Theo beside her laptop. Theo leans in, frowning. Lena speaks most of the clip; Theo's line is short.

Dialogue, in this order, lips in sync: Lena says: "A one board and a jury deck. I just check every label." Then Theo says: "Wait, is that allowed?" Then Lena says: "My design. Check your school's rules."

Style: vertical 9:16 phone video, propped up against a desk lamp or held by a friend, slightly off-level, real light, a real lived-in architecture studio or apartment, not a set. Natural skin texture, nothing airbrushed. Casual, overlapping, unscripted feel. One continuous take.

Audio: only the spoken lines, recorded on a phone mic in a room, faint room tone. No music. No subtitles, no captions, no on-screen text, no logos, no watermark.
```

**Instagram caption:**

> It composes your drawings into an A1 board and a jury deck. The design stays yours, and you check every label before you present. archistudioai.com
>
> #architecturestudent #studiolife #juryday

---

## 7. Layout ate my week (selfie)

**Angle:** Hours lost to layout, not design  
**On-screen text, first 2 seconds:** "design: 2 days. layout: 5 days."  
**Attach to every clip:** `social/ugc/refs/lena-front.jpg`  
**Join with:** `social/ugc/make_ad.sh clip1.mp4 clip2.mp4 --tight --screen 2 -o ad-07.mp4`

### Clip 1 (15 words)

```text
Lena: a 23-year-old woman, a third-year architecture student. Light-medium skin with a warm undertone, dark brown eyes, straight black hair cut in a chin-length bob with a blunt fringe, round thin black metal glasses, a small silver hoop in each ear, no makeup. She wears an oversized black crewneck sweater with no logo, sleeves pushed up to the elbows. Same face, hair, glasses and outfit as in the reference photo. Lena's voice: low-mid pitch, calm and dry, a little tired, General American accent, deadpan humour, speaks clearly and not too fast.

The laptop: a plain silver laptop with no logo. Its screen always faces away from the camera or is seen only from a steep side angle; never show what is on the screen.

Scene: Lena's small apartment desk by a window at night, a warm desk lamp on, a cutting mat, pencil sketches and trace paper pinned to the wall behind her, a mug of cold coffee. She rubs her eyes under her glasses, then stares into the lens.

Dialogue, in this order, lips in sync: Lena says to the camera: "I spent more time aligning text boxes this week than designing the actual building. Again."

Style: vertical 9:16 smartphone selfie video, filmed on a phone's front camera held at arm's length, small natural hand shake, phone auto-exposure, real light from lamps or windows. A real, lived-in place with a little clutter, not a set. Natural skin texture with pores and small imperfections, nothing airbrushed. Casual, unscripted delivery: tiny pauses, she glances away from the lens for a moment, one small dry smile. One continuous take.

Audio: only the spoken lines, recorded on a phone mic in a room, faint room tone. No music. No subtitles, no captions, no on-screen text, no logos, no watermark.
```

### Clip 2 (21 words)  
**Floating card:** `--screen 2` (floats the real archistudioai.com page scrolling from upload to finished board)

```text
Lena: a 23-year-old woman, a third-year architecture student. Light-medium skin with a warm undertone, dark brown eyes, straight black hair cut in a chin-length bob with a blunt fringe, round thin black metal glasses, a small silver hoop in each ear, no makeup. She wears an oversized black crewneck sweater with no logo, sleeves pushed up to the elbows. Same face, hair, glasses and outfit as in the reference photo. Lena's voice: low-mid pitch, calm and dry, a little tired, General American accent, deadpan humour, speaks clearly and not too fast.

The laptop: a plain silver laptop with no logo. Its screen always faces away from the camera or is seen only from a steep side angle; never show what is on the screen.

Scene: Lena on a worn couch in soft daylight, a knitted blanket, a closed silver laptop beside her, a mug on the side table. Relaxed on the couch, she points up toward the top of the frame, then pulls the blanket over her knees.

Dialogue, in this order, lips in sync: Lena says to the camera: "Now I upload the drawings, answer a few questions, and the board gets laid out. Archi Studio A I dot com."

Style: vertical 9:16 smartphone selfie video, filmed on a phone's front camera held at arm's length, small natural hand shake, phone auto-exposure, real light from lamps or windows. A real, lived-in place with a little clutter, not a set. Natural skin texture with pores and small imperfections, nothing airbrushed. Casual, unscripted delivery: tiny pauses, she glances away from the lens for a moment, one small dry smile. One continuous take.

Audio: only the spoken lines, recorded on a phone mic in a room, faint room tone. No music. No subtitles, no captions, no on-screen text, no logos, no watermark.
```

**Instagram caption:**

> Spend the hours on the design, not on aligning boxes. Archi Studio lays out the A1 board and jury deck, and you can keep editing in PowerPoint or InDesign. archistudioai.com
>
> #architecturestudent #indesign #archistudent

---

## 8. Model photo on a bedsheet (selfie)

**Angle:** Bad model photos, clean board  
**On-screen text, first 2 seconds:** "my model photos were shot on my bed"  
**Attach to every clip:** `social/ugc/refs/lena-front.jpg`  
**Join with:** `social/ugc/make_ad.sh clip1.mp4 clip2.mp4 --tight --board 2 -o ad-08.mp4`

### Clip 1 (16 words)

```text
Lena: a 23-year-old woman, a third-year architecture student. Light-medium skin with a warm undertone, dark brown eyes, straight black hair cut in a chin-length bob with a blunt fringe, round thin black metal glasses, a small silver hoop in each ear, no makeup. She wears an oversized black crewneck sweater with no logo, sleeves pushed up to the elbows. Same face, hair, glasses and outfit as in the reference photo. Lena's voice: low-mid pitch, calm and dry, a little tired, General American accent, deadpan humour, speaks clearly and not too fast.

The drawings: loose pencil sketches on white paper and yellow trace, grey printed plans and a small white card model. Keep them at an angle or softly out of focus; never zoom in on them and never show readable writing.

Scene: Lena's small apartment desk by a window at night, a warm desk lamp on, a cutting mat, pencil sketches and trace paper pinned to the wall behind her, a mug of cold coffee. She holds a small white card model up to the camera, turning it slowly, deadpan.

Dialogue, in this order, lips in sync: Lena says to the camera: "My model photos were taken on my bedsheet. With my phone flash. At two a.m."

Style: vertical 9:16 smartphone selfie video, filmed on a phone's front camera held at arm's length, small natural hand shake, phone auto-exposure, real light from lamps or windows. A real, lived-in place with a little clutter, not a set. Natural skin texture with pores and small imperfections, nothing airbrushed. Casual, unscripted delivery: tiny pauses, she glances away from the lens for a moment, one small dry smile. One continuous take.

Audio: only the spoken lines, recorded on a phone mic in a room, faint room tone. No music. No subtitles, no captions, no on-screen text, no logos, no watermark.
```

### Clip 2 (21 words)  
**Floating card:** `--board 2` (floats the real sample: loose sheets, then the A1 board Archi Studio made)

```text
Lena: a 23-year-old woman, a third-year architecture student. Light-medium skin with a warm undertone, dark brown eyes, straight black hair cut in a chin-length bob with a blunt fringe, round thin black metal glasses, a small silver hoop in each ear, no makeup. She wears an oversized black crewneck sweater with no logo, sleeves pushed up to the elbows. Same face, hair, glasses and outfit as in the reference photo. Lena's voice: low-mid pitch, calm and dry, a little tired, General American accent, deadpan humour, speaks clearly and not too fast.

The laptop: a plain silver laptop with no logo. Its screen always faces away from the camera or is seen only from a steep side angle; never show what is on the screen.

Scene: Lena's small apartment desk by a window at night, a warm desk lamp on, a cutting mat, pencil sketches and trace paper pinned to the wall behind her, a mug of cold coffee. She sets the model down, points up toward the top of the frame, and nods once.

Dialogue, in this order, lips in sync: Lena says to the camera: "Archi Studio cleans up model photos like that and lines them up on one board. Archi Studio A I dot com."

Style: vertical 9:16 smartphone selfie video, filmed on a phone's front camera held at arm's length, small natural hand shake, phone auto-exposure, real light from lamps or windows. A real, lived-in place with a little clutter, not a set. Natural skin texture with pores and small imperfections, nothing airbrushed. Casual, unscripted delivery: tiny pauses, she glances away from the lens for a moment, one small dry smile. One continuous take.

Audio: only the spoken lines, recorded on a phone mic in a room, faint room tone. No music. No subtitles, no captions, no on-screen text, no logos, no watermark.
```

**Instagram caption:**

> Model photos, plans, sections and sketches cleaned up and lined up on one A1 board, with captions, labels, scale bars and north. archistudioai.com
>
> #architecturemodel #architecturestudent #archistudent

---

## 9. They want slides too (selfie)

**Angle:** The jury deck nobody planned for  
**On-screen text, first 2 seconds:** "nobody said the jury wants slides"  
**Attach to every clip:** `social/ugc/refs/lena-front.jpg`  
**Join with:** `social/ugc/make_ad.sh clip1.mp4 clip2.mp4 --tight --board 2 -o ad-09.mp4`

### Clip 1 (18 words)

```text
Lena: a 23-year-old woman, a third-year architecture student. Light-medium skin with a warm undertone, dark brown eyes, straight black hair cut in a chin-length bob with a blunt fringe, round thin black metal glasses, a small silver hoop in each ear, no makeup. She wears an oversized black crewneck sweater with no logo, sleeves pushed up to the elbows. Same face, hair, glasses and outfit as in the reference photo. Lena's voice: low-mid pitch, calm and dry, a little tired, General American accent, deadpan humour, speaks clearly and not too fast.

Scene: a school corridor in the morning outside a review room, a row of empty chairs, pin-up boards on the wall softly out of focus behind her. She films herself outside the review room, eyes wide, glancing at the door.

Dialogue, in this order, lips in sync: Lena says to the camera: "Nobody told me the jury also wants slides. I had a board. I did not have a deck."

Style: vertical 9:16 smartphone selfie video, filmed on a phone's front camera held at arm's length, small natural hand shake, phone auto-exposure, real light from lamps or windows. A real, lived-in place with a little clutter, not a set. Natural skin texture with pores and small imperfections, nothing airbrushed. Casual, unscripted delivery: tiny pauses, she glances away from the lens for a moment, one small dry smile. One continuous take.

Audio: only the spoken lines, recorded on a phone mic in a room, faint room tone. No music. No subtitles, no captions, no on-screen text, no logos, no watermark.
```

### Clip 2 (22 words)  
**Floating card:** `--board 2` (floats the real sample: loose sheets, then the A1 board Archi Studio made)

```text
Lena: a 23-year-old woman, a third-year architecture student. Light-medium skin with a warm undertone, dark brown eyes, straight black hair cut in a chin-length bob with a blunt fringe, round thin black metal glasses, a small silver hoop in each ear, no makeup. She wears an oversized black crewneck sweater with no logo, sleeves pushed up to the elbows. Same face, hair, glasses and outfit as in the reference photo. Lena's voice: low-mid pitch, calm and dry, a little tired, General American accent, deadpan humour, speaks clearly and not too fast.

The laptop: a plain silver laptop with no logo. Its screen always faces away from the camera or is seen only from a steep side angle; never show what is on the screen.

Scene: a window seat in a busy neighbourhood coffee shop in the morning, daylight, cups and people softly out of focus. Calm at a cafe table, she points up toward the top of the frame, then sips her coffee.

Dialogue, in this order, lips in sync: Lena says to the camera: "It makes both from one set of drawings: an A one board and a jury deck. Archi Studio A I dot com."

Style: vertical 9:16 smartphone selfie video, filmed on a phone's front camera held at arm's length, small natural hand shake, phone auto-exposure, real light from lamps or windows. A real, lived-in place with a little clutter, not a set. Natural skin texture with pores and small imperfections, nothing airbrushed. Casual, unscripted delivery: tiny pauses, she glances away from the lens for a moment, one small dry smile. One continuous take.

Audio: only the spoken lines, recorded on a phone mic in a room, faint room tone. No music. No subtitles, no captions, no on-screen text, no logos, no watermark.
```

**Instagram caption:**

> One A1 board and a matching 10-15 slide jury deck, from the same drawings. PDF, PowerPoint and InDesign files. archistudioai.com
>
> #architecturestudent #jurydeck #archistudent

---

## 10. Why aren't you stressed? (skit)

**Angle:** Price and the free redo  
**On-screen text, first 2 seconds:** "pov: your studio-mate is calm before jury"  
**Attach to every clip:** `social/ugc/refs/lena-theo-kitchen.jpg` (or `lena-front.jpg` + `theo-front.jpg`)  
**Join with:** `social/ugc/make_ad.sh clip1.mp4 clip2.mp4 --tight --screen 2 -o ad-10.mp4`

### Clip 1 (15 words)

```text
Lena: a 23-year-old woman, a third-year architecture student. Light-medium skin with a warm undertone, dark brown eyes, straight black hair cut in a chin-length bob with a blunt fringe, round thin black metal glasses, a small silver hoop in each ear, no makeup. She wears an oversized black crewneck sweater with no logo, sleeves pushed up to the elbows. Same face, hair, glasses and outfit as in the reference photo. Lena's voice: low-mid pitch, calm and dry, a little tired, General American accent, deadpan humour, speaks clearly and not too fast. Theo: Lena's studio-mate, a 24-year-old man, also an architecture student. Warm brown skin, short black curly hair, a neat short beard, a rust-orange corduroy overshirt over a white t-shirt. Same face, hair and outfit as in his reference photo. Theo's voice: bright, quick and a little panicky, General American accent.

Scene: a small shared student kitchen in the evening, warm overhead light, mugs and a cereal box on the counter, a white card model on the table. Theo paces in the kitchen holding a mug. Lena sits at the table with her feet up, calm.

Dialogue, in this order, lips in sync: Theo says: "Why are you not stressed?" Then Lena says: "Board's done. Deck's done. I'm just rehearsing what I'll say."

Style: vertical 9:16 phone video, propped up against a desk lamp or held by a friend, slightly off-level, real light, a real lived-in architecture studio or apartment, not a set. Natural skin texture, nothing airbrushed. Casual, overlapping, unscripted feel. One continuous take.

Audio: only the spoken lines, recorded on a phone mic in a room, faint room tone. No music. No subtitles, no captions, no on-screen text, no logos, no watermark.
```

### Clip 2 (22 words)  
**Floating card:** `--screen 2` (floats the real archistudioai.com page scrolling from upload to finished board)

```text
Lena: a 23-year-old woman, a third-year architecture student. Light-medium skin with a warm undertone, dark brown eyes, straight black hair cut in a chin-length bob with a blunt fringe, round thin black metal glasses, a small silver hoop in each ear, no makeup. She wears an oversized black crewneck sweater with no logo, sleeves pushed up to the elbows. Same face, hair, glasses and outfit as in the reference photo. Lena's voice: low-mid pitch, calm and dry, a little tired, General American accent, deadpan humour, speaks clearly and not too fast. Theo: Lena's studio-mate, a 24-year-old man, also an architecture student. Warm brown skin, short black curly hair, a neat short beard, a rust-orange corduroy overshirt over a white t-shirt. Same face, hair and outfit as in his reference photo. Theo's voice: bright, quick and a little panicky, General American accent.

The laptop: a plain silver laptop with no logo. Its screen always faces away from the camera or is seen only from a steep side angle; never show what is on the screen.

Scene: a small shared student kitchen in the evening, warm overhead light, mugs and a cereal box on the counter, a white card model on the table. Theo sits down across from her. Lena turns her laptop so only he can see the screen. Theo's line is short.

Dialogue, in this order, lips in sync: Theo says: "How much was it?" Then Lena says: "Six forty-nine, paid once. Free redo if it's not jury-ready. Archi Studio A I dot com."

Style: vertical 9:16 phone video, propped up against a desk lamp or held by a friend, slightly off-level, real light, a real lived-in architecture studio or apartment, not a set. Natural skin texture, nothing airbrushed. Casual, overlapping, unscripted feel. One continuous take.

Audio: only the spoken lines, recorded on a phone mic in a room, faint room tone. No music. No subtitles, no captions, no on-screen text, no logos, no watermark.
```

**Instagram caption:**

> From $6.49, paid once, no subscription. Not jury-ready? One free redo or your money back within 7 days. archistudioai.com
>
> #architecturestudent #studiolife #juryday

---

## 10 more hooks to test

Swap one of these in as Lena's line in clip 1 (keep it under 20 words, numbers as words) and reuse the same clip 2. Changing only the hook is the cheapest test there is.

1. "POV: it's midnight, jury is at nine, and your A1 sheet is still a blank artboard."
2. "Every architecture student has this folder: final, final two, final actual."
3. "Things architecture school doesn't teach you: layout eats more hours than design."
4. "If your drawings live in six different folders, this one's for you."
5. "Hot take: you shouldn't need to be good at InDesign to have a clean board."
6. "Rate my jury prep: zero hours of sleep, six loose files, one A one sheet."
7. "Stop redrawing your plan for the fifth time. Do this instead."
8. "This is what loose sheets look like as one A one board."
9. "First-year me spent the whole night before jury aligning text boxes."
10. "The studio is empty, jury is at nine, and I'm weirdly calm."
