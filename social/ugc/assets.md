# Files to upload or use, and when

All paths are from the repo root. Files in `social/ugc/refs/` don't exist yet: you make them once
(`characters.md`, about 15 minutes) and save them there.

## Attach to the video tool

| File | What it is | When to attach |
|---|---|---|
| `social/ugc/refs/lena-front.jpg` | Lena, front, selfie look (you make it) | **Every clip with Lena alone** |
| `social/ugc/refs/lena-theo.jpg` | Lena and Theo together in the studio (you make it) | The skit (ad 9) |
| `social/ugc/refs/lena-desk.jpg` | Lena at her desk, laptop facing away (optional) | Start frame when the face drifts or a screen shows |

Nothing else goes into the video tool. No board, drawing or screenshot is ever attached: the model would try to
redraw it and get it wrong. The real board goes on top afterwards, with `make_ad.sh`.

## Used when joining clips (`make_ad.sh` adds these for you)

| File | What it is | Flag |
|---|---|---|
| `social/ugc/assets/end-card.mp4` (from `end-card.png`) | 2.5 s close: logo, Archi Studio, "Messy drawings. Jury-ready board.", archistudioai.com, "A1 board + jury deck from $6.49 · Pay once · free redo or money back", "Characters are fictional · video made with AI" | always (`--no-end` to leave off) |
| `social/ugc/assets/board-before.png` → `board-after.png` | The real Law Garden sample: five of the student's loose sheets, then the A1 board Archi Studio made. Labelled "Real sample… shared with permission" | `card:board`, `--split N:board` (or the older float, `--board N`) |
| `social/ugc/assets/sketch-before.png` → `sketch-after.png` | The same sample: the student's pencil entrance view, then the hero view Archi Studio made | `card:sketch`, `--split N:sketch` (or `--sketch N`) |
| `social/ugc/assets/screen-card.mp4` (from `site-home.jpg`) | 3.5 s of the live home page at phone width, scrolling from "Drop your sheets here · pay once, from $6.49" to "After · your A1 board" | `card:screen`, `--split N:screen` (or `--screen N`) |

All of them are rebuilt by `social/ugc/build_cards.sh` from `cards/*.html`, the site's own images in `sample/`
(only ones listed in `social/images.json`) and a fresh screenshot of the site. Re-run it whenever the home page,
the prices or the brand change.

## Brand files (for a profile picture, Canva or a static ad)

| File | What it is |
|---|---|
| `~/FindGreatArchitecture/archistudio-social/brand/profile-1080.png` | Logo mark, 1080 px (coral square, ink ✦) |
| `~/FindGreatArchitecture/archistudio-social/brand/cover-fb.png` | Facebook cover |
| `~/FindGreatArchitecture/archistudio-social/brand/og.jpg`, `og.jpg` (repo root) | Link preview image |
| `social/slides.css` | Brand colours and fonts: paper `#FFF6EA`, ink `#1B1A17`, coral `#FF5A36`, lime `#CFF25A`, sun `#FFD84D`; Bricolage Grotesque, DM Sans, JetBrains Mono |
| `sample/` | The Law Garden sample (before: `sample/raw/`, after: `sample/board/`, `sample/deck/`, `sample/thumbs/board.jpg`). Use only what `social/images.json` lists |

## Not to use

- **`video/archi-studio-walkthrough.mp4`** (the 3-minute walkthrough on the home page). It still shows the old
  "Studio FGA" name, the old prices ($11 / $16) and a "free preview", which no longer exists. Don't cut clips from
  it until it's re-recorded.
- **The "From our previous customers" quote on the home page.** `seo/facts.md` says no reviews exist, so ads don't
  quote any customer until that's settled.
- The famous-building test boards (`sample/gallery/k1–k3`): they need photo credits in the caption, so they're
  left out of the cards.
- Your own face next to Lena in the same ad: it mixes a real founder with a fictional character and reads as a fake
  testimonial. Founder-led videos are a separate (good) format.
- Any paying student's work. Only the Law Garden sample, which the student agreed to share.
