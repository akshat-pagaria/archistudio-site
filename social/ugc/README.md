# UGC-style Reels with Gemini: the Archi Studio kit

Built 19 Dec 2026, modelled on the ReadOnKindle kit and rebuilt the same day around **research on what the
most-viewed architecture creators on Instagram actually post** (`research.md`). A repeatable way to make 10–20
second Reels for Archi Studio with the Gemini plan you already pay for (Create video, Nano Banana images, Flow),
with one fictional recurring face, **Lena**, a tired third-year architecture student.

**After the one-time setup, one Reel =** take one from `ads.md` (or ask the Skill in Gemini "Write me one Archi
Studio reel: model photos at 2am") → paste its prompt(s) into Gemini Create video with Lena's photo attached →
`make_ad.sh` adds the **real** board or site (split screen or full-screen card) and the end card → add the
on-screen text and a sound in Instagram → post with the AI label on. Checklist: `checklist.md`.

## What the research said, in four lines

1. Accounts that look like **a person** get 10–40× the views of accounts that look like **a product**
   (student creators: median 75–80K views a Reel; AI-render products mnml.ai and Rendair: 1.7–5.8K).
2. The top student Reels are **one line of on-screen text over a silent studio moment** (1.1M, 1.6M, 736K views).
3. The top product-style Reels are a **split screen**: the real result on top, a person explaining below.
4. Nobody opens with the brand or a price; the useful part sits in the caption, and people **share** them.

## What's in here

| File | What it's for |
|---|---|
| `research.md` | **What works**, with the numbers and links to the Reels studied |
| `checklist.md` | **Make one Reel**, step by step |
| `ads.md` | **10 ready Reels** in four formats: prompts, on-screen text, join command, caption. Plus 10 extra hooks |
| `skill/archistudio-ugc/SKILL.md` | The **Gemini Skill** that writes new Reels from a few words |
| `characters.md` | Character sheets for Lena and Theo, and the Nano Banana prompts for their reference photos |
| `veo-prompt-template.md` | The prompt layout (silent and talking), three ways to run it, fixes for bad takes |
| `assets.md` | Every file to upload or use, and when |
| `make_ad.sh` | Joins clips and real cards into a 1080×1920 Reel: split screen (`--split 2:board`), full-screen cards (`card:board`), end card |
| `build_kit.py` | Source of truth for the character, style and product text. Regenerates `ads.md` and the Skill |
| `build_cards.sh` | Rebuilds the end card and the real cards from the live site and the sample (`cards/*.html`) |
| `assets/` | End card, the board / sketch / site cards, a phone-width shot of the live home page |
| `refs/` | Lena's and Theo's reference photos go here (you make them once; nothing there yet) |
| `samples/` | `layout-preview.jpg`: how each format is laid out (with placeholder clips). Finished Reels go here too |

`/social/` is kept out of search (`robots.txt`), but files in this repo are public on GitHub and on the site, as
the carousel bot's are. Nothing secret goes in here.

## Decisions (19 Dec 2026)

**Owner's choice, 19 Dec:** Lena as the face, dry and deadpan tone. The other rows are proposals until you say otherwise.

| Choice | Decision | Why |
|---|---|---|
| Formats | **4 studio moments, 3 split screens, 2 selfie stories, 1 skit** | Studio moments are the most-viewed student format and need no lip-sync (where AI video fails most). Split screens are the format that shows a product and still performs |
| Jabs | **2 of 10 Reels sell nothing** in the video; the caption gives a useful list from our guides | The top student creators mostly post value, not pitches; jabs build the account that the sales Reels need |
| Cast | **Chosen by the owner:** one recurring face, Lena, 23, third-year architecture student. Black bob with a fringe, round glasses, black sweater. Theo, her studio-mate, for skits | Reads as "architecture student" in half a second. One face is far easier to keep the same, and a person beats a product |
| Length | **10–20 s**: one or two ~8–10 s clips, a 4.5 s card if the Reel sells, a 2.5 s end card | One Gemini clip is ~8–10 s |
| Product proof | **The real thing, never AI-drawn**: the Law Garden sample (sheets → A1 board, sketch → hero view) or the live site, as a split screen or a full-screen card | AI can't draw a real board or screen. The card says "Real sample… shared with permission" |
| Whose work | **Lena never says the sample is hers.** While a board card is up, the words describe what Archi Studio does | The sample is a real student's project |
| On-screen text | **Added in Instagram**, big, lower case, in the upper third | Native text looks like a creator, not an ad; the hook is the text in studio moments |
| Sound | Talking clips: the voice. Studio moments: a trending sound added in Instagram | That's what the top Reels do |
| AI disclosure | **Instagram's AI label on, always**, and the end card says "Characters are fictional · video made with AI". Characters never claim to be real customers | Instagram keeps undisclosed realistic AI out of recommendations since Dec 2026. The end-card line is extra; drop it from `cards/end-card.html` if you don't want it |
| Tone | **Chosen by the owner: dry, deadpan, tired student.** No marketing words | Matches how the top student creators talk |
| Voice | English, General American accent, made with the video | Global, mostly Western audience |
| Call to action | **"Link in bio: archistudioai.com"** in the caption; spoken "Archi Studio A I dot com" in some talking clips. Every caption also has a **"Comment BOARD and we'll send you the link"** version | Comment-for-the-link is the strongest call to action in this niche (Show It Better: ~1,900 comments a Reel), but you'd have to answer the DMs, so it's off until you say yes |
| Honesty angle | **The design stays the student's.** "I designed the building. Archi Studio just laid out my drawings." "My design. Check your school's rules." | True, and it answers the first objection |
| Cadence (suggested) | 3 Reels a week for 3 weeks (about 2 selling, 1 jab), then keep the hooks that get shares | Enough to learn without burning daily limits |
| Money | **Nothing extra.** Gemini plan only; the scripts run on your Mac | No paid tools, no API |

## One-time setup (about 30 minutes)

1. **Reference photos.** In Gemini (Create image / Nano Banana), use the prompts in `characters.md` to make
   `lena-sheet.png` and `lena-front.jpg`, and for the skit `theo-front.jpg` and `lena-theo.jpg`. Save them in
   `social/ugc/refs/` with those exact names. `lena-front.jpg` is the most important file in the kit.
2. **The Skill.** In Gemini: Customize → Skills → Create → Upload → `skill/archistudio-ugc/SKILL.md` → Create.
   To use it, write a plain request in a new chat: "Write me one Archi Studio reel: model photos at 2am". Gemini
   picks the skill by itself. Skills can't make videos, so you paste its prompts into a chat with **Create video**
   on the personal account. After changing `build_kit.py`, run it and upload the Skill again.
3. **Test one Reel.** Start with ad 2 (a silent studio moment: the easiest to get right). If Lena's face drifts,
   switch to the start-frame method in `veo-prompt-template.md`.
4. **ffmpeg** for `make_ad.sh`: already installed on this Mac. The cards in `assets/` are already built.

**Which Google account (owner's rule, 19 Dec).** Make images, run the Skill and check words on the **XLRI college
account**. The school has Create video and Flow switched off there, so videos are made in **Google Flow on the
personal account** (monthly credits: 24 for an 8 s 720p clip, 8 at 360p). How the first two went: `samples/README.md`.

## Rules

- Lena and Theo are fictional. No line ever claims they're real customers; no "honest review", "not sponsored",
  ratings or testimonials.
- Only claim what `seo/facts.md` says (the product list at the top of the Skill). No free trial or free preview,
  no subscription, no other sheet sizes, no plugins, no printing, no user numbers, no reviews, no "it designs for you".
- The design is always the student's. Archi Studio composes and redraws their drawings.
- Only the real Law Garden sample and the real site appear as product proof, always labelled as a sample.
  Never a paying student's work. The famous-building test boards need photo credits, so the cards leave them out.
- AI label on every post. No real people, schools, tutors or famous buildings in the lines.
- Don't put your own face in the same Reel as Lena. Founder videos are a separate format (and, per the research,
  a strong one: see `research.md`, "Two ideas outside this kit").
- Free only: everything here runs on the Gemini plan you already pay for. Ask before anything paid.
- No India-first wording; prices in US dollars.

## What ReadOnKindle's first five ads taught (19 Dec 2026)

- **One take per clip was usually enough** with the reference photo attached and the word-for-word blocks.
- **Daily limit:** the Plus plan stopped after 8 Gemini videos in a day. Flow has the same model on credits
  (about 30 credits for a 10 s 720p clip, from 50 free daily plus 200 monthly on Plus).
- **Clips come out ~10 s, 720×1280, with a second of silence at the start.** `--tight` cuts it on talking clips.
- **"I encountered an error"**: start a fresh chat and describe the scene without "the previous video".
- **Skits:** attach one photo of both people (`lena-theo.jpg`), not two portraits; both faces then come out right
  and each person says only their own line.
- **Gemini's small sparkle watermark** sits bottom-right, under Instagram's buttons. Leave it; the post is labelled.
- **Check the words** by asking Gemini to transcribe each talking clip before you join them.

The research on AI UGC in general (what looks fake or real, captions, keeping a face the same, Meta's AI labels),
with sources, is in ReadOnKindle's kit: `reading-to-kindle/docs/ugc/README.md`, "What the research says".
