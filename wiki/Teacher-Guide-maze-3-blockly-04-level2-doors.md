# Maze 3 with Blockly — Lesson 4: Doors That Open by Themselves — Teacher Guide

*[Home](Home) | [Teacher resources](Teacher-Resources)*

**Download:** [PDF](downloads/Teacher-Guide-maze-3-blockly-04-level2-doors.pdf) · [ODT](downloads/Teacher-Guide-maze-3-blockly-04-level2-doors.odt) · [Reference projects (ZIP)](downloads/solutions/maze_3_course_reference_projects.zip)

---

Fourth lesson of *Maze 3 with Blockly* (sample **Maze — Level 3**). Students should have done lessons 1-3. The same lesson with the Events list is lesson 4 of *Maze 3, level by level*.

## Overview

Level 2 adds one object, `obj_door`, and it carries three ideas: the **Every step** block (code that runs on every step, here 30 times a second), a question that **counts instances** (**Test Instance Count**: are there 0 `obj_diamond` left?), and the **Start Block** … **End Block** pair, so that one question controls two blocks. The door is also a third use of inheritance: as a child of `wall_corner`, it stops the cat with no block of its own.

> **Info:** This is a different style of question from lesson 3. There, **If next room exists** holds its blocks in **then** and **else** mouths. Here, as with **Test Grid Alignment** in lesson 2, the question is a flat block that controls the next block under it, and **Start Block** … **End Block** makes "the next block" a group. Blockly shows the whole thing as one flat stack, in the same order as the Events list; it is worth drawing the two shapes side by side on the board.

## Suggested Timing (45 minutes)

| Segment | Time | What happens |
|---|---|---|
| Play | 5 min | Part 1: the door blocks, then vanishes after the 20th sweet |
| The door is a wall | 5 min | Part 2, step 3: parent `wall_corner` |
| Every step and the question | 15 min | Part 2, steps 4-8 |
| Modify | 15 min | Part 3: 10 sweets left; removing the pair |
| Worksheet | 5 min | Parts A and B in class |


## Step-by-Step Walkthrough and Common Issues

**The door is a wall.** `obj_door` is solid with the parent `wall_corner`: placed under the cat at (32, 96) and walked up, the cat stops under the door and cannot reach the flag at (32, 32).

**Every step and the question.** The only event block is **Every step**: **Test Instance Count** with **Object:** `obj_diamond`, **Number:** 0, **Comparison:** `equal`; then **Start Block**, **Play Sound**, **Destroy this instance**, **End Block**. Level 2 has 20 sweets. The door stays while one sweet is left and disappears on the step after the last one is eaten. Level 3 has four doors; they all open together, since each asks the same question.

**Common misconception:** students think the door "notices" the last sweet. Make it explicit that the door asks the same question 30 times a second and the answer changes; nothing is sent to the door.

**A word clash.** In this course everything is a "block", and **Start Block** / **End Block** are blocks too. Call them "the pair" or "the brackets" to avoid "the block block".

**Changing the condition (step 9).** **Number:** 10 with **Comparison:** `less_equal` opens the door once 10 sweets are left (checked in the engine with the blocks edited this way: still closed with 11, open with 10). In French the drop-down shows `inférieur ou égal`; in English it shows the raw value `less_equal`.

**Removing the pair (step 10).** The most instructive moment of the lesson, and the most error-prone in Blockly. Dragging a block drags every block under it, so a student who drags **Start Block** to the trash throws away the whole stack. The handout uses the right-click menu instead: **Delete Block** removes only that block and the blocks under it move up (checked in the engine: the question then controls only **Play Sound**, and **Destroy this instance** runs unconditionally on the first step, so the door is gone before the player moves). Ask students to predict before testing. To put the pair back, they take **Start Block** and **End Block** from the toolbox's **Control** category and drop each in place.

> **Tip:** **Reference projects.** The course downloads include the sample with the door opening at 10 sweets, and with the pair removed, the same as for *Maze 3, level by level*.

## Vocabulary Introduced

| Term | What it means here |
|---|---|
| Every step | Event block that runs on every step while the object exists |
| Instance | One copy of an object in a room |
| Test Instance Count | Question block that counts the instances of an object |
| Start Block … End Block | A group of blocks controlled by one question |


## Discussion Questions

- Is it wasteful to ask the same question 30 times a second? What would be the alternative?
- Why is the rule written in the door and not in the sweet?
- Which other game rules could be "watch until it becomes true"? (Win when all enemies are gone; a timer.)
- Why do all four doors of level 3 open at the same moment?

## Differentiation

- **Support:** print the picture of the door's blocks and let students draw a bracket from **Start Block** to **End Block**; act it out (a student is the door and asks "any sweets left?" while others "eat" paper sweets).
- **Extension:** the *Push further* challenge (a door that waits for the monsters, using **Test Instance Count** on a monster object).

## Worksheet Answer Key

**Part A:** 1-D, 2-C, 3-A, 4-B.

**Part B:** 1. "Are there exactly 0 sweets left in the room?" 2. **Play Sound** and **Destroy this instance** (the blocks between **Start Block** and **End Block**). 3. The door itself (the object that runs the block). 4. `wall_corner`: the door is its child, so the cat's **When colliding with** `wall_corner` block stops the cat at the door.

**Part C:**

1. 40 s × 30 = about 1200 times.
2. **Start Block** and **End Block** were removed. The question then controls only **Play Sound**, so **Destroy this instance** runs on every step, starting with the first one.
3. No: every door is an instance of the same `obj_door`, so each one runs the same **Every step** block and opens when the last sweet is gone.

**Parts D and E:** completion and reflection.

## Rubric: Doors

| Level | What the student can show |
|---|---|
| 4 - Complete | Explains **Every step**, the question and the pair, and why the door stops the cat; did both modifications and predicted the result of removing the pair |
| 3 - Working | Explains the question and the pair; did one modification |
| 2 - Partly there | Finds **Every step** but cannot say why the pair is needed |
| 1 - Started | Played level 2 and opened the Blockly tab of `obj_door` |


## End-of-Session Checklist

- [ ] Every student put the pair back and the door's condition back to 0 `equal`
- [ ] Every student can say how often an **Every step** block runs
- [ ] Note who still mixes up "the next block" and "the pair"
