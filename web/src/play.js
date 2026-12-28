// Play: run the open project with the HTML5 export's own engine, in a sandboxed iframe.
// Export: the same page as one self-contained .html, exactly what the desktop's HTML5 export writes.
//
// The page is built from the project in memory (bundle.js), so Play shows unsaved edits and never needs a download.
// The iframe is sandboxed WITHOUT allow-same-origin: the game runs in an opaque origin and cannot reach the editor,
// its storage or the drafts, even if a student's Python code tries (execute_code runs real Python in Pyodide).
// allow-modals lets the game open its own dialogs (alert / confirm / prompt), as it does in an exported page: without
// it the browser silently ignores them, so Show message, the high-score table and End Game's "Game over" never
// appeared and the game just froze. A dialog cannot reach the editor either.

import { buildBundle, buildPage } from './bundle.js';
import { browserProbe } from './image_probe.js';
import { needsPython, embeddedPyodide, withEmbeddedPyodide } from './python_offline.js';

// Runs before the engine: forwards errors and console output to the editor.
const REPORTER = `<script>
(function () {
  function send(level, text) { try { parent.postMessage({ pygmConsole: true, level: level, text: String(text) }, '*'); } catch (e) {} }
  // Esc stops the game (the editor listens for this): the key goes to the game's frame, not to the editor.
  window.addEventListener('keydown', function (e) { if (e.key === 'Escape') { try { parent.postMessage({ pygmStop: true }, '*'); } catch (err) {} } });
  window.addEventListener('error', function (e) { send('error', e.message + (e.lineno ? ' (line ' + e.lineno + ')' : '')); });
  window.addEventListener('unhandledrejection', function (e) { send('error', 'Unhandled: ' + (e.reason && e.reason.message || e.reason)); });
  ['error', 'warn'].forEach(function (level) {
    var original = console[level];
    console[level] = function () { send(level, Array.prototype.slice.call(arguments).join(' ')); original.apply(console, arguments); };
  });
})();
</script>`;

/**
 * OF6: a game that uses Python gets the runtime inside its page when this device keeps it (python_offline.js),
 * else loads it from the internet as before. state: 'none' (no Python), 'embedded' or 'internet'.
 */
async function pythonFor(bundle, runtime, base) {
  if (!needsPython(bundle.gameData)) return { runtime, state: 'none' };
  const embedded = await embeddedPyodide({ base });
  if (!embedded) return { runtime, state: 'internet' };
  return { runtime: { ...runtime, engine: withEmbeddedPyodide(runtime.engine, embedded) }, state: 'embedded' };
}

let runtimeCache = null;
async function loadRuntime(base) {
  if (!runtimeCache) {
    const text = async (name) => {
      const res = await fetch(new URL(`data/runtime/${name}`, base));
      if (!res.ok) throw new Error(`${name}: ${res.status}`);
      return res.text();
    };
    const [template, engine, pako, notices] = await Promise.all(['template.html', 'engine.js', 'pako.min.js', 'notices.json'].map(text));
    runtimeCache = { template, engine, pako, notices: JSON.parse(notices) };
  }
  return runtimeCache;
}

/**
 * Starts the project in `container` (replacing any game already there).
 * Returns { frame, bundle, stop }. onConsole({level, text}) receives errors and warnings from the game;
 * onStop() is called when the player presses Esc in the game.
 */
export async function play(project, container, { onConsole = () => {}, onStop = () => {}, language = 'en', base = document.baseURI } = {}) {
  const runtime = await loadRuntime(base);
  await project.settled();
  const bundle = await buildBundle(project.toFiles(), { language, notices: runtime.notices, probe: browserProbe });
  const python = await pythonFor(bundle, runtime, base);
  const html = await buildPage(bundle, python.runtime, { headExtra: REPORTER });
  container.replaceChildren();
  const frame = document.createElement('iframe');
  frame.setAttribute('sandbox', 'allow-scripts allow-modals');
  frame.setAttribute('title', bundle.name);
  frame.style.cssText = `width:100%;max-width:${bundle.width + 40}px;height:${bundle.height + 170}px;border:1px solid #5b6b99;border-radius:.4rem;background:#111`;
  const listener = (ev) => {
    if (ev.source !== frame.contentWindow || !ev.data) return;
    if (ev.data.pygmStop === true) { onStop(); return; }
    if (ev.data.pygmConsole !== true) return;
    onConsole({ level: ev.data.level === 'warn' ? 'warn' : 'error', text: String(ev.data.text).slice(0, 2000) });
  };
  window.addEventListener('message', listener);
  frame.srcdoc = html;
  container.append(frame);
  fitFrameToScreen(frame);
  frame.addEventListener('load', () => frame.focus());
  for (const w of bundle.warnings) onConsole({ level: 'warn', text: w });
  return {
    frame, bundle, python: python.state,
    stop() { window.removeEventListener('message', listener); frame.remove(); },
  };
}

/** On a touchscreen (the game page shows its on-screen buttons there), the game is made only as tall as the part of
 * the editor that shows it, and scrolled to its top, so the arrows under the game are on the screen: on a phone the
 * room's own height plus the buttons is far taller than what is left under the toolbar. The game page then shrinks
 * the picture to fit (engine.js _fitTouchLayout). Elsewhere the frame keeps the room's height. */
export function fitFrameToScreen(frame, win = window) {
  const touch = ('ontouchstart' in win) || (win.navigator && win.navigator.maxTouchPoints > 0);
  if (!touch) return false;
  let pane = frame.parentElement;
  while (pane && !/(auto|scroll)/.test(win.getComputedStyle(pane).overflowY)) pane = pane.parentElement;
  if (!pane) return false;
  // What the pane pins over its own top while it scrolls (the editor tabs) hides that much of it.
  let covered = 0;
  for (const child of pane.children) {
    if (child !== frame && win.getComputedStyle(child).position === 'sticky') covered += child.getBoundingClientRect().height;
  }
  const natural = parseFloat(frame.style.height) || 0;
  const visible = pane.clientHeight - covered - 8;
  if (visible > 0 && (!natural || visible < natural)) frame.style.height = `${Math.max(240, visible)}px`;
  pane.scrollTop += frame.getBoundingClientRect().top - pane.getBoundingClientRect().top - covered - 4;
  return true;
}

/** The desktop exporter's file name rule (_sanitize_filename): characters a Windows file name cannot hold become
 * "_", then spaces and dots are trimmed from both ends; "game" when nothing is left. */
export function gameFileName(name) {
  const cleaned = String(name).replace(/[<>:"/\\|?*\x00-\x1f]/g, '_').replace(/^[ .]+|[ .]+$/g, '');
  return `${cleaned || 'game'}.html`;
}

/**
 * The open project as a game anyone can play: one .html file with the engine, the art and the sounds inside, the
 * desktop's default HTML5 export (no console reporter, unlike Play). Returns { html, fileName, warnings }.
 */
export async function exportGame(project, { language = 'en', base = document.baseURI } = {}) {
  const runtime = await loadRuntime(base);
  await project.settled();
  const bundle = await buildBundle(project.toFiles(), { language, notices: runtime.notices, probe: browserProbe });
  const python = await pythonFor(bundle, runtime, base);
  const html = await buildPage(bundle, python.runtime);
  return { html, fileName: gameFileName(bundle.name), warnings: bundle.warnings, python: python.state };
}
