# Maze 3 — Lesson 4: Doors That Open by Themselves

*[Home](Home) | [Teacher resources](Teacher-Resources)*

**Download:** [PDF](downloads/Student-Handout-maze-3-04-level2-doors.pdf) · [ODT](downloads/Student-Handout-maze-3-04-level2-doors.odt)

---

## How to Use This Handout

Keep **Maze — Level 3** open next to this sheet. You play, you look inside, you change something and you test it. Tick each box when it is done, and check the **You should know** line at the end of each part. If something does not work, look at **Stuck?** before you call your teacher.

## What You Will Learn

How an object can watch the game all the time and act when something becomes true: the door of level 2 opens itself when the last sweet has been eaten. You will meet the **Step** event, a question that **counts objects**, and a **block** that keeps several actions together.

![Level 2: the flag is behind a door](images/handouts/maze_3_04_level2_doors/level2.png)

![Level 2 after the last sweet: the door is gone](images/handouts/maze_3_04_level2_doors/level2_open.png)

## Part 1: Play

- [ ] **1.** Press **F5**, **Space**, and reach level 2 (or press **N** in level 1). The flag is at the top left, behind a red door. Walk to the door: the cat stops, as at a wall.
- [ ] **2.** Eat the 20 sweets in the box on the right. When the last one disappears, you hear a sound and the door is gone. Walk to the flag.

## Part 2: Explore

### The door is a wall

- [ ] **3.** Open `obj_door`. It is **solid**, and its **Parent:** is `wall_corner`, like the walls of lesson 2. That is why the cat stops at it: the cat's **Collision with wall_corner** event works for the door too, without a single new event.

### The Step event: watching all the time

![The events of obj_door](images/handouts/maze_3_04_level2_doors/events_obj_door_en.png)

- [ ] **4.** The door has one event: **Step**. A Step event runs on every step of the game, 30 times a second in this game, for as long as the door exists.
- [ ] **5.** Its first action is a question: *Test Instance Count*, with **Object** `obj_diamond`, **Number** 0 and **Comparison** `equal`. "Are there exactly 0 sweets left in the room?" As long as one sweet is left, the answer is no.

### A block keeps actions together

- [ ] **6.** After the question comes *Start Block*, then *Play Sound*, *Destroy Instance*, and *End Block*. A question only controls **the next action**. *Start Block* and *End Block* make the actions between them count as one: when the answer is yes, the sound plays **and** the door destroys itself.
- [ ] **7.** So on every step the door asks "no sweets left?". For most of the level the answer is no and nothing happens. On the first step after the last sweet is eaten, the answer is yes: the door plays its sound and removes itself. *Destroy Instance* with no other setting destroys the object that runs it: the door itself.

> **Done:** **You should know:** a Step event runs on every step; a question controls the next action, and a block lets one question control several.

### One rule for every door

- [ ] **8.** Level 3 has four doors. Each is an `obj_door`, so each one runs the same Step event and asks the same question: they all open together when the last sweet of the level is gone. The rule is written once.

## Part 3: Modify

Save a copy first (**File > Save Project As...**). Test each change with **F5**.

- [ ] **9.** Make the door open when **10 sweets or fewer** are left: in *Test Instance Count*, set **Number** to 10 and **Comparison** to `less_equal`. Eat 10 of the 20 sweets.
- [ ] **10.** Delete *Start Block* and *End Block* (keep the three actions in the middle). Predict first, then press F5 and go to level 2. The door is gone at once! Without the block, the question only controls *Play Sound*; *Destroy Instance* runs on every step, the very first one included. Put the block back.

## Stuck?

| What is wrong | Most likely cause | What to do |
|---|---|---|
| The door never opens | The question names another object, or **Number** is not 0 | Set **Object** to `obj_diamond`, **Number** 0, **Comparison** `equal` |
| The door is gone before you eat anything | *Start Block* or *End Block* is missing | Put the block around *Play Sound* and *Destroy Instance* |
| The cat walks through the closed door | The door lost its parent `wall_corner` | Set **Parent:** back to `wall_corner` |
| The sound plays but the door stays | *Destroy Instance* is outside the block | Move it between *Start Block* and *End Block* |


## Challenges

- **Try this (5 minutes):** make the door open when 15 sweets are left.
- **Push further:** make a second kind of door that opens only when there are no monsters left (use it in level 3).
- **Invent:** a door that closes again: when should it come back?

## Vocabulary

| Term | What it means |
|---|---|
| Step event | Runs on every step of the game while the object exists |
| Instance | One copy of an object in a room (level 2 has 20 instances of `obj_diamond`) |
| Test Instance Count | A question that counts the instances of an object |
| Block | *Start Block* … *End Block*: actions that a question controls together |


## Check Yourself

Write your answers in the notes below.

1. How many times does the door ask its question in 10 seconds of play?
2. Why is the block needed?
3. Why does the cat stop at the door, although the door has no collision event?

## My Notes

<br>

<br>

<br>

<br>

<br>

<br>

