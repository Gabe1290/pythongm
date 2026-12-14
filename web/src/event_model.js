// An object's events as the desktop stores them, and the edits the event-list tab makes to them.
//   events.create = {actions: [...]}                    plain events (step, draw, ...)
//   events.collision_with_X = {actions, target_object, negate}   (or not_collision_with_X)
//   events.keyboard[_press|_release].KEY = {actions, key_code}   and keyboard.nokey
//   events.alarm.alarm_N = {actions}                    (some projects store a flat alarm_N)
//   events.mouse_left_press = {actions, mouse_event}

import { t } from './i18n.js';

const isObj = (v) => v !== null && typeof v === 'object' && !Array.isArray(v);
export const KEYBOARD_EVENTS = ['keyboard', 'keyboard_press', 'keyboard_release'];
const CONTAINERS = new Set([...KEYBOARD_EVENTS, 'alarm']);

/** [{path: ['create'] or ['keyboard','left'], data}] in stored order. */
export function listEvents(events) {
  const out = [];
  for (const [name, data] of Object.entries(isObj(events) ? events : {})) {
    if (!isObj(data)) continue;
    if (CONTAINERS.has(name)) {
      if (Array.isArray(data.actions)) out.push({ path: [name], data });
      for (const [sub, d] of Object.entries(data)) if (isObj(d)) out.push({ path: [name, sub], data: d });
    } else out.push({ path: [name], data });
  }
  return out;
}

export function eventLabel(path, catalog) {
  const [name, sub] = path;
  const plain = (n) => catalog.events.find((e) => e.name === n)?.label ?? n;
  if (sub !== undefined) {
    if (name === 'alarm') return t('alarmN', { n: sub.replace('alarm_', '') });
    return sub.toLowerCase() === 'nokey' ? plain('keyboard_no_key') : `${plain(name)}: ${sub}`;
  }
  if (name.startsWith('not_collision_with_')) return t('notCollidingWith', { name: name.slice('not_collision_with_'.length) });
  if (name.startsWith('collision_with_')) return t('collisionWith', { name: name.slice('collision_with_'.length) });
  if (name.startsWith('alarm_')) return t('alarmN', { n: name.slice('alarm_'.length) });
  return catalog.mouse.find((m) => m.key === name)?.label ?? plain(name);
}

/** The events a student can still add, grouped: [{group, items: [{label, spec}]}]. spec feeds addEvent. */
export function addableEvents(events, catalog, preset, objects) {
  const shown = preset ? new Set(preset.events) : null;
  const visible = (e) => !shown || shown.has(e.name);
  const has = (name, sub) => {
    const data = events?.[name];
    if (sub === undefined) return data !== undefined;
    if (name === 'alarm' && events?.[sub] !== undefined) return true;
    return isObj(data) && Object.keys(data).some((k) => k.toLowerCase() === sub.toLowerCase());
  };
  const groups = [];
  const add = (group, items) => { if (items.length) groups.push({ group, items }); };
  const list = catalog.events.filter(visible);
  add(t('group_events'), list.filter((e) => e.kind === 'plain' && !has(e.name)).map((e) => ({ label: `${e.icon} ${e.label}`, spec: { path: [e.name] } })));
  if (list.some((e) => e.kind === 'collision')) {
    for (const [prefix, group, negate] of [['collision_with_', t('group_collision'), false], ['not_collision_with_', t('group_not_collision'), true]]) {
      add(group, objects.filter((o) => !has(prefix + o)).map((o) => ({ label: o, spec: { path: [prefix + o], extra: { target_object: o, negate } } })));
    }
  }
  if (list.some((e) => e.kind === 'nokey') && !has('keyboard', 'nokey')) add(t('group_nokey'), [{ label: eventLabel(['keyboard', 'nokey'], catalog), spec: { path: ['keyboard', 'nokey'] } }]);
  for (const e of list.filter((x) => x.kind === 'keyboard')) {
    add(e.label, catalog.keys.filter((k) => !has(e.name, k.key)).map((k) => ({ label: k.key, spec: { path: [e.name, k.key], extra: { key_code: k.code } } })));
  }
  if (list.some((e) => e.kind === 'alarm')) {
    add(t('group_alarm'), [...Array(12).keys()].filter((n) => !has('alarm', `alarm_${n}`)).map((n) => ({ label: t('alarmN', { n }), spec: { path: ['alarm', `alarm_${n}`] } })));
  }
  if (list.some((e) => e.kind === 'mouse')) {
    add(t('group_mouse'), catalog.mouse.filter((m) => !has(m.key)).map((m) => ({ label: m.label, spec: { path: [m.key], extra: { mouse_event: m.data } } })));
  }
  return groups;
}

export function addEvent(events, { path, extra = {} }) {
  const [name, sub] = path;
  if (sub === undefined) { events[name] = { actions: [], ...structuredClone(extra) }; return; }
  if (!isObj(events[name])) events[name] = {};
  events[name][sub] = { actions: [], ...structuredClone(extra) };
}

export function removeEvent(events, path) {
  const [name, sub] = path;
  if (sub === undefined) { delete events[name]; return; }
  delete events[name]?.[sub];
  if (events[name] && !Object.keys(events[name]).length) delete events[name];
}

/** A new action with every parameter at its default, as the desktop's dialog saves it. */
export function newAction(def) {
  const parameters = {};
  for (const p of def.parameters) parameters[p.name] = structuredClone(p.default_value ?? (p.param_type === 'action_list' ? [] : ''));
  if (def.supports_applies_to) Object.assign(parameters, { target: 'self', target_object: '' });
  return { action: def.name, parameters };
}

export function moveItem(list, index, delta) {
  const to = index + delta;
  if (to < 0 || to >= list.length) return false;
  [list[index], list[to]] = [list[to], list[index]];
  return true;
}

/** What a typed value is stored as: numbers stay numbers, expressions ("self.x + 32") stay text. */
export function parseValue(type, text) {
  if ((type === 'number' || type === 'float') && /^\s*-?(\d+(\.\d*)?|\.\d+)\s*$/.test(text)) return Number(text);
  return text;
}
