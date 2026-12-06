# Maze 3 with Blockly — Lesson 6: Triggers and Bombs

*[Home](Home) | [Teacher resources](Teacher-Resources)*

**Download:** [PDF](downloads/Student-Handout-maze-3-blockly-06-level4-bombs.pdf) · [ODT](downloads/Student-Handout-maze-3-blockly-06-level4-bombs.odt)

---

## How to Use This Handout

Keep **Maze — Level 3** open next to this sheet, with the object editor on its **🧩 Blockly** tab. You play, you look inside, you change something and you test it. Tick each box when it is done, and check the **You should know** line at the end of each part. If something does not work, look at **Stuck?** before you call your teacher.

## What You Will Learn

How one object can change **other** objects: stepping on a plate turns every bomb into an explosion, and the explosion clears what is around it. You will also discover a trap in the block **Destroy at Position**, the little trick the explosion uses to avoid destroying itself, and one setting that the blocks do not show.

![Level 4](images/handouts/maze_3_blockly_06_level4_bombs/level4.png)

![Level 4, just after stepping on the plate](images/handouts/maze_3_blockly_06_level4_bombs/level4_explosion.png)

## Part 1: Play

- [ ] **1.** Go to level 4 (**N** three times from level 1). The flag is at the top, guarded by monsters; two bombs sit next to the two passages, which are blocked by sweets. A door at the bottom right hides a second plate.
- [ ] **2.** Walk right from where you start: two squares later you step on a small plate. Both bombs explode at once. When the smoke has gone, the four sweets in the passages have disappeared, and your score went up by 20.

## Part 2: Explore

### The plate changes the bombs

![The blocks of the plate](images/handouts/maze_3_blockly_06_level4_bombs/blocks_obj_trigger__collision_with_obj_person_en.png)

- [ ] **3.** Open `obj_trigger` (the plate) and its Blockly tab. **When colliding with** `obj_person` holds **Play Sound**, **Change Instance**, **Destroy this instance**.
- [ ] **4.** **Change Instance** shows **Change Into:** `obj_explosion` and **Perform Events:** ticked. But **which** objects does it change? The block does not say! Click the **📋 Event List** tab, select the collision event and double-click *Change Instance*: **Applies to** is set to **Object:** `obj_bomb`. The block works on every bomb in the room, not on the plate. The blocks cannot show or change **Applies to**, but they keep it. Close the window and go back to the **🧩 Blockly** tab.
- [ ] **5.** So each bomb becomes an explosion, at the same place, and, because **Perform Events:** is ticked, the explosion's **When created** runs. Then **Destroy this instance** removes the plate itself (the object that runs it).
- [ ] **6.** Open `obj_bomb`: its Blockly tab is empty. A bomb does nothing; it waits for something else to change it.

> **Done:** **You should know:** an action can **apply to** other objects (look in the Event List to see it); **Change Instance** turns every instance of one object into another object.

### The explosion

![The blocks of When created (explosion)](images/handouts/maze_3_blockly_06_level4_bombs/blocks_obj_explosion__create_en.png)

- [ ] **7.** Open `obj_explosion`. Its sprite is an animation of 16 pictures, 96×96 pixels. It is drawn in front of the walls and the bombs.
- [ ] **8.** Its **When created** holds three blocks:
  1. **Jump to x:** -200 **y:** -200, **relative** ticked: the explosion jumps 200 pixels to the left and up.
  2. **Destroy at Position**: **Object:** `non-solid`, **X:** `200+16`, **Y:** `200+16`, **Relative:** ticked, **Radius:** 64. It destroys every non-solid instance within 64 pixels of a point: 200+16 pixels from where the explosion now is, so 16 pixels right and down from where it came from, the middle of the bomb's square.
  3. **Jump to x:** 200 **y:** 200, **relative**: back where it was.
- [ ] **9.** Why the jumps? **Destroy at Position** destroys **every** non-solid instance in range, and the explosion is non-solid too. Without the jumps it would destroy itself at once and you would never see it. So it steps aside, fires, and comes back.
- [ ] **10.** The sweets it destroys still score: their **When destroyed** adds 5 each (lesson 3). That is the 20 points.

![The blocks of Animation End](images/handouts/maze_3_blockly_06_level4_bombs/blocks_obj_explosion__animation_end_en.png)

- [ ] **11.** **Other event: Animation End** runs when the 16 pictures have been shown (about half a second): **Destroy this instance**. The explosion removes itself.

> **Done:** **You should know:** **Destroy at Position** can hit the object that runs it; the explosion steps aside to avoid that; **Animation End** runs when an animation has played to the end.

### The second plate

- [ ] **12.** Eat the ten sweets in the middle: the door opens (lesson 4), and you can reach the second plate. It plays its sound and disappears, but nothing explodes. Why? (There are no bombs left to change.)

## Part 3: Modify

Save a copy first (**File > Save Project As...**). Test each change with **F5**.

- [ ] **13.** In the explosion's **Destroy at Position**, click the **64** after **Radius:**, type **32** and press **Enter**. Step on the plate: one of the four passage sweets survives. Which one, and why that one?
- [ ] **14.** Remove the two **Jump to x:** blocks: right-click each one and choose **Delete Block**. Then in **Destroy at Position** set **X:** to `16` and **Y:** to `16`. Step on the plate: the sweets still disappear, but you never see an explosion. Put the original blocks back.

## Stuck?

| What is wrong | Most likely cause | What to do |
|---|---|---|
| The bombs stay and the cat vanishes | A new **Change Instance** block was added: a new block applies to the plate itself, so the plate becomes the explosion, right under the cat | In the **📋 Event List**, double-click *Change Instance* and set **Applies to** to **Object:** `obj_bomb` |
| The explosion appears but clears nothing | **Perform Events:** is unticked, so the explosion's **When created** does not run | Tick **Perform Events:** |
| No explosion is seen, but the sweets go | The jumps were removed (step 14) | Put the two **Jump to x:** blocks back |
| The explosion never goes away | **Other event: Animation End** is missing | Add it with **Destroy this instance** inside |
| Dragging the first **Jump to x:** took the other blocks with it | Blockly drags a block with every block under it | Put them back; delete a single block with a right-click, **Delete Block** |


## Challenges

- **Try this (5 minutes):** make the explosion clear a bigger area. What else does it destroy?
- **Push further:** make the plate change the bombs into sweets instead of explosions.
- **Invent:** a plate that only blows up the bomb nearest to it (hint: one bomb object per side).

## Vocabulary

| Term | What it means |
|---|---|
| Applies to | Which object an action works on: itself, the other one in a collision, or every instance of an object (seen in the Event List) |
| Change Instance | Turns instances into another object, at the same place |
| Non-solid | Not solid: sweets, monsters, the cat, the explosion itself |
| Radius | The distance around a point, in pixels |
| Animation End | Runs when an animated sprite has shown all its pictures |


## Check Yourself

Write your answers in the notes below.

1. Why does the explosion jump 200 pixels away before **Destroy at Position**?
2. Why does your score go up when the bombs explode, although the cat eats nothing?
3. Why does the second plate not explode anything?

## My Notes

<br>

<br>

<br>

<br>

<br>

<br>

