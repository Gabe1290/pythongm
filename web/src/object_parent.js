/** An object's parent: the objects it may take as parent without making a loop (an object cannot be its own
 *  ancestor). `parentOf(name)` gives an object's parent, or '' when it has none. */
export function ancestorsOf(name, parentOf) {
  const seen = new Set();
  for (let p = parentOf(name); p && !seen.has(p); p = parentOf(p)) seen.add(p);
  return seen;
}

/** The names `name` may choose as parent: every other object whose own ancestors do not include `name`. */
export function parentChoices(name, names, parentOf) {
  return names.filter((other) => other !== name && !ancestorsOf(other, parentOf).has(name));
}
