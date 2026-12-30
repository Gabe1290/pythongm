// A "wall" that is not solid. Two objects only block each other when at least one is solid; otherwise they
// overlap, so a collision event that STOPS the mover leaves it stuck inside the wall, and the next key press
// walks it out the other side. Collisions that do something else (collect a coin, hit a monster) are fine
// without solids, so only a collision whose actions stop the mover is reported.

const isObj = (v) => v !== null && typeof v === 'object' && !Array.isArray(v);
const COLLISION = 'collision_with_';
const BRANCHES = ['then_actions', 'else_actions', 'sub_actions', 'actions'];

function stops(action) {
  const p = isObj(action.parameters) ? action.parameters : {};
  switch (action.action) {
    case 'stop_movement': return true;
    case 'set_hspeed': case 'set_vspeed': return String(p.value).trim() !== '' && Number(p.value) === 0;
    case 'start_moving_direction': return p.directions === 'stop';
    default: return false;
  }
}

/** True when an action list (also inside then/else branches) contains a stopping action. */
function hasStop(actions) {
  if (!Array.isArray(actions)) return false;
  return actions.some((a) => isObj(a) && (stops(a)
    || BRANCHES.some((k) => hasStop(a[k]) || hasStop(isObj(a.parameters) ? a.parameters[k] : null))));
}

/**
 * The other objects `name` collides with, with a stopping handler on either side, while neither is solid.
 * `get(n)` gives an object's data (or undefined when there is no such object); `names` lists every object.
 */
export function nonSolidStops(name, names, get) {
  const me = get(name);
  if (!isObj(me) || me.solid) return [];
  const found = new Set();
  const check = (owner, target) => {
    const data = get(owner);
    const ev = isObj(data) && isObj(data.events) ? data.events[COLLISION + target] : null;
    const other = get(target);
    if (isObj(ev) && isObj(other) && !other.solid && hasStop(ev.actions)) found.add(target === name ? owner : target);
  };
  for (const key of Object.keys(isObj(me.events) ? me.events : {})) {
    if (key.startsWith(COLLISION)) check(name, key.slice(COLLISION.length));
  }
  for (const other of names) if (other !== name) check(other, name);
  return [...found].sort();
}
