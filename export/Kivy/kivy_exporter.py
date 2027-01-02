#!/usr/bin/env python3
"""
Kivy Exporter for PyGameMaker IDE
Exports projects to Kivy format for mobile deployment
"""

import shutil
from pathlib import Path
from typing import Dict, List, Any

from core.logger import get_logger
from runtime.room_notice import NOTICE_SECONDS, room_end_notices_for_export
from runtime.input_handler import (
    DOUBLE_CLICK_PIXELS, DOUBLE_CLICK_SECONDS, MOUSE_EVENT_KEYS, _NESTED_MOUSE_NAMES)

# The old nested events['mouse'][name] form -> the flat key with the same
# meaning (the first key of MOUSE_EVENT_KEYS for that (kind, button, scope)).
NESTED_MOUSE_TO_FLAT = {
    name: next(k for k, v in MOUSE_EVENT_KEYS.items() if v == spec)
    for name, spec in _NESTED_MOUSE_NAMES.items()}

logger = get_logger(__name__)

from export.Kivy.code_generator import (
    ActionCodeGenerator, _KIVY_KEY_NAME_TO_CODE, extension_instance_attrs,
    extension_object_attrs)


def _bg_color_to_rgb(value) -> tuple:
    """Normalize a room background color to (r, g, b) floats in 0-1.

    Rooms saved by the IDE store hex strings ("#c0c0c0"), but the
    Mobile-(Kivy) dialog path goes through project_adapter, which
    historically rewrote the value to a [r, g, b, a] float list — so both
    forms must be accepted (audit H9). Falls back to gray on anything else.
    """
    if isinstance(value, str):
        hex_str = value[1:] if value.startswith('#') else value
        try:
            return (int(hex_str[0:2], 16) / 255.0,
                    int(hex_str[2:4], 16) / 255.0,
                    int(hex_str[4:6], 16) / 255.0)
        except (ValueError, IndexError):
            return (0.5, 0.5, 0.5)
    if isinstance(value, (list, tuple)) and len(value) >= 3:
        try:
            return (float(value[0]), float(value[1]), float(value[2]))
        except (TypeError, ValueError):
            return (0.5, 0.5, 0.5)
    return (0.5, 0.5, 0.5)


def _object_ancestry(name, objects):
    """(name, parent, grandparent, ...) lower-cased, as collision handlers are
    named (`on_collision_<target.lower()>`); at most 10 levels, no loops."""
    chain = []
    current = name
    for _ in range(11):
        if not current or current.lower() in chain:
            break
        chain.append(current.lower())
        data = objects.get(current)
        current = data.get('parent', '') if isinstance(data, dict) else ''
    return tuple(chain)


def _exported_asset_filename(asset_name: str, file_path) -> str:
    """The filename an asset is copied to under the flat export dir.

    Keyed on the (project-unique) ASSET NAME plus the source file's extension,
    NOT the source basename — otherwise two assets whose source files merely
    share a basename (e.g. `player/idle.png` and `enemy/idle.png`, or a sprite
    and a background both named `tile.png` imported from different folders)
    overwrite each other on disk and clobber each other's path/frame-metadata
    map entries (EIO-11). Asset names are unique within their type, so this is
    collision-free per type; sprites and backgrounds share `assets/images/`, so
    a sprite and a background with the *same asset name* would still collide —
    that's a far rarer, pre-existing edge left as-is.
    """
    return f"{asset_name}{Path(str(file_path)).suffix}"


def _sprite_collision_box(image_path, data, frame_w, frame_h):
    """(left, top, right, bottom) in frame pixels, y down: the box the desktop clicks and
    collides with (runtime/sprite.py _compute_collision_bbox). The sprite's own bbox_* if all
    four are set, else the opaque pixels (alpha > 127, pygame's mask threshold) of the first
    frame, else None (the whole frame). Also None when the box IS the whole frame, so an
    export whose sprites have no transparent margin is unchanged."""
    keys = ('bbox_left', 'bbox_top', 'bbox_right', 'bbox_bottom')
    box = None
    if all(k in data for k in keys):
        try:
            box = tuple(int(data[k]) for k in keys)
        except (TypeError, ValueError):
            box = None
    elif frame_w > 0 and frame_h > 0:
        try:
            from PIL import Image
            with Image.open(image_path) as im:
                alpha = im.convert('RGBA').crop((0, 0, frame_w, frame_h)).getchannel('A')
                box = alpha.point(lambda a: 255 if a > 127 else 0).getbbox()
        except Exception:
            box = None
    if not box or box == (0, 0, frame_w, frame_h):
        return None
    return [int(v) for v in box]


def _sprite_precise_masks(image_path, frames, frame_w, frame_h):
    """Per-frame pixel masks for a sprite set to Precise collision: for each frame of the horizontal
    strip, one int per pixel row (top row first) whose bit x is set where pixel x is opaque (alpha
    > 127, pygame's mask threshold, as runtime/sprite.py builds them). None if it can't be read."""
    if frames < 1 or frame_w <= 0 or frame_h <= 0:
        return None
    try:
        from PIL import Image
        with Image.open(image_path) as im:
            alpha = im.convert('RGBA').getchannel('A')
            masks = []
            for f in range(frames):
                frame = alpha.crop((f * frame_w, 0, (f + 1) * frame_w, frame_h))
                px = frame.load()
                rows = []
                for y in range(frame_h):
                    bits = 0
                    for x in range(frame_w):
                        if px[x, y] > 127:
                            bits |= 1 << x
                    rows.append(bits)
                masks.append(rows)
            return masks
    except Exception:
        return None


# Kivy/SDL key codes, keyed by the event sub-key names the IDE writes.
#
# Until 2026-07-20 this lived as THREE copies inside the code generator and
# held ONLY the four arrows, so a keyboard event on any other key generated
# `if key == 0:` and silently never fired on Android. Letter keys are common
# in the samples (maze_3's R/N/P debug keys, raycast_3's map toggle), and the
# desktop runtime and engine.js both support them, so this was a real
# three-target divergence rather than a missing feature.
_KIVY_KEY_MAP = {
    'right': '275',
    'left': '276',
    'up': '273',
    'down': '274',
    'space': '32',
    'enter': '13',
    'escape': '27',
}
for _c in "abcdefghijklmnopqrstuvwxyz":
    _KIVY_KEY_MAP[_c] = str(ord(_c))        # 'a' -> 97 ... 'z' -> 122
for _d in "0123456789":
    _KIVY_KEY_MAP[_d] = str(ord(_d))        # '0' -> 48 ... '9' -> 57
    # The number pad (the desktop's numpad_0 .. numpad_9): Kivy's own codes,
    # Keyboard.keycodes['numpad0'] = 256 ... 'numpad9' = 265. Unmapped, a
    # numpad key event compiled to `if key == 0:` and never fired.
    _KIVY_KEY_MAP[f"numpad_{_d}"] = str(256 + int(_d))


class KivyExporter:
    """Export PyGameMaker projects to Kivy format"""

    def __init__(self, project_data: Dict[str, Any], project_path: Path, output_path: Path,
                 language: str = 'en'):
        self.project_data = project_data
        # Switched-off extensions the project uses (their codegen is left out, so their actions
        # are skipped); filled by export(), shown by the IDE afterwards.
        self.disabled_extensions_used = []
        # The export language. The callers already bake authored translations
        # into project_data; this is for text the engine itself shows (the
        # Next/Previous Room notice).
        self.language = language or 'en'
        self.project_path = Path(project_path)
        self.output_path = Path(output_path)
        self.grid_size = 32  # Default grid size for snapping
        # Font assets -> (size, bold, italic) for set_draw_font (Kivy cannot load an installed family by name).
        ActionCodeGenerator.font_styles = {
            name: (int(data.get('size') or 12), bool(data.get('bold')), bool(data.get('italic')))
            for name, data in project_data.get('assets', {}).get('fonts', {}).items() if isinstance(data, dict)
        }
        # sprite_name -> exported asset path, so the set_sprite action can
        # resolve a sprite by name. Sprites are copied to
        # assets/images/<asset_name><ext> by _export_sprite (name-keyed, not
        # source-basename-keyed — see _exported_asset_filename), matching
        # _generate_object's initial-sprite path.
        self.sprite_path_map = {
            name: f"assets/images/{_exported_asset_filename(name, data.get('file_path', ''))}"
            for name, data in project_data.get('assets', {}).get('sprites', {}).items()
            if data.get('file_path')
        }
        # sound_name -> exported asset path, for the play_sound action.
        # Sounds are copied to assets/sounds/<asset_name><ext> by _export_sound.
        self.sound_path_map = {
            name: f"assets/sounds/{_exported_asset_filename(name, data.get('file_path', ''))}"
            for name, data in project_data.get('assets', {}).get('sounds', {}).items()
            if data.get('file_path')
        }
        # background_name -> exported asset path, for the draw_background
        # draw-queue command. Backgrounds are copied to
        # assets/images/<asset_name><ext> by _export_background (same directory
        # as sprites, but kept in its own map — not merged into sprite_path_map).
        self.background_path_map = {
            name: f"assets/images/{_exported_asset_filename(name, data.get('file_path', ''))}"
            for name, data in project_data.get('assets', {}).get('backgrounds', {}).items()
            if data.get('file_path')
        }
        # script_name -> {code}, so the execute_script action can inline a
        # project script's body (mirrors the runtime resolving assets.scripts).
        self.scripts_map = {
            name: data
            for name, data in project_data.get('assets', {}).get('scripts', {}).items()
        }
        # exported sprite path -> frame metadata, so the runtime draws a single
        # frame of a multi-frame strip (and animates it) instead of blitting the
        # whole sheet. frame_width/height are per-frame; 'width' is the full
        # strip width, so it is NOT a frame-width fallback for multi-frame art.
        self.sprite_meta_map = {}
        for _name, _data in project_data.get('assets', {}).get('sprites', {}).items():
            _fp = _data.get('file_path')
            if not _fp:
                continue
            _frames = max(1, int(_data.get('frames', 1) or 1))
            _fw = int(_data.get('frame_width') or (_data.get('width') if _frames == 1 else 0) or 0)
            _fh = int(_data.get('frame_height') or _data.get('height') or 0)
            _meta = {
                'frames': _frames,
                'frame_width': _fw,
                'frame_height': _fh,
                'speed': float(_data.get('speed', 1.0) or 1.0),
            }
            # The origin: the point x/y stand for (runtime/sprite.py origin_x/origin_y). Only when
            # non-zero, so a top-left sprite's meta is unchanged.
            try:
                _origin = [float(_data.get('origin_x', 0) or 0), float(_data.get('origin_y', 0) or 0)]
            except (TypeError, ValueError):
                _origin = [0.0, 0.0]
            if _origin != [0.0, 0.0]:
                _meta['origin'] = _origin
            # The click box: the desktop clicks the collision box, not the whole picture.
            _box = _sprite_collision_box(self.project_path / _fp, _data, _fw, _fh)
            if _box is not None:
                _meta['bbox'] = _box
            # Precise collision: the desktop refines a box hit with pixel masks (runtime/collision.py
            # _precise_refine) when BOTH sprites are precise; ship the masks so Kivy can too.
            if _data.get('precise'):
                _masks = _sprite_precise_masks(self.project_path / _fp, _frames, _fw, _fh)
                if _masks is not None:
                    _meta['masks'] = _masks
            self.sprite_meta_map[f"assets/images/{_exported_asset_filename(_name, _fp)}"] = _meta

    def export(self) -> bool:
        """Export project to Kivy format"""
        try:
            # Start each export with a clean unsupported-action tally so the
            # caller can surface anything the codegen had to drop (Stage F1a).
            from export.Kivy.code_generator import reset_unsupported_actions
            reset_unsupported_actions()

            try:
                from events.plugin_loader import disabled_extensions_used_by
                self.disabled_extensions_used = disabled_extensions_used_by(self.project_data, "Kivy")
            except Exception as exc:  # advisory only: never break an export
                logger.warning(f"Could not check the project's extensions: {exc}")
                self.disabled_extensions_used = []

            # Stage-C-style generic data hook (mirrors the JS/Kivy code-
            # injection hooks): an extension needing project-relative files
            # at runtime (Block World's load_block_world) has no filesystem
            # to read from once exported, so this reads them now and stashes
            # them where ACTION_CODEGEN can bake them in as literals.
            self._collect_extension_data()

            logger.info("=" * 60)
            logger.info("Starting Kivy Export")
            logger.info("=" * 60)

            # Diagnostic output
            logger.debug("Project Data Diagnostic:")
            logger.debug(f"  Project name: {self.project_data.get('name', 'Unknown')}")
            logger.debug(f"  Output path: {self.output_path}")
            logger.debug(f"  Project path: {self.project_path}")

            assets = self.project_data.get('assets', {})
            logger.debug("Assets found:")
            for asset_type, asset_dict in assets.items():
                logger.debug(f"  - {asset_type}: {len(asset_dict)} items")
                if asset_type in ['rooms', 'objects']:
                    for name in asset_dict.keys():
                        logger.debug(f"    - {name}")
                        # Show event info for objects
                        if asset_type == 'objects':
                            obj_data = asset_dict[name]
                            if isinstance(obj_data, dict):
                                events = obj_data.get('events', [])
                                if events:
                                    if isinstance(events, list):
                                        logger.debug(f"      - {len(events)} event(s)")
                                    elif isinstance(events, dict):
                                        logger.debug(f"      - {len(events)} event(s) in dict (keys: {list(events.keys())[:3]}...)")
                                    else:
                                        logger.debug(f"      - events is {type(events).__name__} (expected list or dict)")

            logger.debug("")

            # Create directory structure
            self._create_directory_structure()
            logger.info("Directory structure created")

            # Materialize any binary files an extension's export_data.py
            # contributed (Block World's texture PNGs -- see
            # _materialize_extension_textures's own docstring) now that
            # assets/images/ exists.
            self._materialize_extension_textures()

            # Export assets
            self._export_assets()
            logger.info(f"Exported {self._count_assets()} asset(s)")

            # Generate main application
            self._generate_main_app()
            logger.info("Main application generated")

            # Files an extension ships into the game (e.g. a simulator package)
            self._write_extension_support_files()

            # Generate game scenes/rooms
            self._generate_scenes()
            logger.info(f"Generated {len(self.project_data.get('assets', {}).get('rooms', {}))} room(s)")

            # Generate object classes
            self._generate_objects()
            logger.info(f"Generated {len(self.project_data.get('assets', {}).get('objects', {}))} object type(s)")

            # Generate utility files
            self._generate_utils()
            logger.info("Game logic utilities generated")

            # Generate the high-score table module
            self._generate_highscore_module()
            logger.info("High-score module generated")

            # Generate the save/load-game module (Tier 3)
            self._generate_savegame_module()
            logger.info("Save-game module generated")

            # Generate the sprite frame-metadata module
            self._generate_sprite_meta_module()
            logger.info("Sprite metadata module generated")

            # Generate the asset name -> exported path lookup module
            self._generate_asset_paths_module()
            logger.info("Asset paths module generated")

            # Generate build configuration
            self._generate_buildozer_spec()
            logger.info("Buildozer spec generated")

            # Generate requirements file
            self._generate_requirements()
            logger.info("Requirements file generated")

            # Generate README
            self._generate_readme()
            logger.info("README created")

            from export.Kivy.code_generator import get_unsupported_actions
            _unsupported = get_unsupported_actions()
            if _unsupported:
                logger.warning(
                    "Kivy export: %d action(s) are not supported and were "
                    "skipped (the exported game will not perform them): %s",
                    len(_unsupported), ", ".join(_unsupported))

            from export.Kivy.code_generator import get_unsupported_events
            _unsupported_events = get_unsupported_events()
            if _unsupported_events:
                logger.warning(
                    "Kivy export: %d event(s) are not supported and their "
                    "actions were skipped (the exported game will never run "
                    "them): %s",
                    len(_unsupported_events), ", ".join(_unsupported_events))

            logger.info("=" * 60)
            logger.info("Export completed successfully!")
            logger.info("=" * 60)

            return True

        except Exception as e:
            logger.error(f"Export failed: {e}")
            import traceback
            traceback.print_exc()
            return False

    def _create_directory_structure(self):
        """Create the output directory structure"""
        dirs = [
            self.output_path / "game",
            self.output_path / "game" / "assets",
            self.output_path / "game" / "assets" / "images",
            self.output_path / "game" / "assets" / "sounds",
            self.output_path / "game" / "objects",
            self.output_path / "game" / "scenes",
        ]

        for dir_path in dirs:
            dir_path.mkdir(parents=True, exist_ok=True)
            logger.debug(f"  Created: {dir_path}")

        # Create __init__.py files to make directories Python packages
        package_dirs = [
            self.output_path / "game" / "objects",
            self.output_path / "game" / "scenes",
        ]

        for pkg_dir in package_dirs:
            init_file = pkg_dir / "__init__.py"
            init_file.write_text("# Auto-generated package file\n", encoding="utf-8")
            logger.debug(f"  Created: {init_file}")

    def _count_assets(self) -> int:
        """Count total number of assets"""
        count = 0
        assets = self.project_data.get('assets', {})
        for asset_type in ['sprites', 'sounds', 'backgrounds']:
            count += len(assets.get(asset_type, {}))
        return count

    def _export_assets(self):
        """Export all game assets"""
        assets = self.project_data.get('assets', {})

        # Export sprites
        for sprite_name, sprite_data in assets.get('sprites', {}).items():
            self._export_sprite(sprite_name, sprite_data)

        # Export sounds
        for sound_name, sound_data in assets.get('sounds', {}).items():
            self._export_sound(sound_name, sound_data)

        # Export backgrounds
        for bg_name, bg_data in assets.get('backgrounds', {}).items():
            self._export_background(bg_name, bg_data)

    def _export_sprite(self, name: str, data: Dict):
        """Export a sprite asset"""
        file_path = data.get('file_path', '')
        if file_path:
            src = self.project_path / file_path
            if src.exists():
                dst = (self.output_path / "game" / "assets" / "images"
                       / _exported_asset_filename(name, file_path))
                shutil.copy2(src, dst)

    def _export_sound(self, name: str, data: Dict):
        """Export a sound asset"""
        file_path = data.get('file_path', '')
        if file_path:
            src = self.project_path / file_path
            if src.exists():
                dst = (self.output_path / "game" / "assets" / "sounds"
                       / _exported_asset_filename(name, file_path))
                shutil.copy2(src, dst)

    def _export_background(self, name: str, data: Dict):
        """Export a background asset"""
        file_path = data.get('file_path', '')
        if file_path:
            src = self.project_path / file_path
            if src.exists():
                dst = (self.output_path / "game" / "assets" / "images"
                       / _exported_asset_filename(name, file_path))
                shutil.copy2(src, dst)

    def _generate_main_app(self):
        """Generate the main Kivy application file"""
        rooms = self.project_data.get('assets', {}).get('rooms', {})
        project_name = self.project_data.get('name', 'Game')

        # Get first room as starting room
        room_names = list(rooms.keys())
        first_room = room_names[0] if room_names else "room0"

        # Get room dimensions
        room_data = rooms.get(first_room, {})
        room_width = self._safe_room_dim(room_data.get('width'), 640)
        room_height = self._safe_room_dim(room_data.get('height'), 480)

        # A views room displays the game WINDOW (a slice of the larger room),
        # not the room, so the OS window / Android fit-scale must use the window
        # size. Non-views rooms are unchanged (window == room). Prefer project
        # window settings, then view 0's port, then the room.
        first_views = bool(room_data.get('views_enabled',
                                         room_data.get('enable_views', False)))
        if first_views:
            settings = self.project_data.get('settings', {})
            v0 = {}
            vraw = room_data.get('views', {})
            if isinstance(vraw, dict):
                v0 = vraw.get('view_0', {}) or {}
            # Clamped only downwards, like the desktop runtime
            # (runtime/window_size.py): a views room smaller than the
            # declared window keeps its own size.
            room_width = min(room_width, int(settings.get('window_width')
                             or v0.get('port_w') or room_width))
            room_height = min(room_height, int(settings.get('window_height')
                              or v0.get('port_h') or room_height))

        # Generate imports for all rooms
        room_imports = []
        room_class_map = {}
        for room_name in room_names:
            class_name = self._get_room_class_name(room_name)
            module_name = self._get_room_module_name(room_name)
            room_imports.append(f"from scenes.{module_name} import {class_name}")
            room_class_map[room_name] = class_name

        room_imports_str = '\n'.join(room_imports)

        # Generate room list for navigation
        room_list_str = ', '.join([f'"{name}"' for name in room_names])

        # Static project metadata for show_info (docs/DEFERRED_GAPS_2026_PLAN.md (deleted)
        # Tier 3) -- baked as a literal at export time since it never changes
        # during play, mirroring how ROOM_ORDER itself is baked.
        project_meta_repr = repr({
            'name': self.project_data.get('name', 'Unknown Game'),
            'version': self.project_data.get('version', '1.0.0'),
            'author': self.project_data.get('author', 'Unknown'),
            'description': self.project_data.get('description', ''),
        })

        # Generate room class mapping
        room_mapping_str = ', '.join([f'"{name}": {cls}' for name, cls in room_class_map.items()])

        # Generate room metadata (dimensions + bg color per room)
        room_meta_entries = []
        for rname in room_names:
            rd = rooms.get(rname, {})
            rw = self._safe_room_dim(rd.get('width'), 640)
            rh = self._safe_room_dim(rd.get('height'), 480)
            br, bg_, bb = _bg_color_to_rgb(rd.get('background_color', '#808080'))
            room_meta_entries.append(
                f'"{rname}": ({rw}, {rh}, {br:.3f}, {bg_:.3f}, {bb:.3f})')
        room_meta_str = ', '.join(room_meta_entries)

        code = '''#!/usr/bin/env python3
"""
Generated Kivy Game Application
Exported from PyGameMaker IDE
"""

# Register this module as 'main' in sys.modules so that
# "from main import ..." in game objects resolves to THIS module
# instead of re-importing main.py (which would re-execute Kivy
# config and crash the GL context on Android).
import sys as _sys
_sys.modules.setdefault('main', _sys.modules[__name__])

# Room dimensions - used for window sizing
GAME_WIDTH = {room_width}
GAME_HEIGHT = {room_height}

import os
os.environ['KIVY_WINDOW'] = 'sdl2'

# --- Native crash handler (catches SIGSEGV / SIGABRT) ---
import faulthandler as _fh
try:
    _fh_file = open(os.path.join(
        os.environ.get('ANDROID_APP_PATH', '.'), 'native_crash.log'), 'w')
    _fh.enable(file=_fh_file, all_threads=True)
except Exception:
    _fh.enable()  # Fallback: write to stderr (goes to logcat on Android)

# --- Platform detection ---
IS_ANDROID = False
try:
    import android  # noqa: F401 - available on python-for-android
    IS_ANDROID = True
except ImportError:
    pass

if not IS_ANDROID:
    # Desktop: Get Windows DPI scale and adjust window size to compensate
    def get_dpi_scale():
        try:
            import ctypes
            try:
                ctypes.windll.shcore.SetProcessDpiAwareness(2)
            except (OSError, AttributeError):
                # OSError: shcore missing (pre-Win 8.1); AttributeError: no SetProcessDpiAwareness
                pass
            hdc = ctypes.windll.user32.GetDC(0)
            dpi = ctypes.windll.gdi32.GetDeviceCaps(hdc, 88)
            ctypes.windll.user32.ReleaseDC(0, hdc)
            return dpi / 96.0
        except Exception:
            return 1.0

    DPI_SCALE = get_dpi_scale()
    ADJUSTED_WIDTH = int(GAME_WIDTH / DPI_SCALE)
    ADJUSTED_HEIGHT = int(GAME_HEIGHT / DPI_SCALE)

    from kivy.config import Config
    Config.set('graphics', 'width', str(ADJUSTED_WIDTH))
    Config.set('graphics', 'height', str(ADJUSTED_HEIGHT))
    Config.set('graphics', 'resizable', '0')
    Config.set('graphics', 'fullscreen', '0')
else:
    # Android: fullscreen, no fixed window size
    DPI_SCALE = 1.0
    ADJUSTED_WIDTH = GAME_WIDTH
    ADJUSTED_HEIGHT = GAME_HEIGHT
    from kivy.config import Config
    Config.set('graphics', 'fullscreen', 'auto')

from kivy.app import App
from kivy.uix.widget import Widget
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.core.window import Window
from kivy.clock import Clock
from kivy.graphics import Rectangle, Color, PushMatrix, PopMatrix
from kivy.graphics import Scale as ScaleInstr, Translate as TranslateInstr
from kivy.graphics import Ellipse, Triangle
from kivy.core.image import Image as CoreImage

# Force adjusted window size (desktop only)
if not IS_ANDROID:
    Window.size = (ADJUSTED_WIDTH, ADJUSTED_HEIGHT)

# Import all game scenes
{room_imports_str}

# Global game manager reference
_game_app = None


class _ScriptGameProxy:
    """`game` object exposed inside execute_script/execute_code bodies — a
    minimal proxy onto the running GameApp, matching the desktop runtime's
    execute_code semantics: score/lives/health are plain read/write values.
    No automatic caption-update or no_more_lives/no_more_health crossing
    side effects on a raw write — those only fire from the set_lives/
    set_health ACTIONS on the desktop runtime too, never from a bare
    attribute assignment, so matching that (not adding new behavior desktop
    doesn't have) is the correct parity target. Anything beyond these three
    raises AttributeError, which the caller (see _script_game's docstring)
    catches and logs rather than silently doing nothing."""

    @property
    def score(self):
        return _game_app.score if _game_app else 0

    @score.setter
    def score(self, value):
        if _game_app:
            _game_app.score = value

    @property
    def lives(self):
        return _game_app.lives if _game_app else 0

    @lives.setter
    def lives(self, value):
        if _game_app:
            _game_app.lives = value

    @property
    def health(self):
        return _game_app.health if _game_app else 100

    @health.setter
    def health(self, value):
        if _game_app:
            _game_app.health = value

    def check_collision_at_position(self, inst, x, y, obj="any", exclude_instance=None):
        """The desktop's game.check_collision_at_position (runtime/collision.py): would `inst`
        hit something with ITS position at the author's (x, y) -- the origin point, y down?
        "any" (the default) means solid objects only and "all" means every object, the other
        way round from check_collision_at's own names. It used to pass the author's y as
        Kivy's y (up from the bottom), so every test was made at a mirrored height."""
        if inst is None:
            return False
        try:
            real = object.__getattribute__(inst, '_o')   # the script's view of the instance
        except AttributeError:
            real = inst
        if obj in (None, '', 'any'):
            obj = 'solid'
        elif obj == 'all':
            obj = None
        return real.check_collision_at(real._kivy_x(x), real._kivy_y(y), obj)

# Whether any object listens to keyboard events. A game with no keyboard
# input (e.g. touch/mouse-driven puzzles) gets no virtual D-pad overlay,
# which would otherwise cover the corner and swallow taps there.
NEEDS_DPAD = {needs_dpad}
NEEDS_MAP_BUTTON = {needs_map_button}

# Room configuration
ROOM_ORDER = [{room_list_str}]
ROOM_CLASSES = {{{room_mapping_str}}}
ROOM_META = {{{room_meta_str}}}
# The notice when Next/Previous Room has nowhere to go, in the export
# language (runtime/room_notice.py; the room is written %ROOM%).
RUNTIME_NOTICES = {runtime_notices_repr}
RUNTIME_NOTICE_SECONDS = {runtime_notice_seconds}
PROJECT_META = {project_meta_repr}

# Crash logger - writes to file so we can diagnose Android crashes
import os as _os, traceback as _tb, datetime as _dt
_log_path = None
def _get_log_path():
    global _log_path
    if _log_path:
        return _log_path
    if IS_ANDROID:
        # Try several Android-writable locations
        for d in [_os.environ.get('ANDROID_APP_PATH', ''),
                  '/sdcard', '/storage/emulated/0',
                  _os.path.expanduser('~'), '.']:
            if d and _os.path.isdir(d):
                _log_path = _os.path.join(d, 'pygm_crash.log')
                return _log_path
    _log_path = 'pygm_crash.log'
    return _log_path

def _log(msg):
    # Always print to stdout (goes to logcat on Android)
    print(f"[PYGM] {{msg}}")
    try:
        with open(_get_log_path(), 'a', encoding='utf-8', errors='replace') as f:
            f.write(f"[{{_dt.datetime.now():%H:%M:%S}}] {{msg}}\\n")
            f.flush()
    except (OSError, ValueError):
        # OSError: disk/perm failure; ValueError: stream closed during shutdown
        pass

_log("=== App starting ===")


def get_game_app():
    """Get the global game app instance"""
    return _game_app


# Steps per second: the project's room speed (settings.room_speed), as on the
# desktop, whose clock ticks at that rate -- so alarms, Step-event counters,
# gravity and speeds per step all mean the same thing on both. A
# set_room_speed changes it for the rest of the game
# (GameApp.room_speed_override), as on the desktop.
ROOM_SPEED = {room_speed}


def _step_interval(scene=None):
    """Seconds between two game steps (Clock.schedule_interval)."""
    rate = getattr(_game_app, 'room_speed_override', None) if _game_app is not None else None
    if not rate:
        rate = getattr(scene, 'room_speed', None) or ROOM_SPEED
    return 1.0 / max(1.0, float(rate))


# Sound playback — SoundLoader-backed, cached by exported asset path so a
# repeated sound effect loads once. Failures are logged, never fatal.
_sound_cache = {{}}

def play_sound(path, volume=1.0):
    """Play a sound effect by its exported asset path (e.g. assets/sounds/x.wav)."""
    try:
        from kivy.core.audio import SoundLoader
        snd = _sound_cache.get(path)
        if snd is None:
            snd = SoundLoader.load(path)
            _sound_cache[path] = snd
        if snd:
            snd.volume = float(volume)
            snd.play()
    except Exception as _e:
        _log(f"play_sound failed for {{path}}: {{_e}}")


def stop_sound(path):
    """Stop a sound by its exported asset path, if it's cached/playing
    (docs/DEFERRED_GAPS_2026_PLAN.md (deleted) Tier 3)."""
    try:
        snd = _sound_cache.get(path)
        if snd:
            snd.stop()
    except Exception as _e:
        _log(f"stop_sound failed for {{path}}: {{_e}}")


# Background music (play_music / stop_music / set_volume). One track at a time,
# like the desktop's pygame.mixer.music; it is NOT kept in _sound_cache, so a
# sound effect and the music never share a Sound object.
_music = None


def play_music(path, loop=True, volume=0.7):
    """Start background music by its exported asset path, replacing any track
    already playing (desktop: pygame.mixer.music.load/play)."""
    global _music
    try:
        from kivy.core.audio import SoundLoader
        if _music is not None:
            _music.stop()
        _music = SoundLoader.load(path)
        if _music:
            _music.loop = bool(loop)
            _music.volume = max(0.0, min(1.0, float(volume)))
            _music.play()
    except Exception as _e:
        _log(f"play_music failed for {{path}}: {{_e}}")


def stop_music():
    """Stop the background music (no-op if none is playing)."""
    try:
        if _music is not None:
            _music.stop()
    except Exception as _e:
        _log(f"stop_music failed: {{_e}}")


def set_volume(volume):
    """Set the volume of the music and of every sound effect loaded so far, as
    the desktop does (it does not change the volume of sounds played later:
    each play_sound sets its own)."""
    try:
        v = max(0.0, min(1.0, float(volume)))
        if _music is not None:
            _music.volume = v
        for _snd in _sound_cache.values():
            if _snd:
                _snd.volume = v
    except Exception as _e:
        _log(f"set_volume failed: {{_e}}")


def is_sound_playing(path):
    """True if the sound at `path` is currently playing -- Tier 3's
    check_sound. A sound that was never played (never cached) is not
    playing."""
    try:
        snd = _sound_cache.get(path)
        return bool(snd) and snd.state == 'play'
    except Exception:
        return False


def open_webpage(url):
    """Open a URL in the system's default browser (Tier 3's open_webpage /
    splash_show_webpage). webbrowser.open is desktop-only in practice --
    Android has no meaningful webbrowser module target, so this is a no-op
    there rather than a crash."""
    if IS_ANDROID:
        _log(f"open_webpage: not supported on Android, ignoring '{{url}}'")
        return
    try:
        import webbrowser
        webbrowser.open(url)
    except Exception as _e:
        _log(f"open_webpage failed for {{url}}: {{_e}}")


def show_video_file(path):
    """Open a video file in the system's default video player -- same
    external-process approach as the desktop runtime's show_video (a
    separate window, not in-engine playback). Android has no equivalent,
    so this is a no-op there."""
    if IS_ANDROID:
        _log(f"show_video_file: not supported on Android, ignoring '{{path}}'")
        return
    try:
        import subprocess
        import sys as _sys
        if _sys.platform == 'win32':
            import os as _os
            _os.startfile(path)
        elif _sys.platform == 'darwin':
            subprocess.call(['open', path])
        else:
            subprocess.call(['xdg-open', path])
    except Exception as _e:
        _log(f"show_video_file failed for {{path}}: {{_e}}")


_room_transition_pending = False

def goto_next_room(requester=None):
    """Go to the next room in the room order (requester: the object asking,
    named in the notice shown when there is no next room)"""
    global _room_transition_pending
    if _game_app and not _room_transition_pending:
        _room_transition_pending = True
        _game_app.goto_next_room(requester)


def goto_previous_room(requester=None):
    """Go to the previous room in the room order"""
    global _room_transition_pending
    if _game_app and not _room_transition_pending:
        _room_transition_pending = True
        _game_app.goto_previous_room(requester)


def goto_room(room_name, transition='none'):
    """Go to a specific room by name.

    transition: 'none' (default, instant) or 'fade' (fade to black,
    switch, fade back in) -- matches desktop's execute_goto_room_action/
    GameRunner.change_room exactly in scope: only this action's own
    transition param carries it, next_room/previous_room/restart_room
    never do."""
    global _room_transition_pending
    if _game_app and not _room_transition_pending:
        _room_transition_pending = True
        _game_app.goto_room(room_name, transition)


def next_room_exists():
    """Check if there is a next room after the current one"""
    if _game_app:
        return _game_app.current_room_index + 1 < len(ROOM_ORDER)
    return False


def previous_room_exists():
    """Check if there is a previous room before the current one"""
    if _game_app:
        return _game_app.current_room_index > 0
    return False


def get_global(name, default=0):
    """Read an author-defined `global.<name>` variable.

    Unset (or before the app exists) reads the default, matching desktop's
    _get_variable_value and the HTML5 engine -- a Draw event that runs before
    the Create event that sets a global shows 0 rather than raising."""
    if _game_app:
        return _game_app.globals.get(name, default)
    return default


def set_global(name, value):
    """Write an author-defined `global.<name>` variable."""
    if _game_app:
        _game_app.globals[name] = value
    return value


def get_score():
    """Get the current score"""
    if _game_app:
        return _game_app.score
    return 0


def set_score(value, relative=False):
    """Set the score value"""
    if _game_app:
        if relative:
            _game_app.score += value
        else:
            _game_app.score = value
        _game_app.show_score_in_caption = True
        _game_app.update_caption()


def get_lives():
    """Get the current lives"""
    if _game_app:
        return _game_app.lives
    return 0


def set_lives(value, relative=False):
    """Set the lives value"""
    if _game_app:
        _old_lives = _game_app.lives
        if relative:
            _game_app.lives += value
        else:
            _game_app.lives = value
        _game_app.show_lives_in_caption = True
        _game_app.update_caption()
        # IDE-runtime parity: when lives cross from >0 to <=0, fire
        # no_more_lives once on EVERY instance that defines it.
        if _old_lives > 0 and _game_app.lives <= 0 and _game_app.scene:
            for _inst in list(_game_app.scene.instances):
                if hasattr(_inst, 'on_no_more_lives'):
                    try:
                        _inst.on_no_more_lives()
                    except Exception as _exc:
                        print(f"[ERROR] on_no_more_lives: {{_exc}}")


def get_health():
    """Get the current health"""
    if _game_app:
        return _game_app.health
    return 100


def set_health(value, relative=False):
    """Set the health value"""
    if _game_app:
        _old_health = _game_app.health
        if relative:
            _game_app.health += value
        else:
            _game_app.health = value
        _game_app.health = max(0, min(100, _game_app.health))
        _game_app.show_health_in_caption = True
        _game_app.update_caption()
        # IDE-runtime parity: when health crosses from >0 to <=0, fire
        # no_more_health once on EVERY instance that defines it — mirrors
        # set_lives/no_more_lives above. Missing until 2026-07-20.
        if _old_health > 0 and _game_app.health <= 0 and _game_app.scene:
            for _inst in list(_game_app.scene.instances):
                if hasattr(_inst, 'on_no_more_health'):
                    try:
                        _inst.on_no_more_health()
                    except Exception as _exc:
                        print(f"[ERROR] on_no_more_health: {{_exc}}")


def set_window_caption(caption="", show_score=True, show_lives=True, show_health=False):
    """Set window caption settings"""
    if _game_app:
        _game_app.window_caption = caption
        _game_app.show_score_in_caption = show_score
        _game_app.show_lives_in_caption = show_lives
        _game_app.show_health_in_caption = show_health
        _game_app.update_caption()


_popup_open = False
_current_popup = None
_pending_room_switch = None

# --- Android Activity restart for room switching ---
import json as _json
_STATE_FILE = _os.path.join(
    _os.environ.get('ANDROID_APP_PATH', '.'), '_pygm_state.json')

def _save_state_and_restart(room_index):
    """Save game state and restart the Android Activity for a clean GL context."""
    app = get_game_app()
    state = {{
        'room': room_index,
        'score': app.score if app else 0,
        'lives': app.lives if app else 3,
        'health': app.health if app else 100,
        # Globals survive the Activity restart with the rest of the game
        # state; only JSON-representable values, since that is what the
        # state file is. Anything else is dropped rather than failing the
        # save and losing the score too.
        'globals': {{k: v for k, v in (app.globals if app else {{}}).items()
                    if isinstance(v, (int, float, str, bool, type(None)))}},
    }}
    _log(f"_save_state_and_restart: saving {{state}}")
    try:
        with open(_STATE_FILE, 'w', encoding='utf-8') as f:
            _json.dump(state, f, ensure_ascii=False)
            f.flush()
            _os.fsync(f.fileno())
    except Exception as exc:
        _log(f"_save_state_and_restart: write failed: {{exc}}")
        return False

    try:
        from jnius import autoclass
        PythonActivity = autoclass('org.kivy.android.PythonActivity')
        activity = PythonActivity.mActivity
        if activity is None:
            _log("_save_state_and_restart: mActivity is None")
            return False
        Intent = autoclass('android.content.Intent')
        intent = Intent(activity, PythonActivity)
        intent.addFlags(
            Intent.FLAG_ACTIVITY_NEW_TASK
            | Intent.FLAG_ACTIVITY_CLEAR_TASK)
        _log("_save_state_and_restart: restarting Activity")
        activity.startActivity(intent)
        _log("_save_state_and_restart: startActivity done, exiting process")
        _os._exit(0)  # Hard exit - no GL cleanup that could corrupt
        return True
    except Exception as exc:
        _log(f"_save_state_and_restart: failed: {{exc}}")
        import traceback; traceback.print_exc()
        return False

def _load_saved_state():
    """Load saved game state from a previous Activity restart."""
    if not _os.path.exists(_STATE_FILE):
        return None
    try:
        with open(_STATE_FILE, encoding='utf-8') as f:
            state = _json.load(f)
        _os.remove(_STATE_FILE)
        _log(f"_load_saved_state: restored {{state}}")
        return state
    except Exception as exc:
        _log(f"_load_saved_state: failed: {{exc}}")
        try:
            _os.remove(_STATE_FILE)
        except OSError:
            pass
        return None


def show_message(message):
    """Show a message dialog - pauses the game until dismissed"""
    global _popup_open, _current_popup
    _log(f"show_message: '{{message}}'")

    # Prevent duplicate messages
    if _popup_open:
        _log("show_message: already open, skipping")
        return
    _popup_open = True

    # Pause the game loop while message is shown
    app = get_game_app()
    if app and app.update_event:
        Clock.unschedule(app.update_event)
        app.update_event = None

    if IS_ANDROID:
        # Use pre-created overlay (no widget tree changes)
        def _on_overlay_dismiss():
            global _popup_open, _pending_room_switch
            _log("_on_overlay_dismiss called")
            _popup_open = False
            if _pending_room_switch is not None:
                room_index, force_rebuild, transition = _pending_room_switch
                _pending_room_switch = None
                _log(f"_on_overlay_dismiss: deferred room switch to {{room_index}}")
                a2 = get_game_app()
                if a2:
                    Clock.schedule_once(
                        lambda dt: a2._switch_to_room(room_index, force_rebuild, transition), 0)
            else:
                _log("_on_overlay_dismiss: resuming game loop")
                a2 = get_game_app()
                if a2 and a2.scene and not a2.update_event:
                    a2.update_event = Clock.schedule_interval(
                        a2.scene.update, _step_interval(a2.scene))
        if hasattr(app, '_msg_overlay'):
            app._msg_overlay.show(str(message), on_dismiss=_on_overlay_dismiss)
        else:
            _log("show_message: no _msg_overlay, skipping")
            _popup_open = False
        return

    # --- Desktop: use Kivy Popup ---
    content = BoxLayout(orientation='vertical', padding=10, spacing=10)
    content.add_widget(Label(text=str(message)))
    btn = Button(text='OK', size_hint_y=None, height=40)
    content.add_widget(btn)

    popup = Popup(title='Message',
                  content=content,
                  size_hint=(None, None),
                  size=(300, 200),
                  auto_dismiss=False)

    def on_key_down(window, key, scancode, codepoint, modifiers):
        if key == 13 or key == 271:  # Enter or NumPad Enter
            popup.dismiss()
            return True

    def on_dismiss(instance):
        global _popup_open, _current_popup, _pending_room_switch
        _log("on_dismiss: popup closing")
        _popup_open = False
        _current_popup = None
        Window.unbind(on_key_down=on_key_down)

        if _pending_room_switch is not None:
            room_index, force_rebuild, transition = _pending_room_switch
            _pending_room_switch = None
            _log(f"on_dismiss: deferred room switch to index {{room_index}}")
            a2 = get_game_app()
            if a2:
                Clock.schedule_once(
                    lambda dt: a2._switch_to_room(room_index, force_rebuild, transition), 0)
        else:
            _log("on_dismiss: resuming game loop (no room switch)")
            a2 = get_game_app()
            if a2 and a2.scene and not a2.update_event:
                a2.update_event = Clock.schedule_interval(
                    a2.scene.update, _step_interval(a2.scene))

    popup.bind(on_dismiss=on_dismiss)
    btn.bind(on_release=popup.dismiss)
    Window.bind(on_key_down=on_key_down)
    _current_popup = popup
    popup.open()
    btn.focus = True

def dismiss_message():
    """Dismiss any open message popup"""
    global _current_popup
    if _current_popup:
        _current_popup.dismiss()


def show_splash_image(sprite_path):
    """Show an exported sprite full-screen in a popup, pausing the game
    until dismissed -- the image counterpart of show_message (Tier 3 of
    docs/DEFERRED_GAPS_2026_PLAN.md, deleted). Desktop only: the pre-built Android
    overlay (_msg_overlay) is text-only, so this is a documented no-op on
    Android rather than new Android-side overlay work.
    """
    global _popup_open, _current_popup
    _log(f"show_splash_image: '{{sprite_path}}'")

    if IS_ANDROID:
        _log("show_splash_image: not supported on Android, skipping")
        return

    if _popup_open:
        _log("show_splash_image: a popup is already open, skipping")
        return
    _popup_open = True

    app = get_game_app()
    if app and app.update_event:
        Clock.unschedule(app.update_event)
        app.update_event = None

    from kivy.uix.image import Image as KivyImage

    img = KivyImage(source=sprite_path, allow_stretch=True, keep_ratio=True)
    popup = Popup(title='', content=img,
                  size_hint=(0.9, 0.9), auto_dismiss=True)

    def on_key_down(window, key, scancode, codepoint, modifiers):
        if key in (13, 271, 27):  # Enter, NumPad Enter, Escape
            popup.dismiss()
            return True

    def on_dismiss(instance):
        global _popup_open, _current_popup
        _popup_open = False
        _current_popup = None
        Window.unbind(on_key_down=on_key_down)
        a2 = get_game_app()
        if a2 and a2.scene and not a2.update_event:
            a2.update_event = Clock.schedule_interval(a2.scene.update, _step_interval(a2.scene))

    popup.bind(on_dismiss=on_dismiss)
    Window.bind(on_key_down=on_key_down)
    _current_popup = popup
    popup.open()


# --- Virtual D-pad for Android touch controls ---
if IS_ANDROID:
    class VirtualDPad(Widget):
        """On-screen D-pad for touch-based arrow key input"""

        KEY_UP = 273
        KEY_DOWN = 274
        KEY_RIGHT = 275
        KEY_LEFT = 276
        KEY_MAP_TOGGLE = 109        # 'm' — only shown when the game uses it

        def __init__(self, scene_ref=None, **kwargs):
            super().__init__(**kwargs)
            self.scene_ref = scene_ref
            self._active_keys = set()
            self._btn_size = 70
            self._padding = 50
            self._alpha = 0.35
            self._buttons = {{}}
            Clock.schedule_once(lambda dt: self._draw_buttons(), 0)

        def _draw_buttons(self, *args):
            """Calculate button positions and draw D-pad"""
            s = self._btn_size
            pad = self._padding
            # D-pad center: bottom-right of screen
            cx = Window.width - pad - s * 1.5
            cy = pad + s * 1.5

            self._buttons = {{
                self.KEY_UP:    (cx, cy + s, s, s),
                self.KEY_DOWN:  (cx, cy - s, s, s),
                self.KEY_LEFT:  (cx - s, cy, s, s),
                self.KEY_RIGHT: (cx + s, cy, s, s),
            }}
            # Optional map-toggle button, top-LEFT of the screen so it can't be
            # confused with movement or sit under the thumb that drives it.
            # Only present when the game actually binds 'm' (NEEDS_MAP_BUTTON),
            # so ordinary keyboard games don't grow a mystery button.
            if NEEDS_MAP_BUTTON:
                self._buttons[self.KEY_MAP_TOGGLE] = (pad, Window.height - pad - s, s, s)

            self.canvas.clear()
            with self.canvas:
                for key_code, (bx, by, bw, bh) in self._buttons.items():
                    Color(1, 1, 1, self._alpha)
                    Ellipse(pos=(bx, by), size=(bw, bh))
                # Arrow triangles
                Color(0.2, 0.2, 0.2, self._alpha + 0.3)
                bx, by, bw, bh = self._buttons[self.KEY_UP]
                Triangle(points=[bx+bw/2, by+bh*0.8, bx+bw*0.2, by+bh*0.3, bx+bw*0.8, by+bh*0.3])
                bx, by, bw, bh = self._buttons[self.KEY_DOWN]
                Triangle(points=[bx+bw/2, by+bh*0.2, bx+bw*0.2, by+bh*0.7, bx+bw*0.8, by+bh*0.7])
                bx, by, bw, bh = self._buttons[self.KEY_LEFT]
                Triangle(points=[bx+bw*0.2, by+bh/2, bx+bw*0.7, by+bh*0.8, bx+bw*0.7, by+bh*0.2])
                bx, by, bw, bh = self._buttons[self.KEY_RIGHT]
                Triangle(points=[bx+bw*0.8, by+bh/2, bx+bw*0.3, by+bh*0.8, bx+bw*0.3, by+bh*0.2])
                if self.KEY_MAP_TOGGLE in self._buttons:
                    # A little grid glyph, so the button reads as "map" rather
                    # than as another movement control.
                    bx, by, bw, bh = self._buttons[self.KEY_MAP_TOGGLE]
                    Line(rectangle=(bx+bw*0.25, by+bh*0.25, bw*0.5, bh*0.5), width=1.5)
                    Line(points=[bx+bw*0.5, by+bh*0.25, bx+bw*0.5, by+bh*0.75], width=1.2)
                    Line(points=[bx+bw*0.25, by+bh*0.5, bx+bw*0.75, by+bh*0.5], width=1.2)

        def _hit_test(self, x, y):
            """Return key code if touch is inside a button, else None"""
            for key_code, (bx, by, bw, bh) in self._buttons.items():
                if bx <= x <= bx + bw and by <= y <= by + bh:
                    return key_code
            return None

        def on_touch_down(self, touch):
            key = self._hit_test(touch.x, touch.y)
            if key is not None:
                touch.grab(self)
                self._press_key(key)
                return True
            return False

        def on_touch_move(self, touch):
            if touch.grab_current is self:
                new_key = self._hit_test(touch.x, touch.y)
                for old_key in list(self._active_keys):
                    if old_key != new_key:
                        self._release_key(old_key)
                if new_key is not None and new_key not in self._active_keys:
                    self._press_key(new_key)
                return True
            return False

        def on_touch_up(self, touch):
            if touch.grab_current is self:
                touch.ungrab(self)
                for key in list(self._active_keys):
                    self._release_key(key)
                return True
            return False

        def _press_key(self, key_code):
            if key_code not in self._active_keys:
                self._active_keys.add(key_code)
                if self.scene_ref:
                    self.scene_ref.on_keyboard(None, key_code, 0, '', [])

        def _release_key(self, key_code):
            if key_code in self._active_keys:
                self._active_keys.discard(key_code)
                if self.scene_ref:
                    self.scene_ref.on_keyboard_up(None, key_code, 0)

        def update_scene(self, new_scene):
            """Update scene reference on room switch"""
            # Clear active keys without calling the old scene's handlers
            # (the old scene is being destroyed)
            self._active_keys.clear()
            self.scene_ref = new_scene
else:
    VirtualDPad = None


# --- Android message overlay (replaces Kivy Popup) ---
# Pre-created and always in the widget tree. No add_widget / remove_widget
# during gameplay.  Showing/hiding only changes canvas Color.a and Label.text.
class _MsgOverlay(Widget):
    _active = False
    _on_dismiss = None

    def __init__(self, **kw):
        super().__init__(**kw)
        self.size_hint = (1, 1)
        with self.canvas:
            self._bg_color = Color(0, 0, 0, 0)
            Rectangle(pos=(-500, -500), size=(19999, 19999))
        self._label = Label(
            text='', font_size='20sp', color=(1, 1, 1, 1),
            halign='center', valign='middle',
            size_hint=(0.8, 0.6),
            pos_hint={{'center_x': 0.5, 'center_y': 0.55}})
        self._label.bind(
            size=lambda inst, val: setattr(inst, 'text_size', val))
        self.add_widget(self._label)
        self._hint = Label(
            text='', font_size='16sp', color=(0.7, 0.7, 0.7, 1),
            size_hint=(1, 0.15),
            pos_hint={{'center_x': 0.5, 'y': 0.08}})
        self.add_widget(self._hint)

    def show(self, text, on_dismiss=None):
        self._active = True
        self._on_dismiss = on_dismiss
        self._label.text = str(text)
        self._hint.text = 'Tap to continue'
        self._bg_color.a = 0.85

    def dismiss(self):
        if not self._active:
            return
        self._active = False
        self._bg_color.a = 0
        self._label.text = ' '
        self._hint.text = ' '
        cb = self._on_dismiss
        self._on_dismiss = None
        if cb:
            cb()

    def on_touch_down(self, touch):
        if self._active:
            self.dismiss()
            return True
        return False


# goto_room's transition='fade' duration, in ticks at the ~60fps
# _fade_tick runs -- matches desktop's _FADE_TRANSITION_SECONDS=0.25 * 60.
_FADE_FRAMES = 15


class _NoticeOverlay(Widget):
    """Bottom-of-screen runtime notice (GameApp.show_runtime_notice): a dark
    bar with wrapped text. Reused; hidden by clearing its text and alpha.
    Never takes touches."""

    def __init__(self, **kw):
        super().__init__(**kw)
        self.size_hint = (1, None)
        self.pos_hint = {{'x': 0, 'y': 0}}
        self.height = 0
        with self.canvas:
            self._bg = Color(0.08, 0.08, 0.08, 0)
            self._rect = Rectangle(pos=self.pos, size=self.size)
            self._edge_color = Color(1, 0.78, 0.24, 0)
            self._edge = Rectangle(pos=self.pos, size=(0, 0))
        self._label = Label(text='', markup=True, font_size='14sp',
                            halign='left', valign='top', color=(0.92, 0.92, 0.92, 1),
                            size_hint=(None, None))
        self.add_widget(self._label)
        self.bind(pos=self._layout, size=self._layout)

    def _layout(self, *args):
        self._rect.pos = self.pos
        self._rect.size = self.size
        self._edge.pos = (self.x, self.top - 2)
        self._edge.size = (self.width, 2)
        self._label.pos = (self.x + 8, self.y + 8)

    def show(self, lines):
        from kivy.utils import escape_markup
        text = '[color=ffec96]' + escape_markup(lines[0]) + '[/color]'
        for line in lines[1:]:
            text += '\\n' + escape_markup(line)
        width = max(self.parent.width if self.parent else Window.width, 40)
        self._label.text_size = (width - 16, None)
        self._label.text = text
        self._label.texture_update()
        self._label.size = self._label.texture_size
        self.height = self._label.texture_size[1] + 16
        self._bg.a = 0.85
        self._edge_color.a = 1
        self._layout()

    def hide(self):
        self._label.text = ''
        self._bg.a = 0
        self._edge_color.a = 0
        self.height = 0

    def on_touch_down(self, touch):
        return False


class _FadeOverlay(Widget):
    """Full-screen black overlay for the room-transition fade. Pre-created
    and reused (same "always exists, only Color.a changes" pattern as
    _MsgOverlay above) -- only GameApp._raise_fade_overlay ever adds/
    removes it from the widget tree, to control its draw order relative
    to whichever scene is current."""

    def __init__(self, **kw):
        super().__init__(**kw)
        self.size_hint = (1, 1)
        with self.canvas:
            self._color = Color(0, 0, 0, 0)
            Rectangle(pos=(-500, -500), size=(19999, 19999))

    def set_alpha(self, alpha):
        self._color.a = alpha


class GameApp(App):
    """Main game application"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.current_room_index = 0
        self.scene = None
        self.scene_container = None
        self.dpad = None
        self.update_event = None

        # goto_room transition='fade' state -- see _start_fade_out/_fade_tick.
        self._fade_overlay = None
        self._fade_phase = None    # None | 'out' | 'in'
        self._fade_step = 0
        self._fade_pending_switch = None
        self._fade_clock_event = None

        # set_room_persistent support: a persistent room's scene instance is
        # cached here (keyed by room index) when left, and reused instead of
        # rebuilt on a later revisit. _visited_rooms distinguishes "never
        # entered" (always builds fresh, nothing to reuse yet) from "entered
        # before" — mirrors the desktop runtime's _visited_rooms/self.rooms.
        self._room_cache = {{}}
        self._visited_rooms = set()

        # "Stay destroyed" opt-in (remember_destroyed, L17,
        # docs/FULL_AUDIT_2026-09-07.md). Maps a room name to a set of
        # object_name/xstart/ystart identity tuples for instances a player
        # already destroyed that must not respawn on that room's next
        # rebuild (a restart, or a non-persistent room revisit). Mirrors
        # the desktop runtime's GameRunner._destroyed_memory exactly --
        # same identity tuple, same per-room set, same "cleared on a full
        # game restart" lifetime.
        self._destroyed_memory = {{}}

        # Game state (initialized in build() from saved state or defaults)
        self.score = 0
        self.lives = 3
        self.health = 100

        # Author-defined `global.<name>` variables. Game-wide and outliving a
        # room switch, exactly like score/lives above -- desktop keeps them on
        # GameRunner.global_variables and HTML5 on game.globalVariables, and
        # this is the third one. A name that was never set reads 0, matching
        # both (desktop's _get_variable_value and the HTML5 engine's own
        # default), so a Draw event referencing a global the Create event has
        # not run yet shows 0 rather than crashing.
        self.globals = {{}}

        # Caption display settings
        self.window_caption = ""
        self.show_score_in_caption = False
        self.show_lives_in_caption = False
        self.show_health_in_caption = False
        self.project_name = "{project_name}"

    def update_caption(self):
        """Update window caption with score/lives/health if enabled"""
        parts = []

        if self.window_caption:
            parts.append(self.window_caption)

        if self.show_score_in_caption:
            parts.append(f"Score: {{self.score}}")

        if self.show_lives_in_caption:
            parts.append(f"Lives: {{self.lives}}")

        if self.show_health_in_caption:
            parts.append(f"Health: {{int(self.health)}}")

        caption = " | ".join(parts) if parts else self.project_name
        Window.set_title(caption)

    def build(self):
        """Build the application"""
        global _game_app
        _game_app = self

        Window.clearcolor = (0, 0, 0, 1)

        # Check for saved state from an Activity restart (Android room switch)
        _saved = _load_saved_state()
        if _saved:
            _start_idx = _saved.get('room', 0)
            self.score = _saved.get('score', 0)
            self.lives = _saved.get('lives', 3)
            self.health = _saved.get('health', 100)
            _g = _saved.get('globals')
            if isinstance(_g, dict):
                self.globals = dict(_g)
        else:
            _start_idx = 0
        _start_name = ROOM_ORDER[_start_idx]
        _start_class = ROOM_CLASSES[_start_name]
        _log(f"build: starting room={{_start_name}} (index {{_start_idx}})")

        # Create root layout container
        self.root_layout = FloatLayout()

        # Create the starting scene
        self.scene = _start_class()
        self.current_room_index = _start_idx
        self._visited_rooms.add(_start_idx)
        # Game Start once per game (not again when Android brings the app back with a saved
        # state), then Room Start: after the Create events, as the desktop's run() does. Neither
        # ever fired in an export before 2026-12-28 (sky_strike_1 set its enemy alarms there).
        if not _saved:
            self.scene._fire_instance_event('game_start')
        self.scene._fire_instance_event('room_start')

        if IS_ANDROID:
            # Scale game to fill screen with correct aspect ratio
            self.scene_container = self._create_scaled_container(self.scene)
            self.root_layout.add_widget(self.scene_container)
            # Add virtual D-pad overlay (only for keyboard-driven games)
            if VirtualDPad is not None and NEEDS_DPAD:
                self.dpad = VirtualDPad(scene_ref=self.scene)
                self.dpad.size_hint = (1, 1)
                self.root_layout.add_widget(self.dpad)
            # Pre-created message overlay (replaces Popup on Android)
            self._msg_overlay = _MsgOverlay()
            self.root_layout.add_widget(self._msg_overlay)
        else:
            # Desktop: fixed window size
            Window.size = (ADJUSTED_WIDTH, ADJUSTED_HEIGHT)
            self.root_layout.add_widget(self.scene)
            def force_size(dt):
                Window.size = (ADJUSTED_WIDTH, ADJUSTED_HEIGHT)
            Clock.schedule_once(force_size, 0.1)

        # Schedule the game loop at the room speed (steps per second)
        self.update_event = Clock.schedule_interval(self.scene.update, _step_interval(self.scene))

        return self.root_layout

    def _create_scaled_container(self, scene):
        """Create a persistent container that scales game to fill screen.

        The container and its GL transform instructions (PushMatrix,
        Translate, Scale, PopMatrix) are created once and reused across
        room switches.  Only the scene widget inside is swapped.
        """
        screen_w = Window.width
        screen_h = Window.height
        # Fit-scale the DISPLAYED surface (the window/ports for a views room,
        # the room otherwise) — not the room, which for a views game is larger
        # than what the camera actually shows.
        game_w = getattr(scene, 'display_width', scene.room_width)
        game_h = getattr(scene, 'display_height', scene.room_height)

        scale = min(screen_w / game_w, screen_h / game_h)
        offset_x = (screen_w - game_w * scale) / 2
        offset_y = (screen_h - game_h * scale) / 2

        container = Widget()
        with container.canvas.before:
            PushMatrix()
            self._ctr_translate = TranslateInstr(offset_x, offset_y, 0)
            self._ctr_scale = ScaleInstr(scale, scale, 1)
        with container.canvas.after:
            PopMatrix()

        container.add_widget(scene)
        return container

    def restart_game(self):
        """Restart from the first room, discarding every persistent room's
        cached state. Mirrors the desktop runtime's restart_game, which
        unconditionally rebuilds every room regardless of its persistent
        flag (a full game restart is a harder reset than restart_room)."""
        self._room_cache.clear()
        self._visited_rooms.clear()
        self._destroyed_memory.clear()
        self._restarting_game = True    # the switch fires Game Start, and no Room End
        self._switch_to_room(0)

    def goto_next_room(self, requester=None):
        """Switch to the next room"""
        next_index = self.current_room_index + 1
        if next_index < len(ROOM_ORDER):
            self._switch_to_room(next_index)
        else:
            self._room_end_notice('next', requester)

    def goto_previous_room(self, requester=None):
        """Switch to the previous room"""
        if self.current_room_index > 0:
            self._switch_to_room(self.current_room_index - 1)
        else:
            self._room_end_notice('previous', requester)

    def _room_end_notice(self, direction, requester=None):
        """Next Room in the last room (Previous Room in the first) does
        nothing, as on desktop -- and says so at the bottom of the screen
        for a few seconds (desktop: GameRunner.show_room_end_notice; text
        baked in the export language from runtime/room_notice.py). It used
        to open a modal English popup and leave _room_transition_pending set
        for good, which then silently blocked every later room change and
        every If Next/Previous Room Exists test."""
        global _room_transition_pending
        _room_transition_pending = False   # no switch is coming
        lines = list(RUNTIME_NOTICES.get(direction, []))
        if not lines:
            return
        lines[0] = lines[0].replace('%ROOM%', ROOM_ORDER[self.current_room_index])
        if requester:
            lines[0] += ' (' + str(requester) + ')'
        self.show_runtime_notice(lines)

    def show_runtime_notice(self, lines):
        """Show lines at the bottom of the screen for RUNTIME_NOTICE_SECONDS,
        without pausing the game or taking touches. Asking again (even every
        frame) keeps the one notice up."""
        key = '\\n'.join(lines)
        if key != getattr(self, '_notice_key', None):
            _log('Runtime notice: ' + ' '.join(lines))
        self._notice_key = key
        overlay = getattr(self, '_notice_overlay', None)
        if overlay is None:
            overlay = self._notice_overlay = _NoticeOverlay()
        container = getattr(self, 'root_layout', None)
        if container is not None:
            if overlay in container.children:
                container.remove_widget(overlay)
            container.add_widget(overlay)   # on top of the current scene
        overlay.show(lines)
        event = getattr(self, '_notice_event', None)
        if event is not None:
            Clock.unschedule(event)
        self._notice_event = Clock.schedule_once(self._hide_runtime_notice, RUNTIME_NOTICE_SECONDS)

    def _hide_runtime_notice(self, dt=None):
        self._notice_event = None
        self._notice_key = None
        overlay = getattr(self, '_notice_overlay', None)
        if overlay is not None:
            overlay.hide()

    def goto_room(self, room_name, transition='none'):
        """Switch to a specific room by name"""
        if room_name in ROOM_ORDER:
            index = ROOM_ORDER.index(room_name)
            self._switch_to_room(index, transition=transition)
        else:
            show_message(f"Room '{{room_name}}' not found")

    def _switch_to_room(self, room_index, force_rebuild=False, transition='none'):
        """Internal method to switch rooms.

        force_rebuild=True bypasses the persistent-room cache entirely (ask
        for a fresh instance and don't cache the one being left) — used by
        restart_room, since it targets the CURRENT room index and would
        otherwise re-cache-then-reuse the very instance it's meant to
        discard.

        transition='fade': mirrors desktop's GameRunner.change_room/
        _fade_overlay (fade to black, switch, fade back in) -- only
        goto_room's own explicit transition param ever passes this;
        next_room/previous_room/restart_room/restart_game never do,
        matching desktop's scope exactly."""
        global _pending_room_switch
        _log(f"_switch_to_room({{room_index}}, force_rebuild={{force_rebuild}}) called")
        if room_index < 0 or room_index >= len(ROOM_ORDER):
            _log(f"_switch_to_room: invalid index {{room_index}}")
            return

        # If a message popup is open, defer the room switch until it's dismissed
        if _popup_open:
            _log("_switch_to_room: popup open, deferring")
            _pending_room_switch = (room_index, force_rebuild, transition)
            return

        # Stop update loop before switching
        if self.update_event:
            Clock.unschedule(self.update_event)
            self.update_event = None

        if transition == 'fade':
            _log(f"_switch_to_room: scheduling fade-out to {{room_index}}")
            Clock.schedule_once(
                lambda dt: self._start_fade_out(room_index, force_rebuild), 0)
        else:
            _log(f"_switch_to_room: scheduling _do_room_switch({{room_index}})")
            Clock.schedule_once(
                lambda dt: self._do_room_switch(room_index, force_rebuild), 0)

    def _fade_container(self):
        return self.scene_container if IS_ANDROID else self.root_layout

    def _ensure_fade_overlay(self):
        """Pre-created, reused black overlay for the fade transition (same
        "always exists, only its Color.a changes" pattern as _MsgOverlay
        above). Created lazily so a project that never uses transition=
        'fade' never builds it at all."""
        if self._fade_overlay is None:
            self._fade_overlay = _FadeOverlay()
        return self._fade_overlay

    def _raise_fade_overlay(self):
        """Widgets added later render on top -- _do_room_switch's own
        add_widget(new_scene) would otherwise end up drawn OVER a fade
        overlay added earlier, hiding it mid-transition. Called right
        after every widget-tree change the fade touches."""
        overlay = self._fade_overlay
        container = self._fade_container()
        if overlay is None or container is None:
            return
        if overlay in container.children:
            container.remove_widget(overlay)
        container.add_widget(overlay)

    def _start_fade_out(self, room_index, force_rebuild):
        overlay = self._ensure_fade_overlay()
        self._raise_fade_overlay()
        overlay.set_alpha(0)
        self._fade_phase = 'out'
        self._fade_step = 0
        self._fade_pending_switch = (room_index, force_rebuild)
        if self._fade_clock_event:
            Clock.unschedule(self._fade_clock_event)
        self._fade_clock_event = Clock.schedule_interval(self._fade_tick, 1.0 / 60.0)

    def _fade_tick(self, dt):
        """Ticked at ~60fps by Clock.schedule_interval; FADE_FRAMES total
        steps per phase (~0.25s at 60fps, matching desktop's
        _FADE_TRANSITION_SECONDS=0.25) rather than wall-clock time, so a
        dropped/slow frame just takes one more tick instead of skipping
        visible steps -- same per-frame-step model as desktop's
        _fade_overlay (`for step in range(frame_count)`)."""
        overlay = self._fade_overlay
        if overlay is None or self._fade_phase is None:
            return False

        self._fade_step += 1
        progress = min(1.0, self._fade_step / _FADE_FRAMES)

        if self._fade_phase == 'out':
            overlay.set_alpha(progress)
            if progress >= 1.0:
                room_index, force_rebuild = self._fade_pending_switch
                self._fade_pending_switch = None
                self._do_room_switch(room_index, force_rebuild)
                self._raise_fade_overlay()
                self._fade_phase = 'in'
                self._fade_step = 0
            return True

        # phase == 'in'
        overlay.set_alpha(1.0 - progress)
        if progress >= 1.0:
            self._fade_phase = None
            self._fade_clock_event = None
            return False
        return True

    def _do_room_switch(self, room_index, force_rebuild=False):
        """Switch to a new room with clean remove/add.

        force_rebuild=True (restart_room) skips both caching the room being
        left and reusing any cached instance for the target — needed
        because restart_room's target IS the current room index, so the
        normal cache-then-check flow would immediately re-cache-and-reuse
        the very instance it's supposed to discard."""
        global _room_transition_pending

        restarting_game = getattr(self, '_restarting_game', False)
        self._restarting_game = False
        try:
            room_name = ROOM_ORDER[room_index]
            room_class = ROOM_CLASSES[room_name]
            meta = ROOM_META[room_name]
            # Room End in the room being left, as the desktop's change_room does; a room
            # restart (force_rebuild) and a game restart fire none there either.
            if self.scene is not None and not force_rebuild and not restarting_game:
                self.scene._fire_instance_event('room_end')
            _log(f"_do_room_switch: target={{room_name}}")

            # 1. Unbind old scene's keyboard handlers from Window.
            # Swallow broadly: Kivy's Window.unbind does not document its
            # exception types, and we cannot tell from here whether the
            # handlers were ever bound (depends on whether the scene was
            # ever entered before the room switch).
            old_scene = self.scene
            if old_scene:
                try:
                    Window.unbind(on_keyboard=old_scene.on_keyboard)
                    Window.unbind(on_key_up=old_scene.on_keyboard_up)
                    Window.unbind(mouse_pos=old_scene._on_mouse_pos)
                    Window.unbind(on_touch_up=old_scene._on_window_touch_up)
                except Exception:
                    pass
                # A persistent room's live scene (instance positions,
                # destroyed instances, etc.) is kept for reuse instead of
                # being discarded — set_room_persistent's whole point.
                if not force_rebuild and getattr(old_scene, 'persistent', False):
                    self._room_cache[self.current_room_index] = old_scene

            # 2. Remove old scene from widget tree (no canvas clearing)
            if IS_ANDROID:
                if old_scene and self.scene_container:
                    self.scene_container.remove_widget(old_scene)
            else:
                if old_scene:
                    self.root_layout.remove_widget(old_scene)

            # 3. Reuse the cached scene on a persistent revisit; otherwise
            # build fresh (first-ever visit, not marked persistent, or a
            # forced restart_room rebuild).
            reuse = (not force_rebuild
                     and room_index in self._visited_rooms
                     and room_index in self._room_cache
                     and getattr(self._room_cache[room_index], 'persistent', False))
            if reuse:
                _log(f"_do_room_switch: reusing persistent {{room_class.__name__}}")
                new_scene = self._room_cache[room_index]
                Window.bind(on_keyboard=new_scene.on_keyboard)
                Window.bind(on_key_up=new_scene.on_keyboard_up)
                Window.bind(mouse_pos=new_scene._on_mouse_pos)
                Window.bind(on_touch_up=new_scene._on_window_touch_up)
                # A reused scene still shows the canvas it last drew when it
                # was left. Draw its first frame now, as the constructor does
                # for a fresh scene: otherwise an extension overlay (the
                # raycast view after go_to_room_seamlessly, whose arrival is
                # applied here) shows that old frame until the next update.
                try:
                    if getattr(new_scene, 'views_enabled', False):
                        new_scene.update_views()
                        new_scene._render_views()
                    new_scene._render_extension_overlay()
                except Exception as e:
                    _log("_do_room_switch: first frame of a reused room failed: " + repr(e))
            else:
                _log(f"_do_room_switch: creating {{room_class.__name__}}")
                new_scene = room_class()
                self._room_cache.pop(room_index, None)
                # "Stay destroyed" opt-in (remember_destroyed, L17,
                # docs/FULL_AUDIT_2026-09-07.md): drop instances a player
                # already destroyed in this room so the freshly-built
                # layout doesn't respawn them. Only on a genuine rebuild --
                # a persistent-room reuse above keeps its own live state,
                # which already reflects any earlier destruction. Mirrors
                # the desktop runtime's GameRunner._apply_destroyed_memory.
                remembered = self._destroyed_memory.get(new_scene.room_name)
                if remembered:
                    for inst in list(new_scene.instances):
                        if (inst.object_name, inst.xstart, inst.ystart) in remembered:
                            new_scene.remove_instance(inst)
            self._visited_rooms.add(room_index)

            # 4. Add new scene to widget tree. Use the scene's DISPLAYED size
            # (window/ports for a views room, else the room) so a views room
            # sizes to its camera window, not the larger room.
            disp_w = getattr(new_scene, 'display_width', meta[0])
            disp_h = getattr(new_scene, 'display_height', meta[1])
            if IS_ANDROID:
                self.scene_container.add_widget(new_scene)
                screen_w = Window.width
                screen_h = Window.height
                scale = min(screen_w / disp_w, screen_h / disp_h)
                self._ctr_translate.x = (screen_w - disp_w * scale) / 2
                self._ctr_translate.y = (screen_h - disp_h * scale) / 2
                self._ctr_scale.x = scale
                self._ctr_scale.y = scale
            else:
                self.root_layout.add_widget(new_scene)
                new_w = int(disp_w / DPI_SCALE)
                new_h = int(disp_h / DPI_SCALE)
                Window.size = (new_w, new_h)

            # 5. Update references
            self.scene = new_scene
            self.current_room_index = room_index

            # 5b. Game Start on a game restart, then Room Start on every room entry (a
            # persistent room re-entered included), after the Create events: the desktop's order.
            if restarting_game:
                new_scene._fire_instance_event('game_start')
            new_scene._fire_instance_event('room_start')

            # 6. Update D-pad scene reference
            if self.dpad:
                self.dpad.update_scene(new_scene)

            # 7. Start update loop for new scene
            self.update_event = Clock.schedule_interval(
                new_scene.update, _step_interval(new_scene))

            _log(f"_do_room_switch: SUCCESS - switched to {{room_name}}")

        except Exception as exc:
            _log(f"_do_room_switch: EXCEPTION: {{exc}}")
            import traceback
            traceback.print_exc()

        _room_transition_pending = False

    def on_stop(self):
        """Cleanup when app stops"""
        if self.update_event:
            Clock.unschedule(self.update_event)
        return True


if __name__ == '__main__':
    try:
        GameApp().run()
    except Exception as _e:
        _log(f"FATAL: {{_e}}")
        import traceback
        _log(traceback.format_exc())
        raise
'''

        # Format the template with actual values. The name lands in a
        # double-quoted Python string literal (self.project_name = "..."),
        # so escape backslashes and quotes — a name with a '"' or trailing
        # '\' would otherwise produce invalid main.py and break the whole
        # export (KA-M1).
        first_room_class = self._get_room_class_name(first_room)
        project_name_literal = project_name.replace('\\', '\\\\').replace('"', '\\"')
        code_formatted = code.format(
            room_width=room_width,
            room_height=room_height,
            room_imports_str=room_imports_str,
            room_list_str=room_list_str,
            room_mapping_str=room_mapping_str,
            room_meta_str=room_meta_str,
            project_meta_repr=project_meta_repr,
            project_name=project_name_literal,
            room_speed=self._project_room_speed(),
            first_room_class=first_room_class,
            needs_dpad=self._project_uses_keyboard(),
            needs_map_button=self._project_binds_key('m'),
            runtime_notices_repr=repr(room_end_notices_for_export(self.language)),
            runtime_notice_seconds=repr(NOTICE_SECONDS),
        )

        output_file = self.output_path / "game" / "main.py"
        output_file.write_text(code_formatted, encoding="utf-8")

    def _project_binds_key(self, key_name: str) -> bool:
        """True if any object has a keyboard-family event bound to key_name.

        Drives whether the exported Android build shows the optional map
        button, so an ordinary keyboard game doesn't grow a mystery control.
        """
        wanted = str(key_name).lower()
        for obj_data in self.project_data.get('assets', {}).get('objects', {}).values():
            if not isinstance(obj_data, dict):
                continue
            events = obj_data.get('events', {})
            if not isinstance(events, dict):
                continue
            for name, data in events.items():
                if not str(name).startswith('keyboard'):
                    continue
                if isinstance(data, dict):
                    for sub in data.keys():
                        if str(sub).lower() == wanted:
                            return True
        return False

    def _project_uses_keyboard(self) -> bool:
        """True if any object has a keyboard-family event (drives whether
        the exported Android build shows the virtual D-pad overlay)."""
        for obj_data in self.project_data.get('assets', {}).get('objects', {}).values():
            if not isinstance(obj_data, dict):
                continue
            events = obj_data.get('events', {})
            if isinstance(events, dict):
                keys = events.keys()
            elif isinstance(events, list):
                keys = [e.get('event_type', '') for e in events if isinstance(e, dict)]
            else:
                continue
            for key in keys:
                if str(key).startswith('keyboard') or str(key) == 'nokey':
                    return True
        return False

    def _generate_scenes(self):
        """Generate scene files for each room"""
        rooms = self.project_data.get('assets', {}).get('rooms', {})

        if not rooms:
            logger.warning("No rooms found in project data")
            return

        for room_name, room_data in rooms.items():
            try:
                logger.debug(f"  Generating scene: {room_name}")
                self._generate_scene(room_name, room_data)
                logger.debug(f"  Scene {room_name} generated")
            except Exception as e:
                logger.error(f"  Failed to generate scene {room_name}: {e}")
                import traceback
                traceback.print_exc()

    def _collect_extension_data(self) -> None:
        """Merge each enabled extension's export-time data contribution into
        ``self.project_data['_extension_data']`` -- the same generic hook
        html5_exporter.py's own ``_collect_extension_data`` implements
        (identical ``export_data.py``/``collect_export_data`` contract, so
        one file -- extensions/block_world/export_data.py -- serves both
        targets). Called once, early in ``export()``, before
        ``ActionCodeGenerator`` instances are constructed, since
        ``load_block_world``'s codegen needs the result to bake the
        referenced world data in as a literal (Kivy has no live
        project_data to read a path out of at runtime, unlike HTML5's
        gameData)."""
        try:
            from events.plugin_loader import (
                list_available_extensions, get_extension_directory)
            ext_dir = get_extension_directory()
        except Exception as exc:  # never let extension collection break export
            logger.warning(f"Could not enumerate extensions for data: {exc}")
            return
        merged = self.project_data.setdefault('_extension_data', {})
        for info in list_available_extensions():
            if not info.get("enabled", True):
                continue
            data_file = ext_dir / info["folder"] / "export_data.py"
            if not data_file.exists():
                continue
            try:
                # __file__ isn't populated automatically inside an exec()'d
                # namespace (unlike a real import) -- set it so a
                # collect_export_data that resolves paths relative to its
                # own file (e.g. block_world's texture directory) works.
                ns = {"__file__": str(data_file)}
                exec(compile(data_file.read_text(encoding="utf-8"),
                             str(data_file), "exec"), ns)
                collector = ns.get("collect_export_data")
                if callable(collector):
                    extra = collector(self.project_path, self.project_data)
                    if isinstance(extra, dict):
                        merged.update(extra)
            except Exception as exc:
                logger.error(
                    f"Extension '{info['folder']}' export_data.py failed; "
                    f"its export data is missing from the export: {exc}")

    def _materialize_extension_textures(self) -> None:
        """Decode ``_extension_data['block_textures']`` (base64 PNG bytes --
        see extensions/block_world/export_data.py) back into real files
        under ``assets/images/block_world/``, so the generated scene can
        load them the same way it loads any other sprite (``Image(path)``).

        Unlike HTML5, which embeds base64 directly into ``gameData`` and
        builds ``Image()`` objects from data URIs at runtime, Kivy exports
        have no live project_data at runtime -- everything the generated
        code touches must be a real file on disk, the same reason
        load_block_world's world data gets baked in as a source literal
        instead. Named for this one extension's contribution rather than a
        fully generic mechanism -- a pragmatic scope call, not a new
        general extension-asset seam.
        """
        textures = self.project_data.get('_extension_data', {}).get('block_textures')
        if not textures:
            return
        out_dir = self.output_path / "game" / "assets" / "images" / "block_world"
        out_dir.mkdir(parents=True, exist_ok=True)
        import base64
        for filename, b64_bytes in textures.items():
            try:
                (out_dir / filename).write_bytes(base64.b64decode(b64_bytes))
            except (OSError, ValueError) as exc:
                logger.error(f"Could not write block-world texture {filename}: {exc}")

    def _write_extension_support_files(self):
        """Copy the files each ENABLED extension's ``export_kivy.py`` lists in
        ``SUPPORT_FILES`` -- ``{path under game/: source path relative to the
        extension folder}`` -- into the exported game, byte for byte. This is how
        an extension ships a pure-Python module (the micro:bit simulator) that
        the generated code imports, without a second copy to keep in step."""
        try:
            from events.plugin_loader import (
                list_available_extensions, get_extension_directory)
            ext_dir = get_extension_directory()
        except Exception as exc:
            logger.warning(f"Could not enumerate extensions for SUPPORT_FILES: {exc}")
            return
        for info in list_available_extensions():
            if not info.get("enabled", True):
                continue
            folder = ext_dir / info["folder"]
            py = folder / "export_kivy.py"
            if not py.exists():
                continue
            try:
                ns = {}
                exec(compile(py.read_text(encoding="utf-8"), str(py), "exec"), ns)
                files = ns.get("SUPPORT_FILES", {})
                for dest, source in (files or {}).items():
                    target = (self.output_path / "game" / dest).resolve()
                    base = (self.output_path / "game").resolve()
                    if base not in target.parents:
                        raise ValueError(f"support file path escapes the game folder: {dest}")
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes((folder / source).read_bytes())
            except Exception as exc:
                logger.error(
                    f"Extension '{info['folder']}' support files could not be "
                    f"exported; its actions will fail at run time: {exc}")

    EXTENSION_SCENE_MARKER = "    # __PYGM_EXTENSION_SCENE_CODE__"

    def _inject_extension_scene_code(self, scene_code: str) -> str:
        """Replace the scene's extension marker with each enabled extension's
        contributed class-body code (Stage C).

        Done AFTER ``.format()`` so the injected Python — which contains its own
        ``{ }`` dict literals — needs no brace-doubling. The raycast renderer
        ships from ``extensions/raycast_2_5d/export_kivy.py``; the scene template
        itself names no extension.
        """
        return scene_code.replace(self.EXTENSION_SCENE_MARKER,
                                  self._collect_extension_scene_code())

    EXTENSION_BASE_MARKER = "    # __PYGM_EXTENSION_BASE_CODE__"

    def _inject_extension_base_code(self, base_code: str) -> str:
        """Replace base_object.py's extension marker with each enabled
        extension's contributed base-class methods (Stage C2c). Post-.format(),
        so injected { } dict/set literals need no brace-doubling."""
        return base_code.replace(self.EXTENSION_BASE_MARKER,
                                 self._collect_extension_base_code())

    def _collect_extension_base_code(self) -> str:
        """The base-object class-body code every ENABLED extension contributes
        via export_kivy.py's BASE_OBJECT_CODE string (Stage C2c)."""
        return self._collect_extension_code("BASE_OBJECT_CODE")

    def _collect_extension_scene_code(self) -> str:
        """The scene class-body code every ENABLED extension contributes (Stage
        C). An extension ships an ``export_kivy.py`` exposing ``SCENE_CODE`` — a
        string of 4-space-indented methods injected verbatim at the marker."""
        return self._collect_extension_code("SCENE_CODE")

    def _collect_extension_code(self, symbol: str) -> str:
        """Concatenate ``symbol`` (a class-body-code string) from every ENABLED
        extension's ``export_kivy.py`` (Stage C). Shared by the scene and
        base-object injectors; the loader's enable/disable config is honoured.
        """
        try:
            from events.plugin_loader import (
                list_available_extensions, get_extension_directory)
            ext_dir = get_extension_directory()
        except Exception as exc:   # never let extension collection break export
            logger.warning(f"Could not enumerate extensions for {symbol}: {exc}")
            return ""
        parts = []
        for info in list_available_extensions():
            if not info.get("enabled", True):
                continue
            py = ext_dir / info["folder"] / "export_kivy.py"
            if not py.exists():
                continue
            # Per-extension guard: one broken extension must not silently drop
            # EVERY extension's contribution (which would make the exported game
            # lose e.g. the raycast view with no signal). Log loudly and skip it.
            try:
                ns = {}
                exec(compile(py.read_text(encoding="utf-8"), str(py), "exec"), ns)
                code = ns.get(symbol, "")
                if code:
                    parts.append(code)
            except Exception as exc:
                logger.error(
                    f"Extension '{info['folder']}' export_kivy.py failed to load; "
                    f"its {symbol} contribution is missing from the export: {exc}")
        return "\n".join(parts)

    def _generate_scene(self, room_name: str, room_data: Dict):
        """Generate a single scene file"""
        class_name = self._get_room_class_name(room_name)

        # Get room properties (clamped — a 0/negative dim would divide-by-
        # zero in the Android scaler, KA-L2)
        width = self._safe_room_dim(room_data.get('width'), 1024)
        height = self._safe_room_dim(room_data.get('height'), 768)
        instances = room_data.get('instances', [])

        # Room-level behavior flags mutated at runtime by the "Room" category
        # actions (set_room_persistent et al.) — see __init__'s comment.
        persistent = bool(room_data.get('persistent', False))
        # NOTE: this only seeds set_background's dynamic-group starting side;
        # the room's own BAKED background image (bg_image_body below) has no
        # foreground support in Kivy at all (a separate, pre-existing gap —
        # the legacy single-background draw is unconditionally behind
        # instances here, unlike the desktop runtime) and is left untouched.
        foreground = bool(room_data.get('background_foreground', False))

        # Get background properties
        bg_color = room_data.get('background_color', '#808080')  # Default gray
        bg_image = room_data.get('background', '') or room_data.get('background_image', '')

        # Resolve the background's actual exported filename. _export_background
        # copies the file to <asset_name><ext> (name-keyed — see
        # _exported_asset_filename), so hardcoding "<asset>.png" missed any
        # non-PNG background and the room rendered without it (L22). Fall back to
        # "<name>.png" for legacy data with no file_path.
        bg_filename = ''
        if bg_image:
            bg_meta = self.project_data.get('assets', {}).get('backgrounds', {}).get(bg_image, {})
            bg_fp = bg_meta.get('file_path', '')
            bg_filename = _exported_asset_filename(bg_image, bg_fp) if bg_fp else f"{bg_image}.png"

        # Convert hex string or [r, g, b, a] list to RGB floats (0-1 range)
        r, g, b = _bg_color_to_rgb(bg_color)

        # Camera / views config baked into the scene (single-view follow).
        views_enabled = bool(room_data.get('views_enabled',
                                           room_data.get('enable_views', False)))
        views_raw = room_data.get('views', {})
        if not isinstance(views_raw, dict):
            views_raw = {}
        views_list = []
        for vi in range(8):
            vd = views_raw.get(f'view_{vi}', {})
            if not isinstance(vd, dict):
                vd = {}
            vw_ = int(vd.get('view_w', width) or width)
            vh_ = int(vd.get('view_h', height) or height)
            views_list.append({
                'visible': bool(vd.get('visible', vi == 0)),
                'view_x': int(vd.get('view_x', 0) or 0),
                # The scene keeps views in Kivy's y-up space (texture coordinates from the room's
                # bottom); the room data is y-down from the top. Copied unflipped, a view started
                # at the room's BOTTOM where Test Game shows the top, until a follow moved it.
                'view_y': height - int(vd.get('view_y', 0) or 0) - vh_,
                'view_w': vw_,
                'view_h': vh_,
                'port_x': int(vd.get('port_x', 0) or 0),
                'port_y': int(vd.get('port_y', 0) or 0),
                # A port defaults to the view size (1:1 view->screen), not the
                # room — the whole point of a view is to show a room *slice*.
                'port_w': int(vd.get('port_w', vw_) or vw_),
                'port_h': int(vd.get('port_h', vh_) or vh_),
                'follow': vd.get('follow') or None,
                'hborder': int(vd.get('hborder', 32) or 0),
                'vborder': int(vd.get('vborder', 32) or 0),
                'hspeed': int(vd.get('hspeed', -1)),
                'vspeed': int(vd.get('vspeed', -1)),
            })
        views_repr = repr(views_list)

        # Window/port size for a views room: the display surface is the game
        # WINDOW (a slice of the larger room), not the room. Prefer the project
        # window settings; fall back to view 0's port, then the room size.
        settings = self.project_data.get('settings', {})
        v0 = views_list[0]
        # Clamped only downwards, like the desktop runtime
        # (runtime/window_size.py): a views room smaller than the declared
        # window keeps its own size.
        window_width = min(int(width), int(settings.get('window_width') or v0['port_w'] or width))
        window_height = min(int(height), int(settings.get('window_height') or v0['port_h'] or height))

        # Import ALL project objects (not just room-placed ones) so
        # create_instance can dynamically create any object type (e.g., obj_box_store)
        all_objects = self.project_data.get('assets', {}).get('objects', {})
        object_imports = set(all_objects.keys())

        logger.debug(f"    Room has {len(instances)} instances")
        if instances and len(instances) > 0:
            # Debug: show structure of first instance
            first_inst = instances[0]
            logger.debug(f"    First instance keys: {list(first_inst.keys()) if isinstance(first_inst, dict) else 'not a dict'}")
            logger.debug(f"    First instance sample: {first_inst}")

        for instance in instances:
            # Try multiple possible key names for object type
            obj_type = (instance.get('object_type') or
                       instance.get('object_name') or
                       instance.get('type') or
                       instance.get('object') or
                       instance.get('obj_type') or
                       '')

            if obj_type:
                object_imports.add(obj_type)
                logger.debug(f"      Found object type: {obj_type}")

        logger.debug(f"    Total unique object types: {len(object_imports)}")

        import_lines = '\n'.join([
            f"from objects.{self._get_object_module_name(obj)} import {self._get_object_class_name(obj)}"
            for obj in sorted(object_imports)
        ])

        # Generate instance creation code
        instance_code = []
        for i, instance in enumerate(instances):
            # Try multiple possible key names for object type
            obj_type = (instance.get('object_type') or
                       instance.get('object_name') or
                       instance.get('type') or
                       instance.get('object') or
                       instance.get('obj_type') or
                       '')
            x = instance.get('x', 0)
            y_gamemaker = instance.get('y', 0)

            # KIVY COORDINATE FIX: Flip Y-axis for room layout
            # GameMaker: Y=0 at top, increases downward; Kivy: Y=0 at bottom, a widget's position is
            # its picture's bottom-left corner, so y_kivy = room_height - y_gamemaker - sprite_height.
            # The sprite's height is known only once the instance has set its sprite, so it is built
            # at the grid-size guess (right for a sprite-less object) and then placed with _set_gm_y,
            # which uses the sprite's own height -- as _create_gm does for instances made at run time.
            # (Until 2026-12-25 the grid size was used for every instance, which put any sprite not
            # as tall as the grid -- plateforme_3's 32x16 pieces -- grid - height pixels too low.)
            y = height - y_gamemaker - self.grid_size

            if obj_type:
                class_name_obj = self._get_object_class_name(obj_type)
                instance_code.append(
                    f"        inst_{i} = {class_name_obj}(self, {x}, {y})"
                )
                instance_code.append(f"        inst_{i}._set_gm_x({x})")
                instance_code.append(f"        inst_{i}._set_gm_y({y_gamemaker})")
                # The room entry's scale (the room editor's Scale X / Y), as the desktop reads it.
                for _axis in ('scale_x', 'scale_y'):
                    try:
                        _scale = float(instance.get(_axis, 1.0))
                    except (TypeError, ValueError):
                        _scale = 1.0
                    if _scale != 1.0:
                        instance_code.append(f"        inst_{i}.{_axis} = {_scale!r}")
                instance_code.append(f"        inst_{i}.xstart, inst_{i}.ystart = inst_{i}.x, inst_{i}.y")
                instance_code.append(f"        inst_{i}._update_position()   # the first frame draws it there too")
                # Room-entry flags an extension reads off its instances (INSTANCE_ATTRS,
                # e.g. micro:bit's is_microbit). Plain JSON scalars only -- repr() of a
                # bool/number/str is a safe Python literal.
                for _key in extension_instance_attrs():
                    _value = instance.get(_key)
                    if isinstance(_value, (bool, int, float, str)):
                        instance_code.append(f"        inst_{i}.{_key} = {_value!r}")
                instance_code.append(
                    f"        self.add_instance(inst_{i})"
                )

        instances_init = '\n'.join(instance_code) if instance_code else "        pass"

        # Get tiling properties
        tile_horizontal = room_data.get('tile_horizontal', False)
        tile_vertical = room_data.get('tile_vertical', False)

        # The room's static tile layer. This was ignored entirely before
        # 2026-08-17, which is why plateforme_2/3 exported with no tiles at
        # all (the only previous mention of "tiles" in this file was about
        # repeating a background IMAGE, a different feature).
        tiles_repr = self._tiles_repr(room_data)

        bg_layers = self._bg_layers(room_data)
        bg_layers_repr = repr(bg_layers)
        if bg_layers:
            bg_image = ''   # the layers replace the single image (desktop: _bg_layers_active)

        # Generate background image loading code (if background image is set).
        # Emitted as the body of _draw_bg_image(self) (8-space method indent) so
        # the same instructions can render into either the legacy canvas.before
        # context (non-views rooms) or the multi-view Fbo (views rooms).
        if bg_image:
            if tile_horizontal or tile_vertical:
                # Generate tiled background code
                bg_image_body = f'''\
        # Load and draw tiled background image
        Color(1, 1, 1, 1)  # Reset color to white for untinted textures
        bg_img = load_image('assets/images/{bg_filename}')
        if bg_img:
            # Tile the background
            tex = bg_img.texture
            tex_width = tex.width
            tex_height = tex.height
            tile_h = {tile_horizontal}
            tile_v = {tile_vertical}

            # Calculate how many tiles we need
            cols = int(self.room_width / tex_width) + 1 if tile_h else 1
            rows = int(self.room_height / tex_height) + 1 if tile_v else 1

            # Draw tiles
            for row in range(rows):
                for col in range(cols):
                    x = col * tex_width
                    y = row * tex_height
                    # Only draw if at least partially visible
                    if x < self.room_width and y < self.room_height:
                        Rectangle(texture=tex, pos=(x, y), size=(tex_width, tex_height))'''
            elif room_data.get('bg_stretch', True):
                bg_image_body = f'''\
        # Load and draw background image (stretched to fit)
        Color(1, 1, 1, 1)  # Reset color to white for untinted textures
        bg_img = load_image('assets/images/{bg_filename}')
        if bg_img:
            Rectangle(texture=bg_img.texture, pos=(0, 0), size=(self.room_width, self.room_height))'''
            else:
                # bg_stretch false: the picture at its own size from the room's top-left, as the
                # desktop (runtime/room.py) and HTML5 draw it. Kivy's y is up, so its bottom edge sits
                # one picture height below the top of the room.
                bg_image_body = f'''\
        # Load and draw background image (own size, top-left)
        Color(1, 1, 1, 1)  # Reset color to white for untinted textures
        bg_img = load_image('assets/images/{bg_filename}')
        if bg_img:
            tex = bg_img.texture
            Rectangle(texture=tex, pos=(0, self.room_height - tex.height), size=(tex.width, tex.height))'''
        else:
            bg_image_body = "        pass  # No background image"

        # Generate object class registry for dynamic instance creation
        registry_entries = ', '.join([
            f'"{obj}": {self._get_object_class_name(obj)}'
            for obj in sorted(object_imports)
        ])
        object_registry = f"_object_classes = {{{registry_entries}}}"

        code = '''#!/usr/bin/env python3
"""
Scene: {room_name}
Generated from PyGameMaker IDE
"""

from kivy.uix.widget import Widget
from kivy.graphics import Rectangle, Color, PushMatrix, PopMatrix
from kivy.graphics import Translate as TranslateInstr
from kivy.graphics import Fbo, ClearColor, ClearBuffers, InstructionGroup
from kivy.core.window import Window
from utils import load_image

try:
    from asset_paths import SPRITE_PATHS, BACKGROUND_PATHS
except ImportError:
    SPRITE_PATHS = {{}}
    BACKGROUND_PATHS = {{}}

# The room's static tile layer: (background_name, room_x, room_y, crop_x,
# crop_y, width, height), pre-sorted back-to-front. Room coordinates are
# GameMaker's (y down from the top-left); _draw_tiles flips them.
ROOM_TILES = {tiles_repr}

# The room's visible background layers (GameMaker's 8 slots, desktop
# GameRoom.bg_layers): (background_name, x, y, tile_h, tile_v, stretch,
# hspeed, vspeed, foreground), in slot order. When there are any they replace
# the single background image. x/y are GameMaker's (y down); flipped on draw.
ROOM_BG_LAYERS = {bg_layers_repr}

# Import object types
{import_lines}

# Object class registry for dynamic instance creation
{object_registry}


class {class_name}(Widget):
    """Game scene for {room_name}"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.room_width = {width}
        self.room_height = {height}
        self.room_name = "{room_name}"
        self.instances = []
        self.instances_to_destroy = []
        self._pending_creates = []

        # Room-level state the "Room" category actions mutate at runtime
        # (set_room_persistent / set_room_speed / set_background_color /
        # set_background). `persistent` decides whether GameApp reuses this
        # exact scene instance on a revisit instead of rebuilding fresh (see
        # GameApp._do_room_switch); `room_speed` calibrates per-step
        # hspeed/vspeed into real-world velocity (see
        # GameObject._process_movement), and GameApp schedules this scene's
        # update() room_speed times a second (main._step_interval), as the
        # desktop's clock ticks at room_speed. It starts from the project's
        # settings.room_speed, or from an earlier set_room_speed, which (as
        # on the desktop) holds for the rest of the game.
        self.persistent = {persistent}
        self.room_speed = {room_speed}
        try:
            from main import get_game_app as _get_app
            _override = getattr(_get_app(), 'room_speed_override', None)
            if _override:
                self.room_speed = float(_override)
        except Exception:
            pass
        # Pre-declared so set_background_color can target whichever one this
        # room actually built (non-views uses _bg_color_instr, a views room's
        # Fbo uses _fbo_clear) without an AttributeError on the other.
        self._bg_color_instr = None
        self._fbo_clear = None

        # set_background's dynamic background image. Kept in its own
        # InstructionGroup (added once below, after the room's authored/baked
        # background) so it can be rebuilt (image/tiling/scroll change) and
        # repositioned (behind/foreground) at runtime without touching the
        # baked drawing at all. A room's baked background (if any) keeps
        # rendering underneath — for the common stretched/opaque case this
        # dynamic one fully occludes it once set; an exotic tiled-with-gaps
        # or transparent baked background could show through, a documented
        # edge case rather than tearing up the baked path to prevent it.
        self.background_foreground = {foreground}
        self._bg_image_group = InstructionGroup()
        self._bg_group_in_after = False
        self._bg_fbo_behind_index = 0
        self._bg_texture = None
        self._bg_tile_h = False
        self._bg_tile_v = False
        self._bg_hspeed = 0.0
        self._bg_vspeed = 0.0
        self._bg_scroll_x = 0.0
        self._bg_scroll_y = 0.0
        self._bg_visible = False
        # Background layers (ROOM_BG_LAYERS): one group behind the instances,
        # one in front; redrawn only when a layer scrolls.
        self._bg_layers_group = InstructionGroup()
        self._fg_layers_group = InstructionGroup()
        self._bg_layer_scroll = [[0.0, 0.0] for _ in ROOM_BG_LAYERS]
        self._bg_layer_textures = {{}}
        self._bg_layers_scroll = any(l[6] or l[7] for l in ROOM_BG_LAYERS)

        # Camera / views (GameMaker-style large-level scrolling + multi-view).
        # view_x/view_y hold the live camera position in Kivy space (y-up).
        self.views_enabled = {views_enabled}
        self.views = {views_repr}
        self._cam_translate = None
        # Extensions may add per-scene state and an opaque overlay renderer
        # (e.g. the raycast 2.5D first-person view). _init_extensions is a
        # no-op unless an extension injects it (Stage C); _extension_hud_group
        # is the generic screen-space HUD group composited over any such overlay.
        self._extension_hud_group = None
        self._init_extensions()
        # Displayed surface: for a views room it's the game WINDOW (a slice of
        # the larger room); otherwise it's the room itself. The exporter sizes
        # the OS window / Android fit-scale to this via scene.display_width/height.
        self.window_width = {window_width}
        self.window_height = {window_height}
        if self.views_enabled:
            self.display_width, self.display_height = self.window_width, self.window_height
        else:
            self.display_width, self.display_height = self.room_width, self.room_height

        # Multi-view render target. The whole room is drawn ONCE into an Fbo
        # (offscreen texture); each visible view then blits its room region
        # (view_x/y/w/h) into its screen port with tex_coords. Two viewports
        # (e.g. main + minimap) can therefore show the same room at once —
        # impossible with a single scene transform. Non-views rooms keep the
        # original child-widget path completely untouched.
        self._fbo = None
        self._view_group = None
        if self.views_enabled:
            self._ensure_views_fbo()

        # Keyboard state tracking
        self.keys_pressed = {{}}

        # Draw background (child-widget path only; the views path drew it into
        # the Fbo above)
        if not self.views_enabled:
            self._draw_background()

        # Bind keyboard events (and the hover pointer: mouse_check's "Over object"
        # needs the pointer even when no button is down)
        Window.bind(on_keyboard=self.on_keyboard)
        Window.bind(on_key_up=self.on_keyboard_up)
        Window.bind(mouse_pos=self._on_mouse_pos)
        Window.bind(on_touch_up=self._on_window_touch_up)

        # Initialize room
        self.create_instances()

        # First camera placement + port blit so frame 0 is already correct.
        if self.views_enabled:
            self.update_views()
            self._render_views()

        # First extension-overlay frame (a create event may have enabled it
        # during create_instances), so frame 0 already shows it.
        self._render_extension_overlay()

    def _ensure_views_fbo(self):
        """Build the multi-view Fbo render target + view_group if they don't
        exist yet. Called from __init__ when views_enabled starts True, and
        from set_views_enabled (Tier: Kivy camera FBO build-time-only fix,
        docs/REMAINING_WORK_2026-08-15.md (deleted) Section B) so enabling views at
        runtime on a room that started WITHOUT them now retrofits the
        camera instead of silently doing nothing -- previously the Fbo was
        only ever built here, at construction, gated on the room's baked
        views_enabled config.
        """
        if self._fbo is not None:
            return
        self.display_width, self.display_height = self.window_width, self.window_height
        self.size = (self.display_width, self.display_height)
        self._fbo = Fbo(size=(self.room_width, self.room_height),
                        with_stencilbuffer=True)
        with self._fbo:
            self._fbo_clear = ClearColor({bg_r:.3f}, {bg_g:.3f}, {bg_b:.3f}, 1)
            ClearBuffers()
            self._draw_bg_image()
            self._fbo.add(self._bg_layers_group)
            # Captured dynamically (not a hardcoded index) so a room WITH
            # a baked background image (which adds its own instructions
            # above) still repositions _bg_image_group to the correct
            # "just behind instances" slot later, not a stale fixed one.
            self._bg_fbo_behind_index = len(self._fbo.children)
            self._fbo.add(self._bg_image_group)
            # After the background groups, before the instances: the desktop
            # engine's order is colour, image, tiles, instances.
            self._draw_tiles()
        self._fbo.add(self._fg_layers_group)   # stays last: over the instances
        self._rebuild_bg_layers()
        self.canvas.add(self._fbo)
        self._view_group = InstructionGroup()
        self.canvas.add(self._view_group)

    def _draw_background(self):
        """Draw the room background color + image under the camera transform.

        Non-views path only. PushMatrix + a Translate (updated each frame by
        update_views) open the camera in canvas.before; PopMatrix in
        canvas.after closes it. When views are disabled the Translate stays at
        (0, 0, 0), so rendering is identical to the pre-camera exporter.
        """
        with self.canvas.before:
            PushMatrix()
            self._cam_translate = TranslateInstr(0, 0, 0)
            # Background color: RGB = ({bg_r:.3f}, {bg_g:.3f}, {bg_b:.3f})
            self._bg_color_instr = Color({bg_r:.3f}, {bg_g:.3f}, {bg_b:.3f}, 1)
            self.bg_rect = Rectangle(pos=(0, 0), size=(self.room_width, self.room_height))
            self._draw_bg_image()
            self.canvas.before.add(self._bg_layers_group)
            self.canvas.before.add(self._bg_image_group)
            self._draw_tiles()
        # Foreground layers: after the instances (children), inside the camera.
        self.canvas.after.add(self._fg_layers_group)
        with self.canvas.after:
            PopMatrix()
        self._rebuild_bg_layers()

    def _draw_bg_image(self):
        """Draw the room background image (if any) into the active canvas/Fbo.

        Called inside a `with self.canvas.before:` (non-views) or `with self._fbo:`
        (views) block, so the instructions land in whichever is active.
        """
{bg_image_body}

    def _draw_tiles(self):
        """Draw the room's static tile layer.

        Each tile is a crop of a background image, and TWO independent y-flips
        are involved -- getting either wrong puts the art in the wrong place
        rather than failing:

        1. the tile's position in the ROOM is GameMaker's y-down from the
           top-left, so it flips against room_height (like every instance);
        2. the crop offset WITHIN the source image is measured from the image's
           top, while Kivy's `texture.get_region` measures from the bottom, so
           it flips against the texture's own height.

        Drawn after both the baked and the runtime (`set_background`)
        backgrounds, because that is the order the desktop engine uses:
        background colour, background image, tiles, then instances. Called
        inside the same `with` block as _draw_bg_image, so the instructions land
        in whichever canvas/Fbo is active.

        ROOM_TILES is already sorted back-to-front at export time.
        """
        if not ROOM_TILES:
            return

        regions = {{}}
        Color(1, 1, 1, 1)  # untinted, like the background
        for name, room_x, room_y, crop_x, crop_y, tile_w, tile_h in ROOM_TILES:
            key = (name, crop_x, crop_y, tile_w, tile_h)
            region = regions.get(key)
            if region is None:
                path = BACKGROUND_PATHS.get(name, '')
                image = load_image(path) if path else None
                if image is None:
                    continue  # missing background: skip, don't crash the game
                texture = image.texture
                region = texture.get_region(crop_x,
                                           texture.height - crop_y - tile_h,
                                           tile_w, tile_h)
                regions[key] = region
            Rectangle(texture=region,
                      pos=(room_x, self.room_height - room_y - tile_h),
                      size=(tile_w, tile_h))

    def _render_views(self):
        """Blit each visible view's room region into its screen port.

        The Fbo texture holds the whole room; for each visible view we draw one
        textured Rectangle at the port (port_x/y/w/h), sampling the room region
        (view_x/y/w/h) via normalized tex_coords. A minimap is just a view whose
        view_w/h span the whole room drawn into a small port. No-op when views
        are disabled.
        """
        if not self.views_enabled or self._fbo is None:
            return
        tex = self._fbo.texture
        rw = float(self.room_width) or 1.0
        rh = float(self.room_height) or 1.0
        self._view_group.clear()
        self._view_group.add(Color(1, 1, 1, 1))
        for view in self.views:
            if not view.get('visible'):
                continue
            vx, vy = float(view['view_x']), float(view['view_y'])
            vw, vh = float(view['view_w']), float(view['view_h'])
            u0, u1 = vx / rw, (vx + vw) / rw
            v0, v1 = vy / rh, (vy + vh) / rh
            tc = (u0, v0, u1, v0, u1, v1, u0, v1)
            self._view_group.add(Rectangle(
                texture=tex,
                pos=(int(view.get('port_x', 0)), int(view.get('port_y', 0))),
                size=(int(view['port_w']), int(view['port_h'])),
                tex_coords=tc))

    def set_views_enabled(self, flag):
        """Runtime enable_views action. Flips the flag; if the room started
        WITHOUT views the Fbo/view_group don't exist yet -- _ensure_views_fbo
        lazily builds them (docs/REMAINING_WORK_2026-08-15.md (deleted) Section B),
        so this now retrofits the camera instead of leaving it dark."""
        self.views_enabled = bool(flag)
        if self.views_enabled and self._fbo is None:
            self._ensure_views_fbo()
            self.update_views()
            self._render_views()

    def apply_set_view(self, index, updates):
        """Runtime set_view action: patch view `index`'s fields and re-blit.
        Reconfiguring a view (follow target, borders, region, port) works live
        when views are enabled; unknown/out-of-range indices are ignored."""
        if 0 <= index < len(self.views):
            self.views[index].update(updates)
            self._render_views()

    def set_room_speed(self, fps):
        """Runtime set_room_speed action. See __init__'s room_speed comment:
        the game now steps this many times a second, in every room for the
        rest of the game, as on the desktop (GameRunner.fps)."""
        try:
            fps = int(fps)
        except (TypeError, ValueError):
            fps = 60
        self.room_speed = max(1, min(240, fps))
        try:
            from main import get_game_app
            from kivy.clock import Clock
            app = get_game_app()
            if app is not None:
                app.room_speed_override = self.room_speed
                if getattr(app, 'scene', None) is self and getattr(app, 'update_event', None):
                    app.update_event.cancel()
                    app.update_event = Clock.schedule_interval(self.update, 1.0 / self.room_speed)
        except Exception:
            pass

    def set_background_color(self, rgb, show=True):
        """Runtime set_background_color action. `show=False` fills black
        instead of leaving the previous color (this canvas redraws every
        frame, so skipping the fill would smear the prior frame) — mirrors
        the desktop runtime's show_background_color fallback."""
        self.background_color = rgb
        self.show_background_color = bool(show)
        r, g, b = rgb if self.show_background_color else (0.0, 0.0, 0.0)
        if self._bg_color_instr is not None:
            self._bg_color_instr.rgb = (r, g, b)
        if self._fbo_clear is not None:
            self._fbo_clear.rgb = (r, g, b)

    def set_background(self, path, visible, foreground, tiled_h, tiled_v, hspeed, vspeed):
        """Runtime set_background action. See __init__'s _bg_image_group
        comment for why this draws through its own group rather than
        touching the room's baked background."""
        self._bg_visible = bool(visible)
        self.background_foreground = bool(foreground)
        self._bg_tile_h = bool(tiled_h)
        self._bg_tile_v = bool(tiled_v)
        try:
            self._bg_hspeed = float(hspeed)
        except (TypeError, ValueError):
            self._bg_hspeed = 0.0
        try:
            self._bg_vspeed = float(vspeed)
        except (TypeError, ValueError):
            self._bg_vspeed = 0.0

        if self._bg_visible and path:
            img = load_image(path)
            self._bg_texture = img.texture if img else None
        elif not self._bg_visible:
            self._bg_texture = None

        self._reposition_bg_image_group()
        self._rebuild_bg_image_group()

    def _reposition_bg_image_group(self):
        """Move _bg_image_group behind/in-front-of instances to match
        background_foreground. A no-op when already in the right place, so
        this is safe to call every set_background regardless of whether
        foreground actually changed."""
        want_after = self.background_foreground
        if want_after == self._bg_group_in_after:
            return
        if self.views_enabled and self._fbo is not None:
            self._fbo.remove(self._bg_image_group)
            if want_after:
                self._fbo.add(self._bg_image_group)  # append = drawn last = on top
            else:
                # The slot captured at construction, right after the Clear
                # instructions and any baked background image — see
                # __init__'s _bg_fbo_behind_index comment.
                self._fbo.insert(self._bg_fbo_behind_index, self._bg_image_group)
        else:
            if want_after:
                self.canvas.before.remove(self._bg_image_group)
                self.canvas.after.add(self._bg_image_group)
            else:
                self.canvas.after.remove(self._bg_image_group)
                self.canvas.before.add(self._bg_image_group)
        self._bg_group_in_after = want_after

    def _rebuild_bg_image_group(self):
        """Repopulate _bg_image_group from the current texture/tiling/scroll
        state. Tiling math mirrors the desktop runtime's
        GameRoom._render_legacy_background (start/step per axis, wrap via
        scroll offset)."""
        self._bg_image_group.clear()
        if not self._bg_visible or self._bg_texture is None:
            return
        tex = self._bg_texture
        tw, th = tex.size
        do_tile_h = self._bg_tile_h or self._bg_hspeed != 0.0
        do_tile_v = self._bg_tile_v or self._bg_vspeed != 0.0
        self._bg_image_group.add(Color(1, 1, 1, 1))
        if do_tile_h or do_tile_v:
            ox = int(self._bg_scroll_x) if do_tile_h else 0
            oy = int(self._bg_scroll_y) if do_tile_v else 0
            start_x = ox - tw if do_tile_h else 0
            start_y = oy - th if do_tile_v else 0
            step_x = tw if do_tile_h else self.room_width
            step_y = th if do_tile_v else self.room_height
            x = start_x
            while x < self.room_width:
                y = start_y
                while y < self.room_height:
                    self._bg_image_group.add(
                        Rectangle(texture=tex, pos=(x, y), size=(tw, th)))
                    y += step_y
                x += step_x
        else:
            self._bg_image_group.add(Rectangle(
                texture=tex, pos=(0, 0), size=(self.room_width, self.room_height)))

    def _bg_layer_texture(self, name):
        if name not in self._bg_layer_textures:
            path = BACKGROUND_PATHS.get(name, '')
            image = load_image(path) if path else None
            self._bg_layer_textures[name] = image.texture if image else None
        return self._bg_layer_textures[name]

    def _rebuild_bg_layers(self):
        """Redraw the background layers into their two groups. Mirrors the
        desktop runtime's GameRoom._render_bg_layers in GameMaker coordinates
        (y down), flipping each picture against room_height at the end: a
        tiled or scrolling layer starts one picture before its offset so a
        partial tile covers the edge; otherwise it is drawn once at (x, y),
        stretched to the room if asked."""
        self._bg_layers_group.clear()
        self._fg_layers_group.clear()
        rw, rh = self.room_width, self.room_height
        for i, (name, lx, ly, tile_h, tile_v, stretch, hspeed, vspeed, fg) in enumerate(ROOM_BG_LAYERS):
            tex = self._bg_layer_texture(name)
            if tex is None:
                continue
            group = self._fg_layers_group if fg else self._bg_layers_group
            group.add(Color(1, 1, 1, 1))
            iw, ih = tex.size
            do_tile_h = tile_h or hspeed != 0
            do_tile_v = tile_v or vspeed != 0
            if do_tile_h or do_tile_v:
                scroll = self._bg_layer_scroll[i]
                # Wrap to [0, iw)/[0, ih) before stepping one tile back so
                # the start lands in (-iw, 0]/(-ih, 0] -- an x/y offset >=
                # the tile's own size would otherwise start the first tile
                # inside the room, leaving an uncovered strip at the edge.
                ox = (int(scroll[0]) + lx) % iw if do_tile_h else lx
                oy = (int(scroll[1]) + ly) % ih if do_tile_v else ly
                x = ox - iw if do_tile_h else lx
                step_x = iw if do_tile_h else rw
                step_y = ih if do_tile_v else rh
                while x < rw:
                    y = oy - ih if do_tile_v else ly
                    while y < rh:
                        group.add(Rectangle(texture=tex, pos=(x, rh - y - ih), size=(iw, ih)))
                        y += step_y
                    x += step_x
            elif stretch:
                group.add(Rectangle(texture=tex, pos=(lx, rh - ly - rh), size=(rw, rh)))
            else:
                group.add(Rectangle(texture=tex, pos=(lx, rh - ly - ih), size=(iw, ih)))

    def _advance_bg_layer_scroll(self, dt):
        """One step of each scrolling layer, scaled by room_speed like
        _advance_bg_scroll below."""
        if not self._bg_layers_scroll:
            return
        speed_factor = dt * self.room_speed if dt > 0 else 1.0
        for i, layer in enumerate(ROOM_BG_LAYERS):
            hspeed, vspeed = layer[6], layer[7]
            tex = self._bg_layer_texture(layer[0])
            if (not hspeed and not vspeed) or tex is None:
                continue
            iw, ih = tex.size
            scroll = self._bg_layer_scroll[i]
            scroll[0] = (scroll[0] + hspeed * speed_factor) % max(1, iw)
            scroll[1] = (scroll[1] + vspeed * speed_factor) % max(1, ih)
        self._rebuild_bg_layers()

    def _advance_bg_scroll(self, dt):
        """Advance the dynamic background's scroll offset one tick, scaled
        by room_speed like GameObject._process_movement — so a faster
        room_speed scrolls the background faster too, matching the desktop
        runtime's per-step model."""
        if self._bg_hspeed == 0.0 and self._bg_vspeed == 0.0:
            return
        if self._bg_texture is None:
            return
        speed_factor = dt * self.room_speed if dt > 0 else 1.0
        tw, th = self._bg_texture.size
        self._bg_scroll_x = (self._bg_scroll_x + self._bg_hspeed * speed_factor) % max(1, tw)
        self._bg_scroll_y = (self._bg_scroll_y + self._bg_vspeed * speed_factor) % max(1, th)
        self._rebuild_bg_image_group()

    # Extension hooks. An extension's SCENE_CODE (injected at the marker below) adds
    # methods named _ext_<hook>__<extension> -- hooks: init, overlay, update, touch_down,
    # touch_up, touch_move, key_down, key_up -- and the dispatchers here call every one, in
    # name order. (They used to be plain overrides of one shared name, so with two extensions
    # enabled the last one injected silently won: Block World's renderer never ran next to the
    # raycast one.) A touch hook returning True swallows the touch; the first overlay that
    # returns True claims the frame; key hooks never swallow.
    def _ext_handlers(self, hook):
        cache = self.__dict__.setdefault('_ext_handler_cache', dict())
        found = cache.get(hook)
        if found is None:
            prefix = '_ext_' + hook + '__'
            found = cache[hook] = [getattr(self, n) for n in sorted(dir(type(self)))
                                   if n.startswith(prefix)]
        return found

    def _init_extensions(self):
        for fn in self._ext_handlers('init'):
            fn()

    def _render_extension_overlay(self):
        for fn in self._ext_handlers('overlay'):
            if fn():
                return True
        return False

    def _update_extensions(self, dt):
        for fn in self._ext_handlers('update'):
            fn(dt)

    def _extension_touch_down(self, touch, mx, my, button):
        for fn in self._ext_handlers('touch_down'):
            if fn(touch, mx, my, button):
                return True
        return False

    def _extension_touch_up(self, touch, mx, my, button):
        for fn in self._ext_handlers('touch_up'):
            if fn(touch, mx, my, button):
                return True
        return False

    def _extension_touch_move(self, touch, mx, my):
        for fn in self._ext_handlers('touch_move'):
            if fn(touch, mx, my):
                return True
        return False

    def _extension_key_down(self, key):
        for fn in self._ext_handlers('key_down'):
            fn(key)

    def _extension_key_up(self, key):
        for fn in self._ext_handlers('key_up'):
            fn(key)

    # __PYGM_EXTENSION_SCENE_CODE__

    def _collision_names(self, instance):
        """The names a collision event can target this instance by: its class's
        snake_case name (the old rule), then its object's parent chain."""
        names = [self._class_name_to_snake_case(instance.__class__.__name__)]
        for _name in getattr(instance, 'object_ancestry', ()):
            if _name not in names:
                names.append(_name)
        return names

    def _class_name_to_snake_case(self, name):
        """Convert PascalCase class name to snake_case for collision events"""
        # ObjWall -> obj_wall, ObjPlayer -> obj_player
        import re
        # Insert underscore before uppercase letters (except first)
        s1 = re.sub('(.)([A-Z][a-z]+)', r'\\1_\\2', name)
        # Insert underscore before uppercase letters preceded by lowercase
        return re.sub('([a-z0-9])([A-Z])', r'\\1_\\2', s1).lower()

    def create_instances(self):
        """Create all instances in the room"""
{instances_init}
        # Call on_create for all room-placed instances after they are all added.
        # The picture follows at once: a Create event that moves the instance (treasure's
        # bonus jumps off-screen) otherwise showed it at its room spot for the first frame.
        for inst in self.instances:
            if hasattr(inst, 'on_create'):
                inst.on_create()
                if hasattr(inst, '_update_position'):
                    inst._update_position()

    def _fire_instance_event(self, name):
        """Run the `name` event (game_start, room_start, room_end) of every live instance in the
        room, in room order, as the desktop's trigger_*_event; the picture follows any move."""
        for inst in list(self.instances):
            if getattr(inst, '_destroyed', False):
                continue
            handler = getattr(inst, 'on_' + name, None)
            if handler is not None:
                handler()
                if hasattr(inst, '_update_position'):
                    inst._update_position()

    def add_instance(self, instance):
        """Add an instance to the room.

        Views rooms render every instance into the Fbo (so the per-view blits
        pick them up), so the instance's canvas is attached to the Fbo rather
        than added as a child widget. Non-views rooms use the child-widget path.
        """
        self.instances.append(instance)
        depth = getattr(instance, 'depth', 0)
        if self.views_enabled and self._fbo is not None:
            # Fbo children render in ADD order: first added is drawn first
            # (furthest back). GameMaker wants highest depth first, so insert
            # after every already-added instance with a greater depth.
            idx = sum(1 for inst in self.instances
                      if inst is not instance and getattr(inst, 'depth', 0) > depth)
            try:
                self._fbo.insert(idx, instance.canvas)
            except Exception:
                self._fbo.add(instance.canvas)   # older Kivy: no insert()
        else:
            # Kivy draws `children` in REVERSE: children[0] is drawn LAST, i.e.
            # on top. GameMaker wants the LOWEST depth in front, so keep
            # `children` sorted ASCENDING by depth and insert at the first
            # child whose depth is >= ours. Equal depths: the newer instance
            # lands in front of older ones, matching the desktop runtime's
            # stable descending sort.
            idx = len(self.children)
            for i, child in enumerate(self.children):
                if getattr(child, 'depth', 0) >= depth:
                    idx = i
                    break
            self.add_widget(instance, index=idx)

    def remove_instance(self, instance):
        """Remove an instance from the room"""
        if instance in self.instances:
            self.instances.remove(instance)
            if self.views_enabled and self._fbo is not None:
                self._fbo.remove(instance.canvas)
            elif instance in self.children:
                self.remove_widget(instance)

    def count_instances(self, class_name):
        """Count active instances of a given object type"""
        # Convert snake_case name to PascalCase for class name matching
        # e.g., 'obj_box' -> 'ObjBox', 'obj_box_store' -> 'ObjBoxStore'
        pascal_name = ''.join(part.capitalize() for part in class_name.split('_')) if '_' in class_name else class_name
        count = 0
        for inst in self.instances:
            # Skip instances pending destruction
            if inst in self.instances_to_destroy:
                continue
            inst_class = inst.__class__.__name__
            inst_obj = getattr(inst, 'object_name', '')
            if inst_class == class_name or inst_class == pascal_name or inst_obj == class_name:
                if not getattr(inst, '_destroyed', False):
                    count += 1
        return count

    def create_instance(self, class_name, x, y):
        """Create a new instance of the given object type at (x, y)"""
        # Look up the class by name from the global object registry
        obj_class = _object_classes.get(class_name)
        if obj_class:
            instance = obj_class(self, x, y)
            self.add_instance(instance)
            # Defer on_create until after collision cleanup so that
            # destroy_instance actions complete before the new instance
            # checks instance counts in its create event
            self._pending_creates.append(instance)
            return instance
        return None

    def _find_view_target(self, name):
        """First live instance of object `name` (snake_case or PascalCase)."""
        if not name:
            return None
        pascal = ''.join(p.capitalize() for p in name.split('_')) if '_' in name else name
        for inst in self.instances:
            if inst in self.instances_to_destroy:
                continue
            cls = inst.__class__.__name__
            if cls == name or cls == pascal or getattr(inst, 'object_name', '') == name:
                return inst
        return None

    def update_views(self):
        """GameMaker-style camera follow + clamp for EVERY visible view, in
        Kivy's y-up space (mirrors runtime/game_runner.update_views). Each view
        with a follow target does border-based follow with an optional per-axis
        speed limit, clamped to room bounds; views without a follow target keep
        their configured position (e.g. a fixed minimap). _render_views then
        blits each view's region into its port.
        """
        if not self.views_enabled:
            return
        for view in self.views:
            if not view.get('visible') or not view.get('follow'):
                continue
            target = self._find_view_target(view['follow'])
            if target is None:
                continue

            vw = int(view['view_w'])
            vh = int(view['view_h'])
            hb = int(view['hborder'])
            vb = int(view['vborder'])
            old_x = int(view['view_x'])
            old_y = int(view['view_y'])
            new_x, new_y = old_x, old_y
            # The point the desktop follows is the target's x/y -- its sprite's ORIGIN -- mirrored
            # into this y-up space (room_height - the author's y). It used to be the picture's
            # bottom-left corner: off by the origin across, and by the sprite's height down.
            gm_x, gm_y = getattr(target, '_gm_x', None), getattr(target, '_gm_y', None)
            if gm_x is not None and gm_y is not None:
                tx = float(gm_x())
                ty = float(self.room_height - gm_y())
            else:
                tx = float(target.x)
                ty = float(target.y)

            # Horizontal border follow
            if tx < old_x + hb:
                new_x = int(tx - hb)
            elif tx > old_x + vw - hb:
                new_x = int(tx - vw + hb)
            # Vertical border follow
            if ty < old_y + vb:
                new_y = int(ty - vb)
            elif ty > old_y + vh - vb:
                new_y = int(ty - vh + vb)

            # Per-axis speed limit (-1 == unlimited)
            hsp = int(view.get('hspeed', -1))
            vsp = int(view.get('vspeed', -1))
            if hsp >= 0:
                dx = new_x - old_x
                if dx > hsp:
                    new_x = old_x + hsp
                elif dx < -hsp:
                    new_x = old_x - hsp
            if vsp >= 0:
                dy = new_y - old_y
                if dy > vsp:
                    new_y = old_y + vsp
                elif dy < -vsp:
                    new_y = old_y - vsp

            # Clamp to room bounds (if the view is smaller than the room)
            new_x = max(0, min(new_x, self.room_width - vw)) if vw < self.room_width else 0
            new_y = max(0, min(new_y, self.room_height - vh)) if vh < self.room_height else 0

            view['view_x'] = new_x
            view['view_y'] = new_y

    def update(self, dt):
        """Main game loop update - GAMEMAKER 7.0 EVENT ORDER"""
        try:
            self._update_impl(dt)
        except Exception as exc:
            import traceback
            print(f"[ERROR] update: {{exc}}")
            traceback.print_exc()

    def _update_impl(self, dt):
        """Internal update (separated for error handling)"""
        # GAMEMAKER 7.0 EVENT EXECUTION ORDER:
        # 1. Begin Step events
        # 2. Alarm events
        # 3. Keyboard, Key press, Key release (handled by Kivy elsewhere)
        # 4. Mouse events (handled by Kivy elsewhere)
        # 5. Normal Step events
        # 6. (Instances move to new positions)
        # 7. Collision events
        # 8. End Step events
        # 9. Draw events (handled by Kivy rendering)

        # Advance the dynamic background's scroll (set_background's
        # hspeed/vspeed) — a no-op unless both are zero or no background is
        # currently set.
        self._advance_bg_scroll(dt)
        self._advance_bg_layer_scroll(dt)

        # Snapshot the instance list so that room switches or instance
        # creation/destruction during callbacks don't mutate the list
        # while we iterate it.
        _live = list(self.instances)

        # 1. BEGIN STEP EVENTS (an instance one creates runs its Create event right after,
        # as on the desktop)
        for instance in _live:
            if hasattr(instance, 'on_begin_step'):
                instance.on_begin_step(dt)
                self._run_pending_creates()

        # 2. ALARM EVENTS (process countdown timers)
        for instance in _live:
            if hasattr(instance, '_process_alarms'):
                instance._process_alarms()

        # 3. KEYBOARD EVENTS
        # Check for "nokey" event - triggers when no keys are pressed
        if not self.keys_pressed:
            for instance in _live:
                if hasattr(instance, 'on_nokey'):
                    instance.on_nokey()
        else:
            # GameMaker's `keyboard` event fires EVERY FRAME while the key is
            # held (runtime/game_runner.py's _process_held_keys), so held keys
            # are dispatched here rather than from Window's on_key_down --
            # which fires once per press plus the OS auto-repeat, giving
            # stuttering movement instead of continuous motion.
            #
            # Objects whose keyboard events drive GRID movement have no
            # on_keyboard_held at all: their codegen emits an on_update that
            # polls keys_pressed itself, which is also what provides the
            # grid-move guard _process_held_keys applies on the desktop.
            _held = list(self.keys_pressed)
            for instance in _live:
                handler = getattr(instance, 'on_keyboard_held', None)
                if handler is not None:
                    for _key in _held:
                        handler(_key)
                anykey = getattr(instance, 'on_keyboard_anykey', None)
                if anykey is not None:
                    anykey()

        # 3c. MOUSE per-step events (held buttons, enter/leave, hover, no
        # button), like the desktop's _process_mouse_step.
        self._process_mouse_step(_live)

        # 3d. PARTICLES & TIMELINE (Tier 5.1/5.3) -- runs every frame
        # regardless of step-event authoring, mirroring GameInstance.
        # update_particle_system/update_timeline in runtime/game_runner.py.
        for instance in _live:
            if hasattr(instance, 'update_particle_system'):
                instance.update_particle_system()
                instance.update_timeline()
                instance.render_particles()

        # 4. NORMAL STEP EVENTS
        for instance in _live:
            if hasattr(instance, 'on_update'):
                instance.on_update(dt)
                self._run_pending_creates()

        # 4b. MOVEMENT walks every live instance, those made this step included (their Create
        # events have run: each Begin Step, alarm and Step handler is followed by
        # _run_pending_creates, and every object has a Step handler). The desktop's movement pass
        # walks the live list too, so a plane made by an alarm moves on that step.
        _live = list(self.instances)

        # 5. MOVEMENT - instances move to new positions
        for instance in _live:
            if hasattr(instance, '_process_movement'):
                instance._process_movement(dt)

        # 6. COLLISION EVENTS
        # PERFORMANCE FIX: OPTIMIZED O(n^2/2) collision detection
        # Check each pair of objects only ONCE instead of twice
        # Track which types each instance is colliding with (for negated collision events)
        colliding_with = {{}}  # instance id -> set of snake_case class names
        _live = list(self.instances)
        num_instances = len(_live)
        for i in range(num_instances):
            instance = _live[i]

            # Only check against instances we haven't checked yet (j > i)
            # This prevents checking A->B and then B->A (duplicate work)
            for j in range(i + 1, num_instances):
                other = _live[j]

                # Check collision between instance and other
                if instance.check_collision(other) and instance._precise_overlap(other):
                    instance._collision_other = other
                    other._collision_other = instance

                    # Each side's names: its own, then its parent chain, so a
                    # "collision with obj_brique" event fires for a child of
                    # obj_brique too, and only the MOST specific matching handler
                    # runs -- the desktop's rule (runtime/collision.py).
                    other_names = self._collision_names(other)
                    instance_names = self._collision_names(instance)
                    colliding_with.setdefault(id(instance), set()).update(other_names)
                    colliding_with.setdefault(id(other), set()).update(instance_names)

                    # Call collision event on BOTH objects (reciprocal events)
                    for _name in other_names:
                        instance_event = "on_collision_" + _name
                        if hasattr(instance, instance_event):
                            getattr(instance, instance_event)(other)
                            break

                    # Also notify the other object
                    for _name in instance_names:
                        other_event = "on_collision_" + _name
                        if hasattr(other, other_event):
                            getattr(other, other_event)(instance)
                            break

        # 6b. NEGATED COLLISION EVENTS
        # Fire on_not_collision_* events when an instance is NOT colliding with a target type
        # Skip instances created during this frame since they weren't part of
        # positive collision detection and would falsely trigger
        pending_ids = set(id(inst) for inst in self._pending_creates)
        for instance in _live:
            if id(instance) in pending_ids:
                continue
            for attr_name in dir(instance):
                if attr_name.startswith('on_not_collision_'):
                    target_type = attr_name.replace('on_not_collision_', '')
                    instance_collisions = colliding_with.get(id(instance), set())
                    if target_type not in instance_collisions:
                        getattr(instance, attr_name)()

        # 6b1. INTERSECT BOUNDARY - on the step an instance's picture starts crossing a room edge,
        # once per crossing (not again until it has been wholly inside or wholly outside), as the
        # desktop's check_intersect_boundary_events, just before Outside Room
        # (docs/FOLLOWUPS_2026-12-26_PLAN.md B0). The picture's box is Outside Room's below.
        for instance in _live:
            handler = getattr(instance, 'on_intersect_boundary', None)
            if handler is None or instance in self.instances_to_destroy:
                continue
            w, h = instance.size
            left = instance.x
            top = self.room_height - instance.y - h         # the picture's top, y down
            inside = left >= 0 and top >= 0 and left + w <= self.room_width and top + h <= self.room_height
            outside = left + w < 0 or left > self.room_width or top + h < 0 or top > self.room_height
            crossing = not inside and not outside
            was_crossing = getattr(instance, '_crossing_boundary', False)
            instance._crossing_boundary = crossing
            if crossing and not was_crossing:
                handler()

        # 6b2. OUTSIDE ROOM - every step an instance's picture is wholly outside the room, as the
        # desktop's check_outside_room_events (after the collision passes). The scene never fired
        # it before 2026-12-25: a bullet or a falling star that left the room was never destroyed
        # or wrapped on Android/iOS (sky_strike_1, treasure, tutorials 2, 9 and 15).
        for instance in _live:
            handler = getattr(instance, 'on_outside_room', None)
            if handler is None or instance in self.instances_to_destroy:
                continue
            w, h = instance.size
            left = instance.x
            top = self.room_height - instance.y - h         # the picture's top, y down
            if left + w < 0 or left > self.room_width or top + h < 0 or top > self.room_height:
                handler()

        # 6c. EXTENSION FRAME UPDATE - after collision, before end step (the
        # desktop's after_collision hook; e.g. the micro:bit boards step here).
        self._update_extensions(dt)

        # 7. END STEP EVENTS
        for instance in _live:
            if hasattr(instance, 'on_end_step'):
                instance.on_end_step(dt)

        # 7b. SOUND QUEUE DRAIN - plays anything execute_code queued via
        # self._sound_queue.append(...) this frame (create/step/mouse/
        # collision/keyboard, not just draw), unconditionally so it works
        # for objects with no draw event too.
        for instance in _live:
            instance._drain_sound_queue()

        # 7b2. PICTURE SYNC - an instance moved without speed (Set Variable x, Jump to position,
        # a snap, a teleport) used to keep drawing at its old place until it next moved under
        # its own speed, the only path that called _update_position. The desktop draws every
        # instance where it is at the end of the step.
        for instance in _live:
            rect = getattr(instance, 'rect', None)
            if rect is not None and tuple(rect.pos) != instance._rect_pos():
                instance._update_position()

        # 7c. CAMERA - follow/clamp every visible view, then re-blit each view's
        # room region into its screen port (the Fbo already holds the room).
        self.update_views()
        self._render_views()

        # 7d. EXTENSION OVERLAY - an extension (e.g. the raycast 2.5D view) may
        # draw an opaque first-person overlay over the top-down widgets. The
        # return value gates the screen-space HUD compositing in step 8.
        _overlay_on = self._render_extension_overlay()

        # 8. DRAW EVENTS - sprites render via each widget's canvas; the
        # GameMaker draw event renders through the per-instance draw queue
        # (room coordinates, y-down — see GameObject._render_draw_queue)
        #
        # Depth order: higher depth draws FIRST (further back), so a lower
        # depth ends up in front — descending, matching the desktop runtime
        # and engine.js. Until 2026-07-20 this ran in instance-creation order
        # (the exporter ignored `depth` entirely).
        #
        # Visibility: GameMaker does not run an invisible instance's draw
        # event at all. The desktop runtime gets this from render()'s early
        # return; this loop used to run it regardless.
        #
        # Extension overlay: the overlay above (e.g. the raycast view) is OPAQUE
        # and lives on the scene's canvas.after, which paints over every child
        # widget — so a HUD rendered through the per-instance _dq_group (a child
        # widget's canvas) would be invisible. When an overlay drew, the draw
        # queue is instead rendered into a scene-level group added AFTER the
        # overlay, and flipped against the WINDOW height rather than the room
        # height, because a HUD is screen-space. See docs/RAYCAST_HUD_PLAN.md (deleted).
        _hud = None
        if _overlay_on:
            if getattr(self, '_extension_hud_group', None) is None:
                self._extension_hud_group = InstructionGroup()
                # Added after the overlay group, so it paints on top of the
                # opaque first-person frame.
                self.canvas.after.add(self._extension_hud_group)
            _hud = self._extension_hud_group
            _hud.clear()
        elif getattr(self, '_extension_hud_group', None) is not None:
            self._extension_hud_group.clear()

        for instance in sorted(_live, key=lambda i: getattr(i, 'depth', 0), reverse=True):
            if getattr(instance, 'visible', True) and hasattr(instance, 'on_draw'):
                instance._draw_queue = []
                instance.on_draw(dt)
                if _hud is not None:
                    for cmd in instance._draw_queue:
                        try:
                            instance._dq_render_cmd(_hud, cmd,
                                                    float(self.display_height))
                        except Exception as exc:
                            print(f"[ERROR] extension HUD {{cmd.get('type')}}: {{exc}}")
                    instance._draw_queue = []
                else:
                    instance._render_draw_queue()

        # 9. CLEANUP - Remove destroyed instances
        if self.instances_to_destroy:
            # "Stay destroyed" opt-in (remember_destroyed, L17,
            # docs/FULL_AUDIT_2026-09-07.md): this scene lives in its own
            # module (scenes/<room>.py), so it reaches the app instance
            # the same way every other app-level access here does -- a
            # local import from main, not a bare module-level name.
            from main import get_game_app
            _app = get_game_app()
            for instance in self.instances_to_destroy:
                # Record this instance's identity on the app so a later
                # rebuild of this room (a restart, or a non-persistent
                # revisit) skips respawning it. Mirrors the desktop
                # runtime's GameRunner._remember_destroyed_instance.
                if getattr(instance, 'remember_destroyed', False) and _app is not None:
                    _app._destroyed_memory.setdefault(self.room_name, set()).add(
                        (instance.object_name, instance.xstart, instance.ystart))
                self.remove_instance(instance)
            self.instances_to_destroy.clear()

        # 10. DEFERRED CREATE EVENTS - Fire on_create for dynamically created instances
        # This runs after cleanup so that destroyed instances are gone when
        # the new instance checks instance counts (e.g., win conditions)
        self._run_pending_creates()

    def _run_pending_creates(self):
        """Fire on_create for instances created since the last call (create_instance defers it)."""
        while self._pending_creates:
            pending = list(self._pending_creates)
            self._pending_creates.clear()
            for instance in pending:
                if hasattr(instance, 'on_create') and not getattr(instance, '_destroyed', False):
                    instance.on_create()
                    if hasattr(instance, '_update_position'):
                        instance._update_position()   # drawn where its Create event put it

    def destroy_instance(self, instance):
        """Mark instance for destruction"""
        if instance not in self.instances_to_destroy:
            self.instances_to_destroy.append(instance)

    def on_keyboard(self, window, key, scancode, codepoint, modifier):
        """Handle a key going down: record it, and fire one-shot press events.

        Only `keyboard_press` handlers run here. Held `keyboard` events fire
        once per frame from update() instead, because that is what GameMaker
        does -- see the keyboard section there.
        """
        # Ignore if this scene is no longer the active one (after room switch)
        from main import get_game_app
        _app = get_game_app()
        if _app and _app.scene is not self:
            return False
        try:
            self.keys_pressed[key] = True
            for instance in list(self.instances):
                if hasattr(instance, 'on_keyboard'):
                    instance.on_keyboard(key, scancode, codepoint, modifier)
            self._extension_key_down(key)
        except Exception as exc:
            print(f"[ERROR] on_keyboard: {{exc}}")
        return False

    def on_keyboard_up(self, window, key, scancode):
        """Handle keyboard release events"""
        from main import get_game_app
        _app = get_game_app()
        if _app and _app.scene is not self:
            return False
        try:
            if key in self.keys_pressed:
                del self.keys_pressed[key]
            for instance in list(self.instances):
                if hasattr(instance, 'on_keyboard_up'):
                    instance.on_keyboard_up(key, scancode)
            self._extension_key_up(key)
        except Exception as exc:
            print(f"[ERROR] on_keyboard_up: {{exc}}")
        return False

    def _touch_to_room(self, touch):
        """Convert a window touch position to room coordinates (y-down).

        On Android the scene sits inside a canvas-scaled container whose
        transform does NOT apply to touch coordinates, so it is inverted
        here. On desktop the scene fills the (possibly DPI-adjusted)
        window, so window coords are rescaled to room coords.
        """
        from main import get_game_app
        _app = get_game_app()
        x, y = touch.x, touch.y
        if _app is not None and getattr(_app, '_ctr_scale', None) is not None:
            sc = _app._ctr_scale.x or 1.0
            x = (x - _app._ctr_translate.x) / sc
            y = (y - _app._ctr_translate.y) / sc
        elif Window.width and Window.height:
            # display_width == room_width for a non-views room, so this is
            # unchanged there; for a views room it maps into window pixels.
            x = x * self.display_width / float(Window.width)
            y = y * self.display_height / float(Window.height)
        if self.views_enabled and self.views:
            # Displayed pixels are relative to the main view (view 0) port; add
            # its room-space camera origin. (Touch through a secondary port /
            # minimap is not resolved — main view only.)
            v0 = self.views[0]
            x = float(v0['view_x']) + (x - int(v0.get('port_x', 0)))
            y = float(v0['view_y']) + (y - int(v0.get('port_y', 0)))
        return x, self.room_height - y

    def _on_mouse_pos(self, window, pos):
        """A mouse moved over the window with no button down (a desktop build; a touchscreen
        has no hover): keep mouse_check's pointer current. Same window -> room conversion as
        a touch."""
        from main import get_game_app
        _app = get_game_app()
        if _app is not None and _app.scene is not self:
            return
        try:
            mx, my = self._touch_to_room(__import__('types').SimpleNamespace(x=pos[0], y=pos[1]))
        except Exception:
            return
        self._track_mouse(mx, my, None, None)
        if getattr(self, '_mouse_buttons', None):
            self._mouse_st()['screen'] = (pos[0], pos[1])    # on_touch_move reports a drag
        else:
            self._mouse_motion(pos[0], pos[1])

    def _track_mouse(self, mx, my, button, down):
        """Remember the pointer for the mouse_check condition: its last position
        (room coordinates, y down) and which buttons are held. A touchscreen is the
        left button (a touch has no `button`); scroll-wheel "buttons" are not held."""
        self._mouse_pos = (mx, my)
        if button in ('left', 'middle', 'right') and down is not None:
            held = self.__dict__.setdefault('_mouse_buttons', set())
            if down:
                held.add(button)
            else:
                held.discard(button)

    # The desktop's mouse rules (runtime/input_handler.py): a button event runs
    # only while the pointer is over the instance's image, its Global version
    # wherever the touch lands; held buttons, Enter, Leave, Hover and No Button
    # are checked every step (_process_mouse_step). Kivy reports the wheel as
    # 'scrolldown' (wheel up, away from you) and 'scrollup' touches.
    _KIVY_WHEEL = {{'scrolldown': 'wheel_up', 'scrollup': 'wheel_down'}}
    _MOUSE_STEP_KINDS = ('held', 'enter', 'leave', 'hover', 'nobutton')
    _DOUBLE_CLICK_SECONDS = {double_click_seconds}
    _DOUBLE_CLICK_PIXELS = {double_click_pixels}

    def _mouse_st(self):
        st = self.__dict__.get('_mouse')
        if st is None:
            st = dict(held=set(), screen=None, last_press=dict())
            self._mouse = st
        return st

    def _forget_mouse_buttons(self):
        """Drop held buttons and drags (a popup took the release)."""
        self._mouse_st()['held'].clear()
        for instance in list(self.instances):
            instance._mouse_drag = None

    def _on_window_touch_up(self, window, touch):
        """Every release, even one a popup takes: the button is no longer held,
        and with a popup open any drag ends without a Drag End (the desktop
        forgets the buttons when a dialog opens)."""
        self._mouse_st()['held'].discard(getattr(touch, 'button', 'left'))
        try:
            import main
            if getattr(main, '_popup_open', False):
                self._forget_mouse_buttons()
        except Exception:
            pass

    def _run_mouse(self, instance, method, mx, my):
        instance.mouse_x = mx
        instance.mouse_y = my
        try:
            getattr(instance, method)()
        except Exception as exc:
            print("[ERROR] %s: %s" % (method, exc))

    def _dispatch_mouse(self, kinds, button, mx, my, extra=None):
        """Run every handler whose kind is in `kinds` and whose button matches, on
        every instance: Global ones always, local ones only over the instance.
        extra(instance, handlers) may run more. Returns how many handlers ran."""
        ran = 0
        for instance in list(self.instances):
            finder = getattr(instance, '_mouse_handlers', None)
            handlers = finder() if finder is not None else ()
            if not handlers and extra is None:
                continue
            over = None
            for kind, b, scope, method in handlers:
                if kind not in kinds or (b is not None and b != button):
                    continue
                if scope == 'local':
                    if over is None:
                        over = instance._point_over(mx, my)
                    if not over:
                        continue
                self._run_mouse(instance, method, mx, my)
                ran += 1
            if extra is not None:
                extra(instance, handlers)
        return ran

    def _mouse_motion(self, wx, wy):
        """The pointer moved (window coordinates): Move anywhere, and a drag."""
        self._mouse_st()['screen'] = (wx, wy)
        mx, my = self._touch_to_room(__import__('types').SimpleNamespace(x=wx, y=wy))

        def drag(instance, handlers):
            state = getattr(instance, '_mouse_drag', None)
            if state is None:
                return
            # A drag follows the pointer even after it leaves the instance.
            if not state['started']:
                state['started'] = True
                for kind, _b, _s, method in handlers:
                    if kind == 'drag_start':
                        self._run_mouse(instance, method, mx, my)
            for kind, _b, _s, method in handlers:
                if kind == 'drag':
                    self._run_mouse(instance, method, mx, my)

        self._dispatch_mouse(('move',), None, mx, my, extra=drag)

    def _process_mouse_step(self, live):
        """Per-step mouse events: held buttons, Hover / No Button, Enter / Leave
        (checked every step, so an instance moving under a still pointer enters
        and leaves too). Nothing runs before the pointer has been seen."""
        st = self.__dict__.get('_mouse')
        if st is None or st['screen'] is None:
            return
        mx, my = self._touch_to_room(__import__('types').SimpleNamespace(x=st['screen'][0], y=st['screen'][1]))
        held = st['held']
        for instance in live:
            finder = getattr(instance, '_mouse_handlers', None)
            handlers = finder() if finder is not None else ()
            if not any(h[0] in self._MOUSE_STEP_KINDS for h in handlers):
                continue
            over = instance._point_over(mx, my)
            was = getattr(instance, '_mouse_was_over', False)
            instance._mouse_was_over = over
            for kind, b, scope, method in handlers:
                if kind == 'enter':
                    fire = over and not was
                elif kind == 'leave':
                    fire = was and not over
                elif kind == 'hover':
                    fire = over
                elif kind == 'nobutton':
                    fire = over and not held
                elif kind == 'held':
                    fire = b in held and (scope == 'global' or over)
                else:
                    continue
                if fire:
                    self._run_mouse(instance, method, mx, my)

    def on_touch_down(self, touch):
        """A touch/click: the GameMaker mouse press, wheel or double click.
        touch.button tells left/right/middle for a real mouse; a touchscreen
        touch has none and is the left button."""
        if super().on_touch_down(touch):
            return True
        from main import get_game_app
        _app = get_game_app()
        if _app is not None and _app.scene is not self:
            return False
        mx, my = self._touch_to_room(touch)
        button = getattr(touch, 'button', 'left')
        st = self._mouse_st()
        st['screen'] = (touch.x, touch.y)
        wheel = self._KIVY_WHEEL.get(button)
        if wheel:
            self._track_mouse(mx, my, None, None)
            self._dispatch_mouse((wheel,), None, mx, my)
            return False
        self._track_mouse(mx, my, button, True)
        if self._extension_touch_down(touch, mx, my, button):
            return True
        if button not in ('left', 'middle', 'right'):
            return False
        st['held'].add(button)
        now = __import__('time').monotonic()
        last = st['last_press'].get(button)
        double = (last is not None and now - last[0] <= self._DOUBLE_CLICK_SECONDS
                  and abs(last[1] - touch.x) <= self._DOUBLE_CLICK_PIXELS
                  and abs(last[2] - touch.y) <= self._DOUBLE_CLICK_PIXELS)
        # A third click starts a new pair rather than double-clicking again.
        if double:
            st['last_press'].pop(button, None)
        else:
            st['last_press'][button] = (now, touch.x, touch.y)

        def start_drag(instance, handlers):
            # (Not if this click's own actions opened a popup, which forgets the button.)
            if (button == 'left' and 'left' in st['held']
                    and any(h[0] in ('drag_start', 'drag', 'drag_end') for h in handlers)
                    and instance._point_over(mx, my)):
                instance._mouse_drag = dict(started=False)

        kinds = ('press', 'double') if double else ('press',)
        self._dispatch_mouse(kinds, button, mx, my, extra=start_drag)
        return False

    def on_touch_up(self, touch):
        """A release: the GameMaker mouse release, and the end of a drag."""
        if super().on_touch_up(touch):
            return True
        from main import get_game_app
        _app = get_game_app()
        if _app is not None and _app.scene is not self:
            return False
        mx, my = self._touch_to_room(touch)
        button = getattr(touch, 'button', 'left')
        if button in self._KIVY_WHEEL:
            return False
        st = self._mouse_st()
        st['screen'] = (touch.x, touch.y)
        st['held'].discard(button)
        self._track_mouse(mx, my, button, False)
        if self._extension_touch_up(touch, mx, my, button):
            return True
        if button not in ('left', 'middle', 'right'):
            return False

        def end_drag(instance, handlers):
            drag = getattr(instance, '_mouse_drag', None)
            if button == 'left' and drag is not None:
                instance._mouse_drag = None
                if drag.get('started'):
                    for kind, _b, _s, method in handlers:
                        if kind == 'drag_end':
                            self._run_mouse(instance, method, mx, my)

        self._dispatch_mouse(('release',), button, mx, my, extra=end_drag)
        return False

    def on_touch_move(self, touch):
        """A moving touch/drag: extensions first (a held micro:bit tilt pad or
        slider follows it), then Move and Drag."""
        if super().on_touch_move(touch):
            return True
        from main import get_game_app
        _app = get_game_app()
        if _app is not None and _app.scene is not self:
            return False
        mx, my = self._touch_to_room(touch)
        self._track_mouse(mx, my, None, None)
        if self._extension_touch_move(touch, mx, my):
            return True
        self._mouse_motion(touch.x, touch.y)
        return False
'''

        # Format the template with actual values
        code_formatted = code.format(
            room_name=room_name,
            class_name=class_name,
            width=width,
            height=height,
            persistent=persistent,
            foreground=foreground,
            room_speed=self._project_room_speed(),
            views_enabled=views_enabled,
            views_repr=views_repr,
            window_width=window_width,
            window_height=window_height,
            import_lines=import_lines,
            object_registry=object_registry,
            instances_init=instances_init,
            bg_r=r,
            bg_g=g,
            bg_b=b,
            bg_image_body=bg_image_body,
            tiles_repr=tiles_repr,
            bg_layers_repr=bg_layers_repr,
            double_click_seconds=repr(DOUBLE_CLICK_SECONDS),
            double_click_pixels=repr(DOUBLE_CLICK_PIXELS),
        )
        code_formatted = self._inject_extension_scene_code(code_formatted)

        output_file = (self.output_path / "game" / "scenes" /
                       f"{self._get_room_module_name(room_name)}.py")
        output_file.write_text(code_formatted, encoding="utf-8")

    def _bg_layers(self, room_data):
        """The room's VISIBLE background layers with an exported picture, as
        ROOM_BG_LAYERS tuples (see the scene template). Hidden slots -- a
        GameMaker import carries all 8 -- are left out, so a room with none
        visible keeps its single background image, as on desktop."""
        known = self.project_data.get('assets', {}).get('backgrounds', {})
        layers = []
        for layer in room_data.get('backgrounds') or []:
            if not isinstance(layer, dict) or not layer.get('visible'):
                continue
            name = layer.get('background_image') or ''
            if name not in known:
                continue

            def num(key):
                try:
                    return float(layer.get(key) or 0)
                except (TypeError, ValueError):
                    return 0.0
            layers.append((name, int(num('x')), int(num('y')),
                           bool(layer.get('tile_h')), bool(layer.get('tile_v')),
                           bool(layer.get('stretch')), num('hspeed'), num('vspeed'),
                           bool(layer.get('foreground'))))
        return layers

    @staticmethod
    def _tiles_repr(room_data: dict) -> str:
        """The room's tile layer as a Python literal for the scene module.

        One tuple per tile: (background_name, room_x, room_y, crop_x, crop_y,
        width, height). Coordinates stay in GameMaker's top-left-origin space
        exactly as authored -- the two y-flips Kivy needs are done at draw
        time, where the room height and the source texture height are both
        known. Baking a flip in here would need the texture size, which the
        exporter does not have.

        Sorted by depth DESCENDING at export time so the furthest-back tile is
        drawn first, matching `GameRoom._sorted_tiles`. Tiles never change at
        runtime, so sorting once here saves doing it in the generated game.

        NOT ported from the desktop renderer: per-layer scrolling of tiles
        (`GameRoom.render_tiles`'s `bg_layer_scroll` branch, which wraps tiles
        on a moving background layer). No bundled sample uses it, and it needs
        the background-layer system the Kivy scene does not have.
        """
        tiles = room_data.get('tiles') or []
        if not isinstance(tiles, list):
            return "[]"

        rows = []
        for tile in sorted(tiles,
                           key=lambda t: t.get('depth', 1000000) if isinstance(t, dict) else 0,
                           reverse=True):
            if not isinstance(tile, dict):
                continue
            name = tile.get('background_name') or ''
            if not name:
                continue  # a tile with no source image cannot be drawn
            try:
                row = (str(name),
                       int(tile.get('x', 0)), int(tile.get('y', 0)),
                       int(tile.get('tile_x', 0)), int(tile.get('tile_y', 0)),
                       int(tile.get('width', 0)), int(tile.get('height', 0)))
            except (TypeError, ValueError):
                continue  # corrupt tile: skip it rather than fail the export
            if row[5] <= 0 or row[6] <= 0:
                continue  # a zero-sized crop draws nothing
            rows.append(row)

        if not rows:
            return "[]"
        return "[\n" + "".join("    %r,\n" % (row,) for row in rows) + "]"

    def _generate_objects(self):
        """Generate object class files"""
        # First generate base object class
        try:
            logger.debug("  Generating base object class...")
            self._generate_base_object()
            logger.debug("  Base object generated")
        except Exception as e:
            logger.error(f"  CRITICAL ERROR: Failed to generate base object: {e}")
            import traceback
            traceback.print_exc()
            raise RuntimeError(f"Failed to generate base object class: {e}")

        # Then generate specific object types
        objects = self.project_data.get('assets', {}).get('objects', {})

        if not objects:
            logger.warning("  No objects found in project data")
            return

        # A child object inherits the events (and unset properties) of its parent chain, by
        # the desktop's own rule (runtime/game_runner.resolve_parent_inheritance); the export
        # used to ignore parents entirely, so a child with no events of its own did nothing.
        from runtime.game_runner import resolve_parent_inheritance
        raw_objects = objects
        objects = {name: (resolve_parent_inheritance(data, raw_objects) if isinstance(data, dict) else data)
                   for name, data in raw_objects.items()}
        self._object_ancestry = {name: _object_ancestry(name, raw_objects) for name in raw_objects}

        # Scan all collision events to detect which objects are pushable
        # An object is pushable if another object has an if_can_push collision event targeting it
        pushable_objects = set()
        for obj_name, obj_data in objects.items():
            events = obj_data.get('events', {})
            if isinstance(events, dict):
                for event_key, event_data in events.items():
                    if event_key.startswith('collision_with_') and isinstance(event_data, dict):
                        target = event_data.get('target_object', event_key.replace('collision_with_', ''))
                        actions = event_data.get('actions', [])
                        for action in actions:
                            if isinstance(action, dict) and action.get('action') == 'if_can_push':
                                pushable_objects.add(target)
        if pushable_objects:
            logger.debug(f"  Detected pushable objects: {pushable_objects}")

        failed_objects = []
        for obj_name, obj_data in objects.items():
            try:
                logger.debug(f"  Generating object: {obj_name}")
                self._generate_object(obj_name, obj_data, pushable=obj_name in pushable_objects)
                logger.debug(f"  Object {obj_name} generated")
            except Exception as e:
                logger.error(f"  CRITICAL ERROR: Failed to generate object {obj_name}: {e}")
                import traceback
                traceback.print_exc()
                failed_objects.append(obj_name)

        if failed_objects:
            raise RuntimeError(f"Failed to generate {len(failed_objects)} object(s): {', '.join(failed_objects)}")

    def _generate_sprite_meta_module(self):
        """Write game/sprite_meta.py — frame metadata keyed by exported sprite
        path. base_object.set_sprite reads it to slice a single frame from a
        multi-frame strip (and to animate it). Written verbatim as a JSON-ish
        dict literal, so no str.format brace escaping is involved.
        """
        import json as _json
        body = _json.dumps(self.sprite_meta_map, indent=4, sort_keys=True)
        code = (
            '#!/usr/bin/env python3\n'
            '"""Sprite frame metadata (frames / per-frame size / anim speed),\n'
            'keyed by exported asset path. Generated from the project sprites."""\n\n'
            'SPRITE_META = ' + body + '\n'
        )
        (self.output_path / "game" / "sprite_meta.py").write_text(code, encoding="utf-8")

    def _generate_asset_paths_module(self):
        """Write game/asset_paths.py — sprite/sound name -> exported asset
        path lookup. Structured actions (draw_sprite, play_sound, ...) get
        their path resolved at code-generation time via sprite_path_map /
        sound_path_map; hand-authored execute_code that references an asset
        by name (self._sound_queue.append('snd_x'), a draw-queue
        {'type': 'sprite', 'sprite_name': ...} dict) has no such generation
        step, so base_object.py resolves it at runtime from this module
        instead. Written verbatim, like sprite_meta.py — no str.format brace
        escaping involved.
        """
        import json as _json
        code = (
            '#!/usr/bin/env python3\n'
            '"""Sprite/sound/background name -> exported asset path, for\n'
            'execute_code that references an asset by name rather than\n'
            'through a structured action. Generated from the project\'s\n'
            'assets."""\n\n'
            'SPRITE_PATHS = ' + _json.dumps(self.sprite_path_map, indent=4, sort_keys=True) + '\n\n'
            'SOUND_PATHS = ' + _json.dumps(self.sound_path_map, indent=4, sort_keys=True) + '\n\n'
            'BACKGROUND_PATHS = ' + _json.dumps(self.background_path_map, indent=4, sort_keys=True) + '\n'
        )
        (self.output_path / "game" / "asset_paths.py").write_text(code, encoding="utf-8")

    def _generate_highscore_module(self):
        """Write game/highscore.py — a standalone high-score table module.

        Written verbatim (NOT through str.format), so its many literal braces
        need no escaping — unlike the main.py template. main.py and the object
        modules reach it lazily via `from highscore import show_highscore`.
        """
        code = r'''#!/usr/bin/env python3
"""High-score table for the exported game.

Persists the top scores to highscores.json next to the game (or under
ANDROID_APP_PATH on Android), and shows a Kivy popup table. show_highscore()
optionally prompts for a name when the current score qualifies, mirroring the
IDE runtime's show_highscore action.
"""

import os
import json

_MAX_ENTRIES = 10
_FILE = os.path.join(os.environ.get('ANDROID_APP_PATH', '.'), 'highscores.json')


def _load():
    try:
        with open(_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return [(str(e['name']), int(e['score'])) for e in data]
    except Exception:
        return []


def _save(entries):
    try:
        with open(_FILE, 'w', encoding='utf-8') as f:
            json.dump([{'name': n, 'score': s} for n, s in entries], f)
    except Exception as e:
        print('highscore save failed:', e)


def _qualifies(score, entries):
    if len(entries) < _MAX_ENTRIES:
        return True
    return bool(entries) and score > min(s for _, s in entries)


def _add(name, score):
    entries = _load()
    entries.append((name, int(score)))
    entries.sort(key=lambda e: e[1], reverse=True)
    entries = entries[:_MAX_ENTRIES]
    _save(entries)
    return entries


def clear_highscore():
    """Erase the high-score table."""
    _save([])


def _current_score():
    try:
        from main import get_score
        return int(get_score())
    except Exception:
        return 0


def _show_table(entries, new_index=-1):
    from kivy.uix.boxlayout import BoxLayout
    from kivy.uix.label import Label
    from kivy.uix.button import Button
    from kivy.uix.popup import Popup

    root = BoxLayout(orientation='vertical', padding=12, spacing=6)
    root.add_widget(Label(text='[b]High Scores[/b]', markup=True,
                          size_hint_y=None, height=40))
    if entries:
        for i, (name, score) in enumerate(entries):
            color = (0.40, 0.80, 0.40, 1) if i == new_index else (0.90, 0.90, 0.90, 1)
            root.add_widget(Label(text='%d.  %s  -  %d' % (i + 1, name, score),
                                  color=color))
    else:
        root.add_widget(Label(text='(no scores yet)'))
    close_btn = Button(text='Close', size_hint_y=None, height=44)
    root.add_widget(close_btn)
    popup = Popup(title='', content=root, size_hint=(0.7, 0.85), auto_dismiss=True)
    close_btn.bind(on_release=popup.dismiss)
    popup.open()


def show_highscore(allow_new_entry=True):
    """Show the high-score table; prompt for a name first if the current
    score qualifies and allow_new_entry is True."""
    score = _current_score()
    entries = _load()
    if allow_new_entry and score > 0 and _qualifies(score, entries):
        from kivy.uix.boxlayout import BoxLayout
        from kivy.uix.label import Label
        from kivy.uix.button import Button
        from kivy.uix.textinput import TextInput
        from kivy.uix.popup import Popup

        box = BoxLayout(orientation='vertical', padding=12, spacing=6)
        box.add_widget(Label(text='New high score: %d!\nEnter your name:' % score,
                             size_hint_y=None, height=60))
        field = TextInput(text='Player', multiline=False,
                          size_hint_y=None, height=40)
        box.add_widget(field)
        ok_btn = Button(text='OK', size_hint_y=None, height=44)
        box.add_widget(ok_btn)
        name_popup = Popup(title='', content=box, size_hint=(0.7, 0.55),
                           auto_dismiss=False)

        def _confirm(*_args):
            name = (field.text or 'Player').strip()[:20] or 'Player'
            updated = _add(name, score)
            new_index = -1
            for i, (n, s) in enumerate(updated):
                if n == name and s == int(score):
                    new_index = i
                    break
            name_popup.dismiss()
            _show_table(updated, new_index)

        ok_btn.bind(on_release=_confirm)
        name_popup.open()
    else:
        _show_table(entries)
'''
        output_file = self.output_path / "game" / "highscore.py"
        output_file.write_text(code, encoding="utf-8")

    def _generate_savegame_module(self):
        """Write game/savegame.py -- save_game/load_game (Tier 3 of
        docs/DEFERRED_GAPS_2026_PLAN.md, deleted).

        Deliberately narrower scope than the desktop runtime's save_game/
        load_game (execute_save_game_action / execute_load_game_action,
        runtime/action_executor.py): score, lives, health, and the current
        room name only -- NOT full instance positions/custom variables.
        Reconstructing arbitrary instance state on load would mean rebuilding
        a room's instance list from saved data, a much larger change to the
        room-switching path; this covers the "resume where you left off"
        case honestly rather than silently dropping the action entirely.

        Written verbatim (like highscore.py), so its literal braces need no
        escaping.
        """
        code = r'''#!/usr/bin/env python3
"""Save/load game state for the exported game.

Persists score/lives/health/current-room to savegame.json next to the game
(or under ANDROID_APP_PATH on Android) -- NOT full instance state (see this
module's own docstring in kivy_exporter.py for why). Mirrors the shape of
highscore.py's file-path convention.
"""

import os
import json

_FILE = os.path.join(os.environ.get('ANDROID_APP_PATH', '.'), 'savegame.json')


def save_game(filename=None):
    """Save score/lives/health/current room to disk. `filename` is accepted
    for parity with the desktop action's parameter but ignored in favour of
    a single fixed save slot -- multiple named save files are out of scope
    for this narrower port."""
    from main import get_score, get_lives, get_health, get_game_app, ROOM_ORDER

    app = get_game_app()
    room_name = None
    if app is not None and 0 <= app.current_room_index < len(ROOM_ORDER):
        room_name = ROOM_ORDER[app.current_room_index]

    data = {
        'version': '1.0',
        'score': get_score(),
        'lives': get_lives(),
        'health': get_health(),
        'current_room': room_name,
    }
    try:
        with open(_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f)
    except Exception as e:
        print('save_game failed:', e)


def load_game(filename=None):
    """Restore score/lives/health/current room from disk. A missing or
    unreadable save file is a silent no-op, matching the desktop action's
    own "no save file found" behaviour."""
    from main import set_score, set_lives, set_health, get_game_app, ROOM_ORDER

    try:
        with open(_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception:
        return

    set_score(int(data.get('score', 0)))
    set_lives(int(data.get('lives', 3)))
    set_health(int(data.get('health', 100)))

    room_name = data.get('current_room')
    app = get_game_app()
    if app is not None and room_name in ROOM_ORDER:
        target_index = ROOM_ORDER.index(room_name)
        if target_index != app.current_room_index:
            app._switch_to_room(target_index)
'''
        output_file = self.output_path / "game" / "savegame.py"
        output_file.write_text(code, encoding="utf-8")

    def _generate_base_object(self):
        """Generate the base GameObject class"""
        code = '''#!/usr/bin/env python3
"""
Base GameObject class
GameMaker-style base object with movement and collision
"""

from kivy.uix.widget import Widget
from kivy.graphics import Rectangle, Color, Line, Ellipse, InstructionGroup
try:
    from kivy.graphics import Triangle
except ImportError:          # never on a real Kivy; keeps a polygon command from breaking the import
    Triangle = None
try:
    from kivy.graphics import RoundedRectangle
except ImportError:          # a very old Kivy: rounded corners fall back to square ones
    RoundedRectangle = None
from kivy.core.image import Image as CoreImage
from kivy.core.text import Label as CoreLabel
from kivy.core.window import Window
import math
from utils import load_image

try:
    from sprite_meta import SPRITE_META
except Exception:
    SPRITE_META = {{}}

try:
    from asset_paths import SPRITE_PATHS, SOUND_PATHS, BACKGROUND_PATHS
except Exception:
    SPRITE_PATHS = {{}}
    SOUND_PATHS = {{}}
    BACKGROUND_PATHS = {{}}

# Named-key -> Kivy keycode, shared by execute_code/execute_script's
# `keyboard` binding (GameObject._check_key below) and the if_key_pressed
# condition codegen (export/Kivy/code_generator.py's _KIVY_KEY_NAME_TO_CODE).
# The dict(...) call below is filled in by a .format() value substitution
# (see _generate_base_object's code.format() call) from that same module-
# level table at export time -- single-sourced, not a hand-maintained
# second copy. NOTE for future edits: don't write the substitution
# placeholder's name in this comment literally in brace form -- .format()
# replaces EVERY occurrence of a given placeholder in the whole template,
# comments included, which once produced a garbled comment here (a real
# bug caught by reading the generated output, not by any test). A literal
# {{}}/{{...}} dict would also need its own braces doubled to survive
# .format(); dict([...]) sidesteps that entirely since [] needs no
# escaping, and unlike dict(...) kwarg syntax it can hold a key like
# 'return' that's a reserved word.
_KIVY_KEY_NAME_TO_CODE = dict({key_map_items})


class _GmView(object):
    """An instance as the AUTHOR's Python sees it (execute_code / execute_script). The editor and
    the desktop runtime give `self.x` / `self.y` at the sprite's ORIGIN point, y down from the top,
    and `self.vspeed` as positive DOWN; a Kivy instance keeps x/y at its picture's bottom-left, y
    up, and vspeed positive UP. Everything else passes straight through, and a write to x / y /
    vspeed converts back."""
    __slots__ = ('_o',)

    def __init__(self, target):
        object.__setattr__(self, '_o', target)

    def __getattr__(self, name):
        target = object.__getattribute__(self, '_o')
        if name == 'x':
            return target._gm_x()
        if name == 'y':
            return target._gm_y()
        if name == 'vspeed':
            return -target.vspeed
        value = getattr(target, name)
        if callable(value) and getattr(value, '__self__', None) is target:
            # A method of the real instance: hand it REAL instances, not views (it reads their
            # Kivy y), so `self.check_collision(other)` works on the right numbers.
            def call(*args, **kwargs):
                args = [object.__getattribute__(a, '_o') if isinstance(a, _GmView) else a for a in args]
                # (no braces here: this class lives in a .format() template)
                kwargs = dict((k, object.__getattribute__(v, '_o') if isinstance(v, _GmView) else v)
                              for k, v in kwargs.items())
                return value(*args, **kwargs)
            return call
        return value

    def __setattr__(self, name, value):
        target = object.__getattribute__(self, '_o')
        if name == 'x':
            target._set_gm_x(value)
        elif name == 'y':
            target._set_gm_y(value)
        elif name == 'vspeed':
            target.vspeed = -value
        else:
            setattr(target, name, value)

    def __eq__(self, other):
        return object.__getattribute__(self, '_o') is getattr(other, '_o', other)

    def __hash__(self):
        return hash(object.__getattribute__(self, '_o'))

    def __repr__(self):
        return 'GmView(%r)' % (object.__getattribute__(self, '_o'),)


class GameObject(Widget):
    """Base class for all game objects - GAMEMAKER 7.0 COMPATIBLE"""

    def __init__(self, scene, x=0, y=0, **kwargs):
        super().__init__(**kwargs)

        self.scene = scene
        # Use float for sub-pixel precision (smooth movement)
        self._x = float(x)
        self._y = float(y)
        # Spawn position, for jump_to_start (mirrors the runtime's xstart/ystart).
        self.xstart = float(x)
        self.ystart = float(y)

        # Movement properties (GameMaker style with bidirectional sync)
        self._hspeed = 0.0  # Horizontal speed (float for smooth movement)
        self._vspeed = 0.0  # Vertical speed (float for smooth movement)
        self._speed = 0.0   # Movement speed (magnitude)
        self._direction = 0  # Movement direction in degrees
        self._friction = 0
        self._gravity = 0
        self._gravity_direction = 270
        # Raycast (first-person) camera look direction, GM angle convention
        # (0=right, 90=up), independent of movement — see set_facing_angle /
        # enable_raycast_view and the scene's raycast render.
        self.facing_angle = 0.0

        # GAMEMAKER 7.0: 12 alarm clocks per instance
        self.alarms = [-1] * 12  # -1 = inactive, >= 0 = active countdown

        # Physics properties
        self.solid = False
        self.pushable = False

        # Sprite properties
        self.sprite_name = None
        self.image = None
        self.image_width = 0
        self.image_height = 0
        # The sprite's origin (set_sprite): x/y in the author's space are this point of the picture;
        # the widget's own x/y stay the picture's bottom-left corner (docs/KIVY_ORIGIN_SCALE_PLAN.md).
        self._xorigin = 0.0
        self._yorigin = 0.0

        # Collision tracking
        self._collision_other = None

        # Grid properties
        self.grid_size = {grid_size}

        self.size = (self.grid_size, self.grid_size)  # Default size based on grid
        self.pos = (x, y)

        # Visibility property - invisible objects can still collide, just don't render
        self.visible = True

        # GameMaker draw depth. Higher depth is drawn FIRST (further back), so
        # a lower depth ends up in front. Subclasses override from the object's
        # own `depth`; the default keeps sort order stable for anything that
        # doesn't set one.
        self.depth = 0

        # Has sprite - objects without sprites have no collision mask
        self.has_sprite = False

        # Animation state — image_index is the current frame (float so
        # image_speed can be fractional); a single-frame sprite never animates.
        self.image_index = 0.0
        self.image_speed = 1.0
        # set_alpha / set_color (docs/DEFERRED_GAPS_2026_PLAN.md (deleted) Tier 3):
        # image_alpha is a 0..1 float, image_blend an (r, g, b) 0..255
        # tuple -- same instance-attribute shape the desktop runtime uses.
        # Read by _redraw_frame's Color() call below.
        self.image_alpha = 1.0
        # The room entry's scale. As on the desktop it scales the drawn picture (anchored at the
        # unscaled x - origin) and the mouse box (about the origin), not the collision box.
        self.scale_x = 1.0
        self.scale_y = 1.0
        self.image_blend = (255, 255, 255)
        self._sprite_frames = 1
        self._frame_w = 0
        self._frame_h = 0
        self._sprite_texture = None
        self._last_frame_drawn = -1

        # Don't draw anything here - wait for set_sprite
        self.rect = None

        # Draw-queue (GameMaker draw event) state. The draw event appends
        # command dicts in ROOM coordinates (y-down, like the IDE runtime);
        # _render_draw_queue converts and renders them each frame.
        self._draw_queue = []
        self._dq_group = None

        # Particle system state (Tier 5.1/5.3) -- see update_particle_system/
        # render_particles. None until create_particle_system is called.
        self._particle_system = None
        self._particle_group = None

        # Sounds queued from execute_code via self._sound_queue.append('snd_x')
        # (or {{'sound': name, 'volume': v}}). execute_code has no live `game`
        # object here to call game.sounds[...].play() on directly (unlike the
        # desktop runtime), so it queues by name instead; drained once per
        # frame by the scene's update() loop via _drain_sound_queue below.
        self._sound_queue = []

        # Mouse position in room coordinates (y-down). Set by the scene's
        # touch dispatch right before a mouse event handler runs, so
        # execute_code referencing self.mouse_x / self.mouse_y works.
        self.mouse_x = 0.0
        self.mouse_y = 0.0

    # GAMEMAKER 7.0: Bidirectional speed/direction synchronization
    @property
    def x(self):
        return self._x

    @x.setter
    def x(self, value):
        self._x = float(value)

    @property
    def y(self):
        return self._y

    @y.setter
    def y(self, value):
        self._y = float(value)

    @property
    def hspeed(self):
        return self._hspeed

    @hspeed.setter
    def hspeed(self, value):
        self._hspeed = float(value)
        self._sync_speed_direction_from_components()

    @property
    def vspeed(self):
        return self._vspeed

    @vspeed.setter
    def vspeed(self, value):
        self._vspeed = float(value)
        self._sync_speed_direction_from_components()

    @property
    def speed(self):
        return self._speed

    @speed.setter
    def speed(self, value):
        self._speed = float(value)
        self._sync_components_from_speed_direction()

    @property
    def direction(self):
        return self._direction

    @direction.setter
    def direction(self, value):
        self._direction = float(value)
        self._sync_components_from_speed_direction()

    @property
    def friction(self):
        return self._friction

    @friction.setter
    def friction(self, value):
        self._friction = float(value)

    @property
    def gravity(self):
        return self._gravity

    @gravity.setter
    def gravity(self, value):
        self._gravity = float(value)

    @property
    def gravity_direction(self):
        return self._gravity_direction

    @gravity_direction.setter
    def gravity_direction(self, value):
        self._gravity_direction = float(value)

    def _sync_speed_direction_from_components(self):
        """Update speed/direction when hspeed/vspeed change (GM 7.0 behavior).

        No minus on vspeed, unlike the desktop runtime: instance coordinates in
        this generated game are KIVY coordinates, y up, so a positive vspeed
        moves up the screen. See _sync_components_from_speed_direction.
        """
        if self._hspeed != 0 or self._vspeed != 0:
            self._speed = math.sqrt(self._hspeed**2 + self._vspeed**2)
            self._direction = math.degrees(math.atan2(self._vspeed, self._hspeed))
        else:
            self._speed = 0

    def _sync_components_from_speed_direction(self):
        """Update hspeed/vspeed when speed/direction change (GM 7.0 behavior).

        `direction` keeps GameMaker's values -- 0 right, 90 up -- but instance
        coordinates here are KIVY coordinates (y up), which the exporter
        establishes when it places instances: an authored GM y of 576 in a
        640-tall room becomes y=32. So GM 90 ("up") must produce a POSITIVE
        vspeed, and the sin term carries no minus.

        It used to, copied from the desktop runtime where y grows downward.
        Every direction-driven vertical move therefore went the wrong way: an
        up arrow moved the player down. The rest of this exporter already used
        the Kivy convention (move_grid's dir_map is commented "Kivy Y is
        inverted", set_vspeed's codegen negates, move_to_collision steps by
        +sin) -- the physics layer was the odd one out.
        """
        if self._speed != 0:
            rad = math.radians(self._direction)
            self._hspeed = self._speed * math.cos(rad)
            self._vspeed = self._speed * math.sin(rad)
            # Floating-point noise near zero becomes exactly zero, as the desktop's
            # start_moving_direction does (runtime/action_movement.py): cos(90 deg) is
            # 6e-17, not 0, so a monster moving up failed a script's `hspeed == 0`
            # test and turned the wrong way (treasure's adapt_direction).
            if abs(self._hspeed) < 1e-9:
                self._hspeed = 0.0
            if abs(self._vspeed) < 1e-9:
                self._vspeed = 0.0
        else:
            self._hspeed = 0
            self._vspeed = 0

    @property
    def image_number(self):
        """GameMaker's read-only count of subimages in this instance's sprite.

        Mirrors GameInstance.image_number in the desktop runtime, and exists for
        the same reason: authored expressions reference it by name, so without
        it the token cannot bind. plateforme_3 gives each bonus a random frame
        with `set_sprite(subimage=random(image_number))`.
        """
        return self._sprite_frames if self.has_sprite else 0

    def random(self, upper):
        """GameMaker's random(n): a real in [0, n)."""
        import random as _random
        return _random.uniform(0, float(upper))

    def irandom(self, upper):
        """GameMaker's irandom(n): an integer in [0, n] INCLUSIVE."""
        import random as _random
        return _random.randint(0, int(upper))

    def _gm_math(self, fn, x):
        """GameMaker math (Blockly audit B6b): a domain error gives 0, as on
        desktop and HTML5, instead of raising mid-game."""
        import math as _math
        try:
            r = fn(float(x))
        except (ValueError, OverflowError, TypeError):
            return 0
        return r if _math.isfinite(r) else 0

    def sqrt(self, x):
        import math as _math
        return self._gm_math(_math.sqrt, x)

    def ln(self, x):
        import math as _math
        return self._gm_math(_math.log, x)

    def log10(self, x):
        import math as _math
        return self._gm_math(_math.log10, x)

    def exp(self, x):
        import math as _math
        return self._gm_math(_math.exp, x)

    def choose(self, *options):
        """GameMaker's choose(a, b, ...): one argument at random."""
        import random as _random
        if not options:
            return 0
        return _random.choice(options)

    def set_sprite(self, sprite_path):
        """Set the object's sprite - enables collision detection.

        Multi-frame strips (an N-frame animation packed as one wide PNG) are
        sliced to a single frame via the texture region; a single frame is
        drawn from the current image_index and animated by _advance_animation.
        Without this the whole sheet blitted at once (all frames visible).
        """
        self.sprite_name = sprite_path
        img = load_image(sprite_path)

        if img:
            # A sprite CHANGE keeps the author's x/y (the origin point) where it is, as the desktop
            # does; the first sprite (at construction) has no author point yet to keep.
            keep = (self._gm_x(), self._gm_y()) if (self.has_sprite and self.scene is not None) else None
            self.image = img
            meta = SPRITE_META.get(sprite_path, {{}})
            frames = max(1, int(meta.get('frames', 1) or 1))
            fw = int(meta.get('frame_width') or 0) or img.width
            fh = int(meta.get('frame_height') or 0) or img.height
            self._sprite_frames = frames
            self._frame_w = fw
            self._frame_h = fh
            self._sprite_texture = img.texture
            # image_speed is NOT reset here: as on the desktop it is the instance's own setting
            # (1 subimage per step until Set Sprite's speed or set_image_speed changes it), and the
            # sprite's 'speed' field is not used (runtime/instance.py step).
            self.image_width = fw
            self.image_height = fh
            self._click_box = meta.get('bbox')    # None: the whole frame
            self._precise_masks = meta.get('masks')  # None: not a Precise sprite
            self._xorigin, self._yorigin = meta.get('origin') or (0.0, 0.0)
            self.size = (fw, fh)
            self.has_sprite = True  # Object has a sprite, can collide
            if keep is not None:
                self._set_gm_x(keep[0])
                self._set_gm_y(keep[1])
                self.pos = (float(self.x), float(self.y))
            if self.image_index >= frames:
                self.image_index = 0.0

            # Only draw if visible (invisible objects can still collide)
            if self.visible:
                self._redraw_frame(int(self.image_index) % frames)
            else:
                # Invisible but still has collision - don't draw anything
                self.canvas.clear()
                self.rect = None

    def _redraw_frame(self, frame):
        """(Re)build the draw rectangle for frame index ``frame``."""
        if not self._sprite_texture:
            return
        if self._sprite_frames > 1:
            texture = self._sprite_texture.get_region(
                frame * self._frame_w, 0, self._frame_w, self._frame_h)
        else:
            texture = self._sprite_texture
        self.canvas.clear()
        with self.canvas:
            br, bg, bb = self.image_blend
            Color(br / 255.0, bg / 255.0, bb / 255.0, self.image_alpha)
            self.rect = Rectangle(texture=texture, pos=self._rect_pos(), size=self._rect_size(),
                                  tex_coords=self._rect_tex_coords(texture))
        self._last_frame_drawn = frame

    def _rect_size(self):
        """The drawn picture's size: the frame scaled by |scale_x| / |scale_y|, truncated as the
        desktop's render() does (int(width * |scale_x|)); a negative scale mirrors instead
        (_rect_tex_coords)."""
        w, h = self.size
        sx, sy = getattr(self, 'scale_x', 1.0), getattr(self, 'scale_y', 1.0)
        if sx == 1.0 and sy == 1.0:
            return (w, h)
        return (int(w * abs(sx)), int(h * abs(sy)))

    def _rect_pos(self):
        """The drawn picture's bottom-left (Kivy y-up). Scaled about the ORIGIN, as the desktop
        (since 2026-12-26) and GameMaker do: the origin stays on the author's point, and the picture
        spans origin + (0 - origin) * scale .. origin + (size - origin) * scale on each axis
        (docs/FOLLOWUPS_2026-12-26_PLAN.md A4)."""
        sx, sy = getattr(self, 'scale_x', 1.0), getattr(self, 'scale_y', 1.0)
        if sx == 1.0 and sy == 1.0:
            return (float(self.x), float(self.y))
        w, h = self.size
        ox, oy = getattr(self, '_xorigin', 0.0), getattr(self, '_yorigin', 0.0)
        left = self.x + ox + min(-ox * sx, (w - ox) * sx)
        origin_up = self.y + h - oy                          # the origin, y up
        return (float(left), float(origin_up - max(-oy * sy, (h - oy) * sy)))

    def _rect_tex_coords(self, texture):
        """The texture's coordinates, mirrored for a negative scale (Kivy has no negative sizes)."""
        tc = list(texture.tex_coords)
        if getattr(self, 'scale_x', 1.0) < 0:
            tc = [tc[2], tc[3], tc[0], tc[1], tc[6], tc[7], tc[4], tc[5]]
        if getattr(self, 'scale_y', 1.0) < 0:
            tc = [tc[6], tc[7], tc[4], tc[5], tc[2], tc[3], tc[0], tc[1]]
        return tc

    def _advance_animation(self, dt):
        """Advance the sprite animation; redraw only when the frame changes.

        Wrapping past the last frame fires the animation_end event
        (on_animation_end), matching the IDE runtime's GameInstance.step.
        The advance runs even while invisible (parity); only the redraw
        is gated on visibility.
        """
        if self._sprite_frames <= 1:
            return
        if self.image_speed:
            # GameMaker semantics, as runtime/instance.py and engine.js: image_speed subimages per
            # game STEP. The scene steps at the room speed, so this matches Test Game frame for
            # frame; it used to add image_speed * dt, i.e. per SECOND.
            self.image_index += self.image_speed
            if self.image_index >= self._sprite_frames or self.image_index < 0:
                self.image_index = self.image_index % self._sprite_frames
                if hasattr(self, 'on_animation_end'):
                    try:
                        self.on_animation_end()
                    except Exception as exc:
                        print(f"[ERROR] on_animation_end: {{exc}}")
        if not self.visible:
            return
        frame = int(self.image_index) % self._sprite_frames
        if frame != self._last_frame_drawn:
            self._redraw_frame(frame)

    def _process_alarms(self):
        """Process alarm clocks (GAMEMAKER 7.0 feature)"""
        for i in range(12):
            if self.alarms[i] > 0:
                self.alarms[i] -= 1
                if self.alarms[i] == 0:
                    self.alarms[i] = -1  # Deactivate alarm
                    # Trigger alarm event
                    event_name = f"on_alarm_{{i}}"
                    if hasattr(self, event_name):
                        getattr(self, event_name)()
                        # Instances this alarm made run their Create event now, before the
                        # next alarm or instance (the desktop runs it when the event ends):
                        # sky_strike_1's two alarms on the same step drew their random
                        # numbers in another order otherwise.
                        if self.scene is not None:
                            self.scene._run_pending_creates()

    def _process_movement(self, dt=1.0/60.0):
        """Process movement (called each frame) - GAMEMAKER 7.0 COMPATIBLE"""
        # FIXED: Now uses dt for frame-independent movement
        # speeds are in pixels per frame at 60 FPS, scaled by dt
        # This ensures consistent speed regardless of actual frame rate

        # Advance sprite animation (no-op for single-frame sprites). Runs each
        # frame for every live instance via the scene's per-instance call.
        self._advance_animation(dt)

        # NOTE: speed/direction are now auto-synced with hspeed/vspeed via properties
        # No manual sync needed!

        # Apply gravity (GM 7.0: adds to speed each step)
        if self._gravity != 0:
            grav_rad = math.radians(self._gravity_direction)
            # Directly modify internal values to avoid triggering sync multiple times
            self._hspeed += self._gravity * math.cos(grav_rad)
            # No minus: y is up here (Kivy coordinates), so the usual
            # gravity_direction of 270 has to yield a NEGATIVE vspeed. With the
            # desktop runtime's minus it yielded a positive one and gravity
            # pulled everything upward -- plateforme_2's "Pingus rises".
            self._vspeed += self._gravity * math.sin(grav_rad)
            # Sync once after both changes
            self._sync_speed_direction_from_components()

        # Apply friction (GM 7.0: reduces speed towards zero)
        if self._friction != 0:
            if abs(self._hspeed) > self._friction:
                self._hspeed -= self._friction if self._hspeed > 0 else -self._friction
            else:
                self._hspeed = 0.0

            if abs(self._vspeed) > self._friction:
                self._vspeed -= self._friction if self._vspeed > 0 else -self._friction
            else:
                self._vspeed = 0.0
            # Sync after friction application
            self._sync_speed_direction_from_components()

        # Only move if there's actual speed
        if self._hspeed == 0 and self._vspeed == 0:
            return

        # MOVEMENT FIX: Scale movement by dt for frame-independence
        # speeds are in pixels/step at the room's room_speed (default 60,
        # runtime-mutable via set_room_speed — matches the desktop runtime's
        # fps-scaled step model), so scale by (dt * room_speed)
        room_speed = self.scene.room_speed if self.scene else 60.0
        speed_factor = dt * room_speed if dt > 0 else 1.0
        new_x = self._x + float(self._hspeed * speed_factor)
        new_y = self._y + float(self._vspeed * speed_factor)

        if self.scene is None:
            self._x, self._y = new_x, new_y
            self._update_position()
            return

        # Resolve the two axes INDEPENDENTLY, as the desktop engine's
        # hspeed/vspeed step does. Reverting both axes on any collision looks
        # equivalent and is not: gravity pushes an instance into the floor
        # every frame, so a both-axes revert cancels horizontal movement too
        # and the player cannot walk at all.
        blockers = []

        # Horizontal is all-or-nothing, matching the desktop engine, which
        # deliberately leaves it that way: hspeed is small in practice, and
        # sliding would change how maze and bouncing movers rest against walls.
        if new_x != self._x:
            blocker = self._movement_blocker(new_x, self._y)
            if blocker is None:
                self._x = new_x
            else:
                blockers.append(blocker)

        # Vertical slides flush against the blocker instead of cancelling.
        # All-or-nothing left a fast faller up to |vspeed| px above the floor;
        # past the 1px ground probe platformers use, the character hangs in
        # mid-air with its walk animation still cycling.
        if new_y != self._y:
            blocker = self._movement_blocker(self._x, new_y)
            if blocker is None:
                self._y = new_y
            else:
                blockers.append(blocker)
                self._slide_axis_to_contact('y', new_y - self._y)

        self._update_position()

        # The desktop engine fires the pair's collision events from its blocked
        # branch. It has to: blocking prevents the overlap, so the post-move
        # detection pass never sees the pair, and an authored handler like
        # plateforme_2's move_to_contact + set_hspeed(0) would never run --
        # leaving the instance pressed against the wall with speed still set.
        # Deduplicated by identity: a corner collision blocks both axes against
        # the same wall, and the handler should run once. The desktop engine
        # keys its blocked-collisions map by instance for the same reason.
        fired = []
        for blocker in blockers:
            if any(blocker is seen for seen in fired):
                continue
            fired.append(blocker)
            self._fire_blocked_collision(blocker)

    def _movement_blocker(self, x, y):
        """The first instance that would stop this one occupying (x, y).

        GameMaker 7.0's rule, as the desktop engine applies it in
        GameRunner.check_movement_collision_with_blocker:

          1. a collision event must exist between the two object types, in
             EITHER direction, and
          2. at least ONE of the two must be marked `solid`.

        Both conditions matter. This used to require the MOVING instance to be
        solid, but a player is normally not solid and the walls are, so nothing
        ever blocked a player and it walked straight through the level.

        Two non-solid objects never block each other -- they overlap and fire
        their collision events afterwards, which is how a maze monster runs
        through the player instead of standing on its head.
        """
        old_x, old_y = self._x, self._y
        self._x, self._y = x, y
        try:
            for other in self.scene.instances:
                if other is self or getattr(other, '_destroyed', False):
                    continue
                if not (self.solid or getattr(other, 'solid', False)):
                    continue
                if not self._collision_event_exists_with(other):
                    continue
                if self.check_collision(other):
                    return other
        finally:
            self._x, self._y = old_x, old_y
        return None

    def _collision_event_exists_with(self, other):
        """True if either object handles a collision with the other's type."""
        scene = self.scene
        if scene is None:
            return False
        mine = 'on_collision_' + scene._class_name_to_snake_case(
            other.__class__.__name__)
        if hasattr(self, mine):
            return True
        theirs = 'on_collision_' + scene._class_name_to_snake_case(
            self.__class__.__name__)
        return hasattr(other, theirs)

    def _slide_axis_to_contact(self, axis, delta):
        """Advance one pixel at a time along `axis` until flush against the
        blocker, instead of cancelling the whole move.

        Ported from GameRunner._slide_axis_to_contact. O(|speed|) checks per
        blocked instance per frame, which is negligible for the handful of fast
        movers in a scene.
        """
        step = 1.0 if delta > 0 else -1.0
        remaining = abs(delta)
        moved = 0.0
        while moved + 1.0 <= remaining:
            if axis == 'y':
                if self._movement_blocker(self._x, self._y + step) is not None:
                    break
                self._y += step
            else:
                if self._movement_blocker(self._x + step, self._y) is not None:
                    break
                self._x += step
            moved += 1.0
        # Finish the last fraction, so the box lands touching the blocker instead of up to a pixel
        # short -- the desktop's _finish_slide (docs/FOLLOWUPS_2026-12-26_PLAN.md C0).
        rest = min(remaining - moved, 1.0)
        if rest > 0:
            self._finish_slide(axis, step * rest)

    def _finish_slide(self, axis, delta):
        """Move delta (under a pixel) along axis if free; if not, put the collision box exactly
        against the blocker's edge (touching is not overlapping), when that spot lies within
        delta and is free. Kivy's y is up, so a fall is a negative delta here."""
        def at(offset):
            if axis == 'y':
                return self._movement_blocker(self._x, self._y + offset)
            return self._movement_blocker(self._x + offset, self._y)

        blocker = at(delta)
        if blocker is not None:
            mine, theirs = self._collision_box(), blocker._collision_box()
            i = 1 if axis == 'y' else 0
            if delta > 0:       # my far edge meets their near edge
                offset = theirs[i] - mine[i + 2]
            else:               # my near edge meets their far edge
                offset = theirs[i + 2] - mine[i]
            if offset == 0 or (offset > 0) != (delta > 0) or abs(offset) > abs(delta):
                return
            if at(offset) is not None:
                return
            delta = offset
        if axis == 'y':
            self._y += delta
        else:
            self._x += delta

    def _fire_blocked_collision(self, other):
        """Run the pair's collision handlers after a blocked move."""
        scene = self.scene
        if scene is None:
            return
        self._collision_other = other
        other._collision_other = self
        mine = 'on_collision_' + scene._class_name_to_snake_case(
            other.__class__.__name__)
        handler = getattr(self, mine, None)
        if handler is not None:
            handler(other)
        theirs = 'on_collision_' + scene._class_name_to_snake_case(
            self.__class__.__name__)
        handler = getattr(other, theirs, None)
        if handler is not None:
            handler(self)

    def _update_position(self):
        """Update visual position with sub-pixel precision for smooth rendering"""
        # PERFORMANCE FIX: Keep float precision for smooth movement
        self.pos = (float(self.x), float(self.y))
        if self.rect is not None:
            self.rect.pos = self._rect_pos()
            self.rect.size = self._rect_size()
            # PERFORMANCE FIX: Removed canvas.ask_update() - Kivy auto-updates on property changes
            # Calling ask_update() every frame for every object was causing major slowdowns

    def check_collision(self, other):
        """Check AABB (Axis-Aligned Bounding Box) collision with another object

        PERFORMANCE: This is a fast rectangular collision check.
        Returns True if this object overlaps with the other object.

        GameMaker behavior:
        - Objects without sprites have no collision mask (no collisions)
        - Invisible objects WITH sprites can still collide
        """
        # No collision if either object has no sprite (no collision mask)
        if not self.has_sprite or not other.has_sprite:
            return False

        ax1, ay1, ax2, ay2 = GameObject._collision_box(self)
        bx1, by1, bx2, by2 = GameObject._collision_box(other)
        return ax1 < bx2 and ax2 > bx1 and ay1 < by2 and ay2 > by1

    def _collision_box(self):
        """(x1, y1, x2, y2), Kivy's y up, half-open: the sprite's collision box where the picture is
        drawn -- its own bbox_* or the opaque part of frame 0 (SPRITE_META 'bbox', the same box the
        desktop collides with and clicks: runtime/sprite.py _compute_collision_bbox), else the whole
        frame. A plain function of the object's attributes, so a probe box with only x/y/size (the
        push action's) works too. The box is measured down from the picture's top."""
        w, h = self.size
        box = getattr(self, '_click_box', None)
        sx = getattr(self, 'scale_x', 1.0) or 1.0
        sy = getattr(self, 'scale_y', 1.0) or 1.0
        if sx == 1.0 and sy == 1.0:
            if box:
                left, top, right, bottom = box
                return self.x + left, self.y + h - bottom, self.x + right, self.y + h - top
            return self.x, self.y, self.x + w, self.y + h
        # Scaled about the origin, as the desktop's runtime/scale_box.box_at (plan A4).
        left, top, right, bottom = box if box else (0.0, 0.0, w, h)
        ox, oy = getattr(self, '_xorigin', 0.0), getattr(self, '_yorigin', 0.0)
        ax, ay_up = self.x + ox, self.y + h - oy
        x1, x2 = sorted((ax + (left - ox) * sx, ax + (right - ox) * sx))
        y1, y2 = sorted((ay_up - (bottom - oy) * sy, ay_up - (top - oy) * sy))
        return x1, y1, x2, y2

    def _precise_overlap(self, other):
        """After a box hit: do the two pictures really touch? Only when BOTH sprites are set to
        Precise collision (otherwise the box hit stands), as the desktop's _precise_refine: the
        current frames' pixel masks, offset by the integer difference of the two picture corners
        (int() truncation, as the desktop passes to Mask.overlap). Kivy has no rotation or scale,
        so the desktop's rotated/scaled exception never applies."""
        ma = getattr(self, '_precise_masks', None)
        mb = getattr(other, '_precise_masks', None)
        if not ma or not mb:
            return True
        rows_a = ma[int(self.image_index) % len(ma)]
        rows_b = mb[int(other.image_index) % len(mb)]
        ha, hb = len(rows_a), len(rows_b)
        dx = int(other.x - self.x)
        # Rows run top-down; Kivy's y is up from the picture's BOTTOM, so a picture's top in a
        # downward axis is -(y + height).
        dy = int((self.y + ha) - (other.y + hb))
        r0 = dy if dy > 0 else 0
        r1 = ha if ha < hb + dy else hb + dy
        for r in range(r0, r1):
            row_b = rows_b[r - dy]
            if (rows_a[r] & ((row_b << dx) if dx >= 0 else (row_b >> -dx))):
                return True
        return False

    def check_collision_at(self, x, y, object_name=None):
        """Return True if this object would collide at absolute (x, y).

        Mirrors the pygame runtime's if_collision check: callers pass an
        absolute target position (self.x + offset). object_name may be
        None/'any' (any object), 'solid' (solid objects only), or a specific
        object type name.
        """
        if not self.scene:
            return False
        if object_name and '_' in object_name:
            pascal = ''.join(p.capitalize() for p in object_name.split('_'))
        else:
            pascal = object_name
        old_x, old_y = self.x, self.y
        self.x, self.y = x, y
        hit = False
        try:
            for other in self.scene.instances:
                if other is self or getattr(other, '_destroyed', False):
                    continue
                if object_name in (None, '', 'any'):
                    match = True
                elif object_name == 'solid':
                    match = getattr(other, 'solid', False)
                else:
                    match = (other.__class__.__name__ == object_name or
                             other.__class__.__name__ == pascal or
                             getattr(other, 'object_name', '') == object_name)
                if match and self.check_collision(other) and self._precise_overlap(other):
                    hit = True
                    break
        finally:
            self.x, self.y = old_x, old_y
        return hit

    def destroy(self):
        """Destroy this instance"""
        if hasattr(self, 'on_destroy'):
            self.on_destroy()
        if self.scene:
            self.scene.destroy_instance(self)

    def is_on_grid(self):
        """Check if object is close to grid alignment"""
        # Tolerance must account for variable frame rates
        # At 30 FPS with speed 4: movement = 4 * 2.0 = 8 pixels/frame
        # Use generous tolerance to handle frame rate variations
        base_speed = max(abs(self.hspeed), abs(self.vspeed), 4)
        tolerance = base_speed * 2.5  # Handle up to ~24 FPS

        # Find nearest grid position -- of the author's point (origin, y down), the one the
        # desktop's grid is laid over; the widget's corner is y-up and origin-free.
        gx, gy = self._gm_x(), self._gm_y()
        nearest_x = round(gx / self.grid_size) * self.grid_size
        nearest_y = round(gy / self.grid_size) * self.grid_size

        # Check if we're close enough to that grid position
        x_diff = abs(gx - nearest_x)
        y_diff = abs(gy - nearest_y)

        return x_diff <= tolerance and y_diff <= tolerance

    def snap_to_grid(self, grid=None):
        """Snap object to nearest grid position: the author's point (origin, y down), as the desktop
        snaps instance.x / instance.y. grid is the Snap to Grid action's size (else the object's)."""
        g = int(grid or self.grid_size) or 1
        self._set_gm_x(round(self._gm_x() / g) * g)
        self._set_gm_y(round(self._gm_y() / g) * g)
        self._update_position()

    def _check_wall_ahead(self, dx, dy):
        """Check if there's a wall in the direction we want to move"""
        if not self.scene:
            return False
        # Temporarily move to check position
        old_x, old_y = self.x, self.y
        self.x += dx
        self.y += dy

        # Check for collision with any solid object
        collision = False
        for other in self.scene.instances:
            if other != self and other.solid and self.check_collision(other):
                collision = True
                break

        # Restore position
        self.x, self.y = old_x, old_y

        return collision

    def stop_movement(self):
        """Stop all movement"""
        self.hspeed = 0
        self.vspeed = 0
        self.speed = 0

    def _move_grid(self, dx, dy):
        """Move by grid amount, checking for walls and pushable objects

        This method handles:
        1. Wall collision checking (prevents moving into walls)
        2. Box pushing (if the target has a pushable box)
        3. Position update

        Object transformations (e.g., box -> box_store) are handled by the
        IDE's collision event system, not by _move_grid.

        hspeed/vspeed should be set before calling this to indicate direction
        """
        # Check for wall collision
        if self._check_wall_ahead(dx, dy):
            self.hspeed = 0
            self.vspeed = 0
            return

        # Check for pushable/blocking objects at target position
        if not self.scene:
            return
        target_x = self.x + dx
        target_y = self.y + dy
        threshold = self.grid_size // 2

        for other in self.scene.instances[:]:  # Use slice copy since we may modify list
            if other == self:
                continue
            # Check if other object is at target position
            if (abs(other.x - target_x) < threshold and abs(other.y - target_y) < threshold):
                # Found object at target - check if it's pushable
                if other.pushable:
                    # Try to push the object
                    behind_x = other.x + dx
                    behind_y = other.y + dy

                    # Check if space behind is free
                    can_push = True
                    for blocker in self.scene.instances:
                        if blocker != self and blocker != other:
                            if (abs(blocker.x - behind_x) < threshold and
                                abs(blocker.y - behind_y) < threshold and
                                (blocker.solid or blocker.pushable)):
                                can_push = False
                                break

                    if can_push:
                        # Push the object
                        other.x += dx
                        other.y += dy
                        other._update_position()
                    else:
                        # Can't push - don't move
                        self.hspeed = 0
                        self.vspeed = 0
                        return
                elif other.solid:
                    # Solid blocking object - stop
                    self.hspeed = 0
                    self.vspeed = 0
                    return

        # Move the player
        self.x += dx
        self.y += dy
        self._update_position()

        # Clear speed after grid movement
        self.hspeed = 0
        self.vspeed = 0

    # Event handlers (to be overridden by subclasses)
    def on_create(self):
        """Called when instance is created"""
        pass

    def on_update(self, dt):
        """Called each frame"""
        pass

    def on_destroy(self):
        """Called when instance is destroyed"""
        pass

    def on_keyboard(self, key, scancode, codepoint, modifier):
        """Called when a key is pressed"""
        pass

    def on_keyboard_up(self, key, scancode):
        """Called when a key is released"""
        pass

    def destroy_at_position(self, x, y, radius=32, object_filter='all', relative=False):
        """Destroy matching instances within radius px of (x, y).

        Mirrors the IDE runtime's execute_destroy_at_position_action,
        excluding the caller. y is the author's (grows downward from the top).
        """
        if not self.scene:
            return
        # Author space throughout (y down from the sprite's top): the centre, and each
        # candidate's own y, so a relative offset and an absolute point mean the same as on desktop.
        cx = self._gm_x() + x if relative else x
        cy = self._gm_y() + y if relative else y
        for other in list(self.scene.instances):
            if other is self:
                continue
            if object_filter == 'solid' and not other.solid:
                continue
            if object_filter == 'non-solid' and other.solid:
                continue
            if object_filter not in ('all', 'any', 'solid', 'non-solid'):
                other_name = getattr(other, 'object_name', other.__class__.__name__)
                if other_name != object_filter and other.__class__.__name__ != object_filter:
                    continue
            dx = other._gm_x() - cx
            dy = other._gm_y() - cy
            in_range = (dx * dx + dy * dy <= radius * radius) if radius > 0 \
                else (dx == 0 and dy == 0)
            if in_range:
                self.scene.destroy_instance(other)

    def jump_to_random(self, snap_h=1, snap_v=1):
        """Move to a random room position (snapped), avoiding solids
        best-effort — mirrors the IDE runtime's execute_jump_to_random."""
        import random
        if not self.scene:
            return
        w = int(self.image_width or self.grid_size)
        h = int(self.image_height or self.grid_size)
        snap_h = max(1, int(snap_h or 1))
        snap_v = max(1, int(snap_v or 1))
        for _attempt in range(20):
            nx = random.randrange(0, max(1, int(self.scene.room_width) - w))
            ny = random.randrange(0, max(1, int(self.scene.room_height) - h))
            nx = (nx // snap_h) * snap_h
            ny = (ny // snap_v) * snap_v
            # nx/ny are the author's position (origin point, y down), as the desktop picks them
            self._set_gm_x(float(nx))
            self._set_gm_y(float(ny))
            self._update_position()
            blocked = False
            for other in self.scene.instances:
                if other is not self and other.solid and self.check_collision(other):
                    blocked = True
                    break
            if not blocked:
                break

    def _set_var_all(self, object_name, attr, value, relative=False):
        """set_variable applied to EVERY live instance of `object_name` (GameMaker's "Applies to":
        an object). y and vspeed are the author's (see _set_gm_y); a relative value is added to
        each instance's own current one."""
        if not self.scene:
            return
        for other in list(self.scene.instances):
            if getattr(other, 'object_name', other.__class__.__name__) != object_name:
                continue
            if attr == 'y':
                if relative:
                    other.y -= value
                else:
                    other._set_gm_y(value)
            elif attr == 'vspeed':
                if relative:
                    other.vspeed -= value
                else:
                    other.vspeed = -value
            elif relative:
                setattr(other, attr, getattr(other, attr, 0) + value)
            else:
                setattr(other, attr, value)

    def _var_of(self, object_name, attr):
        """The author's value of `attr` on the first live instance of `object_name` (test_variable
        with "Applies to" an object); None when there is none (the question is then false)."""
        for other in (self.scene.instances if self.scene else ()):
            if getattr(other, 'object_name', other.__class__.__name__) == object_name:
                if attr == 'y':
                    return other._gm_y()
                if attr == 'vspeed':
                    return -other.vspeed
                return getattr(other, attr, 0)
        return None

    def _gm_view(self, *target):
        """`self` -- or the one argument, e.g. a collision's `other` -- as the author's Python
        sees it: see _GmView. An explicit None stays None."""
        picked = target[0] if target else self
        return None if picked is None else _GmView(picked)

    def _script_game(self):
        """A minimal `game` API for execute_script/execute_code bodies,
        mapping the runtime GameRunner surface scripts/code commonly use
        onto the Kivy object model (score/lives/health, plus the collision
        helper). A method or attribute a script/code block uses that isn't
        here raises AttributeError, which the caller catches and logs —
        visible, not a silent no-op."""
        from main import _ScriptGameProxy
        return _ScriptGameProxy()

    def _check_key(self, key):
        """`keyboard.check(key)`/`keyboard.is_pressed(key)` binding for
        execute_code/execute_script — mirrors the desktop runtime's
        _ExecKeyboard (runtime/action_executor.py's execute_execute_code_
        action), which reads instance.keys_pressed (a per-instance SET of
        lowercase key-name strings). Kivy tracks held keys differently —
        self.scene.keys_pressed is a dict keyed by raw Kivy keycode int
        (see if_key_pressed's codegen) — so this adapts between the two:
        resolve the name to a keycode via the shared _KIVY_KEY_NAME_TO_CODE
        table (arrows/space/enter/escape/backspace/tab by name, single
        letters/digits via ord()), then check it against the scene's
        held-key dict. Returns False for an unrecognized key name rather
        than raising, matching a key that simply isn't held."""
        k = str(key).lower()
        code = _KIVY_KEY_NAME_TO_CODE.get(k)
        if code is None and len(k) == 1 and (k.isalpha() or k.isdigit()):
            code = ord(k)
        if code is None:
            return False
        return bool(self.scene.keys_pressed.get(code, False))

    def _cond(self, test):
        """A boolean expression condition, as the desktop answers one: an error while
        evaluating it (an unknown name, `other` outside a collision) is False."""
        try:
            return bool(test())
        except Exception:
            return False

    def _gm_x(self):
        """This instance's x in the author's space: the sprite's ORIGIN point, as the desktop runtime
        and the editor's expressions see it; self.x is the picture's left edge."""
        return self.x + getattr(self, '_xorigin', 0.0)

    def _set_gm_x(self, gm_x):
        """Place this instance at the author's x (its origin point): the inverse of _gm_x()."""
        self.x = self._kivy_x(gm_x)

    def _kivy_x(self, gm_x):
        """The widget x (picture's left edge) this instance has when its author's x is gm_x."""
        return gm_x - getattr(self, '_xorigin', 0.0)

    def _kivy_y(self, gm_y):
        """The widget y (picture's bottom edge, up) this instance has when its author's y is gm_y."""
        scene = self.scene
        if scene is None:
            return gm_y
        return scene.room_height - gm_y - (self.image_height or self.grid_size) + getattr(self, '_yorigin', 0.0)

    def _gm_y(self):
        """This instance's y in the author's space (down from the top, at the sprite's ORIGIN point),
        as the desktop runtime and the editor's expressions see it; self.y is Kivy's (up from the
        picture's BOTTOM)."""
        scene = self.scene
        if scene is None:
            return self.y
        return scene.room_height - self.y - (self.image_height or self.grid_size) + getattr(self, '_yorigin', 0.0)

    def _create_gm(self, name, x, gm_y):
        """Create an instance of `name` at the AUTHOR's position (y down from the sprite's TOP),
        whatever its own height: build it, then place it with _set_gm_y and make that its spawn
        point (jump_to_start returns there)."""
        if not self.scene:
            return None
        inst = self.scene.create_instance(name, x, 0)
        if inst is not None:
            inst._set_gm_x(x)
            inst._set_gm_y(gm_y)
            inst.xstart, inst.ystart = inst.x, inst.y
            sync = getattr(inst, '_update_position', None)
            if sync is not None:
                sync()                         # draw it there from the next frame, not where it was built
        return inst

    def _set_gm_y(self, gm_y):
        """Place this instance at the author's y (down from the sprite's TOP): the inverse of
        _gm_y(). set_variable y writes through it."""
        self.y = self._kivy_y(gm_y)

    # Mouse event key -> (kind, button, scope): the desktop's MOUSE_EVENT_KEYS
    # (runtime/input_handler.py), written in at export time. A key's handler is
    # the method on_<key>.
    _MOUSE_EVENT_KEYS = {mouse_event_keys}

    def _mouse_handlers(self):
        """[(kind, button, scope, method)] for this object's mouse events, found
        once per class (a child inherits its parent's)."""
        cls = type(self)
        found = cls.__dict__.get('_mouse_handlers_found')
        if found is None:
            found = []
            for key, (kind, button, scope) in GameObject._MOUSE_EVENT_KEYS.items():
                if getattr(cls, 'on_' + key, None) is not None:
                    found.append((kind, button, scope, 'on_' + key))
            cls._mouse_handlers_found = found
        return found

    def _point_over(self, mx, my):
        """Is the room point (mx, my) (y down) over this instance? The sprite's
        collision box (the opaque part of its first frame, or the box the sprite
        sets), as the desktop clicks it, placed where Kivy draws the picture.
        No sprite, nothing to be over: a click-anywhere controller uses the
        Global events."""
        scene = self.scene
        if scene is None or not self.has_sprite:
            return False
        width = float(self.image_width or self.grid_size)
        height = float(self.image_height or self.grid_size)
        top = scene.room_height - self.y - height      # the author's y: down from the top
        box = getattr(self, '_click_box', None)
        if not box:
            box = (0.0, 0.0, width, height)
        left, btop, right, bottom = box
        sx = getattr(self, 'scale_x', 1.0) or 1.0
        sy = getattr(self, 'scale_y', 1.0) or 1.0
        if sx == 1.0 and sy == 1.0:
            return (self.x + left <= mx < self.x + right
                    and top + btop <= my < top + bottom)
        # Scaled about the origin (the author's point), as the desktop's hit test.
        ox, oy = getattr(self, '_xorigin', 0.0), getattr(self, '_yorigin', 0.0)
        ax, ay = self.x + ox, top + oy
        x1, x2 = sorted((ax + (left - ox) * sx, ax + (right - ox) * sx))
        y1, y2 = sorted((ay + (btop - oy) * sy, ay + (bottom - oy) * sy))
        return x1 <= mx < x2 and y1 <= my < y2

    def _mouse_check(self, check):
        """if_condition mouse_check, as the desktop runtime answers it: which
        button is held, or whether the pointer is over this instance. "In region"
        has no region parameters in the editor, so it is never true."""
        scene = self.scene
        if scene is None:
            return False
        held = getattr(scene, '_mouse_buttons', ())
        if check == 'Left button pressed':
            return 'left' in held
        if check == 'Middle button pressed':
            return 'middle' in held
        if check == 'Right button pressed':
            return 'right' in held
        if check == 'Over object':
            pos = getattr(scene, '_mouse_pos', None)
            return pos is not None and self._point_over(pos[0], pos[1])
        return False

    def jump_to_start(self):
        """Reset to the spawn position, mirroring execute_jump_to_start."""
        self.x = self.xstart
        self.y = self.ystart
        self._update_position()

    def wrap_around_room(self, horizontal=True, vertical=True):
        """Wrap to the opposite edge when leaving the room, mirroring the IDE
        runtime's execute_wrap_around_room. self.x/self.y are GM room coords
        (y-down), so the runtime's edge tests port verbatim."""
        if not self.scene:
            return
        rw = int(self.scene.room_width)
        rh = int(self.scene.room_height)
        w = int(self.image_width or self.grid_size)
        h = int(self.image_height or self.grid_size)
        if horizontal:
            if self.x + w < 0:
                self.x = float(rw)
            elif self.x > rw:
                self.x = float(-w)
        if vertical:
            if self.y + h < 0:
                self.y = float(rh)
            elif self.y > rh:
                self.y = float(-h)
        self._update_position()

    # ---- Particle system + timelines (Tier 5.1/5.3) ----
    # Mirrors runtime/game_runner.py's GameInstance.update_particle_system/
    # update_timeline/render_particles and action_executor.py's
    # ActionExecutor._spawn_particles. Called every frame from the scene's
    # update(dt) loop (3d. PARTICLES & TIMELINE), not gated on step-event
    # authoring, so particles animate and timelines advance even for an
    # object with no Step event at all.

    def update_particle_system(self):
        ps = getattr(self, '_particle_system', None)
        if not ps:
            return
        for emitter in ps['emitters'].values():
            stream_type = emitter.get('stream_type')
            stream_count = emitter.get('stream_count', 0)
            if stream_type is None or not (stream_count > 0):
                continue
            ptype = ps['particle_types'].get(stream_type)
            if ptype is None:
                continue
            self._spawn_particles(ps, emitter, ptype, stream_count)

        surviving = []
        for particle in ps['particles']:
            particle['life'] -= 1
            if particle['life'] <= 0:
                continue
            angle_rad = math.radians(particle['direction'])
            particle['x'] += math.cos(angle_rad) * particle['speed']
            particle['y'] -= math.sin(angle_rad) * particle['speed']
            particle['size'] = max(0.0, particle['size'] + particle['size_increase'])
            surviving.append(particle)
        ps['particles'] = surviving

    def _spawn_particles(self, ps, emitter, ptype, number):
        import random
        for _ in range(int(number)):
            if emitter['shape'] == 'rectangle':
                px = emitter['x'] + random.uniform(-emitter['width'] / 2, emitter['width'] / 2)
                py = emitter['y'] + random.uniform(-emitter['height'] / 2, emitter['height'] / 2)
            elif emitter['shape'] == 'ellipse':
                angle = random.uniform(0, 360)
                radius_x = random.uniform(0, emitter['width'] / 2)
                radius_y = random.uniform(0, emitter['height'] / 2)
                px = emitter['x'] + radius_x * math.cos(math.radians(angle))
                py = emitter['y'] + radius_y * math.sin(math.radians(angle))
            elif emitter['shape'] == 'diamond':
                t = random.uniform(-1, 1)
                s = random.uniform(-1, 1) * (1 - abs(t))
                px = emitter['x'] + t * emitter['width'] / 2
                py = emitter['y'] + s * emitter['height'] / 2
            else:  # line
                t = random.uniform(-0.5, 0.5)
                px = emitter['x'] + t * emitter['width']
                py = emitter['y']
            size = random.uniform(ptype['size_min'], ptype['size_max'])
            speed = random.uniform(ptype['speed_min'], ptype['speed_max'])
            direction = random.uniform(ptype['direction_min'], ptype['direction_max'])
            life = random.randint(int(ptype['life_min']), int(ptype['life_max']))
            ps['particles'].append({{
                'x': px, 'y': py, 'size': size, 'size_increase': ptype['size_increase'],
                'speed': speed, 'direction': direction, 'life': life, 'max_life': life,
                'sprite': ptype['sprite'], 'color': ptype['color'], 'alpha': ptype['alpha'],
            }})

    def update_timeline(self):
        if getattr(self, 'timeline_running', False):
            speed = getattr(self, 'timeline_speed', 1.0)
            self.timeline_position = getattr(self, 'timeline_position', 0) + speed

    # ---- Particle + timeline ACTIONS (called from generated code, one
    # call per action -- codegen emits a single method call rather than
    # inline dict manipulation, mirroring _draw_minimap's own precedent for
    # actions too big for a one-line expression). Each mirrors the matching
    # execute_*_action in runtime/action_executor.py exactly. ----

    def create_particle_system(self, depth=0):
        self._particle_system = {{
            'depth': depth, 'particle_types': {{}}, 'emitters': {{}},
            'particles': [], 'next_type_id': 0, 'next_emitter_id': 0,
        }}

    def destroy_particle_system(self):
        self._particle_system = None

    def clear_particles(self):
        if self._particle_system:
            self._particle_system['particles'] = []

    def create_particle_type(self, sprite=None, size_min=1.0, size_max=1.0,
                             size_increase=0, color='#FFFFFF', alpha=1.0,
                             speed_min=0, speed_max=0, direction_min=0,
                             direction_max=360, life_min=100, life_max=100):
        if not self._particle_system:
            self._last_particle_type_id = -1
            return -1
        rgb = (255, 255, 255)
        if isinstance(color, str) and color.startswith('#'):
            try:
                hexc = color.lstrip('#')
                rgb = (int(hexc[0:2], 16), int(hexc[2:4], 16), int(hexc[4:6], 16))
            except (ValueError, IndexError):
                pass
        type_id = self._particle_system['next_type_id']
        self._particle_system['next_type_id'] += 1
        self._particle_system['particle_types'][type_id] = {{
            'sprite': sprite, 'size_min': size_min, 'size_max': size_max,
            'size_increase': size_increase, 'color': rgb, 'alpha': alpha,
            'speed_min': speed_min, 'speed_max': speed_max,
            'direction_min': direction_min, 'direction_max': direction_max,
            'life_min': life_min, 'life_max': life_max,
        }}
        self._last_particle_type_id = type_id
        return type_id

    def create_emitter(self, x=0, y=0, width=0, height=0, shape='rectangle'):
        if not self._particle_system:
            self._last_emitter_id = None
            return -1
        if shape not in ('rectangle', 'ellipse', 'diamond', 'line'):
            shape = 'rectangle'
        emitter_id = self._particle_system['next_emitter_id']
        self._particle_system['next_emitter_id'] += 1
        self._particle_system['emitters'][emitter_id] = {{
            'x': x, 'y': y, 'width': width, 'height': height, 'shape': shape,
            'stream_type': None, 'stream_count': 0,
        }}
        self._last_emitter_id = emitter_id
        return emitter_id

    def destroy_emitter(self):
        if not self._particle_system:
            return
        last_id = getattr(self, '_last_emitter_id', None)
        if last_id is not None and last_id in self._particle_system['emitters']:
            del self._particle_system['emitters'][last_id]
        self._last_emitter_id = None

    def burst_particles(self, particle_type=0, number=10):
        if not self._particle_system:
            return
        ptype = self._particle_system['particle_types'].get(particle_type)
        if ptype is None:
            return
        last_id = getattr(self, '_last_emitter_id', None)
        if last_id is None:
            return
        emitter = self._particle_system['emitters'].get(last_id)
        if emitter is None:
            return
        self._spawn_particles(self._particle_system, emitter, ptype, number)

    def stream_particles(self, particle_type=0, number=1):
        if not self._particle_system:
            return
        if particle_type not in self._particle_system['particle_types']:
            return
        last_id = getattr(self, '_last_emitter_id', None)
        if last_id is None:
            return
        emitter = self._particle_system['emitters'].get(last_id)
        if emitter is None:
            return
        emitter['stream_type'] = particle_type
        emitter['stream_count'] = number

    def set_timeline(self, timeline=None):
        self.timeline_index = timeline
        self.timeline_position = 0
        if not hasattr(self, 'timeline_speed'):
            self.timeline_speed = 1.0
        if not hasattr(self, 'timeline_running'):
            self.timeline_running = False

    def set_timeline_position(self, position=0, relative=False):
        current = getattr(self, 'timeline_position', 0)
        self.timeline_position = current + position if relative else position
        if self.timeline_position < 0:
            self.timeline_position = 0

    def set_timeline_speed(self, speed=1.0):
        self.timeline_speed = speed

    def start_timeline(self):
        self.timeline_running = True

    def pause_timeline(self):
        self.timeline_running = False

    def stop_timeline(self):
        self.timeline_running = False
        self.timeline_position = 0

    def render_particles(self):
        """Draw this instance's live particles via a dedicated
        InstructionGroup on self.canvas.after -- NOT self.canvas, which
        _redraw_frame clears and rebuilds on every sprite animation frame
        (the same reason _dq_group lives in .after too, right below)."""
        if self._particle_group is None:
            self._particle_group = InstructionGroup()
            self.canvas.after.add(self._particle_group)
        group = self._particle_group
        group.clear()
        ps = getattr(self, '_particle_system', None)
        if not ps or not ps['particles']:
            return
        room_h = self.scene.room_height if self.scene else 0
        for particle in ps['particles']:
            x = particle['x']
            y = room_h - particle['y']
            alpha = max(0.0, min(1.0, particle.get('alpha', 1.0)))
            sprite_name = particle.get('sprite')
            tex = None
            if sprite_name:
                path = SPRITE_PATHS.get(sprite_name, '')
                if path:
                    img = load_image(path)
                    if img is not None:
                        tex = img.texture
            if tex is not None:
                scale = max(0.01, particle.get('size', 1.0))
                w = max(1, tex.width * scale)
                h = max(1, tex.height * scale)
                group.add(Color(1, 1, 1, alpha))
                group.add(Rectangle(texture=tex, pos=(x - w / 2, y - h / 2), size=(w, h)))
            else:
                radius = max(1, particle.get('size', 1.0))
                color = particle.get('color', (255, 255, 255))
                group.add(Color(color[0] / 255.0, color[1] / 255.0, color[2] / 255.0, alpha))
                group.add(Ellipse(pos=(x - radius, y - radius), size=(radius * 2, radius * 2)))

    # ---- Draw-queue rendering (GameMaker draw event parity) ----

    @staticmethod
    def _dq_color(value):
        """Normalize a draw-queue color ((r,g,b[,a]) 0-255 or '#RRGGBB')
        to a Kivy rgba tuple of 0-1 floats."""
        try:
            if isinstance(value, str):
                hex_str = value[1:] if value.startswith('#') else value
                return (int(hex_str[0:2], 16) / 255.0,
                        int(hex_str[2:4], 16) / 255.0,
                        int(hex_str[4:6], 16) / 255.0, 1)
            r, g, b = value[0], value[1], value[2]
            a = value[3] if len(value) > 3 else 255
            return (r / 255.0, g / 255.0, b / 255.0, a / 255.0)
        except Exception:
            return (1, 1, 1, 1)

    @staticmethod
    def _dq_triangulate(points):
        """Split a simple polygon (3+ points, either winding, concave allowed) into
        triangles by ear clipping. Returns a list of (a, b, c) point triples; a degenerate
        polygon (zero area, or no ear found) yields a fan from the first point instead."""
        pts = [tuple(p) for p in points]
        n = len(pts)
        if n < 3:
            return []
        area2 = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1]
                    for i in range(n))
        if area2 == 0:
            return []
        order = list(range(n))
        if area2 < 0:
            order.reverse()                      # make it counter-clockwise

        def cross(o, a, b):
            return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

        def inside(p, a, b, c):
            return cross(a, b, p) >= 0 and cross(b, c, p) >= 0 and cross(c, a, p) >= 0

        tris = []
        while len(order) > 3:
            for k in range(len(order)):
                i0, i1, i2 = order[k - 1], order[k], order[(k + 1) % len(order)]
                a, b, c = pts[i0], pts[i1], pts[i2]
                if cross(a, b, c) <= 0:
                    continue                     # a reflex or flat corner is not an ear
                if any(inside(pts[j], a, b, c) for j in order if j not in (i0, i1, i2)):
                    continue                     # another vertex lies inside: not an ear
                tris.append((a, b, c))
                order.pop(k)
                break
            else:
                return [(pts[0], pts[i], pts[i + 1]) for i in range(1, n - 1)]
        tris.append(tuple(pts[i] for i in order))
        return tris

    # __PYGM_EXTENSION_BASE_CODE__
    def _render_draw_queue(self):
        """Render queued draw commands as Kivy canvas instructions.

        Commands use the IDE runtime's schema and room coordinates (y=0 at
        the TOP); this converts to Kivy's y-up frame via the room height.
        Mirrors GameRunner._process_draw_queue: rectangle / circle /
        ellipse / line / text / scaled_text; unknown types are skipped.
        The queue is cleared afterwards, matching the runtime.
        """
        if self._dq_group is None:
            self._dq_group = InstructionGroup()
            self.canvas.after.add(self._dq_group)
        group = self._dq_group
        group.clear()
        room_h = self.scene.room_height if self.scene else 0
        for cmd in self._draw_queue:
            try:
                self._dq_render_cmd(group, cmd, room_h)
            except Exception as exc:
                print(f"[ERROR] draw-queue {{cmd.get('type')}}: {{exc}}")
        self._draw_queue = []

    def _drain_sound_queue(self):
        """Play + clear sounds queued via self._sound_queue.append(...).

        Mirrors the desktop runtime's ActionExecutor._drain_sound_queue.
        Called once per frame per live instance from the scene's update()
        loop (not tied to on_draw, so it works for objects with no draw
        event too).
        """
        if not self._sound_queue:
            return
        from main import play_sound
        for item in self._sound_queue:
            if isinstance(item, dict):
                name = item.get('sound', '')
                volume = item.get('volume', 1.0)
            else:
                name = item
                volume = 1.0
            path = SOUND_PATHS.get(name, '')
            if path:
                play_sound(path, volume)
            else:
                print(f"[WARN] queued sound not found in export: {{name}}")
        self._sound_queue = []

    def _dq_render_cmd(self, group, cmd, room_h):
        """Render one draw-queue command dict into ``group``."""
        ctype = cmd.get('type')
        color = self._dq_color(cmd.get('color', '#FFFFFF'))
        if ctype == 'fill':
            # fill_color (Tier 3): whole-viewport fill, no room-coordinate
            # translation needed (the same rect either way).
            group.add(Color(*color))
            group.add(Rectangle(pos=(0, 0), size=(Window.width, Window.height)))
        elif ctype == 'rectangle':
            x1 = float(cmd.get('x1', 0))
            y1 = float(cmd.get('y1', 0))
            x2 = float(cmd.get('x2', 100))
            y2 = float(cmd.get('y2', 100))
            # Optional corner radius (the micro:bit panels and pads): clamped so it never
            # exceeds half the shorter side, which Kivy draws as a broken shape.
            radius = max(0.0, float(cmd.get('radius', 0) or 0))
            radius = min(radius, abs(x2 - x1) / 2.0, abs(y2 - y1) / 2.0)
            group.add(Color(*color))
            if cmd.get('filled', True):
                if radius > 0 and RoundedRectangle is not None:
                    group.add(RoundedRectangle(pos=(x1, room_h - y2),
                                               size=(x2 - x1, y2 - y1), radius=[radius]))
                else:
                    group.add(Rectangle(pos=(x1, room_h - y2),
                                        size=(x2 - x1, y2 - y1)))
            elif radius > 0:
                group.add(Line(rounded_rectangle=(x1, room_h - y2,
                                                  x2 - x1, y2 - y1, radius), width=1))
            else:
                group.add(Line(rectangle=(x1, room_h - y2,
                                          x2 - x1, y2 - y1), width=1))
        elif ctype == 'polygon':
            # A filled polygon (room coordinates, y down), concave allowed: split into
            # triangles because Kivy's Triangle is the only filled polygon primitive here.
            pts = [(float(p[0]), room_h - float(p[1])) for p in cmd.get('points', [])]
            group.add(Color(*color))
            if Triangle is not None:
                for tri in self._dq_triangulate(pts):
                    group.add(Triangle(points=[c for p in tri for c in p]))
        elif ctype == 'ellipse':
            x1 = float(cmd.get('x1', 0))
            y1 = float(cmd.get('y1', 0))
            x2 = float(cmd.get('x2', 100))
            y2 = float(cmd.get('y2', 100))
            group.add(Color(*color))
            if cmd.get('filled', True):
                group.add(Ellipse(pos=(x1, room_h - y2),
                                  size=(x2 - x1, y2 - y1)))
            else:
                group.add(Line(ellipse=(x1, room_h - y2,
                                        x2 - x1, y2 - y1), width=1))
        elif ctype == 'circle':
            x = float(cmd.get('x', 0))
            y = float(cmd.get('y', 0))
            radius = float(cmd.get('radius', 10))
            group.add(Color(*color))
            if cmd.get('filled', True):
                group.add(Ellipse(pos=(x - radius, room_h - y - radius),
                                  size=(2 * radius, 2 * radius)))
            else:
                group.add(Line(circle=(x, room_h - y, radius), width=1))
        elif ctype == 'line':
            group.add(Color(*color))
            group.add(Line(points=[float(cmd.get('x1', 0)),
                                   room_h - float(cmd.get('y1', 0)),
                                   float(cmd.get('x2', 100)),
                                   room_h - float(cmd.get('y2', 100))],
                           width=1))
        elif ctype == 'arrow':
            # Shaft + two tip segments, pre-computed by the draw_arrow
            # codegen (see code_generator.py) the same way the pygame
            # runtime's execute_draw_arrow_action pre-computes them.
            x1 = float(cmd.get('x1', 0))
            y1 = float(cmd.get('y1', 0))
            x2 = float(cmd.get('x2', 100))
            y2 = float(cmd.get('y2', 100))
            t1x = float(cmd.get('tip1_x', x2))
            t1y = float(cmd.get('tip1_y', y2))
            t2x = float(cmd.get('tip2_x', x2))
            t2y = float(cmd.get('tip2_y', y2))
            group.add(Color(*color))
            group.add(Line(points=[x1, room_h - y1, x2, room_h - y2], width=1))
            group.add(Line(points=[x2, room_h - y2, t1x, room_h - t1y], width=1))
            group.add(Line(points=[x2, room_h - y2, t2x, room_h - t2y], width=1))
        elif ctype in ('text', 'scaled_text'):
            style = cmd.get('font')
            if style:
                label = CoreLabel(text=str(cmd.get('text', '')), font_size=max(1, int(style[0])),
                                  bold=bool(style[1]), italic=bool(style[2]))
            else:
                label = CoreLabel(text=str(cmd.get('text', '')), font_size=18)
            label.refresh()
            texture = label.texture
            if texture is None:
                return
            width, height = texture.size
            if ctype == 'scaled_text':
                width = max(1, int(width * float(cmd.get('xscale', 1.0))))
                height = max(1, int(height * float(cmd.get('yscale', 1.0))))
            x = float(cmd.get('x', 0))
            y = float(cmd.get('y', 0))
            # Optional anchor: (x, y) is the text's centre / bottom-centre /
            # bottom-left instead of its top-left (micro:bit board labels).
            anchor = cmd.get('anchor')
            if anchor == 'center':
                x, y = x - width / 2.0, y - height / 2.0
            elif anchor == 'midbottom':
                x, y = x - width / 2.0, y - height
            elif anchor == 'bottomleft':
                y = y - height
            # CoreLabel glyphs are white; the Color instruction tints them.
            group.add(Color(*color))
            group.add(Rectangle(texture=texture,
                                pos=(x, room_h - y - height),
                                size=(width, height)))
        elif ctype == 'sprite':
            # draw_sprite: sprite resolved to its exported asset path at
            # code-generation time ('sprite_path' — structured actions), or
            # by name via SPRITE_PATHS for hand-authored execute_code draw
            # commands (which the code generator never sees); unknown
            # sprites skip.
            path = cmd.get('sprite_path') or SPRITE_PATHS.get(cmd.get('sprite_name'), '')
            img = load_image(path) if path else None
            if img is None:
                return
            x = float(cmd.get('x', 0))
            y = float(cmd.get('y', 0))
            tex = img.texture
            # Multi-frame sprite: crop the requested frame from the horizontal
            # strip, mirroring _redraw_frame. Until 2026-07-21 this drew the
            # whole spritesheet, ignoring subimage. Frame metadata is keyed by
            # asset path in SPRITE_META (same as _redraw_frame reads it).
            meta = SPRITE_META.get(path, {{}})
            frames = max(1, int(meta.get('frames', 1) or 1))
            if frames > 1:
                fw = int(meta.get('frame_width') or 0) or int(tex.width // frames)
                fh = int(meta.get('frame_height') or 0) or int(tex.height)
                idx = int(cmd.get('subimage', 0)) % frames
                tex = tex.get_region(idx * fw, 0, fw, fh)
            group.add(Color(1, 1, 1, 1))
            group.add(Rectangle(texture=tex,
                                pos=(x, room_h - y - tex.height),
                                size=(tex.width, tex.height)))
        elif ctype == 'lives':
            # draw_lives: one sprite per remaining life, left-to-right;
            # text fallback when no usable sprite (runtime _draw_lives).
            path = cmd.get('sprite_path') or ''
            img = load_image(path) if path else None
            count = max(0, int(cmd.get('count', 0)))
            x = float(cmd.get('x', 0))
            y = float(cmd.get('y', 0))
            scale = float(cmd.get('scale', 1.0) or 1.0)
            if img is not None:
                tex = img.texture
                tw = tex.width * scale
                th = tex.height * scale
                group.add(Color(1, 1, 1, 1))
                for i in range(count):
                    group.add(Rectangle(texture=tex,
                                        pos=(x + i * tw, room_h - y - th),
                                        size=(tw, th)))
            else:
                label = CoreLabel(text='Lives: ' + str(count), font_size=18)
                label.refresh()
                if label.texture is None:
                    return
                group.add(Color(1, 1, 1, 1))
                group.add(Rectangle(texture=label.texture,
                                    pos=(x, room_h - y - label.texture.size[1]),
                                    size=label.texture.size))
        elif ctype == 'background':
            # draw_background: background resolved by name via
            # BACKGROUND_PATHS (backgrounds are copied alongside sprites
            # into assets/images/ by _export_background, but kept in a
            # separate name->path map so a background can't collide with
            # a same-named sprite). 'tiled' repeats it across the room.
            path = cmd.get('background_path') or BACKGROUND_PATHS.get(cmd.get('background_name'), '')
            img = load_image(path) if path else None
            if img is None:
                return
            x = float(cmd.get('x', 0))
            y = float(cmd.get('y', 0))
            tex = img.texture
            bw, bh = tex.width, tex.height
            group.add(Color(1, 1, 1, 1))
            if cmd.get('tiled'):
                # Mirrors the desktop runtime's _draw_background tiling math
                # (screen.get_width/height there -> Window.width/height here).
                screen_w = Window.width
                screen_h = Window.height
                start_x = (x % bw) - bw if x < 0 else (x % bw)
                if start_x > 0:
                    start_x -= bw
                start_y = (y % bh) - bh if y < 0 else (y % bh)
                if start_y > 0:
                    start_y -= bh
                cy = start_y
                while cy < screen_h:
                    cx = start_x
                    while cx < screen_w:
                        group.add(Rectangle(texture=tex, pos=(cx, room_h - cy - bh), size=(bw, bh)))
                        cx += bw
                    cy += bh
            else:
                group.add(Rectangle(texture=tex, pos=(x, room_h - y - bh), size=(bw, bh)))
        elif ctype == 'health_bar':
            # draw_health_bar: filled back rect, filled health-proportion
            # rect on top, unfilled border — mirrors runtime._draw_health_bar.
            x1 = float(cmd.get('x1', 0))
            y1 = float(cmd.get('y1', 0))
            x2 = float(cmd.get('x2', 100))
            y2 = float(cmd.get('y2', 20))
            health = float(cmd.get('health', 100))
            back_color = self._dq_color(cmd.get('back_color', '#FF0000'))
            bar_color = self._dq_color(cmd.get('bar_color', '#00FF00'))
            bar_w = x2 - x1
            bar_h = y2 - y1
            pos = (x1, room_h - y2)
            group.add(Color(*back_color))
            group.add(Rectangle(pos=pos, size=(bar_w, bar_h)))
            health_w = bar_w * max(0.0, min(100.0, health)) / 100.0
            if health_w > 0:
                group.add(Color(*bar_color))
                group.add(Rectangle(pos=pos, size=(health_w, bar_h)))
            group.add(Color(0, 0, 0, 1))
            group.add(Line(rectangle=(x1, room_h - y2, bar_w, bar_h), width=1))
'''

        # Format the template with actual values
        code_formatted = code.format(
            grid_size=self.grid_size,
            key_map_items=repr(list(_KIVY_KEY_NAME_TO_CODE.items())),
            mouse_event_keys=repr(dict(MOUSE_EVENT_KEYS)),
        )
        code_formatted = self._inject_extension_base_code(code_formatted)

        output_file = self.output_path / "game" / "objects" / "base_object.py"
        output_file.write_text(code_formatted, encoding="utf-8")

    def _generate_object(self, obj_name: str, obj_data: Dict, pushable: bool = False):
        """Generate a specific object class"""
        class_name = self._get_object_class_name(obj_name)

        # Get object properties
        sprite_name = obj_data.get('sprite', '')
        solid = obj_data.get('solid', False)
        visible = obj_data.get('visible', True)
        # GameMaker draw depth: higher = drawn first (further back).
        depth = obj_data.get('depth', 0)
        persistent = obj_data.get('persistent', False)
        # "Stay destroyed" opt-in: once destroyed, doesn't respawn on a
        # room restart (L17, docs/FULL_AUDIT_2026-09-07.md -- desktop's
        # own GameRunner._destroyed_memory, ported here).
        remember_destroyed = obj_data.get('remember_destroyed', False)

        # Object-level properties an extension reads off its instances (OBJECT_ATTRS, e.g.
        # micro:bit's microbit_scale / microbit_keyboard): baked in as attributes. Plain JSON
        # scalars only -- repr() of a bool/number/str is a safe Python literal.
        extension_attrs = ""
        for _key in extension_object_attrs():
            _value = obj_data.get(_key)
            if isinstance(_value, (bool, int, float, str)):
                extension_attrs += f"        self.{_key} = {_value!r}" + chr(10)

        # Get sprite file path if sprite is set
        sprite_path = ""
        if sprite_name:
            sprites = self.project_data.get('assets', {}).get('sprites', {})
            if sprite_name in sprites:
                sprite_file = sprites[sprite_name].get('file_path', '')
                if sprite_file:
                    sprite_path = f"assets/images/{_exported_asset_filename(sprite_name, sprite_file)}"

        # Generate event handlers from object's events
        events = obj_data.get('events', [])

        logger.debug(f"    Raw events for {obj_name}: {type(events).__name__}")

        # Handle different event storage formats
        if isinstance(events, dict):
            # Events stored as dict/OrderedDict - convert to list
            logger.debug(f"    Converting events dict to list for {obj_name}")
            logger.debug(f"    Event keys in dict: {list(events.keys())}")
            events_list = []
            for event_key, event_data in events.items():
                logger.debug(f"      Processing event '{event_key}': {type(event_data).__name__}")
                if isinstance(event_data, dict):
                    logger.debug(f"        Event data keys: {list(event_data.keys())}")

                    # Special handling for keyboard events
                    if event_key == 'keyboard':
                        # Keyboard events have sub-events for each key
                        # Each key (right, left, up, down) has its own actions
                        for key_name, key_data in event_data.items():
                            if isinstance(key_data, dict) and 'actions' in key_data:
                                # Create a keyboard event for this specific key
                                key_event = {
                                    'event_type': 'keyboard',
                                    'key_name': key_name,
                                    'actions': key_data.get('actions', []),
                                }
                                events_list.append(key_event)
                                logger.debug(f"        Added keyboard sub-event for '{key_name}' with {len(key_event['actions'])} actions")
                    elif event_key == 'keyboard_press':
                        # Keyboard_press events fire once per key press (not continuously)
                        # Keys are named press_down, press_left, press_right, press_up
                        for key_name, key_data in event_data.items():
                            if isinstance(key_data, dict) and 'actions' in key_data:
                                actions = key_data.get('actions', [])
                                if actions:  # Only add if there are actual actions
                                    # Map press_down -> down, press_left -> left, etc.
                                    normalized_key = key_name.replace('press_', '') if key_name.startswith('press_') else key_name
                                    key_event = {
                                        'event_type': 'keyboard_press',
                                        'key_name': normalized_key,
                                        'actions': actions,
                                    }
                                    events_list.append(key_event)
                                    logger.debug(f"        Added keyboard_press sub-event for '{key_name}' -> '{normalized_key}' with {len(actions)} actions")
                    elif event_key == 'keyboard_release':
                        # keyboard_release events fire once when a key is let go.
                        # Keys may be named release_left etc. or plain left.
                        for key_name, key_data in event_data.items():
                            if isinstance(key_data, dict) and 'actions' in key_data:
                                actions = key_data.get('actions', [])
                                if actions:
                                    normalized_key = key_name.replace('release_', '') if key_name.startswith('release_') else key_name
                                    key_event = {
                                        'event_type': 'keyboard_release',
                                        'key_name': normalized_key,
                                        'actions': actions,
                                    }
                                    events_list.append(key_event)
                                    logger.debug(f"        Added keyboard_release sub-event for '{key_name}' -> '{normalized_key}' with {len(actions)} actions")
                    elif event_key == 'mouse' and 'actions' not in event_data:
                        # The old nested form (mouse -> left_button ...), read by the
                        # desktop too: each becomes the flat key with the same meaning.
                        for name, sub in event_data.items():
                            flat = NESTED_MOUSE_TO_FLAT.get(name)
                            if flat and isinstance(sub, dict) and sub.get('actions'):
                                events_list.append({**sub, 'event_type': flat})
                    elif event_key == 'alarm' and 'actions' not in event_data:
                        # Alarms nested as the block editors save them (alarm -> alarm_N); the
                        # desktop runtime reads this form too. Each becomes its own alarm_N event.
                        for alarm_key, alarm_data in event_data.items():
                            if isinstance(alarm_data, dict) and alarm_data.get('actions') and alarm_key.startswith('alarm_'):
                                events_list.append({**alarm_data, 'event_type': alarm_key})
                    elif event_key.startswith('alarm_') and isinstance(events.get('alarm'), dict) \
                            and (events['alarm'].get(event_key) or {}).get('actions'):
                        pass                       # the nested alarm wins, as on the desktop (game_runner)
                    else:
                        # Regular event - add the event type if not present
                        if 'event_type' not in event_data:
                            event_data['event_type'] = event_key
                        events_list.append(event_data)
                        actions_count = len(event_data.get('actions', []))
                        logger.debug(f"        Added event with type: {event_data.get('event_type')} ({actions_count} actions)")
                elif isinstance(event_data, list):
                    # Event data is already a list of event dicts
                    logger.debug(f"        Event data is a list with {len(event_data)} items")
                    for evt in event_data:
                        if isinstance(evt, dict):
                            if 'event_type' not in evt:
                                evt['event_type'] = event_key
                            events_list.append(evt)
                else:
                    logger.debug(f"        Warning: Skipping event '{event_key}' - data is {type(event_data).__name__}")
            events = events_list
            logger.debug(f"    Final events list has {len(events)} event(s)")
        elif not isinstance(events, list):
            logger.debug(f"    Warning: events for {obj_name} is {type(events).__name__}, converting to empty list")
            events = []

        # Show what events we're working with
        if events:
            logger.debug(f"    Processing {len(events)} event(s):")
            for i, evt in enumerate(events[:3]):  # Show first 3
                if isinstance(evt, dict):
                    logger.debug(f"      Event {i}: type={evt.get('event_type')}, actions={len(evt.get('actions', []))}")

        event_methods = self._generate_event_methods(obj_name, events)

        # Generate sprite line
        if sprite_path:
            sprite_line = f"self.set_sprite('{sprite_path}')"
        else:
            sprite_line = "pass"

        code = '''#!/usr/bin/env python3
"""
Object: {obj_name}
Generated from PyGameMaker IDE
"""

from objects.base_object import GameObject
from kivy.core.window import Window


class {class_name}(GameObject):
    """Game object: {obj_name}"""

    def __init__(self, scene, x=0, y=0, **kwargs):
        super().__init__(scene, x, y, **kwargs)

        self.solid = {solid}
        self.visible = {visible}
        self.persistent = {persistent}
        self.remember_destroyed = {remember_destroyed}
        self.pushable = {pushable}
        self.depth = {depth}
        self.object_name = "{obj_name}"
        self.object_ancestry = {object_ancestry}
{extension_attrs}
        # Set sprite
        {sprite_line}

{event_methods}
'''

        # Format the template with actual values
        code_formatted = code.format(
            obj_name=obj_name,
            class_name=class_name,
            solid=solid,
            visible=visible,
            persistent=persistent,
            remember_destroyed=remember_destroyed,
            pushable=pushable,
            depth=depth,
            sprite_line=sprite_line,
            extension_attrs=extension_attrs,
            object_ancestry=repr(tuple(getattr(self, '_object_ancestry', {}).get(
                obj_name, (obj_name.lower(),)))),
            event_methods=event_methods
        )

        output_file = (self.output_path / "game" / "objects" /
                       f"{self._get_object_module_name(obj_name)}.py")
        output_file.write_text(code_formatted, encoding="utf-8")

    def _generate_event_methods(self, obj_name: str, events: List[Dict]) -> str:
        """Generate event handler methods from event data"""
        methods = []

        logger.debug(f"    _generate_event_methods called with {len(events)} events")

        # Filter out any non-dict events (malformed data)
        valid_events = []
        for i, event in enumerate(events):
            if isinstance(event, dict):
                logger.debug(f"      Event {i}: {event.get('event_type', 'unknown')} (key: {event.get('key_name', 'N/A')}) with {len(event.get('actions', []))} actions")
                valid_events.append(event)
            else:
                logger.debug(f"      Warning: Skipping malformed event in {obj_name}: {type(event).__name__}")

        events = valid_events

        if not events:
            logger.debug("      No valid events found, returning pass")
            return "    pass\n"

        # Group keyboard events together (but NOT nokey - that's handled separately)
        keyboard_events = [e for e in events if e.get('event_type') == 'keyboard' and e.get('key_name') and e.get('key_name') != 'nokey']
        keyboard_press_events = [e for e in events if e.get('event_type') == 'keyboard_press' and e.get('key_name')]
        keyboard_release_events = [e for e in events if e.get('event_type') == 'keyboard_release' and e.get('key_name')]
        nokey_events = [e for e in events if e.get('event_type') == 'keyboard' and e.get('key_name') == 'nokey']
        other_events = [e for e in events if not (e.get('event_type') in ['keyboard', 'keyboard_press', 'keyboard_release'] and e.get('key_name'))]

        # Generate consolidated keyboard handler if there are keyboard events (continuous checking)
        if keyboard_events:
            logger.debug(f"      Generating consolidated keyboard handler for {len(keyboard_events)} key(s)")
            keyboard_method = self._generate_keyboard_handler(keyboard_events)
            methods.append(keyboard_method)

        # Generate keyboard_press handler if there are keyboard_press events (one-shot per press)
        if keyboard_press_events:
            logger.debug(f"      Generating keyboard_press handler for {len(keyboard_press_events)} key(s)")
            keyboard_press_method = self._generate_keyboard_press_handler(keyboard_press_events)
            methods.append(keyboard_press_method)

        # Generate keyboard_release handler -> on_keyboard_up (the scene
        # dispatches on_key_up to instance.on_keyboard_up). Without this the
        # release actions (e.g. stop_movement on key-up in the platformer
        # samples) were silently dropped (M35).
        if keyboard_release_events:
            logger.debug(f"      Generating keyboard_release handler for {len(keyboard_release_events)} key(s)")
            keyboard_release_method = self._generate_keyboard_release_handler(keyboard_release_events)
            methods.append(keyboard_release_method)

        # Generate on_nokey method for nokey events
        if nokey_events:
            logger.debug("      Generating nokey handler")
            nokey_event = nokey_events[0]  # There should only be one nokey event
            actions = nokey_event.get('actions', [])
            if actions:
                action_code = self._generate_action_code(obj_name, actions, nokey_event)
                nokey_method = '''    def on_nokey(self):
        """Event handler: keyboard nokey (no keys pressed)"""
{action_code}
'''.format(action_code=action_code)
                methods.append(nokey_method)

        # Generate other event handlers
        for event in other_events:
            event_type = event.get('event_type', '')
            actions = event.get('actions', [])

            # An EMPTY collision event still matters: it is what makes a solid block the pair
            # (_collision_event_exists_with looks for the method), as on the desktop and in HTML5.
            # Skipping it let the raycast examples' player, whose wall events are deliberately
            # empty, walk through walls on Android/iOS (found 2026-12-26).
            if not actions and not (event_type == 'collision' or event_type.startswith('collision_with_')):
                continue

            # Map event types to method names
            method_name = self._get_event_method_name(event)
            if not method_name:
                from export.Kivy.code_generator import note_unsupported_event
                logger.warning(f"Unsupported event '{event_type}' on {obj_name}: its actions are skipped")
                note_unsupported_event(event_type)
                continue

            # Generate method signature
            if event_type == 'keyboard':
                params = "self, key, scancode, codepoint, modifier"
            elif event_type == 'keyboard_up':
                params = "self, key, scancode"
            elif event_type.startswith('not_collision_with_'):
                params = "self"
            elif event_type == 'collision' or event_type.startswith('collision_with_'):
                params = "self, other"
            elif event_type in ['step', 'draw', 'begin_step', 'end_step']:
                # The scene calls on_begin_step(dt) / on_end_step(dt) like
                # on_update(dt). Generated as (self) until 2026-11-20, every
                # call raised TypeError, which update() swallowed -- abandoning
                # the rest of that frame (a begin step: nearly all of it).
                params = "self, dt"
            else:
                params = "self"

            # Generate action code
            action_code = self._generate_action_code(obj_name, actions, event)

            method = '''    def {method_name}({params}):
        """Event handler: {event_type}"""
{action_code}
'''.format(method_name=method_name, params=params, event_type=event_type, action_code=action_code)
            methods.append(method)

        # Two generators can target the same method name (e.g. the grid
        # keyboard handler and a step event both emit on_update; keyboard and
        # keyboard_press both emit on_keyboard). Python keeps only the LAST
        # def, silently shadowing the earlier one. Merge same-named methods
        # into one so neither body is lost (M37).
        methods = self._merge_duplicate_methods(methods)

        return '\n'.join(methods) if methods else "    pass\n"

    def _merge_duplicate_methods(self, methods: List[str]) -> List[str]:
        """Merge generated method bodies that share a def name.

        Same-named event methods always share a signature here (on_update ->
        self, dt; on_keyboard -> the press signature), so the bodies can be
        concatenated under a single def without argument conflicts.
        """
        import re

        order = []          # preserves first-seen order: ('method', name) | ('raw', text)
        grouped = {}        # name -> [method_text, ...]
        for m in methods:
            match = re.search(r'def\s+(\w+)\s*\(', m)
            if not match:
                order.append(('raw', m))
                continue
            name = match.group(1)
            if name not in grouped:
                grouped[name] = []
                order.append(('method', name))
            grouped[name].append(m)

        result = []
        for kind, key in order:
            if kind == 'raw':
                result.append(key)
            elif len(grouped[key]) == 1:
                result.append(grouped[key][0])
            else:
                result.append(self._merge_method_bodies(grouped[key]))
        return result

    @staticmethod
    def _merge_method_bodies(texts: List[str]) -> str:
        """Combine several same-named method texts into one def."""
        first_lines = texts[0].rstrip('\n').split('\n')
        header = [first_lines[0]]  # the def line
        body_start = 1
        if body_start < len(first_lines) and first_lines[body_start].strip().startswith('"""'):
            header.append(first_lines[body_start])  # keep the first docstring
            body_start = 1  # docstrings are dropped per-body below

        bodies = []
        for text in texts:
            lines = text.rstrip('\n').split('\n')
            j = 1
            if j < len(lines) and lines[j].strip().startswith('"""'):
                j += 1
            body = lines[j:]
            non_empty = [ln for ln in body if ln.strip()]
            # Skip a body that is just 'pass' when other bodies have content.
            if len(non_empty) == 1 and non_empty[0].strip() == 'pass':
                continue
            bodies.extend(body)

        if not any(ln.strip() for ln in bodies):
            bodies = ['        pass']
        return '\n'.join(header + bodies) + '\n'

    def _generate_keyboard_handler(self, keyboard_events: List[Dict]) -> str:
        """Generate a consolidated keyboard handler for all key-specific events"""
        # For grid-based movement games, keyboard input should be handled in the step event
        # NOT in keyboard handlers, to avoid conflicts and wall-phasing issues

        # Check if ANY keyboard event uses grid-based movement. The marker is
        # if_on_grid specifically — keying off plain set_hspeed/set_vspeed
        # (M36) misfired on platformers, replacing free motion with grid
        # snapping and discarding every non-speed action (jump, sprite flip,
        # collision checks). Plain speed-setting keyboard events now generate
        # the normal handler, which keeps all their actions.
        uses_grid_movement = False
        for event in keyboard_events:
            actions = event.get('actions', [])
            for action in actions:
                if isinstance(action, dict):
                    action_type = action.get('action_type', action.get('action', ''))
                    if action_type == 'if_on_grid':
                        uses_grid_movement = True
                        break
            if uses_grid_movement:
                break

        # If using grid movement, generate step-based keyboard checking instead
        if uses_grid_movement:
            return self._generate_grid_keyboard_handler(keyboard_events)

        # Otherwise, generate the normal HELD keyboard handler.
        #
        # Named on_keyboard_held, not on_keyboard, for two reasons:
        #   1. GameMaker's `keyboard` event fires every FRAME while the key is
        #      down (runtime/game_runner.py's _process_held_keys). Kivy's
        #      on_key_down fires once per press plus OS auto-repeat, so binding
        #      these actions there gave stuttering, repeat-rate movement instead
        #      of continuous motion. The scene now calls this once per held key
        #      per frame.
        #   2. `keyboard_press` (one-shot) ALSO generated a method called
        #      on_keyboard, so an object with both a held and a press event had
        #      one silently shadow the other -- last def wins.
        key_map = _KIVY_KEY_MAP

        anykey_events = [e for e in keyboard_events
                         if str(e.get('key_name', '')).lower() == 'anykey']
        keyed_events = [e for e in keyboard_events
                        if str(e.get('key_name', '')).lower() != 'anykey']

        code_lines = []
        if keyed_events:
            # Emitted only when there is a specific key to match. An object
            # that listens on anykey alone would otherwise get an empty
            # handler called once per held key per frame, forever.
            code_lines.append("    def on_keyboard_held(self, key):")
            code_lines.append('        """Handle a key that is currently held down (fires every frame)"""')

        for i, event in enumerate(keyed_events):
            key_name = event.get('key_name', '')
            actions = event.get('actions', [])
            key_code = key_map.get(str(key_name).lower(), '0')  # case-insensitive: samples write 'N'/'P' as well as 'r'

            if_keyword = "if" if i == 0 else "elif"
            code_lines.append(f"        {if_keyword} key == {key_code}:  # {key_name}")

            if actions:
                generator = ActionCodeGenerator(base_indent=3, sprite_paths=self.sprite_path_map, sound_paths=self.sound_path_map, background_paths=self.background_path_map, scripts=self.scripts_map, extension_data=self.project_data.get('_extension_data', {}))
                for action in actions:
                    if isinstance(action, dict):
                        generator.process_action(action, 'keyboard')
                    elif isinstance(action, str) and action.strip():
                        generator.add_line(action)

                action_code = generator.get_code()
                if action_code.strip():
                    code_lines.append(action_code)
                else:
                    code_lines.append("            pass")
            else:
                code_lines.append("            pass")

        # `anykey` fires every frame while ANY key is held -- the mirror of
        # nokey. It used to fall through key_map.get(..., '0') and compile to
        # `if key == 0:`, which no real keycode ever matches, so the handler was
        # dead code. That is issue 6 of the 2026-08-16 pass: maze_4's start
        # screen advances on `anykey -> next_room`, so the exported game showed
        # its background and no key would start it.
        if anykey_events:
            if code_lines:
                code_lines.append("")
            code_lines.append("    def on_keyboard_anykey(self):")
            code_lines.append('        """Handle any key being held (fires every frame)"""')
            actions = anykey_events[0].get('actions', [])
            if actions:
                generator = ActionCodeGenerator(
                    base_indent=2, sprite_paths=self.sprite_path_map,
                    sound_paths=self.sound_path_map,
                    background_paths=self.background_path_map,
                    scripts=self.scripts_map,
                    extension_data=self.project_data.get('_extension_data', {}))
                for action in actions:
                    if isinstance(action, dict):
                        generator.process_action(action, 'keyboard')
                    elif isinstance(action, str) and action.strip():
                        generator.add_line(action)
                action_code = generator.get_code()
                code_lines.append(action_code if action_code.strip()
                                  else "        pass")
            else:
                code_lines.append("        pass")

        return '\n'.join(code_lines)

    def _generate_grid_keyboard_handler(self, keyboard_events: List[Dict]) -> str:
        """Generate an on_update method that checks keyboard state for grid-based movement

        Grid movement logic:
        - When on a grid position, check keys and set movement direction
        - When NOT on grid, continue moving until we reach a grid position
        - Track whether keys are released mid-movement with _want_to_stop flag
        """
        # Extract speed values from the keyboard events
        speed_values = {'right': 4, 'left': -4, 'up': 4, 'down': -4}
        for event in keyboard_events:
            key_name = event.get('key_name', '')
            actions = event.get('actions', [])
            for action in actions:
                if isinstance(action, dict):
                    action_type = action.get('action_type', action.get('action', ''))
                    if action_type == 'if_on_grid':
                        params = action.get('parameters', {})
                        then_actions = params.get('then_actions', [])
                        for inner in then_actions:
                            if isinstance(inner, dict):
                                inner_type = inner.get('action_type', inner.get('action', ''))
                                inner_params = inner.get('parameters', {})
                                if inner_type == 'set_hspeed' and key_name in ['right', 'left']:
                                    speed_values[key_name] = inner_params.get('value', 4)
                                elif inner_type == 'set_vspeed' and key_name in ['up', 'down']:
                                    # Flip for Kivy coordinates
                                    val = inner_params.get('value', 4)
                                    speed_values[key_name] = -val if isinstance(val, (int, float)) else val
                    elif action_type == 'set_hspeed' and key_name in ['right', 'left']:
                        params = action.get('parameters', {})
                        speed_values[key_name] = params.get('value', 4)
                    elif action_type == 'set_vspeed' and key_name in ['up', 'down']:
                        params = action.get('parameters', {})
                        val = params.get('value', 4)
                        speed_values[key_name] = -val if isinstance(val, (int, float)) else val

        code_lines = []
        code_lines.append("    def on_update(self, dt):")
        code_lines.append('        """Step event with keyboard checking for grid-based movement"""')
        code_lines.append("")
        code_lines.append("        # Initialize grid movement state if not present")
        code_lines.append("        if not hasattr(self, '_grid_target_x'):")
        code_lines.append("            self._grid_target_x = None  # Target grid X position")
        code_lines.append("            self._grid_target_y = None  # Target grid Y position")
        code_lines.append("            self._grid_moving = False   # Currently moving to a target")
        code_lines.append("")
        code_lines.append("        # Check if any movement key is currently pressed")
        code_lines.append("        key_right = self.scene.keys_pressed.get(275, False)")
        code_lines.append("        key_left = self.scene.keys_pressed.get(276, False)")
        code_lines.append("        key_up = self.scene.keys_pressed.get(273, False)")
        code_lines.append("        key_down = self.scene.keys_pressed.get(274, False)")
        code_lines.append("        any_key_pressed = key_right or key_left or key_up or key_down")
        code_lines.append("")
        code_lines.append("        grid = self.grid_size")
        code_lines.append("")
        code_lines.append("        # If we're currently moving to a target, check if we've reached it")
        code_lines.append("        if self._grid_moving:")
        code_lines.append("            reached_x = True")
        code_lines.append("            reached_y = True")
        code_lines.append("            ")
        code_lines.append("            # Check X target")
        code_lines.append("            if self._grid_target_x is not None:")
        code_lines.append("                if self.hspeed > 0 and self.x >= self._grid_target_x:")
        code_lines.append("                    self.x = self._grid_target_x")
        code_lines.append("                    reached_x = True")
        code_lines.append("                elif self.hspeed < 0 and self.x <= self._grid_target_x:")
        code_lines.append("                    self.x = self._grid_target_x")
        code_lines.append("                    reached_x = True")
        code_lines.append("                elif self.hspeed != 0:")
        code_lines.append("                    reached_x = False")
        code_lines.append("            ")
        code_lines.append("            # Check Y target")
        code_lines.append("            if self._grid_target_y is not None:")
        code_lines.append("                if self.vspeed > 0 and self.y >= self._grid_target_y:")
        code_lines.append("                    self.y = self._grid_target_y")
        code_lines.append("                    reached_y = True")
        code_lines.append("                elif self.vspeed < 0 and self.y <= self._grid_target_y:")
        code_lines.append("                    self.y = self._grid_target_y")
        code_lines.append("                    reached_y = True")
        code_lines.append("                elif self.vspeed != 0:")
        code_lines.append("                    reached_y = False")
        code_lines.append("            ")
        code_lines.append("            # If we've reached the target, check if we should continue or stop")
        code_lines.append("            if reached_x and reached_y:")
        code_lines.append("                self._update_position()")
        code_lines.append("                # Check if the same direction key is still held - continue moving")
        code_lines.append("                continue_moving = False")
        code_lines.append("                if self.hspeed > 0 and key_right:")
        code_lines.append("                    self._grid_target_x = self.x + grid")
        code_lines.append("                    continue_moving = True")
        code_lines.append("                elif self.hspeed < 0 and key_left:")
        code_lines.append("                    self._grid_target_x = self.x - grid")
        code_lines.append("                    continue_moving = True")
        code_lines.append("                elif self.vspeed > 0 and key_up:")
        code_lines.append("                    self._grid_target_y = self.y + grid")
        code_lines.append("                    continue_moving = True")
        code_lines.append("                elif self.vspeed < 0 and key_down:")
        code_lines.append("                    self._grid_target_y = self.y - grid")
        code_lines.append("                    continue_moving = True")
        code_lines.append("                ")
        code_lines.append("                if not continue_moving:")
        code_lines.append("                    # Stop moving")
        code_lines.append("                    self.hspeed = 0")
        code_lines.append("                    self.vspeed = 0")
        code_lines.append("                    self._grid_moving = False")
        code_lines.append("                    self._grid_target_x = None")
        code_lines.append("                    self._grid_target_y = None")
        code_lines.append("")
        code_lines.append("        # If not moving, check for new movement input")
        code_lines.append("        if not self._grid_moving and any_key_pressed:")
        code_lines.append("            # Snap to nearest grid position first (in case we're slightly off)")
        code_lines.append("            snap_x = round(self.x / grid) * grid")
        code_lines.append("            snap_y = round(self.y / grid) * grid")
        code_lines.append("            self.x = snap_x")
        code_lines.append("            self.y = snap_y")
        code_lines.append("            ")
        code_lines.append("            # Set target based on key pressed (priority: right, left, up, down)")
        code_lines.append("            if key_right:")
        code_lines.append("                self._grid_target_x = snap_x + grid")
        code_lines.append("                self._grid_target_y = snap_y")
        code_lines.append(f"                self.hspeed = {abs(speed_values.get('right', 4))}")
        code_lines.append("                self.vspeed = 0")
        code_lines.append("                self._grid_moving = True")
        code_lines.append("            elif key_left:")
        code_lines.append("                self._grid_target_x = snap_x - grid")
        code_lines.append("                self._grid_target_y = snap_y")
        code_lines.append(f"                self.hspeed = -{abs(speed_values.get('left', 4))}")
        code_lines.append("                self.vspeed = 0")
        code_lines.append("                self._grid_moving = True")
        code_lines.append("            elif key_up:")
        code_lines.append("                self._grid_target_x = snap_x")
        code_lines.append("                self._grid_target_y = snap_y + grid")
        code_lines.append("                self.hspeed = 0")
        code_lines.append(f"                self.vspeed = {abs(speed_values.get('up', 4))}")
        code_lines.append("                self._grid_moving = True")
        code_lines.append("            elif key_down:")
        code_lines.append("                self._grid_target_x = snap_x")
        code_lines.append("                self._grid_target_y = snap_y - grid")
        code_lines.append("                self.hspeed = 0")
        code_lines.append(f"                self.vspeed = -{abs(speed_values.get('down', 4))}")
        code_lines.append("                self._grid_moving = True")
        code_lines.append("")

        return '\n'.join(code_lines)

    def _generate_keyboard_press_handler(self, keyboard_press_events: List[Dict]) -> str:
        """Generate an on_keyboard handler for keyboard_press events (one-shot per key press)

        Unlike keyboard events which check continuously, keyboard_press fires once per key press.
        This is ideal for Sokoban-style grid movement where each press moves one cell.
        """
        key_map = _KIVY_KEY_MAP

        code_lines = []
        code_lines.append("    def on_keyboard(self, key, scancode, codepoint, modifier):")
        code_lines.append('        """Handle keyboard press events (one-shot per press)"""')

        for i, event in enumerate(keyboard_press_events):
            key_name = event.get('key_name', '')
            actions = event.get('actions', [])
            key_code = key_map.get(str(key_name).lower(), '0')  # case-insensitive: samples write 'N'/'P' as well as 'r'

            if_keyword = "if" if i == 0 else "elif"
            code_lines.append(f"        {if_keyword} key == {key_code}:  # {key_name}")

            if actions:
                # Generate action code for this key press
                generator = ActionCodeGenerator(base_indent=3, sprite_paths=self.sprite_path_map, sound_paths=self.sound_path_map, background_paths=self.background_path_map, scripts=self.scripts_map, extension_data=self.project_data.get('_extension_data', {}))
                for action in actions:
                    if isinstance(action, dict):
                        generator.process_action(action, 'keyboard_press')
                    elif isinstance(action, str) and action.strip():
                        generator.add_line(action)

                action_code = generator.get_code()
                if action_code.strip():
                    code_lines.append(action_code)
                else:
                    code_lines.append("            pass")
            else:
                code_lines.append("            pass")

        return '\n'.join(code_lines)

    def _generate_keyboard_release_handler(self, keyboard_release_events: List[Dict]) -> str:
        """Generate an on_keyboard_up handler for keyboard_release events.

        The scene binds Window on_key_up -> on_keyboard_up(key, scancode) and
        dispatches it to each instance, so release actions land here.
        """
        key_map = _KIVY_KEY_MAP

        code_lines = []
        code_lines.append("    def on_keyboard_up(self, key, scancode):")
        code_lines.append('        """Handle keyboard release events"""')

        for i, event in enumerate(keyboard_release_events):
            key_name = event.get('key_name', '')
            actions = event.get('actions', [])
            key_code = key_map.get(str(key_name).lower(), '0')  # case-insensitive: samples write 'N'/'P' as well as 'r'

            if_keyword = "if" if i == 0 else "elif"
            code_lines.append(f"        {if_keyword} key == {key_code}:  # {key_name}")

            if actions:
                generator = ActionCodeGenerator(base_indent=3, sprite_paths=self.sprite_path_map, sound_paths=self.sound_path_map, background_paths=self.background_path_map, scripts=self.scripts_map, extension_data=self.project_data.get('_extension_data', {}))
                for action in actions:
                    if isinstance(action, dict):
                        generator.process_action(action, 'keyboard_release')
                    elif isinstance(action, str) and action.strip():
                        generator.add_line(action)

                action_code = generator.get_code()
                if action_code.strip():
                    code_lines.append(action_code)
                else:
                    code_lines.append("            pass")
            else:
                code_lines.append("            pass")

        return '\n'.join(code_lines)

    def _get_event_method_name(self, event: Dict) -> str:
        """Get the method name for an event - GAMEMAKER 7.0 COMPLETE"""
        event_type = event.get('event_type', '')

        # Handle negated collision events: not_collision_with_obj_name
        if event_type.startswith('not_collision_with_'):
            collision_obj = event_type.replace('not_collision_with_', '')
            return f"on_not_collision_{collision_obj.lower()}"

        # Handle collision events with specific format: collision_with_obj_name
        if event_type.startswith('collision_with_'):
            # Extract object name from collision_with_obj_name
            collision_obj = event_type.replace('collision_with_', '')
            return f"on_collision_{collision_obj.lower()}"

        # Handle alarm events (alarm_0 through alarm_11)
        if event_type.startswith('alarm_'):
            return f"on_{event_type}"  # on_alarm_0, on_alarm_1, etc.

        # Map event types to method names (GAMEMAKER 7.0 COMPLETE)
        event_map = {
            'create': 'on_create',
            'step': 'on_update',
            'begin_step': 'on_begin_step',
            'end_step': 'on_end_step',
            'destroy': 'on_destroy',
            'keyboard': 'on_keyboard',
            'keyboard_press': 'on_keyboard_press',
            'keyboard_release': 'on_keyboard_release',
            'keyboard_up': 'on_keyboard_up',  # Legacy name
            'draw': 'on_draw',
            'draw_gui': 'on_draw_gui',
            'room_start': 'on_room_start',
            'room_end': 'on_room_end',
            'animation_end': 'on_animation_end',
            'no_more_lives': 'on_no_more_lives',
            'no_more_health': 'on_no_more_health',
            'game_start': 'on_game_start',
            'game_end': 'on_game_end',
            'outside_room': 'on_outside_room',
            'intersect_boundary': 'on_intersect_boundary',
        }

        if event_type == 'collision':
            collision_obj = event.get('collision_object', 'object')
            return f"on_collision_{collision_obj.lower()}"

        # Every mouse event (the desktop's table): each key its own on_<key>
        # method, so an object may have both the over-the-instance and the
        # Global version of an event. The scene dispatches them by the table.
        if event_type in MOUSE_EVENT_KEYS:
            return f"on_{event_type}"

        if event_type not in event_map:
            from export.Kivy.code_generator import extension_event_methods
            return extension_event_methods().get(event_type, '')
        return event_map.get(event_type, '')

    def _generate_action_code(self, obj_name: str, actions: List[Dict], event: Dict) -> str:
        """Generate Python code from action list - WITH BLOCK SYSTEM"""
        event_type = event.get('event_type', '')

        if not actions:
            return "        pass"

        logger.debug(f"        _generate_action_code: {len(actions)} actions for event {event_type}")

        # Use the new ActionCodeGenerator for proper block/indentation handling
        generator = ActionCodeGenerator(base_indent=2, sprite_paths=self.sprite_path_map, sound_paths=self.sound_path_map, background_paths=self.background_path_map, scripts=self.scripts_map, extension_data=self.project_data.get('_extension_data', {}))

        for i, action in enumerate(actions):
            logger.debug(f"          Action {i}: {type(action).__name__}")

            if isinstance(action, dict):
                action_type = action.get('action_type', action.get('action', ''))
                logger.debug(f"            Type: '{action_type}'")

                # Process action with block system
                generator.process_action(action, event_type)

            elif isinstance(action, str):
                # String action - add as raw code
                logger.debug(f"            String action: '{action[:80]}'")
                if action.strip():
                    generator.add_line(action)

        # Get the generated code
        code = generator.get_code()

        # CRITICAL: Always return valid Python code with at least 'pass'
        if not code or not code.strip():
            logger.debug(f"          Warning: No code generated for event {event_type}, using 'pass'")
            return "        pass"

        return code

    def _generate_utils(self):
        """Generate utility functions file"""
        code = '''#!/usr/bin/env python3
"""
Game Utility Functions
Helper functions for the game
"""

from kivy.core.image import Image as CoreImage
import os
import sys


_image_cache = {}
_base_path = None


def get_base_path():
    """Get the base path for assets, handling PyInstaller frozen executables"""
    global _base_path
    if _base_path is not None:
        return _base_path

    if getattr(sys, 'frozen', False):
        # Running as compiled executable (PyInstaller)
        # Assets are in _MEIPASS/game/
        _base_path = os.path.join(sys._MEIPASS, 'game')
    else:
        # Running as script - use the directory containing this file
        _base_path = os.path.dirname(os.path.abspath(__file__))

    return _base_path


def get_asset_path(relative_path):
    """Get absolute path to an asset file"""
    base = get_base_path()
    return os.path.join(base, relative_path)


def load_image(path):
    """Load an image with caching"""
    if path in _image_cache:
        return _image_cache[path]

    # Convert relative path to absolute path
    abs_path = get_asset_path(path)

    try:
        if os.path.exists(abs_path):
            img = CoreImage(abs_path)
            _image_cache[path] = img
            return img
        else:
            print(f"[WARN] Image not found: {abs_path}")
            print(f"       Base path: {get_base_path()}")
            print(f"       Relative path: {path}")
    except Exception as e:
        print(f"[ERROR] Failed to load image {abs_path}: {e}")

    return None


def clear_image_cache():
    """Clear the image cache"""
    global _image_cache
    _image_cache.clear()
'''

        output_file = self.output_path / "game" / "utils.py"
        output_file.write_text(code, encoding="utf-8")

    def _generate_buildozer_spec(self):
        """Generate buildozer.spec for Android builds"""
        project_name = self.project_data.get('name', 'MyGame')
        package_name = project_name.lower().replace(' ', '')

        spec = '''[app]
title = {project_name}
package.name = {package_name}
package.domain = org.pygamemaker

source.dir = ./game
source.include_exts = py,png,jpg,wav,mp3,ogg

version = 1.0

requirements = python3,kivy

orientation = landscape
fullscreen = 1

[buildozer]
log_level = 2
warn_on_root = 1
'''

        # Format the template with actual values
        spec_formatted = spec.format(
            project_name=project_name,
            package_name=package_name
        )

        output_file = self.output_path / "buildozer.spec"
        output_file.write_text(spec_formatted, encoding="utf-8")

    def _generate_requirements(self):
        """Generate requirements.txt"""
        requirements = '''kivy>=2.1.0
'''

        output_file = self.output_path / "requirements.txt"
        output_file.write_text(requirements, encoding="utf-8")

    def _generate_readme(self):
        """Generate README with instructions"""
        project_name = self.project_data.get('name', 'MyGame')

        readme = '''# {project_name}

Exported from PyGameMaker IDE

## Running the Game

### Desktop (Linux/Mac/Windows)

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Run the game:
   ```bash
   cd game
   python3 main.py
   ```

### Android

1. Install Buildozer:
   ```bash
   pip install buildozer
   ```

2. Build APK:
   ```bash
   buildozer android debug
   ```

3. The APK will be in `bin/` directory

## Controls

Use arrow keys or WASD for movement.

## Project Structure

- `game/` - Main game code
  - `main.py` - Application entry point
  - `utils.py` - Utility functions
  - `objects/` - Game object classes
  - `scenes/` - Game scenes/rooms
  - `assets/` - Game assets (images, sounds)
- `buildozer.spec` - Android build configuration
- `requirements.txt` - Python dependencies

## Notes

This game was created with PyGameMaker IDE, a GameMaker-inspired
game development environment for Python.
'''

        # Format the template with actual values
        readme_formatted = readme.format(project_name=project_name)

        output_file = self.output_path / "README.md"
        output_file.write_text(readme_formatted, encoding="utf-8")

    @staticmethod
    def _safe_room_dim(value, default):
        """Clamp a room width/height to a sane positive int. An explicit
        0 / negative / non-numeric dimension (corrupt or foreign-imported
        project) reaches the Android scaler's min(screen/game) division and
        raises ZeroDivisionError at startup — the pygame runtime clamps via
        _sane_room_dimension, so mirror that here (KA-L2)."""
        try:
            v = int(value)
        except (TypeError, ValueError):
            return default
        return v if v >= 1 else default

    @staticmethod
    def _get_room_module_name(room_name: str) -> str:
        """Python module name for a room's scene file: non-identifier
        characters become underscores ("level 1" -> "level_1"), matching
        _get_object_module_name. ROOM_ORDER / ROOM_CLASSES keep the ORIGINAL
        room name as the lookup key; only the scene filename, its import,
        and the class identifier are sanitized (KA-H1)."""
        import re
        sanitized = re.sub(r'\W', '_', room_name)
        if not sanitized or sanitized[0].isdigit():
            sanitized = f"room_{sanitized}"
        return sanitized

    def _project_room_speed(self):
        """settings.room_speed as the desktop reads it (GameRunner: int,
        clamped to 1..240, default 60), as a float literal for the export."""
        speed = (self.project_data.get('settings') or {}).get('room_speed')
        try:
            speed = max(1, min(240, int(speed)))
        except (TypeError, ValueError, OverflowError):
            speed = 60
        return float(speed)

    def _get_room_class_name(self, room_name: str) -> str:
        """Convert a room name to a valid PascalCase class identifier.

        Sanitizes first: a room named "level 1" (space) or "1_intro"
        (leading digit) — common in GMK imports, like maze_3's "obj
        trigger" object — otherwise emitted `class Level 1(Widget):` /
        `scenes/level 1.py`, a SyntaxError that broke the whole export."""
        cls = ''.join(
            word.capitalize()
            for word in self._get_room_module_name(room_name).split('_') if word)
        # A punctuation-only name reduces to all-underscores -> empty class
        # name -> `class (Widget):` SyntaxError (KA-L1).
        return cls or 'Room'

    @staticmethod
    def _get_object_module_name(obj_name: str) -> str:
        """Python module name for an object: non-identifier characters
        become underscores ("obj trigger" -> "obj_trigger"). Registry keys
        and create_instance lookups keep the ORIGINAL name; only module
        filenames / import statements / class names need sanitizing."""
        import re
        sanitized = re.sub(r'\W', '_', obj_name)
        if not sanitized or sanitized[0].isdigit():
            sanitized = f"obj_{sanitized}"
        return sanitized

    def _get_object_class_name(self, obj_name: str) -> str:
        """Convert object name to a valid PascalCase class identifier.

        Sanitizes first: a GMK import can name an object "obj trigger" (maze_3
        did until 2026-12-05), which used to emit `class Obj trigger` — a
        SyntaxError that made the whole Kivy export unimportable.
        """
        cls = ''.join(
            word.capitalize()
            for word in self._get_object_module_name(obj_name).split('_') if word)
        # A punctuation-only name reduces to all-underscores -> empty class
        # name -> `class (GameObject):` SyntaxError (KA-L1).
        return cls or 'Obj'


def export_to_kivy(project_data: Dict[str, Any], project_path: Path,
                   output_path: Path) -> bool:
    """
    Export a PyGameMaker project to Kivy format

    Args:
        project_data: Project data dictionary
        project_path: Path to project directory
        output_path: Output directory for export

    Returns:
        True if export successful, False otherwise
    """
    exporter = KivyExporter(project_data, project_path, output_path)
    return exporter.export()
