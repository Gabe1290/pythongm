// The picture repeated 3 x 3, as large as the window allows, to see whether its edges fit together.

import { rasterOf } from './sprite_sheet.js';
import { t } from './i18n.js';

export function showRepeated(picture) {
  const dialog = document.createElement('dialog');
  dialog.className = 'repeatDialog';
  const title = t('backgroundRepeated');
  dialog.setAttribute('aria-label', title);
  const heading = document.createElement('h2');
  heading.textContent = title;
  const view = document.createElement('canvas');
  view.className = 'spriteCanvas';
  const [w, h] = [picture.width * 3, picture.height * 3];
  const fits = Math.min((innerWidth * 0.9 - 40) / w, (innerHeight * 0.9 - 130) / h);
  const scale = fits >= 1 ? Math.min(8, Math.floor(fits)) : fits;       // whole numbers keep pixels square
  // every copy has the same whole size, so shrinking does not draw seams that are not there
  const cw = Math.max(1, Math.round(picture.width * scale)); const ch = Math.max(1, Math.round(picture.height * scale));
  view.width = cw * 3; view.height = ch * 3;
  const g = view.getContext('2d');
  g.imageSmoothingEnabled = scale < 1;
  const one = rasterOf(picture);
  for (let i = 0; i < 9; i++) g.drawImage(one, (i % 3) * cw, Math.floor(i / 3) * ch, cw, ch);
  const close = document.createElement('button');
  close.type = 'button'; close.textContent = t('close'); close.onclick = () => dialog.close();
  const row = document.createElement('p');
  row.append(close);
  dialog.append(heading, view, row);
  dialog.addEventListener('keydown', (ev) => ev.stopPropagation());           // Escape closes this window and nothing else
  dialog.addEventListener('close', () => dialog.remove());
  document.body.append(dialog);
  dialog.showModal();
  close.focus();
}
