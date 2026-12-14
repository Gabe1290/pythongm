// All text shown to the user goes through t(). English only for now; the translation pass is unit W10
// (docs/WEB_IDE_LITE_PLAN.md), which will add the other languages here.

const EN = {
  title: 'PyGameMaker Web',
  open: 'Open a project (.zip)',
  save: 'Save as .zip',
  dropHint: 'or drop a project .zip here',
  noProject: 'No project open yet.',
  summary: '{name}: {counts}',
  noAssets: 'no assets',
  saved: 'Saved {file}.',
  unsaved: 'Unsaved changes',
  discardChanges: 'The open project has unsaved changes. Open another project and lose them?',
  keepsInBrowser: 'Your work is kept in this browser while you edit. Use "Save as .zip" to keep a copy; the zip also opens in the desktop PyGameMaker.',
  autosaveOn: 'Autosave: on',
  autosaveOff: 'Autosave is not available here, so save a .zip often.',
  recoverTitle: 'Unsaved work found',
  recoverText: 'A project called "{name}" was kept in this browser ({when}).',
  recover: 'Restore it',
  discard: 'Discard',
  tooNew: 'This project was saved by a newer version of PyGameMaker (format {fmt}); this editor understands up to {max}. It was not opened, so nothing can be overwritten.',
  noProjectJson: 'This zip does not contain a project.json file.',
  ambiguous: 'This zip contains several projects; open one project at a time.',
  badJson: 'project.json is damaged and cannot be read.',
  badZip: 'This file could not be read as a zip: {detail}',
  readError: 'Could not open this file.',
};

export function t(key, vars = {}) {
  const text = EN[key] ?? key;
  return text.replace(/\{(\w+)\}/g, (m, k) => (k in vars ? String(vars[k]) : m));
}
