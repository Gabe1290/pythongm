# Web editor — hand-test checklist

Live site: https://gabe1290.github.io/pythongm/ (or a local copy with
`python3 web/serve.py`, for changes not yet published). Use one desktop browser,
then repeat the starred (★) items in a second browser and on a tablet or phone.

## Start and projects
- [X] ★ The page opens without errors; the Welcome tab shows
- [X] **New Project** → a project with a starter room
- [X] **Open Project** with a desktop `.zip` (e.g. an exported example) → every asset is listed
- [X] Drop a `.zip` onto the page → it opens
- [X] Reload the page mid-edit → "Unsaved work found" → **Restore it** brings the work back
- [x] **Save Project** downloads a `.zip`; it opens in the desktop PyGameMaker

## Layout
- [x] ★ The asset tree: click opens, **+** makes an asset, right-click (long-press on touch) → Rename / Delete
- [x] Properties pane: Rename / Delete; an open room's size and colour change
- [x] Panes resize by dragging; editor tabs open and close
- [x] ★ Under 1100 px wide the tree and Properties become drawers
- [x] ☰ menu: Language (try French: accents correct), Theme Default / Light / Dark

## Editors
- [x] Sprite: draw, import a PNG, frames and origin, the picture shows in the tree
- [ ] Background: draw and save; it shows in a room
- [ ] Room: place instances, drag-paint along a grid, delete, change size
- [ ] Object: Sprite / Visible / Solid / Parent; **Blocks** tab adds events and actions; **List** tab shows the same
- [ ] Blocks: Change Instance → **Applies to** Self / Other / Object (the object list appears only for Object); survives a save and reopen
- [ ] Import a picture and a sound (**Import pictures or sounds**)

## Play and export
- [ ] ★ **Test Game** runs; keyboard works; **Stop** ends it
- [ ] A game with a Show message / End Game shows its dialog
- [ ] **Export as HTML5…** → the file plays when opened on its own

## Tutorials
- [ ] **Tutorials** panel: pages turn, **Add this lesson's pictures** works, text size buttons work
- [ ] Follow Lesson 1 to the end in French

## Offline and install
- [ ] ☰ shows "Available offline"; turn the network off, reload → the editor still opens, **Offline** mark shows
- [ ] **Make Python games work offline** downloads; a Python game then plays without network
- [ ] ★ Install the editor (browser's install button) → it opens as an app
- [X] After a new publish: "A new version of the editor is ready" → **Reload** keeps the draft

## On a phone (a real one: emulation cannot show these)
- [ ] The toolbar is one row; ☰ holds **New Project**, **Open Project**, **Export as HTML5…**, **Import pictures or sounds**, **Tutorials**, and each works from there
- [ ] Turning the phone sideways and back keeps everything usable; nothing hides under a notch or the address bar
- [ ] Tapping a text field does not zoom the page (iPhone Safari)
- [ ] The on-screen keyboard does not hide the field being typed in (a room's width, a sprite's name)
- [ ] Object: **Properties ▸** opens the settings; dragging a block moves the block, not the page
- [ ] Tutorials cover the editor; **Back to the editor** / **📖 Show the lesson** return to the same page
- [ ] Sprite: tools and colours scroll sideways, **More ▸** opens the settings and frames; drawing with a finger works
- [ ] Room: one finger places objects; **✋ Scroll** or two fingers move the view
- [ ] **Test Game**: the arrows are on screen under the game; the game sound plays
- [ ] The installed editor (home-screen app) does the same

## Notes
Problems found (what, where, browser):

-
