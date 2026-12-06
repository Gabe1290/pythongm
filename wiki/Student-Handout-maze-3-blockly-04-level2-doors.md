# Maze 3 with Blockly — Lesson 4: Doors That Open by Themselves

*[Home](Home) | [Teacher resources](Teacher-Resources)*

**Download:** [PDF](downloads/Student-Handout-maze-3-blockly-04-level2-doors.pdf) · [ODT](downloads/Student-Handout-maze-3-blockly-04-level2-doors.odt)

---

## How to Use This Handout

Keep **Maze — Level 3** open next to this sheet, with the object editor on its **🧩 Blockly** tab. You play, you look inside, you change something and you test it. Tick each box when it is done, and check the **You should know** line at the end of each part. If something does not work, look at **Stuck?** before you call your teacher.

## What You Will Learn

How an object can watch the game all the time and act when something becomes true: the door of level 2 opens itself when the last sweet has been eaten. You will meet the **Every step** block, a question that **counts objects**, and **Start Block** … **End Block**, which keep several blocks together.

![Level 2: the flag is behind a door](images/handouts/maze_3_blockly_04_level2_doors/level2.png)

![Level 2 after the last sweet: the door is gone](images/handouts/maze_3_blockly_04_level2_doors/level2_open.png)

## Part 1: Play

- [ ] **1.** Press **F5**, **Space**, and reach level 2 (or press **N** in level 1). The flag is at the top left, behind a red door. Walk to the door: the cat stops, as at a wall.
- [ ] **2.** Eat the 20 sweets in the box on the right. When the last one disappears, you hear a sound and the door is gone. Walk to the flag.

## Part 2: Explore

### The door is a wall

- [ ] **3.** Open `obj_door`. It is **solid**, and its **Parent:** is `wall_corner`, like the walls of lesson 2. That is why the cat stops at it: the cat's **When colliding with** `wall_corner` block works for the door too, without a single new block.

### Every step: watching all the time

![The blocks of the door](images/handouts/maze_3_blockly_04_level2_doors/blocks_obj_door__step_en.png)

- [ ] **4.** Open the door's Blockly tab. It has one event block: **Every step**. It runs on every step of the game, 30 times a second in this game, for as long as the door exists.
- [ ] **5.** Its first block is a question: **Test Instance Count**, with **Object:** `obj_diamond`, **Number:** 0 and **Comparison:** `equal`. "Are there exactly 0 sweets left in the room?" As long as one sweet is left, the answer is no.

### Start Block and End Block keep blocks together

- [ ] **6.** Under the question come **Start Block**, then **Play Sound**, **Destroy this instance**, and **End Block**. Like **Test Grid Alignment** in lesson 2, this question only controls **the next block** under it. **Start Block** and **End Block** make the blocks between them count as one: when the answer is yes, the sound plays **and** the door destroys itself.
- [ ] **7.** So on every step the door asks "no sweets left?". For most of the level the answer is no and nothing happens. On the first step after the last sweet is eaten, the answer is yes: the door plays its sound and removes itself. **Destroy this instance** destroys the object that runs it: the door itself.

> **Done:** **You should know:** **Every step** runs on every step; a question controls the next block, and **Start Block** … **End Block** lets one question control several.

### One rule for every door

- [ ] **8.** Level 3 has four doors. Each is an `obj_door`, so each one runs the same **Every step** block and asks the same question: they all open together when the last sweet of the level is gone. The rule is written once.

## Part 3: Modify

Save a copy first (**File > Save Project As...**). Test each change with **F5**.

- [ ] **9.** Make the door open when **10 sweets or fewer** are left: in **Test Instance Count**, click the **0**, type **10** and press **Enter**; then click `equal` and choose `less_equal`. Eat 10 of the 20 sweets.
- [ ] **10.** Remove **Start Block** and **End Block**, but keep the three blocks between them. Do not drag them: dragging **Start Block** would take every block under it. Instead, right-click **Start Block** and choose **Delete Block**: the blocks under it move up. Do the same with **End Block**. Predict first, then press F5 and go to level 2. The door is gone at once! Without the pair, the question only controls **Play Sound**; **Destroy this instance** runs on every step, the very first one included. Put the pair back (**Start Block** and **End Block** are in the toolbox's **Control** category).

## Stuck?

| What is wrong | Most likely cause | What to do |
|---|---|---|
| The door never opens | The question names another object, or **Number:** is not 0 | Set **Object:** to `obj_diamond`, **Number:** 0, **Comparison:** `equal` |
| The door is gone before you eat anything | **Start Block** or **End Block** is missing | Put **Start Block** above **Play Sound** and **End Block** below **Destroy this instance** |
| The cat walks through the closed door | The door lost its parent `wall_corner` | Set **Parent:** back to `wall_corner` |
| The sound plays but the door stays | **Destroy this instance** is below **End Block**, or outside **Every step** | Move it between **Start Block** and **End Block** |
| Dragging **Start Block** took all the blocks under it | Blockly drags a block with every block under it | Drag them back under the question; delete a single block with a right-click, **Delete Block** |


## Challenges

- **Try this (5 minutes):** make the door open when 15 sweets are left.
- **Push further:** make a second kind of door that opens only when there are no monsters left (use it in level 3).
- **Invent:** a door that closes again: when should it come back?

## Vocabulary

| Term | What it means |
|---|---|
| Every step | An event block that runs on every step of the game while the object exists |
| Instance | One copy of an object in a room (level 2 has 20 instances of `obj_diamond`) |
| Test Instance Count | A question block that counts the instances of an object |
| Start Block … End Block | A pair of blocks around other blocks that a question controls together |


## Check Yourself

Write your answers in the notes below.

1. How many times does the door ask its question in 10 seconds of play?
2. Why are **Start Block** and **End Block** needed?
3. Why does the cat stop at the door, although the door has no collision block?

## My Notes

<br>

<br>

<br>

<br>

<br>

<br>

