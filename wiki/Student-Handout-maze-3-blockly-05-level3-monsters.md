# Maze 3 with Blockly — Lesson 5: Monsters

*[Home](Home) | [Teacher resources](Teacher-Resources)*

**Download:** [PDF](downloads/Student-Handout-maze-3-blockly-05-level3-monsters.pdf) · [ODT](downloads/Student-Handout-maze-3-blockly-05-level3-monsters.odt)

---

## How to Use This Handout

Keep **Maze — Level 3** open next to this sheet, with the object editor on its **🧩 Blockly** tab. You play, you look inside, you change something and you test it. Tick each box when it is done, and check the **You should know** line at the end of each part. If something does not work, look at **Stuck?** before you call your teacher.

## What You Will Learn

How three kinds of monster move on their own: a random start, bouncing off walls, and one monster that **tries several directions in turn** until one is free. You will also see that the cat has three identical collision blocks, and you will replace them with one, using a parent object.

![Level 3](images/handouts/maze_3_blockly_05_level3_monsters/level3.png)

## Part 1: Play

- [ ] **1.** Go to level 3 (**N** twice from level 1). The flag is in the middle, behind four doors; the sweets are in the corners. Watch the monsters for a minute without moving.
- [ ] **2.** Two monsters only go left and right, two only go up and down, and two go everywhere. Touch one: you lose a life and the level starts again.

## Part 2: Explore

### A random start

![The blocks of When created (monster_lr)](images/handouts/maze_3_blockly_05_level3_monsters/blocks_monster_lr__create_en.png)

- [ ] **3.** Open `monster_lr` and its Blockly tab. **When created** holds one block: **Move**, with **two** squares ticked, left and right, **at speed** `32/6`. When several squares are ticked, the game picks one of them at random. `monster_ud` has up and down ticked; `monster_all` has all four.
- [ ] **4.** The speed is not a number but a green **text** block holding `32/6`: an **expression**. The game computes it, about 5.33 pixels a step. Monsters do not need to stay on the grid like the cat, because they never stop and only turn at walls.

### Bouncing

![The blocks of When colliding with wall_corner (monster_lr)](images/handouts/maze_3_blockly_05_level3_monsters/blocks_monster_lr__collision_with_wall_corner_en.png)

- [ ] **5.** **When colliding with** `wall_corner` of `monster_lr` holds **Reverse horizontal movement**. The horizontal speed changes sign, so the monster goes back the way it came. `monster_ud` does the same with **Reverse vertical movement**.
- [ ] **6.** The doors are children of `wall_corner` (lesson 4): monsters bounce off closed doors as well.

### Trying directions in turn

![The blocks of When colliding with wall_corner (monster_all)](images/handouts/maze_3_blockly_05_level3_monsters/blocks_monster_all__collision_with_wall_corner_en.png)

- [ ] **7.** Open `monster_all`. Its **When colliding with** `wall_corner` holds seven blocks. Read them from top to bottom with this in mind: `direction` is the direction the monster is moving in, in degrees (0 = right, 90 = up, 180 = left, 270 = down).
  1. **Set Direction & Speed**, **Direction:** `direction+90`: a quarter turn. Moving right, that means up.
  2. **Check Empty**, **X:** `hspeed`, **Y:** `vspeed`, **Relative:** ticked, **Objects:** `solid`: a **question block** (like **Test Grid Alignment**): "is the place I will reach at my next step free of solid objects?"
  3. **Exit Event**: runs only if the answer is yes. It stops the event here; the turn is kept.
  4. **Set Direction & Speed** to `direction+180`: a half turn from the new direction, which is the other quarter turn compared to where the monster came from (moving right: down).
  5. and 6. The same question, and **Exit Event** if it is free.
  7. **Set Direction & Speed** to `direction-90`: both sides were blocked, so a quarter turn back the other way: the monster turns back.

So the monster tries "turn one way", then "turn the other way", then "go back": the first one that works wins. **Exit Event** is what makes "the first one wins" work.

> **Done:** **You should know:** a question like **Check Empty** controls the block under it; **Exit Event** stops the event, so the blocks below it are skipped.

### Three times the same rule

![The blocks of When colliding with monster_all (cat)](images/handouts/maze_3_blockly_05_level3_monsters/blocks_obj_person__collision_with_monster_all_en.png)

- [ ] **8.** Open `obj_person`. It has **When colliding with** `monster_all`, **When colliding with** `monster_ud` and **When colliding with** `monster_lr`, each with the same three blocks: **Play Sound** `sound_dead`, **Add to lives** -1, **Restart room**. Three copies of the same rule!

## Part 3: Modify

Save a copy first (**File > Save Project As...**). Test each change with **F5**.

- [ ] **9.** Make `monster_lr` faster: in its **When created**, click `32/6`, type `32/4` and press **Enter**. How fast is that, in pixels per step?
- [ ] **10.** **One parent for the monsters.**
  1. Create a new object `obj_monster`, with no sprite and no events.
  2. Set the **Parent:** of `monster_lr`, `monster_ud` and `monster_all` to `obj_monster`.
  3. In the Blockly tab of `obj_person`, on **When colliding with** `monster_all`, click `monster_all` and choose `obj_monster`.
  4. Drag **When colliding with** `monster_ud` onto the trash can: the event block goes with all the blocks inside it. Do the same with **When colliding with** `monster_lr`.
  5. Play level 3 and touch each kind of monster: each one still costs a life.

## Stuck?

| What is wrong | Most likely cause | What to do |
|---|---|---|
| A monster never moves | Its **Move** block has no square ticked | Tick the directions in **Move** |
| `monster_all` always turns back | **Check Empty** looks at the wrong place: **Relative:** is unticked | Tick **Relative:** (and keep `hspeed`, `vspeed`, `solid`) |
| `monster_all` takes odd turns | An **Exit Event** was moved or deleted | Put **Exit Event** right under each **Check Empty** |
| `obj_monster` is not in the drop-down | It was not created yet, or not saved | Create `obj_monster` first, then choose it |
| Touching a monster does nothing after step 10 | The drop-down still names a monster, or a monster lost its parent | Check that the block says `obj_monster`, and each monster's **Parent:** |


## Challenges

- **Try this (5 minutes):** give `monster_ud` the speed 2. Is the level easier?
- **Push further:** make a fourth kind of monster that always tries to turn the *other* way first (start with `direction-90`).
- **Invent:** a monster that becomes harmless (and changes sprite) for 5 seconds after you eat a sweet.

## Vocabulary

| Term | What it means |
|---|---|
| Random | Chosen by chance: each start can be different |
| Expression | A calculation the game does, such as `32/6` or `direction+90` |
| `direction` | The direction of movement, in degrees: 0 right, 90 up, 180 left, 270 down |
| Check Empty | A question block: is a place free of (solid) objects? |
| Exit Event | Stops the rest of the event's blocks |


## Check Yourself

Write your answers in the notes below.

1. Why do the monsters not need **Test Grid Alignment** like the cat?
2. A `monster_all` moving right hits a wall. Up is blocked, down is free. Which way does it go, and which blocks run?
3. What do you gain by giving the three monsters one parent?

## My Notes

<br>

<br>

<br>

<br>

<br>

<br>

