// Importing pictures and sounds (W8). The asset made here has the shape core/asset_manager.py writes
// (_create_asset_data, update_sprite_animation) at the same paths, so the desktop opens it as its own.
// Drawing on a picture: sprite_editor.js.

import { AssetError } from './assets.js';
import { uniqueAssetName, validateAssetName, isIntegerLikeName } from './asset_name.js';
import { t } from './i18n.js';
import { encodePng } from './png.js';
import { blankPicture } from './paint_tools.js';
import { sheetFields } from './sprite_sheet.js';

// Only what both the desktop and a browser can read (the desktop's tga/flac/aac would not play or show here).
export const IMAGE_TYPES = { png: 'image/png', jpg: 'image/jpeg', jpeg: 'image/jpeg', gif: 'image/gif', bmp: 'image/bmp', webp: 'image/webp' };
export const SOUND_TYPES = { wav: 'audio/wav', mp3: 'audio/mpeg', ogg: 'audio/ogg', m4a: 'audio/mp4' };
export const ACCEPT = [...Object.keys(IMAGE_TYPES), ...Object.keys(SOUND_TYPES)].map((e) => `.${e}`).join(',');
// Everything is kept in the browser and embedded in the game page, so one file may not be huge.
export const LIMITS = { imageBytes: 4 * 1024 * 1024, imageSide: 4096, soundBytes: 10 * 1024 * 1024 };

const extOf = (file) => (file.includes('.') ? file.slice(file.lastIndexOf('.') + 1).toLowerCase() : '');

/** The desktop's size for a new background: that of a new room (core/room_defaults.py). */
export const NEW_BACKGROUND = { width: 640, height: 480 };

/** 'sprites', 'sounds', or null for a file that is neither. */
export function kindOfFile(fileName) {
  const ext = extOf(fileName);
  if (Object.hasOwn(IMAGE_TYPES, ext)) return 'sprites';
  if (Object.hasOwn(SOUND_TYPES, ext)) return 'sounds';
  return null;
}

/** A usable asset name from a file name ("My hero?.png" -> "My hero_", "12.png" -> "sprite_12"). */
export function nameFromFile(fileName, kind) {
  const prefix = kind.slice(0, -1);
  let name = fileName.replace(/\.[^.]*$/, '').replace(/[<>:"/\\|?*\x00-\x1f]/g, '_');
  name = [...name].slice(0, 90).join('').replace(/^[\s.]+|[\s.]+$/g, '');
  if (!name) return prefix;
  if (isIntegerLikeName(name) || !validateAssetName(name).valid) return `${prefix}_${name}`;
  return name;
}

function freeName(assets, kind, base, ext) {
  const files = new Set([...assets.project.files.keys()].map((p) => p.toLowerCase()));
  const taken = assets.takenNames(kind);
  for (;;) {
    const name = uniqueAssetName(base, taken);
    const paths = [`${kind}/${name}.${ext}`, `${kind}/${name}.json`, `thumbnails/${name}_thumb.png`];
    if (!paths.some((p) => files.has(p.toLowerCase()))) return name;
    taken.push(name);                                      // a file left behind by something else
  }
}

export async function sha256(bytes) {
  if (!globalThis.crypto?.subtle) return undefined;        // only on https/localhost; the field is informative
  const hash = await crypto.subtle.digest('SHA-256', bytes);
  return [...new Uint8Array(hash)].map((b) => b.toString(16).padStart(2, '0')).join('');
}

/**
 * Adds the file as a new sprite or sound; a picture becomes a background when picturesAs says so. Returns { kind, name }.
 * probe(bytes, mime) -> {width, height} reads a picture; thumbnail(bytes, mime, w, h) -> PNG bytes is optional.
 */
export async function importFile(assets, fileName, bytes, { probe, thumbnail, picturesAs = 'sprites' } = {}) {
  const isPicture = kindOfFile(fileName) === 'sprites';
  const kind = isPicture ? picturesAs : kindOfFile(fileName);
  if (!kind) throw new AssetError('type', t('import_type', { file: fileName }));
  const ext = extOf(fileName);
  const max = isPicture ? LIMITS.imageBytes : LIMITS.soundBytes;
  if (!bytes.length) throw new AssetError('empty', t('import_unreadable', { file: fileName }));
  if (bytes.length > max) throw new AssetError('too-big', t('import_big', { file: fileName, mb: max / 1048576 }));

  let size = null;
  if (isPicture) {
    try { size = await probe(bytes, IMAGE_TYPES[ext]); } catch { size = null; }
    if (!size?.width || !size?.height) throw new AssetError('unreadable', t('import_unreadable', { file: fileName }));
    if (size.width > LIMITS.imageSide || size.height > LIMITS.imageSide) {
      throw new AssetError('too-large', t('import_large', { file: fileName, side: LIMITS.imageSide }));
    }
  }
  const hash = await sha256(bytes);

  // no await between choosing the name and taking it (two imports may be running)
  const name = freeName(assets, kind, nameFromFile(fileName, kind), ext);
  const path = `${kind}/${name}.${ext}`;
  const stamp = assets.now();
  const data = { name, asset_type: kind.slice(0, -1), file_path: path, imported: true, created: stamp, modified: stamp };
  if (hash) data.file_hash = hash;
  if (kind === 'backgrounds') {
    Object.assign(data, { width: size.width, height: size.height, tile_horizontal: false, tile_vertical: false });
  } else if (size) {
    Object.assign(data, { width: size.width, height: size.height, frame_width: size.width, frame_height: size.height,
      origin_x: Math.floor(size.width / 2), origin_y: Math.floor(size.height / 2), frames: 1, speed: 10.0, animation_type: 'single' });
  } else {
    Object.assign(data, { length: 0.0, volume: 1.0, loop: false });
  }
  assets.add(kind, name, data);
  assets.project.setFile(path, bytes);
  if (isPicture) await refreshThumbnail(assets, name, thumbnail, kind);
  return { kind, name };
}

/** An empty sprite to draw on: the desktop's Create Sprite (_new_blank_sprite_data). Returns the name used. */
export function drawNewSprite(assets, rawName, side = 32) {
  return drawNew(assets, 'sprites', rawName, side, side, { ...sheetFields(1, side, side), origin_x: side / 2, origin_y: side / 2, precise: false, speed: 10.0 });
}

/** An empty background to draw on. Returns the name used. */
export function drawNewBackground(assets, rawName, { width, height } = NEW_BACKGROUND) {
  return drawNew(assets, 'backgrounds', rawName, width, height, { width, height, tile_horizontal: false, tile_vertical: false });
}

async function drawNew(assets, kind, rawName, width, height, fields) {
  const png = await encodePng(blankPicture(width, height));
  const v = assets.validateNewName(kind, rawName);
  if (!v.valid) throw new AssetError(v.code, v.message);
  const path = `${kind}/${v.name}.png`;
  if ([...assets.project.files.keys()].some((p) => p.toLowerCase() === path.toLowerCase())) throw new AssetError('file-exists', t('fileExists', { file: path }));
  const stamp = assets.now();
  assets.add(kind, v.name, { name: v.name, asset_type: kind.slice(0, -1), file_path: path, ...fields, imported: true, created: stamp, modified: stamp });
  assets.project.setFile(path, png);
  return v.name;
}

/** (Re)draws the small picture the desktop's asset tree shows: the first frame only, or the whole background. */
export async function refreshThumbnail(assets, name, thumbnail, kind = 'sprites') {
  const body = assets.get(kind, name);
  const bytes = body && assets.project.files.get(body.file_path);
  if (!bytes || !thumbnail) return;
  let png;
  try { png = await thumbnail(bytes, IMAGE_TYPES[extOf(body.file_path)], body.frame_width, body.frame_height); } catch { return; }
  if (!png || assets.get(kind, name) !== body) return;       // renamed or deleted meanwhile
  const path = body.thumbnail || `thumbnails/${body.name}_thumb.png`;
  assets.project.setFile(path, png);
  if (body.thumbnail !== path) { body.thumbnail = path; assets.touch(kind, name); }
}

const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, Math.round(Number(v)) || 0));

/** Cut the picture into `frames` frames side by side (the origin moves to the middle of a frame, as on the
 *  desktop) and/or set the speed. */
export function setAnimation(assets, name, { frames, speed }) {
  const body = assets.get('sprites', name);
  const width = Number(body.width) || Number(body.frame_width) || 1;
  const height = Number(body.height) || Number(body.frame_height) || 1;
  if (frames !== undefined) {
    const n = clamp(frames, 1, width);
    if (n !== (Number(body.frames) || 1)) {
      body.frames = n;
      body.frame_width = Math.floor(width / n);
      body.frame_height = height;
      body.animation_type = n > 1 ? 'strip_h' : 'single';
      body.origin_x = Math.floor(body.frame_width / 2);
      body.origin_y = Math.floor(height / 2);
    }
  }
  if (speed !== undefined) body.speed = Math.min(120, Math.max(0, Number(speed) || 0));
  assets.touch('sprites', name);
}

/** The point of the picture that sits at an instance's x, y. */
export function setOrigin(assets, name, x, y) {
  const body = assets.get('sprites', name);
  body.origin_x = clamp(x, 0, Number(body.frame_width) || Number(body.width) || 0);
  body.origin_y = clamp(y, 0, Number(body.frame_height) || Number(body.height) || 0);
  assets.touch('sprites', name);
}
