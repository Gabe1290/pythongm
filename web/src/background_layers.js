// A room's background pictures as the game draws them before anything scrolls (engine.js GameRoom._drawBgLayers,
// runtime/room.py). tests/test_web_background_layers.py compares the two pixel by pixel.

const isObj = (v) => v !== null && typeof v === 'object' && !Array.isArray(v);

/** The layers the game shows, back to front. Any visible layer replaces the older single background. */
export function visibleLayers(room) {
  const layers = (Array.isArray(room.backgrounds) ? room.backgrounds : []).filter((l) => isObj(l) && l.visible);
  if (layers.length || !room.background_image) return layers;
  return [{ visible: true, background_image: room.background_image, tile_h: room.tile_horizontal, tile_v: room.tile_vertical,
    hspeed: room.bg_hspeed, vspeed: room.bg_vspeed, stretch: room.bg_stretch ?? true }];
}

/** One layer. A scrolling layer repeats in its direction of travel; an untiled one is drawn once, stretched if asked. */
export function drawLayer(ctx, layer, image, width, height) {
  if (!image) return;
  const iw = image.width; const ih = image.height;
  const x = Number(layer.x) || 0; const y = Number(layer.y) || 0;
  const tileH = Boolean(layer.tile_h) || Boolean(Number(layer.hspeed));
  const tileV = Boolean(layer.tile_v) || Boolean(Number(layer.vspeed));
  if (!tileH && !tileV) {
    if (layer.stretch) ctx.drawImage(image, x, y, width, height); else ctx.drawImage(image, x, y);
    return;
  }
  const before = (offset, size) => ((offset % size) + size) % size - size;     // start one picture early, to cover the edge
  for (let px = tileH ? before(x, iw) : x; px < width; px += tileH ? iw : width) {
    for (let py = tileV ? before(y, ih) : y; py < height; py += tileV ? ih : height) ctx.drawImage(image, px, py);
  }
}
