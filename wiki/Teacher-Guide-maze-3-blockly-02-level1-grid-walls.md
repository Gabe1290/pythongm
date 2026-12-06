# Maze 3 with Blockly — Lesson 2: Moving on a Grid, Walls and Parents — Teacher Guide

*[Home](Home) | [Teacher resources](Teacher-Resources)*

**Download:** [PDF](downloads/Teacher-Guide-maze-3-blockly-02-level1-grid-walls.pdf) · [ODT](downloads/Teacher-Guide-maze-3-blockly-02-level1-grid-walls.odt) · [Reference projects (ZIP)](downloads/solutions/maze_3_course_reference_projects.zip)

---

Second lesson of *Maze 3 with Blockly* (sample **Maze — Level 3**). Students should have done lesson 1 (they can open an object's Blockly tab, find an event block and change a number in it). The same lesson with the Events list is lesson 2 of *Maze 3, level by level*.

## Overview

Level 1, first half: how the cat moves and what stops it. Three ideas: **held keys** (a **Keyboard: … (held)** block runs on every step), a **question block** (**Test Grid Alignment** lets the block under it run only when the cat sits exactly on a 32-pixel square), and **parent objects** (one **When colliding with** `wall_corner` block also stops the cat at its two children `wall_horizontal` and `wall_vertical`).

> **Info:** Good maths hook: speed 4 crosses a 32-pixel square in 8 steps; any speed that divides 32 keeps the cat on the grid, any other speed makes it miss squares (speed 5 lines up only every 160 pixels, the least common multiple of 5 and 32).

## Suggested Timing (45 minutes)

| Segment | Time | What happens |
|---|---|---|
| Play and predict | 5 min | Part 1: one tap = one square; ask why |
| The arrow keys | 15 min | Part 2, steps 3-6: held key, the question block, **Keyboard: No key**, turning |
| Walls and parents | 10 min | Part 2, steps 7-9 |
| Modify | 10 min | Part 3: speeds 8 and 5 in a block, removing a parent |
| Worksheet | 5 min | Parts A and B in class, C as homework |


## Step-by-Step Walkthrough and Common Issues

**Finding the blocks.** `obj_person` has ten event blocks on its workspace (five of them are for monsters and rocks, met in lessons 5 and 7), more than fit on a small screen: students scroll or zoom out (the **−** button at the bottom right). The event list on the left of the object editor names every event; it is a quick way to check none was missed.

**The arrow keys.** Each of the four **Keyboard: … (held)** arrow blocks holds the same two blocks: **Test Grid Alignment** (32, 32) and **Move** with one arrow's square ticked, **at speed** 4. In Blockly the question does not wrap the block it controls: the two sit one under the other, and the question decides whether the *next* block runs. Point at the ❓; students who read the stack as "two things that both happen" miss the idea. In the running game, a tap on Right moves the cat from x 32 to x 64 and stops, 4 pixels a step.

**The Move block.** Its 3×3 squares are the eight directions plus the middle one, which means **stop** (the block's own tooltip says so). With the middle square ticked, the number **at speed** is ignored: in `obj_person` it is 8 in both stopping blocks and changes nothing.

**Letting go.** **Keyboard: No key** asks the same question, then stops the cat. Since the question is false between squares, the cat finishes the square before stopping. This is the reason the cat never stops halfway.

**Turning.** Hold Right and press Up between squares: the cat keeps going right until the next square, then turns up. In the bottom corridor of level 1 the first opening upwards is at x 160 (measured: Up pressed at x 144, turn at x 160).

**Walls.** `obj_person` has one collision block, **When colliding with** `wall_corner`: **Move** with the middle square (stop), then **Snap to grid size** 32. There is no block for `wall_horizontal` or `wall_vertical`; they have the parent `wall_corner`, and a collision with a child counts as a collision with its parent. The parent is set in the **Parent:** box above the tabs, not with blocks; the two wall objects' Blockly tabs are empty. Removing the parent of `wall_horizontal` lets the cat walk up through the wall above its starting square (part 3, step 12): a striking demonstration.

**Changing the speed.** Click the **4** after **at speed**, type, **Enter**. The speed change made in a block was checked in the engine: at 8 the cat still stops on the next square; at 5 one tap glides five squares.

**Look ahead.** `obj_door` (lesson 4), `obj_block` and `obj_hole` (lesson 7) are also children of `wall_corner`, which is why the cat stops at them too.

> **Tip:** **Reference projects.** The course downloads include the sample with each modification already made (speed 8, speed 5, parent removed), the same as for *Maze 3, level by level*.

## Vocabulary Introduced

| Term | What it means here |
|---|---|
| Grid | 32-pixel squares; everything in the maze is 32×32 |
| Held key | **Keyboard: … (held)**: runs on every step while the key is down |
| Question block | Starts with a ❓; runs the block under it only if its answer is yes |
| Solid | Set on every wall object |
| Parent / child | A child object behaves like its parent, events included |


## Discussion Questions

- Why does the cat need the question in **Keyboard: No key** too, and not only in the arrow keys?
- What other objects in a game might share one parent? (All enemies, all collectables.)
- Which speeds keep the cat on the grid? How do you know without trying?
- What could go wrong if a level designer placed a wall 8 pixels off the grid?

## Differentiation

- **Support:** let students explore with the projector first; give the picture of the **Keyboard: Right Arrow (held)** blocks with the ❓ and the ticked square circled.
- **Extension:** the *Push further* challenge (a new wall kind as a child of `wall_corner`); the *Invent* challenge, whose answer is below.

## Worksheet Answer Key

**Part A:** 1-D, 2-C, 3-A, 4-B.

**Part B:** 1. `obj_person`, **Keyboard: Left Arrow (held)**, its **Move** block. 2. `obj_person`, **Keyboard: No key**, its **Move** block with the middle square. 3. `obj_person`, **When colliding with** `wall_corner` (the horizontal wall's parent). 4. **Snap to grid size**, in that same block.

**Part C:**

1. 32 ÷ 16 = 2 steps. Yes: 16 divides 32, so the cat is exactly on a square every 2 steps and the question in the arrow keys and in **Keyboard: No key** can be true there.
2. At speed 5 the cat is exactly on a square only when the distance travelled is a multiple of both 5 and 32: the first one is 160 pixels, five squares. **Test Grid Alignment** in **Keyboard: No key** is false until then, so the cat cannot stop earlier.
3. That `wall_stone` has the parent `wall_corner` (or a **When colliding with** block of its own in `obj_person`), and that it is placed on the grid. Ticking **Solid** alone is not enough without a collision event.

**Parts D and E:** completion and reflection. In Part D, the middle square of **Move** means stop.

**Challenge answer (*Invent*):** with `wall_corner` as its parent, a sweet still disappears and still scores (it is not solid, and its own collision block destroys it), but the cat's wall block now also runs at each sweet, so the cat stops for one step there before the held key moves it on.

## Rubric: Moving on a Grid

| Level | What the student can show |
|---|---|
| 4 - Complete | Explains the question block and why the cat never stops between squares; explains the parent link with the missing blocks; did the three modifications and can predict a speed's effect |
| 3 - Working | Finds the arrow-key blocks and the wall block; did two modifications |
| 2 - Partly there | Finds the blocks but cannot say why there is none for `wall_horizontal` |
| 1 - Started | Played level 1 and opened the Blockly tab of `obj_person` |


## End-of-Session Checklist

- [ ] Every student put the speed and the parent back
- [ ] Every student can say which block of which object stops the cat at walls
- [ ] Note who needs the parent idea again, before lesson 4
