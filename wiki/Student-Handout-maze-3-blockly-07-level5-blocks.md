# Maze 3 with Blockly — Lesson 7: Pushing Blocks into Holes

*[Home](Home) | [Teacher resources](Teacher-Resources)*

**Download:** [PDF](downloads/Student-Handout-maze-3-blockly-07-level5-blocks.pdf) · [ODT](downloads/Student-Handout-maze-3-blockly-07-level5-blocks.odt)

---

## How to Use This Handout

Keep **Maze — Level 3** open next to this sheet, with the object editor on its **🧩 Blockly** tab. You play, you look inside, you change something and you test it. Tick each box when it is done, and check the **You should know** line at the end of each part. If something does not work, look at **Stuck?** before you call your teacher.

## What You Will Learn

How the cat pushes rocks, and how a rock fills a hole. You will meet the word `other`, which means "the other object in this collision", and see how one block can work in all four directions. You will also find out why the cat needs an event block that seems to do nothing.

![Level 5](images/handouts/maze_3_blockly_07_level5_blocks/level5.png)

## Part 1: Play

- [ ] **1.** Go to level 5 (**N** four times from level 1). Careful: there is a flag two squares to the right of where you start, and touching it ends the game at once. The real goal is the flag at the top right, behind three holes (the green squares).
- [ ] **2.** Walk into a rock: it slides one square and the cat keeps walking. Push a rock against a wall or against another rock: nothing moves. Push a rock into a hole: both disappear, and the way is a little shorter. Fill the three holes and reach the top flag.

## Part 2: Explore

### Pushing a block

![The blocks of the rock](images/handouts/maze_3_blockly_07_level5_blocks/blocks_obj_block__collision_with_obj_person_en.png)

- [ ] **3.** Open `obj_block` (the rock). Its **Parent** is `wall_corner` and it is **Solid**. Its Blockly tab has one event block, **When colliding with** `obj_person`, with ten blocks inside.
- [ ] **4.** In a collision event, `other` is the other object in the collision; here, the cat. `other.hspeed` is the cat's horizontal speed: 4 when it walks right, −4 left, 0 up or down. So `8*other.hspeed` is 32, −32 or 0: one square in the direction the cat is walking. `8*other.vspeed` does the same up and down. One block works for all four directions.
- [ ] **5.** The first block is the question **Check Empty**: **X:** `8*other.hspeed`, **Y:** `8*other.vspeed`, **Relative:** ticked, **Objects:** `all`. Is the square behind the rock free of every object? Like the door's question in lesson 4, it controls the block under it: here a whole group, from **Start Block** to **End Block**. If yes, that group runs: **Play Sound**, then **Jump to x:** with the same two green text blocks, **relative** ticked: the rock moves one square.
- [ ] **6.** If not, the blocks after **Else** run. **If Collision**, **Against:** `obj_hole`, at the same place: is that square a hole? If yes, **Jump to x:** moves the rock onto the hole. A wall, another rock or a flag stops the rock; a hole does not.

> **Done:** **You should know:** `other` is the other object in a collision; with `other.hspeed` one block works in every direction; **Check Empty** and **Else** choose between two groups of blocks.

### Filling a hole

![The blocks of the hole](images/handouts/maze_3_blockly_07_level5_blocks/blocks_obj_hole__collision_with_obj_block_en.png)

- [ ] **7.** Open `obj_hole`. It is **Solid**, and its **Parent** is `wall_corner` too, so the cat stops in front of a hole as it does in front of a wall.
- [ ] **8.** **When colliding with** `obj_block`: **Play Sound**, **Destroy other instance**, then **Destroy this instance**. Here `other` is the rock: the hole destroys the rock, then itself. The same word means a different object in each event: always the other one in that collision.

### The event that does nothing

![The cat's block for rocks](images/handouts/maze_3_blockly_07_level5_blocks/blocks_obj_person__collision_with_obj_block_en.png)

- [ ] **9.** Open `obj_person`. Its **When colliding with** `obj_block` holds a **Comment** (`Do nothing, but notify it`) and **Snap to grid size** 32. Why have it? A rock is a child of `wall_corner`, and the cat's **When colliding with** `wall_corner` stops it. When an object has an event for the child itself, that event runs **instead of** the parent's one. Thanks to this event, the cat does not stop when it pushes a rock.

> **Done:** **You should know:** an event for a child object replaces the event for its parent; an event can exist just to stop the parent's one.

## Part 3: Modify

Save a copy first (**File > Save Project As...**). Test each change with **F5**.

- [ ] **10.** In `obj_person`, drag the event block **When colliding with** `obj_block` to the trash (the blocks inside go with it). Push a rock: it moves, but the cat stops a few pixels past the line and cannot move any more. It is no longer on the grid, so its keyboard events do nothing (lesson 2). Put the event back: drag **When colliding with** from the **Events** category and choose `obj_block`, then drag **Snap to grid size** from **Motion** into it (it already says 32). The **Comment** does nothing; you can leave it out.
- [ ] **11.** Open `room5`, click the flag next to the start and press **Delete**. Now the only way out is to fill the three holes.
- [ ] **12.** In `obj_block`, change every `8*` into `16*`, in eight places: **X:** and **Y:** of **Check Empty** (click the text on the block), and the six green text blocks of **If Collision** and of both **Jump to x:** (click each text and type). Of the two rocks side by side, push the left one to the right: it jumps two squares, right over the other rock. Why? (**Check Empty** only looks at the square where the rock lands.) Put the `8*` back.

## Stuck?

| What is wrong | Most likely cause | What to do |
|---|---|---|
| The game ends as soon as I start | You touched the flag next to the start | Go up instead, or delete that flag (step 11) |
| The cat stops after one push and cannot move | The cat's **When colliding with** `obj_block` is missing | Add it back with **Snap to grid size** 32 (step 10) |
| Rocks never go into holes | The blocks after **Else** are missing | Add **Else**, then **Start Block**, **If Collision** `obj_hole`, **Jump to x:** and **End Block** (all in **Control**, except **Jump to x:** in **Motion**) |
| A rock goes into a wall | **If Collision** is missing after **Else**, so the rock always jumps | Put **If Collision** back above the second **Jump to x:** |
| Dragging **Check Empty** took all the other blocks with it | Blockly drags a block with every block under it | Put them back; change a value by clicking it, without dragging |


## Challenges

- **Try this (5 minutes):** count the rocks and the holes. Is there a rock you do not need?
- **Push further:** make a rock that can be pushed only left and right (hint: type `0` instead of `8*other.vspeed`, in the four **Y** places).
- **Invent:** a level of your own with rocks and holes, where the order of the pushes matters.

## Vocabulary

| Term | What it means |
|---|---|
| `other` | In a collision event: the other object of the collision |
| `other.hspeed` | The other object's horizontal speed |
| Check Empty | Question: is that place free of objects? |
| Else | Starts the blocks to run when the answer is no |
| If Collision | Question: would there be a collision with this object at that place? |


## Check Yourself

Write your answers in the notes below.

1. What does `other` mean in the rock's event, and in the hole's event?
2. Why does the rock use `8*other.hspeed` and not simply 32?
3. Why can a rock go onto a hole but not onto a wall?

## My Notes

<br>

<br>

<br>

<br>

<br>

<br>

