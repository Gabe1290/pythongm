# PyGameMaker IDE

> **Select your language / Choisissez votre langue / Wählen Sie Ihre Sprache:**
>
> [English](Home) | [Français](Home_fr) | [Deutsch](Home_de) | [Italiano](Home_it) | [Español](Home_es) | [Português](Home_pt) | [Slovenščina](Home_sl) | [Українська](Home_uk) | [Русский](Home_ru)

---

**Eine visuelle Spielentwicklungsumgebung inspiriert von GameMaker 7.0**

PyGameMaker ist eine Open-Source-IDE, die die 2D-Spieleerstellung durch visuelle blockbasierte Programmierung (Google Blockly) und ein Ereignis-Aktions-System zugänglich macht. Erstellen Sie Spiele ohne tiefe Programmierkenntnisse und exportieren Sie sie dann nach Windows, Linux, HTML5 oder mobile Plattformen.

![Die PyGameMaker-IDE mit einem geöffneten Plattformer-Projekt — gefüllter Ressourcenbaum links, Eigenschaften-Panel rechts](images/ide-main-window.png)

---

## Wählen Sie Ihr Können

PyGameMaker verwendet **Voreinstellungen**, um zu steuern, welche Ereignisse und Aktionen verfügbar sind. Dies hilft Anfängern, sich auf wesentliche Funktionen zu konzentrieren, während erfahrene Benutzer auf das vollständige Toolset zugreifen können.

| Voreinstellung | Geeignet Für | Funktionen |
|----------------|--------------|------------|
| [**Anfänger**](Beginner-Preset_de) | Neu in der Spieleentwicklung | Grundlagen — Bewegung, Kollisionen, Punktzahl, Räume |
| [**Fortgeschritten**](Intermediate-Preset_de) | Einige Erfahrung | Ergänzt Leben, Gesundheit, Sound, Alarme, Zeichnen |
| **Experte (Vollständig)** | Erfahrene Benutzer | Alles — alle 37 Ereignisse und 109 Aktionen |

**Neue Benutzer:** Beginnen Sie mit der [Anfänger-Voreinstellung](Beginner-Preset_de), um die Grundlagen zu lernen, ohne überfordert zu werden.

Siehe den [Voreinstellungs-Leitfaden](Preset-Guide_de) für einen vollständigen Überblick über das Voreinstellungssystem.

---

## Funktionen auf einen Blick

| Funktion | Beschreibung |
|----------|--------------|
| **Visuelle Programmierung** | Drag-and-Drop-Codierung mit Google Blockly 12.x |
| **Ereignis-Aktions-System** | GameMaker 7.0 kompatible ereignisgesteuerte Logik |
| **Fähigkeitsbasierte Voreinstellungen** | Anfänger-, Fortgeschrittenen- und Experten-Funktionssets |
| **2.5D- / First-Person-Ansicht** | Optionales Raycast-Rendering im Doom/Wolfenstein-Stil — siehe [3D-Ansicht](3D-View_de) |
| **micro:bit-Simulator** | Ein simulierter BBC micro:bit in deinem Spiel — LED-Display, Tasten, Sensoren, Ton und Funk — siehe [micro:bit](Microbit_de) |
| **LAN-Multiplayer** | Ein Spiel im lokalen Netzwerk hosten oder ihm beitreten, geteilte Variablen und vernetzte Avatare — siehe [Netzwerk](Network_de) |
| **File-Exchange-Multiplayer** | Rundenbasierter Multiplayer über ein gemeinsames Laufwerk — funktioniert auch, wenn eine Schul-Firewall direkte Verbindungen blockiert, siehe [Multiplayer per Dateiaustausch](FileExchange_de) |
| **Multi-Plattform-Export** | Windows EXE, macOS-App, HTML5, Linux, Kivy (mobil/Desktop) |
| **Asset-Verwaltung** | Sprites, Sounds, Hintergründe, Schriften und Räume |
| **Mehrsprachige UI** | Englisch, Französisch, Deutsch, Italienisch, Spanisch, Portugiesisch, Slowenisch, Ukrainisch, Russisch |
| **Erweiterbar** | [Erweiterungs-](Extensions_de) und Plugin-System für benutzerdefinierte Aktionen und Renderer |

---

## Erste Schritte

### Systemanforderungen

- **Python** 3.10 oder höher
- **Betriebssystem:** Windows, Linux oder macOS

### Installation

1. Klonen Sie das Repository:
   ```bash
   git clone https://github.com/Gabe1290/pythongm.git
   cd pythongm
   ```

2. Erstellen Sie eine virtuelle Umgebung (empfohlen):
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/macOS
   # oder
   venv\Scripts\activate     # Windows
   ```

3. Installieren Sie die Abhängigkeiten:
   ```bash
   pip install -r requirements.txt
   ```

4. Starten Sie PyGameMaker:
   ```bash
   python main.py
   ```

---

## Grundkonzepte

### Objekte
Spielentitäten mit Sprites, Eigenschaften und Verhaltensweisen. Jedes Objekt kann mehrere Ereignisse mit zugehörigen Aktionen haben.

### Ereignisse
Auslöser, die Aktionen ausführen, wenn bestimmte Bedingungen eintreten:
- **Erstellen** - Wenn eine Instanz erstellt wird
- **Schritt** - Jeden Frame (typischerweise 60 FPS)
- **Zeichnen** - Benutzerdefinierte Renderphase
- **Zerstören** - Wenn eine Instanz zerstört wird
- **Keyboard** - Taste gedrückt, losgelassen oder gehalten
- **Maus** - Klicks, Bewegung, Betreten/Verlassen
- **Collision** - Wenn Instanzen sich berühren
- **Wecker** - Countdown-Timer (12 verfügbar)

Siehe die [Ereignis-Referenz](Event-Reference_de) für vollständige Dokumentation.

### Aktionen
Operationen, die ausgeführt werden, wenn Ereignisse ausgelöst werden. **109** eingebaute Aktionen für:
- Bewegung und Physik
- Zeichnen und Sprites
- Punktzahl, Leben und Gesundheit
- Sound und Musik
- Instanz- und Raumverwaltung
- 3D-Ansicht (First-Person-Raycast-Rendering)
- Netzwerk (LAN-Multiplayer)
- micro:bit (simulierte Platine: Anzeige, Tasten, Sensoren, Ton, Funk)

Siehe die [Vollständige Aktions-Referenz](Full-Action-Reference_de) für die vollständige, stets aktuelle Liste.

### Räume
Spiellevel, in denen Sie Objektinstanzen platzieren, Hintergründe festlegen und den Spielbereich definieren.

---

## Visuelle Programmierung mit Blockly

PyGameMaker integriert Google Blockly für visuelle Programmierung. Blöcke sind in Kategorien organisiert:

- **Ereignisse** - Create, Step, Draw, Keyboard, Mouse
- **Bewegung** - Geschwindigkeit, Richtung, Position, Gravitation
- **Timing** - Alarme und Verzögerungen
- **Zeichnen** - Formen, Text, Sprites
- **Punktzahl/Leben/Gesundheit** - Spielzustandsverfolgung
- **Instanz** - Objekte erstellen und zerstören
- **Raum** - Navigation und Verwaltung
- **Werte** - Variablen und Ausdrücke
- **Sound** - Audiowiedergabe
- **Ausgabe** - Debug und Anzeige

---

## Export-Optionen

### Windows EXE
Eigenständige Windows-Executables mit PyInstaller. Kein Python auf dem Zielrechner erforderlich.

### macOS-App
Native `.app`-Bundles für macOS über PyInstaller.

### HTML5
Einzeldatei-Webspiele, die in jedem modernen Browser laufen. Mit gzip komprimiert für schnelles Laden.

### Linux
Native Linux-Executables für Python 3.10+ Umgebungen.

### Kivy
Plattformübergreifende Apps für Mobil (iOS/Android) und Desktop über Buildozer.

Siehe [Spiele Exportieren](Spiele_Exportieren_de) für Details, und beachten Sie,
dass jede Aktion, die ein Ziel nicht reproduzieren kann, nach dem Export gemeldet
wird (niemals stillschweigend verworfen).

---

## Projektstruktur

```
projektname/
├── project.json      # Projektkonfiguration
├── backgrounds/      # Hintergrundbilder und Metadaten
├── data/             # Benutzerdefinierte Datendateien
├── fonts/            # Schriftdefinitionen
├── objects/          # Objektdefinitionen (JSON)
├── rooms/            # Raumlayouts (JSON)
├── scripts/          # Benutzerdefinierte Skripte
├── sounds/           # Audiodateien und Metadaten
├── sprites/          # Sprite-Bilder und Metadaten
└── thumbnails/       # Generierte Asset-Miniaturansichten
```

---

## Wiki-Inhalt

### Voreinstellungen & Referenz
- [Voreinstellungs-Leitfaden](Preset-Guide_de) - Überblick über das Voreinstellungssystem
- [Anfänger-Voreinstellung](Beginner-Preset_de) - Wesentliche Funktionen für neue Benutzer
- [Fortgeschrittenen-Voreinstellung](Intermediate-Preset_de) - Zusätzliche Funktionen
- [Ereignis-Referenz](Event-Reference_de) - Vollständige Ereignisdokumentation
- [Vollständige Aktions-Referenz](Full-Action-Reference_de) - Vollständige Aktionsdokumentation

### Erweiterte Funktionen
- [3D-Ansicht](3D-View_de) - First-Person-Rendering im Doom-Stil (Raycast)
- [Netzwerk](Network_de) - LAN-Multiplayer: hosten/beitreten, geteilte Variablen, vernetzte Avatare
- [micro:bit](Microbit_de) - Ein simulierter BBC micro:bit: LED-Display, Tasten, Sensoren, Ton, Funk
- [Multiplayer per Dateiaustausch](FileExchange_de) - Rundenbasierter Multiplayer über ein gemeinsames Laufwerk, firewall-freundlich
- [Erweiterungen](Extensions_de) - Zusätzliche Aktionen und Renderer (wie 3D-Ansicht, Netzwerk, File Exchange Multiplayer und micro:bit ausgeliefert werden)

### Anleitungen
- [Web-Editor](Web-Editor_de) - PyGameMaker im Webbrowser, nichts zu installieren (Stufen Junior und Anfänger): **[gabe1290.github.io/pythongm](https://gabe1290.github.io/pythongm/)**
- [Labyrinth 3, Level für Level](Course-maze-3_de) und [Labyrinth 3 mit Blockly](Course-maze-3-blockly_de) - Ein Kurs in sieben Lektionen über das Beispiel „Labyrinth — Level 3“ (die Lektionen gibt es auf Englisch und Französisch)
- [Junior-Edition: Schülerblatt](Junior-Student-Handout_de) und [Leitfaden für Lehrkräfte](Junior-Teacher-Guide_de) - Die vereinfachte Junior-Edition mit 8- bis 9-Jährigen verwenden
- [Junior-Lektion: Mein erstes Labyrinth](Junior-Maze-Lesson-Student_de) und [Lehrerhandbuch](Junior-Maze-Lesson-Teacher_de) - Eine 90-Minuten-Lektion, die mit einem als eine HTML-Datei exportierten Spiel endet
- [Junior-Lektion: Schatzlabyrinth](Junior-Treasure-Lesson-Student_de) und [Lehrerhandbuch](Junior-Treasure-Lesson-Teacher_de) - Eine zweite Labyrinth-Lektion von 90 Minuten: Türen, Schlüssel, Edelsteine und Bomben, als eine HTML-Datei exportiert
- [Objekt-Editor](Objekt_Editor_de) - Arbeiten mit Spielobjekten
- [Raum-Editor](Raum_Editor_de) - Level gestalten
- [Sprite-Editor](Sprite-Editor_de) - Sprites zeichnen und animieren
- [Code-Editor](Code-Editor_de) - Echtes Python für ein Objekt schreiben (und generieren)
- [Ereignisse und Aktionen](Events_und_Aktionen_de) - Spiellogik-Referenz
- [Visuelle Programmierung](Visuelle_Programmierung_de) - Blockly-Blöcke verwenden
- [Ressourcenverwaltung](Asset-Manager_de) - Nutzungsverfolgung, Papierkorb und ungenutzte/verwaiste Dateien finden
- [Spiele Exportieren](Spiele_Exportieren_de) - Für verschiedene Plattformen bauen
- [Tastenkürzel](Keyboard-Shortcuts_de) - Referenz der Editor-Tastenkürzel
- [Fehlerbehebung](Troubleshooting_de) - Häufige Probleme und wo man nachsieht
- [FAQ](FAQ_de) - Häufig gestellte Fragen

### Tutorials
- [**Tutorials**](Tutorials_de) - Alle Tutorials an einem Ort
- [Erste Schritte](Erste_Schritte_de) - Erste Schritte mit PyGameMaker
- [Ihr Erstes Spiel](Erstes_Spiel_de) - Tutorial-Durchgang
- [Pong Tutorial](Tutorial-Pong_de) - Erstellen Sie ein klassisches Zwei-Spieler Pong-Spiel
- [Breakout Tutorial](Tutorial-Breakout_de) - Erstellen Sie ein klassisches Breakout-Spiel
- [Sokoban Tutorial](Tutorial-Sokoban_de) - Erstellen Sie ein Kisten-Schiebe-Puzzlespiel
- [Labyrinth Tutorial](Tutorial-Maze_de) - Navigieren Sie durch Korridore zum Ausgang
- [Platformer Tutorial](Tutorial-Platformer_de) - Laufen, springen und Münzen sammeln
- [Mondlandung Tutorial](Tutorial-LunarLander_de) - Lande ein Raumschiff auf dem Mond
- [Einführung in die Spieleentwicklung](Getting-Started-Breakout_de) - Umfassendes Anfänger-Tutorial

### Wo finde ich...?

Die PyGameMaker-Dokumentation ist auf drei Bereiche verteilt, jeder passend für eine andere Art von Frage:

| Wenn Sie... möchten | Schauen Sie hier |
|---|---|
| Ein Konzept oder Feature vertiefen (Editoren, Ereignisse, Aktionen, Export) | **Dieses Wiki** |
| Einer geführten Klick-für-Klick-Lektion direkt in der App folgen | Das **Tutorials**-Panel in der IDE (`Hilfe > Tutorials`) — ein 9-Lektionen-Lehrplan vom ersten Projekt bis zu einem vollständigen Sieg/Niederlage-Spiel |
| Ein bestimmtes mitgeliefertes Beispielprojekt (`examples/`) verstehen | Die eigene **Anleitung** dieses Beispiels — klicken Sie auf **📖 Beispielanleitungen** im Willkommens-Tab; jedes Beispiel liefert eine speziell dafür geschriebene `README.md` (pro Sprache übersetzt) |

---

## Beitragen

Fehlerberichte, Funktionsanfragen und Pull Requests sind im
[Issue-Tracker](https://github.com/Gabe1290/pythongm/issues) willkommen.

---

## Lizenz

Der PyGameMaker-Quellcode ist unter der **MIT-Lizenz** lizenziert.  Diese Dokumentation ist unter **CC BY 4.0** lizenziert.

Gabriel Thullen, 2025-2026

---

## Links

- [GitHub Repository](https://github.com/Gabe1290/pythongm)
- [Issue-Tracker](https://github.com/Gabe1290/pythongm/issues)
- [Releases](https://github.com/Gabe1290/pythongm/releases)
