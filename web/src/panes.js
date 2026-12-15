// Resizable side panes, like the desktop's splitters (docs/WEB_DESKTOP_LOOK_PLAN.md U1).
// A splitter <div class="splitter" data-pane="tree"> sits next to its pane; dragging it, or the
// arrow keys when it has focus, change the CSS variable --<pane>-w on the shell. Sizes are kept in
// the browser, so the layout is the same next time.

const KEY = 'pygm-web-panes';
export const DEFAULTS = Object.freeze({ tree: 250, properties: 300, tutorial: 448 });
export const MIN = 160;
const STEP = 16;
/** The panes on the right of their splitter: dragging right makes them narrower. */
const RIGHT_SIDE = new Set(['properties', 'tutorial']);

/** A width kept between MIN and half the window, whole pixels. */
export function clampWidth(width, total) {
  const max = Math.max(MIN, Math.floor(total / 2));
  return Math.round(Math.min(Math.max(Number(width) || MIN, MIN), max));
}

/** The saved sizes, falling back to DEFAULTS for anything missing or damaged. */
export function loadSizes(storage) {
  let saved = {};
  try { saved = JSON.parse(storage?.getItem(KEY) ?? '{}') ?? {}; } catch { saved = {}; }
  const sizes = {};
  for (const [pane, width] of Object.entries(DEFAULTS)) {
    sizes[pane] = Number.isFinite(saved[pane]) ? saved[pane] : width;
  }
  return sizes;
}

function saveSizes(storage, sizes) {
  try { storage?.setItem(KEY, JSON.stringify(sizes)); } catch { /* private mode or full: sizes just aren't kept */ }
}

/** Wire every .splitter under shell. label: the splitter's accessible name, in the interface language. */
export function setupPanes(shell, { storage = globalThis.localStorage, label = '' } = {}) {
  const sizes = loadSizes(storage);
  const total = () => shell.clientWidth || window.innerWidth;
  const apply = (pane, splitter) => {
    sizes[pane] = clampWidth(sizes[pane], total());
    shell.style.setProperty(`--${pane}-w`, `${sizes[pane]}px`);
    if (splitter) {
      splitter.setAttribute('aria-valuenow', String(sizes[pane]));
      splitter.setAttribute('aria-valuemax', String(clampWidth(Infinity, total())));
    }
  };

  const splitters = [...shell.querySelectorAll('.splitter[data-pane]')];
  for (const splitter of splitters) {
    const pane = splitter.dataset.pane;
    const sign = RIGHT_SIDE.has(pane) ? -1 : 1;
    splitter.setAttribute('role', 'separator');
    splitter.setAttribute('aria-orientation', 'vertical');
    splitter.setAttribute('aria-valuemin', String(MIN));
    splitter.tabIndex = 0;
    apply(pane, splitter);

    splitter.addEventListener('pointerdown', (e) => {
      if (e.button !== 0) return;
      e.preventDefault();
      const startX = e.clientX;
      const startW = sizes[pane];
      splitter.setPointerCapture?.(e.pointerId);
      document.body.classList.add('resizing');            // iframes must not swallow the drag
      const move = (ev) => { sizes[pane] = startW + sign * (ev.clientX - startX); apply(pane, splitter); };
      const up = () => {
        splitter.removeEventListener('pointermove', move);
        splitter.removeEventListener('pointerup', up);
        splitter.removeEventListener('pointercancel', up);
        document.body.classList.remove('resizing');
        saveSizes(storage, sizes);
      };
      splitter.addEventListener('pointermove', move);
      splitter.addEventListener('pointerup', up);
      splitter.addEventListener('pointercancel', up);
    });

    splitter.addEventListener('keydown', (e) => {
      const delta = { ArrowLeft: -STEP, ArrowRight: STEP }[e.key];
      if (e.key === 'Home') sizes[pane] = DEFAULTS[pane];
      else if (delta) sizes[pane] += sign * delta;
      else return;
      e.preventDefault();
      apply(pane, splitter);
      saveSizes(storage, sizes);
    });
  }

  const relabel = (text) => { for (const s of splitters) s.setAttribute('aria-label', text); };
  relabel(label);
  window.addEventListener('resize', () => { for (const s of splitters) apply(s.dataset.pane, s); });
  return { sizes, relabel };
}
