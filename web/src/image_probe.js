// Browser image probe for bundle.js: size and the opaque-pixel bounds of the top-left frame.
export async function browserProbe(bytes, mime) {
  const bitmap = await createImageBitmap(new Blob([bytes], { type: mime }));
  const canvas = new OffscreenCanvas(bitmap.width, bitmap.height);
  const ctx = canvas.getContext('2d', { willReadFrequently: true });
  ctx.drawImage(bitmap, 0, 0);
  return {
    width: bitmap.width,
    height: bitmap.height,
    bounds(fw, fh) {
      const { data } = ctx.getImageData(0, 0, fw, fh);
      let l = fw; let t = fh; let r = 0; let b = 0; let any = false;
      for (let y = 0; y < fh; y++) for (let x = 0; x < fw; x++) {
        if (data[(y * fw + x) * 4 + 3] !== 0) { any = true; if (x < l) l = x; if (x >= r) r = x + 1; if (y < t) t = y; if (y >= b) b = y + 1; }
      }
      return any ? [l, t, r, b] : null;
    },
  };
}
