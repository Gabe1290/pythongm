# Events und Aktionen

> [English](Events-and-Actions) | [Français](Evenements_Actions_fr) | [Deutsch](Events_und_Aktionen_de) | [Italiano](Eventi_e_Azioni_it) | [Español](Eventos_y_Acciones_es) | [Português](Eventos_e_Acoes_pt) | [Slovenščina](Dogodki_in_Akcije_sl) | [Українська](Podii_ta_Dii_uk) | [Русский](Sobytiya_i_Deystviya_ru)

---

> [Zurück zur Startseite](Home_de)

Dies ist eine vollständige Referenz aller Events und Aktionen, die in PyGameMaker verfügbar sind.

---

## Event-Referenz

Ereignisse sind Auslöser, die die Logik Ihres Spiels ausführen.

### Create-Event
**Wann:** Einmal, wenn eine Instanz erstellt wird
**Verwendung:** Initialisierung, Variablen festlegen, Timer starten

### Destroy-Event
**Wann:** Wenn die Instanz zerstört wird
**Verwendung:** Aufräumen, Effekte erzeugen, Punkte vergeben

### Step-Events

| Event | Wann |
|-----------|-------|
| **Schritt** | Bei jedem Frame (60-mal pro Sekunde) |
| **Schrittbeginn** | Vor den Kollisionsprüfungen |
| **Schrittende** | Nach allen anderen Events |

### Alarm-Events

| Event | Wann |
|-----------|-------|
| **Alarm[0-11]** | Wenn der Zähler 0 erreicht |

Verwenden Sie die Aktion `Set Alarm`, um einen Countdown zu starten. Alarmwerte sind in Frames (60 = 1 Sekunde bei 60 FPS).

### Tastatur-Events

| Event | Wann |
|-----------|-------|
| **Keyboard [Taste]** | Solange die Taste gehalten wird (wiederholt) |
| **Key Press [Taste]** | Einmal, wenn die Taste gedrückt wird |
| **Key Release [Taste]** | Einmal, wenn die Taste losgelassen wird |
| **No Key** | Wenn keine Taste gedrückt ist |

Verfügbare Tasten: Buchstaben (A-Z), Zahlen (0-9), Pfeiltasten, Leertaste, Enter, Umschalt, Strg, Alt, Funktionstasten (F1-F12)

### Maus-Events

| Event | Wann |
|-----------|-------|
| **Mouse <Left Button>** (Right, Middle) | Wenn diese Taste gedrückt wird, während der Zeiger über der Instanz ist |
| **Mouse <Left Released>** (Right, Middle) | Wenn diese Taste über der Instanz losgelassen wird |
| **Mouse <Left Down>** (Right) | In jedem Schritt, solange diese Taste über der Instanz gehalten wird |
| **Mouse <Left Double Click>** (Right) | Zwei Klicks auf die Instanz innerhalb einer halben Sekunde |
| **Mouse <Enter>** / **Mouse <Leave>** | Einmal, wenn der Zeiger auf die Instanz kommt / sie verlässt |
| **Mouse <Hover>** | In jedem Schritt, solange der Zeiger über der Instanz ist |
| **Mouse <Move>** | Wenn sich die Maus bewegt, irgendwo |
| **Mouse <Wheel Up>** / **Mouse <Wheel Down>** | Wenn sich das Mausrad dreht, irgendwo |
| **Mouse <Drag Start>** / **<Drag>** / **<Drag End>** | Ein Ziehen mit der linken Taste, das auf der Instanz beginnt: bei der ersten Bewegung, bei jeder Bewegung, beim Loslassen |
| **Global Mouse <Left Button>** (Right; auch **<Left Released>**, **<Right Released>**) | Dasselbe, aber irgendwo im Fenster |

„Über der Instanz" heißt über ihrem Sprite (ihrem Kollisionsrechteck; bei einem präzisen
Sprite über seinen sichtbaren Pixeln). Ein Objekt ohne Sprite ist nie unter dem Zeiger: Ein
Objekt, das auf einen Klick irgendwo reagieren soll -- ein Spielbrett, ein Menü --, verwendet
die Global-Ereignisse. Auf einem Touchscreen zählt eine Berührung als linke Taste. Im
Blockly-Editor sind die mit „(überall)" markierten Auswahlen des Mausblocks die
Global-Ereignisse.

### Kollisions-Events

| Event | Wann |
|-----------|-------|
| **Collision with [Objekt]** | Bei Berührung mit dem angegebenen Objekt |

Kollisionsprüfungen finden zwischen den Events Step und Draw statt.

### Sonstige Events

| Event | Wann |
|-----------|-------|
| **Außerhalb des Raums** | Die Instanz ist vollständig außerhalb des Rooms |
| **Raumgrenze berührt** | Die Instanz berührt den Rand des Rooms |
| **Spielstart** | Das Spiel startet (erster Room geladen) |
| **Spielende** | Das Spiel wird beendet |
| **Raumstart** | Beim Betreten eines Rooms |
| **Raumende** | Beim Verlassen eines Rooms |
| **Keine Leben mehr** | Die Leben erreichen 0 |
| **Keine Gesundheit mehr** | Die Gesundheit erreicht 0 |
| **Animationsende** | Die Sprite-Animation ist abgeschlossen |

### Draw-Events

| Event | Wann |
|-----------|-------|
| **Zeichnen** | Während der Renderphase |
| **GUI zeichnen** | Nach dem Zeichnen des Rooms (Bildschirmraum) |

Verwenden Sie Zeichnen-Ereignisse, um das Aussehen von Instanzen anzupassen oder Oberflächenelemente zu zeichnen.

---

## Aktions-Referenz

Aktionen sind Operationen, die ausgeführt werden, wenn ein Ereignis auslöst.

### Bewegungs-Aktionen

| Aktion | Beschreibung | Parameter |
|--------|-------------|------------|
| **Geschwindigkeit setzen** | Bewegungsgeschwindigkeit festlegen | Geschwindigkeit, relativ |
| **Richtung setzen** | Richtung festlegen | Richtung (0-360), relativ |
| **Horizontale Geschwindigkeit setzen** | hspeed festlegen | hspeed, relativ |
| **Vertikale Geschwindigkeit setzen** | vspeed festlegen | vspeed, relativ |
| **Schwerkraft setzen** | Schwerkraft festlegen | gravity, direction |
| **Reibung setzen** | Reibung festlegen | friction |
| **Zu Punkt bewegen** | Zu Koordinaten bewegen | x, y, Geschwindigkeit |
| **Losbewegen (Richtung)** | In eine Richtung bewegen | direction, Geschwindigkeit |
| **Zu Position springen** | Zu Koordinaten teleportieren | x, y, relativ |
| **Zur Startposition springen** | Zurück zur Erstellungsposition | - |
| **Zu zufälliger Position springen** | Teleportation an eine vollständig zufällige Position (beide Achsen; am Gitter ausrichtbar) | snap_h, snap_v |
| **Am Raumrand umbrechen** | An den Raumrändern auf die andere Seite wechseln | - |
| **Horizontal umkehren** | hspeed umkehren | - |
| **Vertikal umkehren** | vspeed umkehren | - |
| **Bis zum Kontakt bewegen** | Bewegen, bis etwas berührt wird | richtung, max. entfernung |
| **Abprallen** | Von soliden Objekten abprallen | precise |

### Instanz-Aktionen

| Aktion | Beschreibung | Parameter |
|--------|-------------|------------|
| **Instanz erstellen** | Neues Objekt erzeugen | object, x, y, relativ |
| **Bewegte Instanz erstellen** | Mit Geschwindigkeit erzeugen | object, x, y, speed, direction |
| **Zufällige Instanz erstellen** | Eines von mehreren Objekten zufällig erzeugen | x, y, objekt 1-4 |
| **Instanz zerstören** | Instanz entfernen | - |
| **An Position zerstören** | Instanzen an einem Punkt zerstören | x, y, objekt |
| **Instanz ändern** | In ein anderes Objekt verwandeln | object, perform_events |

### Zeitsteuerungs-Aktionen

| Aktion | Beschreibung | Parameter |
|--------|-------------|------------|
| **Wecker stellen** | Countdown starten | alarm_number, steps |
| **Warten** | Ausführung pausieren | Millisekunden |

### Score/Leben/Gesundheit-Aktionen

| Aktion | Beschreibung | Parameter |
|--------|-------------|------------|
| **Punkte setzen** | Score ändern | value, relativ |
| **Leben setzen** | Leben ändern | value, relativ |
| **Gesundheit setzen** | Gesundheit ändern | value, relativ |
| **Punkte zeichnen** | Score anzeigen | x, y, caption |
| **Leben zeichnen** | Leben als wiederholte Sprite-Bilder anzeigen | x, y, sprite, scale, tiled |
| **Gesundheitsbalken zeichnen** | Gesundheit als zweifarbigen Balken anzeigen | x1, y1, x2, y2, back_color, bar_color |

### Zeichen-Aktionen

| Aktion | Beschreibung | Parameter |
|--------|-------------|------------|
| **Sprite zeichnen** | Sprite zeichnen | sprite, x, y, subimage |
| **Text zeichnen** | Text anzeigen | x, y, text |
| **Rechteck zeichnen** | Rechteck zeichnen | x1, y1, x2, y2, filled |
| **Kreis zeichnen** | Kreis zeichnen | x, y, radius, filled |
| **Linie zeichnen** | Linie zeichnen | x1, y1, x2, y2 |
| **Pfeil zeichnen** | Einen Pfeil zeichnen | x1, y1, x2, y2 |
| **Zeichenfarbe festlegen** | Farbe für nachfolgende Text zeichnen/Rechteck zeichnen/etc. festlegen | color |
| **Farbe setzen** | Farbton und Transparenz eines Sprites festlegen (nicht die Zeichenfarbe oben) | color, alpha |
| **Zeichenschrift festlegen** | Schrift und Ausrichtung für den nächsten Textzeichenvorgang festlegen | font, halign, valign |

### Room-Aktionen

| Aktion | Beschreibung | Parameter |
|--------|-------------|------------|
| **Nächster Raum** | Zum nächsten Room gehen | transition |
| **Vorheriger Raum** | Zum vorherigen Room gehen | transition |
| **Raum neu starten** | Room zurücksetzen | - |
| **Zu Raum gehen** | Zu einem bestimmten Room springen | room, transition |
| **Wenn nächster Raum existiert** | Prüfen, ob ein nächster Room existiert | - |
| **Wenn vorheriger Raum existiert** | Prüfen, ob ein vorheriger Room existiert | - |

### Sound-Aktionen

| Aktion | Beschreibung | Parameter |
|--------|-------------|------------|
| **Klang abspielen** | Soundeffekt abspielen | sound, loop |
| **Klang stoppen** | Sound stoppen | sound |
| **Klangwiedergabe prüfen** | Prüfen, ob ein Sound abgespielt wird | sound |
| **Musik abspielen** | Hintergrundmusik abspielen | music, loop |
| **Musik stoppen** | Alle Musik stoppen | - |

### Variablen-Aktionen

| Aktion | Beschreibung | Parameter |
|--------|-------------|------------|
| **Variable setzen** | Wert zuweisen | variable, value, relativ |
| **Variable testen** | Wert prüfen | variable, value, operation |
| **Variable zeichnen** | Variable anzeigen | x, y, variable |

### Kontrollfluss-Aktionen

| Aktion | Beschreibung | Parameter |
|--------|-------------|------------|
| **Ausdruck testen** | Bedingungsprüfung (ein boolescher Python-Ausdruck) | expression |
| **Sonst** | Alternativer Zweig | - |
| **Block beginnen** | Aktionsgruppe beginnen | - |
| **Block beenden** | Aktionsgruppe beenden | - |
| **Wiederholen** | N-mal wiederholen | count |
| **Ereignis verlassen** | Aktuelles Event stoppen | - |

### Sonstige Aktionen

| Aktion | Beschreibung | Parameter |
|--------|-------------|------------|
| **Nachricht anzeigen** | Popup-Nachricht anzeigen | message |
| **Spielinfo anzeigen** | Das Spielinfo-Fenster anzeigen | - |
| **Spiel neu starten** | Spiel neu starten | - |
| **Spiel beenden** | Spiel schließen | - |

---

## Eingebaute Variablen

Diese Variablen sind für alle Instanzen verfügbar:

| Variable | Beschreibung |
|----------|-------------|
| `x` | Horizontale Position |
| `y` | Vertikale Position |
| `xstart` | Start-x-Position |
| `ystart` | Start-y-Position |
| `hspeed` | Horizontale Geschwindigkeit |
| `vspeed` | Vertikale Geschwindigkeit |
| `speed` | Sprite-Animationsrate (Bilder pro Sekunde) — **nicht** die Bewegungsgeschwindigkeit. Es gibt keine eingebaute Variable für die "Gesamtgeschwindigkeit"; berechnen Sie sie selbst aus `hspeed`/`vspeed`, z. B. `(hspeed**2 + vspeed**2)**0.5` |
| `direction` | Bewegungsrichtung (0-360) |
| `gravity` | Schwerkraft |
| `gravity_direction` | Richtung der Schwerkraft |
| `friction` | Bewegungsreibung |
| `image_index` | Aktuelles Animations-Frame |
| `image_speed` | Animationsgeschwindigkeit |
| `image_xscale` | Horizontale Skalierung |
| `image_yscale` | Vertikale Skalierung |
| `image_angle` | Rotationswinkel |
| `visible` | Ob gezeichnet wird |
| `solid` | Ob solide für Kollisionen |
| `depth` | Zeichentiefe |
| `sprite_index` | Aktuelles Sprite |
| `alarm[0-11]` | Alarm-Timer |

### Globale Variablen

| Variable | Beschreibung |
|----------|-------------|
| `score` | Spielstand |
| `lives` | Leben des Spielers |
| `health` | Gesundheit des Spielers (0-100) |
| `room` | Aktueller Room |
| `room_width` | Breite des aktuellen Rooms |
| `room_height` | Höhe des aktuellen Rooms |
| `mouse_x` | X-Position der Maus |
| `mouse_y` | Y-Position der Maus |

---

## Nächste Schritte

- [[Visuelle_Programmierung_de]] - Verwenden Sie Blockly-Blöcke für dieselbe Logik
- [[Objekt_Editor_de]] - Wenden Sie Events und Aktionen auf Objekte an
- [[Erstes_Spiel_de]] - Sehen Sie Events in Aktion
