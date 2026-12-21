// The in-memory project: every file of the project folder (as bytes) plus the parsed project.json.
// Principle: whatever the editor does not touch is saved back byte-for-byte, so the desktop IDE
// opens a project saved here with nothing lost (unknown keys, files of extensions, ...).

import { checkProjectFormat, ProjectTooNewError } from './project_format.js';
import { readZip, writeZip } from './zip.js';
import { Assets } from './assets.js';

export { ProjectTooNewError };

export class ProjectError extends Error {
  constructor(code, message) { super(message); this.name = 'ProjectError'; this.code = code; }
}

// Folders the desktop's own zip export leaves out (utils/project_compression.py): soft-deleted assets.
const DROPPED_PREFIXES = ['.trash/', '.trash_orphaned_files/', '__MACOSX/'];
const DROPPED_NAMES = new Set(['.DS_Store']);

const te = new TextEncoder();
const td = new TextDecoder();

function isDropped(name) {
  return DROPPED_PREFIXES.some((p) => name.startsWith(p)) || DROPPED_NAMES.has(name.split('/').pop());
}

/** Finds where project.json lives: at the root, or inside one single top-level folder. Returns the prefix. */
function findRoot(names) {
  if (names.includes('project.json')) return '';
  const nested = names.filter((n) => /^[^/]+\/project\.json$/.test(n));
  if (nested.length === 1) return nested[0].slice(0, -'project.json'.length);
  if (nested.length === 0) throw new ProjectError('no-project', 'This zip does not contain a project.json file.');
  throw new ProjectError('ambiguous', 'This zip contains several projects; open one project at a time.');
}

export class Project {
  /** files: Map<string, Uint8Array> already rooted at the project folder. Validates; never mutates `files`. */
  static fromFiles(files) {
    const raw = files.get('project.json');
    if (!raw) throw new ProjectError('no-project', 'This zip does not contain a project.json file.');
    let data;
    try { data = JSON.parse(td.decode(raw)); } catch (e) {
      throw new ProjectError('bad-json', 'project.json is damaged and cannot be read.');
    }
    if (data === null || typeof data !== 'object' || Array.isArray(data)) {
      throw new ProjectError('bad-json', 'project.json is not a project.');
    }
    checkProjectFormat(data);                      // throws ProjectTooNewError: nothing is kept, nothing can be saved over it
    return new Project(new Map(files), data);
  }

  static async fromZip(buffer) {
    const all = await readZip(buffer);
    const prefix = findRoot([...all.keys()]);
    const files = new Map();
    for (const [name, bytes] of all) {
      if (!name.startsWith(prefix)) continue;
      const rel = name.slice(prefix.length);
      if (!isDropped(rel)) files.set(rel, bytes);
    }
    return Project.fromFiles(files);
  }

  constructor(files, data) {
    this.files = files;
    this.data = data;              // parsed project.json; editors mutate it, then call touch()
    this.dirty = false;            // changed since opened / last saved
    this._dataTouched = false;     // project.json must be re-serialised
    this._listeners = new Set();
    this._assets = null;
    this.writers = new Set();      // pictures being drawn whose file is not written yet (picture_file.js)
  }

  /** The asset list/editing model (assets.js). `options` ({ actions }) only matters on the first call. */
  assets(options) {
    if (!this._assets) this._assets = new Assets(this, options);
    return this._assets;
  }

  get name() { return typeof this.data.name === 'string' && this.data.name ? this.data.name : 'project'; }

  /** { sprites: n, objects: n, rooms: n, ... } from project.json's asset tables. */
  assetCounts() {
    const out = {};
    const assets = this.data.assets && typeof this.data.assets === 'object' ? this.data.assets : {};
    for (const [kind, table] of Object.entries(assets)) {
      if (table && typeof table === 'object') out[kind] = Array.isArray(table) ? table.length : Object.keys(table).length;
    }
    return out;
  }

  onChange(fn) { this._listeners.add(fn); return () => this._listeners.delete(fn); }

  _changed() { this.dirty = true; for (const fn of this._listeners) fn(this); }

  /** Call after mutating `data`. */
  touch() { this._dataTouched = true; this._changed(); }

  setFile(path, bytes) { this.files.set(path, bytes); this._changed(); }

  removeFile(path) { this.files.delete(path); this._changed(); }

  /** Resolves when every drawn picture is in `files`. Wait for it before toFiles(). */
  async settled() { for (const flush of [...this.writers]) await flush(); }

  /** The files to save: untouched ones verbatim; project.json re-serialised only if it was touched. */
  toFiles() {
    this._assets?.commit();
    const out = new Map(this.files);
    if (this._dataTouched) out.set('project.json', te.encode(JSON.stringify(this.data, null, 2)));
    return out;
  }

  async toZip(opts) { await this.settled(); return writeZip(this.toFiles(), opts); }

  markSaved() { this.dirty = false; }

  /** File name for a download. */
  get zipFileName() { return (this.name.replace(/[<>:"/\\|?*\x00-\x1f]/g, '_').trim().replace(/[. ]+$/, '') || 'project') + '.zip'; }
}
