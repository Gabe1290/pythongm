# Maze 3 with Blockly — Lesson 3: Score, Goal and the Game Controller — Teacher Guide

*[Home](Home) | [Teacher resources](Teacher-Resources)*

**Download:** [PDF](downloads/Teacher-Guide-maze-3-blockly-03-level1-score-goal.pdf) · [ODT](downloads/Teacher-Guide-maze-3-blockly-03-level1-score-goal.odt) · [Reference projects (ZIP)](downloads/solutions/maze_3_course_reference_projects.zip)

---

Third lesson of *Maze 3 with Blockly* (sample **Maze — Level 3**). Students should have done lessons 1 and 2. The same lesson with the Events list is lesson 3 of *Maze 3, level by level*.

## Overview

Level 1, second half: everything that is not movement. The sweet (`obj_diamond`) scores in its **When destroyed** block, not in its collision; the flag (`obj_goal`) uses **If next room exists**, a block with **then** and **else** mouths, to choose between the next level and the end of the game; and `controller_main`, present in every level, draws the score and the lives in **When drawing**, reacts to **No More Lives**, and offers three test keys (R, N, P).

> **Info:** The key idea is *choosing where code lives*: score in **When destroyed** (so every way of removing a sweet counts), starting values in the start room (lesson 1), the display in a controller placed in every level.

## Suggested Timing (50 minutes)

| Segment | Time | What happens |
|---|---|---|
| Play | 5 min | Part 1: eat the four sweets, reach the flag |
| Sweets | 10 min | Part 2, steps 3-4: **When destroyed**, **Add to score** |
| The flag | 10 min | Part 2, steps 5-7: If… then… else |
| The controller | 15 min | Part 2, steps 8-12: When drawing, No More Lives, R, N, P, the persistent start room |
| Modify | 10 min | Part 3 |


For a 45-minute slot, skip step 15 (the colour) and give the worksheet as homework.

## Step-by-Step Walkthrough and Common Issues

**Sweets.** **When colliding with** `obj_person`: **Destroy this instance**. **When destroyed**: **Add to score** 5, **Play Sound** `sound_diamond`. Where the Events list shows *Set Score* with **Relative** ticked, Blockly shows **Add to score**; **Set score to** is the same action with **Relative** unticked. Ask students to predict what level 4's bombs do to the score before they see it: the blast destroys four sweets and the score goes up by 20, because the score is in **When destroyed**. With **Set score to** instead, the score would be set to 5 at each sweet and seem stuck.

**The flag.** **Play Sound**, then **If next room exists** with a **then** mouth (**Go to next room**) and an **else** mouth (**Show message**, **Add to score** 100, **Show High-Score Table**, **Restart Game**). In levels 1-4 the then mouth runs; in level 5 the else mouth. Here, unlike **Test Grid Alignment** in lesson 2, the question holds what it controls, which many students find easier to read. The message is written in English with `#` as the line break and has a French translation, which the game shows when the IDE is in French. The game restarts in the start room with score 0.

**The controller.** `controller_main` has no sprite but is **Visible**: an invisible object's **When drawing** does not run, and the bottom strip would stay empty (worth demonstrating). **When drawing**: **Set Draw Font** `score_font`, **Set Draw Color** `#ffffff`, **Draw score at x:** 8 **y:** 488 (the caption `Score: `, not shown on the block), **Draw text** `Lives:` at (128, 488), **Draw lives at x:** 180 **y:** 482. The lives block draws `sprite_person` at scale 0.7; the block has no field for these, but Blockly keeps them (checked: the object saved from Blockly still has them). So the first course's "scale 1" change is not possible here; step 15 changes the colour only. **Other event: No More Lives**: **Show High-Score Table**, **Restart Game**.

**Test keys.** **Keyboard: R (held)**: **Play Sound**, **Add to lives** -1, **Restart room**. Holding it costs one life only, since the restart clears the key. On the last life, **Restart Game** (from No More Lives) wins over **Restart room**: the game goes back to the title. **Key press: N** and **Key press: P** run once per key press, each holding **If next room exists** / **If previous room exists** (with **Go to next room** / **Go to previous room**). P in level 1 goes back to `room_start`, which is a **persistent** room: it is not rebuilt, so its **When created** does not reset the score.

**Taking the question off N (step 14).** The usual trap is that Blockly drags a block *with every block under it*, and a C-shaped block with everything in its mouths. The handout's order avoids it: drag the If block out (its content comes along), drag **Go to next room** into **Key press: N**, and leave the empty If block loose on the workspace. A loose block belongs to no event, so the game sees N with **Go to next room** alone (checked in the engine with the edited blocks). In level 5 the game then shows a notice at the bottom of the window ("Next Room: … is the last room… Check first with If Next Room Exists") instead of silently doing nothing. Putting the question back is the same moves in reverse.

**Changing the colour (step 15).** The colour field is text: click `#ffffff`, type `#ffff00`, **Enter**. Checked in the engine: the score and `Lives:` are drawn in yellow.

> **Tip:** **Reference projects.** The course downloads include the sample with each modification made (sweets worth 10, N without the question), the same as for *Maze 3, level by level*.

## Vocabulary Introduced

| Term | What it means here |
|---|---|
| When destroyed | Runs when the object is destroyed, by anything |
| Add to / Set to | **Add to score** adds to the value; **Set score to** replaces it |
| If… then… else | Question block with two mouths; exactly one runs |
| When drawing | Draws on every step; only for a visible object |
| No More Lives | Event that runs when the lives reach 0 |
| Persistent room | A room kept as it was when you come back to it |


## Discussion Questions

- Why put the score in the sweet's **When destroyed** rather than in the cat's collision block?
- Which other decisions in a game could be an If… then… else? (A door that opens only with a key; a bonus life at 1000 points.)
- Why is the display drawn by a separate controller and not by the cat?
- **Test Grid Alignment** controls the block under it; **If next room exists** holds its blocks in its mouths. Which is easier to read, and why?

## Differentiation

- **Support:** give the block pictures from the handout and ask students to circle the block that runs in each situation of Part B.
- **Extension:** the *Invent* challenge (a 50-point sweet); a "level" display with **Draw text**.

## Worksheet Answer Key

**Part A:** 1-C, 2-D, 3-B, 4-A.

**Part B:** 1. `obj_diamond`, **When destroyed** (**Add to score** 5). 2. `obj_goal`, **When colliding with** `obj_person`, the **then** mouth (**Go to next room**). 3. `controller_main`, **When drawing** (**Draw lives at x:**). 4. `controller_main`, **Other event: No More Lives**. 5. `obj_goal`, **When colliding with** `obj_person`, the **else** mouth (**Show message**), in level 5 only.

**Part C:**

1. The sweets destroyed by the bomb blast in level 4: the cat never touches them, so a score placed in the collision would not be given (the four sweets the blast removes would score nothing instead of 20).
2. In level 2 with 40 points: P goes to the previous level; level 2 is not persistent, so it is built again with all its sweets, but the score belongs to the whole game and stays at 40. Space does nothing in a level (only the start room's controller reacts to it).
3. In level 5 there is no next room. A plain **Go to next room** would do nothing (the game now shows a notice saying so); with the question, the else mouth ends the game properly with the message, the bonus and the high-score table.

**Parts D and E:** completion and reflection.

## Rubric: Score, Goal and the Controller

| Level | What the student can show |
|---|---|
| 4 - Complete | Explains why the score is in **When destroyed**, both mouths of the flag, **When drawing** and its visibility condition; did the three modifications |
| 3 - Working | Finds all the blocks and explains the If… then… else; did two modifications |
| 2 - Partly there | Finds the blocks but mixes up then and else, or **When destroyed** and the collision |
| 1 - Started | Played level 1 and opened the objects' Blockly tabs |


## End-of-Session Checklist

- [ ] Every student put the question back on N
- [ ] Every student can say which mouth of the flag runs in level 5
- [ ] Note who confuses the two controllers (start room and levels)
