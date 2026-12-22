# The web editor without a connection (offline + install)

Written 2026-12-21. Status: **agreed 2026-12-21** -- the owner took the recommendations on
D1–D6 and O1–O3 (O1 = (b) opt-in Pyodide download per device, O2 = installable, O3 = offline only at the
editor's own address and the installed app). OF0, OF1 and OF2 done 2026-12-21, OF3 to OF7 2026-12-22: **all units done**. Not published yet: the
site and the wiki go out together when the owner approves (the publish workflow, then `scripts/sync_wiki.sh push`).
Resume state: the checkboxes under "Units". One unit ≈ one commit, pushed after each
(CLAUDE.md session-limit rule).

## Goal

After **one** visit to https://gabe1290.github.io/pythongm/, the web editor opens and works
with no connection: the editor, every language, the lessons, Blockly, Play and Export. A
student on a Chromebook can also *install* it (it gets its own window and a shelf icon).
When a new version is published, it reaches the cached copy without ever reloading the page
under a student who is working.

Not a goal: anything that needs a server (there is none), syncing projects between devices,
or making the Google Sites embed work offline (see O3).

## What exists today (measured 2026-12-21)

- **Everything the editor fetches comes from its own address.** `web/index.html` loads one
  module (`src/app.js`); the rest is relative `fetch()`es: `data/actions.json`,
  `data/editions.json`, `data/events.json`, `data/blank_project.json`, `data/i18n/<lang>.json`,
  `data/tutorials/**` (the lesson pages and their pictures), `data/runtime/{template.html,
  engine.js, pako.min.js, notices.json}` (Play and Export), and `data/blockly/**` (the Blockly
  page, loaded in a same-origin iframe). No CDN, no fonts from outside.
- **Size of the published site:** about 6.2 MB on disk in `web/`, of which the publish workflow
  ships less (it removes `test/`, `package.json`, `lessons/`). Biggest parts: `data/blockly`
  2.2 MB, `data/tutorials` 1.8 MB, `data/i18n` 0.8 MB, `src` 0.5 MB.
- **Projects are already local.** A project is opened from and saved to a `.zip`; the open project
  is autosaved as a draft in IndexedDB (`src/store.js`) and offered back on the next visit.
- **Play** builds the game page in the editor (`src/play.js` + `src/bundle.js`) and runs it in an
  `<iframe sandbox="allow-scripts allow-modals">` written with `srcdoc`, so the game has an
  *opaque origin* on purpose (it cannot reach the drafts). **Export** writes the same page as a
  file; since 2026-08 that file is self-contained (pako is inlined).
- **The one outside fetch: Pyodide**, for games that use Python (`execute_code`; the match-3
  examples). The engine loads it from `cdn.jsdelivr.net/pyodide/v0.26.4/` *inside the game
  iframe*. The desktop export can instead embed the Pyodide core files in the page
  (`export/HTML5/pyodide_bundle.py`: pinned version and SHA-256 per file, cached in
  `~/.pygamemaker/pyodide_cache/`; `EMBEDDED_PYODIDE` in `engine.js`), about 17 MB more. The web
  editor does not offer that. Note: a Python game in the web editor's Play has **never been
  verified even online** (WEB_IDE_LITE_PLAN W4 notes).
- **No service worker, no web app manifest.** Hosting is GitHub Pages (HTTPS, a project site
  under `/pythongm/`), published only by the manual *Publish web editor* workflow.
- **Local testing:** `web/serve.py` serves on `127.0.0.1`, which browsers treat as a secure
  context, so a service worker can be tested locally. The browser tests use Playwright
  (Chromium, Firefox), which can switch a page's network off (`context.set_offline(True)`).

## Decisions (recommended; the owner may change them before work starts)

- **D1 — A hand-written service worker (`web/sw.js`), no Workbox, no build step.** The site has
  no bundler and no npm dependencies; a ~150-line worker keeps it that way and stays readable as a
  teaching example.
- **D2 — Cache the whole editor on the first visit** (everything in the offline list, ~6 MB), not
  page by page as it is used. Otherwise a lesson or a language the student never opened online is
  missing in class. The list is **generated** (`tools/gen_web_data.py` writes
  `web/data/offline.json`: every file the published site holds, with its size and SHA-256) and a
  freshness test fails when it is stale, like the other generated data.
- **D3 — A version is the hash of that list.** The worker's cache is named after it, so a
  publish that changes any file is a new version and an unchanged publish is not.
- **D4 — Site files: cache first.** Once installed, the editor never waits for the network.
  The worker only answers same-origin `GET`s for files in the list; anything else goes to the
  network untouched (and fails offline, as it should).
- **D5 — Updates never reload by themselves.** A new version installs in the background and
  waits; the editor shows a small notice, *"A new version is ready — Reload"*. Reload flushes the
  draft first. A version that is never accepted takes over the next time every tab is closed.
- **D6 — Projects stay where they are.** Drafts stay in IndexedDB, saving stays the `.zip`.
  The editor asks the browser to keep its storage (`navigator.storage.persist()`) so a full
  disk does not silently evict the cached editor or the drafts; the answer is only reported,
  never required, and it is asked only from a user action (Firefox shows a prompt; OF0).

## Open questions for the owner

- **O1 — Python games offline?** Pyodide is ~17 MB (the core files the desktop export already
  pins), against ~6 MB for the whole editor.
  (a) Not offline: keep loading it from the CDN, and say so in the editor and the wiki.
  (b) **Recommended:** publish the pinned files with the site (`data/pyodide/`, MPL-2.0, notice
  in `THIRD_PARTY_LICENSES.md`), *not* cached by default; a menu entry *"Make Python games work
  offline (17 MB)"* caches them on that device. Play and Export then embed them in the game page
  (the desktop's `EMBEDDED_PYODIDE` format), because the sandboxed game iframe is not served by the
  worker (confirmed in OF0).
  (c) Always cache them: simplest, but every device pays 17 MB for the few Python examples.
- **O2 — Installable app (web app manifest + icons)?** Recommended **yes**: it costs one manifest
  and two icons, and on a Chromebook it is the natural "use it without the browser bar" path.
  No (only offline in the browser tab) is also coherent.
- **O3 — The Google Sites embed.** A service worker inside an iframe on another site is
  *partitioned* (Chrome keys its storage by the top-level site, other browsers may block it).
  Recommended: support offline only at the editor's own address and the installed app, and say
  so in the hosting doc; the embed keeps working online exactly as now. (W0b, the real embed
  test, is still a human step.)

## Units

- [x] **OF0 — Spike (throwaway, findings written here). Done 2026-12-21.** A copy of `web/` served
  under `/pythongm/` (like Pages) by `web/serve.py`, with a probe worker that cached every same-origin
  GET (network first) and recorded what it saw; headless Chromium 161 and Firefox 162 (Playwright 1.66).
  The two browsers agreed on every point:
  - **The worker registers and controls the editor** at `/pythongm/` (`127.0.0.1` is a secure context).
  - **(a) The Blockly iframe is served by the worker** (it is controlled; `blockly_compressed.js` went
    through it).
  - **(b) The sandboxed `srcdoc` game iframe is NOT.** A `<script src>` in it loads straight from the
    network (the worker never sees it), and a `fetch()` of a site file from it *fails* (opaque origin,
    no CORS headers on the site). So offline, the game page may contain **no** outside `src` and must
    not fetch site files -- true today (Play inlines engine, pako and the data), and OF2 pins it.
  - **(e) A `blob:` URL made by the editor does not run as a script** in the sandboxed iframe either.
  - **Handing 25 MB to the game iframe** (Pyodide is ~17 MB): inline in the `srcdoc` (the desktop export's
    `EMBEDDED_PYODIDE` format) took 915 ms in Chromium, 635 ms in Firefox; a transferred `ArrayBuffer`
    sent by `postMessage` took 23 / 8 ms. **Decision for OF6: inline**, for Play and Export alike -- one
    path, the format the engine already reads, and the cost (under a second) is paid only by Python games.
    `postMessage` stays a later optimisation; it would need a second loading path in the engine.
  - **(c) Offline reload works:** with the network off, the editor reopened from the worker's cache
    (title, all 21 toolbar/menu buttons, no page error), and an outside fetch failed as expected.
  - **(d) Storage:** quota ~10.7 GB (Chromium), ~1.6 GB (Firefox) on this box; the editor used ~2 MB.
    `navigator.storage.persist()` returned `false` in Chromium (it grants by engagement / installation),
    and in Firefox it **asks the user** and the promise waits for the answer (headless: forever). So D6
    is refined: ask only from a user action (the "available offline" menu entry or the Python download),
    never on page load, and never wait on the answer.

- [x] **OF1 — The offline list.** `tools/gen_web_data.py` writes `web/data/offline.json`
  (`{"version": <hash>, "files": [{"path", "size", "sha256"}]}`). It lists exactly what the
  publish workflow ships: the exclusions (`test/`, `package.json`, `lessons/`, plus `serve.py`,
  `README.md`, `__pycache__`) move to one place both use, and a test pins the workflow's `rm` line to
  it. Tests: freshness (regenerating changes nothing), every listed file exists with that hash,
  every file the editor fetches (the `fetch()`es above, the Blockly page's scripts and message
  files, the tutorial pictures) is listed.
  **Done 2026-12-21.** As built: the list and the site rules live in `tools/web_offline.py`
  (standard library only); `gen_web_data.py` rewrites the list last and `--check` reports it stale.
  Rather than pin an `rm` line, the workflow now *copies the site through the same code*
  (`python3 tools/web_offline.py --site _site`), which refuses to copy if the list is stale -- so a
  publish cannot ship a list that does not match its files. The list also carries `format` and
  `bytes` (the total, for OF4's "Available offline" and the quota check); `version` is the first 16
  hex digits of the sha256 of the path/hash lines. `sw.js` is published but never listed. Hashes are
  of the text with CRLF turned into LF, so a Windows checkout agrees with the Linux publisher.
  Result: 354 files, 4.97 MB. `serve.py` and `README.md` are no longer on Pages (they were before);
  the USB route still copies the whole `web/` folder, `serve.py` included. Tests:
  `tests/test_web_offline_list.py` (13, all six mutations caught); `test_web_hosting.py` builds its
  site folder with the same code.
- [x] **OF2 — The service worker.** `web/sw.js` (install: fetch every listed file into
  `pygm-web-<version>`, fail the install if any is missing; activate: delete other `pygm-web-*`
  caches; fetch: D4). `src/app.js` registers it on `http(s)` only (never `file://`; the editor
  already refuses `file://`). The publish workflow needs no change (the worker is a file of the
  site). Browser tests (Chromium + Firefox): load once, go offline, reload → the editor opens;
  open a tutorial, an object's Blockly tab, Play a project, Export; switch language offline.
  **Done 2026-12-21.** As built: `web/sw.js` (~70 lines) is hand-written except its `VERSION` line,
  which `tools/web_offline.py` writes (the browser installs a new worker only when the worker file
  changes, so it must carry the list's version; a worker out of step counts as stale). Install fetches
  `data/offline.json` with `no-store`, refuses a list of another version, caches every file with
  `cache: 'reload'` (skips the 10-minute Pages HTTP cache) and deletes its cache if any file fails, so no
  half version is left. Activate deletes other `pygm-web-*` caches and claims the open tabs, so the first
  visit is already served offline without a reload (a *new* version still waits, D5). Fetch answers
  from the cache by path, ignoring the query (`?lang=fr`); the folder itself means `index.html`;
  `data/offline.json` always goes to the network. Registration is `web/src/offline.js`, never awaited,
  never throws, `updateViaCache: 'none'`. **Not on this computer's own address** (`127.0.0.1`,
  `localhost`, `[::1]`: `web/serve.py`, the USB route, where the editor is served from the disk anyway
  and a cache would only hide a developer's edits and slow every other browser test) unless the address
  has `?sw=on`; `?sw=off` turns it off anywhere. Tests: `tests/test_web_offline_browser.py` (10;
  Chromium + Firefox: install, offline reload, new project, Play, Export, Blockly, a lesson, French
  never loaded online; a missing file fails the install cleanly; no worker on loopback; the game page
  loads nothing by URL); seven mutations all caught.
- [x] **OF3 — Updates (D5).** The notice and its Reload button, in the ten interface languages
  (`web/src/i18n/`; check the Node tests' SAME list, run `tools/run_web_node_tests.py`). Browser
  test with two versions served one after the other: the old page keeps working, shows the notice,
  and after Reload runs the new version with the draft intact; an unchanged publish shows nothing.
  **Done 2026-12-22.** As built: `web/src/offline.js` gained `watchForUpdate` (announces once a new
  version has *installed* while the page is controlled by an older one; a first visit and an unchanged
  publish announce nothing; an editor left open asks again every hour and when the network comes back)
  and `applyUpdate` (keep the draft, send the waiting worker `{type: 'take-over'}`, reload on
  `controllerchange`). `sw.js` answers that message with `skipWaiting()`. The notice (`#update`,
  `role="status"`, above the recovery notice) says *"A new version of the editor is ready."* with a
  *Reload* button, in the ten languages. Reload writes the draft at once (not waiting for the autosave),
  remembers the open tabs in `sessionStorage`, and after the reload reopens the project and the active
  tab without the recovery question and without "leave the page?"; if the draft cannot be written the
  usual question still comes. An ordinary reload afterwards behaves as before. Other open tabs of the
  editor keep showing the notice. Tests: `web/test/offline.test.js` (9, stand-in worker objects) and
  `tests/test_web_offline_update.py` (6, Chromium + Firefox, two publishes served one after the other);
  ten mutations all caught. **Test landmine:** the local server answers "not modified" by the file's
  date, to the second, so a second publish written in the same second as the first is never seen by
  Chromium's update check; the test dates the second publish a minute later (real publishes are
  minutes apart).
- [x] **OF4 — Saying where it stands.** A quiet "Offline" mark in the toolbar while the network
  is gone, and *"Available offline"* (with the cache size and the persist answer, D6) in the ☰ menu
  once the install finished; a first visit that is interrupted says the editor is not ready
  offline yet instead of failing later. Ten languages.
  **Done 2026-12-22.** As built: `offlineStatus(reg)` in `web/src/offline.js` gives one of `none` (this
  computer's own address: nothing said), `unavailable` (the browser or the page refuses service workers),
  `preparing`, `notReady` (nothing stored: a cut-off first visit or a failed install) or `ready` (with the
  size from the stored list and `storage.persisted()`); `watchOffline` re-renders on a worker found,
  installed or failed, a new controller, and the network going or coming back. The toolbar's `#offlineMark`
  ("Offline", a small pill before ☰) shows while `navigator.onLine` is false; its tooltip repeats the
  state. The ☰ menu's `#offlineState` line says *"Available offline (5.0 MB)."* (megabytes in the
  language's own number format, "Mo"/"МБ" where that is the word), and a *"Keep it on this device"* button
  calls `navigator.storage.persist()` only when clicked; the answer is then shown ("keeps it" / "may
  remove it if the device runs out of space"). Going offline while not `ready` puts *"Not ready to work
  offline yet: open the editor once more with a connection and wait a moment."* in the status line, once
  per loss of network. Eight words, ten languages (German "Offline" is in the Node test's SAME list).
  Tests: `web/test/offline.test.js` (+2) and `tests/test_web_offline_status.py` (10, Chromium + Firefox;
  the click on "keep it" is Chromium only, since Firefox's question waits forever headless); nine
  mutations all caught.
- [x] **OF5 — Installable (if O2 = yes).** `web/manifest.webmanifest` (name, `start_url` and
  `scope` `./`, `display: standalone`, theme colours from `docs/web_look/colors.json`), icons 192
  and 512 px (plus a maskable one) made from `resources/icon.png` by the generator, `<link
  rel="manifest">` in `index.html`. Test: Chromium's DevTools protocol
  (`Page.getInstallabilityErrors`) reports no error; the icons are listed in `offline.json`.
  **Done 2026-12-22.** As built: `tools/web_install.py` (called by `gen_web_data.py`, write and `--check`)
  writes `web/manifest.webmanifest` (name *PyGameMaker Web*, short name *PyGameMaker*, `start_url`/`scope`
  `./`, `standalone`, background `#efefef` and theme `#ffffff` from colors.json's default theme) and
  `web/icons/` (192 and 512 px from `resources/icon.png`, and a 512 px maskable one: the icon on its own
  radial gradient, redrawn to the edges, at 92 % so the controller stays inside the 80 % safe circle). The
  icons are judged fresh by `icons/source.json` (the source picture's SHA-256), not pixel by pixel, since
  Pillow versions resize differently. `index.html` links the manifest, a favicon, an apple-touch-icon and
  `theme-color`; `serve.py` sends `application/manifest+json`. Everything is in the offline list.
  **Two findings:** (1) the plan's test, DevTools `Page.getInstallabilityErrors`, cannot be used: headless
  Chromium 161 returns no error even for a page with no manifest, and `beforeinstallprompt` never fires
  headless. The test instead checks Chrome's install conditions on the manifest *as Chromium parsed it*
  (`Page.getAppManifest`: no errors, standalone, name, 192 and 512 PNG icons, start address = scope = id,
  the start address controlled by the worker). (2) An `"id": "./"` is resolved against the *origin*, so it
  would have made the app's identity all of `gabe1290.github.io`; the manifest has no `id` (it defaults to
  the start address). Tests: `tests/test_web_install.py` (7); ten mutations all caught. Not checked:
  installing on a real Chromebook (QA checklist).
- [x] **OF6 — Python games (per O1).** For (b): the generator copies the pinned Pyodide core files
  into `web/data/pyodide/` from the desktop's checked cache (same SHA-256 table, never a fresh
  unpinned download); the menu entry caches them; `play.js`/Export embed them when the project
  uses Python and the files are cached, else fall back to the CDN with a clear message offline.
  Browser test: a match-3 example plays offline after the download; and first, the online check
  W4 never did. For (a): only the message and the wiki sentence.
  **Done 2026-12-22.** The online check came first and found that **no Python game had worked in HTML5 since
  2026-08-21**, plus a second, older bug; both fixed in the engine (desktop export and web alike):
  (1) `1b8f5707`: Pyodide loads in the background, so a room's Create event ran before Python was ready and
  its `execute_code` was skipped (the match-3 examples build their board there: AttributeErrors, no game). A
  room holding an object that uses Python now waits for Python (`_waitingForPython`, "Loading Python…"); other
  rooms start at once. (2) The desktop's "embed Python" export (2026-08-14) never started Python in a real
  browser: engine.js answers Pyodide's wasm request from the page but only recognised a string or a Request,
  and Pyodide passes a URL object, so the wasm went to the network. Also `indexURL` is now absolute on the
  reserved `.invalid` domain, since a `srcdoc` page (Test Game) cannot resolve a relative folder.
  As built: the files are **not in git** (as on the desktop). `tools/web_pyodide.py` reads the version and
  SHA-256 pins out of `export/HTML5/pyodide_bundle.py` by parsing it (the export package imports Qt), writes
  the committed, listed `web/data/pyodide.json` (name, size, SHA-256, gzip flag per file), and fills
  `<site>/data/pyodide/` from the desktop cache or the pinned CDN address, refusing any other hash; the
  publish workflow runs `--site _site` after the site copy (no other workflow change). `data/pyodide/` is
  neither copied by `web_offline.copy_site` nor listed, and is git-ignored. In the browser,
  `web/src/python_offline.js`: ☰ → *"Make Python games work offline (13.8 MB)"* downloads every file,
  checks size and SHA-256, keeps all or none in the cache `pygm-pyodide-<version>` (older versions deleted),
  shows progress and then *"Python games work offline on this device."*. Play and Export put the kept files
  into the game page in the desktop's `EMBEDDED_PYODIDE` format (loader scripts gzipped with the browser's
  `CompressionStream`). Without them: Play offline says *"This game uses Python, which needs a connection
  here…"*, and Export adds that the file loads Python from the internet. Licences: a published
  `web/THIRD_PARTY_NOTICES.txt` (Pyodide MPL-2.0 with its source address, the Python standard library's PSF
  licence, Blockly, pako), since there was no top-level THIRD_PARTY_LICENSES.md. Tests:
  `tests/test_web_python_offline.py` (8, Chromium + Firefox: download, offline Play of match3_1 with its
  Create code run, the exported file playing on its own offline, the warning without the download, a
  tampered file refused, web/desktop agreement on which projects use Python), `tests/test_web_pyodide_tool.py`
  (8), `tests/test_html5_offline_pyodide_browser.py` (2, the desktop offline export in real Chromium),
  `tests/test_html5_python_room_waits.py` (2), and three Node tests; every mutation caught after three test
  gaps were closed. The real-Pyodide tests skip where the desktop cache is absent (CI).
- [x] **OF7 — Documentation.** `docs/WEB_HOSTING.md` (how caching and updates work, how to force a
  fresh copy, O3), wiki `Web-Editor` EN + FR (*Using it without internet*, *Installing it*),
  WEB_IDE_LITE_PLAN's "Later stages" pointing here, PROJECT_STATUS. Publishing the site and the wiki
  stays a separate step that needs the owner's approval.
  **Done 2026-12-22.** `docs/WEB_HOSTING.md`: what is hosted now (the Python runtime added at publish time),
  the publish steps (`tools/web_offline.py` then `tools/web_pyodide.py`), the same two commands for any other
  host, HTTPS needed for the offline copy and installing, the USB route (no offline copy; `web_pyodide.py
  --web` for Python games), new sections *Working without internet* (incl. O3: not in a Google Sites embed),
  *Updates* (how a new version arrives, how to force a fresh copy, `?sw=off`) and *Installing it*, and three
  troubleshooting rows. Wiki `Web-Editor` EN + FR: *Using it without internet* and *Installing it*, the
  Python note; `tests/test_wiki_web_editor_page.py` now also checks that the pages quote the five new
  interface texts exactly. `WEB_IDE_LITE_PLAN.md`'s later stages and `PROJECT_STATUS.md` point here.

## Testing

- Browser tests follow the web set's rules (CLAUDE.md 2026-12-21): Playwright from a scratch
  `--target` install, `LANG=en_US.UTF-8 LANGUAGE=en`, skip cleanly without Playwright (read `-rs`).
  Each test serves the site from its own `web/serve.py` instance on a fresh port, so caches and
  registrations never leak between tests (a worker is tied to its origin).
- Offline is real: `context.set_offline(True)`, then a reload, then the action; not a mocked
  `fetch`. Every test also checks the page logged no error.
- Mutation-check each unit (drop a file from the list, skip `skipWaiting` gating, break the cache
  name), as for the other web plans.
- Not automatable, for the QA checklist: installing on a real Chromebook, a school's managed
  Chrome policy, and a lesson taught with the Wi-Fi off.

## Risks

| Risk | Mitigation |
|---|---|
| A student keeps an old cached version forever. | D3/D5: every publish is a new version; the notice; a stale version takes over at the next full close. WEB_HOSTING.md says how to force it. |
| A bad publish gets cached everywhere. | The install fails as a whole if any file is missing (never half a version); the previous version stays until the new one is complete. |
| Drafts lost on update. | Reload flushes the draft first; draft format is guarded by `project_format.js` already. |
| Storage eviction on a full or managed device. | D6 asks for persistence and reports it; the `.zip` remains the real save, as the lessons already teach. |
| The game iframe bypasses the worker. | OF0 measures it before OF6 is designed around it. |
| Google Sites embed. | O3: documented as online-only. |
| Pyodide licence and size. | MPL-2.0 notice; opt-in per device (O1 b); pinned hashes reused from the desktop. |
