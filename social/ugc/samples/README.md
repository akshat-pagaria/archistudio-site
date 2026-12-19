# Sample ads

## layout-preview.jpg (19 Dec 2026)

How `make_ad.sh` lays out an ad, made with two **placeholder** clips (grey cards saying "your Gemini clip of Lena
goes here"), not real Gemini video. Each row is one ad, left to right: clip 1, then clip 2 with its floating card,
then the end card.

- Row 1, `--tight --board 2`: the five loose sample sheets, then the A1 board.
- Row 2, `--tight --sketch 2`: the pencil sketch, then the hero view.
- Row 3, `--tight --screen 2`: the live home page scrolling from "Drop your sheets here" to the finished board.

Checked: 1080×1920, 30 fps, H.264 + AAC; about 17.5 s with two 9 s clips after `--tight`; the cards fade in at
0.5 s and are gone by 4.5 s; the end card is 2.5 s.

## First real ad

Not made yet. No image or video was generated for this kit (the owner makes them in their own Gemini plan). The
first one to make is **ad 1, "Jury at nine"**, from `../ads.md`, after `refs/lena-front.jpg` exists. Put the
finished file and a note here, the way ReadOnKindle's `docs/ugc/samples/README.md` does: which tool and account,
how many takes, what the transcript said, and anything that went wrong.
