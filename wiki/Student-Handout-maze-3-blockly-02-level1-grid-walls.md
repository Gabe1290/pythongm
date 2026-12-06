# Maze 3 with Blockly — Lesson 2: Moving on a Grid, Walls and Parents

*[Home](Home) | [Teacher resources](Teacher-Resources)*

**Download:** [PDF](downloads/Student-Handout-maze-3-blockly-02-level1-grid-walls.pdf) · [ODT](downloads/Student-Handout-maze-3-blockly-02-level1-grid-walls.odt)

---

## How to Use This Handout

Keep **Maze — Level 3** open next to this sheet, with the object editor on its **🧩 Blockly** tab. You play, you look inside, you change something and you test it. Tick each box when it is done, and check the **You should know** line at the end of each part. If something does not work, look at **Stuck?** before you call your teacher.

## What You Will Learn

How the cat moves: why it always stops exactly in a corridor, why it only turns at the right places, and how **one** collision block stops it at three different kinds of wall. That last trick is called a **parent object**.

![Level 1](images/handouts/maze_3_blockly_02_level1_grid_walls/level1.png)

## Part 1: Play

- [ ] **1.** Press **F5**, then **Space**. In level 1, tap the **Right** arrow once, very briefly. The cat moves exactly one square and stops.
- [ ] **2.** Walk around. Try to stop between two squares, or to turn in the middle of a corridor. You cannot: the cat always ends on a square, and turns only where a corridor really turns.

## Part 2: Explore

### The level is a grid of 32-pixel squares

Every wall, sweet and the cat itself are 32×32 pixels, placed on a grid of 32-pixel squares. The cat starts at x 32, y 416: the second square of the bottom corridor.

### One pattern for the four arrow keys

![The blocks of the Right arrow](images/handouts/maze_3_blockly_02_level1_grid_walls/blocks_obj_person__keyboard__right_en.png)

- [ ] **3.** Open `obj_person` and its **Blockly** tab. Find the event block **Keyboard: Right Arrow (held)**. It holds two blocks:
  1. **Test Grid Alignment**, with 32 and 32. This is a **question block** (it starts with a ❓): "is the cat exactly on a square?" If the answer is yes, the block under it runs. If it is no, the block under it is skipped.
  2. **Move**, with the square next to the **→** arrow ticked, **at speed** 4: start moving right, 4 pixels per step.
- [ ] **4.** Find **Keyboard: Left Arrow (held)**, **Keyboard: Up Arrow (held)** and **Keyboard: Down Arrow (held)**: the same two blocks, with another square ticked in **Move**.

A **held** key block runs on every step while the key is down. So while you hold Right, the cat asks the question at every step; it can only start or change direction on the steps when it sits exactly on a square. The speed is 4 pixels per step, so crossing one square takes 32 ÷ 4 = 8 steps.

![The blocks of Keyboard: No key](images/handouts/maze_3_blockly_02_level1_grid_walls/blocks_obj_person__keyboard__nokey_en.png)

- [ ] **5.** Now find **Keyboard: No key**: it runs on every step when no key is pressed. Same question, then **Move** with the **middle** square ticked. The middle square means **stop** (the speed beside it does not matter then). When you let go, the cat keeps going until it reaches the next square, then stops there. That is why it never stops between two squares.

> **Done:** **You should know:** **Test Grid Alignment** is a question that decides whether the block under it runs; the cat only starts, turns or stops when it is exactly on a square.

### Turning in the right place

- [ ] **6.** In the game, hold **Right**, then press **Up** when the cat is between two squares. It goes on to the right until the next square, and only then turns up (if the way up is open). In the bottom corridor, the first opening upwards is at x 160.

### Walls stop the cat

![The blocks of When colliding with wall_corner](images/handouts/maze_3_blockly_02_level1_grid_walls/blocks_obj_person__collision_with_wall_corner_en.png)

- [ ] **7.** Find **When colliding with** `wall_corner`. Two blocks: **Move** with the middle square ticked (stop), then **Snap to grid size** 32. The cat stops and is put back exactly on its square.
- [ ] **8.** Look for a **When colliding with** block for `wall_horizontal` or `wall_vertical`. There is none! Yet the cat stops at the horizontal wall above its starting square. Why?

### Parent objects

- [ ] **9.** Open `wall_horizontal`. Its **Parent:** box (above the tabs, not in the blocks) says `wall_corner`. Open `wall_vertical`: same parent. Each of them is **solid** and its Blockly tab is empty: it has no events at all.

A **child** object behaves like its **parent**: when the cat collides with a `wall_horizontal`, the game also counts it as a collision with `wall_corner`, its parent. So the one block written for `wall_corner` works for all three kinds of wall. You write the rule once, and every child follows it. Later in the course you will meet more children of `wall_corner`: the doors (level 2), the blocks and the holes (level 5).

> **Done:** **You should know:** an event written for a parent also works for its children; the three kinds of wall share one **When colliding with** block through their parent `wall_corner`.

## Part 3: Modify

Save a copy first (**File > Save Project As...**). Test each change with **F5**.

- [ ] **10.** In **Keyboard: Right Arrow (held)**, click the **4** after **at speed**, type **8** and press **Enter**. Tap Right: the cat still stops on the next square, twice as fast.
- [ ] **11.** Now try **5**. Tap Right once: the cat glides **five** squares before it stops! At speed 5 it is exactly on a square only every 160 pixels, the first number that is a multiple of both 5 and 32. Put the speed back to 4.
- [ ] **12.** Open `wall_horizontal`, set its **Parent:** to nothing, and save. At the start of level 1, hold **Up**: the cat walks through the wall above it. Put the parent back.

## Stuck?

| What is wrong | Most likely cause | What to do |
|---|---|---|
| The cat does not move at all | The game window does not have the keyboard | Click once inside the game window |
| The cat stops between two squares | A speed that does not divide 32 (5, 6, 7...) | Use 1, 2, 4, 8, 16 or 32 |
| The cat walks through a wall | That wall's object has no parent, or the parent is not `wall_corner` | Set **Parent:** to `wall_corner` |
| The cat no longer turns | A number in **Test Grid Alignment** was changed from 32 | Put 32 and 32 back |
| Changing the speed changes only one direction | Each arrow key has its own **Move** block | Change all four (and not **Keyboard: No key**) |
| You changed the speed in **Keyboard: No key** and nothing happened | Its **Move** has the middle square ticked: stop, whatever the speed | Change the speed in the arrow-key blocks |


## Challenges

- **Try this (5 minutes):** make the cat move at speed 16 in every direction. Is the game still playable?
- **Push further:** create a new wall object with its own sprite, give it the parent `wall_corner`, and add a few in level 1. The cat must stop at it without any new block.
- **Invent:** what would happen if `obj_diamond` had `wall_corner` as its parent? Predict, then test.

## Vocabulary

| Term | What it means |
|---|---|
| Grid | The 32-pixel squares that walls, sweets and the cat are placed on |
| Held key | A **Keyboard: … (held)** block: runs on every step while the key is down |
| Question block | A block that decides whether the block under it runs (it starts with a ❓) |
| Solid | An object that other objects cannot go through when they collide with it |
| Parent / child | A child object behaves like its parent, events included |


## Check Yourself

Write your answers in the notes below.

1. Why is **Test Grid Alignment** in every arrow-key block?
2. The cat moves at speed 4. How many steps does it take to cross one square?
3. Why does `wall_vertical` need no **When colliding with** block of its own?

## My Notes

<br>

<br>

<br>

<br>

<br>

<br>

