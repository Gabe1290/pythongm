// Between a drawing editor and the picture file in the project: reading it with its exact pixels, and writing it a
// moment after the last stroke. Writing takes time (compression), so whoever needs the current files -- the zip,
// the draft, Test Game, the export, the next editor -- waits for project.settled().

import { IMAGE_TYPES, sha256 } from './asset_import.js';
import { decodePng, encodePng } from './png.js';
import { makeCanvas } from './image_probe.js';

const WRITE_AFTER_MS = 400;
const mimeOf = (path) => IMAGE_TYPES[path.split('.').pop().toLowerCase()] || 'image/png';

/** {width, height, data} of a picture file, or null. */
export async function readPicture(project, path) {
  const bytes = path && project.files.get(path);
  if (!bytes) return null;
  try {
    const exact = await decodePng(bytes);
    if (exact) return exact;
    const bitmap = await createImageBitmap(new Blob([bytes], { type: mimeOf(path) }));     // JPEG, GIF, unusual PNGs
    const g = makeCanvas(bitmap.width, bitmap.height).getContext('2d', { willReadFrequently: true });
    g.drawImage(bitmap, 0, 0);
    return { width: bitmap.width, height: bitmap.height, data: g.getImageData(0, 0, bitmap.width, bitmap.height).data };
  } catch { return null; }
}

/** Where the drawn picture goes: its own file when that is a PNG no other asset shows, else a new one with a free name. */
function targetPath(assets, kind, body) {
  const { files } = assets.project;
  const old = body.file_path;
  const shared = ['sprites', 'backgrounds'].some((k) => assets.names(k).some((n) => { const b = assets.get(k, n); return b !== body && b?.file_path === old; }));
  if (old?.toLowerCase().endsWith('.png') && !shared) return { path: old, remove: null };
  const taken = new Set([...files.keys()].map((p) => p.toLowerCase()));
  let path = `${kind}/${body.name}.png`;
  for (let i = 1; taken.has(path.toLowerCase()); i++) path = `${kind}/${body.name}_${i}.png`;
  return { path, remove: shared ? null : old };
}

/** current() -> the picture to write (never half a stroke). written() runs, and is waited for, after each write.
 *  Returns { changed(), flush() }: call changed() after every stroke. */
export function createPictureWriter(assets, kind, body, { current, written = () => {} }) {
  const { project } = assets;
  let dirty = false; let timer = 0; let running = null;
  const present = () => assets.has(kind, body.name) && assets.get(kind, body.name) === body;       // renamed: yes; deleted: no

  async function write() {
    try {
      while (dirty && present()) {
        dirty = false;
        const bytes = await encodePng(current());
        const hash = 'file_hash' in body ? await sha256(bytes) : undefined;
        if (!present()) break;
        const { path, remove } = targetPath(assets, kind, body);
        if (remove && remove !== path) project.files.delete(remove);
        body.file_path = path;
        if (hash) body.file_hash = hash;
        project.files.set(path, bytes);
        assets.touch(kind, body.name);
        await written();
      }
    } finally {
      running = null;
      project.writers.delete(flush);
    }
  }
  function flush() {
    clearTimeout(timer);
    running ??= write();
    return running;
  }
  return {
    changed() {
      dirty = true;
      project.writers.add(flush);
      clearTimeout(timer);
      timer = setTimeout(flush, WRITE_AFTER_MS);
    },
    flush,
  };
}
