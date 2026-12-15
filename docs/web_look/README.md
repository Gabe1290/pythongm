# Reference pictures for the desktop-like web layout

Unit U0 of `docs/WEB_DESKTOP_LOOK_PLAN.md`: the target (the desktop IDE) and the starting
point (the web editor as of 2026-12-15), both on Tutorial 2's finished project (*Catch the
Star*), at 1500 × 900. Later units are compared against these by eye. There is no pixel
test, because the two toolkits never draw the same pixels.

| Picture | What it shows |
|---|---|
| `desktop_<theme>_welcome.png` | Desktop at start, no project: toolbar, empty tree, Welcome tab |
| `desktop_<theme>_project.png` | Project open: asset tree, Welcome tab, properties pane |
| `desktop_<theme>_object.png` | `obj_player` open in a tab (event list, Sprite / Parent / Visible / Solid…) |
| `desktop_<theme>_room.png` | `room_game` open next to it (room toolbar, palette, Width / Height / Background in the properties pane) |
| `web_welcome.png`, `web_project.png`, `web_object.png`, `web_room.png` | The same four moments in today's web editor (one look only) |

`<theme>` is `default`, `light` or `dark`. All pictures use English (`?lang=en` on the web).
They are reduced to 256 colours to keep them small.

`colors.json` holds the colour tokens of each desktop theme:

- `light` and `dark` are copied from `utils/themes.json`;
- `default` sets no colours, so Qt Fusion's standard palette applies; it was read from the
  running application.

The web themes of U6 start from these tokens.

Not captured: the desktop object editor's Blockly tab, because QtWebEngine does not grab
reliably offscreen. The web shows the blocks directly.

Regenerate with `python3 tools/capture_web_look.py` (add `--desktop` or `--web` for one half).
For "after" pictures of a unit, use `--web --out <scratch folder>`; leave these references as
they are. The desktop half runs with a throwaway `HOME`, so it never touches your own
`~/.pygamemaker` configuration. The web half needs Playwright with Chromium.
