// PNG reading and writing for the drawing editors, with exact pixels. A canvas stores colour multiplied by its
// opacity, so a half-transparent pixel read back from it has changed; here every value stays as it is in the file.
// Measurements: docs/WEB_PAINT_EDITORS_PLAN.md, P1.

const SIGNATURE = [137, 80, 78, 71, 13, 10, 26, 10];
const CHANNELS = { 0: 1, 2: 3, 3: 1, 4: 2, 6: 4 };        // by PNG colour type

const CRC = new Uint32Array(256).map((_, n) => { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; return c; });
function crc32(bytes) {
  let c = 0xffffffff;
  for (let i = 0; i < bytes.length; i++) c = CRC[(c ^ bytes[i]) & 255] ^ (c >>> 8);
  return (c ^ 0xffffffff) >>> 0;
}

async function through(stream, bytes) {
  return new Uint8Array(await new Response(new Blob([bytes]).stream().pipeThrough(stream)).arrayBuffer());
}

/** Undo the row filters in place; returns the bytes without the filter column. */
function unfilter(raw, stride, height, bpp) {
  const out = new Uint8Array(stride * height);
  for (let y = 0; y < height; y++) {
    const from = y * (stride + 1); const type = raw[from]; const at = y * stride; const up = at - stride;
    if (type > 4) return null;
    for (let i = 0; i < stride; i++) {
      const v = raw[from + 1 + i];
      const a = i >= bpp ? out[at + i - bpp] : 0;
      const b = y ? out[up + i] : 0;
      let add = 0;
      if (type === 1) add = a;
      else if (type === 2) add = b;
      else if (type === 3) add = (a + b) >> 1;
      else if (type === 4) {
        const c = y && i >= bpp ? out[up + i - bpp] : 0;
        const pa = Math.abs(b - c); const pb = Math.abs(a - c); const pc = Math.abs(a + b - 2 * c);
        add = pa <= pb && pa <= pc ? a : pb <= pc ? b : c;
      }
      out[at + i] = v + add;
    }
  }
  return out;
}

/** { width, height, data } with straight (not premultiplied) RGBA, or null for a file this reader leaves to the
 *  browser: not a PNG, damaged, interlaced, or 16 bits per channel. */
export async function decodePng(bytes) {
  if (bytes.length < 45 || SIGNATURE.some((v, i) => bytes[i] !== v)) return null;
  const view = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
  let head = null; let palette = null; let clear = null; const parts = [];
  for (let at = 8; at + 12 <= bytes.length;) {
    const size = view.getUint32(at);
    if (at + 12 + size > bytes.length) return null;
    const type = String.fromCharCode(...bytes.subarray(at + 4, at + 8));
    const body = bytes.subarray(at + 8, at + 8 + size);
    if (type === 'IHDR') head = { w: view.getUint32(at + 8), h: view.getUint32(at + 12), depth: body[8], color: body[9], interlace: body[12] };
    else if (type === 'PLTE') palette = body;
    else if (type === 'tRNS') clear = body;
    else if (type === 'IDAT') parts.push(body);
    else if (type === 'IEND') break;
    at += 12 + size;
  }
  if (!head || !head.w || !head.h || !parts.length || head.interlace || head.depth > 8 || !CHANNELS[head.color]) return null;
  if (head.color === 3 && !palette) return null;
  if (head.depth < 8 && head.color !== 0 && head.color !== 3) return null;
  const { w, h, depth, color } = head;
  const channels = CHANNELS[color];
  const stride = Math.ceil((w * channels * depth) / 8);
  let raw;
  try { raw = await through(new DecompressionStream('deflate'), await new Blob(parts).arrayBuffer()); } catch { return null; }
  if (raw.length < (stride + 1) * h) return null;
  const px = unfilter(raw, stride, h, Math.max(1, (channels * depth) >> 3));
  if (!px) return null;
  if (color === 6) return { width: w, height: h, data: new Uint8ClampedArray(px.buffer) };

  const data = new Uint8ClampedArray(w * h * 4);
  const max = (1 << depth) - 1;
  const key = clear && color !== 3 ? Array.from({ length: clear.length >> 1 }, (_, i) => (clear[2 * i] << 8) | clear[2 * i + 1]) : null;
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      const o = (y * w + x) * 4; const p = y * stride + x * channels;
      if (color === 2) {
        data[o] = px[p]; data[o + 1] = px[p + 1]; data[o + 2] = px[p + 2];
        data[o + 3] = key && px[p] === key[0] && px[p + 1] === key[1] && px[p + 2] === key[2] ? 0 : 255;
      } else if (color === 4) {
        data[o] = data[o + 1] = data[o + 2] = px[p]; data[o + 3] = px[p + 1];
      } else {
        const v = depth === 8 ? px[p] : (px[y * stride + ((x * depth) >> 3)] >> (8 - depth - ((x * depth) & 7))) & max;
        if (color === 3) {
          data[o] = palette[v * 3]; data[o + 1] = palette[v * 3 + 1]; data[o + 2] = palette[v * 3 + 2];
          data[o + 3] = clear && v < clear.length ? clear[v] : 255;
        } else {
          data[o] = data[o + 1] = data[o + 2] = (v * 255) / max; data[o + 3] = key && v === key[0] ? 0 : 255;
        }
      }
    }
  }
  return { width: w, height: h, data };
}

function chunk(type, body) {
  const out = new Uint8Array(12 + body.length); const view = new DataView(out.buffer);
  view.setUint32(0, body.length);
  for (let i = 0; i < 4; i++) out[4 + i] = type.charCodeAt(i);
  out.set(body, 8);
  view.setUint32(8 + body.length, crc32(out.subarray(4, 8 + body.length)));
  return out;
}

/** RGBA pixels as the bytes of an 8-bit RGBA PNG. */
export async function encodePng({ width, height, data }) {
  const stride = width * 4;
  const raw = new Uint8Array((stride + 1) * height);
  for (let y = 0; y < height; y++) {                      // "up" where the row repeats the one above, else "left"
    const at = y * stride; const to = y * (stride + 1);
    let left = 0; let up = 0;
    for (let i = 0; i < stride; i++) {
      if (data[at + i] !== (i >= 4 ? data[at + i - 4] : 0)) left++;
      if (data[at + i] !== (y ? data[at + i - stride] : 0)) up++;
    }
    const useUp = y > 0 && up <= left;
    raw[to] = useUp ? 2 : 1;
    for (let i = 0; i < stride; i++) raw[to + 1 + i] = data[at + i] - (useUp ? data[at + i - stride] : i >= 4 ? data[at + i - 4] : 0);
  }
  const head = new Uint8Array(13); const view = new DataView(head.buffer);
  view.setUint32(0, width); view.setUint32(4, height);
  head[8] = 8; head[9] = 6;
  const body = await through(new CompressionStream('deflate'), raw);
  const all = new Blob([new Uint8Array(SIGNATURE), chunk('IHDR', head), chunk('IDAT', body), chunk('IEND', new Uint8Array(0))]);
  return new Uint8Array(await all.arrayBuffer());
}
