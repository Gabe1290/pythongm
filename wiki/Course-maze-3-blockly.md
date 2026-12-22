# Maze 3 with Blockly

*[Home](Home) | [Teacher resources](Teacher-Resources)*

---

A course built on the bundled sample **Maze — Level 3** (Welcome tab, **Try a sample game**), read and changed in the object editor's **🧩 Blockly** tab: a cat collects sweets and reaches the flag through five levels of growing difficulty. The events and actions appear as coloured blocks, and every handout shows the blocks it talks about. It covers the same seven lessons as [Maze 3, level by level](Course-maze-3), which uses the Events list instead; teachers pick one of the two.

Students do not rebuild the game. They open the finished project, study the blocks that each level introduces, answer questions about them, then change something in the blocks and test the result.

## How the course works

1. Open the sample and play the level of the lesson first.
2. With the student handout, find each new object, open its **🧩 Blockly** tab and read its blocks: one event block (**When created**, **When colliding with**…) with the blocks it runs inside.
3. Answer the worksheet; the answers are in the teacher guide and the answer key.
4. Do the lesson's modification task in the blocks (click a value and type, change a drop-down, drag a block in or out) and test it with **F5**.

## Lessons

| Lesson | Level | New ideas |
|---|---|---|
| 1 | Start room | the Blockly tab and its toolbox, **When created**, game variables (score, lives), looping music, backgrounds as a splash screen |
| 2 | Level 1, part 1 | keyboard events, moving on a grid, walls, parent objects (inheritance) |
| 3 | Level 1, part 2 | **When destroyed** and score, an **If… then… else** block with two mouths, the controller object, drawing the score and lives |
| 4 | Level 2 | doors: **Every step**, counting instances, **Start Block** and **End Block**, an object that destroys itself |
| 5 | Level 3 | monsters: random directions, reversing, trying several directions in turn, one collision block for three monsters through a parent |
| 6 | Level 4 | triggers and bombs: changing other objects, explosions, **Animation End** |
| 7 | Level 5 | pushing blocks into holes: `other`, relative positions, two objects destroying each other |


## For teachers

Seven sessions of 45 to 50 minutes, in order: each lesson uses ideas from the ones before it (parents from lesson 2, "a question block controls the block under it" from lesson 4, text blocks holding an expression from lesson 5). Every lesson has a student handout, a worksheet, an answer key and a teacher guide with a suggested timing, the common errors and a four-level rubric. Every page can be downloaded as an editable ODT file.

The block names in the handouts are the ones the Blockly tab shows, in English and in French; a test reads them from the real page. The sample carries its own block set, so every block the course uses is in the toolbox whatever the IDE edition (checked in the default Beginner edition). The students change the sample in every lesson, so each handout asks them to save a copy first (**File > Save Project As...**). Every behaviour the handouts describe has been checked by running the game, and every block change the modify tasks ask for was made in the real Blockly page and then run.

**Reference projects:** [maze_3_course_reference_projects.zip](downloads/solutions/maze_3_course_reference_projects.zip) holds each modify task already done, for students who get lost. It is the same zip as for *Maze 3, level by level*: a project changed in the blocks and the same project changed in the Events list are the same game. Each folder holds only the files that differ from the sample; the README in the zip explains how to use them.

| Lesson | What a student shows at the top level of the rubric |
|---|---|
| 1 | Finds the Blockly tab and the toolbox, explains what **When created** sets up and how the two background layers make the title |
| 2 | Explains grid movement with **Test Grid Alignment** and why walls stop the cat through their parent |
| 3 | Explains why a sweet scores in **When destroyed**, both branches of the flag's question, and what the controller draws |
| 4 | Explains the door's **Every step** and why **Start Block** and **End Block** matter |
| 5 | Explains the monsters' decision chain and replaces three collision blocks with one through a parent |
| 6 | Explains Applies to, **Perform Events**, and why the explosion steps aside |
| 7 | Explains `other` in two events and the cat's event that replaces its parent's |


Good to know before you start:

- Blockly drags a block with every block under it. Several lessons show how to remove a single block (right-click, **Delete Block**) and how to change a value without dragging (click it and type).
- Some settings of an action have no field on its block. The one the course meets is **Applies to** (lesson 6: the plate's **Change Instance** works on every bomb); the block keeps it, and students see it in the **📋 Event List** tab.
- Level 5 has a second flag two squares from the start, which ends the game at once. Lesson 7 warns the students and makes deleting it the first modify task.
- Objects have a depth (lesson 6: the explosion is drawn in front of the walls). The object editor shows it in its **Depth** field, next to Parent; a lower depth is drawn in front.

## Published lessons

| Lesson | Student handout | Worksheet | Answer key | Teacher guide |
|---|---|---|---|---|
| Maze 3 with Blockly — Lesson 1: The Start Room | [Student handout](Student-Handout-maze-3-blockly-01-start-room) | [Worksheet](Worksheet-maze-3-blockly-01-start-room) | [Answer key](Answer-Key-maze-3-blockly-01-start-room) | [Teacher guide](Teacher-Guide-maze-3-blockly-01-start-room) |
| Maze 3 with Blockly — Lesson 2: Moving on a Grid, Walls and Parents | [Student handout](Student-Handout-maze-3-blockly-02-level1-grid-walls) | [Worksheet](Worksheet-maze-3-blockly-02-level1-grid-walls) | [Answer key](Answer-Key-maze-3-blockly-02-level1-grid-walls) | [Teacher guide](Teacher-Guide-maze-3-blockly-02-level1-grid-walls) |
| Maze 3 with Blockly — Lesson 3: Score, Goal and the Game Controller | [Student handout](Student-Handout-maze-3-blockly-03-level1-score-goal) | [Worksheet](Worksheet-maze-3-blockly-03-level1-score-goal) | [Answer key](Answer-Key-maze-3-blockly-03-level1-score-goal) | [Teacher guide](Teacher-Guide-maze-3-blockly-03-level1-score-goal) |
| Maze 3 with Blockly — Lesson 4: Doors That Open by Themselves | [Student handout](Student-Handout-maze-3-blockly-04-level2-doors) | [Worksheet](Worksheet-maze-3-blockly-04-level2-doors) | [Answer key](Answer-Key-maze-3-blockly-04-level2-doors) | [Teacher guide](Teacher-Guide-maze-3-blockly-04-level2-doors) |
| Maze 3 with Blockly — Lesson 5: Monsters | [Student handout](Student-Handout-maze-3-blockly-05-level3-monsters) | [Worksheet](Worksheet-maze-3-blockly-05-level3-monsters) | [Answer key](Answer-Key-maze-3-blockly-05-level3-monsters) | [Teacher guide](Teacher-Guide-maze-3-blockly-05-level3-monsters) |
| Maze 3 with Blockly — Lesson 6: Triggers and Bombs | [Student handout](Student-Handout-maze-3-blockly-06-level4-bombs) | [Worksheet](Worksheet-maze-3-blockly-06-level4-bombs) | [Answer key](Answer-Key-maze-3-blockly-06-level4-bombs) | [Teacher guide](Teacher-Guide-maze-3-blockly-06-level4-bombs) |
| Maze 3 with Blockly — Lesson 7: Pushing Blocks into Holes | [Student handout](Student-Handout-maze-3-blockly-07-level5-blocks) | [Worksheet](Worksheet-maze-3-blockly-07-level5-blocks) | [Answer key](Answer-Key-maze-3-blockly-07-level5-blocks) | [Teacher guide](Teacher-Guide-maze-3-blockly-07-level5-blocks) |
