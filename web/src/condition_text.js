// The List tab's read-only line for an If Condition (it is changed in Blocks): the condition as a
// person reads it -- "score >= 10", "number of obj_coin == 0" -- not the stored "key = JSON".
// The settings per condition type are those the runtime reads (runtime/action_executor.py
// _evaluate_if_condition) and the Blockly block loads.
import { t } from './i18n.js';

const text = (v, fallback = '') => (v === undefined || v === null || v === '' ? String(fallback) : String(v));
const SKIP = new Set(['condition_type', 'then_actions', 'else_actions', 'target', 'target_object']);

/** "target_object" -> "Target object" (a setting no condition type declares). */
function words(key) {
  const s = String(key).replace(/_/g, ' ').trim();
  return s.charAt(0).toUpperCase() + s.slice(1);
}

export function conditionText(params) {
  const p = params && typeof params === 'object' ? params : {};
  const op = text(p.operator, '==');
  switch (p.condition_type || 'instance_count') {
    case 'expression': return text(p.expression);
    case 'variable_compare': return `${text(p.variable)} ${op} ${text(p.value, 0)}`;
    case 'position_check': return `${text(p.check_type, 'x position')} ${op} ${text(p.value, 0)}`;
    case 'instance_count': return t('condCount', { object: text(p.object_name), operator: op, value: text(p.value, 0) });
    case 'collision_check': return t('condCollision', { object: text(p.object), x: text(p.offset_x, 0), y: text(p.offset_y, 0) });
    case 'key_pressed': return t('condKey', { key: text(p.key) });
    case 'mouse_check': return t('condMouse', { check: text(p.check) });
    case 'random_chance': return t('condChance', { chance: text(p.chance, 50) });
    default:   // a type this editor does not know: its settings, readably
      return Object.entries(p).filter(([k, v]) => !SKIP.has(k) && v !== '' && v !== null && v !== undefined)
        .map(([k, v]) => `${words(k)}: ${typeof v === 'boolean' ? (v ? '✓' : '✗') : Array.isArray(v) ? v.join(', ') : String(v)}`)
        .join(', ');
  }
}
