# Exporting Games

> [English](Exporting-Games) | [Français](Exportation_fr) | [Deutsch](Spiele_Exportieren_de) | [Italiano](Esportare_Giochi_it) | [Español](Exportar_Juegos_es) | [Português](Exportar_Jogos_pt) | [Slovenščina](Izvoz_Iger_sl) | [Українська](Eksport_Ihor_uk) | [Русский](Eksport_Igr_ru)

---

> [Back to Home](Home)

PyGameMaker can export your game to multiple platforms. This guide covers each export option and how to use them.

---

## Export Overview

| Platform | Format | Requirements |
|----------|--------|--------------|
| **Windows** | .exe | PyInstaller |
| **macOS** | .app | PyInstaller (on a Mac) |
| **HTML5** | .html | Modern browser |
| **Linux** | Binary | PyInstaller, Python 3.10+ |
| **Kivy / Android** | Source / .apk | Buildozer |
| **Project (.zip)** | .zip | — (share the editable project) |

> **Nothing is dropped silently.** If your game uses an action a target can't
> reproduce (for example a few actions aren't supported by the Kivy/Android
> export), the export still succeeds but tells you exactly which actions were
> **skipped** so you can adjust. If your project uses a disabled
> [extension](Extensions) (e.g. the 3D View), the IDE warns you on load.

---

## Windows EXE Export

Create a standalone Windows executable that runs without Python installed.

### How to Export

1. Open **File → Export Project…** (Ctrl+E) and choose **Windows**
2. Choose an output folder
3. Wait for the build process to complete
4. Find the .exe file in the output folder

### What's Created

```
output_folder/
├── MyGame.exe        # Main executable
├── _internal/        # Required libraries
└── assets/          # Game resources
```

### Requirements

- PyInstaller (installed via `pip install pyinstaller`)
- Windows OS for building (cross-compilation not supported)

### Distribution

To share your game:
1. Zip the entire output folder
2. Distribute the zip file
3. Users extract and run the .exe

### Troubleshooting

**Missing DLLs:** Make sure all dependencies are included. Check the PyInstaller output for warnings.

**Antivirus flags:** Some antivirus programs flag PyInstaller executables. This is a false positive. You may need to sign your executable.

**Large file size:** The _internal folder contains Python and all libraries. Consider using `--onefile` mode for a single larger executable.

---

## macOS App Export

Create a native macOS `.app` bundle with PyInstaller.

### How to Export

1. Open **File → Export Project…** (Ctrl+E) and choose **macOS**
2. Choose an output folder
3. Wait for the build to complete
4. Find `MyGame.app` in the output folder

### Requirements

- A **Mac** to build on (cross-compilation from Windows/Linux is not supported)
- PyInstaller and Kivy installed in the build Python

### Distribution

Zip the `.app` bundle to share it. Unsigned apps trigger Gatekeeper on other
Macs — users right-click → **Open** the first time, or you sign/notarize the app
with an Apple Developer account.

---

## HTML5 Export

Create a single HTML file that runs in web browsers.

### How to Export

1. Go to **File → Export as HTML5…**
2. If the game uses Python code, choose whether to put the Python runtime in the file
   (about 14 MB more, but the game then works offline)
3. Choose where to save the `.html` file

### What's Created

```
output_folder/
└── MyGame.html       # Single-file game
```

### Features

- Runs in any modern browser (Chrome, Firefox, Edge, Safari)
- No installation required
- Compressed with gzip for fast loading
- Mobile-friendly with touch controls

### Hosting Your Game

Upload the HTML file to:
- Your own web server
- GitHub Pages (free)
- itch.io (game-focused hosting)
- Any static file hosting

### Browser Compatibility

| Browser | Support |
|---------|---------|
| Chrome 80+ | Full |
| Firefox 75+ | Full |
| Edge 80+ | Full |
| Safari 13+ | Full |
| Mobile Chrome | Full |
| Mobile Safari | Full |

### Limitations

- Some features may not work (file system access, etc.)
- Audio may require user interaction to start
- Performance depends on device/browser

---

## Linux Export

Create a native Linux executable.

### How to Export

1. Open **File → Export Project…** (Ctrl+E) and choose **Linux**
2. Choose an output folder
3. Wait for the build process

### Requirements

- Linux OS for building
- Python 3.10+
- PyInstaller

### Distribution

```bash
# Make the file executable
chmod +x MyGame

# Run the game
./MyGame
```

Distribute as a .tar.gz archive:
```bash
tar -czvf MyGame-linux.tar.gz MyGame/
```

---

## Kivy Export (Mobile)

Create mobile apps for iOS and Android using the Kivy framework.

### How to Export

1. Go to **File → Export to Kivy…**
2. Choose output folder
3. Configure mobile settings
4. Export the Kivy project

### Building for Android

The exported Kivy project uses Buildozer to create APKs:

```bash
cd exported_project
pip install buildozer
buildozer init
buildozer android debug
```

### Building for iOS

Requires a Mac with Xcode:

```bash
cd exported_project
pip install kivy-ios
toolchain build python3 kivy
toolchain create MyGame ~/ios_project
```

### Mobile Considerations

- Touch controls are automatically mapped
- Screen scaling is handled automatically
- Test on multiple screen sizes
- Optimize asset sizes for mobile

### Differences from Test Game

The Kivy export places, draws and collides sprites as Test Game does, origins and room-editor
scale included (checked step by step against the desktop engine). Known differences:

- An instance's **rotation** is not drawn (Test Game's collisions ignore it too).
- A falling instance can come to rest about 1.5 pixels higher than in Test Game.
- **Intersect Boundary** never runs (Test Game does not run it either).

---

## Project Export (.zip)

To share the **editable project** itself (not a built game), use **File → Export as Zip...**,
or choose the project `.zip` in **File → Export Project...** (Ctrl+E). Someone else can open the
archive in PyGameMaker. Good for working together, backups, or handing in schoolwork.

---

## Export Options

The **File → Export Project...** dialog has two check boxes under **Export Options**:

| Option | Effect |
|--------|--------|
| **Optimize for Release** | Desktop builds (Windows, Linux, macOS): compress the program with UPX if it is installed |
| **Include Debug Info** | Desktop builds: keep a console window, so error messages are visible. Android: keep the build folder |

---

## Pre-Export Checklist

Before exporting, verify:

- [ ] All assets are included in the project
- [ ] Game runs correctly in the IDE
- [ ] No debug messages or test code
- [ ] Room order is correct (starting room first)
- [ ] Audio files are in supported formats
- [ ] Sprites are optimized for file size

---

## Optimizing File Size

### Sprites
- Use appropriate dimensions (not oversized)
- Compress PNG files
- Consider JPEG for non-transparent images

### Audio
- Use OGG/MP3 for music (not WAV)
- Keep sound effects short
- Lower sample rates for simple sounds

### General
- Remove unused assets
- Minimize room sizes
- Test on target platforms

---

## Testing Exports

Always test your exported game:

1. **Windows:** Test on a clean PC without Python
2. **HTML5:** Test in multiple browsers
3. **Linux:** Test on different distros if possible
4. **Mobile:** Test on real devices, not just emulators

---

## Distribution Platforms

### itch.io
- Free hosting for indie games
- Supports HTML5, Windows, Linux, Mac
- Built-in payment system

### Steam
- Requires Steamworks SDK integration
- Use PyInstaller with Steam API
- Paid publishing fee

### Google Play (Android)
- Requires developer account ($25)
- Build signed APK with Buildozer
- Follow content guidelines

### App Store (iOS)
- Requires Apple Developer account ($99/year)
- Build with kivy-ios
- Submit through App Store Connect

---

## Next Steps

- [[Getting-Started]] - Review the basics
- [[Troubleshooting]] - Missing-dependency errors and other export problems
- [[FAQ]] - Common export questions
- [GitHub Issues](https://github.com/Gabe1290/pythongm/issues) - Report export problems
