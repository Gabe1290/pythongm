// Project-file format-version guard: a port of core/project_format.py.
// A project saved by a newer format than this build understands is refused
// before anything can load it and later save over it (docs/extension_compat_2_0/PLAN.md (deleted), Task 1).
// tests/test_web_skeleton.py pins SUPPORTED_FORMAT and the parsing rules to the Python original.

export const SUPPORTED_FORMAT = [1, 9];

export class ProjectTooNewError extends Error {
  constructor(fmt) {
    super(`Project format ${fmt[0]}.${fmt[1]} is newer than this build supports ` +
          `(up to ${SUPPORTED_FORMAT[0]}.${SUPPORTED_FORMAT[1]})`);
    this.name = 'ProjectTooNewError';
    this.code = 'too-new';
    this.fmt = fmt;
  }
}

// Python's int(): optional sign and surrounding whitespace, then decimal digits of ANY script
// (int("١٩") is 19); anything else ("2x") is an error and means 1.0.
const INT_RE = /^\s*[+-]?\p{Nd}+\s*$/u;

function digitValue(ch) {            // value of a Unicode decimal digit: runs of Nd characters are sets of ten
  let start = ch.codePointAt(0);
  const cp = start;
  while (/^\p{Nd}$/u.test(String.fromCodePoint(start - 1))) start--;
  return (cp - start) % 10;
}

function toInt(text) {
  const m = text.trim().match(/^([+-]?)(.+)$/u);
  let n = 0;
  for (const ch of m[2]) n = n * 10 + digitValue(ch);
  return m[1] === '-' ? -n : n;
}

function parseFormat(raw) {
  const parts = String(raw).split('.');
  if (!parts.every((p) => INT_RE.test(p))) return null;       // Python: ValueError -> (1, 0)
  return [toInt(parts[0]), parts.length > 1 ? toInt(parts[1]) : 0];
}

function compare(a, b) {
  return a[0] !== b[0] ? a[0] - b[0] : a[1] - b[1];
}

/** Returns [major, minor]; a missing or unreadable format_version means a 1.0-era project.
 *  Throws ProjectTooNewError when the format exceeds SUPPORTED_FORMAT. */
export function checkProjectFormat(project) {
  // Python: project_dict.get("format_version", "1.0") -- only an absent key defaults to "1.0";
  // an explicit null becomes "None", which is unparseable and so also (1, 0).
  const raw = Object.hasOwn(project, 'format_version') ? project.format_version : '1.0';
  const fmt = parseFormat(raw) ?? [1, 0];
  if (compare(fmt, SUPPORTED_FORMAT) > 0) throw new ProjectTooNewError(fmt);
  return fmt;
}
