// The frames of a sprite under the drawing surface: a small picture of each, the desktop's buttons (add, duplicate,
// delete, play / stop) and three of ours (move left, move right, show the previous frame faintly).

import { t } from './i18n.js';
import { PAINT_ICONS } from './icons.js';
import { rasterOf } from './sprite_sheet.js';

const THUMB = 56;

function el(tag, props = {}, ...children) {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children);
  return node;
}

function paintThumb(canvas, picture) {
  const g = canvas.getContext('2d');
  const scale = Math.min(THUMB / picture.width, THUMB / picture.height);
  const w = Math.max(1, Math.round(picture.width * scale)); const h = Math.max(1, Math.round(picture.height * scale));
  g.clearRect(0, 0, THUMB, THUMB);
  g.imageSmoothingEnabled = scale < 1;
  g.drawImage(rasterOf(picture), Math.floor((THUMB - w) / 2), Math.floor((THUMB - h) / 2), w, h);
}

/** on: { select(i), add, duplicate, remove, left, right, play, previous }. Returns { element, show(state), refresh(picture) }. */
export function createFrameStrip(on) {
  const iconButton = (icon, title, run) => {
    const b = el('button', { type: 'button', className: 'paintButton', title, onclick: run });
    b.innerHTML = PAINT_ICONS[icon];                 // fixed strings
    b.setAttribute('aria-label', title);
    b.dataset.frame = icon;
    return b;
  };
  const add = iconButton('frameAdd', t('frameAdd'), on.add);
  const duplicate = iconButton('copy', t('frameDuplicate'), on.duplicate);
  const remove = iconButton('remove', t('frameDelete'), on.remove);
  const left = iconButton('frameLeft', t('frameLeft'), on.left);
  const right = iconButton('frameRight', t('frameRight'), on.right);
  const play = iconButton('framePlay', t('framePlay'), on.play);
  const previous = iconButton('framePrevious', t('framePrevious'), on.previous);
  duplicate.dataset.frame = 'frameDuplicate'; remove.dataset.frame = 'frameDelete';
  const group = (...items) => el('span', { className: 'paintGroup' }, ...items);
  const count = el('output', { className: 'muted frameCount' });
  const list = el('div', { className: 'frameList' });
  const element = el('div', { className: 'frameStrip' },
    el('div', { className: 'paintBar' }, group(add, duplicate, remove), group(left, right), group(play, previous), count), list);
  let shown = [];                                    // the frame each small picture shows
  let current = 0;

  list.addEventListener('keydown', (ev) => {
    const step = { ArrowLeft: -1, ArrowRight: 1 }[ev.key];
    if (!step || !shown[current + step]) return;
    ev.preventDefault();
    on.select(current + step);
  });

  function show({ frames, index, playing, faint, full }) {
    const focused = list.contains(document.activeElement);
    if (frames.length !== shown.length || frames.some((f, i) => f !== shown[i])) {
      const known = new Map(shown.map((f, i) => [f, list.children[i]?.querySelector('canvas')]));
      list.replaceChildren(...frames.map((f, i) => {
        let canvas = known.get(f);
        if (!canvas) { canvas = el('canvas', { width: THUMB, height: THUMB }); paintThumb(canvas, f); }
        const b = el('button', { type: 'button', className: 'frameThumb', onclick: () => on.select(i) }, canvas, String(i + 1));
        b.setAttribute('aria-label', t('frameN', { n: i + 1 }));
        return b;
      }));
      shown = [...frames];
    }
    current = index;
    [...list.children].forEach((b, i) => { b.setAttribute('aria-pressed', String(i === index)); b.tabIndex = i === index ? 0 : -1; });
    const now = list.children[index];
    if (focused) now.focus({ preventScroll: true });
    if (now.offsetLeft < list.scrollLeft) list.scrollLeft = now.offsetLeft;
    else if (now.offsetLeft + now.offsetWidth > list.scrollLeft + list.clientWidth) list.scrollLeft = now.offsetLeft + now.offsetWidth - list.clientWidth;
    count.textContent = `${index + 1} / ${frames.length}`;
    add.disabled = duplicate.disabled = full;
    remove.disabled = frames.length < 2;
    left.disabled = index === 0; right.disabled = index === frames.length - 1;
    play.disabled = frames.length < 2;
    previous.setAttribute('aria-pressed', String(faint));
    if (play.dataset.playing !== String(playing)) {
      play.dataset.playing = String(playing);
      play.innerHTML = PAINT_ICONS[playing ? 'frameStop' : 'framePlay'];
      play.title = playing ? t('frameStop') : t('framePlay');
      play.setAttribute('aria-label', play.title);
    }
  }
  /** The pixels of this frame changed. */
  const refresh = (picture) => { const i = shown.indexOf(picture); if (i >= 0) paintThumb(list.children[i].querySelector('canvas'), picture); };
  return { element, show, refresh };
}
