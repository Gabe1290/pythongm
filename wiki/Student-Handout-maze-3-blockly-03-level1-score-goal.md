# Maze 3 with Blockly — Lesson 3: Score, Goal and the Game Controller

*[Home](Home) | [Teacher resources](Teacher-Resources)*

**Download:** [PDF](downloads/Student-Handout-maze-3-blockly-03-level1-score-goal.pdf) · [ODT](downloads/Student-Handout-maze-3-blockly-03-level1-score-goal.odt)

---

## How to Use This Handout

Keep **Maze — Level 3** open next to this sheet, with the object editor on its **🧩 Blockly** tab. You play, you look inside, you change something and you test it. Tick each box when it is done, and check the **You should know** line at the end of each part. If something does not work, look at **Stuck?** before you call your teacher.

## What You Will Learn

How the game counts points, what happens when you reach the flag, and how one invisible object draws the score and the lives at the bottom of every level. You will also meet the most common question in programming: **If… then… else**, a block with two mouths.

![Level 1, with the score and the lives at the bottom](images/handouts/maze_3_blockly_03_level1_score_goal/level1_hud.png)

## Part 1: Play

- [ ] **1.** Press **F5**, then **Space**. Eat a sweet: the score at the bottom goes up by 5. Eat the four sweets of level 1, then reach the red flag at the top left: you go to level 2.
- [ ] **2.** Look at the bottom strip: `Score:`, then `Lives:` and three small cats. The level is 480×512 pixels: a 480×480 maze and a 32-pixel strip under it.

## Part 2: Explore

### A sweet scores when it is destroyed

![The blocks of When colliding with obj_person (sweet)](images/handouts/maze_3_blockly_03_level1_score_goal/blocks_obj_diamond__collision_with_obj_person_en.png)

- [ ] **3.** Open `obj_diamond` (the sweet) and its Blockly tab. **When colliding with** `obj_person` holds a single block: **Destroy this instance**. The sweet removes itself when the cat touches it.

![The blocks of When destroyed](images/handouts/maze_3_blockly_03_level1_score_goal/blocks_obj_diamond__destroy_en.png)

- [ ] **4.** **When destroyed** runs when the sweet is destroyed: **Add to score** 5, and **Play Sound** `sound_diamond`. **Add to score** adds 5 to the score; a **Set score to** block (lesson 1) would replace the score with 5.

Why is the score in **When destroyed** and not in the collision? Because **When destroyed** runs whatever removes the sweet. In level 4 a bomb blast destroys sweets without the cat touching them, and they still score (lesson 6).

> **Done:** **You should know:** **When destroyed** runs when an object is destroyed, whatever the reason; **Add to score** adds to the score, **Set score to** replaces it.

### The flag: If… then… else

![The blocks of the flag](images/handouts/maze_3_blockly_03_level1_score_goal/blocks_obj_goal__collision_with_obj_person_en.png)

- [ ] **5.** Open `obj_goal`. **When colliding with** `obj_person` first plays a sound, then asks a question: **If next room exists**. This block has two mouths, **then** and **else**.
- [ ] **6.** The **then** mouth holds **Go to next room**: done when the answer is yes, in levels 1 to 4.
- [ ] **7.** The **else** mouth holds four blocks, done when the answer is no, that is in level 5, the last room: **Show message** (`CONGRATULATIONS#You finished all levels!!!`, where `#` starts a new line), **Add to score** 100, **Show High-Score Table**, and **Restart Game**.

Without the question, **Go to next room** in the last level would have nowhere to go. The question chooses between two ways forward, and exactly one of them is taken. Unlike **Test Grid Alignment** (lesson 2), this question holds its blocks inside its mouths, so you can see at a glance what it controls.

> **Done:** **You should know:** an **If… then… else** block runs the blocks of one mouth or the other, never both.

### The controller of every level

![The blocks of When drawing](images/handouts/maze_3_blockly_03_level1_score_goal/blocks_controller_main__draw_en.png)

- [ ] **8.** Open `controller_main`. It has no sprite but **Visible** is ticked: an object's **When drawing** block only runs if it is visible. Put it in your mind next to `controller_start` from lesson 1: that one prepares the game once, this one is in every level.
- [ ] **9.** Look at **When drawing**. It runs on every step and draws, in this order: **Set Draw Font** `score_font`; **Set Draw Color** `#ffffff` (white); **Draw score at x:** 8 **y:** 488; **Draw text** `Lives:` at x 128; **Draw lives at x:** 180 **y:** 482: one small cat per life. (The block does not show it, but the cats are `sprite_person` drawn at 70% of their size; Blockly keeps that setting.)

![The blocks of No More Lives](images/handouts/maze_3_blockly_03_level1_score_goal/blocks_controller_main__no_more_lives_en.png)

- [ ] **10.** **Other event: No More Lives** runs when the lives fall to 0: **Show High-Score Table**, then **Restart Game**.
- [ ] **11.** Three keys help you test the game. **Keyboard: R (held)** costs a life and restarts the level (**Play Sound**, **Add to lives** -1, **Restart room**). **Key press: N** and **Key press: P** go to the next and the previous level, each inside the question **If next room exists** or **If previous room exists** (with **Go to previous room** for P). A **Key press** block runs once when the key goes down, not on every step.
- [ ] **12.** Press **P** in level 1: you are back on the title screen, but your score is still there. `room_start` is a **persistent** room: when you come back to it, it is not built again, so its **When created** block does not run again.

> **Done:** **You should know:** **When drawing** draws on every step, and only for a visible object; **No More Lives** runs when the lives reach 0.

## Part 3: Modify

Save a copy first (**File > Save Project As...**). Test each change with **F5**.

- [ ] **13.** Make each sweet worth **10** points: in **When destroyed** of `obj_diamond`, click the **5** of **Add to score**, type **10**, press **Enter**. Eat two sweets: 20.
- [ ] **14.** In `controller_main`, take the question off **Key press: N**:
  1. Drag **If next room exists** out of **Key press: N** onto an empty part of the workspace. **Go to next room** comes with it, inside its **then** mouth.
  2. Drag **Go to next room** out of the **then** mouth and drop it inside **Key press: N**.
  3. Leave the empty **If next room exists** where it is: a block outside every event block does nothing (lesson 1).
  4. Use N to reach level 5, then press N again. Nothing happens, but a notice at the bottom of the window explains why: `Next Room: "room5" is the last room…`. Put the question back: **Go to next room** into the **then** mouth, then **If next room exists** into **Key press: N**.
- [ ] **15.** In **When drawing**, click `#ffffff` in **Set Draw Color**, type `#ffff00` (yellow) and press **Enter**. Press F5: the score and the word `Lives:` are yellow.

## Stuck?

| What is wrong | Most likely cause | What to do |
|---|---|---|
| The score does not go up | **Add to score** was replaced by **Set score to**, so the score is set to 5 again and again | Use **Add to score** |
| No score or lives at the bottom | `controller_main` is not visible, or not in the room | Tick **Visible**; check the room |
| The flag does nothing in level 5 | The **else** mouth is empty | Put the four blocks back in **else** |
| A block dragged out takes the blocks below it too | Blockly drags a block with every block under it | Drag the lowest block first, or put the others back after |
| P sends you back to the title screen | In level 1 the previous room is `room_start` | That is right; press Space to play on, your score is kept |
| N does nothing in level 5 | That is right: there is no next room | Read the notice, or reach the flag |


## Challenges

- **Try this (5 minutes):** give 1000 points for finishing the game instead of 100.
- **Push further:** draw the level number next to the score with a **Draw text** block.
- **Invent:** add a sweet that is worth 50 points and looks different (a new object with its own sprite and its own **When destroyed** block).

## Vocabulary

| Term | What it means |
|---|---|
| When destroyed | Runs when an object is destroyed, whatever destroys it |
| Add to / Set to | **Add to score** adds to the current value; **Set score to** replaces it |
| If… then… else | A question block with two mouths; only one of them runs |
| When drawing | Runs on every step to draw; only for visible objects |
| Persistent room | A room that keeps its objects when you leave it and come back |


## Check Yourself

Write your answers in the notes below.

1. A bomb destroys a sweet in level 4. Does your score go up? Which block makes it happen?
2. In which levels is the **else** mouth of the flag used, and why?
3. What would you see at the bottom of the screen if `controller_main` were not visible?

## My Notes

<br>

<br>

<br>

<br>

<br>

<br>

