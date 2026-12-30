// The asset list of an open project: objects, sprites, rooms, sounds, backgrounds, fonts -- list, create, rename, delete.
//
// A project stores an asset twice: a summary in project.json and (for rooms, objects, sprites) the full body in
// <kind>/<name>.json. This model works on the MERGED body (what the engine and the desktop see, via the kernels in
// project_merge.js) and, on commit(), writes both places back the way the desktop saves them
// (ProjectManager._prepare_project_data_for_save): rooms always keep instances in their own file; objects and
// sprites do when the project already has an objects/ or sprites/ folder. Assets nobody touched are never rewritten.

import { t } from './i18n.js';
import { validateNewAssetName, uniqueAssetName } from './asset_name.js';
import { KNOWN_FILE_KEYS, MERGERS } from './project_merge.js';
import { findReferences, paramTypesFrom, renameReferences } from './references.js';

export const KINDS = ['objects', 'sprites', 'rooms', 'sounds', 'backgrounds', 'scripts', 'fonts'];
const SIDE_KINDS = ['objects', 'rooms', 'sprites'];
// The HTML5 game keeps both in one table, so a sprite and a background may not share a name.
const PICTURES = ['sprites', 'backgrounds'];
const SINGULAR = { objects: 'object', rooms: 'room', sprites: 'sprite', sounds: 'sound', backgrounds: 'background', scripts: 'script', fonts: 'font' };

const te = new TextEncoder();
const td = new TextDecoder();
const isObj = (v) => v !== null && typeof v === 'object' && !Array.isArray(v);
const sideFile = (kind, name) => `${kind}/${name}.json`;

export class AssetError extends Error {
  constructor(code, message) { super(message); this.name = 'AssetError'; this.code = code; }
}

// The shapes the desktop's Create menu gives a new asset (core/ide/_assets.py create_asset_with_data).
const TEMPLATES = {
  objects: (name) => ({ name, sprite: '', visible: true, solid: false, persistent: false, asset_type: 'object', imported: true, events: {} }),
  rooms: (name) => ({ name, width: 640, height: 480, background_color: '#87CEEB', views_enabled: false, instances: [], asset_type: 'room', imported: true }),
  // core/asset_manager.py create_asset("fonts"): a reference to an installed font, kept in project.json only
  fonts: (name) => ({ name, asset_type: 'font', imported: true, font_name: 'Arial', size: 12, bold: false, italic: false, charset: 'ascii' }),
  // core/asset_manager.py NEW_SCRIPT_FIELDS: Python, which is what Execute Script runs on every target
  scripts: (name) => ({ name, asset_type: 'script', imported: true, code: '# Script code goes here\n', language: 'python' }),
};

export class Assets {
  /** project: a Project (project.js). actions: web/data/actions.json's "actions" array (parameter types for references). */
  constructor(project, { actions = [], now = () => new Date().toISOString() } = {}) {
    this.project = project;
    this.now = now;
    this.paramTypes = paramTypesFrom(actions);
    this.bodies = {};                  // kind -> Map(name -> merged body), loaded on first use
    this.extra = new Map();            // "kind/name" -> side-file keys the kernels do not know (carried through)
    this.touched = new Set();          // "kind/name" whose side file / summary must be rewritten
    const paths = [...project.files.keys()];
    this.hasDir = { objects: paths.some((p) => p.startsWith('objects/')), sprites: paths.some((p) => p.startsWith('sprites/')) };
  }

  get table() {
    const data = this.project.data;
    if (!isObj(data.assets)) data.assets = {};
    return data.assets;
  }

  _bucket(kind) {
    const assets = this.table;
    if (!isObj(assets[kind])) assets[kind] = {};
    return assets[kind];
  }

  names(kind) { return Object.keys(isObj(this.table[kind]) ? this.table[kind] : {}); }

  has(kind, name) { return Object.hasOwn(isObj(this.table[kind]) ? this.table[kind] : {}, name); }

  /** The merged body of an asset (mutate it, then call touch). Sounds and backgrounds are the project.json entry itself. */
  get(kind, name) {
    if (!this.has(kind, name)) return undefined;
    if (!SIDE_KINDS.includes(kind)) return this.table[kind][name];
    return this._loaded(kind).get(name);
  }

  _loaded(kind) {
    if (!this.bodies[kind]) {
      const map = new Map();
      for (const [name, entry] of Object.entries(this._bucket(kind))) map.set(name, this._merge(kind, name, entry));
      this.bodies[kind] = map;
    }
    return this.bodies[kind];
  }

  _merge(kind, name, entry) {
    const body = isObj(entry) ? structuredClone(entry) : { name, asset_type: SINGULAR[kind] };
    delete body._external_file;
    const bytes = this.project.files.get(sideFile(kind, name));
    if (bytes) {
      try {
        const file = JSON.parse(td.decode(bytes));
        if (isObj(file)) {
          MERGERS[kind](body, file);
          const extra = Object.fromEntries(Object.entries(file).filter(([k]) => !KNOWN_FILE_KEYS[kind].has(k) && !(k in body) && k !== '_external_file'));
          if (Object.keys(extra).length) this.extra.set(`${kind}/${name}`, extra);
        }
      } catch (e) { /* a damaged side file: the summary in project.json is all there is */ }
    }
    return body;
  }

  /** {name, ...} for each asset of a kind, in project order. */
  list(kind) { return this.names(kind).map((name) => ({ name, body: this.get(kind, name) })); }

  /** Call after changing a body returned by get(). */
  touch(kind, name) {
    this.touched.add(`${kind}/${name}`);
    const body = this.get(kind, name);
    if (body && 'modified' in body) body.modified = this.now();
    this.project.touch();
  }

  /** The names a new asset of this kind may not use; `except`: the asset being renamed. */
  takenNames(kind, except = null) {
    return (PICTURES.includes(kind) ? PICTURES : [kind]).flatMap((k) => this.names(k).filter((n) => k !== kind || n !== except));
  }

  uniqueName(kind, base) { return uniqueAssetName(base, this.takenNames(kind)); }

  validateNewName(kind, name, except = null) {
    return validateNewAssetName(name, this.takenNames(kind, except));
  }

  _context() {
    return { objects: this._loaded('objects'), rooms: this._loaded('rooms'), paramTypes: this.paramTypes, isBackground: (name) => this.has('backgrounds', name) };
  }

  /** Where an asset is used: [{holderKind, holder, where}]. */
  usages(kind, name) {
    return findReferences(this._context(), kind, name).map(({ holderKind, holder, where }) => ({ holderKind, holder, where }));
  }

  /** New object, room or font (pictures and sounds: asset_import.js). Returns the name used. */
  create(kind, rawName) {
    if (!TEMPLATES[kind]) throw new AssetError('kind', `cannot create a ${kind} asset here`);
    const v = this.validateNewName(kind, rawName);
    if (!v.valid) throw new AssetError(v.code, v.message);
    if (!SIDE_KINDS.includes(kind)) {             // a font or script: its project.json entry is the whole asset
      this._bucket(kind)[v.name] = { ...TEMPLATES[kind](v.name), created: this.now(), modified: this.now() };
      this.project.touch();
      return v.name;
    }
    this._bucket(kind)[v.name] = {};              // reserves the position; commit() writes the real entry
    this._loaded(kind).set(v.name, TEMPLATES[kind](v.name));
    this.touched.add(`${kind}/${v.name}`);
    this.project.touch();
    return v.name;
  }

  /** Put an already-built asset (a sprite, background or sound) into the project. The name must be free. */
  add(kind, name, data) {
    this._bucket(kind)[name] = SIDE_KINDS.includes(kind) ? {} : data;
    if (SIDE_KINDS.includes(kind)) {
      this._loaded(kind).set(name, data);
      this.touched.add(`${kind}/${name}`);
    }
    this.project.touch();
  }

  /** Rename an asset and every reference to it. Returns { objects: [...], rooms: [...] } of the other assets changed. */
  rename(kind, oldName, rawNew) {
    if (!this.has(kind, oldName)) throw new AssetError('missing', `no ${SINGULAR[kind]} called ${oldName}`);
    if (typeof rawNew === 'string' && rawNew.trim() === oldName) return { objects: [], rooms: [] };
    const v = this.validateNewName(kind, rawNew, oldName);
    if (!v.valid) throw new AssetError(v.code, v.message);
    const newName = v.name;

    const body = this.get(kind, oldName);
    this._renameFiles(kind, oldName, newName, body);
    body.name = newName;
    if ('modified' in body) body.modified = this.now();

    // rebuild the tables in place so the asset keeps its position (for rooms the order IS the room order)
    const rekey = (obj) => Object.fromEntries(Object.entries(obj).map(([k, val]) => [k === oldName ? newName : k, val]));
    this.table[kind] = rekey(this._bucket(kind));
    if (this.bodies[kind]) this.bodies[kind] = new Map([...this.bodies[kind]].map(([k, val]) => [k === oldName ? newName : k, val]));
    const extra = this.extra.get(`${kind}/${oldName}`);
    if (extra) { this.extra.delete(`${kind}/${oldName}`); this.extra.set(`${kind}/${newName}`, extra); }
    this.touched.delete(`${kind}/${oldName}`);
    this.touched.add(`${kind}/${newName}`);

    const changed = renameReferences(this._context(), kind, oldName, newName);
    for (const [holderKind, names] of Object.entries(changed)) {
      for (const n of names) {
        const holder = this._loaded(holderKind).get(n);
        if (holder && 'modified' in holder) holder.modified = this.now();
        this.touched.add(`${holderKind}/${n}`);
      }
    }
    this.project.touch();
    return { objects: [...changed.objects], rooms: [...changed.rooms] };
  }

  /** Move the files an asset owns (its image/sound, thumbnail, side file) to the new name. */
  _renameFiles(kind, oldName, newName, body) {
    const files = this.project.files;
    const move = (from, to) => { files.set(to, files.get(from)); files.delete(from); };
    let main = body.file_path && files.has(body.file_path) ? body.file_path : null;
    if (!main) {                                  // an asset whose recorded path is stale: find <kind>/<old>.<ext> by its stem
      main = [...files.keys()].find((p) => p.startsWith(`${kind}/`) && !p.slice(kind.length + 1).includes('/')
        && p.slice(kind.length + 1).replace(/\.[^.]+$/, '') === oldName && !p.endsWith('.json')) || null;
    }
    if (main) {
      const dir = main.slice(0, main.lastIndexOf('/') + 1);
      const ext = main.includes('.') ? main.slice(main.lastIndexOf('.')) : '';
      if (files.has(`${dir}${newName}${ext}`)) throw new AssetError('file-exists', t('fileExists', { file: `${dir}${newName}${ext}` }));
      move(main, `${dir}${newName}${ext}`);
      body.file_path = `${dir}${newName}${ext}`;
    }
    if (body.thumbnail && files.has(body.thumbnail)) {
      const dir = body.thumbnail.slice(0, body.thumbnail.lastIndexOf('/') + 1);
      move(body.thumbnail, `${dir}${newName}_thumb.png`);
      body.thumbnail = `${dir}${newName}_thumb.png`;
    }
    const old = sideFile(kind, oldName);
    if (SIDE_KINDS.includes(kind) && files.has(old)) files.delete(old);     // the renamed asset's file is rewritten by commit()
  }

  /** Delete an asset and its files. Deleting a sprite blanks it in the objects that use it (as the desktop does).
   *  Other references are left (the desktop leaves them too); usages() tells the caller what they are beforehand.
   *  Returns { cleared: [{object, field}] }. */
  remove(kind, name) {
    if (!this.has(kind, name)) throw new AssetError('missing', `no ${SINGULAR[kind]} called ${name}`);
    const body = this.get(kind, name);
    const files = this.project.files;
    const cleared = [];
    if (kind === 'sprites') {
      for (const [objName, obj] of this._loaded('objects')) {
        if (obj.sprite === name) { obj.sprite = ''; cleared.push({ object: objName, field: 'sprite' }); this.touched.add(`objects/${objName}`); }
      }
    }
    for (const p of [body.file_path, body.thumbnail, sideFile(kind, name)]) if (p) files.delete(p);
    delete this.table[kind][name];
    this.bodies[kind]?.delete(name);
    this.extra.delete(`${kind}/${name}`);
    this.touched.delete(`${kind}/${name}`);
    this.project.touch();
    return { cleared };
  }

  _summary(kind, name, body) {
    if (kind === 'rooms') return { ...structuredClone(body), instance_count: (body.instances || []).length, instances: [], _external_file: sideFile(kind, name) };
    if (kind === 'objects' && this.hasDir.objects) return { ...structuredClone(body), events: {}, _external_file: sideFile(kind, name) };
    if (kind === 'sprites' && this.hasDir.sprites) return { name: body.name || name, asset_type: body.asset_type || 'sprite', _external_file: sideFile(kind, name) };
    return structuredClone(body);
  }

  _usesSideFile(kind) { return kind === 'rooms' || (kind === 'objects' && this.hasDir.objects) || (kind === 'sprites' && this.hasDir.sprites); }

  /** Write everything that changed into project.files / project.data. Safe to call repeatedly. */
  commit() {
    let changed = false;
    for (const key of this.touched) {
      const [kind, ...rest] = key.split('/');
      const name = rest.join('/');
      if (!SIDE_KINDS.includes(kind) || !this.has(kind, name)) continue;
      const body = this._loaded(kind).get(name);
      if (!body) continue;
      this._bucket(kind)[name] = this._summary(kind, name, body);
      if (this._usesSideFile(kind)) {
        const full = { ...(this.extra.get(key) || {}), ...structuredClone(body) };
        if (kind === 'rooms') full.instance_count = (body.instances || []).length;
        this.project.files.set(sideFile(kind, name), te.encode(JSON.stringify(full, null, 2)));
      }
      changed = true;
    }
    this.touched.clear();
    if (changed) this.project._dataTouched = true;
    return changed;
  }
}
