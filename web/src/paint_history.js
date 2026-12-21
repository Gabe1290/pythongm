// Undo and redo for the drawing editors. A stroke keeps only the rectangle it changed; undoing swaps that
// rectangle with the picture, so one copy serves both ways. Steps may belong to different pictures (a sprite's
// frames) or be anything with swap() and bytes (adding a frame).

const LIMIT_BYTES = 64 * 1024 * 1024;

function changedRect(p, before) {
  const { width: w, height: h, data } = p;
  const a = new Uint32Array(before.buffer, before.byteOffset, w * h); const b = new Uint32Array(data.buffer, data.byteOffset, w * h);
  let x0 = w; let x1 = -1; let y0 = h; let y1 = -1;
  for (let y = 0, i = 0; y < h; y++) {
    for (let x = 0; x < w; x++, i++) {
      if (a[i] === b[i]) continue;
      if (x < x0) x0 = x;
      if (x > x1) x1 = x;
      if (y < y0) y0 = y;
      y1 = y;
    }
  }
  return x1 < 0 ? null : { x: x0, y: y0, w: x1 - x0 + 1, h: y1 - y0 + 1 };
}

function rectStep(picture, before, rect) {
  const row = rect.w * 4; const kept = new Uint8ClampedArray(row * rect.h);
  const at = (y) => ((rect.y + y) * picture.width + rect.x) * 4;
  for (let y = 0; y < rect.h; y++) kept.set(before.subarray(at(y), at(y) + row), y * row);
  return {
    picture, bytes: kept.length,
    swap() {
      for (let y = 0; y < rect.h; y++) {
        const now = picture.data.slice(at(y), at(y) + row);
        picture.data.set(kept.subarray(y * row, (y + 1) * row), at(y));
        kept.set(now, y * row);
      }
    },
  };
}

function wholeStep(picture, other) {
  return {
    picture, bytes: other.data.length,
    swap() {
      const now = { width: picture.width, height: picture.height, data: picture.data };
      Object.assign(picture, other);
      other = now;
    },
  };
}

export class PaintHistory {
  constructor(limit = LIMIT_BYTES) { this.limit = limit; this.done = []; this.undone = []; this.open = null; }

  /** Call before a stroke starts changing the picture. */
  begin(picture) { this.open = { picture, before: picture.data.slice() }; }

  /** Call when it ends. Returns whether anything changed (a click that changes nothing is no step). */
  end() {
    const stroke = this.open;
    this.open = null;
    const rect = stroke && changedRect(stroke.picture, stroke.before);
    if (!rect) return false;
    this.record(rectStep(stroke.picture, stroke.before, rect));
    return true;
  }

  /** Puts the picture back as it was at begin(): an interrupted stroke. */
  cancel() {
    if (this.open) this.open.picture.data.set(this.open.before);
    this.open = null;
  }

  /** Gives `picture` the size and pixels of `next` (mirror, resize, scale) as one step. The picture stays the same
   *  object. Returns false when nothing would change. */
  replace(picture, next) {
    if (next.width === picture.width && next.height === picture.height && !changedRect(picture, next.data)) return false;
    const step = wholeStep(picture, { width: next.width, height: next.height, data: next.data });
    step.swap();
    this.record(step);
    return true;
  }

  /** A step already made: { swap(), bytes, picture? }. swap() goes back, and forward again when called again. */
  record(step) {
    this.done.push(step);
    this.undone = [];
    let bytes = this.done.reduce((sum, s) => sum + s.bytes, 0);
    while (bytes > this.limit && this.done.length > 1) bytes -= this.done.shift().bytes;       // the last step always stays
  }

  get canUndo() { return this.done.length > 0; }
  get canRedo() { return this.undone.length > 0; }

  /** Both return the step (its picture is the one to show), or null. */
  undo() { return this._turn(this.done, this.undone); }
  redo() { return this._turn(this.undone, this.done); }
  _turn(from, to) {
    this.cancel();
    const step = from.pop();
    if (!step) return null;
    step.swap();
    to.push(step);
    return step;
  }
}
