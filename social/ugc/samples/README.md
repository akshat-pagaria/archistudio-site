# Sample Reels

## layout-preview.jpg (19 Dec 2026)

How `make_ad.sh` lays out each format, made with **placeholder** clips (grey cards saying "Clip 1 / Clip 2"),
not real Gemini video. Left to right in each row:

- Row 1, **studio moment** (`clip1.mp4 card:board`): the silent clip, then the real sample full screen (loose
  sheets, then the A1 board), then the end card.
- Row 2, **split screen** (`clip1.mp4 --tight --split 1:sketch`): the real sample sketch, then the hero view, in
  the top half; Lena talks in the bottom half; then the end card.
- Row 3, **selfie story** (`clip1.mp4 clip2.mp4 --tight --split 2:board`): clip 1 full screen, clip 2 as a split
  screen with the board on top, then the end card.

Checked: 1080×1920, 30 fps, H.264 + AAC; full-screen cards are 4.5 s, the end card 2.5 s; in a split screen the
card stays up for the whole clip, and the "after" image fades in at 2.3 s.

## First two real Reels (19 Dec 2026)

`reel-02-preview.mp4` (15 s) and `reel-05-preview.mp4` (9.5 s): **previews with the on-screen text burned in**, so you
can see the finished look. To post, use the clean versions in `~/Desktop/archistudio-reels/` and add the text in
Instagram. Nothing was posted.

How they were made (all free, inside the plans you already have):

1. **Lena's photo**: Gemini **Create image** (Nano Banana) on the **XLRI college account**, one take, 9:16. Saved as
   `refs/lena-model.jpg` (gluing a card model at night). The college account has no Create video and no Flow
   ("you do not have access to Flow": the school turned them off).
2. **Video**: **Google Flow on the personal account** (flow.google.com), new project, Flow agent switched **off**,
   Video, Omni 1.2 Flash, 9:16, 8 s, x1.
   - Reel 2: **Frames** mode, `lena-model.jpg` as the **start frame**, the Reel 2 prompt. 720p = **24 credits**.
     One take: she glues, sits back, smiles. Silent, as asked.
   - Reel 5: **Ingredients** mode, `lena-model.jpg` as the reference, the Reel 5 prompt. 360p = **8 credits**
     (only 16 credits were left). One take: same face, points up, speaks, face in the upper half.
   - Download: open the clip → download icon → the "original size" option (the bigger "upscaled" ones may cost).
3. **Join**: `make_ad.sh r2.mp4 card:board` and `make_ad.sh r5.mp4 --tight --split 1:sketch`.

Things learned:

- Flow had **40 credits** left this month (resets 19 Jan). A 720p 8 s clip is 24, a 360p clip 8, so with the
  monthly 250 you get about 10 clips at 720p. The Gemini app's own Create video was greyed out on the personal
  account that day (daily limit already used by ReadOnKindle).
- A start frame from Nano Banana gives the most control: the first frame is exactly the photo you picked.
- 360p is fine for the bottom half of a split screen; use 720p for full-screen clips.
- Check the words of a talking clip before posting (ask Gemini to transcribe it, or just listen).
