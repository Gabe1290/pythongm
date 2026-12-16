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
