// Who refers to an asset by name, and renaming those references: a port of AssetManager._update_asset_references
// (core/asset_manager.py) -- one traversal serves both "rename" and "who uses this?".
//
// What the desktop finds, this finds (tests/test_web_assets.py compares the two on shared fixtures). It also
// finds more, never less: parameters are matched by their declared type (web/data/actions.json) as well as by the
// names the desktop hard-codes, branches nested under sub_actions/actions are walked, and events are searched at
// any depth. A reference the desktop misses is a bug there, not a behaviour to copy.
//
// ctx = { objects: Map(name -> body), rooms: Map(name -> body), paramTypes: Map(action -> Map(param -> type)),
//         isBackground(name) -> whether the project has a background of that name }

const NESTED = ['then_actions', 'else_actions', 'sub_actions', 'actions'];
// the parameter names the desktop treats as references to each kind
const KEYS_BY_KIND = {
  sprites: ['sprite'], sounds: ['sound', 'music'], rooms: ['room'],
  objects: ['object', 'target_object', 'object_type'], backgrounds: [],
  fonts: ['font'],                                    // Set Draw Font (its parameter is declared as plain text)
  scripts: ['script'],                                // Execute Script
};
// the declared parameter type that means "a name of this kind"
const TYPE_BY_KIND = { sprites: 'sprite', sounds: 'sound', rooms: 'room', objects: 'object', scripts: 'script' };

// Actions whose picture is declared as plain text (events/action_types.py). It may also name a sprite, which the
// game finds when no background has that name.
const PICTURE_KEYS = { set_background: ['background'], draw_background: ['background', 'background_name'] };

const isObj = (v) => v !== null && typeof v === 'object' && !Array.isArray(v);

/** actions.json -> Map(action -> Map(param -> param_type)). */
export function paramTypesFrom(actions) {
  const out = new Map();
  for (const a of actions || []) out.set(a.name, new Map((a.parameters || []).map((p) => [p.name, p.param_type])));
  return out;
}

function walkActions(list, where, visit) {
  for (const a of list) {
    if (!isObj(a)) continue;
    visit(a, where);
    const params = isObj(a.parameters) ? a.parameters : {};
    for (const key of NESTED) if (Array.isArray(params[key])) walkActions(params[key], where, visit);
    if (Array.isArray(a.sub_actions)) walkActions(a.sub_actions, where, visit);
  }
}

function walkEvent(name, data, visit, onEventData) {
  if (!isObj(data)) return;
  onEventData(name, data);
  if (Array.isArray(data.actions)) walkActions(data.actions, name, visit);
  for (const [k, v] of Object.entries(data)) if (k !== 'actions' && isObj(v)) walkEvent(`${name}/${k}`, v, visit, onEventData);
}

/** Every reference to asset `name` of `kind`. Each is { holderKind, holder, where, apply(newName) }. */
export function findReferences(ctx, kind, name) {
  const refs = [];
  const add = (holderKind, holder, where, apply) => refs.push({ holderKind, holder, where, apply });
  const typed = TYPE_BY_KIND[kind];
  const named = KEYS_BY_KIND[kind] || [];

  const drawsPicture = kind === 'backgrounds' || (kind === 'sprites' && !ctx.isBackground?.(name));

  const actionRefs = (objName, obj) => {
    walkEventsOf(obj, (action, where) => {
      const params = action.parameters;
      if (!isObj(params)) return;
      const types = ctx.paramTypes.get(action.action);
      for (const key of Object.keys(params)) {
        if (params[key] === name && (named.includes(key) || (typed && types && types.get(key) === typed)
          || (drawsPicture && Object.hasOwn(PICTURE_KEYS, action.action) && PICTURE_KEYS[action.action].includes(key)))) {
          add('objects', objName, `${where}: ${action.action}.${key}`, (v) => { params[key] = v; });
        }
      }
    }, (evName, data) => {
      if (kind === 'objects' && data.target_object === name) add('objects', objName, `${evName}: target_object`, (v) => { data.target_object = v; });
    });
  };

  if (kind === 'sprites') {
    for (const [objName, obj] of ctx.objects) if (obj.sprite === name) add('objects', objName, 'sprite', (v) => { obj.sprite = v; });
  }
  if (kind === 'objects') {
    for (const [roomName, room] of ctx.rooms) {
      for (const inst of room.instances || []) {
        if (!isObj(inst)) continue;
        if (inst.object_name === name) add('rooms', roomName, 'instance', (v) => { inst.object_name = v; });
        else if (inst.object === name) add('rooms', roomName, 'instance (legacy key)', (v) => { inst.object = v; });
      }
    }
    for (const [objName, obj] of ctx.objects) if (obj.parent === name) add('objects', objName, 'parent', (v) => { obj.parent = v; });
  }
  if (kind === 'backgrounds') {
    for (const [roomName, room] of ctx.rooms) {
      if (room.background_image === name) add('rooms', roomName, 'background', (v) => { room.background_image = v; });
      for (const layer of Array.isArray(room.backgrounds) ? room.backgrounds : []) {
        if (isObj(layer) && layer.background_image === name) add('rooms', roomName, 'background layer', (v) => { layer.background_image = v; });
      }
      for (const tile of Array.isArray(room.tiles) ? room.tiles : []) {
        if (isObj(tile) && tile.background_name === name) add('rooms', roomName, 'tile', (v) => { tile.background_name = v; });
      }
    }
  }
  for (const [objName, obj] of ctx.objects) actionRefs(objName, obj);
  return refs;
}

function walkEventsOf(obj, visit, onEventData) {
  if (!isObj(obj.events)) return;
  for (const [evName, data] of Object.entries(obj.events)) walkEvent(evName, data, visit, onEventData);
}

/** Rename every reference. Returns { objects: Set(names changed), rooms: Set(names changed) }. */
export function renameReferences(ctx, kind, oldName, newName) {
  const changed = { objects: new Set(), rooms: new Set() };
  for (const ref of findReferences(ctx, kind, oldName)) {
    ref.apply(newName);
    changed[ref.holderKind].add(ref.holder);
  }
  if (kind === 'objects') {
    // collision_with_<name> / not_collision_with_<name> events are named after the object: rename the key, keep the order
    for (const [objName, obj] of ctx.objects) {
      if (!isObj(obj.events)) continue;
      const names = Object.keys(obj.events);
      const renamed = (n) => (n === `collision_with_${oldName}` ? `collision_with_${newName}`
        : n === `not_collision_with_${oldName}` ? `not_collision_with_${newName}` : n);
      if (!names.some((n) => renamed(n) !== n)) continue;
      obj.events = Object.fromEntries(names.map((n) => [renamed(n), obj.events[n]]));
      changed.objects.add(objName);
    }
  }
  return changed;
}
