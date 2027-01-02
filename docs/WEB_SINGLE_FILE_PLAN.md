# The web editor as one HTML file (no lessons) — scope

Written 2027-01-02. **Status: decisions taken (D1–D5, 2027-01-02, owner accepted every recommendation);
S0 done (all `file://` checks pass); next unit **S1**.** Resume from the unit list at the end; "Picking this up on another computer" says how.

## What is asked

One file, `pygamemaker-web.html`, that a teacher can copy onto a USB stick or a shared drive. A student
double-clicks it and gets the web editor, with no server, no install, and no internet. The lessons panel
is left out on purpose.

## What the editor is today (measured 2027-01-02)

`web/` holds about 600 tracked files (7.2 MB). The page cannot run from `file://`: Chromium refuses to
load its 60 JavaScript modules from disk, and `fetch()` of the JSON data fails in every browser. It loads
the following at run time:

| Part | How it is loaded now | Size | Needed in the single file? |
|---|---|---|---|
| `index.html` (page + all CSS) | the page | 33 KB | yes |
| `src/*.js` + `src/i18n/*.js` (60 modules, no cycles, no dynamic `import()`, all reached from `app.js`) | `<script type="module" src>` + `import` | 503 KB | yes |
| `data/actions.json`, `events.json`, `editions.json`, `blank_project.json` | `fetch` | 144 KB | yes |
| `data/i18n/<lang>.json` (action/event names for Blockly, 9 languages) | `fetch` on language change | 860 KB | yes (or English only, see D3) |
| `data/runtime/` (engine.js, template.html, pako, notices) — **Test Game** and **Export as HTML5** | `fetch` | 401 KB | yes |
| `data/blockly/` — `blockly_workspace.html` (an iframe; the editor calls `frame.contentWindow.blocklyApi` directly) + Blockly library + our block files | iframe `src=` + `<script src>` | 1.87 MB | yes |
| `data/blockly/lib/msg/<lang>.js` (Blockly's own words) | `<script src>` injected into the iframe | 346 KB | yes (or English only, D3) |
| `data/blockly/lib/media/` (Blockly click/delete sounds, icons) | URLs inside Blockly | 46 KB | optional (D4) |
| `lessons/`, `data/tutorials/` | `fetch` | 3.9 MB | **no** (asked) |
| `sw.js`, `manifest.webmanifest`, `icons/`, `data/offline.json` (offline cache, install) | service worker | — | **no**: a service worker cannot run from `file://`; the file is already offline |
| `data/pyodide/` (opt-in offline Python, ~14 MB, not in git) | `fetch` | — | **no** (D5) |

**Estimated size of the single file: about 4.2 MB** with every language, about 2.7 MB English-only.
Either opens quickly; the existing HTML5 game export is the same kind of file.

## How it would work

A new build script, `tools/build_web_single_file.py`, reads `web/` and writes one file. No Node, no npm,
no new dependency (the repo has none for the web editor, and CI's publish job is the only place Node runs).

1. **Modules → one inline `<script type="module">`.** Each of the 60 modules is wrapped in its own
   function scope (so private helpers named `t`, `isObj`… in different files cannot collide), emitted in
   dependency order, and its `import { a, b as c } from './x.js'` lines become `const { a, b: c } = __m_x;`.
   This is safe here because the code uses only a small set of forms, all checked on 2027-01-02:
   named imports (95), default imports of the ten i18n catalogues (10), `export function/const/class/
   async/default`, and one `export { ProjectTooNewError }` in `project.js`; **no** import cycles, **no**
   dynamic `import()`, **no** `import.meta`, **no** `export let` (so losing live bindings changes nothing),
   **no** top-level `await`. The script must refuse to build (not guess) if any other form appears later.
   An inline module (no `src`) runs fine from `file://`.
2. **Data → one embedded table.** The JSON and text files become entries in a
   `<script type="application/json" id="pygm-files">` block, and a tiny `loadFile(path)` shim answers
   the handful of `fetch()` call sites (`app.js` ×5, `play.js`, the Blockly message files). Only those
   sites change, and only to call the shim; in the normal site the shim falls back to `fetch`, so one
   source serves both builds.
3. **The Blockly iframe → `srcdoc`.** `blockly_workspace.html` is inlined with its `<script src>` files
   pasted in, and the iframe gets `srcdoc` instead of `src`. A `srcdoc` frame has the parent's origin, so
   `frame.contentWindow.blocklyApi` keeps working. The language file (`lib/msg/<lang>.js`) is injected as
   inline text instead of a `src`. The `?lang=…&junior=1&compact=1` query the frame reads today has to
   arrive another way (a `data-` attribute or a global set before the scripts run).
4. **Left out:** the lessons panel and its toolbar button (`tutorial_panel.js` stays, but the build sets a
   flag that hides the button and never loads lesson data), the service worker and install code
   (`offline.js` registers nothing on `file://`; the Offline mark and the ☰ status line are hidden), and
   the offline-Python download.

Everything else works unchanged from a file: projects are kept in IndexedDB between visits, **Open**
and **Save Project** use a file picker and a download, **Test Game** runs in a sandboxed `srcdoc` frame,
and **Export as HTML5** produces its single file as today.

## Decisions (DECIDED 2027-01-02 — the owner accepted all five recommendations)

- **D1: a hand-written Python bundler**, not esbuild. esbuild is more robust but would add a Node binary
  to the build; the module shapes above are few and fixed, and S4's refusal plus S5's test catch drift.
- **D2: built on demand and attached to each GitHub Release**, never committed. A committed 4 MB
  generated file would churn on every web change. The release workflow runs the script, so no freshness
  test is needed. Locally: `python3 tools/build_web_single_file.py --out <folder>`.
- **D3: all ten languages** (+1.5 MB). The language menu matters for this audience.
- **D4: Blockly's sounds and icons kept, as `data:` URLs** (~60 KB), not `sounds: false`.
- **D5: no offline Python.** A game that uses Python loads Pyodide from the internet when the student
  presses Test Game, as the site does without the opt-in. Embedding 14 MB would quadruple the file for the
  few projects that use Python.

## What has to be checked first (S0, a throwaway spike)

These are browser behaviours on `file://` that the design rests on. Check each in Chromium **and**
Firefox with a small hand-made file before building anything:

1. IndexedDB opens and keeps data between visits (and what happens for a copy of the file elsewhere).
2. A `srcdoc` iframe created by a `file://` page can be reached through `contentWindow` in both browsers.
3. The sandboxed Test Game `srcdoc` frame can load Pyodide from the CDN (origin `null`).
4. Downloads (`a[download]` + blob URL) and `<input type=file>` work from `file://`.
5. Keyboard focus moving between the page and the Blockly frame behaves as on the site.

If 1 or 2 fails in a browser, the plan changes (e.g. Blockly moved out of the iframe), so S0 comes first.

### S0 results (2027-01-02, Linux, Playwright Chromium 1260 + Firefox 1589, headless)

A hand-made `file://` page, opened three times with the same browser profile (twice from one folder,
then a copy from another folder), in each browser. **The design holds; nothing changes.**

| Check | Chromium | Firefox |
|---|---|---|
| 1. IndexedDB kept between visits | yes (counter 1 → 2) | yes (1 → 2) |
| 1b. A **copy of the file in another folder** sees the same drafts | yes (3) | **yes (3)** — the expected per-file origin did not happen; all `file://` pages share one storage |
| 2. `srcdoc` iframe reachable through `contentWindow` | yes | yes |
| 3. Sandboxed `srcdoc` frame loads Pyodide from the CDN **and runs Python** (`6*7` → 42) | yes | yes |
| 4. Blob download with `a[download]`, and `<input type=file>` | yes | yes |
| localStorage (the theme is kept there) | yes | yes |
| 5. Keyboard focus between page and Blockly frame | not judged headless; `srcdoc` vs `src` should not change it — S5's test types into both, and the release QA pass checks it by hand |

Consequence of 1b: every `file://` page on that computer shares the editor's IndexedDB database
(`pygm-web`). Harmless (nothing else uses that name), and a student can move the file without losing
drafts. The throwaway spike is not committed; rewrite it from this table if ever needed.

## Picking this up on another computer

- `git sync` (or `git pull`) on `main`; this file's checkboxes are the resume state. Nothing lives outside
  the repo except the browser test tools below.
- The browser tests use Playwright with Chromium **and Firefox** (S0 and S5 need both). Install them
  outside the project, in a scratch folder, exactly as the other web tests do:
  `pip install --target <scratch>/pw playwright`, then
  `PYTHONPATH=<scratch>/pw python3 -m playwright install chromium firefox`.
  Windows: use `py -3.12` in place of `python3`.
- Run web tests with `LANG=en_US.UTF-8 LANGUAGE=en QT_QPA_PLATFORM=offscreen PYTHONPATH=<scratch>/pw`
  from `tests/`. Without Playwright they **skip silently**: read `-rs`.
- Node is not needed. `python3 tools/run_web_node_tests.py` runs `web/test/*.test.js` in Chromium after
  touching `web/src/i18n/` or the words.
- After any change under `web/`: `python3 tools/gen_web_data.py` (it also refreshes `web/sw.js`), and
  commit `web/data` + `web/sw.js` with the change.
- Check S1–S3 against the normal site too: the existing `tests/test_web*.py` browser tests must stay green,
  because the site and the single file share one source.
- Publishing (Pages, wiki, releases) needs the owner's explicit go-ahead each time, including S6's
  release step.

## Units (one commit each)

- [x] **S0** Spike the five `file://` checks above; record results here. (Done 2027-01-02: all pass, see "S0 results".)
- [ ] **S1** `loadFile()` shim + change the `fetch` call sites to use it (site behaviour unchanged;
      existing browser tests must pass).
- [ ] **S2** A build-time flag (`window.PYGM_SINGLE_FILE`) that hides the lessons button, the Offline
      mark and the install/status lines, and never registers the service worker.
- [ ] **S3** Blockly frame: accept its settings without a query string and load its language from text;
      `object_editor.js` uses `srcdoc` when the flag is set.
- [ ] **S4** `tools/build_web_single_file.py`: module wrapping, data table, inlined Blockly frame;
      refuses unknown module forms. Unit tests on the transform (named/default imports, `export {}`,
      collision of private names, refusal).
- [ ] **S5** Browser test: build the file into a temp folder, open it **as `file://`** in Chromium and
      Firefox (Playwright, already used by the web tests), and run the core path — new project, draw a
      sprite, add an object with a block, place it in a room, Test Game, Save Project, reload and find
      the draft again, switch language. Mutation-check it (e.g. break one import rewrite).
- [ ] **S6** Attach the file to releases (workflow step), short section in `docs/WEB_HOSTING.md` and the
      Web-Editor wiki page (EN + FR, then the other languages), CHANGELOG.

**Effort:** S0 is short; S1–S3 are small edits to existing code; S4–S5 are the bulk (the bundler and the
file:// browser test). About one working session for S1–S5 if S0 comes back clean.

## Risks

- Every future web change must keep to the module shapes the bundler accepts; S4's refusal and S5's test
  make a violation fail loudly rather than ship a broken file.
- Browsers tighten `file://` rules from time to time; S5 running in CI notices when one does.
- Drafts are per browser (S0: not per file location — moving the file keeps them); a student moving
  between computers must use **Save Project**, as on the site.
