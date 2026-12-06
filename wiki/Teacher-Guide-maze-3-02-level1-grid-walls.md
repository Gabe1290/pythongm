# Maze 3 — Lesson 2: Moving on a Grid, Walls and Parents — Teacher Guide

*[Home](Home) | [Teacher resources](Teacher-Resources)*

**Download:** [PDF](downloads/Teacher-Guide-maze-3-02-level1-grid-walls.pdf) · [ODT](downloads/Teacher-Guide-maze-3-02-level1-grid-walls.odt) · [Reference projects (ZIP)](downloads/solutions/maze_3_course_reference_projects.zip)

---

Second lesson of *Maze 3, level by level* (sample **Maze — Level 3**). Students should have done lesson 1 (they can find an object's events and the room's settings).

## Overview

Level 1, first half: how the cat moves and what stops it. Three ideas: **held keys** (the **Keyboard (held)** event runs on every step), a **question action** (*Test Grid Alignment* lets the next action run only when the cat sits exactly on a 32-pixel square), and **parent objects** (one collision event for `wall_corner` also stops the cat at its two children `wall_horizontal` and `wall_vertical`).

> **Info:** Good maths hook: speed 4 crosses a 32-pixel square in 8 steps; any speed that divides 32 keeps the cat on the grid, any other speed makes it miss squares (speed 5 lines up only every 160 pixels, the least common multiple of 5 and 32).

## Suggested Timing (45 minutes)

| Segment | Time | What happens |
|---|---|---|
| Play and predict | 5 min | Part 1: one tap = one square; ask why |
| The arrow keys | 15 min | Part 2, steps 3-6: held key, the question action, **<No Key>**, turning |
| Walls and parents | 10 min | Part 2, steps 7-9 |
| Modify | 10 min | Part 3: speeds 8 and 5, removing a parent |
| Worksheet | 5 min | Parts A and B in class, C as homework |


## Step-by-Step Walkthrough and Common Issues

**The arrow keys.** Each of the four **Keyboard (held)** arrow events holds the same two actions: *Test Grid Alignment* (32, 32) and *Start Moving (Direction)* at speed 4. Students who read the Events list top to bottom often miss that the first action is a question; point at the ❓ icon. In the running game, a tap on Right moves the cat from x 32 to x 64 and stops, 4 pixels a step.

**Letting go.** **<No Key>** asks the same question, then stops the cat. Since the question is false between squares, the cat finishes the square before stopping. This is the reason the cat never stops halfway.

**Turning.** Hold Right and press Up between squares: the cat keeps going right until the next square, then turns up. In the bottom corridor of level 1 the first opening upwards is at x 160 (measured: Up pressed at x 144, turn at x 160).

**Walls.** `obj_person` has one collision event, with `wall_corner`: *Start Moving (Direction)* **stop**, then *Snap to Grid* 32. There is no event for `wall_horizontal` or `wall_vertical`; they have the parent `wall_corner`, and a collision with a child counts as a collision with its parent. Removing the parent of `wall_horizontal` lets the cat walk up through the wall above its starting square (part 3, step 12): a striking demonstration.

**Look ahead.** `obj_door` (lesson 4), `obj_block` and `obj_hole` (lesson 7) are also children of `wall_corner`, which is why the cat stops at them too.

> **Tip:** **Reference projects.** The course downloads include the sample with each modification already made (speed 8, speed 5, parent removed).

## Vocabulary Introduced

| Term | What it means here |
|---|---|
| Grid | 32-pixel squares; everything in the maze is 32×32 |
| Held key | **Keyboard (held)**: runs on every step while the key is down |
| Question action | Runs the next action only if its answer is yes |
| Solid | Set on every wall object |
| Parent / child | A child object behaves like its parent, events included |


## Discussion Questions

- Why does the cat need the question in **<No Key>** too, and not only in the arrow keys?
- What other objects in a game might share one parent? (All enemies, all collectables.)
- Which speeds keep the cat on the grid? How do you know without trying?
- What could go wrong if a level designer placed a wall 8 pixels off the grid?

## Differentiation

- **Support:** let students explore with the projector first; give the Events picture from the handout with the ❓ circled.
- **Extension:** the *Push further* challenge (a new wall kind as a child of `wall_corner`); the *Invent* challenge, whose answer is below.

## Worksheet Answer Key

**Part A:** 1-D, 2-C, 3-A, 4-B.

**Part B:** 1. `obj_person`, **Keyboard (held) Left Arrow**. 2. `obj_person`, **<No Key>**. 3. `obj_person`, **Collision with wall_corner** (the horizontal wall's parent). 4. *Snap to Grid* in that same collision event.

**Part C:**

1. 32 ÷ 16 = 2 steps. Yes: 16 divides 32, so the cat is exactly on a square every 2 steps and the question in the arrow keys and in **<No Key>** can be true there.
2. At speed 5 the cat is exactly on a square only when the distance travelled is a multiple of both 5 and 32: the first one is 160 pixels, five squares. *Test Grid Alignment* in **<No Key>** is false until then, so the cat cannot stop earlier.
3. That `wall_stone` has the parent `wall_corner` (or a collision event of its own on `obj_person`), and that it is placed on the grid. Ticking **Solid** alone is not enough without a collision event.

**Parts D and E:** completion and reflection.

**Challenge answer (*Invent*):** with `wall_corner` as its parent, a sweet still disappears and still scores (it is not solid, and its own collision event destroys it), but the cat's wall event now also runs at each sweet, so the cat stops for one step there before the held key moves it on.

## Rubric: Moving on a Grid

| Level | What the student can show |
|---|---|
| 4 - Complete | Explains the question action and why the cat never stops between squares; explains the parent link with the missing events; did the three modifications and can predict a speed's effect |
| 3 - Working | Finds the arrow-key events and the wall event; did two modifications |
| 2 - Partly there | Finds the events but cannot say why there is no event for `wall_horizontal` |
| 1 - Started | Played level 1 and opened `obj_person` |


## End-of-Session Checklist

- [ ] Every student put the speed and the parent back
- [ ] Every student can say which object's event stops the cat at walls
- [ ] Note who needs the parent idea again, before lesson 4
