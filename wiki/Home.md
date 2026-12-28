# PyGameMaker IDE

> **Select your language / Choisissez votre langue / Wählen Sie Ihre Sprache:**
>
> [English](Home) | [Français](Home_fr) | [Deutsch](Home_de) | [Italiano](Home_it) | [Español](Home_es) | [Português](Home_pt) | [Slovenščina](Home_sl) | [Українська](Home_uk) | [Русский](Home_ru)

---

**A visual game development environment inspired by GameMaker 7.0**

PyGameMaker is an open-source IDE that makes 2D game creation accessible through visual block-based programming (Google Blockly) and an event-action system. Create games without deep programming knowledge, then export them to Windows, Linux, HTML5, or mobile platforms.

![The PyGameMaker IDE with a platformer project open — populated asset tree on the left, properties panel on the right](images/ide-main-window.png)

---

## Choose Your Skill Level

PyGameMaker uses **presets** to control which events and actions are available. This helps beginners focus on essential features while allowing experienced users to access the full toolset.

| Preset | Best For | Features |
|--------|----------|----------|
| [**Beginner**](Beginner-Preset) | New to game development | Essentials — movement, collisions, score, rooms |
| [**Intermediate**](Intermediate-Preset) | Some experience | Adds lives, health, sound, alarms, drawing |
| **Advanced (Full)** | Experienced users | Everything — all 37 events and 186 actions |

**New users:** Start with the [Beginner Preset](Beginner-Preset) to learn the fundamentals without being overwhelmed.

See the [Preset Guide](Preset-Guide) for a complete overview of the preset system.

---

## Features at a Glance

| Feature | Description |
|---------|-------------|
| **Visual Programming** | Drag-and-drop coding with Google Blockly 12.x |
| **Event-Action System** | GameMaker 7.0 compatible event-driven logic |
| **Skill-Based Presets** | Beginner, Intermediate, and Advanced feature sets |
| **2.5D / First-Person View** | Optional Doom/Wolfenstein-style raycast rendering — see [3D View](3D-View) |
| **micro:bit Simulator** | A simulated BBC micro:bit in your game — LED display, buttons, sensors, sound and radio — see [micro:bit](Microbit) |
| **LAN Multiplayer** | Host/join a game over the local network, shared variables and networked avatars — see [Network](Network) |
| **File Exchange Multiplayer** | Turn-based multiplayer through a shared drive — works even when a school firewall blocks direct connections, see [File Exchange Multiplayer](FileExchange) |
| **Multi-Platform Export** | Windows EXE, macOS app, HTML5, Linux, Kivy (mobile/desktop) |
| **Asset Management** | Sprites, sounds, backgrounds, fonts, and rooms |
| **Multi-Language UI** | English, French, German, Italian, Spanish, Portuguese, Slovenian, Ukrainian, Russian |
| **Extensible** | [Extension](Extensions) + plugin system for custom actions and renderers |

---

## Getting Started

### System Requirements

- **Python** 3.10 or higher
- **Operating System:** Windows, Linux, or macOS

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/Gabe1290/pythongm.git
   cd pythongm
   ```

2. Create a virtual environment (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/macOS
   # or
   venv\Scripts\activate     # Windows
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run PyGameMaker:
   ```bash
   python main.py
   ```

---

## Core Concepts

### Objects
Game entities with sprites, properties, and behaviors. Each object can have multiple events with associated actions.

### Events
Triggers that execute actions when specific conditions occur:
- **Create** - When an instance is created
- **Step** - Every frame (typically 60 FPS)
- **Draw** - Custom rendering phase
- **Destroy** - When an instance is destroyed
- **Keyboard** - Key press, release, or held
- **Mouse** - Clicks, movement, enter/leave
- **Collision** - When instances touch
- **Alarm** - Countdown timers (12 available)

See the [Event Reference](Event-Reference) for complete documentation.

### Actions
Operations performed when events trigger. **189** built-in actions for:
- Movement and physics
- Drawing and sprites
- Score, lives, and health
- Sound and music
- Instance and room management
- 3D View (first-person raycast rendering)
- Network (LAN multiplayer)
- micro:bit (simulated board: display, buttons, sensors, sound, radio)

See the [Full Action Reference](Full-Action-Reference) for the complete, always-current list.

### Rooms
Game levels where you place object instances, set backgrounds, and define the play area.

---

## Visual Programming with Blockly

PyGameMaker integrates Google Blockly for visual programming. Blocks are organized into categories:

- **Events** - Create, Step, Draw, Keyboard, Mouse
- **Movement** - Speed, direction, position, gravity
- **Timing** - Alarms and delays
- **Drawing** - Shapes, text, sprites
- **Score/Lives/Health** - Game state tracking
- **Instance** - Create and destroy objects
- **Room** - Navigation and management
- **Values** - Variables and expressions
- **Sound** - Audio playback
- **Output** - Debug and display

---

## Export Options

### Windows EXE
Standalone Windows executables using PyInstaller. No Python required on the target machine.

### macOS App
Native macOS `.app` bundles via PyInstaller.

### HTML5
Single-file web games that run in any modern browser. Compressed with gzip for fast loading.

### Linux
Native Linux executables for Python 3.10+ environments.

### Kivy
Cross-platform apps for mobile (iOS/Android) and desktop via Buildozer.

See [Exporting Games](Exporting-Games) for details, and note that any action a
target can't reproduce is reported after the export (never silently dropped).

---

## Project Structure

```
project_name/
├── project.json      # Project configuration
├── backgrounds/      # Background images and metadata
├── data/             # Custom data files
├── fonts/            # Font definitions
├── objects/          # Object definitions (JSON)
├── rooms/            # Room layouts (JSON)
├── scripts/          # Custom scripts
├── sounds/           # Audio files and metadata
├── sprites/          # Sprite images and metadata
└── thumbnails/       # Generated asset thumbnails
```

---

## Wiki Contents

### Presets & Reference
- [Preset Guide](Preset-Guide) - Overview of the preset system
- [Beginner Preset](Beginner-Preset) - Essential features for new users
- [Intermediate Preset](Intermediate-Preset) - Additional features for growing skills
- [Event Reference](Event-Reference) - Complete event documentation
- [Full Action Reference](Full-Action-Reference) - Complete action documentation

### Advanced Features
- [3D View](3D-View) - Doom-style first-person (raycast) rendering
- [Network](Network) - LAN multiplayer: host/join, shared variables, networked avatars
- [micro:bit](Microbit) - A simulated BBC micro:bit: LED display, buttons, sensors, sound, radio
- [File Exchange Multiplayer](FileExchange) - Turn-based multiplayer through a shared drive, firewall-friendly
- [Extensions](Extensions) - Add-on actions and renderers (how 3D View, Network, File Exchange Multiplayer and micro:bit ship)

### Guides
- [Web Editor](Web-Editor) - PyGameMaker in a web browser, nothing to install (junior and beginner): **[gabe1290.github.io/pythongm](https://gabe1290.github.io/pythongm/)**
- [Object-Editor](Object-Editor) - Working with game objects
- [Room-Editor](Room-Editor) - Designing levels
- [Sprite-Editor](Sprite-Editor) - Drawing and animating sprites
- [Code-Editor](Code-Editor) - Writing (and generating) real Python for an object
- [Events-and-Actions](Events-and-Actions) - Game logic reference
- [Visual-Programming](Visual-Programming) - Using Blockly blocks
- [Asset-Manager](Asset-Manager) - Usage tracking, Trash, and finding unused/orphaned files
- [Exporting-Games](Exporting-Games) - Build for different platforms
- [Keyboard-Shortcuts](Keyboard-Shortcuts) - Editor shortcuts reference
- [Troubleshooting](Troubleshooting) - Common problems and where to look
- [FAQ](FAQ) - Frequently asked questions

### Tutorials
- [**Tutorials**](Tutorials) - All tutorials in one place
- [Getting-Started](Getting-Started) - First steps with PyGameMaker
- [Creating-Your-First-Game](Creating-Your-First-Game) - Tutorial walkthrough
- [Tutorial: Pong Game](Tutorial-Pong) - Create a classic two-player Pong game
- [Tutorial: Breakout Game](Tutorial-Breakout) - Create a classic brick breaker game
- [Tutorial: Sokoban Game](Tutorial-Sokoban) - Create a box-pushing puzzle game
- [Tutorial: Maze Game](Tutorial-Maze) - Navigate corridors, collect coins, reach the exit
- [Tutorial: Platformer Game](Tutorial-Platformer) - Run, jump, and collect coins
- [Tutorial: Lunar Lander Game](Tutorial-LunarLander) - Land a spacecraft using thrust and fuel management
- [Introduction to Game Creation](Getting-Started-Breakout) - Comprehensive beginner tutorial
- [Teacher Resources](Teacher-Resources) - Student handouts, worksheets and teacher guides for the in-app tutorials
- [Junior Edition: Student Handout](Junior-Student-Handout) and [Teacher Guide](Junior-Teacher-Guide) - Using the simplified Junior edition with 8-9 year olds
- [Junior lesson: My First Maze](Junior-Maze-Lesson-Student) and [Teacher Guide](Junior-Maze-Lesson-Teacher) - A 90-minute lesson that ends with a game exported as one HTML file
- [Junior lesson: Treasure Maze](Junior-Treasure-Lesson-Student) and [Teacher Guide](Junior-Treasure-Lesson-Teacher) - A second 90-minute maze lesson: doors, keys, gems and bombs, exported as one HTML file

### Where do I find...?

PyGameMaker's documentation is split across three places, each suited to a
different kind of question:

| If you want to... | Look here |
|---|---|
| Learn a concept or feature in depth (editors, events, actions, exporting) | **This wiki** |
| Follow a guided, click-by-click lesson inside the app | The **Tutorials** panel in the IDE (`Help > Tutorials`) — a 9-lesson curriculum from first project to a complete win/lose game |
| Understand a specific sample project (`examples/`) that ships with PyGameMaker | That sample's own **guide** — click **📖 Sample guides** on the Welcome tab; each sample ships a `README.md` (translated per-language) written specifically for it |

---

## Contributing

Bug reports, feature requests, and pull requests are welcome on the
[issue tracker](https://github.com/Gabe1290/pythongm/issues).

---

## License

The PyGameMaker source code is licensed under the **MIT License**.  This documentation is licensed under **CC BY 4.0**.

Gabriel Thullen, 2025-2026

---

## Links

- [GitHub Repository](https://github.com/Gabe1290/pythongm)
- [Issue Tracker](https://github.com/Gabe1290/pythongm/issues)
- [Releases](https://github.com/Gabe1290/pythongm/releases)
