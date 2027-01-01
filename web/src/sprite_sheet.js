// A sprite's frames inside its one picture file, cut as the desktop's sprite editor cuts them
// (SpriteEditor.load_data) and put back side by side as it saves them (strip_h).

import { blankPicture } from './paint_tools.js';
import { makeCanvas } from './image_probe.js';

/** Where each frame lies in a width x height picture: [{x, y, w, h}], never empty (what cannot be cut is one frame). */
export function frameRects(body, width, height) {
  const n = Math.max(1, Math.floor(Number(body.frames)) || 1);
  const whole = [{ x: 0, y: 0, w: width, h: height }];
  const w = Math.floor(Number(body.frame_width)); const h = Math.floor(Number(body.frame_height));
  if (n === 1 || body.animation_type === 'single' || !(w > 0) || !(h > 0)) return whole;
  // a word nobody knows is cut row by row, like "grid", as the engine does
  const across = body.animation_type === 'strip_h' ? n : body.animation_type === 'strip_v' ? 1 : Math.max(1, Math.floor(width / w));
  const rects = Array.from({ length: Math.min(n, width * height) }, (_, i) => ({ x: (i % across) * w, y: Math.floor(i / across) * h, w, h }))
    .filter((r) => r.x + w <= width && r.y + h <= height);
  return rects.length ? rects : whole;
}

export function cutFrame(picture, { x, y, w, h }) {
  const out = blankPicture(w, h);
  for (let row = 0; row < h; row++) {
    const from = ((y + row) * picture.width + x) * 4;
    out.data.set(picture.data.subarray(from, from + w * 4), row * w * 4);
  }
  return out;
}

/** Frames of one size, side by side in one picture. */
export function joinFrames(frames) {
  const { width, height } = frames[0];
  const out = blankPicture(width * frames.length, height);
  const row = width * 4;
  frames.forEach((f, i) => {
    for (let y = 0; y < height; y++) out.data.set(f.data.subarray(y * row, (y + 1) * row), (y * out.width + i * width) * 4);
  });
  return out;
}

/** What the sprite's data says about a picture of `n` frames of w x h (SpriteEditor.get_data). */
export const sheetFields = (n, w, h) => ({ width: w * n, height: h, frame_width: w, frame_height: h, frames: n, animation_type: n > 1 ? 'strip_h' : 'single' });

/** The picture on a canvas of its own size, for drawing it scaled. */
export function rasterOf(picture) {
  const canvas = makeCanvas(picture.width, picture.height);
  canvas.getContext('2d').putImageData(new ImageData(picture.data, picture.width, picture.height), 0, 0);
  return canvas;
}
