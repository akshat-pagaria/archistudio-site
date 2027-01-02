# Founder Reels (version 3, 27 Dec 2026)

The owner on version 2: "the videos seem fine, but you've completely blurred my screen... what is the point of me being
there?" They asked for the screen to stay empty and visible, with the graphics on the keyboard and above the screen.

- **Screen:** sharp, steadied, and always clear of graphics. `founder_shot.py` finds the laptop screen in every frame, takes
  the hand-shake out and slides the picture so the screen sits in the middle zone.
- **Above it:** a two-line headline for each point. **On the keyboard:** captions, then one card or row of cards.
- **Colour:** the clips are HDR. They are now converted properly, so lime, coral and the owner's hand look right.
- **Hidden:** only the bookmarks bar and the pop-ups in the screen's top right corner (one names an account).
- **Seen on screen:** the site's own "From our previous customers" section, because the owner scrolls to it as they speak.
  Our graphics still make no customer claim; they show the Law Garden sample with its label.
- Files: `~/Desktop/archistudio-reels/founder-v3/`. Voice, lengths, facts and sounds are the same as version 2.
- For the next filming: turn off notifications, use a clean browser window, light mode (the site is light only now), a brighter
  room, and hold still for two seconds on each screen.

---

## Version 2 (27 Dec 2026), replaced

The first cuts (a split screen: product picture on top, footage below) were turned down by the owner on 27 Dec 2026:
"looking like a shabby job". Version 2 keeps the owner's own voice and changes everything you see:

- **Backdrop:** the owner's footage fills the screen, blurred and warmed. It still moves, and the browser bar, bookmarks and
  pop-ups can no longer be read.
- **Cards on top:** cream cards, ink outlines, hard shadows, lime, coral and sun (the site's Highlighter look), in Bricolage
  Grotesque and DM Sans. One point per beat, each card springing in on the word that names it.
- **Made from the product's own things:** the night-before to-do list, the site's drop box, the sample's real sheets flying
  into it, the real A1 board springing out, the list ticked off.
- **Captions:** the owner's words, word by word, the word being said in lime. No text sits on a picture.
- **Voice:** same fact-checked lines as before, with pauses of a third of a second or more taken out (board 1.4 s, portfolio
  2.5 s, including one "uh").
- **Sounds:** three very quiet ones made in `founder.py` (pop, tick, chime). No music: add a trending sound in Instagram.

| Reel | File (`~/Desktop/archistudio-reels/founder-v2/`) | Length | Beats |
|---|---|---|---|
| Board | `founder-board.mp4` | 22.7 s | hook + to-do list, product card, sheets in and board out, list ticked off, sample work, end card |
| Board, short | `founder-board-short.mp4` | 11.6 s | hook + to-do list, sheets in and board out, end card |
| Portfolio | `founder-portfolio.mp4` | 25.4 s | ten loose PDFs, one book, where it goes, product card, files in and price, the book out, end card |

How it is made: `founder.py` cuts the voice and writes the timing; `reel-studio/` (Remotion) draws the pictures. See
`reel-studio/README.md`. Left out on purpose: the customer quotes shown on the site (the facts file says no reviews may be
claimed), the portfolio demo pages (other people's CC BY projects) and every "editable / PowerPoint / InDesign" line in the
portfolio clip (that tool gives PDFs only).

---

Below: the notes from version 1 (research, what was cut from the clips and why, posting captions, filming tips). The
split-screen layout they describe is no longer used.

# Founder Reels: the owner's own clips, cut for Reels (27 Dec 2026)

The owner filmed two one-minute clips on a phone: the laptop screen, a hand pointing, and their own voice explaining
the AI Board Generator and the AI Portfolio Generator. `founder.py` cuts them into short split-screen Reels.

| File (in `~/Desktop/archistudio-reels/founder/`) | Length | First line on screen |
|---|---|---|
| `founder-board.mp4` | 24 s | I'm an architect. I built this for the night before your jury. |
| `founder-board-short.mp4` | 12 s | Architecture students: stop giving jury night to board layout. |
| `founder-portfolio.mp4` | 27 s | 10 projects. 10 separate PDFs. One portfolio to send. |

Rebuild: `python3 social/ugc/founder.py` (needs the raw clips `IMG_5386.MOV` and `IMG_5387.MOV` in `~/Downloads`).

## What the research said, and what the edit does about it

Sources: our own Instagram read of 19 Dec (`research.md`: seven architecture accounts) and a web search on
27 Dec about AI products that grew on short video (links at the end; most are marketing blogs, so treat their
numbers as hints).

| Finding | What the edit does |
|---|---|
| A person beats a product: person-led accounts got 10 to 40 times the views of product accounts. Rendair's best Reels came from its cofounder. | The owner's voice and hand stay in every second. The first line says "I'm an architect. I built this". |
| The first 1 to 3 seconds decide it. No greeting, no brand name first. | "Alright, so hi friends, hi guys" is cut. The Reel opens mid-thought on "there's a lot of unnecessary work that we have to do". |
| Name the student's problem in the first line, not the product. | Hooks are about jury night and ten loose PDFs. The product name comes later. |
| The best format in this niche: sharp screen on top, a person below, word captions in the middle (Show It Better, 1M views). | Exactly that layout. The top half is a sharp copy of the real site and a real board, because a phone filming a laptop is soft. |
| Raw, unpolished footage does well for student AI apps. | The footage stays handheld. Only the cuts, sound level and captions are added. |
| One recording, several first lines: hooks are cheap to test. | The board clip has two versions with different first lines and lengths. |
| Under 15 seconds finishes best; 15 to 30 seconds gets the most reactions per view. | One 12-second cut, two at 24 to 27 seconds. |
| Top student Reels sell nothing in the first line and put the useful part in the caption. | Price and facts sit on the end card and in the caption. |

## What was cut, and why

- **Board clip:** the greeting, the repeats, and "hopefully you would like this". Order changed so the strongest
  line comes first.
- **Portfolio clip, 46 to 63 s:** "for both the products you would get an editable PowerPoint, InDesign file and
  a Canva board ready output". That is true for the board tool only. The portfolio tool gives PDFs only
  (`seo/facts.md`), so this part must never run in a portfolio Reel.
- **Portfolio clip, "a complete presentation board is out":** cut, same reason. The Reel says "a complete PDF is out".
- **The demo book pages** (35 to 40 s): not shown. They are other people's projects under an open licence.
- **Browser bar and pop-ups:** every crop starts below them. They showed bookmarks, the owner's first name
  and a password prompt.

## Rules kept

- No text on a picture: the hook and captions are in bars above and between the pictures.
- Facts from `seo/facts.md` only: $6.49, $14.49, 5 to 7 and 5 to 10 minutes, three PDFs, one payment.
- No AI label on these: the footage and voice are real. The pictures in the top half are the real site.

## Captions to post with them

**founder-board / founder-board-short**

```text
I'm an architect, and I built this for the night before jury.

You upload the drawings you have, at whatever stage they are. You get one A1 board and a matching jury deck back in about 5 to 7 minutes, and you can still edit everything.

From $6.49, one payment per project, no subscription. If it isn't jury-ready you get one free redo, or your money back within 7 days.

archistudioai.com (link in bio)

#architecturestudent #archstudent #architectureschool #architecturejury #presentationboard
```

**founder-portfolio**

```text
Ten projects, ten separate PDFs, and one portfolio due.

Upload your renders, drawings, sketches and CV as they are. It sorts them into projects, picks the strongest pictures and lays out the book: three PDFs (screen, print, and a 5-page work sample), ready in 5 to 10 minutes.

$14.49, one payment. PDF only, so read every page before you send it, and check your school's page limit and its rule on AI.

archistudioai.com/portfolio-builder (link in bio)

#architectureportfolio #architecturestudent #archstudent #architectureschool #portfolio
```

## To make the next ones better (for the owner, when filming)

1. Say the first line with no greeting: start on the problem.
2. Film near a window or with a lamp on, and close the browser pop-ups first.
3. Hold the phone still for 3 seconds on each thing you point at.
4. One clip per idea, 20 to 30 seconds. Upload a real project and film the board appearing: that is the shot we don't have.
5. Your face for the first 2 seconds, if you are comfortable with it, would help most.

## Web sources (27 Dec 2026)

[Playkit: Jenni AI's TikTok strategy](https://playkit.beehiiv.com/p/case-study-jenni-ai-tiktok-strategy) ·
[Shortimize: AI study apps on TikTok](https://www.shortimize.com/blog/the-secret-sauce-behind-ai-study-apps-marketing-strategy-on-tiktok) ·
[Virlo: Cal AI's marketing](https://virlo.ai/resources/cal-ai-marketing-strategy) ·
[Masterhooks: Answer AI](https://masterhooks.com/articles/answer-ai-100m-views-1000-video-content-machine) ·
[Indicator: undisclosed ads for AI study apps](https://indicator.media/p/thousands-of-undisclosed-ads-tiktok-ai-study-apps-jenni-mindgrasp) ·
[Airbridge UGC handbook: hooks](https://www.airbridge.io/en/resources/handbook/ugc/04-hooks-and-soft-cta) ·
[Socialinsider: Reels length](https://socialinsider.io/blog/instagram-reels-length/) ·
[OpusClip: Reels length and retention](https://www.opus.pro/blog/ideal-instagram-reels-length)
