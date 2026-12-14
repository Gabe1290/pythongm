// Asset-name validation: a port of widgets/asset_tree/asset_utils.py validate_asset_name (same rules, same
// English messages -- tests/test_web_assets.py pins them), plus the rules only a browser editor needs.
//
// The desktop's Create-asset menu once skipped this check and lost whole saves to a name like "obj/foo"
// (docs/FULL_AUDIT_2026-09-07.md, H6); every way of naming an asset here goes through validateNewAssetName.

import { t } from './i18n.js';

const INVALID_CHARS = ['<', '>', ':', '"', '/', '\\', '|', '?', '*'];
const RESERVED = new Set([
  'CON', 'PRN', 'AUX', 'NUL',
  'COM1', 'COM2', 'COM3', 'COM4', 'COM5', 'COM6', 'COM7', 'COM8', 'COM9',
  'LPT1', 'LPT2', 'LPT3', 'LPT4', 'LPT5', 'LPT6', 'LPT7', 'LPT8', 'LPT9',
]);
const MAX_LENGTH = 100;

// A JS object lists names like "7" before every other key, whatever order the file had them in, so a table
// keyed by such names would silently change order (a room table's order is the game's room order).
const INTEGER_LIKE = /^(0|[1-9]\d*)$/;
export const isIntegerLikeName = (name) => INTEGER_LIKE.test(name) && Number(name) < 4294967295;

/** The desktop rules. Returns { valid, code, message }; the name is judged after trimming, as on the desktop. */
export function validateAssetName(name) {
  const bad = (code, vars) => ({ valid: false, code, message: t(`name_${code}`, vars) });
  if (typeof name !== 'string' || name.trim() === '') return bad('empty');
  const n = name.trim();
  const found = INVALID_CHARS.filter((c) => n.includes(c));
  if (found.length) return bad('chars', { chars: found.join(', ') });
  if (RESERVED.has(n.toUpperCase())) return bad('reserved', { name: n });
  if ([...n].length > MAX_LENGTH) return bad('long');
  if (n.startsWith('.') || n.endsWith('.')) return bad('dot');
  return { valid: true, code: 'ok', message: 'Valid' };
}

/** The rules for a NEW name among `existing` (names of the same kind): the desktop rules, plus
 *  - no name made only of digits (they would reorder a table, see above),
 *  - no name that differs from an existing one only by letter case (files "Foo.json"/"foo.json" collide
 *    on Windows and macOS when the zip is unpacked).
 *  Returns { valid, name (trimmed), code, message }. */
export function validateNewAssetName(name, existing = []) {
  const base = validateAssetName(name);
  if (!base.valid) return { ...base, name: typeof name === 'string' ? name.trim() : '' };
  const n = name.trim();
  if (isIntegerLikeName(n)) return { valid: false, name: n, code: 'digits', message: t('name_digits') };
  const lower = n.toLowerCase();
  for (const e of existing) {
    if (e === n) return { valid: false, name: n, code: 'exists', message: t('name_exists', { name: n }) };
    if (String(e).toLowerCase() === lower) return { valid: false, name: n, code: 'exists', message: t('name_exists_case', { name: n, other: e }) };
  }
  return { valid: true, name: n, code: 'ok', message: 'Valid' };
}

/** AssetManager.get_unique_asset_name: base, base_1, base_2, ... (case-insensitively unused). */
export function uniqueAssetName(base, existing) {
  const taken = new Set([...existing].map((e) => String(e).toLowerCase()));
  if (!taken.has(base.toLowerCase())) return base;
  let i = 1;
  while (taken.has(`${base}_${i}`.toLowerCase())) i++;
  return `${base}_${i}`;
}
