# Maze 3 — Lesson 4: Doors That Open by Themselves — Teacher Guide

*[Home](Home) | [Teacher resources](Teacher-Resources)*

**Download:** [PDF](downloads/Teacher-Guide-maze-3-04-level2-doors.pdf) · [ODT](downloads/Teacher-Guide-maze-3-04-level2-doors.odt) · [Reference projects (ZIP)](downloads/solutions/maze_3_course_reference_projects.zip)

---

Fourth lesson of *Maze 3, level by level* (sample **Maze — Level 3**). Students should have done lessons 2 (parents) and 3 (questions with Then/Else).

## Overview

Level 2 adds one object, `obj_door`, and it carries three ideas: the **Step** event (code that runs on every step, here 30 times a second), a question that **counts instances** (*Test Instance Count*: are there 0 `obj_diamond` left?), and a **block** (*Start Block* … *End Block*) so that one question controls two actions. The door is also a third use of inheritance: as a child of `wall_corner`, it stops the cat with no event of its own.

> **Info:** This is a different style of question from lesson 3. There, the flag's question has nested Then/Else branches. Here, as in GameMaker's classic style, the question controls the next action, and the block makes "the next action" a group. Both are shown in the Events list; it is worth comparing them on the board.

## Suggested Timing (45 minutes)

| Segment | Time | What happens |
|---|---|---|
| Play | 5 min | Part 1: the door blocks, then vanishes after the 20th sweet |
| The door is a wall | 5 min | Part 2, step 3: parent `wall_corner` |
| Step and the question | 15 min | Part 2, steps 4-8 |
| Modify | 15 min | Part 3: 10 sweets left; removing the block |
| Worksheet | 5 min | Parts A and B in class |


## Step-by-Step Walkthrough and Common Issues

**The door is a wall.** `obj_door` is solid with the parent `wall_corner`: placed under the cat at (32, 96) and walked up, the cat stops under the door and cannot reach the flag at (32, 32).

**Step and the question.** The only event is **Step**: *Test Instance Count* with Object `obj_diamond`, Number 0, Comparison `equal`; then *Start Block*, *Play Sound*, *Destroy Instance*, *End Block*. Level 2 has 20 sweets. The door stays while one sweet is left and disappears on the step after the last one is eaten. Level 3 has four doors; they all open together, since each asks the same question.

**Common misconception:** students think the door "notices" the last sweet. Make it explicit that the door asks the same question 30 times a second and the answer changes; nothing is sent to the door.

**The block.** Removing *Start Block* and *End Block* (Part 3, step 10) is the most instructive moment of the lesson: the question then controls only *Play Sound*, and *Destroy Instance* runs unconditionally on the first step, so the door is gone before the player moves. Ask students to predict before testing.

**Changing the condition.** Number 10 with Comparison `less_equal` opens the door once 10 sweets are left (checked: still closed with 11, open with 10).

> **Tip:** **Reference projects.** The course downloads include the sample with the door opening at 10 sweets, and with the block removed.

## Vocabulary Introduced

| Term | What it means here |
|---|---|
| Step event | Runs on every step while the object exists |
| Instance | One copy of an object in a room |
| Test Instance Count | Question that counts the instances of an object |
| Block | *Start Block* … *End Block*: a group controlled by one question |


## Discussion Questions

- Is it wasteful to ask the same question 30 times a second? What would be the alternative?
- Why is the rule written in the door and not in the sweet?
- Which other game rules could be "watch until it becomes true"? (Win when all enemies are gone; a timer.)
- Why do all four doors of level 3 open at the same moment?

## Differentiation

- **Support:** write the five actions on the board with brackets around the block; act it out (a student is the door and asks "any sweets left?" while others "eat" paper sweets).
- **Extension:** the *Push further* challenge (a door that waits for the monsters, using *Test Instance Count* on a monster object).

## Worksheet Answer Key

**Part A:** 1-D, 2-C, 3-A, 4-B.

**Part B:** 1. "Are there exactly 0 sweets left in the room?" 2. *Play Sound* and *Destroy Instance* (the actions in the block). 3. The door itself (the object that runs the action). 4. `wall_corner`: the door is its child, so the cat's **Collision with wall_corner** event stops the cat at the door.

**Part C:**

1. 40 s × 30 = about 1200 times.
2. The block was removed (*Start Block* and *End Block*). The question then controls only *Play Sound*, so *Destroy Instance* runs on every step, starting with the first one.
3. No: every door is an instance of the same `obj_door`, so each one runs the same Step event and opens when the last sweet is gone.

**Parts D and E:** completion and reflection.

## Rubric: Doors

| Level | What the student can show |
|---|---|
| 4 - Complete | Explains the Step event, the question and the block, and why the door stops the cat; did both modifications and predicted the result of removing the block |
| 3 - Working | Explains the question and the block; did one modification |
| 2 - Partly there | Finds the Step event but cannot say why the block is needed |
| 1 - Started | Played level 2 and opened `obj_door` |


## End-of-Session Checklist

- [ ] Every student put the block back and the door's condition back to 0 `equal`
- [ ] Every student can say how often a Step event runs
- [ ] Note who still mixes up "the next action" and "the block"
