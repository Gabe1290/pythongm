# Mein erstes Labyrinth (Junior-Edition): Lehrerhandbuch

*[Startseite](Home_de) | [Lehrmaterial](Teacher-Resources) (englisch)*

**Herunterladen:** [Startprojekt](downloads/Junior-Maze-Starter.zip) · [Fertiges Projekt](downloads/Junior-Maze-Finished.zip)

---

## Auf einen Blick

| | |
|---|---|
| Alter | 8 bis 9 Jahre, mit der **Junior**-Edition von PyGameMaker |
| Zeit | 90 Minuten |
| Die Schülerinnen und Schüler bauen | Ein Labyrinth auf einem Bildschirm: einen Helden und ein Ziel zeichnen, den Helden mit den Pfeiltasten bewegen, an Wänden anhalten, am Ziel gewinnen, als eine einzige `.html`-Datei exportieren |
| Benötigt | PyGameMaker im Junior-Modus, das Startprojekt, einen Webbrowser. Zum Spielen dieses Spiels ist **kein** Internet nötig |
| Schülerblatt | Junior-Labyrinth: Schülerblatt (eines pro Schülerin oder Schüler) |

Die ganze Lektion verwendet nur Blöcke, die es in der Junior-Werkzeugleiste gibt. Das
fertige Spiel wurde zur Kontrolle in der echten Spiel-Engine ausgeführt, exportiert und in
einem Browser gespielt.

## Vor der Stunde (15 Minuten, einmal)

1. **Schalten Sie den Junior-Modus** auf jedem Computer ein: Werkzeuge > Einstellungen >
   Allgemein > IDE-Edition > Junior, dann die IDE neu starten.
2. **Kopieren Sie das Startprojekt** (`Junior-Maze-Starter.zip`, von der Wiki-Seite oder
   aus `wiki/downloads/`) und entpacken Sie es, sodass jedes Kind einen Ordner namens
   **My Maze** hat.
3. **Probieren Sie die Lektion einmal selbst aus.** Die fertige Fassung zum Vergleichen
   liegt in `Junior-Maze-Finished.zip`.
4. **Entscheiden Sie, wie das Spiel auf ein Handy kommt** (siehe „Auf dem Handy spielen“
   unten). Tun Sie das vor der Stunde, nicht danach.
5. Drucken Sie das Schülerblatt aus oder zeigen Sie es auf einem zweiten Bildschirm.

> INFO: Wurde auf einem Computer in den Einstellungen einmal ein anderes Design oder eine
> andere Schrift gewählt, gilt die größere Schrift von Junior nicht. Setzen Sie beides
> dort zurück.

## Was das Startprojekt enthält

Ein braunes Wandbild (`spr_wall`), ein Wandobjekt mit **Fest** (`obj_wall`) und einen leeren
Raum von 640 mal 416 Pixeln (`room0`), dessen Rand schon gebaut ist. Die Kinder zeichnen
ihren eigenen Helden und ihr eigenes Ziel und machen den Rest. Der Raum hat ein
32-Pixel-Raster, und das Einrasten am Raster ist eingeschaltet.

**Fenstergröße.** Das Spielfenster ist genau so groß wie der Raum, der hier mit Absicht
klein ist (640 mal 416 Pixel, 20 mal 13 Felder), damit das ganze Labyrinth in einer Stunde
gebaut und überprüft werden kann. Wenn ein Kind eine größere Spielfläche möchte, ziehen Sie
den Raum nicht größer (die Randwände blieben am neuen Rand offen); verweisen Sie auf die
nächste Lektion, „Schatzlabyrinth“, deren Startraum 960 mal 640 Pixel groß ist.

## Stundenplan (90 Minuten)

| Zeit | Teil | Was passiert | Wenn Sie in Verzug sind |
|---|---|---|---|
| 0-10 | Einstieg | Das fertige Spiel zeigen (spielen, am besten auf einem Handy). Fragen: Was braucht es? Einen Helden, Wände, ein Ziel | Das Gespräch auslassen |
| 10-15 | 1. Öffnen | Das Startprojekt öffnen, F5 drücken | |
| 15-30 | 2. Sprites | Zweimal Sprite erstellen (Held, Ziel) | Die Bilder aus dem fertigen Projekt geben |
| 30-50 | 3. Held | Objekt erstellen, sechs Blockly-Zeilen | Die erste Zeile an der Tafel zeigen, dann übertragen die Kinder sie |
| 50-60 | 4. Ziel | Ein Objekt, zwei Blöcke | |
| 60-80 | 5. Labyrinth | Wände malen, Held und Ziel platzieren, testen | Ein fertiges Labyrinth geben: den Raum aus dem fertigen Projekt öffnen |
| 80-88 | 6. Export | Als HTML5 exportieren, im Browser öffnen | Den Export als Vorführung für die Klasse machen |
| 88-90 | Abschluss | Tauschen und spielen; die Fragen „Denk darüber nach“ | |

Die Teile 2 bis 4 sind für alle gleich. In Teil 5 zeigen die Kinder ihre Kreativität,
schützen Sie also diese Zeit.

## Ablauf und häufige Probleme

**Teil 2, Zeichnen.** Sprite erstellen öffnet ein leeres Bild von 32 mal 32 Pixeln im
Sprite-Editor. Erinnern Sie die Kinder daran, im Editor auf Speichern zu klicken. Ein
Sprite-Name, den es schon gibt, führt zur Meldung „Name bereits vergeben“, statt etwas zu
überschreiben.

**Teil 3, der Held.** Sechs Ereignisse: vier gehaltene Pfeiltasten, Keine Taste und eine
Kollision mit `obj_wall`. Die Zeilen lassen sich kopieren: Die Kinder nehmen Rechtsklick >
Kopieren und ändern Taste und Zahl.

- Ohne **Keine Taste** hält der Held nie an.
- Ohne die **Kollisionszeile** läuft der Held direkt durch die Wände: Dass die Wand Fest ist,
  hält ihn allein nicht auf (geprüft: Er hat den Raum verlassen). Die Kollisionszeile mit
  **Bewegung stoppen** macht die Wand erst zur Wand.
- Eine Geschwindigkeit von 4 bewegt den Helden um 4 Pixel pro Schritt, 60 Schritte pro
  Sekunde.

**Teil 4, das Ziel.** Das Zielobjekt enthält die Gewinnlogik: *bei Kollision mit obj_hero:
Zeige Nachricht, dann Raum neu starten*. Die Nachricht kann alles sagen, und Satzzeichen
sind kein Problem.

**Teil 5, das Labyrinth.**

- **Zwei Felder breit.** Das ist die wichtigste Regel. Der Held hält dort an, wo eine Taste
  losgelassen wird, nicht auf dem Raster. In einem Weg von einem Feld Breite kann er ein
  paar Pixel versetzt landen und festklemmen. Jeder Gang im Referenzlabyrinth ist zwei
  Felder breit, und ein Test spielt es mit einem Helden, der bis zu 24 Pixel neben dem
  Raster steht, und erreicht immer das Ziel.
- Maustaste gedrückt halten und ziehen malt eine Reihe Wände. Ein Klick setzt eine.
- Prüfen Sie vor dem Tauschen, dass das Labyrinth lösbar ist.
- Held und Ziel innerhalb des Randes auf freie Felder setzen.

## Exportieren

Datei > Als HTML5 exportieren öffnet ein gewöhnliches Speicherfenster, in dem der
Projektname schon eingetragen ist, und bietet dann an, das Spiel im Browser zu öffnen. Das
Ergebnis ist **eine Datei** (`.html`). Dieses Spiel hat keinen Python-Code und braucht daher
zum Spielen kein Internet. Über dem Spiel zeigt das Fenster **Score** und **Lives**; dieses
Labyrinth verwendet sie nicht, die Kinder fragen vielleicht danach. Man kann sie ignorieren.

## Auf dem Handy spielen

Was bekannt ist:

- Die exportierte Seite erkennt einen Touchscreen und zeigt dann vier Pfeilknöpfe unter dem
  Spiel. Hält man einen Knopf gedrückt, bewegt sich der Held. Das wurde in einem
  handygroßen Browserfenster auf einem Computer geprüft, **nicht auf einem echten Handy**.
- Die Spielseite ist für schmale Bildschirme gebaut und verkleinert sich passend.

Womit Sie rechnen sollten:

- **Die Datei auf das Handy bringen.** Handys können eine `.html`-Datei aus ihrem Speicher
  oft nicht öffnen (vor allem iPhones). Der verlässliche Weg ist, die Datei unter eine
  **Webadresse** zu legen (den Webspeicher der Schule oder einen kostenlosen Hoster) und
  diese Adresse auf dem Handy zu öffnen. Das wurde hier nicht getestet.
- **Tempo auf einem schnellen Bildschirm.** Das exportierte Spiel läuft unabhängig von der
  Bildwiederholrate mit 60 Schritten pro Sekunde, der Held bewegt sich also auf einem
  Handy mit 60, 90 oder 120 Hz gleich schnell. (Ältere Exporte machten einen Schritt pro
  Bildwiederholung und liefen auf einem schnellen Bildschirm bis zu doppelt so schnell:
  Exportieren Sie eine alte Datei neu.) Das wurde mit einem simulierten Bildschirm von 30
  bis 144 Hz geprüft, nicht auf einem echten Handy.

## Differenzierung

- **Braucht Unterstützung:** Vom Raum des fertigen Projekts ausgehen und nur die Wände
  ändern, oder ein gedrucktes Labyrinth zum Nachbauen geben.
- **Weiterführend:** Münzen hinzufügen, die Punkte geben (Tutorial 2, „Dein erstes Spiel“,
  zeigt die Punkte-Blöcke), oder ein zweites Ziel. Beides nutzt Blöcke aus der
  Junior-Werkzeugleiste.

## Bewertung

Lassen Sie sich von jedem Kind zeigen: ein selbst gezeichnetes Sprite, einen Helden, der sich
bewegt und an Wänden anhält, ein lösbares Labyrinth und die exportierte `.html`-Datei, wie sie
im Browser läuft. Die drei Fragen „Denk darüber nach“ eignen sich als Abschlusskarte.

## Fehlerbehebung

| Symptom | Ursache und Lösung |
|---|---|
| Held bewegt sich nicht | Der Held ist nicht im Raum platziert, oder die Pfeilzeilen fehlen |
| Held läuft durch Wände | Beim Helden fehlt die Kollisionszeile (**Wenn Kollision mit** obj_wall, **Bewegung stoppen**) |
| Held steckt in einem Weg fest | Der Weg ist ein Feld breit. Verbreitern |
| Am Ziel passiert nichts | Das Ziel braucht das Kollisionsereignis mit `obj_hero` |
| „Gewonnen!“ wiederholt sich | Es sollte einmal erscheinen, dann startet der Raum neu. Prüfen, dass **Raum neu starten** unter demselben Ereignis liegt |
| Graues Spielfenster | Langsamer Computer oder wenig Speicher. Warten, dann erneut versuchen |
| Etwas gelöscht | Werkzeuge > Gelöschte Assets wiederherstellen |
