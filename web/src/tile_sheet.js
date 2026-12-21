// The grid of a tilesheet (a background cut into tiles): the same fields, limits and starting values as the desktop's
// background editor and Tile Palette (editors/background_editor/background_editor_main.py).

/** field: [smallest, largest, value when the project has none]. */
export const TILE_FIELDS = {
  tile_width: [1, 512, 16], tile_height: [1, 512, 16], h_sep: [0, 64, 0], v_sep: [0, 64, 0], h_offset: [0, 512, 0], v_offset: [0, 512, 0],
};

/** What the grid's boxes show for a background: its own numbers, or the starting values. */
export function tileGrid(body) {
  return Object.fromEntries(Object.entries(TILE_FIELDS).map(([key, [lo, hi, start]]) => {
    const value = Math.trunc(Number(body[key])) || start;
    return [key, Math.min(hi, Math.max(lo, value))];
  }));
}

/** The left (or top) edges of the tiles that start inside `length` pixels; from / to: only those that show between them. */
export function tileEdges(length, size, gap, offset, from = 0, to = length) {
  const step = size + gap;
  const edges = [];
  for (let at = offset + Math.max(0, Math.floor((from - offset) / step)) * step; at < Math.min(length, to); at += step) edges.push(at);
  return edges;
}

/** Outlines every tile on the picture, whose top left corner is at (x, y) of the view. Tiles too small to be seen
 *  apart at this zoom are left out: their outlines would hide the picture. */
export function drawTileGrid(ctx, body, picture, { x, y, zoom }) {
  const g = tileGrid(body);
  if (Math.min(g.tile_width, g.tile_height) * zoom < 3) return;
  const scale = ctx.getTransform().a;                           // screen pixels per page pixel
  const vw = ctx.canvas.width / scale; const vh = ctx.canvas.height / scale;
  const across = tileEdges(picture.width, g.tile_width, g.h_sep, g.h_offset, -x / zoom, (vw - x) / zoom);
  const down = tileEdges(picture.height, g.tile_height, g.v_sep, g.v_offset, -y / zoom, (vh - y) / zoom);
  ctx.save();
  ctx.beginPath(); ctx.rect(x, y, picture.width * zoom, picture.height * zoom); ctx.clip();
  ctx.lineWidth = 1;
  ctx.beginPath();
  for (const left of across) for (const top of down) ctx.rect(x + left * zoom + 0.5, y + top * zoom + 0.5, g.tile_width * zoom - 1, g.tile_height * zoom - 1);
  for (const colour of ['rgba(0,0,0,.63)', 'rgba(255,255,0,.78)']) { ctx.strokeStyle = colour; ctx.stroke(); }      // dark, then light: readable on any picture
  ctx.restore();
}
