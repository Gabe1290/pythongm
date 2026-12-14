// The two safety rules of the desktop's Blockly tab, ported so the web editor cannot lose work:
//   foldEvents  editors/object_editor/flat_conditionals.py  (show GameMaker-style flat questions as if/else)
//   diffEvents  editors/object_editor/blockly_roundtrip.py  (what would Blockly lose if its version were saved?)
// tests/test_web_blockly_sync.py runs both against the Python originals on the samples and on random inputs.

const isObj = (v) => v !== null && typeof v === 'object' && !Array.isArray(v);
const clone = (v) => structuredClone(v);
const truthy = (v) => !(v === undefined || v === null || v === false || v === 0 || v === ''
  || (Array.isArray(v) && !v.length) || (isObj(v) && !Object.keys(v).length));

// ---------------------------------------------------------------- fold

export const QUESTION_ACTIONS = new Set(['check_empty', 'check_room', 'check_sound', 'if_can_push', 'if_collision',
  'if_collision_at', 'if_condition', 'if_next_room_exists', 'if_object_exists', 'if_on_grid', 'if_previous_room_exists',
  'test_alignment', 'test_chance', 'test_expression', 'test_health', 'test_instance_count', 'test_lives', 'test_question',
  'test_score', 'test_variable']);
export const FOLDABLE = new Set(['if_next_room_exists', 'if_previous_room_exists', 'if_condition', 'test_variable', 'test_expression']);
const ELSE_NAMES = new Set(['else_action', 'else_block', 'else']);
const START_NAMES = new Set(['start_block', 'start']);
const END_NAMES = new Set(['end_block', 'end']);
const BRANCH_KEYS = ['then_actions', 'else_actions'];

const nameOf = (a) => (isObj(a) ? (a.action || a.type || '') : '');
const isNested = (a) => {
  const p = isObj(a.parameters) ? a.parameters : {};
  return BRANCH_KEYS.some((k) => truthy(p[k])) || truthy(a.sub_actions) || truthy(p.sub_actions);
};
const isClean = (actions) => actions.every((a) => {
  const n = nameOf(a);
  if (ELSE_NAMES.has(n) || START_NAMES.has(n) || END_NAMES.has(n) || n === 'repeat') return false;
  return !(QUESTION_ACTIONS.has(n) && !isNested(a));
});

function unit(actions, i) {
  if (i >= actions.length) return null;
  const action = actions[i];
  const name = nameOf(action);
  if (ELSE_NAMES.has(name) || END_NAMES.has(name) || name === 'repeat') return null;
  if (START_NAMES.has(name)) {
    let depth = 1; let j = i + 1;
    for (; j < actions.length; j++) {
      const n = nameOf(actions[j]);
      if (START_NAMES.has(n)) depth++;
      else if (END_NAMES.has(n) && --depth === 0) break;
    }
    if (j >= actions.length) return null;
    return [foldActions(actions.slice(i + 1, j)), j + 1];
  }
  if (QUESTION_ACTIONS.has(name)) return isNested(action) ? [[clone(action)], i + 1] : null;
  return [[clone(action)], i + 1];
}

const isFlatQuestion = (a) => QUESTION_ACTIONS.has(nameOf(a)) && !isNested(a);
const guards = (prev) => ELSE_NAMES.has(nameOf(prev)) || nameOf(prev) === 'repeat' || isFlatQuestion(prev);

function foldQuestion(actions, i) {
  const action = actions[i];
  if (!FOLDABLE.has(nameOf(action)) || isNested(action)) return null;
  if (i > 0 && guards(actions[i - 1])) return null;
  const then = unit(actions, i + 1);
  if (then === null || !isClean(then[0])) return null;
  let [thenList, j] = then;
  let elseList = [];
  if (j < actions.length && ELSE_NAMES.has(nameOf(actions[j]))) {
    const other = unit(actions, j + 1);
    if (other === null || !isClean(other[0])) return null;
    [elseList, j] = other;
  }
  for (let k = j; k < actions.length; k++) {
    const name = nameOf(actions[k]);
    if (ELSE_NAMES.has(name)) return null;
    if (END_NAMES.has(name)) break;
    if (isFlatQuestion(actions[k]) && !(k > 0 && guards(actions[k - 1]))) break;
  }
  if (!thenList.length && !elseList.length) return null;
  const out = clone(action);
  if (!isObj(out.parameters)) out.parameters = {};
  out.parameters.then_actions = thenList;
  out.parameters.else_actions = elseList;
  return [out, j];
}

export function foldActions(actions) {
  if (!Array.isArray(actions)) return actions === undefined ? actions : clone(actions);
  const out = [];
  let i = 0;
  while (i < actions.length) {
    const folded = isObj(actions[i]) ? foldQuestion(actions, i) : null;
    if (folded) { out.push(folded[0]); i = folded[1]; continue; }
    out.push(clone(actions[i]));
    i++;
  }
  return out;
}

export function foldEvents(events) {
  if (isObj(events)) {
    return Object.fromEntries(Object.entries(events).map(([k, v]) => [k, k === 'actions' && Array.isArray(v) ? foldActions(v) : foldEvents(v)]));
  }
  if (Array.isArray(events)) return events.map(foldEvents);
  return events === undefined ? events : clone(events);
}

// ---------------------------------------------------------------- diff

const NESTED = new Set(['then_actions', 'else_actions', 'sub_actions', 'actions']);
const ACTION_NAME_ALIASES = { room_goto_next: 'next_room', goto_next_room: 'next_room', room_goto_previous: 'previous_room',
  goto_previous_room: 'previous_room', room_restart: 'restart_room', room_goto: 'goto_room' };
const DIRECTION_ANGLES = { right: 0, 'up-right': 45, up: 90, 'up-left': 135, left: 180, 'down-left': 225, down: 270, 'down-right': 315, stop: -1 };
const GM_OPERATION_CODES = { 0: 'equal', 1: 'less', 2: 'greater', 3: 'less_equal', 4: 'greater_equal', 5: 'not_equal' };
const FLOAT = /^[+-]?(\d+(_\d+)*(\.(\d+(_\d+)*)?)?|\.\d+(_\d+)*)([eE][+-]?\d+)?$|^[+-]?(inf|infinity)$/i;

const toFloat = (s) => (FLOAT.test(s) ? Number(s.replace(/_/g, '').replace(/^([+-]?)inf(inity)?$/i, '$1Infinity')) : null);
const mod360 = (n) => ((n % 360) + 360) % 360;

function directionSet(value) {
  if (typeof value === 'string' && value.trim().startsWith('[')) {
    try { value = JSON.parse(value.trim().replace(/'/g, '"')); } catch { return null; }
  }
  const items = Array.isArray(value) ? value : [value];
  if (!items.length) return new Set([-1]);
  const angles = new Set();
  for (const item of items) {
    if (typeof item === 'number') angles.add(mod360(item));
    else if (typeof item === 'string' && Object.hasOwn(DIRECTION_ANGLES, item.trim().toLowerCase())) angles.add(DIRECTION_ANGLES[item.trim().toLowerCase()]);
    else {
      const n = typeof item === 'boolean' ? Number(item) : typeof item === 'string' ? toFloat(item.trim()) : null;
      if (n === null) return null;
      angles.add(mod360(n));
    }
  }
  return angles;
}

/** Python: norm(), with True == 1 and False == 0 as Python compares them. */
function norm(v) {
  if (typeof v === 'boolean') return Number(v);
  if (typeof v === 'string') {
    const s = v.trim();
    if (s.toLowerCase() === 'true') return 1;
    const n = toFloat(s);
    if (n !== null) return n;
    return s === 'self' || s === 'instance' ? 'sel' : s;
  }
  if (Array.isArray(v)) return v.map(norm);
  if (isObj(v)) return Object.fromEntries(Object.entries(v).map(([k, x]) => [k, norm(x)]));
  return v;
}

export function equal(a, b) {
  if (a === b) return true;
  if (Array.isArray(a)) return Array.isArray(b) && a.length === b.length && a.every((x, i) => equal(x, b[i]));
  if (isObj(a)) return isObj(b) && Object.keys(a).length === Object.keys(b).length && Object.keys(a).every((k) => Object.hasOwn(b, k) && equal(a[k], b[k]));
  return false;
}

export function flatEvents(events) {
  const out = {};
  for (const [name, data] of Object.entries(events)) {
    if (!isObj(data)) continue;
    if (Array.isArray(data.actions)) out[name] = data.actions;
    for (const [k, sub] of Object.entries(data)) {
      if (k !== 'actions' && isObj(sub) && Array.isArray(sub.actions)) out[`${name}/${k.toLowerCase()}`] = sub.actions;
    }
  }
  return Object.fromEntries(Object.entries(out).map(([k, v]) => [k.startsWith('alarm_') ? k.replace('alarm_', 'alarm/alarm_') : k, v]));
}

const py = (v) => (v === undefined ? 'None' : JSON.stringify(v));

function walk(aList, bList, where, issues) {
  const a1 = (Array.isArray(aList) ? aList : []).filter(isObj);
  const b1 = (Array.isArray(bList) ? bList : []).filter(isObj);
  for (let i = 0; i < Math.max(a1.length, b1.length); i++) {
    const a = a1[i]; const b = b1[i];
    let an = a ? (a.action || a.type) : undefined;
    let bn = b ? (b.action || b.type) : undefined;
    an = ACTION_NAME_ALIASES[an] ?? an;
    bn = ACTION_NAME_ALIASES[bn] ?? bn;
    if (an !== bn) { issues.push([where, bn === undefined ? 'action-lost' : 'action-changed', an ?? null, bn ?? null]); return; }
    if (('action' in a) !== ('action' in b)) issues.push([where, 'action-key-changed', an, 'action' in a ? 'type' : 'action']);
    const ap = isObj(a.parameters) ? a.parameters : {};
    const bp = isObj(b.parameters) ? b.parameters : {};
    for (const k of [...new Set([...Object.keys(ap), ...Object.keys(bp)])].sort()) {
      if (NESTED.has(k)) { walk(ap[k], bp[k], `${where}>${an}.${k}`, issues); continue; }
      if (!(k in bp)) { issues.push([where, 'param-dropped', an, k]); continue; }
      if (k === 'directions' && k in ap) {
        const da = directionSet(ap[k]); const db = directionSet(bp[k]);
        if (da !== null && db !== null && da.size === db.size && [...da].every((x) => db.has(x))) continue;
      }
      if (k === 'operation' && k in ap) {
        const code = (v) => GM_OPERATION_CODES[String(v).trim()] ?? v;
        if (equal(code(ap[k]), code(bp[k]))) continue;
      }
      if (k in ap && !equal(norm(ap[k]), norm(bp[k]))) issues.push([where, 'param-changed', an, `${k}: ${py(ap[k])} -> ${py(bp[k])}`]);
    }
  }
}

/** Every way `after` differs from `before`: [[where, kind, a, b], ...]; empty means saving `after` loses nothing. */
export function diffEvents(before, after) {
  const issues = [];
  const fb = flatEvents(before || {}); const fa = flatEvents(after || {});
  for (const ev of [...new Set([...Object.keys(fb), ...Object.keys(fa)])].sort()) {
    if (!(ev in fa)) issues.push([ev, 'event-dropped', ev.split('/')[0], ev]);
    else if (ev in fb) walk(fb[ev], fa[ev], ev, issues);
  }
  return issues;
}

const LABELS = {
  'action-lost': 'the {a} action (and anything nested inside it)',
  'action-changed': '{a} being replaced with {b}',
  'event-dropped': 'the whole {b} event',
  'param-dropped': "{a}'s {b} setting",
  'param-changed': "{a}'s {b}",
};

/** `labels` replaces LABELS (the desktop's English, kept for the parity tests) with the interface language's. */
export function summarizeIssues(issues, limit = 3, labels = LABELS) {
  const seen = [];
  for (const [, kind, a, b] of issues) {
    const label = (labels[kind] ?? '{a}/{b}').replace('{a}', () => String(a ?? 'None')).replace('{b}', () => String(b ?? 'None'));
    if (!seen.includes(label)) seen.push(label);
    if (seen.length >= limit) break;
  }
  return seen;
}
