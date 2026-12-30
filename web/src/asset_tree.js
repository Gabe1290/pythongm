// The asset tree in the desktop's shape (docs/WEB_DESKTOP_LOOK_PLAN.md U3): categories that fold, each
// with its count and a + button; rows with a small picture; a single click opens (a double click too, as
// on the desktop); right-click, a long press, Shift+F10 or the menu key open Edit / Rename / Delete;
// arrow keys move through it like a tree. Names come from the project file: never innerHTML.
//
// Hooks the tests rely on: #assets section[data-kind=<kind>], its h2 holds exactly one button (the +),
// each row is an <li> with a span.name.

/** The desktop's order of categories (widgets/asset_tree; scripts are not shown here). */
export const TREE_ORDER = ['sprites', 'sounds', 'backgrounds', 'objects', 'rooms', 'scripts', 'fonts'];   // the desktop's order
const LONG_PRESS_MS = 550;

/** True when name matches the filter text (case does not matter; an empty filter matches everything). */
export function matchesFilter(name, filter) {
  const f = String(filter ?? '').trim().toLowerCase();
  return !f || String(name).toLowerCase().includes(f);
}

/**
 * Draws the tree into box. cfg:
 *   kinds, names(kind), title(kind), picture(kind, name) -> url | null,
 *   canOpen(kind), canAdd(kind), state: { selected: {kind, name} | null, collapsed: Set, filter },
 *   addChoices(kind) -> [[text, run], ...] | null: what + offers in a menu, instead of onAdd,
 *   onOpen(kind, name), onAdd(kind), onRename(kind, name), onDelete(kind, name), onSelect(),
 *   words: { tree, add, edit, rename, delete }
 */
export function renderTree(box, cfg) {
  const st = cfg.state;
  const hadFocus = box.contains(document.activeElement) ? document.activeElement.dataset.key : null;
  closeMenu();
  box.replaceChildren();
  box.setAttribute('role', 'tree');
  box.setAttribute('aria-label', cfg.words.tree);

  for (const kind of cfg.kinds) {
    const all = cfg.names(kind);
    const names = all.filter((n) => matchesFilter(n, st.filter));
    const open = !st.collapsed.has(kind);
    const sec = document.createElement('section');
    sec.dataset.kind = kind;
    sec.setAttribute('role', 'none');

    const h = document.createElement('h2');
    h.className = 'cat';
    h.dataset.key = kind;
    h.tabIndex = -1;
    h.setAttribute('role', 'treeitem');
    h.setAttribute('aria-level', '1');
    h.setAttribute('aria-expanded', String(open));
    const arrow = document.createElement('span');
    arrow.className = 'twisty';
    arrow.setAttribute('aria-hidden', 'true');
    arrow.textContent = open ? '▾' : '▸';
    const label = document.createElement('span');
    label.className = 'catName';
    label.textContent = cfg.title(kind);
    const count = document.createElement('span');
    count.className = 'count';
    count.textContent = `(${all.length})`;
    h.append(arrow, label, ' ', count);
    if (cfg.canAdd(kind)) {
      const add = document.createElement('button');
      add.type = 'button';
      add.className = 'add';
      add.textContent = '+';
      add.tabIndex = -1;                                   // from the keyboard: "+" on the category
      add.title = add.ariaLabel = `${cfg.words.add} (${cfg.title(kind)})`;
      add.addEventListener('click', (e) => { e.stopPropagation(); addTo(kind); });
      h.append(add);
    }
    h.addEventListener('click', () => { toggle(kind); });
    sec.append(h);

    const ul = document.createElement('ul');
    ul.setAttribute('role', 'group');
    ul.hidden = !open;
    for (const name of names) {
      const li = document.createElement('li');
      const key = `${kind}/${name}`;
      li.dataset.key = key;
      li.dataset.name = name;
      li.tabIndex = -1;
      li.setAttribute('role', 'treeitem');
      li.setAttribute('aria-level', '2');
      const selected = st.selected?.kind === kind && st.selected?.name === name;
      li.setAttribute('aria-selected', String(selected));
      const url = cfg.picture(kind, name);
      if (url) {
        const img = document.createElement('img');
        img.className = 'thumb'; img.alt = ''; img.src = url;
        li.append(img);
      } else {
        const dot = document.createElement('span');
        dot.className = `thumb kind-${kind}`; dot.setAttribute('aria-hidden', 'true');
        li.append(dot);
      }
      const span = document.createElement('span');
      span.className = 'name';
      span.textContent = name;
      li.append(span);
      li.addEventListener('click', () => { if (li.dataset.pressed) { delete li.dataset.pressed; return; } choose(kind, name, true); });
      li.addEventListener('contextmenu', (e) => { e.preventDefault(); choose(kind, name, false); openMenu(kind, name, e.clientX, e.clientY); });
      li.addEventListener('pointerdown', (e) => {
        if (e.pointerType !== 'touch') return;
        const timer = setTimeout(() => {
          li.dataset.pressed = '1';                       // the click that follows the press must not open
          choose(kind, name, false);
          const r = li.getBoundingClientRect();
          openMenu(kind, name, r.left + 24, r.bottom);
        }, LONG_PRESS_MS);
        const cancel = () => { clearTimeout(timer); li.removeEventListener('pointerup', cancel); li.removeEventListener('pointermove', cancel); };
        li.addEventListener('pointerup', cancel);
        li.addEventListener('pointermove', cancel);
      });
      ul.append(li);
    }
    sec.append(ul);
    box.append(sec);
  }

  const items = () => [...box.querySelectorAll('[role=treeitem]')].filter((el) => !el.closest('ul[hidden]'));
  const current = items().find((el) => el.getAttribute('aria-selected') === 'true') || items()[0];
  if (current) current.tabIndex = 0;                     // one tab stop for the whole tree
  if (hadFocus) {
    const el = items().find((x) => x.dataset.key === hadFocus) || current;
    el?.focus();
  }

  function focusItem(el) {
    if (!el) return;
    for (const x of box.querySelectorAll('[role=treeitem]')) x.tabIndex = -1;
    el.tabIndex = 0;
    el.focus();
  }

  function toggle(kind, open = st.collapsed.has(kind)) {
    if (open) st.collapsed.delete(kind); else st.collapsed.add(kind);
    renderTree(box, cfg);
    const h = box.querySelector(`section[data-kind="${kind}"] h2`);
    focusItem(h);
  }

  function choose(kind, name, openIt) {
    st.selected = { kind, name };
    for (const x of box.querySelectorAll('li[role=treeitem]')) {
      x.setAttribute('aria-selected', String(x.dataset.key === `${kind}/${name}`));
    }
    focusItem(box.querySelector(`section[data-kind="${kind}"] li[data-name="${CSS.escape(name)}"]`));
    cfg.onSelect?.();
    if (openIt && cfg.canOpen(kind)) cfg.onOpen(kind, name);
  }

  function addTo(kind) {
    const choices = cfg.addChoices?.(kind);
    if (!choices) { cfg.onAdd(kind); return; }
    const h = box.querySelector(`section[data-kind="${kind}"] h2`);
    const r = h.querySelector('.add').getBoundingClientRect();
    showMenu(`${cfg.words.add} (${cfg.title(kind)})`, choices, r.left, r.bottom, () => focusItem(h));
  }

  function openMenu(kind, name, x, y) {
    const entries = [];
    if (cfg.canOpen(kind)) entries.push([cfg.words.edit, () => cfg.onOpen(kind, name)]);
    entries.push([cfg.words.rename, () => cfg.onRename(kind, name)], [cfg.words.delete, () => cfg.onDelete(kind, name)]);
    showMenu(name, entries, x, y, () => box.querySelector(`section[data-kind="${kind}"] li[data-name="${CSS.escape(name)}"]`)?.focus());
  }

  function showMenu(label, entries, x, y, giveFocusBack) {
    closeMenu();
    const menu = document.createElement('div');
    menu.id = 'treeMenu';
    menu.setAttribute('role', 'menu');
    menu.setAttribute('aria-label', label);
    for (const [text, run] of entries) {
      const b = document.createElement('button');
      b.type = 'button'; b.setAttribute('role', 'menuitem'); b.tabIndex = -1; b.textContent = text;
      b.addEventListener('click', () => { closeMenu(); run(); });
      menu.append(b);
    }
    menu.addEventListener('keydown', (e) => {
      const list = [...menu.querySelectorAll('[role=menuitem]')];
      const i = list.indexOf(document.activeElement);
      if (e.key === 'ArrowDown') list[(i + 1) % list.length].focus();
      else if (e.key === 'ArrowUp') list[(i - 1 + list.length) % list.length].focus();
      else if (e.key === 'Escape' || e.key === 'Tab') {
        closeMenu();
        giveFocusBack();
      } else return;
      e.preventDefault(); e.stopPropagation();
    });
    document.body.append(menu);
    const w = menu.offsetWidth, hgt = menu.offsetHeight;
    menu.style.left = `${Math.max(0, Math.min(x, window.innerWidth - w - 4))}px`;
    menu.style.top = `${Math.max(0, Math.min(y, window.innerHeight - hgt - 4))}px`;
    menu.querySelector('[role=menuitem]').focus();
    document.addEventListener('pointerdown', outside, true);   // the press that opened it is already over
  }

  function outside(e) { if (!e.target.closest?.('#treeMenu')) closeMenu(); }

  function closeMenu() {
    document.getElementById('treeMenu')?.remove();
    document.removeEventListener('pointerdown', outside, true);
  }

  box.onkeydown = (e) => {
    const el = e.target.closest('[role=treeitem]');
    if (!el || !box.contains(el)) return;
    const list = items();
    const i = list.indexOf(el);
    const isCat = el.tagName === 'H2';
    const kind = isCat ? el.dataset.key : el.closest('section').dataset.kind;
    const name = el.dataset.name;
    switch (e.key) {
      case 'ArrowDown': focusItem(list[i + 1]); break;
      case 'ArrowUp': focusItem(list[i - 1]); break;
      case 'Home': focusItem(list[0]); break;
      case 'End': focusItem(list[list.length - 1]); break;
      case 'ArrowRight':
        if (isCat && st.collapsed.has(kind)) toggle(kind, true);
        else if (isCat) focusItem(list[i + 1]?.tagName === 'LI' ? list[i + 1] : null);
        break;
      case 'ArrowLeft':
        if (isCat && !st.collapsed.has(kind)) toggle(kind, false);
        else if (!isCat) focusItem(el.closest('section').querySelector('h2'));
        break;
      case 'Enter': case ' ':
        if (isCat) toggle(kind); else choose(kind, name, true);
        break;
      case '+':
        if (cfg.canAdd(kind)) addTo(kind); else return;
        break;
      case 'F2': if (isCat) return; cfg.onRename(kind, name); break;
      case 'Delete': if (isCat) return; cfg.onDelete(kind, name); break;
      case 'ContextMenu': case 'F10': {
        if (isCat || (e.key === 'F10' && !e.shiftKey)) return;
        choose(kind, name, false);
        const r = el.getBoundingClientRect();
        openMenu(kind, name, r.left + 24, r.bottom);
        break;
      }
      default: return;
    }
    e.preventDefault();
  };
}
