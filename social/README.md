# Daily carousel bot (Instagram, Facebook Page, X)

Every day at **14:40 UTC** (9:40 am New York in winter, 10:40 in summer; 2:40 pm London) GitHub Actions
(`.github/workflows/daily-carousel.yml`) runs `social/carousel.py`. It makes **one carousel** and posts it to every
platform that is switched on.

Think of the guides as the building and the carousels as the presentation boards cut from it. The nightly guide bot
builds one new "building" a day. This bot cuts one board from it the next morning, and every fourth day it shows
the product instead.

## What one day looks like

1. **Pick.** Jab, jab, jab, right hook: three value carousels, then one product carousel.
   - Value carousels come from the guides: the newest guide not yet posted first, then the back catalogue.
   - Product carousels come from `product_topics.json`. They use only our own sample (Law Garden, shared with the
     student's permission) and test boards (famous buildings), listed in `images.json`.
   - No topic repeats within 30 days.
2. **Write.** Claude (the `claude -p` CLI on the Claude subscription, `CLAUDE_CODE_OAUTH_TOKEN`; never an API key)
   writes the slide script and captions as JSON (`prompts/write.md`). It may only say about the product what
   `seo/facts.md` says.
3. **Design.** `render.py` lays the script into the site's look (`slides.css`: paper, ink borders, offset shadows,
   coral and lime, Bricolage Grotesque and DM Sans). Headless Chrome saves 6–10 JPEG slides at 1080 × 1350.
4. **Check.** Code checks, then a second Claude pass against `facts.md` (`prompts/review.md`). Up to 3 rewrites. If
   it still fails, **nothing is posted** and you get an email saying why. The code checks are:
   - 6–10 slides, a hook first and a call to action last
   - text limits per slide; text at least 30 px; nothing within 80 px of an edge; nothing cut off
   - brand fonts loaded; every picture loaded and from the allowed list
   - prices only $6.49 / $9.34, and only on product posts
   - no invented claims (free trial, subscription, reviews, user numbers, plugins, speed)
   - no India-first wording
   - topic not used in 30 days; hook not a near-copy of a recent one
   - caption lengths: Instagram ≤ 2,200 with 3–5 hashtags; X ≤ 280 (a link counts 23); each link carries
     `?ref=ig` / `?ref=fb` / `?ref=x`
   - real JPEGs, 1080 × 1350, under 5 MB
5. **Post.** Each platform only if its switch is on and its keys exist; one failing doesn't stop the others.
   - Instagram: a carousel of all slides. Instagram fetches the slides from public URLs, so the bot force-pushes
     today's slides to the orphan branch `social-media` (served by raw.githubusercontent.com as `image/jpeg`).
     The branch only ever holds one day, so nothing piles up in the site's history. Set variable
     `CAROUSEL_MEDIA_HOST=pages` to use `archistudioai.com/social/media/` instead if Instagram ever refuses raw URLs.
   - Facebook Page: one multi-photo post, uploaded directly.
   - X: 4 of the slides plus a short text.
   - Captions get the link with `?ref=` added by the bot. GoatCounter's `archistudio` site already counts `ref`.
6. **Record.** Post ids go to `state.json` (committed to main). Every Monday the bot pulls reach, saves and shares
   into `insights.json`. The best performers are shown to the writer, so it learns what students save.

Every run attaches the slides, captions and a preview sheet to the Actions run as an artifact ("carousel"). You can
see any day's post there without opening Instagram.

## Switches, secrets and costs

Repo → Settings → Secrets and variables → Actions.

| Name | Kind | What |
|---|---|---|
| `IG_ENABLED`, `FB_ENABLED`, `X_ENABLED` | variables | `true` turns a platform on. All off = the daily run does nothing. |
| `X_MODE` | variable | `browser`: no X API. GitHub makes the X post (4 slides + text, in the run's artifact) and your Mac posts it through Chrome (see *X through Chrome* below). Ignored if `X_ENABLED=true`. |
| `META_PAGE_TOKEN` | secret | A Page token for the Archi Studio Page. It never expires, and one token posts to the Page and to its linked Instagram. |
| `IG_TOKEN` | secret | Only if Instagram can't go through the Page: an Instagram Login token, like ig-queue (60 days; the Monday run refreshes it). |
| `X_API_KEY`, `X_API_SECRET`, `X_ACCESS_TOKEN`, `X_ACCESS_SECRET` | secrets | X app keys for @archistudioai. |
| `CLAUDE_CODE_OAUTH_TOKEN`, `RESEND_API_KEY`, `NOTIFY_EMAIL` | secrets | Already set for the guide bot; reused. |
| `FB_PAGE_ID` | variable | Optional; default 61597583857626. |
| `IG_USER_ID`, `IG_LOGIN` | variables | Optional. The Instagram id is found through the Page. `IG_LOGIN=facebook` forces the Page route when both tokens exist. |
| `CAROUSEL_EMAIL` | variable | `all` (default): an email every day. `failures`: only when something goes wrong. |
| `SECRETS_PAT` | secret | Optional, only for `IG_TOKEN`: a GitHub token allowed to write secrets, so a refreshed Instagram token is saved by itself. |

**Costs.**
- Claude: your subscription; nothing extra.
- Instagram and Facebook: free.
- X: **paid**. The X API has no free tier for new developers. Pay-per-use costs about $0.015 a post, or $0.20 a
  post with a link, so about $6 a month with the tracked link (or about $0.50 without it). Media uploads may add a
  little; check the Developer Console. **X stays off until you buy credits and set `X_ENABLED=true` yourself.**

## Setup: what you click (once)

**Instagram + Facebook: one token for both (recommended, about 10 minutes)**

1. **Instagram app, @archistudioai:** Settings → Account type and tools → *Switch to professional account* →
   Business. Then link it to the Page. On Facebook, switch to the Archi Studio Page → Settings → *Linked accounts* →
   Instagram → Connect, and log in as @archistudioai.
2. **developers.facebook.com → FindGreatArch Publisher (2090956828293085) → Use cases.**
   - If "Manage everything on your Page" is missing, add it.
   - If "Manage messaging & content on Instagram" with *API setup with Facebook login* is missing, add that too.
3. **Graph API Explorer** (developers.facebook.com/tools/explorer):
   - Meta App: FindGreatArch Publisher → *Get User Access Token*.
   - Tick: `pages_show_list`, `pages_read_engagement`, `pages_manage_posts`, `read_insights`, `instagram_basic`,
     `instagram_content_publish`, `instagram_manage_insights`, `business_management`.
   - Generate, and in the pop-up choose the Archi Studio Page and @archistudioai.
4. **Make it permanent:**
   - Click ⓘ beside the token → *Open in Access Token Tool* → *Extend Access Token*, and copy the long token.
   - Back in the Explorer, paste it into the token box. In *User or Page*, pick **Archi Studio**; the box now holds
     the Page token.
   - In the Access Token Debugger it should say **Expires: Never**.
5. **Save it without showing it to anyone.** In Terminal, run the line below, paste the token, and press Enter:
   `gh secret set META_PAGE_TOKEN --repo akshatpagariya909-svg/archistudio-site`
6. **Test (posts nothing):** Actions → *Daily carousel* → Run workflow → action `check-accounts`. It should
   print the Page's name and `archistudioai`.
7. **Switch on:** Variables → `FB_ENABLED` = `true`, `IG_ENABLED` = `true`.
   - The next 14:40 UTC run posts. Or post now: Run workflow → action `post`.
   - Check the first post from a logged-out browser. If only you can see the Facebook post, the app is in
     Development mode. Fix: App settings → Basic → Privacy policy URL `https://archistudioai.com/privacy/` →
     switch the app to **Live**. Your own Page and account need no App Review.

*If Instagram can't link to the Page:* use Instagram Login, as ig-queue does.
- App → Instagram → *API setup with Instagram login* → add @archistudioai. If asked, accept the tester invite in
  the Instagram app: Settings → Website permissions → Apps and websites → Tester invites.
- Generate the token and save it as `IG_TOKEN` with `gh secret set IG_TOKEN …`.

**X (only if you decide to pay)**

1. Go to developer.x.com, logged in as @archistudioai. Create a Project and App.
2. Set up *User authentication settings*:
   - Read and write
   - Type: Web App, Automated App or Bot
   - Callback and website: `https://archistudioai.com/`
3. Keys and tokens: copy the API Key and Secret. Then generate the Access Token and Secret (after setting Read and
   write). Save all four with `gh secret set X_API_KEY …` and so on.
4. Buy credits in the Developer Console, then set `X_ENABLED` = `true`.

**X through Chrome (free; what runs today)**

Like a courier who collects the day's drawings from the print shop: GitHub prints the post, your Mac carries it to X.

1. Repo variable `X_MODE` = `browser` (leave `X_ENABLED` unset). The 14:40 UTC run then writes, renders and checks the
   carousel as usual and puts the X version in the run's `carousel` artifact (`<date>/x/`: `x1-4.jpg`, `x.txt`, `x.json`).
   If any check fails, nothing is made for X that day.
2. A scheduled task in the Claude desktop app, **"Archi Studio: post today's carousel on X"**, runs at 21:50 IST
   (16:20 UTC, 11:20 New York) while the Mac is on and the app is open. It:
   - takes the shared Chrome-X lock (`~/.claude/locks/chrome-x`), so it never drives X while another session does;
   - runs `x_poster.py next --to social/out/x-post` (a copy lives in `~/Library/Application Support/archistudio-carousel/`;
     Chrome may only upload files from the task's own folder, so the slides are copied there) to fetch the
     post with `gh`;
   - in Chrome, switches X to @archistudioai, posts the 4 slides and the text in X's own composer (with X's
     "Made with AI" label only when a slide shows an Archi Studio-made picture), then switches back to the account
     that was active before. It never signs anyone out;
   - records the run id and post link with `x_poster.py record` (`log.jsonl`), so a run is never posted twice.
3. Mac off that day: the post is skipped (only runs younger than 20 hours count), never posted late or doubled up.
4. After changing `x_poster.py`, copy it again: `cp social/x_poster.py ~/Library/Application\ Support/archistudio-carousel/`.

**Profile links (apps only; the APIs can't set them)**
- Instagram bio: `https://archistudioai.com/?ref=ig`
- X profile: `https://archistudioai.com/?ref=x`
- Facebook Page website: `https://archistudioai.com/?ref=fb`

## Everyday control

- **See tomorrow's kind of post without posting:** Run workflow → action `dry-run` (needs nothing but Claude). The
  slides are in the run's artifact.
- **Pause everything:** set the three `*_ENABLED` variables to `false`, or Actions → Daily carousel → ⋯ → Disable.
- **Pause X through Chrome:** turn off the scheduled task in the Claude app (Scheduled), or delete the `X_MODE` variable.
- **Steer topics:**
  - Edit `product_topics.json`: reorder topics, add new ones, or set `"skip": true`.
  - Force one day's topic: Run workflow → topic `guide:<slug>` or a product key.
- **One platform failed:** the email says why, and the next day carries on as normal. To retry the same day:
  Run workflow → action `post`, only `ig` (or the one that failed). That platform gets a fresh carousel; the
  others are left alone.
- **Delete a bad post:** delete it in the app. Its row stays in `state.json` as history.
- **Local test** (your own `claude` login; posts nothing):
  - Install the tools once: `pip install playwright pillow`
  - Run: `python3 social/carousel.py run --dry-run --chrome`
  - Re-check a script you edited by hand: add `--script file.json`.

## Files

`carousel.py` (pick, write, check, post, insights), `render.py` (slides → JPEG + measurements), `platforms.py`
(Instagram, Facebook, X APIs), `x_poster.py` (the Mac side of X through Chrome), `slides.css`, `prompts/`, `images.json` (the only pictures allowed),
`product_topics.json`, `state.json` (what was posted), `insights.json` (weekly numbers), `samples/` (the three
sample carousels shown before launch).
