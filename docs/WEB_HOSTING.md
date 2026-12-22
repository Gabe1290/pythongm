# Hosting the PyGameMaker web editor

For whoever puts the web editor online for a class: the project owner, a teacher, a school's IT person.
What the editor is and how students use it: the wiki page **Web Editor** (`wiki/Web-Editor.md`).
Design and history: `docs/WEB_IDE_LITE_PLAN.md`; working without internet and installing: `docs/WEB_OFFLINE_PLAN.md`.

## What there is to host

The `web/` folder of this repository, about 5.5 MB of ordinary files: HTML, JavaScript modules, JSON,
pictures and sounds. **There is no server program and no database.** Any web server that hands out files works.

- **Nothing a student makes is sent anywhere.** Projects stay in the student's browser (an autosaved draft)
  and in the `.zip` files they download with *Save Project*.
- **After one visit the editor works without internet** (see *Working without internet* below): the browser
  keeps a copy of the whole site.
- **Games that run Python code** (the *Execute Code* action, used by the match-3 samples) load Pyodide from
  `cdn.jsdelivr.net` when the game starts, as the desktop's own HTML5 export does, unless the device has
  downloaded Python from the editor's ☰ menu (*Make Python games work offline*, about 14 MB, served from the
  site's own `data/pyodide/` folder). If a school filter blocks `cdn.jsdelivr.net`, do that download once per
  device. The editor itself, Blockly and every other game never need it.
- `web/test/` and `web/package.json` are only for development and need not be published. They do no harm if they are.

Two address options teachers can put in their links:

| Add to the address | Effect |
|---|---|
| `?lang=fr` (or `de`, `es`, `it`, `pl`, `pt`, `ru`, `sl`, `uk`, `en`) | The editor's language. Without it, the language chosen last time is used, else the browser's. |
| `?edition=junior` | The junior blocks (fewer, simpler). Without it, the beginner edition is used. |

Both can be combined: `index.html?lang=fr&edition=junior`.

**Drafts belong to one address.** Browsers keep each site's storage apart, so an autosaved draft made at one
address is not visible at another, including the same editor on another port or host. Students who change
address (or computer, or browser) carry their work over as a `.zip`: *Save Project*, then *Open Project* at the
new address. Saved `.zip` files also open in the desktop PyGameMaker.

## 1. GitHub Pages (the project's own copy)

The repository holds a workflow, `.github/workflows/web-pages.yml`, that publishes `web/` to GitHub Pages.
**It never runs by itself.** Publishing is a deliberate step, so it runs only when someone with write access
starts it.

One-time set-up (repository owner):
1. *Settings → Pages → Build and deployment → Source:* **GitHub Actions**.

Each publish:
1. Make sure `main` holds the version you want (CI green; if desktop actions, events, editions or lessons
   changed, `python tools/gen_web_data.py` has been run and committed, which CI checks with `--check`).
2. *Actions → Publish web editor → Run workflow* (branch `main`).
3. The workflow runs the web editor's tests, copies `web/` without its tests (`tools/web_offline.py`, which
   refuses if the offline list is stale), adds the pinned Python runtime to `data/pyodide/`
   (`tools/web_pyodide.py`: those ~14 MB are not in git; it downloads the exact files the desktop pins and
   refuses any other), and publishes. The job page shows the address, which is expected to be
   `https://gabe1290.github.io/pythongm/`.
4. Students who already have the editor open see *"A new version of the editor is ready."* with a **Reload**
   button; nothing reloads under them (see *Updates* below).

Pushing to `main` does **not** update the published editor. Run the workflow again for that.

## 2. Any other static web host

A school web server, a teacher's own site, Netlify, Cloudflare Pages, an intranet share served over http:
copy the **contents** of `web/` to a folder on the host. It works at the site's root or in any sub-folder.
To copy exactly what GitHub Pages gets, Python runtime included:
`python3 tools/web_offline.py --site <folder>`, then `python3 tools/web_pyodide.py --site <folder>`.
Without the second command the editor works, but *Make Python games work offline* fails on that host.

The host must send `.js` files as JavaScript (`text/javascript` or `application/javascript`). Almost every web
server does. If the page stays blank and the browser console says a module was refused because of its "MIME
type", the server is sending `.js` as `text/plain`: fix its type table.

Use HTTPS where the host offers it. **The offline copy and installing need HTTPS** (browsers allow them only on
secure addresses); over plain http the editor still works, online only.

To update, replace the folder's contents with the new `web/`. Students' drafts survive an update, because the
address stays the same.

## 3. From a USB stick or a shared drive (no web host)

**Double-clicking `index.html` does not work.** Browsers refuse to load the editor's modules and data from a
file on disk: Chromium and Edge show a blank page, and Firefox starts but cannot load its data, so *New project*, the
samples and the lessons fail.
`tests/test_web_hosting.py` keeps this claim checked.

Instead, the folder carries a small launcher, `serve.py`, which needs Python 3.7 or newer on the computer:

1. Copy the `web/` folder onto the stick (or the drive).
2. On the computer, run `serve.py` from that folder:
   - Windows: `py serve.py` in a terminal opened in the folder (or double-click `serve.py` if `.py` files open with Python);
   - macOS and Linux: `python3 serve.py`.
3. The editor opens in the default browser at `http://127.0.0.1:8000/index.html`. Leave the launcher's window
   open while working; close it (or press Ctrl+C) to stop.

The launcher:
- serves only to this computer (`127.0.0.1`), never to the network;
- always sends the file types the editor needs. A plain `python -m http.server` can send `.js` as `text/plain`
  on Windows, taking the type from the registry, and the page then stays blank;
- uses port 8000, or another free port if 8000 is taken. A draft is tied to the address, port included, so if
  a draft seems to have vanished, close the other copy and restart the launcher.

The editor keeps no offline copy here (it is on the stick already, and a copy would only hide newer files).
For Python games without internet, run `python3 tools/web_pyodide.py --web` once before copying the folder
(it adds the runtime to it); then *Make Python games work offline* in the ☰ menu works from the stick.

There is no USB route on a **Chromebook** (it cannot run Python). Use a hosted copy there.

## 4. Reaching it from Google Sites

Google Sites cannot host the editor itself; it can only link to it or embed it.

- **A link or button that opens the editor in a new tab (recommended).** Everything works there: open, save,
  autosave, sound.
- **Insert → Embed → By URL (an iframe in the page).** The spike (W0 in the plan) found what changes inside an
  embedded frame. The browser's own file pickers are refused, so the editor's *Open Project* / *Save Project*
  (a file upload and a download) are the only way in and out, which is how the editor already works. A
  download needs the frame to allow downloads, and storage may be partitioned or blocked, in which case the
  editor says autosave is off. **What a real Google Site grants has not been tested yet** (unit W0b of the plan,
  a human step once a copy is published). Until it is, prefer the link.

## Working without internet

After the first visit to the editor's address (with a connection), the browser keeps a copy of every file of
the editor, about 5 MB: all ten languages, the lessons, Blockly, Test Game and Export. From then on the editor
opens and works at that address with no connection. While the network is gone, the toolbar shows an **Offline**
mark. The ☰ menu says *"Available offline (5.0 MB)."* once the copy is complete; if the network goes before it
is, the editor says *"Not ready to work offline yet…"* straight away, instead of failing later.

- **Keep it on this device**, in the ☰ menu, asks the browser not to clear the copy (and the drafts) when the
  disk fills up. Chrome often answers on its own; Firefox asks the user. The `.zip` stays the real save either way.
- **Python games** need the separate download described above, once per device.
- **Where it works:** at the editor's own address and in the installed app. **Not inside a Google Sites embed**
  (an embedded frame's storage is partitioned or blocked by the browser): the embed keeps working online. Not
  on the USB launcher's address either, which needs no copy.
- How it is built: a hand-written service worker (`web/sw.js`) and the generated list of files it keeps
  (`web/data/offline.json`, made by `tools/gen_web_data.py`).

### Updates

Each publish that changes any file is a new version. A browser with an older copy fetches the new one in the
background (on the next visit, and every hour while the editor stays open) and then shows *"A new version of
the editor is ready."*. **Reload** saves the draft at once and reopens the project and its tab in the new
version. If nobody presses it, the new version takes over the next time every tab of the editor is closed.
An unchanged publish shows nothing.

To force a fresh copy on one computer: press **Reload** on the notice; or close every tab of the editor and open
it again; or, as a last resort, clear the site's data in the browser (this also deletes the drafts: save `.zip`
files first). Adding `?sw=off` to the address opens the editor without its offline copy, for that visit.

## Installing it

On a Chromebook, and in Chrome or Edge on a computer, the editor can be installed as an app: its own window
without the address bar, and an icon on the shelf or in the app list. Use the install icon at the right of the
address bar, or *Install* in the browser's ⋮ menu (the wording varies with the version). It opens at the same
address, so it shares the drafts and the offline copy. On an iPad: Share → *Add to Home Screen*. Firefox on a
computer does not install web apps; the editor works in a tab there. The app's name, colours and icons come
from `web/manifest.webmanifest` and `web/icons/`, both made by `tools/gen_web_data.py`.

## Troubleshooting

| Symptom | Likely cause |
|---|---|
| Blank page | Opened from disk (`file://`): use `serve.py` or a host. Or the host sends `.js` as `text/plain`. |
| "Autosave is not available here" | The browser blocks storage: private mode, a sandboxed embed, or a policy. Save `.zip` files often. |
| A draft is missing | A different address, port, browser or computer, or the browser's data was cleared. Drafts do not travel; `.zip` files do. |
| A match-3 game does not start | `cdn.jsdelivr.net` is blocked or there is no internet, and this device has not done *Make Python games work offline*. |
| Old version after an update | The new one is waiting: press **Reload** on the notice, or close every tab of the editor. A forced reload (Ctrl+F5) shows the new version for that one load but leaves the offline copy as it was. |
| No offline copy, no install button | The address is plain http, a private window, or an embed. Use the editor's own https address. |
