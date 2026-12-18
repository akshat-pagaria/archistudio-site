# Daily SEO/AEO guide bot

Every day at 03:23 UTC (08:53 IST), GitHub Actions (`.github/workflows/daily-guide.yml`) runs `seo/pipeline.py`,
which publishes one new guide at `archistudioai.com/guides/<slug>/`:

1. **Plan:** Claude picks one search query from `topics.json` plus fresh signals (Google autocomplete, Reddit
   questions, Search Console) and adds new candidates to the backlog. On Sundays, if Search Console is connected, it
   instead expands an existing guide that sits at average positions 8–30.
2. **Write:** Claude reads the top Google results and writes the guide as an HTML fragment in `seo/drafts/<slug>.html`
   (answer-first lede, 1,200–1,800 words, FAQ, 2–4 links to related guides, one in-text link to Archi Studio), and
   links to it from 2–3 related guides. The pipeline wraps the fragment in the exact page of a live guide
   (`guides/architecture-jury-presentation-tips/`): head tags, canonical, OG, Article + Breadcrumb + FAQPage JSON-LD
   with datePublished/dateModified, header, call-to-action boxes, related guides, footer, analytics. So when the
   site's template changes (asset versions, footer), new guides follow it automatically.
3. **Check:** code checks (meta lengths, lede, word count, headings, FAQ, allowed markup, prices, banned phrases,
   every link and image resolves, schema, and that nothing outside the draft and 2–3 link edits changed), then a
   second Claude pass reviews the page against `facts.md`. On failure the writer fixes the listed problems; after 3
   failed tries everything is put back, nothing is published, and you get an email.
4. **Publish:** add the guide to `guides/index.html` (card + CollectionPage schema) and `sitemap.xml` (with lastmod);
   rebuild `llms.txt` and `llms-full.txt` with `tools/make_llms.py`; commit; push to `main` (GitHub Pages deploys);
   once the page is live, ping IndexNow with `tools/indexnow.sh`; email a summary.

Claude runs through the Claude Code CLI (`claude -p`) on the Claude subscription, never an API key: the pipeline
removes `ANTHROPIC_API_KEY` from the CLI's environment. Writer: Opus; planner and reviewer: Sonnet
(`SEO_WRITER_MODEL` / `SEO_REVIEW_MODEL` to change).

## One-time setup (GitHub repo → Settings → Secrets and variables → Actions)

| Name | Kind | What |
|---|---|---|
| `CLAUDE_CODE_OAUTH_TOKEN` | secret | Required. Run `claude setup-token` in a terminal (Claude subscription login), paste the token. |
| `RESEND_API_KEY` | secret | Summary email via Resend (the same key the Studio backend uses is fine). |
| `NOTIFY_EMAIL` | secret | Where the summary goes. |
| `SEO_FROM` | variable | Optional sender. Default `Archi Studio guide bot <hello@findgreatarchitecture.com>`, the address the Studio backend already sends from (archistudioai.com isn't verified at Resend yet; once it is, set e.g. `Archi Studio <guides@archistudioai.com>`). |
| `GMAIL_ADDRESS`, `GMAIL_APP_PASSWORD` | secrets | Optional fallback if Resend isn't set or fails (a Gmail app password, like readonkindle). |
| `GSC_SERVICE_ACCOUNT_JSON` | secret | Optional, once Search Console has data: a Google service-account key with read access to the property. Without it, Sundays are normal days. |
| `GSC_SITE` | variable | Optional, default `sc-domain:archistudioai.com` (use `https://archistudioai.com/` for a URL-prefix property). |

## Everyday control

- **Run now / test:** Actions → Daily SEO guide → Run workflow (tick "dry run" to only write and check; the draft
  and the rendered page are attached to the run as an artifact).
- **Pause:** Actions → Daily SEO guide → ⋯ → Disable workflow.
- **Steer topics:** edit `topics.json` (raise `priority` to 3, or set `status` to `skipped`).
- **Change what the bot may say about the product:** edit `facts.md` (and `ALLOWED_PRICES` in `pipeline.py` if the
  prices change). It is the only source the writer and the reviewer trust.
- **Pictures:** `images.json` lists the site's own pictures a guide may show, with what each one shows.
- **Remove a bad guide:** delete `guides/<slug>/`, its card in `guides/index.html` (and its line in the
  CollectionPage JSON-LD), its `<url>` in `sitemap.xml`, the links to it from other guides;
  run `python3 tools/make_llms.py`; commit.
- **Local dry run** (uses your own `claude` login, no API money; leaves the files uncommitted for review):
  `python3 seo/pipeline.py --dry-run`, then `git checkout -- . && git clean -fd guides && rm -rf seo/drafts` to undo.
