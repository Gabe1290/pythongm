# Web editor — hand-test checklist

Live site: https://gabe1290.github.io/pythongm/ — or the newest local copy:
`python3 web/serve.py` (the Blockly *Applies to* field is only in the local copy
until the next publish). Use one desktop browser, then repeat the starred (★)
items in a second browser and on a tablet or phone.

## Start and projects
- [ ] ★ The page opens without errors; the Welcome tab shows
- [ ] **New Project** → a project with a starter room
- [ ] **Open Project** with a desktop `.zip` (e.g. an exported example) → every asset is listed
- [ ] Drop a `.zip` onto the page → it opens
- [ ] Reload the page mid-edit → "Unsaved work found" → **Restore it** brings the work back
- [ ] **Save Project** downloads a `.zip`; it opens in the desktop PyGameMaker

## Layout
- [ ] ★ The asset tree: click opens, **+** makes an asset, right-click (long-press on touch) → Rename / Delete
- [ ] Properties pane: Rename / Delete; an open room's size and colour change
- [ ] Panes resize by dragging; editor tabs open and close
- [ ] ★ Under 1100 px wide the tree and Properties become drawers
- [ ] ☰ menu: Language (try French: accents correct), Theme Default / Light / Dark

## Editors
- [ ] Sprite: draw, import a PNG, frames and origin, the picture shows in the tree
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
- [ ] After a new publish: "A new version of the editor is ready" → **Reload** keeps the draft

## Notes
Problems found (what, where, browser):

-
