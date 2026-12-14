// Minimal zip reader/writer with no dependency: the central directory is parsed by hand and
// (de)compression uses the browser's / Node's DecompressionStream('deflate-raw').
// Hardened like the desktop's archive code: unsafe names, encryption, bombs and bad CRCs are refused.

export class ZipError extends Error {
  constructor(code, message) { super(message); this.name = 'ZipError'; this.code = code; }
}

export const LIMITS = { maxEntries: 20000, maxTotalBytes: 512 * 1024 * 1024 };

const te = new TextEncoder();
const td = new TextDecoder('utf-8', { fatal: false });

const CRC_TABLE = (() => {
  const t = new Uint32Array(256);
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    t[n] = c >>> 0;
  }
  return t;
})();

export function crc32(bytes) {
  let c = 0xffffffff;
  for (let i = 0; i < bytes.length; i++) c = CRC_TABLE[(c ^ bytes[i]) & 0xff] ^ (c >>> 8);
  return (c ^ 0xffffffff) >>> 0;
}

/** A normalised entry name, or null if it could escape the project (absolute, "..", drive letter, NUL). */
export function safeEntryName(raw) {
  if (typeof raw !== 'string' || raw === '' || raw.includes('\0')) return null;
  const name = raw.replaceAll('\\', '/');
  if (name.startsWith('/') || /^[A-Za-z]:/.test(name)) return null;
  const parts = name.split('/').filter((p) => p !== '' && p !== '.');
  if (parts.length === 0 || parts.includes('..')) return null;
  return parts.join('/') + (name.endsWith('/') ? '/' : '');
}

async function collect(stream, limit) {
  const reader = stream.getReader();
  const chunks = [];
  let total = 0;
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    total += value.length;
    if (total > limit) { await reader.cancel(); throw new ZipError('too-big', 'an entry is larger than it declares'); }
    chunks.push(value);
  }
  const out = new Uint8Array(total);
  let p = 0;
  for (const c of chunks) { out.set(c, p); p += c.length; }
  return out;
}

async function inflateRaw(bytes, limit) {
  const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('deflate-raw'));
  return collect(stream, limit);
}

async function deflateRaw(bytes) {
  const stream = new Blob([bytes]).stream().pipeThrough(new CompressionStream('deflate-raw'));
  return collect(stream, Infinity);
}

/** buffer: ArrayBuffer | Uint8Array. Returns Map<string, Uint8Array> (directories omitted). */
export async function readZip(buffer) {
  const u8 = buffer instanceof Uint8Array ? buffer : new Uint8Array(buffer);
  const dv = new DataView(u8.buffer, u8.byteOffset, u8.byteLength);
  let eocd = -1;
  for (let i = u8.length - 22; i >= Math.max(0, u8.length - 22 - 65535); i--) {
    if (dv.getUint32(i, true) === 0x06054b50) { eocd = i; break; }
  }
  if (eocd < 0) throw new ZipError('not-a-zip', 'not a zip file');
  const count = dv.getUint16(eocd + 10, true);
  if (count === 0xffff) throw new ZipError('zip64', 'zip64 archives are not supported');
  if (count > LIMITS.maxEntries) throw new ZipError('too-many', 'too many files in the archive');
  let p = dv.getUint32(eocd + 16, true);
  const files = new Map();
  let total = 0;
  for (let n = 0; n < count; n++) {
    if (p + 46 > u8.length || dv.getUint32(p, true) !== 0x02014b50) throw new ZipError('corrupt', 'damaged zip directory');
    const flags = dv.getUint16(p + 8, true), method = dv.getUint16(p + 10, true);
    const crc = dv.getUint32(p + 16, true), csize = dv.getUint32(p + 20, true), usize = dv.getUint32(p + 24, true);
    const nlen = dv.getUint16(p + 28, true), elen = dv.getUint16(p + 30, true), clen = dv.getUint16(p + 32, true);
    const lho = dv.getUint32(p + 42, true);
    const rawName = td.decode(u8.subarray(p + 46, p + 46 + nlen));
    p += 46 + nlen + elen + clen;
    const name = safeEntryName(rawName);
    if (name === null) throw new ZipError('unsafe-name', `unsafe file name in the archive: ${rawName}`);
    if (name.endsWith('/')) continue;
    if (flags & 1) throw new ZipError('encrypted', 'encrypted zip files are not supported');
    if (csize === 0xffffffff || usize === 0xffffffff) throw new ZipError('zip64', 'zip64 archives are not supported');
    total += usize;
    if (total > LIMITS.maxTotalBytes) throw new ZipError('too-big', 'the archive is too large');
    if (lho + 30 > u8.length || dv.getUint32(lho, true) !== 0x04034b50) throw new ZipError('corrupt', 'damaged zip entry');
    const start = lho + 30 + dv.getUint16(lho + 26, true) + dv.getUint16(lho + 28, true);
    if (start + csize > u8.length) throw new ZipError('corrupt', 'zip entry runs past the end of the file');
    const data = u8.subarray(start, start + csize);
    let out;
    if (method === 0) out = data.slice();
    else if (method === 8) out = await inflateRaw(data, usize);
    else throw new ZipError('method', `unsupported compression method ${method}`);
    if (out.length !== usize || crc32(out) !== crc) throw new ZipError('crc', `damaged file in the archive: ${name}`);
    files.set(name, out);
  }
  return files;
}

function dosDateTime(d) {
  const year = Math.min(Math.max(d.getFullYear(), 1980), 2107);
  return [
    (d.getHours() << 11) | (d.getMinutes() << 5) | (d.getSeconds() >> 1),
    ((year - 1980) << 9) | ((d.getMonth() + 1) << 5) | d.getDate(),
  ];
}

/** files: Map<string, Uint8Array>. Returns the zip as a Uint8Array. Entries are sorted, so output is stable. */
export async function writeZip(files, { now = new Date() } = {}) {
  const [dtime, ddate] = dosDateTime(now);
  const parts = [], central = [];
  let offset = 0;
  for (const name of [...files.keys()].sort()) {
    if (safeEntryName(name) === null) throw new ZipError('unsafe-name', `cannot write unsafe name: ${name}`);
    const data = files.get(name);
    const nameBytes = te.encode(name);
    const crc = crc32(data);
    let method = 0, body = data;
    if (data.length > 0) {
      const packed = await deflateRaw(data);
      if (packed.length < data.length) { method = 8; body = packed; }
    }
    const local = new Uint8Array(30 + nameBytes.length);
    const lv = new DataView(local.buffer);
    lv.setUint32(0, 0x04034b50, true); lv.setUint16(4, 20, true); lv.setUint16(6, 0x0800, true);
    lv.setUint16(8, method, true); lv.setUint16(10, dtime, true); lv.setUint16(12, ddate, true);
    lv.setUint32(14, crc, true); lv.setUint32(18, body.length, true); lv.setUint32(22, data.length, true);
    lv.setUint16(26, nameBytes.length, true);
    local.set(nameBytes, 30);
    const cen = new Uint8Array(46 + nameBytes.length);
    const cv = new DataView(cen.buffer);
    cv.setUint32(0, 0x02014b50, true); cv.setUint16(4, 20, true); cv.setUint16(6, 20, true); cv.setUint16(8, 0x0800, true);
    cv.setUint16(10, method, true); cv.setUint16(12, dtime, true); cv.setUint16(14, ddate, true);
    cv.setUint32(16, crc, true); cv.setUint32(20, body.length, true); cv.setUint32(24, data.length, true);
    cv.setUint16(28, nameBytes.length, true); cv.setUint32(42, offset, true);
    cen.set(nameBytes, 46);
    parts.push(local, body);
    central.push(cen);
    offset += local.length + body.length;
  }
  if (files.size > 0xfffe || offset > 0xfffffff0) throw new ZipError('too-big', 'project too large to save as a zip');
  const cdSize = central.reduce((n, c) => n + c.length, 0);
  const end = new Uint8Array(22);
  const ev = new DataView(end.buffer);
  ev.setUint32(0, 0x06054b50, true); ev.setUint16(8, files.size, true); ev.setUint16(10, files.size, true);
  ev.setUint32(12, cdSize, true); ev.setUint32(16, offset, true);
  const all = [...parts, ...central, end];
  const out = new Uint8Array(all.reduce((n, c) => n + c.length, 0));
  let p = 0;
  for (const c of all) { out.set(c, p); p += c.length; }
  return out;
}
