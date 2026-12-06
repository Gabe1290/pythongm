# Maze 3 — Lesson 5: Monsters — Teacher Guide

*[Home](Home) | [Teacher resources](Teacher-Resources)*

**Download:** [PDF](downloads/Teacher-Guide-maze-3-05-level3-monsters.pdf) · [ODT](downloads/Teacher-Guide-maze-3-05-level3-monsters.odt) · [Reference projects (ZIP)](downloads/solutions/maze_3_course_reference_projects.zip)

---

Fifth lesson of *Maze 3, level by level* (sample **Maze — Level 3**). Students should have done lessons 2 (parents) and 4 (a question controls the next action).

## Overview

Level 3 adds three monster objects. `monster_lr` and `monster_ud` start in a random direction on one axis and bounce off walls with *Reverse Horizontal* / *Reverse Vertical*. `monster_all` starts in any of four directions and, at a wall, runs a **decision chain**: try a quarter turn, check that the way is free, stop if it is (*Exit Event*); otherwise try the other quarter turn; otherwise turn back. The lesson ends with a refactoring: the cat's three identical monster collision events become one, through a new parent object.

> **Info:** Maths hook: directions in degrees (0 right, 90 up, 180 left, 270 down) and adding angles. `direction+90` then `direction+180` is +270 in total, the same as −90: the second try is the other quarter turn.

## Suggested Timing (50 minutes)

| Segment | Time | What happens |
|---|---|---|
| Observe | 5 min | Part 1: sort the six monsters into three kinds |
| Random start, bouncing | 10 min | Part 2, steps 3-6 |
| The decision chain | 15 min | Part 2, step 7, with the table of Part C, question 1 on the board |
| The duplicated events | 5 min | Part 2, step 8 |
| Refactor | 15 min | Part 3, step 10 |


For a 45-minute slot, do step 10 as a demonstration.

## Step-by-Step Walkthrough and Common Issues

**Random start.** Each monster's **Create** event is one *Start Moving (Direction)* with several directions ticked and speed `32/6` (≈ 5.33 pixels a step); with several directions ticked, one is picked at random (checked: over a dozen runs `monster_lr` starts left or right, `monster_ud` up or down, `monster_all` in all four directions). The speed does not divide 32, so the monsters are not on the grid; they do not need to be, since they never stop.

**Bouncing.** `monster_lr`: **Collision with wall_corner** → *Reverse Horizontal*; `monster_ud` → *Reverse Vertical*. Closed doors are children of `wall_corner`, so a monster bounces off a closed door (measured: a `monster_lr` coming from the left turns back before x 160) and goes on past it once the door has opened.

**The decision chain.** `monster_all`'s collision event: *Set Direction & Speed* `direction+90`; *Check Empty* (`hspeed`, `vspeed`, **Relative**, `solid`); *Exit Event*; *Set Direction & Speed* `direction+180`; *Check Empty*; *Exit Event*; *Set Direction & Speed* `direction-90`. *Check Empty* is a question controlling the next action, exactly like the door's question in lesson 4. Checked in the game for a monster moving right into a wall: both sides free → it turns up; up blocked → it turns down; dead end → it turns back. A common error when students experiment: unticking **Relative** makes *Check Empty* look at a fixed point near the top-left corner, which is always a wall, so the monster always turns back.

**The refactor.** The cat has three collision events (with `monster_all`, `monster_ud`, `monster_lr`), each *Play Sound*, *Set Lives* −1 **Relative**, *Restart Room*. With a new object `obj_monster` (no sprite, no events) as the parent of the three monsters, one **Collision with obj_monster** replaces the three (checked: every kind still costs a life). Use the Events list's copy and paste to move the actions. Ask: what if we add a fourth monster? (Give it the parent, nothing else.)

> **Tip:** **Reference projects.** The course downloads include the sample after the refactor, and with `monster_lr` at speed `32/4`.

## Vocabulary Introduced

| Term | What it means here |
|---|---|
| Random | One of the ticked directions, chosen by chance |
| Expression | `32/6`, `direction+90`: computed by the game |
| `direction` | Direction of movement in degrees |
| Check Empty | Question: is that place free of solid objects? |
| Exit Event | Stops the rest of the event |
| Refactoring | Rewriting code so it does the same thing in a better way |


## Discussion Questions

- Why does `monster_all` need *Exit Event* after each question?
- Which monster is the most dangerous, and why?
- Could the cat use the same decision chain? What would it be like to play?
- After the refactor, what has to change to add a new kind of monster?

## Differentiation

- **Support:** give the seven actions on cards and let students put them in order; draw the three wall situations with arrows.
- **Extension:** the *Push further* challenge (a monster that turns the other way first); the *Invent* challenge (a scared monster after a sweet).

## Worksheet Answer Key

**Part A:** 1-C, 2-B, 3-D, 4-A.

**Part B:** 1. `monster_ud`. 2. `monster_lr`. 3. `monster_all`. 4. `monster_all`. 5. `monster_lr`.

**Part C:**

1. Up free, down free: it goes **up** (the first quarter turn, `direction+90`, is free, *Exit Event* stops). Up blocked, down free: it goes **down** (the second try). Both blocked: it goes **back to the left** (`direction-90` after the two failed tries).
2. The same three actions are written three times: any change (a different sound, two lives instead of one) must be made three times, and a fourth monster would need a fourth event. With `obj_monster` as the parent of the three monsters, one **Collision with obj_monster** works for all of them, and for any new child.
3. It bounces back: the door is a child of `wall_corner`, so the monster's **Collision with wall_corner** runs *Reverse Horizontal*. Once the door has opened (no sweets left), there is nothing there any more, and the monster goes on through.

**Parts D and E:** completion and reflection. Part 3, step 9: `32/4` is 8 pixels a step.

## Rubric: Monsters

| Level | What the student can show |
|---|---|
| 4 - Complete | Explains the random start, bouncing and the decision chain with *Exit Event*; completed the refactor and tested all three monsters |
| 3 - Working | Explains bouncing and the chain; started the refactor |
| 2 - Partly there | Sorts the monsters into kinds and finds their events, but cannot explain the chain |
| 1 - Started | Played level 3 and opened a monster |


## End-of-Session Checklist

- [ ] Every student's refactored project still costs a life for each monster
- [ ] Every student can say what *Exit Event* does
- [ ] Note who needs the "question controls the next action" idea again
