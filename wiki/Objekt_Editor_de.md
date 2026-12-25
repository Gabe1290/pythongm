# Objekt-Editor

> [English](Object-Editor) | [Français](Editeur_Objets_fr) | [Deutsch](Objekt_Editor_de) | [Italiano](Editor_Oggetti_it) | [Español](Editor_Objetos_es) | [Português](Editor_Objetos_pt) | [Slovenščina](Urejevalnik_Objektov_sl) | [Українська](Redaktor_Obiektiv_uk) | [Русский](Redaktor_Obektov_ru)

---

[Zurück zur Startseite](Home_de)

Objekte sind die Grundbausteine Ihres Spiels. Sie stehen für alles vom Spieler
über Gegner bis hin zu Sammelobjekten und UI-Elementen.

---

## Den Objekt-Editor öffnen

1. Doppelklicken Sie auf ein vorhandenes Objekt im Ressourcenbaum, oder
2. Rechtsklick auf **Objekte** > **➕ Neues … erstellen...** (der erste Menüeintrag)

![Der Objekt-Editor: links eine Ereignisliste (Erstellen, Schritt, mehrere
Kollisions-Ereignisse, Tastatur, Keine Leben mehr, Spielstart), rechts die
Objekteigenschaften (Sprite, Übergeordnet, Sichtbar/Persistent/Fest) und die
Tabs Ereignisliste / Blockly / Code-Editor, mit denen Sie wählen, wie Sie die
Aktionen jedes Ereignisses schreiben](images/object-editor.png)

---

## Objekt-Eigenschaften

### Grundeigenschaften

| Eigenschaft | Beschreibung |
|-------------|--------------|
| **Sprite** | Das Bild, das das Objekt zeigt |
| **Übergeordnet** | Ein Objekt, von dem dieses erbt (Ereignisse, auch Kollisionen) |
| **Tiefe** | Zeichenreihenfolge: eine niedrigere Tiefe wird weiter vorn gezeichnet |
| **Sichtbar** | Ob das Objekt gezeichnet wird (Standard: an) |
| **Persistent** | Das Objekt übersteht einen Raumwechsel |
| **Zerstört bleiben** | Einmal zerstört, kommt es nicht zurück, wenn der Raum neu startet |
| **Fest** | Feste Objekte blockieren die Bewegung |

Der **Name** des Objekts (z. B. `obj_player`) ist sein Name im Ressourcenbaum; benennen Sie
es dort um.

### Namenskonvention

Verwenden Sie das Präfix `obj_` für Objekte:
- `obj_player`
- `obj_enemy`
- `obj_coin`
- `obj_wall`

---

## Ereignisse

Ereignisse sind Auslöser, die Aktionen ausführen. Klicken Sie auf **+ Ereignis hinzufügen**, um eines hinzuzufügen.

### Häufige Ereignisse

| Ereignis | Wann es ausgelöst wird |
|----------|------------------------|
| **Erstellen** | Einmal, wenn eine Instanz erstellt wird |
| **Zerstören** | Wenn die Instanz zerstört wird |
| **Schritt** | In jedem Spielschritt (standardmäßig 60-mal pro Sekunde) |
| **Schrittbeginn** / **Schrittende** | Am Anfang / Ende jedes Schritts |
| **Zeichnen** | Während der Zeichenphase |
| **GUI zeichnen** | Über allem, ohne sich mit der Ansicht zu bewegen (für Punkte oder ein HUD) |
| **Wecker [0-11]** | Wenn ein Wecker null erreicht |

### Tastatur-Ereignisse

| Ereignis | Wann es ausgelöst wird |
|----------|------------------------|
| **Taste gedrückt** | Einmal, wenn eine Taste gedrückt wird |
| **Taste losgelassen** | Einmal, wenn eine Taste losgelassen wird |
| **Tastatur (gehalten)** | In jedem Schritt, solange eine Taste gehalten wird |
| **Tastatur <keine Taste>** | In jedem Schritt, solange keine Taste gedrückt ist |

### Maus-Ereignisse

Die Liste der Maus-Ereignisse ist auf Englisch:

| Ereignis | Wann es ausgelöst wird |
|----------|------------------------|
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

### Kollisions-Ereignisse

| Ereignis | Wann es ausgelöst wird |
|----------|------------------------|
| **Kollision mit …** [Objekt] | Wenn die Instanz beginnt, eine Instanz dieses Objekts zu berühren |

### Weitere Ereignisse

| Ereignis | Wann es ausgelöst wird |
|----------|------------------------|
| **Außerhalb des Raums** | Wenn die Instanz ganz außerhalb des Raums ist |
| **Raumgrenze berührt** | Wenn die Instanz den Rand des Raums überlappt |
| **Spielstart** | Einmal, wenn das Spiel beginnt |
| **Spielende** | Einmal, wenn das Spiel geschlossen wird |
| **Raumstart** | Beim Betreten eines Raums |
| **Raumende** | Beim Verlassen eines Raums |
| **Animationsende** | Wenn die Animation des Sprites ihr letztes Bild erreicht |
| **Keine Leben mehr** / **Keine Gesundheit mehr** | Wenn Leben / Gesundheit auf 0 fallen |

---

## Aktionen

Aktionen sind Operationen, die ausgeführt werden, wenn Ereignisse auslösen. Jedes Ereignis kann mehrere Aktionen haben, die nacheinander ablaufen.

### Bewegungs-Aktionen

- **Geschwindigkeit setzen** - Bewegungsgeschwindigkeit festlegen
- **Richtung setzen** - Bewegungsrichtung festlegen (0-360 Grad)
- **Horizontale Geschwindigkeit setzen** - Geschwindigkeit nach links/rechts festlegen
- **Vertikale Geschwindigkeit setzen** - Geschwindigkeit nach oben/unten festlegen
- **Zu Punkt bewegen** - Auf Koordinaten zubewegen
- **Zu Position springen** - Sofort an Koordinaten versetzen
- **Zur Startposition springen** - Zur Startposition zurückkehren
- **Zu zufälliger Position springen** - An eine zufällige Stelle versetzen

### Instanz-Aktionen

- **Instanz erstellen** - Ein neues Objekt erzeugen
- **Instanz zerstören** - Die aktuelle Instanz entfernen
- **Instanz ändern** - In einen anderen Objekttyp verwandeln

### Zeit-Aktionen

- **Wecker stellen** - Einen Countdown starten
- **Warten** - Die Ausführung kurz anhalten

### Zeichen-Aktionen

- **Sprite zeichnen** - Ein Sprite-Bild zeichnen
- **Text zeichnen** - Text auf dem Bildschirm anzeigen
- **Rechteck zeichnen** - Ein gefülltes oder umrandetes Rechteck zeichnen
- **Punkte zeichnen** - Die aktuellen Punkte anzeigen
- **Leben zeichnen** - Die verbleibenden Leben anzeigen
- **Gesundheitsbalken zeichnen** - Einen Gesundheitsbalken anzeigen

### Punkte, Leben und Gesundheit

- **Punkte setzen** - Den Punktestand ändern
- **Leben setzen** - Die Anzahl der Leben ändern
- **Gesundheit setzen** - Den Gesundheitswert ändern
- **Punkte testen** - Eine Bedingung zu den Punkten prüfen
- **Leben testen** - Eine Bedingung zu den Leben prüfen
- **Gesundheit testen** - Eine Bedingung zur Gesundheit prüfen

### Raum-Aktionen

- **Nächster Raum** - Zum nächsten Raum gehen
- **Vorheriger Raum** - Zum vorherigen Raum gehen
- **Raum neu starten** - Den aktuellen Raum zurücksetzen
- **Zu Raum gehen** - Zu einem bestimmten Raum springen

### Klang-Aktionen

- **Klang abspielen** - Einen Soundeffekt abspielen
- **Klang stoppen** - Einen laufenden Klang stoppen
- **Musik abspielen** - Hintergrundmusik abspielen
- **Musik stoppen** - Die Hintergrundmusik stoppen

### Variablen-Aktionen

- **Variable setzen** - Einer Variablen einen Wert zuweisen
- **Variable testen** - Eine Bedingung zu einer Variablen prüfen

---

## Visuelle Programmierung mit Blockly

Statt der Aktionsliste können Sie für visuelle Programmierung zum Tab **Blockly** wechseln:

1. Öffnen Sie ein Objekt
2. Klicken Sie auf den Tab **Blockly**
3. Ziehen Sie Blöcke aus der Werkzeugleiste, um Logik zu erstellen
4. Blöcke rasten ineinander ein und bilden vollständige Programme

Siehe [[Visuelle_Programmierung_de]] für weitere Details.

---

## Tipps und bewährte Vorgehensweisen

### Organisation
- Geben Sie Objekten aussagekräftige Namen
- Fassen Sie zusammengehörige Objekte mit ähnlichen Präfixen zusammen
- Verwenden Sie das Erstellen-Ereignis nur zur Initialisierung

### Leistung
- Vermeiden Sie aufwendige Berechnungen im Schritt-Ereignis
- Verwenden Sie Wecker, statt Schritte von Hand zu zählen
- Zerstören Sie Instanzen, die den Raum verlassen

### Fehlersuche
- Verwenden Sie die Aktion **Nachricht anzeigen**, um Werte anzuzeigen
- Prüfen Sie die Konsolenausgabe auf Fehler
- Testen Sie oft, während Sie bauen

---

## Beispiel: einfache Gegner-KI

```
Ereignis Erstellen:
  - Wecker[0] stellen = 60 (1 Sekunde bei 60 FPS)
  - Richtung setzen = random(360)
  - Geschwindigkeit setzen = 2

Ereignis Wecker[0]:
  - Richtung setzen = random(360)
  - Wecker[0] stellen = 60

Kollision mit obj_player:
  - Leben setzen relativ = -1
  - Instanz zerstören
```

---

## Nächste Schritte

- [[Raum_Editor_de]] - Platzieren Sie Objekte in Ihren Spielräumen
- [[Events_und_Aktionen_de]] - Vollständige Referenz aller Ereignisse und Aktionen
- [[Visuelle_Programmierung_de]] - Lernen Sie die Blockly-Blockprogrammierung
