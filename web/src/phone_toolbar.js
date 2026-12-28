// A one-row toolbar on a phone (docs/WEB_MOBILE_LAYOUT_PLAN.md D3, U2). On a phone-sized screen the
// buttons people need while building stay on the toolbar (asset tree, Save Project, Test Game / Stop,
// properties, ☰); the others move into the ☰ menu, where they show their names beside their icons.
// They are MOVED, not copied, so their ids, handlers, names and the lessons' words stay the same, and
// they go back to their own places when the screen grows (a phone turned sideways, a resized window).

/** Phone-sized: narrow, or short on a touch screen (a phone held sideways). A short window on a computer
 *  keeps the computer's toolbar. */
export const PHONE_QUERY = '(max-width: 640px), (max-height: 500px) and (pointer: coarse)';

/** The toolbar buttons that go into the ☰ menu on a phone, in the menu's order. */
export const MENU_TOOLS = Object.freeze(['newProject', 'open', 'exportGame', 'import', 'lessons']);

export function setupPhoneToolbar({ root = document.body, doc = document, holder, ids = MENU_TOOLS,
  media = globalThis.matchMedia?.(PHONE_QUERY) }) {
  const slots = new Map();
  for (const id of ids) {
    const button = doc.getElementById(id);
    if (!button) continue;
    const slot = doc.createElement('span');
    slot.hidden = true; slot.dataset.slot = id;          // marks the button's own place on the toolbar
    button.before(slot);
    slots.set(id, { button, slot });
  }

  function apply() {
    const phone = Boolean(media?.matches);
    root.classList.toggle('phone', phone);
    for (const id of ids) {
      const s = slots.get(id);
      if (!s) continue;
      if (phone) holder.append(s.button);
      else s.slot.after(s.button);
    }
    holder.hidden = !phone;
    return phone;
  }

  media?.addEventListener?.('change', apply);
  apply();
  return { apply, phone: () => Boolean(media?.matches) };
}
