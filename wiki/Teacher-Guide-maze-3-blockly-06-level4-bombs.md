# Maze 3 with Blockly — Lesson 6: Triggers and Bombs — Teacher Guide

*[Home](Home) | [Teacher resources](Teacher-Resources)*

**Download:** [PDF](downloads/Teacher-Guide-maze-3-blockly-06-level4-bombs.pdf) · [ODT](downloads/Teacher-Guide-maze-3-blockly-06-level4-bombs.odt) · [Reference projects (ZIP)](downloads/solutions/maze_3_course_reference_projects.zip)

---

Sixth lesson of *Maze 3 with Blockly* (sample **Maze — Level 3**). Students should have done lessons 3 (a sweet's **When destroyed** scores) and 4 (doors). The same lesson with the Events list is lesson 6 of *Maze 3, level by level*.

## Overview

Level 4 adds three objects. `obj_trigger` (a plate) runs, in **When colliding with** `obj_person`, **Play Sound**, **Change Instance** (into `obj_explosion`, **Perform Events:** ticked) and **Destroy this instance**. `obj_bomb` has no blocks. `obj_explosion` steps 200 pixels aside with **Jump to x:**, runs **Destroy at Position** (`non-solid`, radius 64) aimed back at the middle of the bomb's square, jumps back, and removes itself in **Other event: Animation End**. The lesson's two ideas: an action can **apply to** other objects, and a block that hits "everything in range" can hit the object that runs it.

> WARNING: **Applies to is not shown on the blocks.** The **Change Instance** block works on **Object:** `obj_bomb`, but the Blockly block has no field for it: it can neither show nor change **Applies to**. It does keep it: editing another field of the block, or saving, leaves it unchanged (checked by a round trip through the real Blockly page). Students see it in the **📋 Event List** tab (step 4). A **Change Instance** block taken fresh from the toolbox applies to the object that runs it, the plate.

> **Info:** Maths hook: the radius is a distance, `√(dx² + dy²)`. It is measured to each instance's position, its top-left corner, not its middle, which is why the smaller blast in step 13 is not symmetrical.

## Suggested Timing (45 minutes)

| Segment | Time | What happens |
|---|---|---|
| Play | 5 min | Part 1 |
| The plate and Applies to | 10 min | Part 2, steps 3-6 |
| The explosion | 15 min | Part 2, steps 7-11, with Part C, question 1 on the board |
| The second plate | 5 min | Part 2, step 12 |
| Modify | 10 min | Part 3, steps 13-14 |


## Step-by-Step Walkthrough and Common Issues

**The plate.** In level 4 the cat starts at (32, 416) and the near plate is two squares to the right, at (96, 416); the bombs are at (64, 64) and (384, 64), each beside a passage blocked by two sweets. **Change Instance** applied to **Object:** `obj_bomb` changes **every** bomb in the room at once. With **Perform Events:** ticked, the new explosion's **When created** runs; that is what does the damage. Checked in the game: both bombs become explosions in the same step, the four passage sweets go, the score rises by 20, and one plate is left.

**The explosion.** Its **When created** holds **Jump to x:** -200 **y:** -200 **relative**; **Destroy at Position** **Object:** `non-solid`, **X:** `200+16`, **Y:** `200+16`, **Relative:** ticked, **Radius:** 64; **Jump to x:** 200 **y:** 200 **relative**. The target point is the middle of the bomb's square. **Destroy at Position** with `non-solid` destroys every non-solid instance in range, the explosion included; standing 200 pixels away while it fires keeps it out of range. The animation has 16 pictures; the explosion is on screen for 16 steps (about half a second at room speed 30), then **Other event: Animation End** runs **Destroy this instance**.

**Depth.** The bomb has depth 10 and the explosion −10 (a lower depth is drawn in front). Students can see it in the object editor's **Depth** field, next to Parent. If they ask why the explosion covers the walls (depth 0), open `obj_explosion` together: set its depth to 20 and the explosion is drawn behind the walls.

**The second plate.** It is behind the door at the bottom right (lesson 4: the door opens when the ten middle sweets are eaten). It runs the same blocks, but by then there are no bombs left, so **Change Instance** has nothing to change. Checked: the plate disappears and nothing explodes.

**Modify (steps 13-14).** Step 13: click the **64** after **Radius:** and type 32. Step 14: right-click each **Jump to x:** block and choose **Delete Block** (dragging the first one would take the blocks under it along), then set **X:** and **Y:** of **Destroy at Position** to `16`. Both edits, made exactly this way in the real Blockly page, were checked in the engine: with radius 32 the far-left passage sweet survives; without the jumps the sweets still go but the explosion never appears, not even for one frame.

**Common errors** (all checked in the game):
- A **Change Instance** block taken from the toolbox (to replace one that was deleted) applies to the plate itself: the plate turns into an explosion, right under the cat, and the explosion blows the cat away; the bombs stay. Fix it in the **📋 Event List**: double-click *Change Instance* and set **Applies to** to **Object:** `obj_bomb`.
- **Perform Events:** unticked: explosions appear but their **When created** never runs, so nothing is cleared (**Animation End** still removes them).
- **Other event: Animation End** deleted: the explosions stay on screen for ever.

> **Tip:** **Reference projects.** The course downloads include the sample with **Radius** 32, and without the jumps, the same as for *Maze 3, level by level*.

## Vocabulary Introduced

| Term | What it means here |
|---|---|
| Applies to | Which object an action works on: Self, Other, or every instance of an Object (set in the Event List, not on the block) |
| Change Instance | Turns instances into another object, at the same place |
| Perform Events | On Change Instance: run the new object's **When created** |
| Non-solid | Every instance whose object is not Solid |
| Radius | Distance in pixels around the target point |
| Animation End | Event run when the sprite's animation reaches its last picture |


## Discussion Questions

- Why does the bomb need no blocks at all?
- What else could a plate change? (Doors into floor, monsters into sweets...)
- Is stepping aside the only way to stop the explosion destroying itself? (A filter for one object only: `obj_diamond`.) Why might the author have chosen `non-solid`?
- What would happen if a monster stood next to a bomb when it exploded?
- Why might the blocks leave **Applies to** out? Is it a problem?

## Differentiation

- **Support:** act it out: one student is the plate, two are bombs; the plate says "all bombs: become explosions". Then draw the blast circle on squared paper.
- **Extension:** the *Push further* challenge (bombs into sweets: change the **Change Into:** drop-down); the *Invent* challenge (two bomb objects, one plate per side).

## Worksheet Answer Key

**Part A:** 1-C, 2-D, 3-A, 4-B.

**Part B:** 1. `obj_bomb`. 2. `obj_trigger`. 3. `obj_explosion`. 4. `obj_explosion`. 5. `obj_trigger`.

**Part C:**

1. 1: **Jump to x:** -200 **y:** -200 **relative**: step 200 pixels left and up. 2: **Destroy at Position** `non-solid`, `200+16`, `200+16`, **Relative:** ticked, radius 64: destroy every non-solid instance near the middle of the bomb's square. 3: **Jump to x:** 200 **y:** 200 **relative**: come back.
2. The explosion is non-solid too, so it would destroy itself at once and never be seen. It steps 200 pixels away, fires at a point 200+16 pixels from there (back at the bomb's square), and returns.
3. In the **📋 Event List** tab, by double-clicking *Change Instance*: **Applies to** is **Object:** `obj_bomb`.
4. The first plate already changed both bombs into explosions, which removed themselves. **Change Instance** applies to every `obj_bomb` and there are none left.

**Parts D and E:** completion and reflection. Part 3, step 13: the far-left sweet, at (32, 96), survives. The distance is measured to each sweet's top-left corner: that one is about 51 pixels from the blast point (80, 80); the other three are about 23 pixels from theirs.

## Rubric: Triggers and Bombs

| Level | What the student can show |
|---|---|
| 4 - Complete | Explains Applies to, Perform Events and why the explosion steps aside; did both modifications and explains which sweet survives |
| 3 - Working | Explains Applies to and the jumps; did one modification |
| 2 - Partly there | Finds the three objects and their blocks, but cannot explain the jumps |
| 1 - Started | Played level 4 and opened the plate |


## End-of-Session Checklist

- [ ] Every student's copy has the original explosion back (both jumps)
- [ ] Every student can say what **Applies to** means, and where to see it
- [ ] Note who needs the "an action can hit its own object" idea again
