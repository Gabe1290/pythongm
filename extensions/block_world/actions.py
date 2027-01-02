#!/usr/bin/env python3
"""Action SCHEMAS the Block World extension contributes to the IDE.

Phase 2a of docs/VOXEL_WORLD_PLAN.md (deleted): one action, enable_block_world_view,
mirroring extensions/raycast_2_5d/actions.py's enable_raycast_view -- the
minimal camera/config plumbing the renderer (renderer.py) needs to know
which room to claim and how to project it. Handlers are in handlers.py (the
PluginExecutor class). The loader merges this into ACTION_TYPES at startup.
"""
from events.action_types import ActionType, ActionParameter

from .state import BLOCK_TYPES, DEFAULT_COLUMNS, DEFAULT_RENDER_DISTANCE

# Offered as a dropdown rather than a typed string: these are the block ids
# the CC0 texture registry actually knows, and a typo would otherwise be a
# silent no-op at runtime.
_BLOCK_CHOICES = sorted(BLOCK_TYPES)

PLUGIN_ACTIONS = {
    "enable_block_world_view": ActionType(
        name="enable_block_world_view",
        display_name="Enable Block World View",
        description="Render the room as a first-person voxel view (single "
                    "layer) instead of the top-down view",
        category="3D View",
        icon="🧱",
        parameters=[
            ActionParameter(name="enable", display_name="Enable", param_type="boolean",
                default_value=True,
                description="On = first-person block view; off = normal top-down"),
            ActionParameter(name="camera_object", display_name="Camera Object",
                param_type="object", default_value="", required=False,
                description="Object whose position + facing angle is the camera "
                            "(blank = the object running this action)"),
            ActionParameter(name="z_layer", display_name="Layer", param_type="number",
                default_value=0, required=False,
                description="Which world layer to render (Phase 2a renders exactly "
                            "one layer -- no looking up/down yet)"),
            ActionParameter(name="fov", display_name="Field of View", param_type="number",
                default_value=66, required=False, description="Horizontal FOV in degrees"),
            ActionParameter(name="render_distance", display_name="Render Distance",
                param_type="number", default_value=DEFAULT_RENDER_DISTANCE,
                required=False,
                description="Max ray length in grid cells (lower = faster; "
                            "distance fog hides where the world ends)"),
            ActionParameter(name="cell_size", display_name="Cell Size", param_type="number",
                default_value=32, required=False,
                description="Grid cell size in pixels (match the block-placement grid)"),
            ActionParameter(name="columns", display_name="Columns", param_type="number",
                default_value=DEFAULT_COLUMNS, required=False,
                description="Screen columns to raycast (lower = faster/chunkier)"),
            ActionParameter(name="fog", display_name="Distance Fog",
                param_type="boolean", default_value=True, required=False,
                description="Fade distant blocks into the sky so the edge of "
                            "the view looks like haze instead of a hard cut. "
                            "Off restores the old flat look"),
            ActionParameter(name="fog_color", display_name="Fog Color",
                param_type="color", default_value="", required=False,
                description="Colour the distance fades to; empty follows the "
                            "Sky Color (a cave might want its own)"),
            ActionParameter(name="wall_color", display_name="Fallback Block Color",
                param_type="color", default_value="#8a8a8a", required=False,
                description="Flat colour used only if Textured Blocks is off"),
            ActionParameter(name="floor_color", display_name="Floor Color", param_type="color",
                default_value="#3a2f1c", required=False,
                description="Flat floor colour (Phase 2a has no floor texturing yet)"),
            ActionParameter(name="ceiling_color", display_name="Ceiling Color", param_type="color",
                default_value="#87CEEB", required=False,
                description="Flat ceiling/sky colour (Phase 2a has no sky yet)"),
            ActionParameter(name="pitch", display_name="Look Angle",
                param_type="number", default_value=0, required=False,
                description="Degrees to look up (+) or down (-); 0 is level"),
            ActionParameter(name="wall_textured", display_name="Textured Blocks",
                param_type="boolean", default_value=True, required=False,
                description="Off forces flat block colours even though real "
                            "textures are available"),
            ActionParameter(name="top_cast_res", display_name="Top/Bottom Detail",
                param_type="number", default_value=4, required=False,
                description="Top/bottom face texture detail: rows sampled per N "
                            "screen rows (higher = faster + chunkier, 0 = flat "
                            "average colour instead of texture)"),
            ActionParameter(name="eye_height", display_name="Eye Height",
                param_type="number", default_value=1.5, required=False,
                description="Camera height above the layer it stands on, in "
                            "cells (1.5 = a two-block-tall body, needed to see "
                            "the top of a block on your own layer and stack "
                            "onto it)"),
            ActionParameter(name="gravity", display_name="Gravity",
                param_type="number", default_value=0, required=False,
                description="Downward acceleration in cells/step^2 for the "
                            "Jump action + gravity/falling (Tier 7a). 0 "
                            "(default) keeps Move And Collide's original "
                            "instant-footing behaviour with no jumping; a "
                            "typical value is around 0.04"),
            ActionParameter(name="inventory", display_name="Inventory",
                param_type="boolean", default_value=False, required=False,
                description="On = Break Block picks up what it breaks and "
                            "Place Block consumes from that inventory "
                            "(Tier 7c); off (default) = unlimited creative-"
                            "mode placing, unchanged from before Tier 7c"),
            ActionParameter(name="generate", display_name="Generate Terrain",
                param_type="boolean", default_value=False, required=False,
                description="On = procedurally generate rolling terrain "
                            "around the camera as it explores (Tier 7e), "
                            "using Seed below; off (default) = only "
                            "hand-placed/loaded blocks exist, unchanged "
                            "from before Tier 7e"),
            ActionParameter(name="seed", display_name="Seed",
                param_type="number", default_value=0, required=False,
                description="World seed for Generate Terrain -- the same "
                            "seed always produces the same terrain on this "
                            "target. Ignored unless Generate Terrain is on"),
        ]
    ),

    "place_block": ActionType(
        name="place_block",
        display_name="Place Block",
        description="Put a block in the empty cell the camera is looking at "
                    "-- unlimited unless Enable Block World View's "
                    "Inventory is on, which draws from what Break Block "
                    "has picked up",
        category="3D View",
        icon="🧱",
        parameters=[
            ActionParameter(name="block", display_name="Block", param_type="choice",
                default_value="stone", choices=_BLOCK_CHOICES,
                description="Which kind of block to place"),
            ActionParameter(name="reach", display_name="Reach", param_type="number",
                default_value=5, required=False,
                description="How many cells ahead you can build, in grid cells"),
        ]
    ),

    "set_look_pitch": ActionType(
        name="set_look_pitch",
        display_name="Look Up / Down",
        description="Tilt the block-world view up or down",
        category="3D View",
        icon="🔭",
        parameters=[
            ActionParameter(name="pitch", display_name="Angle", param_type="number",
                default_value=0,
                description="Degrees to look up (+) or down (-); 0 is level"),
            ActionParameter(name="relative", display_name="Relative",
                param_type="boolean", default_value=False, required=False,
                description="On = add to the current angle, for a look control "
                            "you can hold down; off = set it outright"),
        ]
    ),

    "break_block": ActionType(
        name="break_block",
        display_name="Break Block",
        description="Remove the block the camera is looking at -- also "
                    "picks it up into the calling instance's inventory if "
                    "Enable Block World View's Inventory is on, and refuses "
                    "if the block is protected (Set Block Protection) and "
                    "the required key isn't in inventory",
        category="3D View",
        icon="⛏️",
        parameters=[
            ActionParameter(name="reach", display_name="Reach", param_type="number",
                default_value=5, required=False,
                description="How many cells ahead you can reach, in grid cells"),
        ]
    ),

    "set_block_protection": ActionType(
        name="set_block_protection",
        display_name="Set Block Protection",
        description="Require a specific block type in inventory before "
                    "Break Block can remove a chosen block type -- call "
                    "once per protected type, needs Enable Block World "
                    "View's Inventory on or the requirement can never be "
                    "satisfied",
        category="3D View",
        icon="🔒",
        parameters=[
            ActionParameter(name="block_type", display_name="Protected Block",
                param_type="choice", default_value="diamond_block",
                choices=_BLOCK_CHOICES,
                description="Which block type becomes protected"),
            ActionParameter(name="required_key", display_name="Required Key",
                param_type="choice", default_value="gold_block",
                choices=_BLOCK_CHOICES,
                description="Which block type must be in inventory to break it"),
        ]
    ),

    "set_block_reward": ActionType(
        name="set_block_reward",
        display_name="Set Block Reward",
        description="Award score when Break Block successfully removes a "
                    "chosen block type -- call once per rewarded type "
                    "(e.g. in the room's create event, right after Enable "
                    "Block World View). A mine-to-collect ore/gem block: "
                    "place it in the terrain, register its reward, and "
                    "breaking it awards the points automatically.",
        category="3D View",
        icon="💎",
        parameters=[
            ActionParameter(name="block_type", display_name="Rewarded Block",
                param_type="choice", default_value="diamond_block",
                choices=_BLOCK_CHOICES,
                description="Which block type awards score when broken"),
            ActionParameter(name="points", display_name="Points",
                param_type="number", default_value=10,
                description="Score awarded per block of this type broken"),
        ]
    ),

    "set_crafting_recipe": ActionType(
        name="set_crafting_recipe",
        display_name="Set Crafting Recipe",
        description="Register a recipe Craft Item can use -- call once per "
                    "output type (e.g. in the room's create event, right "
                    "after Enable Block World View). Up to three input "
                    "slots; leave slots 2/3 blank if the recipe only needs "
                    "one or two",
        category="3D View",
        icon="🛠️",
        parameters=[
            ActionParameter(name="output", display_name="Output Block",
                param_type="choice", default_value="brick",
                choices=_BLOCK_CHOICES,
                description="Which block type this recipe produces"),
            ActionParameter(name="output_count", display_name="Output Count",
                param_type="number", default_value=1,
                description="How many of Output Block one craft produces"),
            ActionParameter(name="input_1", display_name="Input 1",
                param_type="choice", default_value="stone",
                choices=_BLOCK_CHOICES,
                description="First required block type"),
            ActionParameter(name="input_1_count", display_name="Input 1 Count",
                param_type="number", default_value=1,
                description="How many of Input 1 the recipe consumes"),
            ActionParameter(name="input_2", display_name="Input 2",
                param_type="choice", default_value="", required=False,
                choices=[""] + _BLOCK_CHOICES,
                description="Second required block type (blank = unused)"),
            ActionParameter(name="input_2_count", display_name="Input 2 Count",
                param_type="number", default_value=1, required=False,
                description="How many of Input 2 the recipe consumes"),
            ActionParameter(name="input_3", display_name="Input 3",
                param_type="choice", default_value="", required=False,
                choices=[""] + _BLOCK_CHOICES,
                description="Third required block type (blank = unused)"),
            ActionParameter(name="input_3_count", display_name="Input 3 Count",
                param_type="number", default_value=1, required=False,
                description="How many of Input 3 the recipe consumes"),
        ]
    ),

    "craft_item": ActionType(
        name="craft_item",
        display_name="Craft Item",
        description="Attempt to craft a registered recipe's output from "
                    "the calling instance's inventory -- all-or-nothing: "
                    "consumes every input at once, or nothing at all if "
                    "any input is short. Silent no-op if no recipe is "
                    "registered for Output, or Enable Block World View's "
                    "Inventory parameter isn't on",
        category="3D View",
        icon="⚗️",
        parameters=[
            ActionParameter(name="output", display_name="Output Block",
                param_type="choice", default_value="brick",
                choices=_BLOCK_CHOICES,
                description="Which registered recipe to attempt, by its "
                            "output block type"),
        ]
    ),

    "select_hotbar_slot": ActionType(
        name="select_hotbar_slot",
        display_name="Select Hotbar Slot",
        description="Choose which block the hotbar has selected, for "
                    "place_block to build with -- bind Place Block's Block "
                    "parameter to the expression \"hotbar_block\" to use it",
        category="3D View",
        icon="🔢",
        parameters=[
            ActionParameter(name="index", display_name="Slot", param_type="number",
                default_value=0,
                description="Hotbar slot index, wrapping around at either end"),
            ActionParameter(name="relative", display_name="Relative",
                param_type="boolean", default_value=False, required=False,
                description="On = add to the current slot, for cycling with "
                            "[ ] / scroll-wheel style controls; off = jump to it"),
        ]
    ),

    "move_and_collide": ActionType(
        name="move_and_collide",
        display_name="Move And Collide",
        description="Move this step, checked against the block grid, with "
                    "automatic footing (step up one block, drop any "
                    "distance) -- the camera's z_layer follows if this is "
                    "the block-world camera",
        category="3D View",
        icon="🚶",
        parameters=[
            ActionParameter(name="dx", display_name="Dx", param_type="number",
                default_value=0,
                description="How far to move on x this step, in pixels"),
            ActionParameter(name="dy", display_name="Dy", param_type="number",
                default_value=0,
                description="How far to move on y this step, in pixels"),
            ActionParameter(name="collide", display_name="Collide",
                param_type="boolean", default_value=True, required=False,
                description="Off ignores the block grid entirely (flying/debug)"),
        ]
    ),

    "apply_gravity": ActionType(
        name="apply_gravity",
        display_name="Apply Gravity",
        description="Continuous falling/landing physics for the block-world "
                    "camera -- bind in the Step event (not a keyboard-held "
                    "event) so it runs every frame regardless of movement "
                    "input. No-op unless Enable Block World View's Gravity "
                    "parameter is set above 0",
        category="3D View",
        icon="⬇️",
        parameters=[],
    ),

    "jump": ActionType(
        name="jump",
        display_name="Jump",
        description="Give the block-world camera upward velocity -- only "
                    "while standing on solid ground (no double/air jumps). "
                    "Needs Gravity configured (Enable Block World View) and "
                    "Apply Gravity bound in the Step event, or nothing "
                    "brings it back down",
        category="3D View",
        icon="⬆️",
        parameters=[
            ActionParameter(name="speed", display_name="Jump Speed",
                param_type="number", default_value=0.35, required=False,
                description="Initial upward velocity, in cells/step"),
        ]
    ),

    "draw_block_world_hud": ActionType(
        name="draw_block_world_hud",
        display_name="Draw Block World HUD",
        description="Draw a crosshair plus a hotbar strip (the selected "
                    "slot highlighted, with a count on each slot once "
                    "Inventory is on) -- call from the player/camera "
                    "object's own Draw event",
        category="3D View",
        icon="🧰",
        parameters=[
            ActionParameter(name="slot_size", display_name="Slot Size",
                param_type="number", default_value=40, required=False,
                description="Width and height of each hotbar slot, in pixels"),
            ActionParameter(name="gap", display_name="Slot Gap", param_type="number",
                default_value=6, required=False,
                description="Space between hotbar slots, in pixels"),
            ActionParameter(name="margin_bottom", display_name="Bottom Margin",
                param_type="number", default_value=16, required=False,
                description="Space between the hotbar and the bottom of the screen"),
            ActionParameter(name="back_color", display_name="Slot Color",
                param_type="color", default_value="#202020", required=False,
                description="Fill colour of an unselected slot"),
            ActionParameter(name="selected_color", display_name="Selected Slot Color",
                param_type="color", default_value="#ffd040", required=False,
                description="Fill colour of the currently selected slot"),
            ActionParameter(name="border_color", display_name="Border Color",
                param_type="color", default_value="#ffffff", required=False,
                description="Outline colour of every slot"),
            ActionParameter(name="text_color", display_name="Text Color",
                param_type="color", default_value="#ffffff", required=False,
                description="Colour of each slot's block-type label"),
            ActionParameter(name="crosshair_size", display_name="Crosshair Size",
                param_type="number", default_value=12, required=False,
                description="Width and height of the centre crosshair, in pixels"),
            ActionParameter(name="crosshair_color", display_name="Crosshair Color",
                param_type="color", default_value="#ffffff", required=False,
                description="Colour of the centre crosshair"),
        ]
    ),

    "load_block_world": ActionType(
        name="load_block_world",
        display_name="Load Block World",
        description="Load a pre-authored world (blocks placed by a generator "
                    "or hand-authored file) into the current room, replacing "
                    "whatever blocks are there",
        category="3D View",
        icon="📂",
        parameters=[
            ActionParameter(name="data_file", display_name="Data File",
                param_type="string", default_value="",
                description="Path to a block-world JSON file, relative to the "
                            "project folder (e.g. blocks/room1.json)"),
        ]
    ),
}
