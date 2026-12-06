# Maze 3 — Lesson 6: Triggers and Bombs

*[Home](Home) | [Teacher resources](Teacher-Resources)*

**Download:** [PDF](downloads/Student-Handout-maze-3-06-level4-bombs.pdf) · [ODT](downloads/Student-Handout-maze-3-06-level4-bombs.odt)

---

## How to Use This Handout

Keep **Maze — Level 3** open next to this sheet. You play, you look inside, you change something and you test it. Tick each box when it is done, and check the **You should know** line at the end of each part. If something does not work, look at **Stuck?** before you call your teacher.

## What You Will Learn

How one object can change **other** objects: stepping on a plate turns every bomb into an explosion, and the explosion clears what is around it. You will also discover a trap in the action *Destroy at Position*, and the little trick the explosion uses to avoid destroying itself.

![Level 4](images/handouts/maze_3_06_level4_bombs/level4.png)

![Level 4, just after stepping on the plate](images/handouts/maze_3_06_level4_bombs/level4_explosion.png)

## Part 1: Play

- [ ] **1.** Go to level 4 (**N** three times from level 1). The flag is at the top, guarded by monsters; two bombs sit next to the two passages, which are blocked by sweets. A door at the bottom right hides a second plate.
- [ ] **2.** Walk right from where you start: two squares later you step on a small plate. Both bombs explode at once. When the smoke has gone, the four sweets in the passages have disappeared, and your score went up by 20.

## Part 2: Explore

### The plate changes the bombs

![The events of obj_trigger](images/handouts/maze_3_06_level4_bombs/events_obj_trigger_en.png)

- [ ] **3.** Open `obj_trigger` (the plate). **Collision with obj_person**: *Play Sound*, *Change Instance*, *Destroy Instance*.
- [ ] **4.** Open *Change Instance* (double-click it). **Applies to** is set to **Object:** `obj_bomb`: the action works on every bomb in the room, not on the plate. **Change Into** is `obj_explosion`, and **Perform Events** is ticked. Each bomb becomes an explosion, at the same place, and the explosion's Create event runs.
- [ ] **5.** Then *Destroy Instance* removes the plate itself (it applies to the plate, the object that runs it).
- [ ] **6.** Open `obj_bomb`: it has no events at all. A bomb does nothing; it waits for something else to change it.

> **Done:** **You should know:** an action can **apply to** other objects; *Change Instance* turns every instance of one object into another object.

### The explosion

![The events of obj_explosion](images/handouts/maze_3_06_level4_bombs/events_obj_explosion_en.png)

- [ ] **7.** Open `obj_explosion`. Its sprite is an animation of 16 pictures, 96×96 pixels. It is drawn in front of the walls and the bombs.
- [ ] **8.** Its **Create** event holds three actions:
  1. *Jump To Position* −200, −200, **Relative**: the explosion jumps 200 pixels to the left and up.
  2. *Destroy at Position*: objects `non-solid`, X `200+16`, Y `200+16`, **Relative**, **Radius** 64. It destroys every non-solid instance within 64 pixels of a point: 200+16 pixels from where the explosion now is, so 16 pixels right and down from where it came from, the middle of the bomb's square.
  3. *Jump To Position* 200, 200, **Relative**: back where it was.
- [ ] **9.** Why the jumps? *Destroy at Position* destroys **every** non-solid instance in range, and the explosion is non-solid too. Without the jumps it would destroy itself at once and you would never see it. So it steps aside, fires, and comes back.
- [ ] **10.** The sweets it destroys still score: their **Destroy** event adds 5 each (lesson 3). That is the 20 points.
- [ ] **11.** **Animation End** runs when the 16 pictures have been shown (about half a second): *Destroy Instance*. The explosion removes itself.

> **Done:** **You should know:** *Destroy at Position* can hit the object that runs it; the explosion steps aside to avoid that; **Animation End** runs when an animation has played to the end.

### The second plate

- [ ] **12.** Eat the ten sweets in the middle: the door opens (lesson 4), and you can reach the second plate. It plays its sound and disappears, but nothing explodes. Why? (There are no bombs left to change.)

## Part 3: Modify

Save a copy first (**File > Save Project As...**). Test each change with **F5**.

- [ ] **13.** In the explosion's *Destroy at Position*, set **Radius** to 32. Step on the plate: one of the four passage sweets survives. Which one, and why that one?
- [ ] **14.** Delete the two *Jump To Position* actions and set X and Y of *Destroy at Position* to 16. Step on the plate: the sweets still disappear, but you never see an explosion. Put the original actions back.

## Stuck?

| What is wrong | Most likely cause | What to do |
|---|---|---|
| The bombs stay and the cat vanishes | *Change Instance* applies to the plate (**Self**): the plate becomes the explosion, right under the cat | Set **Applies to** to **Object:** `obj_bomb` |
| The explosion appears but clears nothing | **Perform Events** is unticked, so the explosion's Create event does not run | Tick **Perform Events** |
| No explosion is seen, but the sweets go | The jumps were removed (step 14) | Put the two *Jump To Position* actions back |
| The explosion never goes away | The **Animation End** event is missing | Add **Animation End** with *Destroy Instance* |


## Challenges

- **Try this (5 minutes):** make the explosion clear a bigger area. What else does it destroy?
- **Push further:** make the plate change the bombs into sweets instead of explosions.
- **Invent:** a plate that only blows up the bomb nearest to it (hint: one bomb object per side).

## Vocabulary

| Term | What it means |
|---|---|
| Applies to | Which object an action works on: itself, the other one in a collision, or every instance of an object |
| Change Instance | Turns instances into another object, at the same place |
| Non-solid | Not solid: sweets, monsters, the cat, the explosion itself |
| Radius | The distance around a point, in pixels |
| Animation End | Runs when an animated sprite has shown all its pictures |


## Check Yourself

Write your answers in the notes below.

1. Why does the explosion jump 200 pixels away before *Destroy at Position*?
2. Why does your score go up when the bombs explode, although the cat eats nothing?
3. Why does the second plate not explode anything?

## My Notes

<br>

<br>

<br>

<br>

<br>

<br>

