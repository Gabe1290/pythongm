// A new, empty project: the desktop's own blank project (data/blank_project.json, generated from
// ProjectManager._create_default_project_data) with a name and today's date.

import { Project } from './project.js';

const te = new TextEncoder();

export function newProject(blank, name, { preset, now = new Date().toISOString() } = {}) {
  const data = structuredClone(blank);
  data.name = name;
  data.created = data.modified = now;
  data.settings.window_title = name;
  if (preset) data.settings.blockly_preset = preset;
  for (const table of Object.values(data.assets)) {
    for (const entry of Object.values(table)) entry.created = entry.modified = now;
  }
  const project = Project.fromFiles(new Map([['project.json', te.encode(JSON.stringify(data, null, 2))]]));
  project.dirty = true;                        // it exists nowhere but here until it is saved
  return project;
}
