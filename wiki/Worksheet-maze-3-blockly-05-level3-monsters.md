# Maze 3 with Blockly — Lesson 5: Monsters — Worksheet

*[Home](Home) | [Teacher resources](Teacher-Resources)*

**Download:** [PDF](downloads/Worksheet-maze-3-blockly-05-level3-monsters.pdf) · [ODT](downloads/Worksheet-maze-3-blockly-05-level3-monsters.odt)

**For teachers:** [Answer key](Answer-Key-maze-3-blockly-05-level3-monsters)

---

Name: ______________________________   Date: ______________

Do this worksheet with Maze — Level 3 open in front of you, in the Blockly tab.

## Part A: Words

Match each word with what it means. Write the letter next to the number.

1. Random ____
2. Expression ____
3. Check Empty ____
4. Exit Event ____

- **A.** Stops the rest of the event's blocks
- **B.** A calculation the game does, such as `32/6`
- **C.** Chosen by chance
- **D.** A question block: is a place free of objects?

## Part B: Which monster?

Write `monster_lr`, `monster_ud` or `monster_all`.

1. Starts going up or down: ______________________
2. Uses **Reverse horizontal movement** at walls: ______________________
3. Can start in four directions: ______________________
4. Uses **Exit Event**: ______________________
5. Moves only on one horizontal line: ______________________

## Part C: Think about it

1. Fill in the table for a `monster_all` moving **right** that hits a wall.

| Up | Down | Where it goes |
|---|---|---|
| free | free | |
| blocked | free | |
| blocked | blocked | |


2. The cat has three identical collision blocks with monsters. What is the problem with that, and how does a parent object solve it?

<br>

<br>

<br>


3. A `monster_lr` hits a closed door. What happens, and why? What happens at the same place once the door is open?

<br>

<br>

<br>


## Part D: Try it

- [ ] I watched the six monsters and sorted them into three kinds
- [ ] I can read the seven blocks of `monster_all` and say what each one does
- [ ] I changed a monster's speed in its text block
- [ ] I replaced the cat's three monster collision blocks with one, using `obj_monster`

## Part E: Look back

1. A game I know where enemies "try directions in turn": ______________________________________
2. What was hardest to understand in `monster_all`: ______________________________________
3. A question I still have: ______________________________________
