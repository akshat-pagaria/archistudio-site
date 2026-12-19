# Character sheets and reference photos

One recurring face, **Lena**, carries the account. **Theo**, her studio-mate, appears only in skits. Both are
fictional. They are never presented as real customers (see `README.md`, "Rules").

You make each person's reference photos **once**, with Nano Banana (Create image) in Gemini, pick the best, and save
them in `social/ugc/refs/` with the exact file names below. Every video after that gets `lena-front.jpg` attached
(skits: `lena-theo.jpg`). That one photo, plus the word-for-word description in every prompt, is what keeps her the
same person.

The descriptions here match `build_kit.py` (the source for every prompt). If you change a look, change it there
and run `python3 social/ugc/build_kit.py`.

---

## Lena (the recurring face)

| | |
|---|---|
| **Who** | 23, third-year architecture student. Lives in a small apartment, half-lives in the studio. Global and placeless on purpose: no country, no school named |
| **Face** | Light-medium skin with a warm undertone, dark brown eyes, no makeup |
| **Hair** | Straight black chin-length bob with a blunt fringe |
| **Always wears** | Round thin black metal glasses. Oversized black crewneck sweater, no logo, sleeves pushed up. A small silver hoop in each ear |
| **Voice** | Low-mid, calm and dry, a little tired. General American accent. Deadpan; speaks clearly, not fast |
| **Places** | The studio at night (cutting mats, card models, trace paper), her apartment desk, her floor covered in sheets, the corridor outside the review room, a campus path with a drawing tube, a café |
| **Personality** | Has survived many juries. Unimpressed by panic, quietly smug about being done early. Never salesy |

### Photo 1: `refs/lena-sheet.png` (character sheet)

In Gemini: new chat → **Create image** (Nano Banana) → paste:

```text
A photorealistic character reference sheet of one woman, four views side by side on a plain light-grey studio
background, evenly lit, same person in every view: front face close-up, three-quarter view, side profile, and
full body standing. She is a 23-year-old architecture student: light-medium skin with a warm undertone, dark brown
eyes, straight black hair cut in a chin-length bob with a blunt fringe, round thin black metal glasses, a small
silver hoop in each ear, no makeup. She wears an oversized black crewneck sweater with no logo, sleeves pushed up
to the elbows, black straight-leg trousers and worn white sneakers. Natural skin texture with pores, not
airbrushed, a calm, slightly tired, dry expression. Shot on a 50mm lens, true-to-life colour. No text, no labels,
no watermark.
```

Generate 3–4 times. Pick the one that looks most like a real person you could meet in a studio, not a model.

### Photo 2: `refs/lena-front.jpg` (the one you attach to every video)

Same chat, attach the sheet you picked, then paste:

```text
Using the woman from this reference sheet (same face, hair, fringe, round glasses, earrings and black sweater),
make a vertical 9:16 photo that looks like a frame from her own phone selfie video: she holds the phone at arm's
length, looking straight into the front camera, mid-sentence with a small dry smile, in a university architecture
studio late at night, a desk lamp on, white card models, a green cutting mat and rolls of yellow trace paper behind
her slightly out of focus. Phone front-camera look: slight wide-angle, a little grain, natural skin texture,
nothing airbrushed, only small reflections in her glasses. No text, no watermark.
```

This is the most important file in the kit. Check: eyes look normal behind the glasses, teeth look normal, hands
have five fingers, the sweater has no logo, nothing in the background is readable text. Re-roll until it's right.

### Photo 3: `refs/lena-desk.jpg` (optional, for start frames)

Attach `lena-front.jpg`, then paste:

```text
Same woman as in this photo, same glasses, hair and black sweater, sitting at a small apartment desk by a window
at night, a warm desk lamp on, a silver laptop beside her with its screen facing away from the camera, pencil
sketches and yellow trace paper pinned to the wall behind her, softly out of focus. Vertical 9:16 phone selfie
look, natural skin texture, real lived-in room. No readable text anywhere, no watermark.
```

Use it as the **start frame** for a clip when a plain reference keeps giving you a wrong face or a readable
laptop screen (see `veo-prompt-template.md`, method B).

---

## Theo (skits only)

| | |
|---|---|
| **Who** | 24, Lena's studio-mate, also an architecture student. Always one all-nighter behind |
| **Look** | Warm brown skin, short black curly hair, a neat short beard, a rust-orange corduroy overshirt over a white t-shirt |
| **Voice** | Bright, quick and a little panicky. General American accent |
| **Role** | Sets Lena up with one short line per clip. Lena does most of the talking: two people talking is where AI video fails most (the wrong mouth moves, a voice changes), and short lines keep it reliable |

### Photo 4: `refs/theo-sheet.png`

```text
A photorealistic character reference sheet of one man, four views side by side on a plain light-grey studio
background, evenly lit, same person in every view: front face close-up, three-quarter view, side profile, and full
body standing. He is a 24-year-old architecture student: warm brown skin, short black curly hair, a neat short
beard, dark brown eyes, a rust-orange corduroy overshirt over a white t-shirt, dark jeans and canvas sneakers.
Natural skin texture, not airbrushed, an easy-going but slightly stressed half smile. Shot on a 50mm lens,
true-to-life colour. No text, no labels, no watermark.
```

### Photo 5: `refs/theo-front.jpg`

Attach the sheet you picked:

```text
Using the man from this reference sheet (same face, hair, beard and rust-orange overshirt), make a vertical 9:16
photo of him standing in a university architecture studio late at night, under a desk lamp, holding a half-cut
white card model, looking at the camera with wide, panicked eyes. Looks like a frame from a friend's phone video:
slight grain, natural skin texture. No text, no watermark.
```

---

## Lena and Theo together: `refs/lena-theo.jpg` (attach this for skits)

ReadOnKindle learned that one photo of both people works better than two separate portraits: both faces came out
right and each person said only their own line. Attach `lena-front.jpg` and `theo-front.jpg`:

```text
The woman from the first photo and the man from the second photo, same faces and outfits (her round glasses,
black bob and black sweater; his curly hair, beard and rust-orange overshirt), in a university architecture studio
late at night. She sits calmly at a desk next to a silver laptop whose screen faces away from the camera; he stands
beside her holding a half-cut white card model, looking stressed. Desk lamps, green cutting mats and yellow trace
paper around them. Vertical 9:16, looks like a frame from a phone propped against a desk lamp. Natural skin
texture, real lived-in studio. No readable text anywhere, no watermark.
```

For kitchen skits (ad 10), make a second one, `refs/lena-theo-kitchen.jpg`, with the same prompt but "in a small
shared student kitchen in the evening, warm overhead light; she sits at the table with her feet up, he holds a mug".

---

## Keep them the same

- **Never** describe Lena in your own words in a video prompt. Use the block from `ads.md` or the Skill.
- Same outfit every time. A new outfit is a new risk; if you want variety, change the place, not her.
- If a video gives her a different face (or loses the glasses), don't keep that clip "because it's good". One
  off-model ad breaks the feeling that she's a real person with a real account.
- Once you have 3–4 clips you love, take a still from the best one and add it as `refs/lena-video.jpg`. A frame from
  a real clip is often a better reference than the original image.
