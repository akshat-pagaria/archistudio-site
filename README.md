# Archi Studio: archistudioai.com

The website for **Archi Studio**: the landing page and app, 26 guides, pricing, terms, privacy and refund policy. Plain static files for GitHub Pages; no build step.

The pages call the Archi Studio API (`config.js`, `window.STUDIO_API`).

## Where things are

| Path | What |
|---|---|
| `index.html`, `app.js`, `app.css` | the landing page and the whole app (upload, questions, pay, editor) |
| `config.js` | API address, flow (`paywall`), prices, local prices, Dodo overlay switch |
| `api.js`, `editor.js`, `layout.js`, `export.js` | API calls, board/deck editor, layout model, PDF/PPTX/IDML export |
| `sample/` | the demo project (Law Garden vendors' centre) used by the landing and `?demo=1` |
| `student-boards/`, `sample/gallery/` | example boards on the landing |
| `guides/` | 26 guides + index (`guides.css`, `guides.js`) |
| `pricing/`, `terms/`, `privacy/`, `refund/` | pricing and legal pages |
| `analytics.js`, `track.js` | GoatCounter visits (pages counted as `archistudioai.com/…`) and the app's `studio/…` funnel events |
| `share.js`, `share.css` | the Share button |
| `og.jpg`, `tools/make_og.py` | the share image and the script that draws it |
| `CNAME`, `robots.txt`, `sitemap.xml`, `404.html`, `.nojekyll` | GitHub Pages and search engines |

## Run it locally

```bash
python3 -m http.server 8790
```

Then open http://localhost:8790/ (add `?demo=1` for the sample project; the demo never calls the API).
