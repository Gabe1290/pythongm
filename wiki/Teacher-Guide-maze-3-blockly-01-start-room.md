# Maze 3 with Blockly — Lesson 1: The Start Room — Teacher Guide

*[Home](Home) | [Teacher resources](Teacher-Resources)*

**Download:** [PDF](downloads/Teacher-Guide-maze-3-blockly-01-start-room.pdf) · [ODT](downloads/Teacher-Guide-maze-3-blockly-01-start-room.odt) · [Reference projects (ZIP)](downloads/solutions/maze_3_course_reference_projects.zip)

---

First lesson of the course *Maze 3 with Blockly*, built on the bundled sample **Maze — Level 3** (Welcome tab, **Try a sample game**). Students study the finished game rather than build it, reading and changing its objects as blocks in the object editor's **Blockly** tab. Prerequisites: they can open a project, run it with **F5**, and open an object and a room (Tutorial 1 is enough). The same lesson, with the Events list instead of blocks, is lesson 1 of *Maze 3, level by level*.

## Overview

Before any level is played, a game has to be set up. This lesson looks at the start room only: an invisible **controller** object whose **When created** block sets the score, the lives, the window caption and the music, a **Keyboard: Space (held)** block that moves on to level 1, and a title screen made of **two background layers** with no drawing block at all. It is also the students' first look at the Blockly tab: the toolbox, event blocks, and the blocks inside them running from top to bottom.

> **Info:** Students will not change gameplay yet. What they should take away is how to read an object's blocks, *where* a game puts its starting values, and that a picture can do the work of many drawing blocks.

## Suggested Timing (45 minutes)

| Segment | Time | What happens |
|---|---|---|
| Play | 5 min | Part 1: play level 1, notice the title bar |
| Splash screen | 10 min | Part 2, steps 3-5: the two background layers |
| The Blockly tab | 5 min | Part 2, step 7: toolbox, event blocks, the Event List shows the same |
| The controller | 10 min | Part 2, steps 6 and 8-11: invisible object, When created, Space, Restart Game |
| Modify | 10 min | Part 3: five lives in a block, move the title, hide the bricks |
| Worksheet | 5 min | Parts A and B in class, C as homework |


For a shorter slot, demonstrate the background layers on the projector and let students do steps 6-12 only.

## Step-by-Step Walkthrough and Common Issues

**The splash screen.** The room's **Background Layers** dialog (**Backgrounds: > Configure...** in the room properties) has eight slots. Background 0 is `background_tiles` (32×32) with **Tile H** and **Tile V**; Background 1 is `background_start` (480×480) at (0, 0). The title picture is about 82% transparent, which is why the bricks show between the letters. Common confusion: students look for the title in the room's object list or in a drawing block. There is none.

**The Blockly tab.** The editor opens on the **📋 Event List** tab; students click **🧩 Blockly** in the middle of the editor (the screenshot in the handout outlines it). The page takes a few seconds to load the first time. The two tabs show the same events: a value changed in a block is in the Event List a moment later, and the reverse. The toolbox only matters when adding blocks, which this course rarely asks for.

**The invisible controller.** `controller_start` has no sprite and **Visible** unticked. Students often expect an invisible object to do nothing. Make the point explicitly: visibility only affects drawing; event blocks still run.

**When created.** Four blocks, in this order: **Set score to** 0, **Set Window Caption** (**Show Score:** and **Show Lives:** ticked), **Set lives to** 3, **Play Music** `sound_background` with **Loop:** ticked. The title bar then reads `Score: 0 | Lives: 3`. Ask why `controller_main` (in every level) has no **When created** block: one there would reset the score at each new level.

**Space.** The block is **Keyboard: Space (held)**, which fires every step while the key is down; **Go to next room** is done on the first one and the start room is gone, so holding Space is harmless. **Restart Game** (used when the lives run out and after level 5, in `controller_main`) goes back to the first room, so **When created** runs again: score 0, lives 3, and the music starts again from the beginning.

**Changing a number.** Click the number in the block, type, press **Enter**. The classic slip: a student drags the whole **Set lives to** block instead of clicking its number, and drops it beside **When created**. A block outside every event block belongs to no event: the game keeps its default 3 lives (checked in the engine). Dragging it back into the mouth, under **Set Window Caption**, fixes it.

> **Tip:** **Reference projects.** The course downloads include one copy of the sample per modification task, already changed, for students who get lost. They are the same as for *Maze 3, level by level*: a change made with blocks is saved exactly like one made in the Events list.

## Vocabulary Introduced

| Term | What it means here |
|---|---|
| Controller | An invisible object that runs actions for the game |
| Event block | A block with a mouth, such as **When created**: when its blocks run |
| Toolbox | The block categories on the left of the Blockly tab |
| Game variable | The score and the lives, shared by the whole game |
| Background layer | One of a room's eight pictures; layer 0 is drawn first |
| Transparent | No colour; the layers underneath show through |


## Discussion Questions

- Why put the starting values in a room that is shown only once per game?
- What else could a title screen show without any blocks? (Rules, credits, a picture of the hero.)
- What is the difference between the window caption and text drawn in the game?
- The Event List and the Blockly tab show the same thing. When is each one easier to read?

## Differentiation

- **Support:** pair students; give them the printed picture of the **When created** blocks and let them circle each number they could change.
- **Extension:** a second start room with the rules (Challenges: *Invent*); a title picture of their own.

## Worksheet Answer Key

**Part A:** 1-C, 2-B, 3-E, 4-D, 5-A.

**Part B:** 1. **Set lives to** 3, inside **When created** of `controller_start`. 2. Background 0 of `room_start`, with **Tile H** and **Tile V** ticked. 3. **Go to next room**, inside **Keyboard: Space (held)** of `controller_start`. 4. **Play Music**, inside **When created** of `controller_start`. 5. **Set Window Caption**, in the same **When created**.

**Part C:**

1. Visibility only decides whether the object is drawn. An invisible object is still in the room, so its event blocks (**When created**, **Keyboard**) still run.
2. The start room: **Restart Game** goes back to the first room, `room_start`. Its `controller_start` is created again, so **When created** sets the score to 0 and the lives to 3.
3. No: the two blocks set two different values and nothing happens in between; the game is drawn only after **When created** has finished. The order matters when one block uses what another one did.

**Parts D and E:** completion and reflection. In Part D's last box the colour is light grey, the room's **Background Color:** (#c0c0c0).

## Rubric: The Start Room

| Level | What the student can show |
|---|---|
| 4 - Complete | Explains the four blocks of **When created** and why they are in the start room; finds both layers and explains the transparency; did all three modifications |
| 3 - Working | Finds **When created** in the Blockly tab and the layers; did two modifications |
| 2 - Partly there | Opens the Blockly tab and finds the controller's blocks but cannot say why the values are set there |
| 1 - Started | Played the game and opened `room_start` |


## End-of-Session Checklist

- [ ] Every student has a saved copy of the project
- [ ] Every student changed the lives in a block and saw the result
- [ ] Note who could not explain **When created**, for lesson 3
