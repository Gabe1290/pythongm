// Toolbar icons, drawn as inline SVG in the shapes of the desktop's (docs/WEB_DESKTOP_LOOK_PLAN.md D5).
// The desktop uses Qt's standard icons plus a painted floppy disk and green play button, so there are no
// files to copy. Fixed strings only: never build these from project data.

const svg = (body) =>
  `<svg class="icon" viewBox="0 0 16 16" width="18" height="18" aria-hidden="true" focusable="false">${body}</svg>`;

export const ICONS = Object.freeze({
  // SP_FileIcon: a page with a folded corner
  newProject: svg('<path d="M3.5 1.5h6l3 3v10h-9z" fill="#fff" stroke="currentColor"/><path d="M9.5 1.5v3h3" fill="none" stroke="currentColor"/>'),
  // SP_DialogOpenButton: an open yellow folder
  open: svg('<path d="M1.5 3.5h4l1.5 1.5h6.5v2" fill="#f2c94c" stroke="#9a7514"/><path d="M1.5 3.5v10h11l2-6.5h-11l-2 6.5" fill="#f7dc83" stroke="#9a7514"/>'),
  // The desktop's painted floppy disk
  save: svg('<path d="M1.5 1.5h11l2 2v11h-13z" fill="#3d6ab3" stroke="#203a66"/><path d="M4 1.5h7v4.5h-7z" fill="#e8edf6"/><path d="M8.5 2.5h1.5v2.5h-1.5z" fill="#203a66"/><path d="M3.5 9h9v5.5h-9z" fill="#fff"/>'),
  // The desktop's green play button
  play: svg('<path d="M4 2.2v11.6l9.6-5.8z" fill="#2e9b47" stroke="#1d6b30" stroke-linejoin="round"/>'),
  stop: svg('<rect x="3" y="3" width="10" height="10" rx="1" fill="#c8363f" stroke="#8a1f26"/>'),
  // SP_DialogApplyButton: a green tick
  exportGame: svg('<path d="M2.5 8.5l3.5 3.5 7.5-8" fill="none" stroke="#2e9b47" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'),
  // Import: a picture and a note, the two kinds of file it takes
  import: svg('<rect x="1.5" y="3.5" width="9" height="8" fill="#e3f0fb" stroke="currentColor"/><path d="M2.5 10.5l2.5-3 2 2 1.5-1.5 1.5 2.5z" fill="#4a90d9"/><circle cx="4.5" cy="6" r="1" fill="#f2c94c"/><path d="M13.5 5v6.5" stroke="currentColor"/><circle cx="12.3" cy="11.8" r="1.3" fill="currentColor"/><path d="M13.5 5l1.5 1" stroke="currentColor"/>'),
  // Lessons (the desktop's Tutorials): an open book
  lessons: svg('<path d="M8 4c-1.5-1.2-4-1.5-6.5-1v10c2.5-.5 5-.2 6.5 1 1.5-1.2 4-1.5 6.5-1v-10c-2.5-.5-5-.2-6.5 1z" fill="#fff" stroke="currentColor" stroke-linejoin="round"/><path d="M8 4v10" stroke="currentColor"/>'),
  // Small screens only (D7): the asset tree drawer -- a folder tree
  treeToggle: svg('<path d="M3 2.5v9.5h3M3 7h3" fill="none" stroke="currentColor"/><rect x="1.5" y="1" width="4" height="3" fill="#f2c94c" stroke="#9a7514"/><rect x="6.5" y="5.5" width="7.5" height="3" fill="#f7dc83" stroke="#9a7514"/><rect x="6.5" y="10.5" width="7.5" height="3" fill="#f7dc83" stroke="#9a7514"/>'),
  // Small screens only (D7): the properties drawer -- a form with fields
  propertiesToggle: svg('<rect x="1.5" y="1.5" width="13" height="13" rx="1" fill="none" stroke="currentColor"/><path d="M4 5h3M4 8h3M4 11h3" stroke="currentColor"/><rect x="8.5" y="4" width="4" height="2" fill="#4a90d9"/><rect x="8.5" y="7" width="4" height="2" fill="#4a90d9"/><rect x="8.5" y="10" width="4" height="2" fill="#4a90d9"/>'),
  menuButton: svg('<path d="M2 4h12M2 8h12M2 12h12" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>'),
});

// The drawing editors (paint_panel.js): the desktop's tools (SpriteEditor._make_tool_icon) and commands.
const line = (d, extra = '') => `<path d="${d}" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"${extra}/>`;
export const PAINT_ICONS = Object.freeze({
  pencil: svg('<path d="M3 13l.8-3.2 7.4-7.4 2.4 2.4-7.4 7.4z" fill="#f2c94c" stroke="currentColor" stroke-linejoin="round"/><path d="M3 13l.8-3.2 2.4 2.4z" fill="currentColor"/>'),
  eraser: svg('<path d="M2.5 10l6-6.5 5 4.5-5 5.5h-3z" fill="#f29cab" stroke="currentColor" stroke-linejoin="round"/>' + line('M5.5 6.8l5 4.5')),
  color_picker: svg('<path d="M9 4.5l2.5 2.5-6 6-3 .5.5-3z" fill="#e3f0fb" stroke="currentColor" stroke-linejoin="round"/><path d="M8.5 3l4.5 4.5M10.5 5.5l2-2" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/>'),
  fill: svg('<path d="M3 8.5l5-5 5 5-5 5z" fill="#4a90d9" stroke="currentColor" stroke-linejoin="round"/>' + line('M8 3.5l-2-2') + '<path d="M14 10.5c1 1.6 1.2 2.8 0 3-1.2-.2-1-1.4 0-3z" fill="#4a90d9" stroke="currentColor" stroke-width=".6"/>'),
  line: svg(line('M3 13l10-10')),
  rectangle: svg('<rect x="2.5" y="4" width="11" height="8" fill="none" stroke="currentColor" stroke-width="1.4"/>'),
  ellipse: svg('<ellipse cx="8" cy="8" rx="5.8" ry="4.3" fill="none" stroke="currentColor" stroke-width="1.4"/>'),
  select: svg('<rect x="2.5" y="3.5" width="11" height="9" fill="none" stroke="currentColor" stroke-width="1.4" stroke-dasharray="2 1.6"/>'),
  undo: svg(line('M6 3l-3 3 3 3M3 6h6.5a3.5 3.5 0 0 1 0 7h-3')),
  redo: svg(line('M10 3l3 3-3 3M13 6h-6.5a3.5 3.5 0 0 0 0 7h3')),
  copy: svg('<rect x="2.5" y="2.5" width="8" height="8" fill="none" stroke="currentColor"/><rect x="5.5" y="5.5" width="8" height="8" fill="#e3f0fb" stroke="currentColor"/>'),
  cut: svg(line('M5 10.5l6-8M11 10.5l-6-8') + '<circle cx="4" cy="12" r="1.8" fill="none" stroke="currentColor"/><circle cx="12" cy="12" r="1.8" fill="none" stroke="currentColor"/>'),
  paste: svg('<rect x="3" y="3" width="10" height="11" rx="1" fill="#f7dc83" stroke="currentColor"/><rect x="5.5" y="1.5" width="5" height="3" fill="#fff" stroke="currentColor"/>' + line('M5.5 8h5M5.5 11h5')),
  remove: svg(line('M3 4.5h10M6.5 4.5v-2h3v2M4.5 4.5l.7 9h5.6l.7-9')),
  selectAll: svg('<rect x="2" y="2" width="12" height="12" fill="none" stroke="currentColor" stroke-dasharray="2 1.6"/><rect x="5" y="5" width="6" height="6" fill="#4a90d9"/>'),
  mirrorH: svg('<path d="M6.5 4v8h-5z" fill="#4a90d9" stroke="currentColor" stroke-linejoin="round"/><path d="M9.5 4v8h5z" fill="none" stroke="currentColor" stroke-linejoin="round"/>' + line('M8 2v12')),
  mirrorV: svg('<path d="M4 6.5h8v-5z" fill="#4a90d9" stroke="currentColor" stroke-linejoin="round"/><path d="M4 9.5h8v5z" fill="none" stroke="currentColor" stroke-linejoin="round"/>' + line('M2 8h12')),
  grid: svg('<path d="M2.5 2.5h11v11h-11zM2.5 6.2h11M2.5 9.8h11M6.2 2.5v11M9.8 2.5v11" fill="none" stroke="currentColor"/>'),
  resize: svg('<rect x="2" y="7" width="7" height="7" fill="#4a90d9" stroke="currentColor"/>' + line('M2 4V2h12v12h-2M8 8l5-5M9.5 3H13v3.5')),
  frameAdd: svg('<rect x="2" y="2" width="12" height="12" fill="none" stroke="currentColor"/>' + line('M8 5v6M5 8h6')),
  frameLeft: svg(line('M13 8H3M7 4L3 8l4 4')),
  frameRight: svg(line('M3 8h10M9 4l4 4-4 4')),
  framePlay: svg('<path d="M4 2.5l9 5.5-9 5.5z" fill="#3fa34d" stroke="currentColor" stroke-width=".6" stroke-linejoin="round"/>'),
  frameStop: svg('<rect x="3.5" y="3.5" width="9" height="9" fill="#d9534f" stroke="currentColor" stroke-width=".6"/>'),
  framePrevious: svg('<rect x="2" y="2" width="8" height="8" fill="#4a90d9" fill-opacity=".3" stroke="currentColor" stroke-dasharray="1.5 1.5"/><rect x="6" y="6" width="8" height="8" fill="#4a90d9" stroke="currentColor"/>'),
  zoomOut: svg('<circle cx="7" cy="7" r="4.5" fill="none" stroke="currentColor" stroke-width="1.4"/>' + line('M10.5 10.5l3.5 3.5M5 7h4')),
  zoomIn: svg('<circle cx="7" cy="7" r="4.5" fill="none" stroke="currentColor" stroke-width="1.4"/>' + line('M10.5 10.5l3.5 3.5M5 7h4M7 5v4')),
});
