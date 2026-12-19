# UGC-style Reels with Gemini: the Archi Studio kit

Built 19 Dec 2026, modelled on the ReadOnKindle kit (which made 5 finished ads the same day). A repeatable way
to make 15–20 second, phone-shot-looking Instagram Reels for Archi Studio with the Gemini plan you already pay for
(Create video, Nano Banana images, Flow), with one fictional recurring face, **Lena**, a tired third-year
architecture student.

**After the one-time setup, one ad =** ask the Skill in Gemini "Write me one Archi Studio ad: jury tomorrow,
studio at night" (or take one from `ads.md`) → paste two prompts into Gemini Create video with Lena's photo
attached → `make_ad.sh` joins them, floats the **real** sample board over clip 2 and adds the end card → post with
the AI label on. Checklist: `checklist.md`.

## What's in here

| File | What it's for |
|---|---|
| `checklist.md` | **Make one ad**, step by step |
| `ads.md` | **10 ready ads**: hook, lines, two paste-ready clip prompts each, the join command, caption. Plus 10 extra hooks |
| `skill/archistudio-ugc/SKILL.md` | The **Gemini Skill** ("ad director") that writes new ads from a few words |
| `characters.md` | Character sheets for Lena and Theo, and the Nano Banana prompts for their reference photos |
| `veo-prompt-template.md` | The prompt layout, three ways to run it (Gemini app, start frame, Flow), fixes for bad takes |
| `assets.md` | Every file to upload or use, and when |
| `make_ad.sh` | Joins clips into a 1080×1920 Reel; floats a real card over a clip (`--board`, `--sketch`, `--screen`); adds the end card |
| `build_kit.py` | Source of truth for the character, style and product text. Regenerates `ads.md` and the Skill |
| `build_cards.sh` | Rebuilds the end card and floating cards from the real site and sample (`cards/*.html`) |
| `assets/` | End card, the three floating cards, a phone-width shot of the live home page |
| `refs/` | Lena's and Theo's reference photos go here (you make them once; nothing there yet) |
| `samples/` | `layout-preview.jpg`: how a joined ad is laid out (with placeholder clips). Finished ads go here too |

`/social/` is kept out of search (`robots.txt`), but files in this repo are public on GitHub and on the site, as
the carousel bot's are. Nothing secret goes in here.

## Decisions (19 Dec 2026, for the owner to confirm)

| Choice | Decision | Why |
|---|---|---|
| Format | **Mostly Lena alone, filming a selfie** (8 of the 10 ads); 2 skits with her studio-mate Theo | One person talking to a phone looks most real in AI video. ReadOnKindle's skits worked, but only with one short line for the second person |
| Cast | **One recurring face**: Lena, 23, third-year architecture student. Black bob with a fringe, round glasses, black sweater | Reads as "architecture student" in half a second (the all-black studio uniform), and one face is far easier to keep the same |
| Length | **15–20 s**: two ~8 s clips + 2.5 s end card | One Gemini clip is ~8–10 s. Clip 1 = hook + problem, clip 2 = the calm after + call to action |
| Product proof | **A real card floats over clip 2**: the Law Garden sample (loose sheets → A1 board, or sketch → hero view), or the live home page scrolling | AI video can't draw a real board or screen; it invents garbled drawings and text. The card is the one true thing in the ad, and it says "Real sample… shared with permission" |
| Whose work | **Lena never says the sample is hers.** While the card is up she says what Archi Studio does | The sample is a real student's project. Claiming it for a fictional character would be a lie |
| AI disclosure | **Instagram's AI label on, always**, and the end card says "Characters are fictional · video made with AI". Characters never claim to be real customers | Instagram keeps undisclosed realistic AI out of recommendations since Dec 2026; Meta labels AI-made people in ads anyway. The end-card line is extra; drop it from `cards/end-card.html` if you don't want it |
| Tone | **Dry, deadpan, tired student.** No marketing words | Native-looking UGC; matches how architecture students talk about juries |
| Voice | English, General American accent, voice made with the video | The audience is global and mostly Western; no separate voice tool needed |
| Hook | **The pain, not a discount**: jury tomorrow, six loose files, layout eating the week | Archi Studio has no free tier (ReadOnKindle's hook was its 30 free pages). The true strong points are speed (about 5–7 minutes), the board + deck pair, and the free redo |
| Call to action | Spoken: "Archi Studio A I dot com". End card: "A1 board + jury deck from $6.49 · Pay once · free redo or money back" | Spelled out so the voice says the site right. Every claim is in `seo/facts.md` |
| Honesty angle | **The design stays the student's.** Ad 3: "I designed the building. Archi Studio just laid out my drawings." Ad 6: "My design. Check your school's rules" | It's true, it answers the first objection a tutor or student will have, and it's what `facts.md` asks for |
| Cadence (suggested) | 3 ads a week for 3 weeks, then keep the hooks that hold viewers | Enough to learn which angles work without burning daily limits |
| Money | **Nothing extra.** Gemini plan only; the scripts run on your Mac | No paid tools, no API |

## One-time setup (about 30 minutes)

1. **Reference photos.** In Gemini (Create image / Nano Banana), use the prompts in `characters.md` to make
   `lena-sheet.png` and `lena-front.jpg`, and for the skits `theo-front.jpg` and `lena-theo.jpg`. Save them in
   `social/ugc/refs/` with those exact names. `lena-front.jpg` is the most important file in the kit.
2. **The Skill.** In Gemini: Customize → Skills → Create → Upload → `skill/archistudio-ugc/SKILL.md` → Create.
   (ReadOnKindle's went on the college account, where images and text work.) To use it, write a plain request in a
   new chat: "Write me one Archi Studio ad: jury tomorrow, selfie, studio at night". Gemini picks the skill by itself.
   Skills can't make videos, so you paste its prompts into a chat with **Create video** on the personal account.
   After changing `build_kit.py`, run it and upload the Skill again.
3. **Test one ad.** Ad 1 in `ads.md`. If Lena's face drifts between clips, switch to the start-frame method in
   `veo-prompt-template.md`.
4. **ffmpeg** for `make_ad.sh`: already installed on this Mac. The cards in `assets/` are already built.

**Which Google account.** Make videos on the **personal** account (Gemini Plus: Create video, and Flow with monthly
credits). The college account has Create video and Flow switched off by the school; its Gemini can still make
images, run the Skill and transcribe clips to check the words.

## Rules

- Lena and Theo are fictional. No line ever claims they're real customers; no "honest review", "not sponsored",
  ratings or testimonials.
- Only claim what `seo/facts.md` says (the product list at the top of the Skill). No free trial or free preview,
  no subscription, no other sheet sizes, no plugins, no printing, no user numbers, no reviews, no "it designs for you".
- The design is always the student's. Archi Studio composes and redraws their drawings.
- Only the real Law Garden sample and the real site appear as product proof, always labelled as a sample.
  Never a paying student's work. The famous-building test boards need photo credits, so the cards leave them out.
- AI label on every post. No real people, schools, tutors or famous buildings in the lines.
- Don't put your own face in the same ad as Lena. Founder videos are a separate format.
- Free only: everything here runs on the Gemini plan you already pay for. Ask before anything paid.
- No India-first wording; prices in US dollars.

## What ReadOnKindle's first five ads taught (19 Dec 2026)

- **One take per clip was usually enough** with the reference photo attached and the word-for-word blocks.
- **Daily limit:** the Plus plan stopped after 8 Gemini videos in a day. Flow has the same model on credits
  (about 30 credits for a 10 s 720p clip, from 50 free daily plus 200 monthly on Plus).
- **Clips come out ~10 s, 720×1280, with a second of silence at the start.** `--tight` cuts it.
- **Spell out anything that must be read right.** A cover title came out misspelled until the prompt said "spelled
  exactly like that". Here the video shows no text at all, and the card carries the real board.
- **"I encountered an error"**: start a fresh chat and describe the scene without "the previous video".
- **Skits:** attach one photo of both people (`lena-theo.jpg`), not two portraits; both faces then come out right
  and each person says only their own line.
- **Gemini's small sparkle watermark** sits bottom-right, under Instagram's buttons. Leave it; the post is labelled.
- **Check the words** by asking Gemini to transcribe each clip before you join them.

The research behind the format (what makes AI UGC look fake or real, captions, keeping a face the same, Meta's AI
labels), with sources, is in ReadOnKindle's kit: `reading-to-kindle/docs/ugc/README.md`, "What the research says".
