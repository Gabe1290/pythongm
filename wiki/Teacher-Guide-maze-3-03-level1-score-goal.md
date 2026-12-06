# Maze 3 — Lesson 3: Score, Goal and the Game Controller — Teacher Guide

*[Home](Home) | [Teacher resources](Teacher-Resources)*

**Download:** [PDF](downloads/Teacher-Guide-maze-3-03-level1-score-goal.pdf) · [ODT](downloads/Teacher-Guide-maze-3-03-level1-score-goal.odt) · [Reference projects (ZIP)](downloads/solutions/maze_3_course_reference_projects.zip)

---

Third lesson of *Maze 3, level by level* (sample **Maze — Level 3**). Students should have done lessons 1 and 2.

## Overview

Level 1, second half: everything that is not movement. The sweet (`obj_diamond`) scores in its **Destroy** event, not in its collision; the flag (`obj_goal`) uses **If… Then… Else** to choose between the next level and the end of the game; and `controller_main`, present in every level, draws the score and the lives in its **Draw** event, reacts to **No More Lives**, and offers three test keys (R, N, P).

> **Info:** The key idea is *choosing where code lives*: score in Destroy (so every way of removing a sweet counts), starting values in the start room (lesson 1), the display in a controller placed in every level.

## Suggested Timing (50 minutes)

| Segment | Time | What happens |
|---|---|---|
| Play | 5 min | Part 1: eat the four sweets, reach the flag |
| Sweets | 10 min | Part 2, steps 3-4: Destroy event, **Relative** |
| The flag | 10 min | Part 2, steps 5-7: If… Then… Else |
| The controller | 15 min | Part 2, steps 8-12: Draw, No More Lives, R, N, P, the persistent start room |
| Modify | 10 min | Part 3 |


For a 45-minute slot, skip step 15 (the colours) and give the worksheet as homework.

## Step-by-Step Walkthrough and Common Issues

**Sweets.** **Collision with obj_person**: *Destroy Instance*. **Destroy**: *Set Score* 5 **Relative**, *Play Sound*. Ask students to predict what level 4's bombs do to the score before they see it: the blast destroys four sweets and the score goes up by 20, because the score is in Destroy. If **Relative** is unticked the score is set to 5 at each sweet and seems stuck.

**The flag.** *Play Sound*, then *If Next Room Exists* with a **Then** branch (*Next Room*) and an **Else** branch (*Show Message*, *Set Score* 100 **Relative**, *Show High-Score Table*, *Restart Game*). In levels 1-4 the Then branch runs; in level 5 the Else branch. The message is written in English with `#` as the line break and has a French translation, which the game shows when the IDE is in French. The game restarts in the start room with score 0.

**The controller.** `controller_main` has no sprite but is **Visible**: an invisible object's Draw event does not run, and the bottom strip would stay empty (worth demonstrating). Draw: *Set Draw Font* `score_font`, *Set Draw Color* white, *Draw Score* at (8, 488) with the caption `Score: `, *Draw Text* `Lives:` at (128, 488), *Draw Lives* at (180, 482) with `sprite_person` at scale 0.7. **No More Lives**: *Show High-Score Table*, *Restart Game*.

**Test keys.** **R** (held): *Play Sound*, *Set Lives* −1 **Relative**, *Restart Room*. Holding it costs one life only, since the restart clears the key. On the last life, *Restart Game* (from No More Lives) wins over *Restart Room*: the game goes back to the title. **N** and **P** are **Keyboard Press** events, each guarded by *If Next Room Exists* / *If Previous Room Exists*. P in level 1 goes back to `room_start`, which is a **persistent** room: it is not rebuilt, so its Create event does not reset the score. Part 3, step 14 removes the question on N; in level 5 the game then shows a notice at the bottom of the window ("Next Room: … is the last room… Check first with If Next Room Exists") instead of silently doing nothing.

> **Tip:** **Reference projects.** The course downloads include the sample with each modification made (sweets worth 10, N without the question).

## Vocabulary Introduced

| Term | What it means here |
|---|---|
| Destroy event | Runs when the object is destroyed, by anything |
| Relative | Adds to the value; unticked, it replaces it |
| If… Then… Else | Question with two branches; exactly one runs |
| Draw event | Draws on every step; only for a visible object |
| No More Lives | Event that runs when the lives reach 0 |
| Persistent room | A room kept as it was when you come back to it |


## Discussion Questions

- Why put the score in the sweet's Destroy event rather than in the cat's collision event?
- Which other decisions in a game could be an If… Then… Else? (A door that opens only with a key; a bonus life at 1000 points.)
- Why is the display drawn by a separate controller and not by the cat?
- What should a test key like N do when there is no next level? Was the silent "nothing" good enough?

## Differentiation

- **Support:** give the three Events pictures from the handout and ask students to circle the event that runs in each situation of Part B.
- **Extension:** the *Invent* challenge (a 50-point sweet); a "level" display with *Draw Text*.

## Worksheet Answer Key

**Part A:** 1-C, 2-D, 3-B, 4-A.

**Part B:** 1. `obj_diamond`, **Destroy** event (*Set Score* 5 **Relative**). 2. `obj_goal`, **Collision with obj_person**, **Then** branch (*Next Room*). 3. `controller_main`, **Draw** event (*Draw Lives*). 4. `controller_main`, **No More Lives**. 5. `obj_goal`, **Collision with obj_person**, **Else** branch (*Show Message*), in level 5 only.

**Part C:**

1. The sweets destroyed by the bomb blast in level 4: the cat never touches them, so a score placed in the collision would not be given (the four sweets the blast removes would score nothing instead of 20).
2. In level 2 with 40 points: P goes to the previous level; level 2 is not persistent, so it is built again with all its sweets, but the score belongs to the whole game and stays at 40. Space does nothing in a level (only the start room's controller reacts to it).
3. In level 5 there is no next room. A plain *Next Room* would do nothing (the game now shows a notice saying so); with the question, the Else branch ends the game properly with the message, the bonus and the high-score table.

**Parts D and E:** completion and reflection.

## Rubric: Score, Goal and the Controller

| Level | What the student can show |
|---|---|
| 4 - Complete | Explains why the score is in Destroy, both branches of the flag, the Draw event and its visibility condition; did the three modifications |
| 3 - Working | Finds all the events and explains the If… Then… Else; did two modifications |
| 2 - Partly there | Finds the events but mixes up Then and Else, or Destroy and Collision |
| 1 - Started | Played level 1 and opened the objects |


## End-of-Session Checklist

- [ ] Every student put the question back on N
- [ ] Every student can say which branch of the flag runs in level 5
- [ ] Note who confuses the two controllers (start room and levels)
