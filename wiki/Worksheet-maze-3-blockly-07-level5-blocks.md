# Maze 3 with Blockly — Lesson 7: Pushing Blocks into Holes — Worksheet

*[Home](Home) | [Teacher resources](Teacher-Resources)*

**Download:** [PDF](downloads/Worksheet-maze-3-blockly-07-level5-blocks.pdf) · [ODT](downloads/Worksheet-maze-3-blockly-07-level5-blocks.odt)

**For teachers:** [Answer key](Answer-Key-maze-3-blockly-07-level5-blocks)

---

Name: ______________________________   Date: ______________

Do this worksheet with Maze — Level 3 open in front of you, in the Blockly tab.

## Part A: Words

Match each word with what it means. Write the letter next to the number.

1. `other` ____
2. Check Empty ____
3. Else ____
4. If Collision ____

- **A.** Starts the blocks to run when the answer is no
- **B.** Question: would this object be touched at that place?
- **C.** The other object in a collision
- **D.** Question: is that place free of objects?

## Part B: What is `other.hspeed`?

The cat walks at speed 4. Fill in the values for each direction.

| The cat walks | `other.hspeed` | `8*other.hspeed` | `8*other.vspeed` |
|---|---|---|---|
| right | | | |
| left | | | |
| up | | | |
| down | | | |


## Part C: Think about it

1. The cat pushes a rock towards each of these. Write what happens to the rock: **moves**, **stays** or **fills the hole**.

| Behind the rock | What happens |
|---|---|
| an empty square | |
| a wall | |
| another rock | |
| a hole | |


2. In the hole's event, **Destroy other instance** destroys the other object of the collision. Which object is destroyed, and why is it a different object from `other` in the rock's event?

<br>

<br>

<br>


3. The cat has an event block **When colliding with** `obj_block` that only holds a **Comment** and **Snap to grid size**. What would happen without it, and why?

<br>

<br>

<br>


## Part D: Try it

- [ ] I filled the three holes and reached the top flag
- [ ] I can read the rock's ten blocks and say what each one does
- [ ] I dragged the cat's rock event to the trash, saw it freeze, and put the event back
- [ ] I tried `16*` and saw a rock jump over another rock

## Part E: Look back

1. A game I know where you push things to solve a puzzle: ______________________________________
2. What was hardest to understand about `other`: ______________________________________
3. A question I still have: ______________________________________
