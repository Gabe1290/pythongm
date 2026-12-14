# PyGameMaker Web (Lite)

A browser-only editor for juniors and beginners. Plan, decisions and unit list:
[`docs/WEB_IDE_LITE_PLAN.md`](../docs/WEB_IDE_LITE_PLAN.md). **Status: W1–W11 done** — it opens a
project `.zip` or starts a new one, edits objects (blocks or list), rooms, sprites and imported pictures and
sounds, plays the game, follows lessons 1–4, keeps an autosaved draft in the browser, saves the project back as
a `.zip` the desktop PyGameMaker opens unchanged, and exports the game as one `.html` file, in ten languages.

## Run it

It is plain static files and ES modules (no build step), so any static server works:

```
cd web && python3 -m http.server 8000      # then open http://localhost:8000/
```

Opening `index.html` straight from disk does not work (browsers block ES modules over `file://`). On a computer
with Python but no web server (a USB stick, a shared drive), `python3 serve.py` in this folder serves it on
127.0.0.1 and opens the browser. Hosting it for a class (GitHub Pages, any static host, Google Sites):
[`docs/WEB_HOSTING.md`](../docs/WEB_HOSTING.md).

## Test it

```
cd web && node --test                      # Node >= 20, no install step, no dependencies
```

CI runs the same command as its own job (`web-tests` in `.github/workflows/tests.yml`).
`tests/test_web_skeleton.py` (needs `node`) pins what must match the desktop build — the
format-version guard and zip interoperability — and `tests/test_web_app_browser.py` drives the real
page in Chromium (skipped where Playwright is absent).

## Layout

| File | Role |
|---|---|
| `src/project_format.js` | Port of `core/project_format.py`: refuse a project saved by a newer format. |
| `src/zip.js` | Zip reader/writer, no dependency; refuses unsafe names, encryption, bombs, bad CRCs. |
| `src/project.js` | The in-memory project; untouched files are saved back byte-for-byte. |
| `src/store.js` | Autosaved draft in IndexedDB (degrades quietly where storage is blocked). |
| `src/i18n.js`, `src/i18n/<lang>.js` | Every user-visible string goes through `t()`; one catalogue per language (W10). |
| `src/localize.js` | Applies `data/i18n/<lang>.json` (generated action, event and category names) to the English data. |
| `src/play.js` | Play (the game in a sandboxed iframe) and Export game (the same page as one `.html`, the desktop's HTML5 export). |
| `src/app.js`, `index.html` | The page. |

## Generated data

`data/*.json` is written from the live desktop code by `python tools/gen_web_data.py` (never edit by
hand): the action schemas (`actions.json`, the input of Blockly's `registerCustomBlocks`), the
junior/beginner editions and their toolbox presets (`editions.json`) and which bundled samples the web
editor can open (`samples.json`). `python tools/gen_web_data.py --check` fails when they are stale (a
test does the same); `--zips web/data/samples` builds the sample zips for local use (not committed).

## Rules

- A project is never overwritten: saving always produces a new download.
- A project from a newer format is refused at open *and* when a draft is restored.
- Text shown to the user goes through `t()`, with the key in every catalogue (`web/test/i18n.test.js`); French needs
  proper accents. Names of actions, events and categories come from the desktop (`data/i18n/`), never from `t()`.
