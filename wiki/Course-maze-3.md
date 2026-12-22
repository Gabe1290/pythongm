# Maze 3, level by level

*[Home](Home) | [Teacher resources](Teacher-Resources)*

---

A course built on the bundled sample **Maze — Level 3** (Welcome tab, **Try a sample game**): a cat collects sweets and reaches the flag through five levels of growing difficulty. Students do not rebuild the game. They open the finished project, study the objects and events that each level introduces, answer questions about them, then change or extend something and test the result.

## How the course works

1. Open the sample and play the level of the lesson first.
2. With the student handout, find each new object and read its events and actions in the object editor.
3. Answer the worksheet; the answers are in the teacher guide and the answer key.
4. Do the lesson's modification task and test it with **F5**.

## Lessons

| Lesson | Level | New ideas |
|---|---|---|
| 1 | Start room | Create event, game variables (score, lives), looping music, backgrounds as a splash screen |
| 2 | Level 1, part 1 | keyboard events, moving on a grid, walls, parent objects (inheritance) |
| 3 | Level 1, part 2 | Destroy event and score, If…Then…Else, the controller object, drawing the score and lives |
| 4 | Level 2 | doors: Step event, counting instances, an object that destroys itself |
| 5 | Level 3 | monsters: random directions, reversing, trying several directions in turn |
| 6 | Level 4 | triggers and bombs: changing other objects, explosions, depth |
| 7 | Level 5 | pushing blocks into holes: `other`, relative positions, two objects destroying each other |


## For teachers

Seven sessions of 45 to 50 minutes, in order: each lesson uses ideas from the ones before it (parents from lesson 2, "a question controls the next action" from lesson 4). Every lesson has a student handout, a worksheet, an answer key and a teacher guide with a suggested timing, the common errors and a four-level rubric. Every page can be downloaded as an editable ODT file.

The students change the sample in every lesson, so each handout asks them to save a copy first (**File > Save Project As...**). Every behaviour the handouts describe, including the "Stuck?" tables, has been checked by running the game.

**Reference projects:** [maze_3_course_reference_projects.zip](downloads/solutions/maze_3_course_reference_projects.zip) holds each modify task already done, for students who get lost. Each folder holds only the files that differ from the sample; the README in the zip explains how to use them.

| Lesson | What a student shows at the top level of the rubric |
|---|---|
| 1 | Explains what the Create event sets up and how the two background layers make the title |
| 2 | Explains grid movement with Test Grid Alignment and why walls stop the cat through their parent |
| 3 | Explains why a sweet scores in its Destroy event, both branches of the flag's question, and what the controller draws |
| 4 | Explains the door's Step event and why the block matters |
| 5 | Explains the monsters' decision chain and merges three collision events into one with a parent |
| 6 | Explains Applies to, Perform Events, and why the explosion steps aside |
| 7 | Explains `other` in two events and the cat's event that replaces its parent's |


Good to know before you start:

- Level 5 has a second flag two squares from the start, which ends the game at once. Lesson 7 warns the students and makes deleting it the first modify task.
- Objects have a depth (lesson 6: the explosion is drawn in front of the walls). The object editor shows it in its **Depth** field, next to Parent; a lower depth is drawn in front.

## Published lessons

| Lesson | Student handout | Worksheet | Answer key | Teacher guide |
|---|---|---|---|---|
| Maze 3 — Lesson 1: The Start Room | [Student handout](Student-Handout-maze-3-01-start-room) | [Worksheet](Worksheet-maze-3-01-start-room) | [Answer key](Answer-Key-maze-3-01-start-room) | [Teacher guide](Teacher-Guide-maze-3-01-start-room) |
| Maze 3 — Lesson 2: Moving on a Grid, Walls and Parents | [Student handout](Student-Handout-maze-3-02-level1-grid-walls) | [Worksheet](Worksheet-maze-3-02-level1-grid-walls) | [Answer key](Answer-Key-maze-3-02-level1-grid-walls) | [Teacher guide](Teacher-Guide-maze-3-02-level1-grid-walls) |
| Maze 3 — Lesson 3: Score, Goal and the Game Controller | [Student handout](Student-Handout-maze-3-03-level1-score-goal) | [Worksheet](Worksheet-maze-3-03-level1-score-goal) | [Answer key](Answer-Key-maze-3-03-level1-score-goal) | [Teacher guide](Teacher-Guide-maze-3-03-level1-score-goal) |
| Maze 3 — Lesson 4: Doors That Open by Themselves | [Student handout](Student-Handout-maze-3-04-level2-doors) | [Worksheet](Worksheet-maze-3-04-level2-doors) | [Answer key](Answer-Key-maze-3-04-level2-doors) | [Teacher guide](Teacher-Guide-maze-3-04-level2-doors) |
| Maze 3 — Lesson 5: Monsters | [Student handout](Student-Handout-maze-3-05-level3-monsters) | [Worksheet](Worksheet-maze-3-05-level3-monsters) | [Answer key](Answer-Key-maze-3-05-level3-monsters) | [Teacher guide](Teacher-Guide-maze-3-05-level3-monsters) |
| Maze 3 — Lesson 6: Triggers and Bombs | [Student handout](Student-Handout-maze-3-06-level4-bombs) | [Worksheet](Worksheet-maze-3-06-level4-bombs) | [Answer key](Answer-Key-maze-3-06-level4-bombs) | [Teacher guide](Teacher-Guide-maze-3-06-level4-bombs) |
| Maze 3 — Lesson 7: Pushing Blocks into Holes | [Student handout](Student-Handout-maze-3-07-level5-blocks) | [Worksheet](Worksheet-maze-3-07-level5-blocks) | [Answer key](Answer-Key-maze-3-07-level5-blocks) | [Teacher guide](Teacher-Guide-maze-3-07-level5-blocks) |
