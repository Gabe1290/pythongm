// The drawing tools of the sprite and background editors, without a screen. A picture is { width, height, data }
// with straight RGBA bytes (png.js); a colour is [r, g, b, a]. Ported from editors/sprite_editor/sprite_tools.py;
// tests/test_web_paint_tools.py runs the same strokes through both and compares every pixel.

export const CLEAR = [0, 0, 0, 0];
export const blankPicture = (width, height) => ({ width, height, data: new Uint8ClampedArray(width * height * 4) });
export const copyPicture = (p) => ({ width: p.width, height: p.height, data: p.data.slice() });

const inside = (p, x, y) => x >= 0 && y >= 0 && x < p.width && y < p.height;

export function setPixel(p, x, y, color) {
  if (!inside(p, x, y)) return;
  const at = (y * p.width + x) * 4;
  for (let i = 0; i < 4; i++) p.data[at + i] = color[i];
}

export function getPixel(p, x, y) {
  if (!inside(p, x, y)) return null;
  const at = (y * p.width + x) * 4;
  return Array.from(p.data.subarray(at, at + 4));
}

// ---- shapes: each calls plot(x, y) for its pixels, for the picture itself or for a preview drawn over it

export function linePixels(x0, y0, x1, y1, plot) {                     // Bresenham
  const dx = Math.abs(x1 - x0); const dy = Math.abs(y1 - y0);
  const sx = x0 < x1 ? 1 : -1; const sy = y0 < y1 ? 1 : -1;
  let err = dx - dy;
  for (;;) {
    plot(x0, y0);
    if (x0 === x1 && y0 === y1) return;
    const e2 = 2 * err;
    if (e2 > -dy) { err -= dy; x0 += sx; }
    if (e2 < dx) { err += dx; y0 += sy; }
  }
}

export function rectanglePixels(xa, ya, xb, yb, filled, plot) {
  const x0 = Math.min(xa, xb); const x1 = Math.max(xa, xb);
  const y0 = Math.min(ya, yb); const y1 = Math.max(ya, yb);
  for (let y = y0; y <= y1; y++) {
    if (filled || y === y0 || y === y1) for (let x = x0; x <= x1; x++) plot(x, y);
    else { plot(x0, y); plot(x1, y); }
  }
}

export function ellipsePixels(xa, ya, xb, yb, filled, plot) {          // midpoint algorithm, as the desktop has it
  const cx = (xa + xb) / 2; const cy = (ya + yb) / 2;
  const rx = Math.abs(xb - xa) / 2; const ry = Math.abs(yb - ya) / 2;
  if (rx < 0.5 || ry < 0.5) { plot(Math.trunc(cx), Math.trunc(cy)); return; }
  const rows = new Map();
  const four = (px, py) => {
    for (const x of [Math.trunc(cx + px), Math.trunc(cx - px)]) {
      for (const y of [Math.trunc(cy + py), Math.trunc(cy - py)]) {
        plot(x, y);
        if (!filled) continue;
        const row = rows.get(y);
        if (!row) rows.set(y, [x, x]);
        else { row[0] = Math.min(row[0], x); row[1] = Math.max(row[1], x); }
      }
    }
  };
  const rx2 = rx * rx; const ry2 = ry * ry;
  let x = 0; let y = ry; let dx = 0; let dy = 2 * rx2 * y;
  let d = ry2 - rx2 * ry + 0.25 * rx2;
  while (dx < dy) {
    four(x, y);
    x += 1; dx += 2 * ry2;
    if (d < 0) d += dx + ry2;
    else { y -= 1; dy -= 2 * rx2; d += dx - dy + ry2; }
  }
  d = ry2 * (x + 0.5) * (x + 0.5) + rx2 * (y - 1) * (y - 1) - rx2 * ry2;
  while (y >= 0) {
    four(x, y);
    y -= 1; dy -= 2 * rx2;
    if (d > 0) d += rx2 - dy;
    else { x += 1; dx += 2 * ry2; d += dx - dy + rx2; }
  }
  for (const [row, [from, to]] of rows) for (let px = from; px <= to; px++) plot(px, row);
}

/** Fill the area of one colour around (x, y), four directions. */
export function floodFill(p, x, y, color) {
  if (!inside(p, x, y)) return;
  const { width: w, height: h } = p;
  const px = new Uint32Array(p.data.buffer, p.data.byteOffset, w * h);
  const target = px[y * w + x];
  const paint = new Uint32Array(new Uint8Array(color).buffer)[0];
  if (target === paint) return;
  const todo = [y * w + x];
  px[todo[0]] = paint;
  while (todo.length) {
    const at = todo.pop(); const col = at % w;
    if (col > 0 && px[at - 1] === target) { px[at - 1] = paint; todo.push(at - 1); }
    if (col < w - 1 && px[at + 1] === target) { px[at + 1] = paint; todo.push(at + 1); }
    if (at >= w && px[at - w] === target) { px[at - w] = paint; todo.push(at - w); }
    if (at < w * (h - 1) && px[at + w] === target) { px[at + w] = paint; todo.push(at + w); }
  }
}

// ---- tools: press / move / release in picture coordinates (they may lie outside the picture)
// options: { size (pencil and eraser, 1-16), filled (rectangle and ellipse) }, read at every step.

class Brush {
  constructor(options, erase) { this.options = options; this.erase = erase; this.last = null; }
  _dab(p, x, y, color) {
    const size = this.options.size || 1; const half = size >> 1;
    for (let dy = 0; dy < size; dy++) for (let dx = 0; dx < size; dx++) setPixel(p, x - half + dx, y - half + dy, color);
  }
  press(p, x, y, color) { this.last = [x, y]; this._dab(p, x, y, this.erase ? CLEAR : color); }
  move(p, x, y, color) {
    if (!this.last) return;
    linePixels(...this.last, x, y, (px, py) => this._dab(p, px, py, this.erase ? CLEAR : color));
    this.last = [x, y];
  }
  release() { this.last = null; }
  reset() { this.last = null; }
}

class Shape {
  constructor(options, pixels) { this.options = options; this.pixels = pixels; this.reset(); }
  press(p, x, y) { this.start = [x, y]; this.end = [x, y]; }
  move(p, x, y) { if (this.start) this.end = [x, y]; }
  release(p, x, y, color) {
    if (!this.start) return;
    this.end = [x, y];
    this.preview((px, py) => setPixel(p, px, py, color));
    this.reset();
  }
  /** The pixels the shape would draw if the button were released now. */
  preview(plot) { if (this.start) this.pixels(...this.start, ...this.end, this.options, plot); }
  reset() { this.start = null; this.end = null; }
}

class Fill {
  press(p, x, y, color) { floodFill(p, x, y, color); }
  move() {}
  release() {}
  reset() {}
}

class Picker {
  constructor() { this.picked = null; }
  press(p, x, y) { this.picked = getPixel(p, x, y) || this.picked; }
  move(p, x, y) { this.press(p, x, y); }
  release() {}
  reset() { this.picked = null; }
}

function cutOut(p, r) {                                                // outside the picture is transparent
  const out = blankPicture(r.w, r.h);
  for (let y = 0; y < r.h; y++) for (let x = 0; x < r.w; x++) { const c = getPixel(p, r.x + x, r.y + y); if (c) setPixel(out, x, y, c); }
  return out;
}

/** Lay `top` over the picture at (x0, y0). Where nothing has to be mixed, the exact values are kept. */
export function stamp(p, top, x0, y0) {
  for (let y = 0; y < top.height; y++) {
    for (let x = 0; x < top.width; x++) {
      const over = getPixel(top, x, y); const under = getPixel(p, x0 + x, y0 + y);
      if (!under || !over[3]) continue;
      if (over[3] === 255 || !under[3]) { setPixel(p, x0 + x, y0 + y, over); continue; }
      const a = over[3] / 255; const b = (under[3] / 255) * (1 - a); const sum = a + b;
      setPixel(p, x0 + x, y0 + y, [0, 1, 2].map((i) => Math.round((over[i] * a + under[i] * b) / sum)).concat(Math.round(sum * 255)));
    }
  }
}

let clipboard = null;                                                  // shared by every open picture, as on the desktop

/** Rectangle selection. `rect` {x, y, w, h} is what is selected; `floating` holds pixels lifted off the picture
 *  (being dragged, or just pasted), which commit() lays down again. */
class Select {
  constructor() { this.reset(); }
  _hit(x, y) { const r = this.rect; return r && x >= r.x && y >= r.y && x < r.x + r.w && y < r.y + r.h; }
  _between(x, y) {
    const [sx, sy] = this.start;
    return { x: Math.min(sx, x), y: Math.min(sy, y), w: Math.abs(x - sx) + 1, h: Math.abs(y - sy) + 1 };
  }
  press(p, x, y) {
    if (this._hit(x, y)) {
      if (!this.floating) { this.floating = cutOut(p, this.rect); this._clear(p); }
      this.grip = [x - this.rect.x, y - this.rect.y];
      return;
    }
    if (this.floating) this.commit(p);
    this.start = [x, y];
    this.rect = null;
  }
  move(p, x, y) {
    if (this.grip) this.rect = { ...this.rect, x: x - this.grip[0], y: y - this.grip[1] };
    else if (this.start) this.rect = this._between(x, y);
  }
  release(p, x, y) {
    if (this.grip) {                                                   // laid down at once; it stays selected
      const { rect } = this;
      this.commit(p);
      this.rect = rect;
    } else if (this.start) {
      const r = this._between(x, y);
      this.rect = r.w > 1 || r.h > 1 ? r : null;
      this.start = null;
    }
  }
  _clear(p) { const r = this.rect; rectanglePixels(r.x, r.y, r.x + r.w - 1, r.y + r.h - 1, true, (x, y) => setPixel(p, x, y, CLEAR)); }
  commit(p) { if (this.floating) stamp(p, this.floating, this.rect.x, this.rect.y); this.reset(); }
  remove(p) {
    if (!this.rect) return false;
    if (!this.floating) this._clear(p);
    this.reset();
    return true;
  }
  copy(p) {
    if (!this.rect) return false;
    clipboard = this.floating ? copyPicture(this.floating) : cutOut(p, this.rect);
    return true;
  }
  cut(p) { return this.copy(p) && this.remove(p); }
  get canPaste() { return clipboard !== null; }
  paste(p) {
    if (!clipboard) return false;
    this.commit(p);
    this.floating = copyPicture(clipboard);
    this.rect = { x: 0, y: 0, w: clipboard.width, h: clipboard.height };
    return true;
  }
  all(p) { this.commit(p); this.rect = { x: 0, y: 0, w: p.width, h: p.height }; }
  reset() { this.start = null; this.rect = null; this.floating = null; this.grip = null; }
}

/** The eight tools, sharing `options`. */
export function createTools(options = { size: 1, filled: false }) {
  return {
    pencil: new Brush(options, false),
    eraser: new Brush(options, true),
    color_picker: new Picker(),
    fill: new Fill(),
    line: new Shape(options, (x0, y0, x1, y1, o, plot) => linePixels(x0, y0, x1, y1, plot)),
    rectangle: new Shape(options, (x0, y0, x1, y1, o, plot) => rectanglePixels(x0, y0, x1, y1, o.filled, plot)),
    ellipse: new Shape(options, (x0, y0, x1, y1, o, plot) => ellipsePixels(x0, y0, x1, y1, o.filled, plot)),
    select: new Select(),
  };
}

// ---- whole-picture changes: each returns a new picture

function remap(p, from) {
  const out = blankPicture(p.width, p.height);
  const src = new Uint32Array(p.data.buffer, p.data.byteOffset, p.width * p.height); const dst = new Uint32Array(out.data.buffer);
  for (let y = 0, i = 0; y < p.height; y++) for (let x = 0; x < p.width; x++, i++) dst[i] = src[from(x, y)];
  return out;
}
export const mirrorHorizontal = (p) => remap(p, (x, y) => y * p.width + p.width - 1 - x);
export const mirrorVertical = (p) => remap(p, (x, y) => (p.height - 1 - y) * p.width + x);

/** A canvas of another size, the content kept at its own. Anchors: 0 = left / top, 0.5 = middle, 1 = right / bottom. */
export function resizeCanvas(p, width, height, anchorX = 0, anchorY = 0) {
  const out = blankPicture(width, height);
  stamp(out, p, Math.trunc((width - p.width) * anchorX), Math.trunc((height - p.height) * anchorY));
  return out;
}

/** For each new row or column: which old ones it is made of, and how much of each. */
function weights(from, to) {
  return Array.from({ length: to }, (_, i) => {
    if (to < from) {                                                   // smaller: the average of what it covers
      const a = (i * from) / to; const b = ((i + 1) * from) / to; const list = [];
      for (let k = Math.floor(a); k < Math.min(from, Math.ceil(b)); k++) list.push([k, (Math.min(b, k + 1) - Math.max(a, k)) / (b - a)]);
      return list;
    }
    const at = Math.min(from - 1, Math.max(0, ((i + 0.5) * from) / to - 0.5)); const k = Math.floor(at);
    return k + 1 < from ? [[k, 1 - at + k], [k + 1, at - k]] : [[k, 1]];
  });
}

/** Stretch the content to another size, smoothly, as the desktop's "Scale Image" does. */
export function scalePicture(p, width, height) {
  const { width: w, height: h, data } = p;
  if (w === width && h === height) return copyPicture(p);
  const across = weights(w, width); const down = weights(h, height);
  const rows = new Float32Array(width * h * 4);                        // colour times opacity, so clear pixels add no colour
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < width; x++) {
      const o = (y * width + x) * 4;
      for (const [k, part] of across[x]) {
        const i = (y * w + k) * 4; const a = data[i + 3] * part;
        rows[o] += data[i] * a; rows[o + 1] += data[i + 1] * a; rows[o + 2] += data[i + 2] * a; rows[o + 3] += a;
      }
    }
  }
  const out = blankPicture(width, height);
  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      let r = 0; let g = 0; let b = 0; let a = 0;
      for (const [k, part] of down[y]) {
        const i = (k * width + x) * 4;
        r += rows[i] * part; g += rows[i + 1] * part; b += rows[i + 2] * part; a += rows[i + 3] * part;
      }
      if (Math.round(a)) setPixel(out, x, y, [r / a, g / a, b / a, a]);   // the clamped array rounds
    }
  }
  return out;
}
