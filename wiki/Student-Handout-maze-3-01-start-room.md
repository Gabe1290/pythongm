# Maze 3 — Lesson 1: The Start Room

*[Home](Home) | [Teacher resources](Teacher-Resources)*

**Download:** [PDF](downloads/Student-Handout-maze-3-01-start-room.pdf) · [ODT](downloads/Student-Handout-maze-3-01-start-room.odt)

---

## How to Use This Handout

This course studies a finished game, **Maze — Level 3**. Open it from the Welcome tab (**Try a sample game**). You do not build anything from scratch: you play, you look inside, you change something, and you test. Tick each box when it is done. Each part ends with a **You should know** line: if you cannot say it in your own words yet, read the part again or look at **Stuck?**.

## What You Will Learn

How a game gets ready before the first level: where the score and the lives get their starting values, where the music starts, and how a title screen can be made without writing a single drawing action.

![The start screen of Maze 3](images/handouts/maze_3_01_start_room/start_screen.png)

## Part 1: Play

- [ ] **1.** Press **F5**. Read the title screen, then press **Space**. Play level 1 for a minute and close the game window.
- [ ] **2.** Look at the **title bar** of the game window while you play: it shows `Score: 0 | Lives: 3`. Nothing in the game draws this text; the window does it for you.

## Part 2: Explore

### The splash screen is only a background

- [ ] **3.** In the resource tree, open **Rooms > room_start**. The room is 480×480 and holds a single object, `controller_start`, in its top-left corner.
- [ ] **4.** In the room's properties, next to **Backgrounds:**, click **Configure...**. The **Background Layers** window lists eight layers. Look at **Background 0**: it shows `background_tiles`, a small 32×32 brick, with **Tile H** and **Tile V** ticked, so it repeats over the whole room.
- [ ] **5.** Now **Background 1**: `background_start`, not tiled, at X 0 and Y 0. Open this picture from **Backgrounds** in the resource tree: it is the title text, and everything around the letters is **transparent**. That is why the bricks of layer 0 show through.

The whole title screen is two pictures stacked on top of each other. No object draws the text and no action runs to show it. A background is the easiest way to put fixed text or decoration in a room: you draw it once in a picture and the room shows it.

> **Done:** **You should know:** layer 0 is drawn first and layer 1 on top of it; a transparent part of a picture lets the layers underneath show.

### An object that is never seen

- [ ] **6.** Open the object `controller_start`. It has **no sprite** and **Visible** is not ticked. Nobody sees it in the game, yet it is in the room and it works: its events run all the same.

An object like this is called a **controller**. Its job is to run actions at the right moment, not to be looked at.

### The Create event: getting the game ready

![The events of controller_start](images/handouts/maze_3_01_start_room/events_controller_start_en.png)

- [ ] **7.** Select the **Create** event. It runs **once**, when the object appears, which here is when the game starts. Read its four actions in order:
  1. *Set Score* to 0: the game starts with no points.
  2. *Set Window Caption*: show the score and the lives in the title bar (that is the text you saw in step 2).
  3. *Set Lives* to 3: you have three cats.
  4. *Play Music* `sound_background`, with **Loop** ticked: the music starts and starts again each time it ends.
- [ ] **8.** Why here? The score, the lives and the music must be set **once per game**, before level 1. The start room is visited once at the start of every game, so its controller is the right place. The levels have their own controller, `controller_main`; it has no Create event, otherwise it would reset your score at every new level.

> **Done:** **You should know:** the Create event runs once, when its object appears; the start room is where the game's starting values are set.

### Space: leaving the start room

- [ ] **9.** Select the event **Keyboard (held)**, key **Space**. It has one action, *Next Room*. The rooms are played in the order of the resource tree, so the next room after `room_start` is `room1`.
- [ ] **10.** When you lose all your lives, or finish level 5, the game uses *Restart Game*. That goes back to the first room, `room_start`: its controller is created again, and the score goes back to 0 and the lives to 3.

> **Done:** **You should know:** *Next Room* follows the order of the rooms; *Restart Game* starts again from the first room, so the Create event runs again.

## Part 3: Modify

Make a copy of the project before you change it (**File > Save Project As...**), then make each change and test it with **F5**.

- [ ] **11.** In the Create event, open *Set Lives* and change 3 to **5**. Press F5 and Space: level 1 shows five cats at the bottom.
- [ ] **12.** In the room's **Background Layers**, move **Background 1** to X 32 and Y 32. Press F5: the title moves, the bricks stay.
- [ ] **13.** Untick **Visible** on **Background 0**. Press F5: what colour is behind the title now, and where does it come from? (Look at the room's **Background Color:**.)

## Stuck?

| What is wrong | Most likely cause | What to do |
|---|---|---|
| The game starts in level 1, without the title | `room_start` is not the first room in the resource tree | Drag `room_start` back to the top of **Rooms** |
| Space does nothing | The game window does not have the keyboard focus | Click once inside the game window |
| No music | The computer's sound is off, or the volume in *Play Music* is 0 | Check the sound; open *Play Music* |
| Changing the lives changes nothing | You changed *Set Lives* in a level's object, or did not save | Change it in `controller_start`'s Create event and press F5 |
| The title disappeared | **Visible** was unticked on Background 1 | Tick it again |


## Challenges

- **Try this (5 minutes):** start the game with a score of 100 and check it in the title bar.
- **Push further:** make your own title picture (a new background, mostly transparent) and choose it for Background 1.
- **Invent:** add a second start room with the rules of the game, between `room_start` and `room1`.

## Vocabulary

| Term | What it means |
|---|---|
| Controller | An invisible object that runs actions for the game |
| Create event | Runs once, when an object appears |
| Game variable | A value the whole game shares, such as the score and the lives |
| Background layer | One of a room's eight pictures behind (or in front of) the objects |
| Transparent | A part of a picture with no colour, through which you see what is behind |


## Check Yourself

Write your answers in the notes below.

1. Why does `controller_start` not need a sprite?
2. What would go wrong if *Set Score* to 0 were in an object present in every level?
3. The title screen has no drawing action. How is the text shown?

## My Notes

<br>

<br>

<br>

<br>

<br>

<br>

