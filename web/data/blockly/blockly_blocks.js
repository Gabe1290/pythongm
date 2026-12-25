/**
 * PyGameMaker Blockly Block Definitions
 * All custom block types for visual programming
 */

// Complete list of all available keys for the key selector
var ALL_KEYS = [
    // Arrow keys
    ["Right Arrow", "right"],
    ["Left Arrow", "left"],
    ["Up Arrow", "up"],
    ["Down Arrow", "down"],
    // Common keys
    ["Space", "space"],
    ["Enter", "enter"],
    ["Escape", "escape"],
    ["Tab", "tab"],
    ["Backspace", "backspace"],
    ["Delete", "delete"],
    // Modifier keys
    ["Left Shift", "lshift"],
    ["Right Shift", "rshift"],
    ["Left Ctrl", "lctrl"],
    ["Right Ctrl", "rctrl"],
    ["Left Alt", "lalt"],
    ["Right Alt", "ralt"],
    // Letters A-Z
    ["A", "a"], ["B", "b"], ["C", "c"], ["D", "d"], ["E", "e"],
    ["F", "f"], ["G", "g"], ["H", "h"], ["I", "i"], ["J", "j"],
    ["K", "k"], ["L", "l"], ["M", "m"], ["N", "n"], ["O", "o"],
    ["P", "p"], ["Q", "q"], ["R", "r"], ["S", "s"], ["T", "t"],
    ["U", "u"], ["V", "v"], ["W", "w"], ["X", "x"], ["Y", "y"], ["Z", "z"],
    // Numbers 0-9
    ["0", "0"], ["1", "1"], ["2", "2"], ["3", "3"], ["4", "4"],
    ["5", "5"], ["6", "6"], ["7", "7"], ["8", "8"], ["9", "9"],
    // Function keys
    ["F1", "f1"], ["F2", "f2"], ["F3", "f3"], ["F4", "f4"],
    ["F5", "f5"], ["F6", "f6"], ["F7", "f7"], ["F8", "f8"],
    ["F9", "f9"], ["F10", "f10"], ["F11", "f11"], ["F12", "f12"],
    // Navigation keys
    ["Home", "home"], ["End", "end"],
    ["Page Up", "pageup"], ["Page Down", "pagedown"],
    ["Insert", "insert"],
    // Numpad
    ["Numpad 0", "numpad_0"], ["Numpad 1", "numpad_1"], ["Numpad 2", "numpad_2"],
    ["Numpad 3", "numpad_3"], ["Numpad 4", "numpad_4"], ["Numpad 5", "numpad_5"],
    ["Numpad 6", "numpad_6"], ["Numpad 7", "numpad_7"], ["Numpad 8", "numpad_8"],
    ["Numpad 9", "numpad_9"],
    ["Numpad +", "numpad_plus"], ["Numpad -", "numpad_minus"],
    ["Numpad *", "numpad_multiply"], ["Numpad /", "numpad_divide"],
    ["Numpad Enter", "numpad_enter"], ["Numpad .", "numpad_period"]
];

// ============================================================================
// EVENT BLOCKS
// ============================================================================

Blockly.Blocks['event_create'] = {
    init: function() {
        this.appendDummyInput()
            .appendField("When created");
        this.appendStatementInput("DO")
            .setCheck(null);
        this.setColour("#FFBF00");
        this.setTooltip("Runs when the object is created");
    }
};

Blockly.Blocks['event_step'] = {
    init: function() {
        this.appendDummyInput()
            .appendField("Every step");
        this.appendStatementInput("DO")
            .setCheck(null);
        this.setColour("#FFBF00");
        this.setTooltip("Runs every frame");
    }
};

Blockly.Blocks['event_draw'] = {
    init: function() {
        this.appendDummyInput()
            .appendField("When drawing");
        this.appendStatementInput("DO")
            .setCheck(null);
        this.setColour("#FFBF00");
        this.setTooltip("Runs during the draw phase");
    }
};

Blockly.Blocks['event_destroy'] = {
    init: function() {
        this.appendDummyInput()
            .appendField("When destroyed");
        this.appendStatementInput("DO")
            .setCheck(null);
        this.setColour("#FFBF00");
        this.setTooltip("Runs when the object is destroyed");
    }
};

// ============ KEYBOARD EVENT BLOCKS (5 separate blocks) ============

Blockly.Blocks['event_keyboard_nokey'] = {
    init: function() {
        this.appendDummyInput()
            .appendField("Keyboard: No key");
        this.appendStatementInput("DO")
            .setCheck(null);
        this.setColour("#FFBF00");
        this.setTooltip("Runs when no keyboard key is pressed");
    }
};

Blockly.Blocks['event_keyboard_anykey'] = {
    init: function() {
        this.appendDummyInput()
            .appendField("Keyboard: Any key");
        this.appendStatementInput("DO")
            .setCheck(null);
        this.setColour("#FFBF00");
        this.setTooltip("Runs when any keyboard key is pressed");
    }
};

Blockly.Blocks['event_keyboard_held'] = {
    init: function() {
        this.appendDummyInput()
            .appendField("Keyboard:")
            .appendField(new Blockly.FieldDropdown(ALL_KEYS), "KEY")
            .appendField("(held)");
        this.appendStatementInput("DO")
            .setCheck(null);
        this.setColour("#FFBF00");
        this.setTooltip("Runs continuously while the key is held down");
    }
};

Blockly.Blocks['event_keyboard_press'] = {
    init: function() {
        this.appendDummyInput()
            .appendField("Key press:")
            .appendField(new Blockly.FieldDropdown(ALL_KEYS), "KEY");
        this.appendStatementInput("DO")
            .setCheck(null);
        this.setColour("#FFBF00");
        this.setTooltip("Runs once when the key is first pressed");
    }
};

Blockly.Blocks['event_keyboard_release'] = {
    init: function() {
        this.appendDummyInput()
            .appendField("Key release:")
            .appendField(new Blockly.FieldDropdown(ALL_KEYS), "KEY");
        this.appendStatementInput("DO")
            .setCheck(null);
        this.setColour("#FFBF00");
        this.setTooltip("Runs once when the key is released");
    }
};

Blockly.Blocks['event_mouse'] = {
    init: function() {
        this.appendDummyInput()
            .appendField("When mouse")
            .appendField(new Blockly.FieldDropdown([
                ["Left Button Pressed", "left_press"],
                ["Left Button Released", "left_release"],
                ["Right Button Pressed", "right_press"],
                ["Right Button Released", "right_release"],
                ["Left Button Pressed (anywhere)", "left_global_press"],
                ["Left Button Released (anywhere)", "left_global_release"],
                ["Right Button Pressed (anywhere)", "right_global_press"],
                ["Right Button Released (anywhere)", "right_global_release"],
                ["Mouse Enters", "enter"],
                ["Mouse Leaves", "leave"]
            ]), "BUTTON");
        this.appendStatementInput("DO")
            .setCheck(null);
        this.setColour("#FFBF00");
        this.setTooltip("Runs on mouse events");
    }
};

Blockly.Blocks['event_collision'] = {
    init: function() {
        this.appendDummyInput()
            .appendField("When colliding with")
            .appendField(new Blockly.FieldTextInput("obj_wall"), "OBJECT");
        this.appendStatementInput("DO")
            .setCheck(null);
        this.setColour("#FFBF00");
        this.setTooltip("Runs when colliding with another object");
    }
};

// ============ ALARM EVENT BLOCK ============
Blockly.Blocks['event_alarm'] = {
    init: function() {
        this.appendDummyInput()
            .appendField("When alarm")
            .appendField(new Blockly.FieldDropdown([
                ["0", "0"], ["1", "1"], ["2", "2"], ["3", "3"],
                ["4", "4"], ["5", "5"], ["6", "6"], ["7", "7"],
                ["8", "8"], ["9", "9"], ["10", "10"], ["11", "11"]
            ]), "ALARM_NUM")
            .appendField("triggers");
        this.appendStatementInput("DO")
            .setCheck(null);
        this.setColour("#FFBF00");
        this.setTooltip("Runs when the alarm reaches zero");
    }
};

// ============================================================================
// MOVEMENT ACTION BLOCKS
// ============================================================================

Blockly.Blocks['move_set_hspeed'] = {
    init: function() {
        this.appendValueInput("SPEED")
            .setCheck("Number")
            .appendField("Set horizontal speed to");
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#4C97FF");
        this.setTooltip("Set horizontal movement speed");
    }
};

Blockly.Blocks['move_set_vspeed'] = {
    init: function() {
        this.appendValueInput("SPEED")
            .setCheck("Number")
            .appendField("Set vertical speed to");
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#4C97FF");
        this.setTooltip("Set vertical movement speed");
    }
};

Blockly.Blocks['move_stop'] = {
    init: function() {
        this.appendDummyInput()
            .appendField("Stop movement");
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#4C97FF");
        this.setTooltip("Stop all movement");
    }
};

Blockly.Blocks['move_direction'] = {
    init: function() {
        this.appendValueInput("SPEED")
            .setCheck("Number")
            .appendField("Move")
            // The runtime's start_moving_direction also understands "stop"
            // (and the four diagonals) — without "stop" here the block
            // can't represent the common GameMaker pattern of
            // start_moving_direction("stop") in keyboard-nokey or
            // collision-with-wall handlers, and any imported project
            // using it produces a "Cannot set the dropdown's value to
            // an unavailable option" Qt warning when the block loads.
            .appendField(new Blockly.FieldDropdown([
                ["right", "right"],
                ["left", "left"],
                ["up", "up"],
                ["down", "down"],
                ["stop", "stop"]
            ]), "DIRECTION")
            .appendField("at speed");
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#4C97FF");
        this.setTooltip("Move in a direction. 'stop' sets both speeds to 0.");
    }
};

// move_free: arbitrary direction angle + speed (the move_direction block above
// is restricted to 4 cardinal directions; this one accepts any angle in degrees)
Blockly.Blocks['move_free'] = {
    init: function() {
        // No setCheck("Number"): an authored expression ("direction+90")
        // loads as a text block (audit B4), which a Number-only input refuses.
        this.appendValueInput("DIRECTION")
            .appendField(blockText("Move at direction"));
        this.appendValueInput("SPEED")
            .appendField(blockText("with speed"));
        this.setInputsInline(true);
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#4C97FF");
        this.setTooltip(blockText("Move at an exact direction (0=right, 90=up, 180=left, 270=down) with the given speed"));
    }
};

// set_speed: change speed magnitude, preserving current direction
Blockly.Blocks['set_speed'] = {
    init: function() {
        this.appendValueInput("SPEED")
            .setCheck("Number")
            .appendField(blockText("Set speed to"));
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#4C97FF");
        this.setTooltip(blockText("Change movement speed magnitude while keeping the current direction"));
    }
};

// set_direction: change direction angle, preserving current speed
Blockly.Blocks['set_direction'] = {
    init: function() {
        this.appendValueInput("DIRECTION")
            .setCheck("Number")
            .appendField(blockText("Set direction to"))
            .appendField(new Blockly.FieldLabel(blockText("(degrees)")));
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#4C97FF");
        this.setTooltip(blockText("Change direction angle (0=right, 90=up, 180=left, 270=down) while keeping the current speed"));
    }
};

Blockly.Blocks['move_towards'] = {
    init: function() {
        this.appendValueInput("X")
            .setCheck("Number")
            .appendField("Move towards x:");
        this.appendValueInput("Y")
            .setCheck("Number")
            .appendField("y:");
        this.appendValueInput("SPEED")
            .setCheck("Number")
            .appendField("at speed:");
        this.setInputsInline(true);
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#4C97FF");
        this.setTooltip("Move towards a point");
    }
};

Blockly.Blocks['move_snap_to_grid'] = {
    init: function() {
        this.appendValueInput("GRID_SIZE")
            .setCheck("Number")
            .appendField("Snap to grid (size:");
        this.appendDummyInput()
            .appendField(")");
        this.setInputsInline(true);
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#4C97FF");
        this.setTooltip("Align position to grid");
    }
};

Blockly.Blocks['move_jump_to'] = {
    init: function() {
        this.appendValueInput("X")
            .setCheck("Number")
            .appendField("Jump to x:");
        this.appendValueInput("Y")
            .setCheck("Number")
            .appendField("y:");
        this.appendDummyInput()
            .appendField("relative")
            .appendField(new Blockly.FieldCheckbox("FALSE"), "RELATIVE");
        this.setInputsInline(true);
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#4C97FF");
        this.setTooltip("Instantly move to position");
    }
};

// Grid movement blocks
Blockly.Blocks['grid_stop_if_no_keys'] = {
    init: function() {
        this.appendValueInput("GRID_SIZE")
            .setCheck("Number")
            .appendField("Stop if no arrow keys (grid:");
        this.appendDummyInput()
            .appendField(")");
        this.setInputsInline(true);
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#4C97FF");
        this.setTooltip("Stop if no arrow keys are pressed (grid-based)");
    }
};

Blockly.Blocks['grid_check_keys_and_move'] = {
    init: function() {
        this.appendValueInput("GRID_SIZE")
            .setCheck("Number")
            .appendField("Check keys and move (grid:");
        this.appendValueInput("SPEED")
            .setCheck("Number")
            .appendField("speed:");
        this.appendDummyInput()
            .appendField(")");
        this.setInputsInline(true);
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#4C97FF");
        this.setTooltip("Check arrow keys and restart grid movement");
    }
};

Blockly.Blocks['grid_if_on_grid'] = {
    init: function() {
        this.appendValueInput("GRID_SIZE")
            .setCheck("Number")
            .appendField("If on grid (size:");
        this.appendDummyInput()
            .appendField(")");
        this.appendStatementInput("DO")
            .setCheck(null)
            .appendField("then");
        this.setInputsInline(true);
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#4C97FF");
        this.setTooltip("Execute actions if on grid alignment");
    }
};

// ============ PHYSICS BLOCKS ============
Blockly.Blocks['set_gravity'] = {
    init: function() {
        this.appendValueInput("DIRECTION")
            .setCheck("Number")
            .appendField("Set gravity direction:");
        this.appendValueInput("STRENGTH")
            .setCheck("Number")
            .appendField("strength:");
        this.setInputsInline(true);
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#4C97FF");
        this.setTooltip("Apply gravity to this instance");
    }
};

Blockly.Blocks['set_friction'] = {
    init: function() {
        this.appendValueInput("FRICTION")
            .setCheck("Number")
            .appendField("Set friction to");
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#4C97FF");
        this.setTooltip("Set movement friction");
    }
};

Blockly.Blocks['reverse_horizontal'] = {
    init: function() {
        this.appendDummyInput()
            .appendField("Reverse horizontal movement");
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#4C97FF");
        this.setTooltip("Reverse horizontal direction");
    }
};

Blockly.Blocks['reverse_vertical'] = {
    init: function() {
        this.appendDummyInput()
            .appendField("Reverse vertical movement");
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#4C97FF");
        this.setTooltip("Reverse vertical direction");
    }
};

Blockly.Blocks['wrap_around_room'] = {
    init: function() {
        this.appendDummyInput()
            .appendField("Wrap around room")
            .appendField(new Blockly.FieldCheckbox("TRUE"), "HORIZONTAL")
            .appendField("horizontal")
            .appendField(new Blockly.FieldCheckbox("FALSE"), "VERTICAL")
            .appendField("vertical");
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#4C97FF");
        this.setTooltip("Wrap instance to opposite side when leaving room boundaries");
    }
};

// ============================================================================
// TIMING BLOCKS
// ============================================================================

Blockly.Blocks['set_alarm'] = {
    init: function() {
        this.appendValueInput("STEPS")
            .setCheck("Number")
            .appendField("Set alarm")
            .appendField(new Blockly.FieldDropdown([
                ["0", "0"], ["1", "1"], ["2", "2"], ["3", "3"],
                ["4", "4"], ["5", "5"], ["6", "6"], ["7", "7"],
                ["8", "8"], ["9", "9"], ["10", "10"], ["11", "11"]
            ]), "ALARM_NUM")
            .appendField("to");
        this.appendDummyInput()
            .appendField("steps");
        this.setInputsInline(true);
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#FFAB19");
        this.setTooltip("Set an alarm to trigger after specified steps");
    }
};

// ============================================================================
// DRAWING BLOCKS
// ============================================================================

Blockly.Blocks['draw_text'] = {
    init: function() {
        this.appendValueInput("TEXT")
            .setCheck("String")
            .appendField("Draw text");
        this.appendValueInput("X")
            .setCheck("Number")
            .appendField("at x:");
        this.appendValueInput("Y")
            .setCheck("Number")
            .appendField("y:");
        this.setInputsInline(true);
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#9966FF");
        this.setTooltip("Draw text on screen");
    }
};

Blockly.Blocks['draw_rectangle'] = {
    init: function() {
        this.appendValueInput("X")
            .setCheck("Number")
            .appendField("Draw rectangle at x:");
        this.appendValueInput("Y")
            .setCheck("Number")
            .appendField("y:");
        this.appendValueInput("WIDTH")
            .setCheck("Number")
            .appendField("width:");
        this.appendValueInput("HEIGHT")
            .setCheck("Number")
            .appendField("height:");
        this.appendValueInput("COLOR")
            .setCheck("String")
            .appendField("color:");
        this.setInputsInline(false);
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#9966FF");
        this.setTooltip("Draw a filled rectangle");
    }
};

Blockly.Blocks['draw_circle'] = {
    init: function() {
        this.appendValueInput("X")
            .setCheck("Number")
            .appendField("Draw circle at x:");
        this.appendValueInput("Y")
            .setCheck("Number")
            .appendField("y:");
        this.appendValueInput("RADIUS")
            .setCheck("Number")
            .appendField("radius:");
        this.appendValueInput("COLOR")
            .setCheck("String")
            .appendField("color:");
        this.setInputsInline(false);
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#9966FF");
        this.setTooltip("Draw a filled circle");
    }
};

Blockly.Blocks['set_sprite'] = {
    init: function() {
        this.appendDummyInput()
            .appendField("Set sprite to")
            .appendField(new Blockly.FieldDropdown([
                ["<self> (current)", "<self>"],
                ["other...", "other"]
            ], this.validateSprite.bind(this)), "SPRITE_MODE");
        this.appendDummyInput("SPRITE_NAME_INPUT")
            .appendField(new Blockly.FieldTextInput("spr_player"), "SPRITE");
        this.appendValueInput("SUBIMAGE")
            .setCheck("Number")
            .appendField("frame:");
        this.appendValueInput("SPEED")
            .setCheck("Number")
            .appendField("speed:");
        this.setInputsInline(true);
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#9966FF");
        this.setTooltip("Change the sprite or modify current sprite animation. Use <self> to modify the current sprite's animation.");
        // Hide sprite name input initially since default is <self>
        this.getInput("SPRITE_NAME_INPUT").setVisible(false);
    },
    validateSprite: function(newValue) {
        var spriteInput = this.getInput("SPRITE_NAME_INPUT");
        if (spriteInput) {
            spriteInput.setVisible(newValue === "other");
        }
        return newValue;
    }
};

Blockly.Blocks['set_alpha'] = {
    init: function() {
        this.appendValueInput("ALPHA")
            .setCheck("Number")
            .appendField("Set transparency to");
        this.appendDummyInput()
            .appendField("(0-1)");
        this.setInputsInline(true);
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#9966FF");
        this.setTooltip("Set sprite transparency (0=invisible, 1=solid)");
    }
};

// ============================================================================
// SCORE/LIVES/HEALTH BLOCKS
// ============================================================================

Blockly.Blocks['score_set'] = {
    init: function() {
        this.appendValueInput("VALUE")
            .setCheck("Number")
            .appendField("Set score to");
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#FF8C1A");
        this.setTooltip("Set the score");
    }
};

Blockly.Blocks['score_add'] = {
    init: function() {
        this.appendValueInput("VALUE")
            .setCheck("Number")
            .appendField("Add to score");
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#FF8C1A");
        this.setTooltip("Add or subtract from score");
    }
};

Blockly.Blocks['lives_set'] = {
    init: function() {
        this.appendValueInput("VALUE")
            .setCheck("Number")
            .appendField("Set lives to");
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#FF8C1A");
        this.setTooltip("Set the number of lives");
    }
};

Blockly.Blocks['lives_add'] = {
    init: function() {
        this.appendValueInput("VALUE")
            .setCheck("Number")
            .appendField("Add to lives");
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#FF8C1A");
        this.setTooltip("Add or subtract lives");
    }
};

Blockly.Blocks['health_set'] = {
    init: function() {
        this.appendValueInput("VALUE")
            .setCheck("Number")
            .appendField("Set health to");
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#FF8C1A");
        this.setTooltip("Set the health");
    }
};

Blockly.Blocks['health_add'] = {
    init: function() {
        this.appendValueInput("VALUE")
            .setCheck("Number")
            .appendField("Add to health");
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#FF8C1A");
        this.setTooltip("Add or subtract health");
    }
};

Blockly.Blocks['draw_score'] = {
    init: function() {
        this.appendValueInput("X")
            .setCheck("Number")
            .appendField("Draw score at x:");
        this.appendValueInput("Y")
            .setCheck("Number")
            .appendField("y:");
        this.setInputsInline(true);
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#FF8C1A");
        this.setTooltip("Display the score");
    }
};

Blockly.Blocks['draw_lives'] = {
    init: function() {
        this.appendValueInput("X")
            .setCheck("Number")
            .appendField("Draw lives at x:");
        this.appendValueInput("Y")
            .setCheck("Number")
            .appendField("y:");
        this.setInputsInline(true);
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#FF8C1A");
        this.setTooltip("Display lives as icons");
    }
};

Blockly.Blocks['draw_health_bar'] = {
    init: function() {
        this.appendValueInput("X")
            .setCheck("Number")
            .appendField("Draw health bar at x:");
        this.appendValueInput("Y")
            .setCheck("Number")
            .appendField("y:");
        this.appendValueInput("WIDTH")
            .setCheck("Number")
            .appendField("width:");
        this.setInputsInline(true);
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#FF8C1A");
        this.setTooltip("Draw a health bar");
    }
};

// ============================================================================
// INSTANCE BLOCKS
// ============================================================================

Blockly.Blocks['instance_destroy'] = {
    init: function() {
        this.appendDummyInput()
            .appendField("Destroy this instance");
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#5CB1D6");
        this.setTooltip("Destroy the current instance");
    }
};

Blockly.Blocks['instance_destroy_other'] = {
    init: function() {
        this.appendDummyInput()
            .appendField("Destroy other instance");
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#5CB1D6");
        this.setTooltip("Destroy the colliding instance");
    }
};

Blockly.Blocks['instance_create'] = {
    init: function() {
        this.appendValueInput("X")
            .setCheck("Number")
            .appendField("Create")
            .appendField(new Blockly.FieldTextInput("obj_bullet"), "OBJECT")
            .appendField("at x:");
        this.appendValueInput("Y")
            .setCheck("Number")
            .appendField("y:");
        this.setInputsInline(true);
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#5CB1D6");
        this.setTooltip("Create a new instance");
    }
};

// ============================================================================
// CONTROL BLOCKS (flow control / conditionals)
// ============================================================================

// exit_event: GameMaker's "exit event" — stop running the rest of this
// event's actions. Typically dropped right after a conditional test so the
// event commits on the first branch that succeeds (e.g. monster bounce
// logic: try direction, exit_event if it fits, otherwise try the next).
Blockly.Blocks['exit_event'] = {
    init: function() {
        this.appendDummyInput()
            .appendField(blockText("Exit event"));
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#FFAB19");
        this.setTooltip(blockText("Stop running the rest of this event's actions"));
    }
};

// if_condition: checks an instance count against a value and runs nested actions
// when the comparison holds. Maps to the runtime's if_condition action with
// condition_type=instance_count. Other condition types (variable_compare,
// expression, etc.) are reachable via the traditional action picker.
// docs/BLOCKLY_BLOCK_AUDIT_2026-10-08.md: the if_condition action supports 8
// condition_types at runtime (action_executor.py's _evaluate_if_condition),
// all 8 already authorable via the traditional ConditionalActionEditor
// (events/conditional_editor.py) -- this block used to model only
// instance_count, silently reverting any other condition_type to it the
// moment an object synced into Blockly. One group of fields per type, shown
// via the CONDITION_TYPE dropdown's validator (same setVisible pattern as
// 'set_sprite' above); DO/ELSE stay common to every type.
var IF_CONDITION_TYPES = [
    ["count of object", "instance_count"],
    ["variable", "variable_compare"],
    ["my position", "position_check"],
    ["collision at offset", "collision_check"],
    ["key pressed", "key_pressed"],
    ["mouse", "mouse_check"],
    ["random chance", "random_chance"],
    ["expression", "expression"]
];
var IF_CONDITION_COMPARE_OPS = [
    ["==", "=="], ["!=", "!="], ["<", "<"], [">", ">"], ["<=", "<="], [">=", ">="]
];
// Canonical key names for the key_pressed condition -- deliberately NOT the
// file-top ALL_KEYS list (that one is for keyboard EVENT blocks and uses
// lshift/rshift/lctrl/... ). This condition's runtime check
// (_evaluate_if_condition's key_pressed branch) and the Python
// ConditionalActionEditor both use this smaller, generic set; matching it
// exactly is what makes a project authored in either editor load correctly
// in the other.
var IF_CONDITION_KEYS = [
    ["Space", "space"], ["Enter", "enter"], ["Escape", "escape"],
    ["Left Arrow", "left"], ["Right Arrow", "right"],
    ["Up Arrow", "up"], ["Down Arrow", "down"],
    ["A", "a"], ["W", "w"], ["S", "s"], ["D", "d"],
    ["Shift", "shift"], ["Control", "control"], ["Alt", "alt"]
];
var IF_CONDITION_MOUSE_CHECKS = [
    ["Left button pressed", "Left button pressed"],
    ["Right button pressed", "Right button pressed"],
    ["Middle button pressed", "Middle button pressed"],
    ["Over object", "Over object"],
    ["In region", "In region"]
];
// Maps a CONDITION_TYPE value to the one input group it shows.
var IF_CONDITION_GROUPS = {
    "instance_count": "INSTANCE_COUNT_GROUP",
    "variable_compare": "VARIABLE_COMPARE_GROUP",
    "position_check": "POSITION_CHECK_GROUP",
    "collision_check": "COLLISION_CHECK_GROUP",
    "key_pressed": "KEY_PRESSED_GROUP",
    "mouse_check": "MOUSE_CHECK_GROUP",
    "random_chance": "RANDOM_CHANCE_GROUP",
    "expression": "EXPRESSION_GROUP"
};

// The If block's object fields ("count of", "with") are the project's object
// drop-down (createAssetField, blockly_workspace.html), not a text box students
// must type a name into (2026-11-18). A new block starts on "(none)" so it never
// silently picks an arbitrary object; `extra` lists special values first.
function ifConditionObjectField(extra) {
    if (typeof createAssetField !== 'function') {
        return new Blockly.FieldTextInput("");
    }
    var none = (typeof _assetEmptyLabel === 'function') ? _assetEmptyLabel() : '(none)';
    return createAssetField('objects', '', [[none, '']].concat(extra));
}

Blockly.Blocks['if_condition'] = {
    init: function() {
        this.appendDummyInput()
            .appendField(getBlockMessage('test_expression_if', window.BLOCKLY_LANG) || blockText("If"))
            .appendField(new Blockly.FieldDropdown(blockOptions(IF_CONDITION_TYPES), this.validateConditionType.bind(this)), "CONDITION_TYPE");

        this.appendDummyInput("INSTANCE_COUNT_GROUP")
            .appendField(blockText("count of"))
            .appendField(ifConditionObjectField([]), "OBJECT_NAME")
            .appendField(new Blockly.FieldDropdown(IF_CONDITION_COMPARE_OPS), "OPERATOR")
            .appendField(new Blockly.FieldNumber(0, 0), "VALUE");

        this.appendDummyInput("VARIABLE_COMPARE_GROUP")
            .appendField(blockText("variable"))
            .appendField(new Blockly.FieldTextInput("score"), "VAR_NAME")
            .appendField(new Blockly.FieldDropdown(IF_CONDITION_COMPARE_OPS), "VAR_OPERATOR")
            .appendField(new Blockly.FieldTextInput("0"), "VAR_VALUE");

        this.appendDummyInput("POSITION_CHECK_GROUP")
            .appendField(new Blockly.FieldDropdown([
                [blockText("x position"), "x position"], [blockText("y position"), "y position"]
            ]), "POS_CHECK_TYPE")
            .appendField(new Blockly.FieldDropdown(IF_CONDITION_COMPARE_OPS), "POS_OPERATOR")
            .appendField(new Blockly.FieldNumber(0), "POS_VALUE");

        this.appendDummyInput("COLLISION_CHECK_GROUP")
            .appendField(blockText("with"))
            .appendField(ifConditionObjectField(blockOptions([["any", "any"], ["solid", "solid"], ["all", "all"]])), "COLLISION_OBJECT")
            .appendField(blockText("offset x:"))
            .appendField(new Blockly.FieldNumber(0), "COLLISION_OFFSET_X")
            .appendField(blockText("y:"))
            .appendField(new Blockly.FieldNumber(0), "COLLISION_OFFSET_Y");

        this.appendDummyInput("KEY_PRESSED_GROUP")
            .appendField(new Blockly.FieldDropdown(blockOptions(IF_CONDITION_KEYS)), "KEY_CHECK");

        this.appendDummyInput("MOUSE_CHECK_GROUP")
            .appendField(new Blockly.FieldDropdown(blockOptions(IF_CONDITION_MOUSE_CHECKS)), "MOUSE_CHECK_FIELD");

        this.appendDummyInput("RANDOM_CHANCE_GROUP")
            .appendField(new Blockly.FieldNumber(50, 0, 100), "CHANCE")
            .appendField(blockText("% chance"));

        this.appendDummyInput("EXPRESSION_GROUP")
            .appendField(new Blockly.FieldTextInput("self.hp <= 0"), "EXPRESSION");

        this.appendStatementInput("DO")
            .setCheck(null)
            .appendField(getBlockMessage('test_expression_then', window.BLOCKLY_LANG) || blockText("then"));
        this.appendStatementInput("ELSE")
            .setCheck(null)
            .appendField(getBlockMessage('test_expression_else', window.BLOCKLY_LANG) || blockText("else"));
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#FFAB19");
        this.setTooltip(blockText("Check a condition and run the then actions, otherwise the else actions"));
        // Show only the default type's group (mirrors 'set_sprite' above,
        // which hides its non-default input the same way at the end of init).
        this.updateShape_("instance_count");
    },
    updateShape_: function(conditionType) {
        for (var type in IF_CONDITION_GROUPS) {
            var input = this.getInput(IF_CONDITION_GROUPS[type]);
            if (input) {
                input.setVisible(type === conditionType);
            }
        }
    },
    validateConditionType: function(newValue) {
        this.updateShape_(newValue);
        return newValue;
    }
};

// set_variable: assign a value to a custom variable on the instance
Blockly.Blocks['set_variable'] = {
    init: function() {
        this.appendValueInput("VALUE")
            .setCheck(null)
            .appendField(blockText("Set variable"))
            .appendField(new Blockly.FieldTextInput("score"), "VARIABLE")
            .appendField(blockText("to"));
        this.setInputsInline(true);
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#FF8C1A");
        this.setTooltip(blockText("Set a custom variable. Use 'self.name' for instance-level, 'global.name' for game-wide."));
    }
};

// test_variable: compare a variable's value and run nested actions when true.
// OPERATION values match the runtime's execute_test_variable_action: equal,
// not_equal, less, greater, less_equal, greater_equal.
Blockly.Blocks['test_variable'] = {
    init: function() {
        this.appendValueInput("VALUE")
            .setCheck(null)
            .appendField(blockText("If variable"))
            .appendField(new Blockly.FieldTextInput("score"), "VARIABLE")
            .appendField(new Blockly.FieldDropdown([
                ["==", "equal"], ["!=", "not_equal"], ["<", "less"],
                [">", "greater"], ["<=", "less_equal"], [">=", "greater_equal"]
            ]), "OPERATION");
        this.appendStatementInput("DO")
            .setCheck(null)
            .appendField(getBlockMessage('test_expression_then', window.BLOCKLY_LANG) || blockText("then"));
        this.appendStatementInput("ELSE")
            .setCheck(null)
            .appendField(getBlockMessage('test_expression_else', window.BLOCKLY_LANG) || blockText("else"));
        this.setInputsInline(true);
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#FFAB19");
        this.setTooltip(blockText("Compare a variable against a value and run nested actions when the comparison holds, otherwise run the else actions"));
    }
};

// "If <condition>" -- the slot the Logic blocks (compare, and/or, not,
// true/false) plug into; saves the test_expression action
// (docs/BLOCKLY_BLOCK_AUDIT_2026-10-08.md B6c). CONDITION has no type
// check so an authored expression loads as a text block (audit B4).
Blockly.Blocks['test_expression'] = {
    init: function() {
        var lang = window.BLOCKLY_LANG;
        this.appendValueInput("CONDITION")
            .appendField(getBlockMessage('test_expression_if', lang) || "If");
        this.appendStatementInput("DO")
            .setCheck(null)
            .appendField(getBlockMessage('test_expression_then', lang) || "then");
        this.appendStatementInput("ELSE")
            .setCheck(null)
            .appendField(getBlockMessage('test_expression_else', lang) || "else");
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#FFAB19");
        this.setTooltip(getBlockMessage('test_expression_tooltip', lang) ||
            "Run the nested actions when the condition is true, otherwise run the else actions");
    }
};

// ============================================================================
// ROOM BLOCKS
// ============================================================================

Blockly.Blocks['room_goto_next'] = {
    init: function() {
        this.appendDummyInput()
            .appendField("Go to next room");
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#FFAB19");
        this.setTooltip("Go to the next room");
    }
};

Blockly.Blocks['room_restart'] = {
    init: function() {
        this.appendDummyInput()
            .appendField("Restart room");
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#FFAB19");
        this.setTooltip("Restart the current room");
    }
};

Blockly.Blocks['room_goto'] = {
    init: function() {
        this.appendDummyInput()
            .appendField("Go to room")
            .appendField(new Blockly.FieldTextInput("room0"), "ROOM");
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#FFAB19");
        this.setTooltip("Go to a specific room");
    }
};

Blockly.Blocks['room_goto_previous'] = {
    init: function() {
        this.appendDummyInput()
            .appendField(getBlockMessage('room_goto_previous', window.BLOCKLY_LANG) || blockText("Go to previous room"));
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#FFAB19");
        this.setTooltip(getBlockMessage('room_goto_previous_tooltip', window.BLOCKLY_LANG) || blockText("Go to the previous room"));
    }
};

Blockly.Blocks['room_if_next_exists'] = {
    init: function() {
        this.appendDummyInput()
            .appendField(getBlockMessage('room_if_next_exists', window.BLOCKLY_LANG) || blockText("If next room exists"));
        this.appendStatementInput("DO")
            .setCheck(null)
            .appendField(getBlockMessage('test_expression_then', window.BLOCKLY_LANG) || blockText("then"));
        this.appendStatementInput("ELSE")
            .setCheck(null)
            .appendField(getBlockMessage('test_expression_else', window.BLOCKLY_LANG) || blockText("else"));
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#FFAB19");
        this.setTooltip(getBlockMessage('room_if_next_exists_tooltip', window.BLOCKLY_LANG) || blockText("Execute the then actions if there is a next room, otherwise the else actions"));
    }
};

Blockly.Blocks['room_if_previous_exists'] = {
    init: function() {
        this.appendDummyInput()
            .appendField(getBlockMessage('room_if_previous_exists', window.BLOCKLY_LANG) || blockText("If previous room exists"));
        this.appendStatementInput("DO")
            .setCheck(null)
            .appendField(getBlockMessage('test_expression_then', window.BLOCKLY_LANG) || blockText("then"));
        this.appendStatementInput("ELSE")
            .setCheck(null)
            .appendField(getBlockMessage('test_expression_else', window.BLOCKLY_LANG) || blockText("else"));
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#FFAB19");
        this.setTooltip(getBlockMessage('room_if_previous_exists_tooltip', window.BLOCKLY_LANG) || blockText("Execute the then actions if there is a previous room, otherwise the else actions"));
    }
};

// ============================================================================
// VALUE BLOCKS
// ============================================================================

Blockly.Blocks['value_x'] = {
    init: function() {
        this.appendDummyInput().appendField("x position");
        this.setOutput(true, "Number");
        this.setColour("#59C059");
        this.setTooltip("Get x position");
    }
};

Blockly.Blocks['value_y'] = {
    init: function() {
        this.appendDummyInput().appendField("y position");
        this.setOutput(true, "Number");
        this.setColour("#59C059");
        this.setTooltip("Get y position");
    }
};

Blockly.Blocks['value_hspeed'] = {
    init: function() {
        this.appendDummyInput().appendField("horizontal speed");
        this.setOutput(true, "Number");
        this.setColour("#59C059");
        this.setTooltip("Get horizontal speed");
    }
};

Blockly.Blocks['value_vspeed'] = {
    init: function() {
        this.appendDummyInput().appendField("vertical speed");
        this.setOutput(true, "Number");
        this.setColour("#59C059");
        this.setTooltip("Get vertical speed");
    }
};

Blockly.Blocks['value_score'] = {
    init: function() {
        this.appendDummyInput().appendField("score");
        this.setOutput(true, "Number");
        this.setColour("#59C059");
        this.setTooltip("Get current score");
    }
};

Blockly.Blocks['value_lives'] = {
    init: function() {
        this.appendDummyInput().appendField("lives");
        this.setOutput(true, "Number");
        this.setColour("#59C059");
        this.setTooltip("Get current lives");
    }
};

Blockly.Blocks['value_health'] = {
    init: function() {
        this.appendDummyInput().appendField("health");
        this.setOutput(true, "Number");
        this.setColour("#59C059");
        this.setTooltip("Get current health");
    }
};

Blockly.Blocks['value_mouse_x'] = {
    init: function() {
        this.appendDummyInput().appendField("mouse x");
        this.setOutput(true, "Number");
        this.setColour("#59C059");
        this.setTooltip("Get mouse x position");
    }
};

Blockly.Blocks['value_mouse_y'] = {
    init: function() {
        this.appendDummyInput().appendField("mouse y");
        this.setOutput(true, "Number");
        this.setColour("#59C059");
        this.setTooltip("Get mouse y position");
    }
};

// ============================================================================
// SOUND BLOCKS
// ============================================================================

Blockly.Blocks['sound_play'] = {
    init: function() {
        this.appendDummyInput()
            .appendField("Play sound")
            .appendField(new Blockly.FieldTextInput("snd_jump"), "SOUND");
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#CF63CF");
        this.setTooltip("Play a sound effect");
    }
};

Blockly.Blocks['music_play'] = {
    init: function() {
        this.appendDummyInput()
            .appendField("Play music")
            .appendField(new Blockly.FieldTextInput("bgm_main"), "MUSIC");
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#CF63CF");
        this.setTooltip("Play background music");
    }
};

Blockly.Blocks['music_stop'] = {
    init: function() {
        this.appendDummyInput()
            .appendField("Stop music");
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#CF63CF");
        this.setTooltip("Stop background music");
    }
};

// ============================================================================
// OUTPUT BLOCKS
// ============================================================================

Blockly.Blocks['output_message'] = {
    init: function() {
        this.appendValueInput("MESSAGE")
            .setCheck("String")
            .appendField("Show message");
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#9966FF");
        this.setTooltip("Show a message");
    }
};

// ============ EXECUTE CODE BLOCK ============
Blockly.Blocks['execute_code'] = {
    init: function() {
        this.appendDummyInput()
            .appendField("Execute Python code:");
        this.appendDummyInput()
            .appendField(new Blockly.FieldTextInput("# code here"), "CODE");
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#9966FF");  // Blue color for code blocks
        this.setTooltip("Execute custom Python code");
    }
};

// ============================================================================
// THYMIO EVENT BLOCKS
// ============================================================================

Blockly.Blocks['event_thymio_button_forward'] = {
    init: function() {
        this.appendDummyInput()
            .appendField(blockText("When Thymio button Forward pressed"));
        this.appendStatementInput("DO")
            .setCheck(null);
        this.setColour("#FF6B6B");
        this.setTooltip(blockText("Runs when the forward button is pressed"));
    }
};

Blockly.Blocks['event_thymio_button_backward'] = {
    init: function() {
        this.appendDummyInput()
            .appendField(blockText("When Thymio button Backward pressed"));
        this.appendStatementInput("DO")
            .setCheck(null);
        this.setColour("#FF6B6B");
        this.setTooltip(blockText("Runs when the backward button is pressed"));
    }
};

Blockly.Blocks['event_thymio_button_left'] = {
    init: function() {
        this.appendDummyInput()
            .appendField(blockText("When Thymio button Left pressed"));
        this.appendStatementInput("DO")
            .setCheck(null);
        this.setColour("#FF6B6B");
        this.setTooltip(blockText("Runs when the left button is pressed"));
    }
};

Blockly.Blocks['event_thymio_button_right'] = {
    init: function() {
        this.appendDummyInput()
            .appendField(blockText("When Thymio button Right pressed"));
        this.appendStatementInput("DO")
            .setCheck(null);
        this.setColour("#FF6B6B");
        this.setTooltip(blockText("Runs when the right button is pressed"));
    }
};

Blockly.Blocks['event_thymio_button_center'] = {
    init: function() {
        this.appendDummyInput()
            .appendField(blockText("When Thymio button Center pressed"));
        this.appendStatementInput("DO")
            .setCheck(null);
        this.setColour("#FF6B6B");
        this.setTooltip(blockText("Runs when the center button is pressed"));
    }
};

Blockly.Blocks['event_thymio_any_button'] = {
    init: function() {
        this.appendDummyInput()
            .appendField(blockText("When any Thymio button changes"));
        this.appendStatementInput("DO")
            .setCheck(null);
        this.setColour("#FF6B6B");
        this.setTooltip(blockText("Runs when any button state changes"));
    }
};

Blockly.Blocks['event_thymio_proximity_update'] = {
    init: function() {
        this.appendDummyInput()
            .appendField(blockText("When proximity sensors update"));
        this.appendStatementInput("DO")
            .setCheck(null);
        this.setColour("#FF6B6B");
        this.setTooltip(blockText("Runs when proximity sensors update (10 Hz)"));
    }
};

Blockly.Blocks['event_thymio_ground_update'] = {
    init: function() {
        this.appendDummyInput()
            .appendField(blockText("When ground sensors update"));
        this.appendStatementInput("DO")
            .setCheck(null);
        this.setColour("#FF6B6B");
        this.setTooltip(blockText("Runs when ground sensors update (10 Hz)"));
    }
};

Blockly.Blocks['event_thymio_timer_0'] = {
    init: function() {
        this.appendDummyInput()
            .appendField(blockText("When Thymio timer 0 triggers"));
        this.appendStatementInput("DO")
            .setCheck(null);
        this.setColour("#FF6B6B");
        this.setTooltip(blockText("Runs when timer 0 period expires"));
    }
};

Blockly.Blocks['event_thymio_timer_1'] = {
    init: function() {
        this.appendDummyInput()
            .appendField(blockText("When Thymio timer 1 triggers"));
        this.appendStatementInput("DO")
            .setCheck(null);
        this.setColour("#FF6B6B");
        this.setTooltip(blockText("Runs when timer 1 period expires"));
    }
};

Blockly.Blocks['event_thymio_tap'] = {
    init: function() {
        this.appendDummyInput()
            .appendField(blockText("When Thymio is tapped/shaken"));
        this.appendStatementInput("DO")
            .setCheck(null);
        this.setColour("#FF6B6B");
        this.setTooltip(blockText("Runs when accelerometer detects a tap or shock"));
    }
};

Blockly.Blocks['event_thymio_sound_detected'] = {
    init: function() {
        this.appendDummyInput()
            .appendField(blockText("When sound detected"));
        this.appendStatementInput("DO")
            .setCheck(null);
        this.setColour("#FF6B6B");
        this.setTooltip(blockText("Runs when microphone detects sound above threshold"));
    }
};

Blockly.Blocks['event_thymio_sound_finished'] = {
    init: function() {
        this.appendDummyInput()
            .appendField(blockText("When sound playback finishes"));
        this.appendStatementInput("DO")
            .setCheck(null);
        this.setColour("#FF6B6B");
        this.setTooltip(blockText("Runs when sound playback completes"));
    }
};

Blockly.Blocks['event_thymio_message_received'] = {
    init: function() {
        this.appendDummyInput()
            .appendField(blockText("When message received"));
        this.appendStatementInput("DO")
            .setCheck(null);
        this.setColour("#FF6B6B");
        this.setTooltip(blockText("Runs when IR communication receives message from another Thymio"));
    }
};

// ============================================================================
// THYMIO MOTOR ACTION BLOCKS
// ============================================================================

Blockly.Blocks['thymio_set_motor_speed'] = {
    init: function() {
        this.appendValueInput("LEFT_SPEED")
            .setCheck("Number")
            .appendField(thymioMsg("Set motor speeds - Left:"));
        this.appendValueInput("RIGHT_SPEED")
            .setCheck("Number")
            .appendField(thymioMsg("Right:"));
        this.setInputsInline(true);
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#27AE60");
        this.setTooltip(thymioMsg("Set left and right motor speeds (-500 to 500)"));
    }
};

Blockly.Blocks['thymio_move_forward'] = {
    init: function() {
        this.appendValueInput("SPEED")
            .setCheck("Number")
            .appendField(thymioMsg("Move forward at speed"));
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#27AE60");
        this.setTooltip(thymioMsg("Move forward at specified speed (0-500)"));
    }
};

Blockly.Blocks['thymio_move_backward'] = {
    init: function() {
        this.appendValueInput("SPEED")
            .setCheck("Number")
            .appendField(thymioMsg("Move backward at speed"));
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#27AE60");
        this.setTooltip(thymioMsg("Move backward at specified speed (0-500)"));
    }
};

Blockly.Blocks['thymio_turn_left'] = {
    init: function() {
        this.appendValueInput("SPEED")
            .setCheck("Number")
            .appendField(thymioMsg("Turn left at speed"));
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#27AE60");
        this.setTooltip(thymioMsg("Turn left in place (0-500)"));
    }
};

Blockly.Blocks['thymio_turn_right'] = {
    init: function() {
        this.appendValueInput("SPEED")
            .setCheck("Number")
            .appendField(thymioMsg("Turn right at speed"));
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#27AE60");
        this.setTooltip(thymioMsg("Turn right in place (0-500)"));
    }
};

Blockly.Blocks['thymio_stop_motors'] = {
    init: function() {
        this.appendDummyInput()
            .appendField(thymioMsg("Stop motors"));
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#27AE60");
        this.setTooltip(thymioMsg("Stop both motors"));
    }
};

// ============================================================================
// THYMIO LED ACTION BLOCKS
// ============================================================================

Blockly.Blocks['thymio_set_led_top'] = {
    init: function() {
        this.appendValueInput("RED")
            .setCheck("Number")
            .appendField(thymioMsg("Set top LED - Red:"));
        this.appendValueInput("GREEN")
            .setCheck("Number")
            .appendField(thymioMsg("Green:"));
        this.appendValueInput("BLUE")
            .setCheck("Number")
            .appendField(thymioMsg("Blue:"));
        this.setInputsInline(true);
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#F1C40F");
        this.setTooltip(thymioMsg("Set top RGB LED color (0-32 for each channel)"));
    }
};

Blockly.Blocks['thymio_set_led_bottom_left'] = {
    init: function() {
        this.appendValueInput("RED")
            .setCheck("Number")
            .appendField(thymioMsg("Set bottom left LED - Red:"));
        this.appendValueInput("GREEN")
            .setCheck("Number")
            .appendField(thymioMsg("Green:"));
        this.appendValueInput("BLUE")
            .setCheck("Number")
            .appendField(thymioMsg("Blue:"));
        this.setInputsInline(true);
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#F1C40F");
        this.setTooltip(thymioMsg("Set bottom left RGB LED color (0-32 for each channel)"));
    }
};

Blockly.Blocks['thymio_set_led_bottom_right'] = {
    init: function() {
        this.appendValueInput("RED")
            .setCheck("Number")
            .appendField(thymioMsg("Set bottom right LED - Red:"));
        this.appendValueInput("GREEN")
            .setCheck("Number")
            .appendField(thymioMsg("Green:"));
        this.appendValueInput("BLUE")
            .setCheck("Number")
            .appendField(thymioMsg("Blue:"));
        this.setInputsInline(true);
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#F1C40F");
        this.setTooltip(thymioMsg("Set bottom right RGB LED color (0-32 for each channel)"));
    }
};

Blockly.Blocks['thymio_set_led_circle'] = {
    init: function() {
        this.appendDummyInput()
            .appendField(thymioMsg("Set circle LED"))
            .appendField(new Blockly.FieldDropdown([
                [thymioMsg("0 - Front"), "0"],
                ["1", "1"],
                ["2", "2"],
                [thymioMsg("3 - Right"), "3"],
                [thymioMsg("4 - Back"), "4"],
                ["5", "5"],
                ["6", "6"],
                [thymioMsg("7 - Left"), "7"]
            ]), "LED_INDEX");
        this.appendValueInput("INTENSITY")
            .setCheck("Number")
            .appendField(thymioMsg("to intensity"));
        this.setInputsInline(true);
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#F1C40F");
        this.setTooltip(thymioMsg("Set one of the 8 circle LEDs (0-32)"));
    }
};

Blockly.Blocks['thymio_set_led_circle_all'] = {
    init: function() {
        this.appendValueInput("LED0")
            .setCheck("Number")
            .appendField(thymioMsg("Set all circle LEDs - 0:"));
        this.appendValueInput("LED1")
            .setCheck("Number")
            .appendField("1:");
        this.appendValueInput("LED2")
            .setCheck("Number")
            .appendField("2:");
        this.appendValueInput("LED3")
            .setCheck("Number")
            .appendField("3:");
        this.appendValueInput("LED4")
            .setCheck("Number")
            .appendField("4:");
        this.appendValueInput("LED5")
            .setCheck("Number")
            .appendField("5:");
        this.appendValueInput("LED6")
            .setCheck("Number")
            .appendField("6:");
        this.appendValueInput("LED7")
            .setCheck("Number")
            .appendField("7:");
        this.setInputsInline(false);
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#F1C40F");
        this.setTooltip(thymioMsg("Set all 8 circle LEDs at once (0-32 each)"));
    }
};

Blockly.Blocks['thymio_leds_off'] = {
    init: function() {
        this.appendDummyInput()
            .appendField(thymioMsg("Turn off all LEDs"));
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#F1C40F");
        this.setTooltip(thymioMsg("Turn off all LEDs"));
    }
};

// ============================================================================
// THYMIO SOUND ACTION BLOCKS
// ============================================================================

Blockly.Blocks['thymio_play_tone'] = {
    init: function() {
        this.appendValueInput("FREQUENCY")
            .setCheck("Number")
            .appendField(thymioMsg("Play tone at frequency"));
        this.appendValueInput("DURATION")
            .setCheck("Number")
            .appendField(thymioMsg("Hz for"));
        this.appendDummyInput()
            .appendField(thymioMsg("sixtieths of second"));
        this.setInputsInline(true);
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#9B59B6");
        this.setTooltip(thymioMsg("Play a tone (frequency in Hz, duration in 1/60 second units)"));
    }
};

Blockly.Blocks['thymio_play_system_sound'] = {
    init: function() {
        this.appendDummyInput()
            .appendField(thymioMsg("Play system sound"))
            .appendField(new Blockly.FieldDropdown([
                [thymioMsg("0 - Startup"), "0"],
                [thymioMsg("1 - Shutdown"), "1"],
                [thymioMsg("2 - Arrow"), "2"],
                [thymioMsg("3 - Central"), "3"],
                [thymioMsg("4 - Free Fall"), "4"],
                [thymioMsg("5 - Collision"), "5"],
                [thymioMsg("6 - Target Friendly"), "6"],
                [thymioMsg("7 - Target Detected"), "7"]
            ]), "SOUND_ID");
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#9B59B6");
        this.setTooltip(thymioMsg("Play a built-in system sound"));
    }
};

Blockly.Blocks['thymio_stop_sound'] = {
    init: function() {
        this.appendDummyInput()
            .appendField(thymioMsg("Stop sound"));
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#9B59B6");
        this.setTooltip(thymioMsg("Stop currently playing sound"));
    }
};

// ============================================================================
// THYMIO SENSOR READING ACTION BLOCKS
// ============================================================================

Blockly.Blocks['thymio_read_proximity'] = {
    init: function() {
        this.appendDummyInput()
            .appendField(thymioMsg("Read proximity sensor"))
            .appendField(new Blockly.FieldDropdown([
                [thymioMsg("0 - Front Left Far"), "0"],
                [thymioMsg("1 - Front Left"), "1"],
                [thymioMsg("2 - Front Center"), "2"],
                [thymioMsg("3 - Front Right"), "3"],
                [thymioMsg("4 - Front Right Far"), "4"],
                [thymioMsg("5 - Back Left"), "5"],
                [thymioMsg("6 - Back Right"), "6"]
            ]), "SENSOR_INDEX");
        this.appendDummyInput()
            .appendField(thymioMsg("into variable"))
            .appendField(new Blockly.FieldTextInput("prox_value"), "VARIABLE");
        this.setInputsInline(true);
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#3498DB");
        this.setTooltip(thymioMsg("Read proximity sensor value (0-4000) into variable"));
    }
};

Blockly.Blocks['thymio_read_ground'] = {
    init: function() {
        this.appendDummyInput()
            .appendField(thymioMsg("Read ground sensor"))
            .appendField(new Blockly.FieldDropdown([
                [thymioMsg("0 - Left"), "0"],
                [thymioMsg("1 - Right"), "1"]
            ]), "SENSOR_INDEX");
        this.appendDummyInput()
            .appendField(thymioMsg("into variable"))
            .appendField(new Blockly.FieldTextInput("ground_value"), "VARIABLE");
        this.setInputsInline(true);
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#3498DB");
        this.setTooltip(thymioMsg("Read ground sensor value into variable"));
    }
};

Blockly.Blocks['thymio_read_button'] = {
    init: function() {
        this.appendDummyInput()
            .appendField(thymioMsg("Read button"))
            .appendField(new Blockly.FieldDropdown([
                [thymioMsg("forward"), "forward"],
                [thymioMsg("backward"), "backward"],
                [thymioMsg("left"), "left"],
                [thymioMsg("right"), "right"],
                [thymioMsg("center"), "center"]
            ]), "BUTTON");
        this.appendDummyInput()
            .appendField(thymioMsg("into variable"))
            .appendField(new Blockly.FieldTextInput("button_state"), "VARIABLE");
        this.setInputsInline(true);
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#3498DB");
        this.setTooltip(thymioMsg("Read button state (0=released, 1=pressed) into variable"));
    }
};

// ============================================================================
// THYMIO CONDITION ACTION BLOCKS
// ============================================================================

Blockly.Blocks['thymio_if_proximity'] = {
    init: function() {
        this.appendDummyInput()
            .appendField(thymioMsg("If proximity sensor"))
            .appendField(new Blockly.FieldDropdown([
                [thymioMsg("0 - Front Left Far"), "0"],
                [thymioMsg("1 - Front Left"), "1"],
                [thymioMsg("2 - Front Center"), "2"],
                [thymioMsg("3 - Front Right"), "3"],
                [thymioMsg("4 - Front Right Far"), "4"],
                [thymioMsg("5 - Back Left"), "5"],
                [thymioMsg("6 - Back Right"), "6"]
            ]), "SENSOR_INDEX")
            .appendField(new Blockly.FieldDropdown([
                [">", ">"],
                [">=", ">="],
                ["<", "<"],
                ["<=", "<="],
                ["==", "=="],
                ["!=", "!="]
            ]), "COMPARISON");
        this.appendValueInput("THRESHOLD")
            .setCheck("Number");
        this.appendStatementInput("DO")
            .setCheck(null)
            .appendField(thymioMsg("then"));
        this.setInputsInline(true);
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#E67E22");
        this.setTooltip(thymioMsg("Execute actions if proximity sensor matches condition (0-4000)"));
    }
};

Blockly.Blocks['thymio_if_ground_dark'] = {
    init: function() {
        this.appendDummyInput()
            .appendField(thymioMsg("If ground sensor"))
            .appendField(new Blockly.FieldDropdown([
                [thymioMsg("0 - Left"), "0"],
                [thymioMsg("1 - Right"), "1"]
            ]), "SENSOR_INDEX")
            .appendField(thymioMsg("is dark (below"));
        this.appendValueInput("THRESHOLD")
            .setCheck("Number");
        this.appendDummyInput()
            .appendField(")");
        this.appendStatementInput("DO")
            .setCheck(null)
            .appendField(thymioMsg("then"));
        this.setInputsInline(true);
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#E67E22");
        this.setTooltip(thymioMsg("Execute actions if ground sensor detects dark surface"));
    }
};

Blockly.Blocks['thymio_if_ground_light'] = {
    init: function() {
        this.appendDummyInput()
            .appendField(thymioMsg("If ground sensor"))
            .appendField(new Blockly.FieldDropdown([
                [thymioMsg("0 - Left"), "0"],
                [thymioMsg("1 - Right"), "1"]
            ]), "SENSOR_INDEX")
            .appendField(thymioMsg("is light (above"));
        this.appendValueInput("THRESHOLD")
            .setCheck("Number");
        this.appendDummyInput()
            .appendField(")");
        this.appendStatementInput("DO")
            .setCheck(null)
            .appendField(thymioMsg("then"));
        this.setInputsInline(true);
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#E67E22");
        this.setTooltip(thymioMsg("Execute actions if ground sensor detects light surface"));
    }
};

Blockly.Blocks['thymio_if_button_pressed'] = {
    init: function() {
        this.appendDummyInput()
            .appendField(thymioMsg("If button"))
            .appendField(new Blockly.FieldDropdown([
                [thymioMsg("forward"), "forward"],
                [thymioMsg("backward"), "backward"],
                [thymioMsg("left"), "left"],
                [thymioMsg("right"), "right"],
                [thymioMsg("center"), "center"]
            ]), "BUTTON")
            .appendField(thymioMsg("is pressed"));
        this.appendStatementInput("DO")
            .setCheck(null)
            .appendField(thymioMsg("then"));
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#E67E22");
        this.setTooltip(thymioMsg("Execute actions if button is currently pressed"));
    }
};

Blockly.Blocks['thymio_if_button_released'] = {
    init: function() {
        this.appendDummyInput()
            .appendField(thymioMsg("If button"))
            .appendField(new Blockly.FieldDropdown([
                [thymioMsg("forward"), "forward"],
                [thymioMsg("backward"), "backward"],
                [thymioMsg("left"), "left"],
                [thymioMsg("right"), "right"],
                [thymioMsg("center"), "center"]
            ]), "BUTTON")
            .appendField(thymioMsg("is released"));
        this.appendStatementInput("DO")
            .setCheck(null)
            .appendField(thymioMsg("then"));
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#E67E22");
        this.setTooltip(thymioMsg("Execute actions if button is currently released"));
    }
};

Blockly.Blocks['thymio_if_variable'] = {
    init: function() {
        this.appendDummyInput()
            .appendField(thymioMsg("If variable"))
            .appendField(new Blockly.FieldTextInput("state"), "VARIABLE")
            .appendField(new Blockly.FieldDropdown([
                ["==", "=="],
                ["!=", "!="],
                ["<", "<"],
                ["<=", "<="],
                [">", ">"],
                [">=", ">="]
            ]), "COMPARISON");
        this.appendValueInput("VALUE")
            .setCheck("Number");
        this.appendStatementInput("DO")
            .setCheck(null)
            .appendField(thymioMsg("then"));
        this.setInputsInline(true);
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#E67E22");
        this.setTooltip(thymioMsg("Execute actions if variable matches condition"));
    }
};

// ============================================================================
// THYMIO TIMING ACTION BLOCKS
// ============================================================================

Blockly.Blocks['thymio_set_timer_period'] = {
    init: function() {
        this.appendDummyInput()
            .appendField(thymioMsg("Set Thymio timer"))
            .appendField(new Blockly.FieldDropdown([
                ["0", "0"],
                ["1", "1"]
            ]), "TIMER_ID");
        this.appendValueInput("PERIOD")
            .setCheck("Number")
            .appendField(thymioMsg("period to"));
        this.appendDummyInput()
            .appendField(thymioMsg("ms"));
        this.setInputsInline(true);
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#FF6B6B");
        this.setTooltip(thymioMsg("Set timer period in milliseconds"));
    }
};

// ============================================================================
// THYMIO VARIABLE ACTION BLOCKS
// ============================================================================

Blockly.Blocks['thymio_set_variable'] = {
    init: function() {
        this.appendDummyInput()
            .appendField(thymioMsg("Set Thymio variable"))
            .appendField(new Blockly.FieldTextInput("state"), "VARIABLE");
        this.appendValueInput("VALUE")
            .setCheck("Number")
            .appendField(thymioMsg("to"));
        this.setInputsInline(true);
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#2ECC71");
        this.setTooltip(thymioMsg("Set a Thymio variable (-32768 to 32767)"));
    }
};

Blockly.Blocks['thymio_increase_variable'] = {
    init: function() {
        this.appendDummyInput()
            .appendField(thymioMsg("Increase Thymio variable"))
            .appendField(new Blockly.FieldTextInput("counter"), "VARIABLE");
        this.appendValueInput("AMOUNT")
            .setCheck("Number")
            .appendField(thymioMsg("by"));
        this.setInputsInline(true);
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#2ECC71");
        this.setTooltip(thymioMsg("Increase a Thymio variable by amount"));
    }
};

Blockly.Blocks['thymio_decrease_variable'] = {
    init: function() {
        this.appendDummyInput()
            .appendField(thymioMsg("Decrease Thymio variable"))
            .appendField(new Blockly.FieldTextInput("counter"), "VARIABLE");
        this.appendValueInput("AMOUNT")
            .setCheck("Number")
            .appendField(thymioMsg("by"));
        this.setInputsInline(true);
        this.setPreviousStatement(true, null);
        this.setNextStatement(true, null);
        this.setColour("#2ECC71");
        this.setTooltip(thymioMsg("Decrease a Thymio variable by amount"));
    }
};
