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

## First real Reel

Not made yet. No image or video was generated for this kit (the owner makes them in their own Gemini plan). The
first one to make is **Reel 2, "The model took three weeks"** (a silent studio moment, the easiest to get right),
after `refs/lena-front.jpg` exists. Put the finished file and a note here, the way ReadOnKindle's
`docs/ugc/samples/README.md` does: which tool and account, how many takes, and anything that went wrong.
