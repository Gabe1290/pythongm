// A drawing surface: OffscreenCanvas where the browser has it (older Safari does not), else a page canvas.
export function makeCanvas(width, height) {
  if (typeof OffscreenCanvas !== 'undefined') return new OffscreenCanvas(width, height);
  const canvas = document.createElement('canvas');
  canvas.width = width; canvas.height = height;
  return canvas;
}

function canvasPng(canvas) {
  if (canvas.convertToBlob) return canvas.convertToBlob({ type: 'image/png' });
  return new Promise((resolve, reject) => canvas.toBlob((b) => (b ? resolve(b) : reject(new Error('no png'))), 'image/png'));
}

/** The first frame of a picture, shrunk (never enlarged) and centred on a 64x64 PNG, as the desktop does. */
export async function browserThumbnail(bytes, mime, frameWidth, frameHeight) {
  const bitmap = await createImageBitmap(new Blob([bytes], { type: mime }));
  const fw = Math.min(frameWidth || bitmap.width, bitmap.width);
  const fh = Math.min(frameHeight || bitmap.height, bitmap.height);
  const scale = Math.min(1, 64 / fw, 64 / fh);
  const w = Math.max(1, Math.round(fw * scale)); const h = Math.max(1, Math.round(fh * scale));
  const canvas = makeCanvas(64, 64);
  canvas.getContext('2d').drawImage(bitmap, 0, 0, fw, fh, Math.floor((64 - w) / 2), Math.floor((64 - h) / 2), w, h);
  return new Uint8Array(await (await canvasPng(canvas)).arrayBuffer());
}

// Browser image probe for bundle.js: size and the bounds of the top-left frame's drawn pixels (alpha above 127,
// as the desktop's pygame mask and HTML5Exporter._fill_auto_collision_bbox).
export async function browserProbe(bytes, mime) {
  const bitmap = await createImageBitmap(new Blob([bytes], { type: mime }));
  const canvas = makeCanvas(bitmap.width, bitmap.height);
  const ctx = canvas.getContext('2d', { willReadFrequently: true });
  ctx.drawImage(bitmap, 0, 0);
  return {
    width: bitmap.width,
    height: bitmap.height,
    bounds(fw, fh) {
      const { data } = ctx.getImageData(0, 0, fw, fh);
      let l = fw; let t = fh; let r = 0; let b = 0; let any = false;
      for (let y = 0; y < fh; y++) for (let x = 0; x < fw; x++) {
        if (data[(y * fw + x) * 4 + 3] > 127) { any = true; if (x < l) l = x; if (x >= r) r = x + 1; if (y < t) t = y; if (y >= b) b = y + 1; }
      }
      return any ? [l, t, r, b] : null;
    },
  };
}
