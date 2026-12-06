# Maze 3 — Lesson 3: Score, Goal and the Game Controller

*[Home](Home) | [Teacher resources](Teacher-Resources)*

**Download:** [PDF](downloads/Student-Handout-maze-3-03-level1-score-goal.pdf) · [ODT](downloads/Student-Handout-maze-3-03-level1-score-goal.odt)

---

## How to Use This Handout

Keep **Maze — Level 3** open next to this sheet. You play, you look inside, you change something and you test it. Tick each box when it is done, and check the **You should know** line at the end of each part. If something does not work, look at **Stuck?** before you call your teacher.

## What You Will Learn

How the game counts points, what happens when you reach the flag, and how one invisible object draws the score and the lives at the bottom of every level. You will also meet the most common question in programming: **If… Then… Else**.

![Level 1, with the score and the lives at the bottom](images/handouts/maze_3_03_level1_score_goal/level1_hud.png)

## Part 1: Play

- [ ] **1.** Press **F5**, then **Space**. Eat a sweet: the score at the bottom goes up by 5. Eat the four sweets of level 1, then reach the red flag at the top left: you go to level 2.
- [ ] **2.** Look at the bottom strip: `Score:`, then `Lives:` and three small cats. The level is 480×512 pixels: a 480×480 maze and a 32-pixel strip under it.

## Part 2: Explore

### A sweet scores when it is destroyed

![The events of obj_diamond](images/handouts/maze_3_03_level1_score_goal/events_obj_diamond_en.png)

- [ ] **3.** Open `obj_diamond` (the sweet). **Collision with obj_person** has a single action: *Destroy Instance*. The sweet removes itself when the cat touches it.
- [ ] **4.** The **Destroy** event runs when the sweet is destroyed: *Set Score* 5 with **Relative** ticked, and *Play Sound*. **Relative** means *add* 5 to the score instead of *setting* the score to 5.

Why is the score in **Destroy** and not in the collision? Because the Destroy event runs whatever removes the sweet. In level 4 a bomb blast destroys sweets without the cat touching them, and they still score (lesson 6).

> **Done:** **You should know:** the Destroy event runs when an object is destroyed, whatever the reason; **Relative** adds to a value instead of replacing it.

### The flag: If… Then… Else

![The events of obj_goal](images/handouts/maze_3_03_level1_score_goal/events_obj_goal_en.png)

- [ ] **5.** Open `obj_goal`. **Collision with obj_person** first plays a sound, then asks a question: *If Next Room Exists*.
- [ ] **6.** Under the question, the **Then** branch holds *Next Room*: done when the answer is yes, in levels 1 to 4.
- [ ] **7.** The **Else** branch holds four actions, done when the answer is no, that is in level 5, the last room: *Show Message* (`CONGRATULATIONS#You finished all levels!!!`, where `#` starts a new line), *Set Score* 100 **Relative**, *Show High-Score Table*, and *Restart Game*.

Without the question, *Next Room* in the last level would have nowhere to go. The question chooses between two ways forward, and exactly one of them is taken.

> **Done:** **You should know:** a question with **Then** and **Else** runs one branch or the other, never both.

### The controller of every level

![The events of controller_main](images/handouts/maze_3_03_level1_score_goal/events_controller_main_en.png)

- [ ] **8.** Open `controller_main`. It has no sprite but **Visible** is ticked: an object's **Draw** event only runs if it is visible. Put it in your mind next to `controller_start` from lesson 1: that one prepares the game once, this one is in every level.
- [ ] **9.** Select the **Draw** event. It runs on every step and draws, in this order: *Set Draw Font* `score_font`; *Set Draw Color* white; *Draw Score* at x 8, y 488 with the caption `Score: `; *Draw Text* `Lives:` at x 128; *Draw Lives* at x 180, y 482 with `sprite_person` at **scale 0.7**: one small cat per life.
- [ ] **10.** **No More Lives** runs when the lives fall to 0: *Show High-Score Table*, then *Restart Game*.
- [ ] **11.** Three keys help you test the game: **R** (held) costs a life and restarts the level (*Play Sound*, *Set Lives* −1 **Relative**, *Restart Room*); **N** and **P** (**Keyboard Press**) go to the next and the previous level, each behind the question *If Next Room Exists* or *If Previous Room Exists*.
- [ ] **12.** Press **P** in level 1: you are back on the title screen, but your score is still there. `room_start` is a **persistent** room: when you come back to it, it is not built again, so its Create event does not run again.

> **Done:** **You should know:** the Draw event draws on every step, and only for a visible object; **No More Lives** runs when the lives reach 0.

## Part 3: Modify

Save a copy first (**File > Save Project As...**). Test each change with **F5**.

- [ ] **13.** Make each sweet worth **10** points (the *Set Score* in the Destroy event of `obj_diamond`). Eat two sweets: 20.
- [ ] **14.** In `controller_main`, event **Keyboard Press** N: delete *If Next Room Exists* and add a plain *Next Room* instead. Use N to reach level 5, then press N again. Nothing happens, but a notice at the bottom of the window explains why: `Next Room: "room5" is the last room…`. Put the question back.
- [ ] **15.** In the Draw event, change *Draw Lives*'s scale to 1 and *Set Draw Color* to yellow. Press F5.

## Stuck?

| What is wrong | Most likely cause | What to do |
|---|---|---|
| The score does not go up | The *Set Score* in the Destroy event lost its **Relative** tick, so it sets 5 again and again | Tick **Relative** |
| No score or lives at the bottom | `controller_main` is not visible, or not in the room | Tick **Visible**; check the room |
| The flag does nothing in level 5 | The **Else** branch is empty | Add the four actions back under **Else** |
| P sends you back to the title screen | In level 1 the previous room is `room_start` | That is right; press Space to play on, your score is kept |
| N does nothing in level 5 | That is right: there is no next room | Read the notice, or reach the flag |


## Challenges

- **Try this (5 minutes):** give 1000 points for finishing the game instead of 100.
- **Push further:** draw the level number next to the score with *Draw Text*.
- **Invent:** add a sweet that is worth 50 points and looks different (a new object with its own sprite and its own Destroy event).

## Vocabulary

| Term | What it means |
|---|---|
| Destroy event | Runs when an object is destroyed, whatever destroys it |
| Relative | Adds to the current value instead of replacing it |
| If… Then… Else | A question with two branches; only one of them runs |
| Draw event | Runs on every step to draw; only for visible objects |
| Persistent room | A room that keeps its objects when you leave it and come back |


## Check Yourself

Write your answers in the notes below.

1. A bomb destroys a sweet in level 4. Does your score go up? Which event makes it happen?
2. In which levels is the **Else** branch of the flag used, and why?
3. What would you see at the bottom of the screen if `controller_main` were not visible?

## My Notes

<br>

<br>

<br>

<br>

<br>

<br>

