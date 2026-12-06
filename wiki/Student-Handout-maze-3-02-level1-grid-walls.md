# Maze 3 — Lesson 2: Moving on a Grid, Walls and Parents

*[Home](Home) | [Teacher resources](Teacher-Resources)*

**Download:** [PDF](downloads/Student-Handout-maze-3-02-level1-grid-walls.pdf) · [ODT](downloads/Student-Handout-maze-3-02-level1-grid-walls.odt)

---

## How to Use This Handout

Keep **Maze — Level 3** open next to this sheet. You play, you look inside, you change something and you test it. Tick each box when it is done, and check the **You should know** line at the end of each part. If something does not work, look at **Stuck?** before you call your teacher.

## What You Will Learn

How the cat moves: why it always stops exactly in a corridor, why it only turns at the right places, and how **one** collision event stops it at three different kinds of wall. That last trick is called a **parent object**.

![Level 1](images/handouts/maze_3_02_level1_grid_walls/level1.png)

## Part 1: Play

- [ ] **1.** Press **F5**, then **Space**. In level 1, tap the **Right** arrow once, very briefly. The cat moves exactly one square and stops.
- [ ] **2.** Walk around. Try to stop between two squares, or to turn in the middle of a corridor. You cannot: the cat always ends on a square, and turns only where a corridor really turns.

## Part 2: Explore

### The level is a grid of 32-pixel squares

Every wall, sweet and the cat itself are 32×32 pixels, placed on a grid of 32-pixel squares. The cat starts at x 32, y 416: the second square of the bottom corridor.

### One pattern for the four arrow keys

![The events of obj_person](images/handouts/maze_3_02_level1_grid_walls/events_obj_person_en.png)

- [ ] **3.** Open `obj_person`. Under **Keyboard (held)**, select **Right Arrow**. It has two actions:
  1. *Test Grid Alignment* with 32 and 32. This is a **question**: "is the cat exactly on a square?" If the answer is yes, the next action runs. If it is no, the next action is skipped.
  2. *Start Moving (Direction)*: right, at speed 4.
- [ ] **4.** Look at **Left Arrow**, **Up Arrow** and **Down Arrow**: the same two actions, with another direction.

**Keyboard (held)** runs on every step while the key is down. So while you hold Right, the cat asks the question at every step; it can only start or change direction on the steps when it sits exactly on a square. The speed is 4 pixels per step, so crossing one square takes 32 ÷ 4 = 8 steps.

- [ ] **5.** Now **<No Key>**: it runs on every step when no key is pressed. Same question, then *Start Moving (Direction)* with **stop**. When you let go, the cat keeps going until it reaches the next square, then stops there. That is why it never stops between two squares.

> **Done:** **You should know:** *Test Grid Alignment* is a question that decides whether the next action runs; the cat only starts, turns or stops when it is exactly on a square.

### Turning in the right place

- [ ] **6.** In the game, hold **Right**, then press **Up** when the cat is between two squares. It goes on to the right until the next square, and only then turns up (if the way up is open). In the bottom corridor, the first opening upwards is at x 160.

### Walls stop the cat

- [ ] **7.** Select **Collision with wall_corner**. Two actions: *Start Moving (Direction)* with **stop**, then *Snap to Grid* (32). The cat stops and is put back exactly on its square.
- [ ] **8.** Look for **Collision with wall_horizontal** or **Collision with wall_vertical**. There is none! Yet the cat stops at the horizontal wall above its starting square. Why?

### Parent objects

- [ ] **9.** Open `wall_horizontal`. Its **Parent:** box says `wall_corner`. Open `wall_vertical`: same parent. Each of them is **solid** and has no events at all.

A **child** object behaves like its **parent**: when the cat collides with a `wall_horizontal`, the game also counts it as a collision with `wall_corner`, its parent. So the one event written for `wall_corner` works for all three kinds of wall. You write the rule once, and every child follows it. Later in the course you will meet more children of `wall_corner`: the doors (level 2), the blocks and the holes (level 5).

> **Done:** **You should know:** an event written for a parent also works for its children; the three kinds of wall share one collision event through their parent `wall_corner`.

## Part 3: Modify

Save a copy first (**File > Save Project As...**). Test each change with **F5**.

- [ ] **10.** In **Right Arrow**, change the speed from 4 to **8**. Tap Right: the cat still stops on the next square, twice as fast.
- [ ] **11.** Now try **5**. Tap Right once: the cat glides **five** squares before it stops! At speed 5 it is exactly on a square only every 160 pixels, the first number that is a multiple of both 5 and 32. Put the speed back to 4.
- [ ] **12.** Open `wall_horizontal`, set its **Parent:** to nothing, and save. At the start of level 1, hold **Up**: the cat walks through the wall above it. Put the parent back.

## Stuck?

| What is wrong | Most likely cause | What to do |
|---|---|---|
| The cat does not move at all | The game window does not have the keyboard | Click once inside the game window |
| The cat stops between two squares | A speed that does not divide 32 (5, 6, 7...) | Use 1, 2, 4, 8, 16 or 32 |
| The cat walks through a wall | That wall's object has no parent, or the parent is not `wall_corner` | Set **Parent:** to `wall_corner` |
| The cat no longer turns | *Test Grid Alignment* was changed from 32 | Put 32 and 32 back |
| Changing the speed changes only one direction | Each arrow key has its own *Start Moving (Direction)* | Change all four (and not **<No Key>**) |


## Challenges

- **Try this (5 minutes):** make the cat move at speed 16 in every direction. Is the game still playable?
- **Push further:** create a new wall object with its own sprite, give it the parent `wall_corner`, and add a few in level 1. The cat must stop at it without any new event.
- **Invent:** what would happen if `obj_diamond` had `wall_corner` as its parent? Predict, then test.

## Vocabulary

| Term | What it means |
|---|---|
| Grid | The 32-pixel squares that walls, sweets and the cat are placed on |
| Held key | The **Keyboard (held)** event: runs on every step while the key is down |
| Question action | An action that decides whether the next action runs (shown with a ❓) |
| Solid | An object that other objects cannot go through when they collide with it |
| Parent / child | A child object behaves like its parent, events included |


## Check Yourself

Write your answers in the notes below.

1. Why is *Test Grid Alignment* in every arrow-key event?
2. The cat moves at speed 4. How many steps does it take to cross one square?
3. Why does `wall_vertical` need no collision event of its own?

## My Notes

<br>

<br>

<br>

<br>

<br>

<br>

