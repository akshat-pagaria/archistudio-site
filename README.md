<a href="https://archistudioai.com"><img src="og.jpg" width="100%" alt="Archi Studio: loose architecture drawings on the left, the finished presentation board on the right"></a>

# Archi Studio

Archi Studio turns an architecture student's plans, sections, sketches and model photos into an A1 presentation board and a matching slide deck. Both can be edited in the browser and downloaded as PDF, PowerPoint and InDesign files.

**[Open Archi Studio](https://archistudioai.com)** · [Read the guides](https://archistudioai.com/guides/) · [About](https://archistudioai.com/about/)

This repository is the website and the app's front end. It is plain HTML, CSS and JavaScript on GitHub Pages, with no build step. The board-making service it talks to is separate and not included here.

## Where things are

| Path | What |
|---|---|
| `index.html`, `app.js` | the landing page and the app: upload, questions, payment, editor |
| `editor.js`, `layout.js` | the board and deck editor, and how a page is laid out |
| `export.js` | downloads as PDF, PowerPoint and InDesign |
| `sample/` | the demo project, a community centre for street vendors |
| `guides/` | free guides for architecture students |
| `seo/`, `social/` | the scripts that draft and check the guides and posts |

## Run it locally

```bash
python3 -m http.server 8790
```

Then open http://localhost:8790/ (add `?demo=1` for the sample project; the demo never calls the API).

## Who makes it

Designed and built by [Akshat Pagaria](https://github.com/akshat-pagaria), an architect trained at CEPT University, Ahmedabad. The code is here to read; please ask before reusing it.
