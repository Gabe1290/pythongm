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
  kind_objects: 'Objects', kind_sprites: 'Sprites', kind_rooms: 'Rooms', kind_sounds: 'Sounds', kind_backgrounds: 'Backgrounds',
  play: '▶ Play', stop: '■ Stop', playFailed: 'The game could not be started: {detail}',
  tabBlocks: 'Blocks', tabList: 'List',
  edit: 'Edit', close: 'Close', editing: 'Object: {name}', editorFailed: 'The editor could not be opened: {detail}', editingRoom: 'Room: {name}',
  new: 'New', rename: 'Rename', delete: 'Delete',
  newName: 'Name of the new {kind}:',
  renameTo: 'New name for {name}:',
  deleteAsk: 'Delete {name}? This cannot be undone here.',
  deleteUsed: '{name} is used in {n} place(s). Delete it anyway? This cannot be undone here.',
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
  name_empty: 'Asset name cannot be empty.',
  name_chars: 'Asset name contains invalid characters: {chars}',
  name_reserved: "'{name}' is a reserved system name.",
  name_long: 'Asset name is too long (maximum 100 characters).',
  name_dot: 'Asset name cannot start or end with a dot.',
  name_digits: 'A name cannot be made only of digits; add a letter (for example room_1).',
  name_exists: 'An asset called "{name}" already exists.',
  name_exists_case: 'A name differing only by capital letters already exists ("{other}"); choose another name.',
};

export function t(key, vars = {}) {
  const text = EN[key] ?? key;
  return text.replace(/\{(\w+)\}/g, (m, k) => (k in vars ? String(vars[k]) : m));
}
