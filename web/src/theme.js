// Colour themes, as on the desktop (docs/WEB_DESKTOP_LOOK_PLAN.md D6): Default, Light and Dark. The colours
// are CSS variables in index.html, set by <html data-theme="...">. The choice is kept in the browser; with no
// choice kept, the system's dark setting starts in Dark, anything else in Default, and a later change of the
// system setting is followed. index.html repeats pickTheme in a tiny inline script so the page never flashes
// the wrong colours before this module loads.

export const THEMES = Object.freeze(['default', 'light', 'dark']);
export const THEME_KEY = 'pygm-web-theme';
const DARK_QUERY = '(prefers-color-scheme: dark)';

/** The theme to show: a valid saved choice, else Dark for a dark system, else Default. */
export function pickTheme(saved, prefersDark) {
  return THEMES.includes(saved) ? saved : (prefersDark ? 'dark' : 'default');
}

function savedTheme(storage) {
  try { return storage?.getItem(THEME_KEY) ?? null; } catch { return null; }   // storage blocked in some embeds
}

/**
 * Apply the starting theme and keep following the system until the user chooses one.
 * Returns { get(), set(name) }; set() applies and keeps the choice.
 */
export function setupTheme({ root = document.documentElement, storage = globalThis.localStorage,
  media = globalThis.matchMedia?.(DARK_QUERY), onChange = () => {} } = {}) {
  let current = pickTheme(savedTheme(storage), Boolean(media?.matches));
  const apply = (name) => { current = name; root.dataset.theme = name; onChange(name); };
  apply(current);
  media?.addEventListener?.('change', (e) => {
    if (!THEMES.includes(savedTheme(storage))) apply(pickTheme(null, e.matches));
  });
  return {
    get: () => current,
    set(name) {
      if (!THEMES.includes(name)) return;
      try { storage?.setItem(THEME_KEY, name); } catch { /* not kept: fine */ }
      apply(name);
    },
  };
}
