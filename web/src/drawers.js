// Small screens (docs/WEB_DESKTOP_LOOK_PLAN.md D7): under 1100 px wide the asset tree and the properties
// pane leave the row and slide in over the editor, opened by two toolbar buttons that only show there.
// <body data-drawer="tree|properties"> says which one is out; index.html's CSS does the rest. One drawer
// at a time. It closes on Escape (focus back to its button), a click outside it, a second press of its
// button, or when the window grows wide again; the app also closes the tree when it opens an asset.

export const SMALL_QUERY = '(max-width: 1099px)';

export function setupDrawers({ root = document.body, buttons, panes, media = globalThis.matchMedia?.(SMALL_QUERY),
  keepOpenInside = [] }) {
  const names = Object.keys(buttons);
  const current = () => root.dataset.drawer || null;
  const small = () => Boolean(media?.matches);

  function sync() {
    for (const name of names) buttons[name].setAttribute('aria-expanded', String(current() === name));
  }

  function open(name) {
    if (!names.includes(name) || panes[name].hidden) return;
    root.dataset.drawer = name;
    sync();
    const target = panes[name].querySelector('input:not(:disabled), select, button:not(:disabled), [tabindex="0"]');
    (target || panes[name]).focus?.({ preventScroll: true });
  }

  function close({ focusButton = false } = {}) {
    const was = current();
    if (!was) return;
    delete root.dataset.drawer;
    sync();
    if (focusButton) buttons[was].focus();
  }

  for (const name of names) {
    panes[name].tabIndex = panes[name].tabIndex >= 0 ? panes[name].tabIndex : -1;
    buttons[name].setAttribute('aria-controls', panes[name].id);
    buttons[name].addEventListener('click', () => (current() === name ? close() : open(name)));
  }
  document.addEventListener('pointerdown', (e) => {
    const name = current();
    if (!name) return;
    const inside = [panes[name], buttons[name], ...keepOpenInside()].some((el) => el?.contains(e.target));
    if (!inside) close();
  });
  media?.addEventListener?.('change', () => { if (!small()) close(); });
  sync();

  return {
    open, close, current, small,
    /** Escape: true when it closed a drawer (the caller then stops). */
    onEscape() { if (!current()) return false; close({ focusButton: true }); return true; },
  };
}
