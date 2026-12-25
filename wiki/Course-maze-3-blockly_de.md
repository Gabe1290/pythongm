# Labyrinth 3 mit Blockly

*[Startseite](Home_de) | [Lehrmaterial](Teacher-Resources) (englisch)*

---

Ein Kurs auf der Grundlage des mitgelieferten Beispiels **Labyrinth — Level 3** (Willkommen-Tab, **Beispielspiel ausprobieren**), gelesen und verändert im Tab **🧩 Blockly** des Objekteditors: Eine Katze sammelt Süßigkeiten und erreicht die Flagge, durch fünf immer schwierigere Level. Die Ereignisse und Aktionen erscheinen als farbige Blöcke, und jedes Schülerblatt zeigt die Blöcke, über die es spricht. Er umfasst dieselben sieben Lektionen wie [Labyrinth 3, Level für Level](Course-maze-3_de), das stattdessen die Ereignisliste verwendet; Lehrkräfte wählen einen der beiden.

Die Schülerinnen und Schüler bauen das Spiel nicht nach. Sie öffnen das fertige Projekt, untersuchen die Blöcke, die jedes Level einführt, beantworten Fragen dazu, ändern dann etwas an den Blöcken und testen das Ergebnis.

## So funktioniert der Kurs

1. Das Beispiel öffnen und zuerst das Level der Lektion spielen.
2. Mit dem Schülerblatt jedes neue Objekt finden, seinen Tab **🧩 Blockly** öffnen und seine Blöcke lesen: ein Ereignisblock (**Wenn erstellt**, **Wenn Kollision mit**…) mit den Blöcken, die er darin ausführt.
3. Das Arbeitsblatt beantworten; die Antworten stehen im Lehrerhandbuch und in den Lösungen.
4. Die Änderungsaufgabe der Lektion in den Blöcken lösen (auf einen Wert klicken und tippen, eine Auswahlliste ändern, einen Block hinein- oder herausziehen) und mit **F5** testen.

## Lektionen

| Lektion | Level | Neue Ideen |
|---|---|---|
| 1 | Startraum | der Blockly-Tab und seine Werkzeugleiste, **Wenn erstellt**, Spielvariablen (Punkte, Leben), Musik in Schleife, Hintergründe als Titelbild |
| 2 | Level 1, Teil 1 | Tastaturereignisse, Bewegung auf einem Gitter, Wände, übergeordnete Objekte (Vererbung) |
| 3 | Level 1, Teil 2 | **Wenn zerstört** und Punkte, ein Block „Wenn… dann… sonst“ mit zwei Mäulern, das Steuerungsobjekt, Punkte und Leben zeichnen |
| 4 | Level 2 | Türen: **Jeden Schritt**, Instanzen zählen, **Block beginnen** und **Block beenden**, ein Objekt, das sich selbst zerstört |
| 5 | Level 3 | Monster: zufällige Richtungen, umkehren, mehrere Richtungen nacheinander versuchen, ein Kollisionsblock für drei Monster über ein übergeordnetes Objekt |
| 6 | Level 4 | Auslöser und Bomben: andere Objekte verändern, Explosionen, **Animationsende** |
| 7 | Level 5 | Blöcke in Löcher schieben: `other`, relative Positionen, zwei Objekte, die sich gegenseitig zerstören |



## Für Lehrkräfte

Sieben Stunden zu 45 bis 50 Minuten, in dieser Reihenfolge: Jede Lektion nutzt Ideen der vorherigen (übergeordnete Objekte aus Lektion 2, „ein Frageblock steuert den Block darunter“ aus Lektion 4, Textblöcke mit einem Ausdruck aus Lektion 5). Jede Lektion hat ein Schülerblatt, ein Arbeitsblatt, Lösungen und ein Lehrerhandbuch mit einem Zeitvorschlag, den häufigen Fehlern und einem Bewertungsraster mit vier Stufen. Jede Seite lässt sich als bearbeitbare ODT-Datei herunterladen.

Die Blocknamen in den Schülerblättern sind die, die der Blockly-Tab zeigt, auf Englisch und auf Französisch; ein Test liest sie aus der echten Seite. Das Beispiel bringt seine eigene Blockauswahl mit, sodass jeder Block des Kurses in jeder IDE-Stufe in der Werkzeugleiste ist (geprüft in der Standardstufe Anfänger). Die Schülerinnen und Schüler ändern das Beispiel in jeder Lektion, deshalb bittet jedes Schülerblatt sie, zuerst eine Kopie zu speichern (**Datei > Projekt speichern unter...**). Jedes Verhalten, das die Schülerblätter beschreiben, wurde durch Ausführen des Spiels geprüft, und jede Blockänderung, die die Änderungsaufgaben verlangen, wurde auf der echten Blockly-Seite vorgenommen und dann ausgeführt.

**Referenzprojekte:** [maze_3_course_reference_projects.zip](downloads/solutions/maze_3_course_reference_projects.zip) enthält jede Änderungsaufgabe bereits gelöst, für Schülerinnen und Schüler, die den Faden verlieren. Es ist dieselbe ZIP-Datei wie für *Labyrinth 3, Level für Level*: Ein in den Blöcken geändertes Projekt und dasselbe in der Ereignisliste geänderte Projekt sind dasselbe Spiel. Jeder Ordner enthält nur die Dateien, die sich vom Beispiel unterscheiden; die README in der ZIP-Datei erklärt, wie man sie verwendet.

| Lektion | Was eine Schülerin oder ein Schüler auf der höchsten Stufe des Rasters zeigt |
|---|---|
| 1 | Findet den Blockly-Tab und die Werkzeugleiste, erklärt, was **Wenn erstellt** einrichtet und wie die zwei Hintergrundebenen den Titel bilden |
| 2 | Erklärt die Gitterbewegung mit **Gitterausrichtung testen** und warum Wände die Katze über ihr übergeordnetes Objekt aufhalten |
| 3 | Erklärt, warum eine Süßigkeit in **Wenn zerstört** Punkte gibt, beide Zweige der Frage der Flagge und was das Steuerungsobjekt zeichnet |
| 4 | Erklärt **Jeden Schritt** der Tür und warum **Block beginnen** und **Block beenden** wichtig sind |
| 5 | Erklärt die Entscheidungskette der Monster und ersetzt drei Kollisionsblöcke über ein übergeordnetes Objekt durch einen |
| 6 | Erklärt Gilt für, **Ereignisse ausführen** und warum die Explosion zur Seite tritt |
| 7 | Erklärt `other` in zwei Ereignissen und das Ereignis der Katze, das das ihres übergeordneten Objekts ersetzt |



Gut zu wissen vor dem Start:

- Blockly zieht einen Block mit allen Blöcken darunter. Mehrere Lektionen zeigen, wie man einen einzelnen Block entfernt (Rechtsklick, **Baustein löschen**) und wie man einen Wert ändert, ohne zu ziehen (darauf klicken und tippen).
- Eine Aktion kann auf andere Objekte wirken: Ihr Block endet mit **Gilt für:** (Lektion 6: **Instanz ändern** der Platte wirkt auf jede Bombe, **Objekt** `obj_bomb`). Ein frisch aus der Werkzeugleiste genommener Block gilt für **Selbst**.
- Level 5 hat zwei Felder vom Start entfernt eine zweite Flagge, die das Spiel sofort beendet. Lektion 7 warnt die Schülerinnen und Schüler und macht ihr Löschen zur ersten Änderungsaufgabe.
- Objekte haben eine Tiefe (Lektion 6: Die Explosion wird vor den Wänden gezeichnet). Der Objekteditor zeigt sie im Feld **Tiefe**, neben Übergeordnet; eine kleinere Tiefe wird weiter vorne gezeichnet.

## Veröffentlichte Lektionen

Die Lektionen gibt es auf Englisch und Französisch; die Links führen zu den englischen Seiten.

| Lektion | Schülerblatt | Arbeitsblatt | Lösungen | Lehrerhandbuch |
|---|---|---|---|---|
| Maze 3 with Blockly — Lesson 1: The Start Room | [Schülerblatt](Student-Handout-maze-3-blockly-01-start-room) | [Arbeitsblatt](Worksheet-maze-3-blockly-01-start-room) | [Lösungen](Answer-Key-maze-3-blockly-01-start-room) | [Lehrerhandbuch](Teacher-Guide-maze-3-blockly-01-start-room) |
| Maze 3 with Blockly — Lesson 2: Moving on a Grid, Walls and Parents | [Schülerblatt](Student-Handout-maze-3-blockly-02-level1-grid-walls) | [Arbeitsblatt](Worksheet-maze-3-blockly-02-level1-grid-walls) | [Lösungen](Answer-Key-maze-3-blockly-02-level1-grid-walls) | [Lehrerhandbuch](Teacher-Guide-maze-3-blockly-02-level1-grid-walls) |
| Maze 3 with Blockly — Lesson 3: Score, Goal and the Game Controller | [Schülerblatt](Student-Handout-maze-3-blockly-03-level1-score-goal) | [Arbeitsblatt](Worksheet-maze-3-blockly-03-level1-score-goal) | [Lösungen](Answer-Key-maze-3-blockly-03-level1-score-goal) | [Lehrerhandbuch](Teacher-Guide-maze-3-blockly-03-level1-score-goal) |
| Maze 3 with Blockly — Lesson 4: Doors That Open by Themselves | [Schülerblatt](Student-Handout-maze-3-blockly-04-level2-doors) | [Arbeitsblatt](Worksheet-maze-3-blockly-04-level2-doors) | [Lösungen](Answer-Key-maze-3-blockly-04-level2-doors) | [Lehrerhandbuch](Teacher-Guide-maze-3-blockly-04-level2-doors) |
| Maze 3 with Blockly — Lesson 5: Monsters | [Schülerblatt](Student-Handout-maze-3-blockly-05-level3-monsters) | [Arbeitsblatt](Worksheet-maze-3-blockly-05-level3-monsters) | [Lösungen](Answer-Key-maze-3-blockly-05-level3-monsters) | [Lehrerhandbuch](Teacher-Guide-maze-3-blockly-05-level3-monsters) |
| Maze 3 with Blockly — Lesson 6: Triggers and Bombs | [Schülerblatt](Student-Handout-maze-3-blockly-06-level4-bombs) | [Arbeitsblatt](Worksheet-maze-3-blockly-06-level4-bombs) | [Lösungen](Answer-Key-maze-3-blockly-06-level4-bombs) | [Lehrerhandbuch](Teacher-Guide-maze-3-blockly-06-level4-bombs) |
| Maze 3 with Blockly — Lesson 7: Pushing Blocks into Holes | [Schülerblatt](Student-Handout-maze-3-blockly-07-level5-blocks) | [Arbeitsblatt](Worksheet-maze-3-blockly-07-level5-blocks) | [Lösungen](Answer-Key-maze-3-blockly-07-level5-blocks) | [Lehrerhandbuch](Teacher-Guide-maze-3-blockly-07-level5-blocks) |
