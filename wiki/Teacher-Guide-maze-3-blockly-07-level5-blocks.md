# Maze 3 with Blockly — Lesson 7: Pushing Blocks into Holes — Teacher Guide

*[Home](Home) | [Teacher resources](Teacher-Resources)*

**Download:** [PDF](downloads/Teacher-Guide-maze-3-blockly-07-level5-blocks.pdf) · [ODT](downloads/Teacher-Guide-maze-3-blockly-07-level5-blocks.odt) · [Reference projects (ZIP)](downloads/solutions/maze_3_course_reference_projects.zip)

---

Seventh and last lesson of *Maze 3 with Blockly* (sample **Maze — Level 3**). Students should have done lessons 2 (parents, **Snap to grid size**, alignment) and 4 (a question block controls the block or group under it). The same lesson with the Events list is lesson 7 of *Maze 3, level by level*.

## Overview

Level 5 adds two objects, both children of `wall_corner` and both **Solid**. `obj_block` (a rock) has one event block, **When colliding with** `obj_person`, holding ten blocks: **Check Empty** one square ahead in the cat's direction (**X:** `8*other.hspeed`, **Y:** `8*other.vspeed`, **Relative:** ticked, **Objects:** `all`); if empty, a group (**Start Block** … **End Block**) with **Play Sound** and **Jump to x:** there; **Else** a group with **If Collision** **Against:** `obj_hole` there and **Jump to x:**. `obj_hole` has **When colliding with** `obj_block`: **Play Sound**, **Destroy other instance** (the rock), **Destroy this instance** (itself). The cat has a **When colliding with** `obj_block` holding only a **Comment** and **Snap to grid size** 32. The lesson's ideas: `other`, positions relative to a speed, Check Empty with Else, If Collision, two objects destroying each other, and a child's event replacing the parent's.

> **Info:** Maths hook: `8*other.hspeed` with a speed of 4, −4 or 0 gives 32, −32 or 0, a signed distance of one square. Part B of the worksheet is a small table of products, and makes the point that a single formula covers four cases.

## Suggested Timing (50 minutes)

| Segment | Time | What happens |
|---|---|---|
| Play | 8 min | Part 1: fill the three holes |
| Pushing a rock | 15 min | Part 2, steps 3-6, with worksheet Part B on the board |
| Filling a hole | 5 min | Part 2, steps 7-8 |
| The event that does nothing | 7 min | Part 2, step 9, then Part 3, step 10 |
| Modify | 15 min | Part 3, steps 11-12 |


## Step-by-Step Walkthrough and Common Issues

**The level.** The cat starts at the bottom left. **There is a second flag two squares to its right**, at (96, 416), and touching it ends the game at once (congratulations message and high-score table, as in lesson 3). It is in the sample as written; warn students before they play, and use step 11 (delete it) as the first modify task. The real goal is the flag at the top right, behind three holes. There are four rocks: three near the top and a spare one at the bottom, which is not needed. Checked: with the monsters taken out, a 90-move solution fills the three holes with the three top rocks and reaches the top flag.

**Reading the rock's blocks.** The X and Y of **Check Empty** are typed straight on the block; those of **If Collision** and of both **Jump to x:** are green text blocks plugged in (lesson 5: a text block holds any expression, the game computes it). **Check Empty** is a flat question block: like the door's question in lesson 4, it controls the block under it, here the whole **Start Block** … **End Block** group; **Else** starts the group that runs when the answer is no.

**Pushing.** The cat walks at 4 pixels a step, so `8*other.hspeed` is exactly one 32-pixel square. Checked in the game: as soon as the cat touches a rock, the rock jumps one square and the cat walks on to the next grid line; a rock against a wall or against another rock does not move, and the cat stops on the grid; a rock pushed towards a hole lands on it, and both disappear at once. **Check Empty** with `all` counts every object, holes included, which is why a hole needs the **Else** group.

**Two meanings of `other`.** In the rock's event `other` is the cat; in the hole's event it is the rock (**Destroy other instance** destroys it). Students often think `other` names a fixed object. Ask, for each event: "who is the other one here?"

**The event that does nothing.** A rock is a child of `wall_corner`, and the cat's **When colliding with** `wall_corner` stops it and snaps it to the grid. Because the cat has an event for `obj_block` itself, that event runs instead (checked: with both present, pushing never stops the cat). Checked: without it, the rock still moves once, but the cat stops at x 164, four pixels past the grid line, and no arrow key moves it again: its keyboard events start with **Test Grid Alignment** (lesson 2). The cat's hole collision goes through `wall_corner` (no event for `obj_hole`), so the cat stops in front of a hole.

**Modify (steps 10-12).** Step 10: the whole event block goes to the trash with what is inside it; this edit, made exactly this way in the real Blockly page, was checked in the engine (the cat freezes after one push). To put it back, a **When colliding with** from **Events** set to `obj_block`, with a **Snap to grid size** from **Motion** inside: a fresh **Snap to grid size** from the toolbox already holds 32 (read from the real toolbox). The **Comment** does nothing when the game runs, so it can be left out. Step 11 is a room edit. Step 12: the eight `8*` edits (two fields on **Check Empty**, six text blocks), made in the real page and checked in the engine: rocks jump two squares, even over another rock. The *Push further* challenge (`0` in the four **Y** places, the **Y:** field of **Check Empty** and three text blocks) was checked the same way: pushed up the rock stays, pushed right it moves.

**Common errors** (all checked in the game):
- The cat's rock event deleted: the cat freezes after one push.
- The blocks after **Else** missing: rocks never go into holes.
- **If Collision** missing after **Else**, so the second **Jump to x:** always runs: a rock pushed against the outer wall goes into it.
- Step 12 (`16*` in the eight X/Y places): rocks jump two squares, even over another rock, because **Check Empty** only looks at the landing square.
- Dragging **Check Empty** to look at it more closely: the blocks under it come along. Put them back under the event block; values are changed by clicking, not dragging.

> **Tip:** **Reference projects.** The course downloads include the sample without the near flag, and the rock pushed only left and right, the same as for *Maze 3, level by level*.

## Vocabulary Introduced

| Term | What it means here |
|---|---|
| `other` | In a collision event, the other object of that collision |
| `other.hspeed` / `other.vspeed` | The other object's speed, in pixels a step, signed |
| Check Empty | Question: is that place free of objects (here, of all objects)? |
| Else | The blocks run when the question's answer is no |
| If Collision | Question: would this object collide with the given one at that place? |
| Override | An event for a child object runs instead of the event for its parent |


## Discussion Questions

- Why does the rock use the cat's speed and not its own?
- Why is the hole solid? What would happen if it were not?
- The cat's rock event "does nothing". Is it really useless?
- How would you make a rock that slides until it hits something?

## Differentiation

- **Support:** play on squared paper first: draw the top of the level, cut out three rocks, and solve it by hand before the computer.
- **Extension:** the *Invent* challenge, a level where the order of the pushes matters; or rocks that can be pulled.

## Worksheet Answer Key

**Part A:** 1-C, 2-D, 3-A, 4-B.

**Part B:** right: 4, 32, 0. Left: −4, −32, 0. Up: 0, 0, −32. Down: 0, 0, 32.

**Part C:**

1. An empty square: **moves**. A wall: **stays**. Another rock: **stays**. A hole: **fills the hole** (the rock and the hole both disappear).
2. The rock. In the hole's **When colliding with** `obj_block` the other object is the rock; in the rock's **When colliding with** `obj_person` it is the cat. `other` always means the other object of the collision whose event is running.
3. The cat would run its **When colliding with** `wall_corner` instead, because a rock is a child of `wall_corner`: it stops after its first push, off the grid, and can no longer move. An event for the child itself replaces the parent's one.

**Parts D and E:** completion and reflection. *Try this* challenge: four rocks for three holes; the bottom rock is not needed.

## Rubric: Blocks and Holes

| Level | What the student can show |
|---|---|
| 4 - Complete | Explains `other` in both events, the formula `8*other.hspeed`, Check Empty with Else and If Collision, and the cat's override event; did steps 10-12 |
| 3 - Working | Explains `other` and the push; did two modifications |
| 2 - Partly there | Solved the level and found the event blocks, but cannot explain `other` |
| 1 - Started | Played level 5 and opened the rock |


## End-of-Session Checklist

- [ ] Every student's copy has the cat's rock event and the `8*` values back
- [ ] Every student can say what `other` means in a collision event
- [ ] Note who needs the parent and child events idea again
