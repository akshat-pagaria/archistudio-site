# Blog guide bot (3 a week, no input needed)

GitHub Actions (`.github/workflows/daily-guide.yml`) runs `seo/pipeline.py` on Monday, Wednesday and Friday nights
(21:37 UTC = 03:07 IST the next morning). The nights after are catch-ups: they stop within seconds unless the guide
before them is missing. Nobody has to choose, approve or start anything.

1. **Research** (`keywords.py`): collects real searches from Google autocomplete (Bing as fallback) and Search Console
   when it is connected, so the backlog in `topics.json` never runs out. Ten queries a run are searched, and each gets a
   **competition score, 0–100**: how directly the pages ranking now answer it, counting strong sites more than forums,
   PDFs and pages on another subject. Queries above 45 are never written. claude-seo's `serp_overlap.py` drops a query
   whose results are the same as another guide's. The score is our own estimate from one web search: it is not Google's
   difficulty number, and there are no search volumes (those need Keyword Planner or a paid tool).
2. **Plan:** Claude rejects shortlist queries that are off-subject or already answered, and picks today's plus two spares.
3. **Brief:** claude-seo's content-brief method (`claude-seo/`): opens what ranks now, notes what it leaves out, and plans
   what this guide adds, section by section.
4. **Write:** Claude writes the guide from the brief as an HTML fragment in `seo/drafts/<slug>.html`, and links to it from
   2–3 related guides. The pipeline wraps the fragment in the exact page of a live guide
   (`guides/architecture-jury-presentation-tips/`), so template changes on the site carry over to new guides.
5. **Check:** code checks (meta lengths, lede, word count, FAQ, the query's words in the right places, a table or picture,
   allowed markup, prices, banned phrases, links, schema, nothing else changed), claude-seo's `content_quality.py` (70 or
   more out of 100), then a second Claude pass against `facts.md`, the brief and claude-seo's people-first test. The writer
   gets 4 tries; then a spare topic is written instead. **A guide that fails is never published.**
6. **Publish:** `guides/index.html`, `sitemap.xml`, `llms.txt`, `llms-full.txt`; commit; push to `main`; IndexNow; email.

`test_blog.py` runs offline before every guide. If no guide could be published the run ends red, GitHub emails the
owner of the workflow, and the next night tries again.

Claude runs through the Claude Code CLI (`claude -p`) on the Claude subscription, never an API key: the pipeline
removes `ANTHROPIC_API_KEY` from the CLI's environment. Writer: Opus; planner and reviewer: Sonnet
(`SEO_WRITER_MODEL` / `SEO_REVIEW_MODEL` to change).

## One-time setup (GitHub repo → Settings → Secrets and variables → Actions)

| Name | Kind | What |
|---|---|---|
| `CLAUDE_CODE_OAUTH_TOKEN` | secret | Required. Run `claude setup-token` in a terminal (Claude subscription login), paste the token. It lasts one year (set 18 Dec 2026): renew it before 18 Dec 2027. |
| `RESEND_API_KEY` | secret | Summary email via Resend (the same key the Studio backend uses is fine). |
| `NOTIFY_EMAIL` | secret | Where the summary goes. |
| `SEO_FROM` | variable | Optional sender. Default `Archi Studio guide bot <hello@findgreatarchitecture.com>`, the address the Studio backend already sends from (archistudioai.com isn't verified at Resend yet; once it is, set e.g. `Archi Studio <guides@archistudioai.com>`). |
| `GMAIL_ADDRESS`, `GMAIL_APP_PASSWORD` | secrets | Optional fallback if Resend isn't set or fails (a Gmail app password, like readonkindle). |
| `GSC_SERVICE_ACCOUNT_JSON` | secret | Optional, once Search Console has data: a Google service-account key with read access to the property. Without it, the bot works from autocomplete alone. |
| `GSC_SITE` | variable | Optional, default `sc-domain:archistudioai.com` (use `https://archistudioai.com/` for a URL-prefix property). |

## Everyday control

- **Run now / test:** Actions → Blog guide (3 a week) → Run workflow (tick "dry run" to only write and check; the draft
  and the rendered page are attached to the run as an artifact).
- **Pause:** Actions → Blog guide (3 a week) → ⋯ → Disable workflow.
- **Steer topics:** edit `topics.json` (raise `priority` to 3, or set `status` to `skipped`). To write one now:
  `python3 seo/pipeline.py --query "..."`. Not needed: it chooses by itself.
- **Change what the bot may say about the product:** edit `facts.md` (and `ALLOWED_PRICES` in `pipeline.py` if the
  prices change). It is the only source the writer and the reviewer trust.
- **Pictures:** `images.json` lists the site's own pictures a guide may show, with what each one shows.
- **Remove a bad guide:** delete `guides/<slug>/`, its card in `guides/index.html` (and its line in the
  CollectionPage JSON-LD), its `<url>` in `sitemap.xml`, the links to it from other guides;
  run `python3 tools/make_llms.py`; commit.
- **Local dry run** (uses your own `claude` login, no API money; leaves the files uncommitted for review):
  `python3 seo/pipeline.py --dry-run`, then `git checkout -- . && git clean -fd guides && rm -rf seo/drafts` to undo.
