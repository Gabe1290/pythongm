# Maze 3 — Lesson 1: The Start Room — Teacher Guide

*[Home](Home) | [Teacher resources](Teacher-Resources)*

**Download:** [PDF](downloads/Teacher-Guide-maze-3-01-start-room.pdf) · [ODT](downloads/Teacher-Guide-maze-3-01-start-room.odt) · [Reference projects (ZIP)](downloads/solutions/maze_3_course_reference_projects.zip)

---

First lesson of the course *Maze 3, level by level*, built on the bundled sample **Maze — Level 3** (Welcome tab, **Try a sample game**). Students study the finished game rather than build it. Prerequisites: they can open a project, run it with **F5**, and open an object and a room (Tutorial 1 is enough).

## Overview

Before any level is played, a game has to be set up. This lesson looks at the start room only: an invisible **controller** object whose **Create** event sets the score, the lives, the window caption and the music, a **Keyboard (held) Space** event that moves on to level 1, and a title screen made of **two background layers** with no drawing code at all.

> **Info:** Students will not change gameplay yet. What they should take away is *where* a game puts its starting values, and that a picture can do the work of many drawing actions.

## Suggested Timing (45 minutes)

| Segment | Time | What happens |
|---|---|---|
| Play | 5 min | Part 1: play level 1, notice the title bar |
| Splash screen | 10 min | Part 2, steps 3-5: the two background layers |
| The controller | 15 min | Part 2, steps 6-10: invisible object, Create, Space, Restart Game |
| Modify | 10 min | Part 3: five lives, move the title, hide the bricks |
| Worksheet | 5 min | Parts A and B in class, C as homework |


For a shorter slot, demonstrate the background layers on the projector and let students do steps 6-11 only.

## Step-by-Step Walkthrough and Common Issues

**The splash screen.** The room's **Background Layers** dialog (**Backgrounds: > Configure...** in the room properties) has eight slots. Background 0 is `background_tiles` (32×32) with **Tile H** and **Tile V**; Background 1 is `background_start` (480×480) at (0, 0). The title picture is about 82% transparent, which is why the bricks show between the letters. Common confusion: students look for the title in the room's object list or in a Draw event. There is none.

**The invisible controller.** `controller_start` has no sprite and **Visible** unticked. Students often expect an invisible object to do nothing. Make the point explicitly: visibility only affects drawing; events still run.

**The Create event.** Four actions, in this order: *Set Score* 0, *Set Window Caption* (show the score and the lives), *Set Lives* 3, *Play Music* `sound_background` with **Loop**. The title bar then reads `Score: 0 | Lives: 3`. Ask why `controller_main` (in every level) has no Create event: a Create there would reset the score at each new level.

**Space.** The event is **Keyboard (held)**, which fires every step while the key is down; *Next Room* is done on the first one and the start room is gone, so holding Space is harmless. *Restart Game* (used when the lives run out and after level 5) goes back to the first room, so the Create event runs again: score 0, lives 3, and the music starts again from the beginning.

> **Tip:** **Reference projects.** The course downloads include one copy of the sample per modification task, already changed, for students who get lost.

## Vocabulary Introduced

| Term | What it means here |
|---|---|
| Controller | An invisible object that runs actions for the game |
| Create event | Runs once, when the object appears |
| Game variable | The score and the lives, shared by the whole game |
| Background layer | One of a room's eight pictures; layer 0 is drawn first |
| Transparent | No colour; the layers underneath show through |


## Discussion Questions

- Why put the starting values in a room that is shown only once per game?
- What else could a title screen show without any code? (Rules, credits, a picture of the hero.)
- What is the difference between the window caption and text drawn in the game?
- When would you want a controller to be visible?

## Differentiation

- **Support:** pair students; give them the start screen picture with the two layers labelled.
- **Extension:** a second start room with the rules (Challenges: *Invent*); a title picture of their own.

## Worksheet Answer Key

**Part A:** 1-C, 2-B, 3-D, 4-A.

**Part B:** 1. *Set Lives* in the Create event of `controller_start`. 2. Background 0 of `room_start`, with **Tile H** and **Tile V** ticked. 3. The **Keyboard (held) Space** event of `controller_start`, with *Next Room*. 4. *Play Music* in the Create event of `controller_start`. 5. *Set Window Caption* in the same Create event.

**Part C:**

1. Visibility only decides whether the object is drawn. An invisible object is still in the room, so its events (Create, Keyboard) still run.
2. The start room: *Restart Game* goes back to the first room, `room_start`. Its `controller_start` is created again, so the Create event sets the score to 0 and the lives to 3.
3. Only the bricks: they are not transparent and cover the whole room, so a layer of bricks drawn on top would hide the title completely.

**Parts D and E:** completion and reflection. In Part D's last box the colour is light grey, the room's **Background Color:** (#c0c0c0).

## Rubric: The Start Room

| Level | What the student can show |
|---|---|
| 4 - Complete | Explains the four Create actions and why they are in the start room; finds both layers and explains the transparency; did all three modifications |
| 3 - Working | Finds the Create event and the layers; did two modifications |
| 2 - Partly there | Finds the controller and its events but cannot say why the values are set there |
| 1 - Started | Played the game and opened `room_start` |


## End-of-Session Checklist

- [ ] Every student has a saved copy of the project
- [ ] Every student changed the lives and saw the result
- [ ] Note who could not explain the Create event, for lesson 3
