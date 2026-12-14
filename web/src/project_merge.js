// The side-file merge kernels: a port of utils/project_file_merge.py. A project keeps the heavy part of a room,
// object and sprite in <kind>/<name>.json; project.json holds a summary that may be stale. The kernels say which
// keys of the side file win -- exactly the desktop's, so the editor, the engine (Play) and the desktop agree on
// what an asset contains. tests/test_web_assets.py pins every list to the Python source.

export const ROOM_FILE_KEYS = ['width', 'height', 'background_color', 'background_image', 'tile_horizontal', 'tile_vertical',
  'bg_hspeed', 'bg_vspeed', 'bg_stretch', 'backgrounds', 'tiles', 'views_enabled', 'enable_views', 'views',
  'persistent', 'creation_code'];
export const OBJECT_FILE_KEYS = ['events', 'sprite', 'visible', 'solid', 'persistent', 'depth', 'parent', 'mask',
  'imported', 'created', 'modified', 'remember_destroyed'];
export const SPRITE_FILE_KEYS = ['frames', 'width', 'height', 'origin_x', 'origin_y', 'collision_mask',
  'bbox_left', 'bbox_right', 'bbox_top', 'bbox_bottom', 'precise', 'frame_width', 'frame_height', 'animation_type',
  'speed', 'imported', 'created', 'modified', 'file_path', 'thumbnail', 'image_file'];

const copyKeys = (dst, src, keys) => { for (const k of keys) if (k in src) dst[k] = src[k]; };

/** Merge rooms/<name>.json into the room dict; returns the instance count when the file had instances, else null. */
export function mergeRoomFile(room, file) {
  let count = null;
  if ('instances' in file) { room.instances = file.instances; count = room.instances.length; }
  copyKeys(room, file, ROOM_FILE_KEYS);
  return count;
}

export function mergeObjectFile(object, file) {
  copyKeys(object, file, OBJECT_FILE_KEYS);
  return Object.keys(file.events || {}).length;
}

export function mergeSpriteFile(sprite, file) { copyKeys(sprite, file, SPRITE_FILE_KEYS); }

/** The keys of each kind's side file that the kernels know about (so the others can be carried along untouched). */
export const KNOWN_FILE_KEYS = {
  rooms: new Set(['instances', ...ROOM_FILE_KEYS]),
  objects: new Set(OBJECT_FILE_KEYS),
  sprites: new Set(SPRITE_FILE_KEYS),
};

export const MERGERS = { rooms: mergeRoomFile, objects: mergeObjectFile, sprites: mergeSpriteFile };
