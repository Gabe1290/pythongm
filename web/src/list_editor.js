// The event-list tab: add and remove events and actions, with a form per action built from actions.json.
// A parameter is written only when the student changes its field, so everything else stays exactly as stored.
// Text from the project goes through textContent / .value only.

import { t } from './i18n.js';
import { listEvents, eventLabel, addableEvents, addEvent, removeEvent, newAction, moveItem, parseValue } from './event_model.js';

const isObj = (v) => v !== null && typeof v === 'object' && !Array.isArray(v);
// Set up by a dedicated dialog on the desktop (events/conditional_editor.py); not built here yet.
const NOT_OFFERED = new Set(['if_condition']);
const BRANCHES = ['then_actions', 'else_actions', 'sub_actions', 'actions'];
const ASSET_KIND = { object: 'objects', sprite: 'sprites', sound: 'sounds', room: 'rooms' };

function el(tag, props = {}, ...children) {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children);
  return node;
}

function button(text, title, onclick) { return el('button', { type: 'button', textContent: text, title, onclick }); }

function select(options, value, onchange) {
  const s = el('select', { onchange: () => onchange(s.value) });
  for (const [v, label] of options) s.append(el('option', { value: v, textContent: label }));
  if (value !== undefined) {
    if (!options.some(([v]) => v === value)) s.append(el('option', { value, textContent: value || t('none') }));   // keep what is stored
    s.value = value;
  }
  return s;
}

/**
 * config: { actions (actions.json list), catalog (events.json), preset (catalog.presets[name]), onChange() }.
 * Returns { name, refreshAssets(), close() }.
 */
export function openListEditor(project, assets, name, container, { actions, catalog, preset, onChange = () => {} }) {
  const body = assets.get('objects', name);
  if (!body) throw new Error(`no object called ${name}`);
  const defs = new Map(actions.map((a) => [a.name, a]));
  const offered = actions.filter((a) => !NOT_OFFERED.has(a.name) && (!preset || preset.actions.includes(a.name)));
  const root = el('div', { className: 'listEditor' });
  container.replaceChildren(root);

  function changed(redraw = false) {
    if (!isObj(body.events)) body.events = {};
    delete body.blockly_workspace;              // the saved block layout no longer matches: blocks are rebuilt from events
    assets.touch('objects', name);
    if (redraw) draw();
    onChange();
  }

  function field(param, params) {
    const type = param.param_type;
    const value = params[param.name] !== undefined ? params[param.name] : param.default_value;
    const set = (v) => { params[param.name] = v; changed(); };
    if (type === 'boolean') {
      return el('input', { type: 'checkbox', checked: value === true || value === 'true', onchange(ev) { set(ev.target.checked); } });
    }
    if (type === 'choice') {
      return select(param.choices.map((c, i) => [String(c), String(param.choice_labels?.[i] ?? c)]), String(value ?? ''), set);
    }
    if (type === 'multi_choice') {
      const box = el('span', { className: param.choices.length === 9 ? 'grid3' : 'ticks' });   // 9 = the direction pad
      const chosen = () => (Array.isArray(params[param.name]) ? params[param.name] : [value].flat().filter((v) => v !== undefined));
      param.choices.forEach((c, i) => {
        const tick = el('input', { type: 'checkbox', checked: chosen().includes(c) });
        tick.onchange = () => set(tick.checked ? [...chosen(), c] : chosen().filter((x) => x !== c));
        box.append(el('label', {}, tick, String(param.choice_labels?.[i] ?? c)));
      });
      return box;
    }
    if (ASSET_KIND[type]) {
      const names = assets.names(ASSET_KIND[type]);
      const special = type === 'sprite' ? ['<self>'] : type === 'object' ? ['self', 'other'] : [];
      return select([['', t('none')], ...[...special, ...names].map((n) => [n, n])], String(value ?? ''), set);
    }
    if (type === 'code' || type === 'text') {
      return el('textarea', { rows: 3, value: String(value ?? ''), onchange(ev) { set(ev.target.value); } });
    }
    const input = el('input', { type: 'text', value: typeof value === 'object' && value !== null ? JSON.stringify(value) : String(value ?? ''),
      onchange(ev) { set(parseValue(type, ev.target.value)); } });
    if (type !== 'color') return input;
    const picker = el('input', { type: 'color', value: /^#[0-9a-f]{6}$/i.test(input.value) ? input.value : '#000000' });
    picker.onchange = () => { input.value = picker.value; set(picker.value); };
    return el('span', {}, input, picker);
  }

  function appliesTo(params) {
    const current = ['self', 'other', 'object'].includes(params.target) ? params.target : 'self';
    const which = select([['', t('none')], ...assets.names('objects').map((n) => [n, n])], String(params.target_object ?? ''),
      (v) => { params.target_object = v; changed(); });
    which.hidden = current !== 'object';
    const who = select([['self', t('target_self')], ['other', t('target_other')], ['object', t('target_object')]], current, (v) => {
      params.target = v;
      if (v !== 'object') params.target_object = '';
      changed(true);
    });
    return el('label', {}, el('span', { textContent: t('appliesTo') }), who, which);
  }

  function branch(holder, key, label) {
    return el('div', { className: 'branch' }, el('em', { textContent: label }), actionList(holder, key));
  }

  /** The list of actions in `holder[key]`, created on first use. */
  function actionList(holder, key) {
    const box = el('div', { className: 'actions' });
    const list = Array.isArray(holder[key]) ? holder[key] : [];
    list.forEach((action, i) => {
      const type = action?.action || action?.type || '';
      const def = defs.get(type);
      const head = el('div', { className: 'actionHead' }, el('strong', { textContent: def ? `${def.icon || ''} ${def.display_name}` : type }),
        button('▲', t('moveUp'), () => { if (moveItem(list, i, -1)) changed(true); }),
        button('▼', t('moveDown'), () => { if (moveItem(list, i, 1)) changed(true); }),
        button('✕', t('removeAction'), () => { list.splice(i, 1); changed(true); }));
      const item = el('div', { className: 'action' }, head);
      item.dataset.action = type;
      if (!def) item.append(el('p', { className: 'muted', textContent: t('cannotEditAction') }));
      else {
        if (!isObj(action.parameters)) action.parameters = {};
        if (def.supports_applies_to) item.append(appliesTo(action.parameters));
        for (const p of def.parameters) {
          if (p.param_type !== 'action_list') {
            const label = el('label', {}, el('span', { textContent: p.display_name, title: p.description || '' }), field(p, action.parameters));
            label.dataset.param = p.name;
            item.append(label);
          }
        }
        if (NOT_OFFERED.has(type)) {
          const settings = Object.entries(action.parameters).filter(([k]) => !BRANCHES.includes(k) && !['target', 'target_object'].includes(k));
          item.append(el('p', { className: 'muted', textContent: t('conditionReadOnly', { settings: settings.map(([k, v]) => `${k} = ${JSON.stringify(v)}`).join(', ') }) }));
        }
      }
      // branches: the ones the action declares, plus any the project already stores on it
      const declared = new Map((def?.parameters || []).filter((p) => p.param_type === 'action_list').map((p) => [p.name, p.display_name]));
      for (const holder2 of [action.parameters, action]) {
        if (!isObj(holder2)) continue;
        for (const k of BRANCHES) if (Array.isArray(holder2[k]) && !declared.has(k)) item.append(branch(holder2, k, t(`branch_${k}`)));
      }
      if (isObj(action.parameters)) for (const [k, label] of declared) item.append(branch(action.parameters, k, label));
      box.append(item);
    });
    const groups = new Map();
    for (const a of offered) groups.set(a.category, [...(groups.get(a.category) || []), a]);
    const add = el('select', { className: 'addAction' }, el('option', { value: '', textContent: t('addAction') }));
    for (const [category, items] of groups) {
      add.append(el('optgroup', { label: items[0].category_label ?? category }, ...items.map((a) => el('option', { value: a.name, textContent: `${a.icon || ''} ${a.display_name}` }))));
    }
    add.onchange = () => {
      if (!add.value) return;
      if (!Array.isArray(holder[key])) holder[key] = [];
      holder[key].push(newAction(defs.get(add.value)));
      changed(true);
    };
    box.append(add);
    return box;
  }

  function draw() {
    const events = isObj(body.events) ? body.events : {};
    const groups = addableEvents(events, catalog, preset, assets.names('objects'));
    const specs = groups.flatMap((g) => g.items.map((i) => i.spec));
    let n = 0;
    const adder = el('select', { className: 'addEvent' }, el('option', { value: '', textContent: t('addEvent') }),
      ...groups.map((g) => el('optgroup', { label: g.group }, ...g.items.map((i) => el('option', { value: String(n++), textContent: i.label })))));
    adder.onchange = () => {
      if (adder.value === '') return;
      if (!isObj(body.events)) body.events = {};
      addEvent(body.events, specs[Number(adder.value)]);
      changed(true);
    };
    const sections = listEvents(events).map(({ path, data }) => {
      const label = eventLabel(path, catalog);
      const section = el('section', { className: 'event' }, el('h3', { textContent: label }),
        button(t('removeEvent'), t('removeEventTitle', { label }), () => {
          if (Array.isArray(data.actions) && data.actions.length && !window.confirm(t('removeEventAsk', { label }))) return;
          removeEvent(body.events, path);
          changed(true);
        }),
        actionList(data, 'actions'));
      section.dataset.event = path.join('/');
      return section;
    });
    root.replaceChildren(adder, ...sections);
  }

  draw();
  return { name, refreshAssets: draw, close() { root.remove(); } };
}
