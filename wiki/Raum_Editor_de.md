# Raum-Editor

> [English](Room-Editor) | [Français](Editeur_Salles_fr) | [Deutsch](Raum_Editor_de) | [Italiano](Editor_Stanze_it) | [Español](Editor_Salas_es) | [Português](Editor_Salas_pt) | [Slovenščina](Urejevalnik_Sob_sl) | [Українська](Redaktor_Kimnat_uk) | [Русский](Redaktor_Komnat_ru)

---

[Zurück zur Startseite](Home_de)

Räume sind die Level, Bildschirme oder Szenen Ihres Spiels. Der Raum-Editor
ermöglicht das Gestalten dieser Räume durch Platzieren von Objekten, Festlegen
von Hintergründen und Einstellen der Raum-Eigenschaften.

---

## Den Raum-Editor öffnen

1. Doppelklicken Sie auf einen vorhandenen Room im Ressourcenbaum, oder
2. Rechtsklick auf **Rooms** > **Room erstellen**

![Der Raum-Editor: eine Objektpalette links zur Auswahl, was platziert
werden soll, die Raumfläche in der Mitte mit einem gefüllten
Plattformer-Level (Raster-, Einrast- und Auswahlwerkzeuge in der
Symbolleiste darüber), und Raum-/Instanzeigenschaften plus eine
Miniaturvorschau rechts](images/room-editor.png)

---

## Raum-Eigenschaften

### Grundeigenschaften

Wählen Sie den Raum aus (oder klicken Sie auf eine leere Stelle darin), um seine Eigenschaften im Bereich **Eigenschaften** zu sehen:

| Eigenschaft | Beschreibung |
|-------------|--------------|
| **Name** | Eindeutiger Bezeichner (z. B. `room_level1`); umbenennen im Ressourcenbaum |
| **Breite** | Breite des Raums in Pixeln |
| **Höhe** | Höhe des Raums in Pixeln |
| **Hintergrundfarbe** | Farbe hinter allem anderen |
| **Hintergründe** | **Konfigurieren...** öffnet die Hintergrund-Ebenen (siehe unten) |
| **Ansichten aktivieren** | Schaltet die Kamera ein; **Konfigurieren...** öffnet die Ansichten (siehe unten) |
| **Instanzen** | Wie viele Instanzen der Raum enthält |

Zwei Einstellungen stehen nicht in diesem Bereich: Die **Spielgeschwindigkeit** gilt für alle
Räume (60 Schritte pro Sekunde, sofern das Projekt nichts anderes festlegt) und wird im
laufenden Spiel mit der Aktion **Raumgeschwindigkeit setzen** geändert; damit ein Raum seinen
Zustand behält, wenn man ihn verlässt, verwenden Sie die Aktion **Raum-Persistenz setzen**.

### Namenskonvention

Verwenden Sie das Präfix `room_` für Räume:
- `room_menu`
- `room_level1`
- `room_game_over`
- `room_credits`

---

## Oberfläche des Raum-Editors

### Werkzeugleiste
- **Speichern** - Den Raum speichern (Strg+S)
- **Rückgängig** / **Wiederherstellen** - Die letzte Änderung rückgängig machen oder wiederherstellen (Strg+Z / Strg+Y)
- **Kopieren**, **Ausschneiden**, **Einfügen**, **Duplizieren** - Wirken auf die ausgewählten Instanzen (Strg+C / X / V / D)
- **Raster** - Das Raster ein- oder ausblenden
- **Einrasten** - Platzierte und verschobene Instanzen am Raster ausrichten
- **Alle verschieben** - Alle Instanzen um einen X/Y-Versatz verschieben
- **Alle löschen** - Alle Instanzen aus dem Raum entfernen
- **Kachelpalette...** - Kacheln aus einem Kachelsatz malen (**+** öffnet eine weitere Palette)
- **Abtrennen** - Den Editor in einem eigenen Fenster öffnen

### Bereiche
- **Objekte** (links) - Die Objekte, die Sie platzieren können; eines anklicken, dann in den Raum klicken
- **Raum** (Mitte) - Der Raum selbst, in dem Sie Instanzen platzieren, auswählen und verschieben
- **Eigenschaften** (rechts) - Die Eigenschaften des Raums oder der ausgewählten Instanz

---

## Objekte platzieren

### Instanzen hinzufügen

1. Wählen Sie im Bereich **Objekte** ein Objekt aus
2. Klicken Sie in den Raum, um eine Instanz zu platzieren
3. Klicken und ziehen Sie, um mehrere Instanzen hintereinander zu malen

### Instanzen auswählen

- Klicken Sie auf eine Instanz, um sie auszuwählen (ein erneuter Klick auf einen Stapel von Instanzen wählt die nächste darunter)
- Halten Sie **Umschalt** gedrückt und klicken Sie, um eine Instanz zur Auswahl hinzuzufügen oder daraus zu entfernen
- Ziehen Sie auf einer leeren Stelle ein Rechteck auf, um alle Instanzen darin auszuwählen

### Instanzen verschieben

- Ziehen Sie die ausgewählten Instanzen mit der Maus
- Mit **Einrasten** landen sie auf dem Raster
- **Alle verschieben** verschiebt alle Instanzen des Raums auf einmal

### Instanzen löschen

- Instanzen auswählen und **Entf** drücken, oder
- Mit der rechten Maustaste auf eine Instanz klicken, um sie zu löschen (Ziehen mit gedrückter rechter Taste löscht alle überfahrenen Instanzen)
- **Alle löschen** entfernt alle

---

## Raster-Einstellungen

Das Raster ist 32 x 32 Pixel groß:

1. Klicken Sie in der Werkzeugleiste auf **Raster**, um es anzuzeigen
2. Klicken Sie auf **Einrasten**, damit platzierte oder verschobene Instanzen daran ausgerichtet werden

---

## Hintergründe

### Einen Hintergrund festlegen

1. Klicken Sie in den **Eigenschaften** des Raums neben **Hintergründe** auf **Konfigurieren...**
2. Wählen Sie eine Ebene (**Hintergrund 0** bis **Hintergrund 7**) und ein **Bild**
3. Stellen Sie die Anzeigeoptionen ein

### Hintergrund-Optionen

| Option | Beschreibung |
|--------|--------------|
| **Sichtbar** | Die Ebene ein- oder ausblenden |
| **Vordergrund** | Vor den Objekten zeichnen |
| **Bild** | Die anzuzeigende Hintergrund-Ressource |
| **Strecken** | Strecken, um den Raum zu füllen |
| **Kacheln H** | Horizontal wiederholen |
| **Kacheln V** | Vertikal wiederholen |
| **H-Geschwindigkeit** | Horizontale Scrollgeschwindigkeit (Parallaxe) |
| **V-Geschwindigkeit** | Vertikale Scrollgeschwindigkeit (Parallaxe) |

### Hintergrund-Ebenen

Ein Raum unterstützt bis zu **8 Hintergrund-Ebenen**, jede mit eigener
Scrollgeschwindigkeit für Parallaxe-Effekte. Beispiel:
- Ebene 0: Himmel (ganz hinten)
- Ebene 1: Berge (langsames Scrollen)
- Ebene 2: Bäume (mittleres Scrollen)
- Ebene 3: Boden (kein Scrollen)

---

## Ansichten (Kamera)

Ansichten bestimmen, welcher Teil des Raums auf dem Bildschirm sichtbar ist. Bis zu
**8 Ansichten** (Ansicht 0 bis Ansicht 7) lassen sich pro Raum einrichten — Ansicht 0 ist
standardmäßig sichtbar; aktivieren Sie weitere Ansichten für geteilten Bildschirm oder
Bild-im-Bild.

### Ansichten aktivieren

1. Kreuzen Sie in den Eigenschaften des Raums **Ansichten aktivieren** an
2. Klicken Sie darunter auf **Konfigurieren...** und richten Sie Ansicht 0 (die Hauptansicht) ein

### Ansicht-Eigenschaften

| Eigenschaft | Beschreibung |
|-------------|--------------|
| **Ansicht im Raum: X/Y** | Obere linke Ecke der Ansicht im Raum |
| **Ansicht im Raum: Breite/Höhe** | Größe des sichtbaren Bereichs |
| **Anzeige auf Bildschirm: X/Y** | Position auf dem Bildschirm |
| **Anzeige auf Bildschirm: Breite/Höhe** | Größe auf dem Bildschirm (kann strecken) |
| **Folgen** | Das Objekt, dem die Ansicht folgt |
| **H-Rand / V-Rand** | Totzone, bevor sich die Kamera bewegt |
| **H-Geschwindigkeit / V-Geschwindigkeit** | Wie schnell sich die Kamera bewegen darf (-1 = ohne Begrenzung) |

### Einem Objekt folgen

Damit die Kamera dem Spieler folgt:
1. Setzen Sie **Folgen** auf `obj_player`
2. Passen Sie **H-Rand** und **V-Rand** für sanftes Scrollen an

---

## Raum-Reihenfolge

Die Reihenfolge der Räume im Ressourcenbaum bestimmt:
1. Welcher Raum zuerst geladen wird (der oberste ist der Startraum)
2. Die Reihenfolge für die Aktionen **Nächster Raum** und **Vorheriger Raum**

### Raum-Reihenfolge ändern

- Ziehen Sie Räume im Ressourcenbaum an eine andere Stelle
- Oder klicken Sie mit der rechten Maustaste und wählen Sie **Nach oben verschieben** / **Nach unten verschieben**

---

## Instanz-Eigenschaften

Wenn Sie eine Instanz auswählen, können Sie ändern:

| Eigenschaft | Beschreibung |
|-------------|--------------|
| **Position (X, Y)** | Genaue Koordinaten |
| **Skalierung** | Größenfaktor |
| **Rotation** | Winkel in Grad |
| **Sichtbar** | Ob die Instanz gezeichnet wird |

---

## Tipps und bewährte Praktiken

### Organisation
- Benennen Sie Räume klar nach ihrem Zweck
- Machen Sie das Hauptmenü zum ersten Raum
- Verwenden Sie innerhalb eines Spiels einheitliche Raumgrößen

### Leistung
- Platzieren Sie nicht zu viele Instanzen in einem Raum
- Verwenden Sie Kacheln für die feste Level-Geometrie
- Zerstören Sie Instanzen außerhalb des Bildschirms, wenn möglich

### Level-Design
- Beginnen Sie mit einem groben Entwurf
- Testen Sie oft, während Sie bauen
- Lassen Sie dem Spieler Platz zum Bewegen
- Denken Sie an die Platzierung der Gegner und an den Schwierigkeitsgrad

---

## Beispiel: Aufbau eines Plattform-Levels

```
room_level1 (640 x 480)

Instanzen:
- obj_player bei (64, 400)
- obj_ground bei (0, 448), (32, 448), (64, 448)... (ganze Reihe)
- obj_platform bei (200, 350)
- obj_platform bei (350, 250)
- obj_coin bei (220, 320), (370, 220)
- obj_enemy bei (400, 416)
- obj_goal bei (600, 400)

Hintergrund:
- bg_sky (gekachelt, kein Scrollen)
- bg_clouds (horizontal gekachelt, Geschwindigkeit = 1)
```

---

## Nächste Schritte

- [[Objekt_Editor_de]] - Objekte erstellen, die in Räumen platziert werden
- [[Events_und_Aktionen_de]] - Ihren Levels Interaktivität verleihen
- [[Spiele_Exportieren_de]] - Ihr fertiges Spiel teilen
