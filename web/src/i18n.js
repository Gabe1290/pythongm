// All text shown to the user goes through t(). One catalogue per language in i18n/<lang>.js, each with
// exactly the keys of English (tests/test_web_i18n.py); a missing key falls back to English.
// Action, event and category names are not here: they come from the desktop's own tables via
// data/i18n/<lang>.json (tools/gen_web_data.py, localize.js).

import en from './i18n/en.js';
import fr from './i18n/fr.js';
import de from './i18n/de.js';
import es from './i18n/es.js';
import it from './i18n/it.js';
import pt from './i18n/pt.js';
import pl from './i18n/pl.js';
import ru from './i18n/ru.js';
import sl from './i18n/sl.js';
import uk from './i18n/uk.js';

export const CATALOGS = { en, fr, de, es, it, pl, pt, ru, sl, uk };
/** Each language in its own name, for the language menu. */
export const LANGUAGE_NAMES = { en: 'English', fr: 'Français', de: 'Deutsch', es: 'Español', it: 'Italiano', pl: 'Polski', pt: 'Português',
  ru: 'Русский', sl: 'Slovenščina', uk: 'Українська' };
export const LANGUAGES = Object.keys(CATALOGS);

let current = 'en';

/** The catalogue language for a wanted code ("fr-CH" -> "fr"); English when there is none. */
export function pickLanguage(wanted) {
  const code = String(wanted || '').trim().toLowerCase().replace('_', '-');
  if (CATALOGS[code]) return code;
  const base = code.split('-')[0];
  return CATALOGS[base] ? base : 'en';
}

export function setLanguage(code) {
  current = pickLanguage(code);
  return current;
}

export function getLanguage() { return current; }

// A count: `${key}_one` where the language's plural rules call this number "one" (1 in English; 0 and 1 in
// French), `key` for every other number. Languages whose catalogue writes counts as "label: n" give both keys
// the same text, so their few/many forms need no keys of their own.
export function tn(key, n, vars = {}) {
  const one = new Intl.PluralRules(current).select(n) === 'one' && `${key}_one` in CATALOGS[current];
  return t(one ? `${key}_one` : key, { ...vars, n });
}

export function t(key, vars = {}) {
  const text = CATALOGS[current][key] ?? en[key] ?? key;
  return text.replace(/\{(\w+)\}/g, (m, k) => (k in vars ? String(vars[k]) : m));
}
