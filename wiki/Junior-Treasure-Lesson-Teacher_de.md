# Schatzlabyrinth (Junior-Edition): Lehrerhandbuch

*[Startseite](Home_de) | [Lehrmaterial](Teacher-Resources) (englisch)*

**Herunterladen:** [Startprojekt](downloads/Junior-Treasure-Starter.zip) · [Fertiges Projekt](downloads/Junior-Treasure-Finished.zip)

---

## Auf einen Blick

| | |
|---|---|
| Alter | 8 bis 9 Jahre, mit der **Junior**-Edition von PyGameMaker |
| Zeit | 90 Minuten. Das ist die zweite Labyrinth-Lektion: Machen Sie wenn möglich zuerst „Mein erstes Labyrinth“ |
| Die Schülerinnen und Schüler bauen | Ein Schatzlabyrinth: den Helden zeichnen, die Objekte erstellen, ein Labyrinth mit Türen, Edelsteinen, einem Schlüssel, einem Herz und Bomben bauen, es programmieren, es als eine einzige `.html`-Datei exportieren |
| Benötigt | PyGameMaker im Junior-Modus, das Startprojekt, einen Webbrowser. Zum Spielen dieses Spiels ist **kein** Internet nötig |
| Schülerblatt | Junior-Schatzlabyrinth: Schülerblatt (eines pro Schülerin oder Schüler) |

Die ganze Lektion verwendet nur Blöcke, die es in der Junior-Werkzeugleiste gibt. Das
fertige Spiel wurde in der echten Spiel-Engine ausgeführt, exportiert und in einem Browser
gespielt, um jede Spielmechanik zu prüfen.

> INFO: Diese Lektion ist für 8- bis 9-Jährige in 90 Minuten ehrgeizig. Wenn Ihre Klasse
> langsam ist, hören Sie nach 5b (Edelsteine) auf und machen Sie den Rest beim nächsten
> Mal. Die Prioritäten stehen im Stundenplan.

## Vor der Stunde (15 Minuten, einmal)

1. **Schalten Sie den Junior-Modus** auf jedem Computer ein: Werkzeuge > Einstellungen >
   Allgemein > IDE-Edition > Junior, dann die IDE neu starten.
2. **Kopieren Sie das Startprojekt** (`Junior-Treasure-Starter.zip`, von der Wiki-Seite
   oder aus `wiki/downloads/`) und entpacken Sie es, sodass jedes Kind einen Ordner namens
   **Treasure Maze** hat.
3. **Probieren Sie die Lektion einmal selbst aus.** Die fertige Fassung zum Vergleichen
   liegt in `Junior-Treasure-Finished.zip`.
4. **Verwenden Sie für den Export ein aktuelles PyGameMaker.** Ältere Versionen des
   HTML5-Exports kannten „Zerstöre alle Instanzen von“ nicht, sodass der Schlüssel im
   Browser verschwand, ohne die Türen zu öffnen. Das wurde zusammen mit dieser Lektion
   behoben.
5. **Entscheiden Sie, wie das Spiel auf ein Handy kommt** (siehe „Auf dem Handy spielen“).
6. Drucken Sie das Schülerblatt aus oder zeigen Sie es auf einem zweiten Bildschirm.

## Was das Startprojekt enthält

- **Sieben fertige Bilder**: `spr_wall`, `spr_door`, `spr_gem`, `spr_key`, `spr_heart`,
  `spr_bomb`, `spr_goal`.
- **`obj_wall`**, mit `spr_wall`, **noch nicht Fest**. Es muss da sein, weil der Rand des
  Raums daraus gebaut ist. Die Kinder setzen in Teil 3 das Häkchen bei Fest.
- **`room0`**: 960 mal 640 Pixel (30 mal 20 Felder), auf einem 32-Pixel-Raster, mit
  gebautem Rand und sonst leer.

Die Kinder zeichnen nur den Helden. Alles andere erstellen, bauen und programmieren sie selbst.

## Fenstergröße (wenn ein Kind eine größere Spielfläche möchte)

Das Spielfenster ist genau so groß wie der Raum. „Mein erstes Labyrinth“ verwendet einen
kleinen Raum (640 mal 416 Pixel, 20 mal 13 Felder); diese Lektion verwendet einen größeren
(960 mal 640 Pixel, 30 mal 20 Felder), der Platz für ein längeres Labyrinth, breitere Gänge
und mehr Gegenstände lässt. Die Kinder stellen die Fenstergröße nie selbst ein, und das
Schülerblatt erwähnt sie nicht.

Wenn ein Kind nach einem größeren Fenster fragt:

- **Einfachste Antwort:** Der größere Raum ist schon der in diesem Startprojekt. Ein Kind,
  das „Mein erstes Labyrinth“ beendet hat und es zu eng fand, kann einfach als Nächstes
  diese Lektion machen.
- **Ziehen Sie einen bestehenden Raum nicht einfach größer.** Die Randwände sind Feld für
  Feld gesetzt, also hätte ein größerer Raum einen offenen Rand, der erst neu gebaut werden
  müsste, und der Held liefe dort aus dem Labyrinth hinaus.
- **Jeder Weg muss zwei Felder breit bleiben**, egal wie groß der Raum ist.
- **Auf dem Handy** verkleinert sich die exportierte Seite auf die Bildschirmbreite, ein
  größerer Raum bedeutet also ein kleineres Bild. Die Seite wurde in einem handygroßen
  Browserfenster auf einem Computer geprüft, nicht auf einem echten Handy; probieren Sie es
  also aus, bevor Sie einen breiteren Raum versprechen. Viel breiter macht den Helden und
  die Gegenstände klein zum Sehen und Steuern.

## Stundenplan (90 Minuten)

| Zeit | Teil | Was passiert | Wenn Sie in Verzug sind |
|---|---|---|---|
| 0-5 | Einstieg | Das fertige Spiel spielen. Fragen: Welche Teile braucht es? | Das Gespräch auslassen |
| 5-10 | 1. Öffnen | Das Startprojekt öffnen, die Ressourcen ansehen, F5 | |
| 10-20 | 2. Held | Sprite erstellen, den Helden zeichnen | Einen fertigen Helden aus dem fertigen Projekt geben |
| 20-32 | 3. Objekte | Bei der Wand Fest ankreuzen, 7 Objekte erstellen | In Paaren arbeiten: eines liest die Tabelle, eines klickt |
| 32-47 | 4. Labyrinth | Wände malen, Tür, Schlüssel, Edelsteine, Bomben, Herz, Ziel, Held platzieren | Den fertigen Raum geben |
| 47-55 | 5a. Held | Sieben Blockzeilen | **Priorität 1** |
| 55-59 | 5b. Edelsteine | Punkte, dann verschwinden | **Priorität 1** |
| 59-63 | 5c. Schlüssel | Alle Türen zerstören | Priorität 2 |
| 63-66 | 5d. Herz | Ein Leben mehr | Priorität 3: zuerst weglassen |
| 66-72 | 5e. Bomben | Ein Leben verlieren, zurück zum Start | Priorität 2 |
| 72-78 | 5f. Ziel | Die Frage „keine Edelsteine mehr übrig“ | **Priorität 1** |
| 78-80 | 5g. Spiel vorbei | Anderes Ereignis: Keine Leben mehr | Priorität 3: zuerst weglassen |
| 80-87 | 6. Export | Als HTML5 exportieren, im Browser öffnen | Als Vorführung für die Klasse machen |
| 87-90 | Abschluss | Tauschen und spielen; die Fragen „Denk darüber nach“ | |

Wenn die Zeit knapp ist, gehen Sie von 5b direkt zu 5f: Der Held, die Edelsteine und das
Ziel ergeben schon ein vollständiges Spiel. Fügen Sie dann den Schlüssel, die Bomben, das
Herz und das Spielende in dieser Reihenfolge hinzu.

## Ablauf und häufige Probleme

**Teil 2, der Held.** Sprite erstellen öffnet ein leeres Bild von 32 mal 32 Pixeln. Der
Kollisionsbereich folgt den gezeichneten (nicht durchsichtigen) Pixeln: Ein Held, der das
Quadrat ausfüllt, ist am größten, und ein Held mit leeren Rändern schlüpft leichter durch
Wege. Beides funktioniert in Wegen von zwei Feldern.

**Teil 3, die Objekte.** Acht Objekte insgesamt. Nur die Wand und die Tür sind Fest.

> INFO: In diesem Spiel halten die **Kollisionszeilen** den Helden auf, nicht die
> Einstellung Fest: Eine feste Wand allein hält ihn nicht auf (geprüft: Der Held läuft
> hindurch). Wir verlangen Fest trotzdem, weil es die richtige Einstellung für Wände und
> Türen ist und manche anderen Blöcke, etwa Abprallen, davon abhängen.

**Teil 4, das Labyrinth.**

- **Zwei Felder breit.** Der Held hält dort an, wo eine Taste losgelassen wird, nicht auf
  dem Raster. In einem Weg von einem Feld Breite kann er ein paar Pixel versetzt landen und
  festklemmen. Das Referenzlabyrinth hat Wege von zwei oder drei Feldern Breite; ein Test
  spielt es mit einem Helden, der bis zu 16 Pixel neben dem Raster steht.
- **Eine Tür** ist eine Spalte von Türobjekten quer über einen Weg, so breit wie der Weg.
  Die Kinder setzen oft nur eines und lassen eine Lücke: Der Held geht darum herum.
- **Der Schlüssel muss zuerst kommen.** Er muss erreichbar sein, ohne an einer Tür
  vorbeizukommen. Prüfen Sie jedes Labyrinth vor dem Tauschen.
- **Bomben** kommen an den Rand eines Wegs, nie quer darüber. Das Referenzlabyrinth legt
  jede Bombe in die Randreihe eines Wegs von drei Feldern.

**Teil 5, das Programmieren.**

- 5a, der Held: wie in „Mein erstes Labyrinth“. Ohne die beiden **Kollisionszeilen** läuft
  der Held durch Wände und Türen.
- 5b, Edelsteine: Der Edelstein macht die Arbeit: *bei Kollision mit obj_hero: Zu Punkten
  hinzufügen 10, Zerstöre diese Instanz*.
- 5c, der Schlüssel: **Zerstöre alle Instanzen von** obj_door entfernt jede Tür im Raum.
  Dann entfernt **Zerstöre diese Instanz** den Schlüssel.
- 5e, Bomben: Der **Held** hat das Ereignis, also bedeutet **Zerstöre andere Instanz** die
  Bombe. Die vier Blöcke laufen der Reihe nach: ein Leben verlieren, Bombe verschwindet,
  anhalten, nach Hause. Ohne **Bewegung stoppen** bewegt sich der Held weiter, wenn eine
  Taste gehalten wird.
- 5f, das Ziel: Der Block **Wenn** fragt, wie viele Edelsteine es gibt (*Anzahl der Objekte
  obj_gem == 0*). Blöcke in seinem Fach **dann** laufen, wenn die Antwort Ja ist, Blöcke in
  seinem Fach **sonst**, wenn sie Nein ist. Das ist die eine neue Idee der Lektion: Lassen
  Sie sich Zeit damit. Das Objektfeld des Blocks ist am Anfang leer; die Kinder wählen
  `obj_gem` in seiner Liste.
- 5g, Spiel vorbei: Der Block **Anderes Ereignis** hat eine Auswahlliste; wählen Sie
  **Keine Leben mehr**. **Spiel neu starten** fängt alles von vorne an: Punkte 0, 3 Leben,
  jeder Edelstein, jede Tür, der Schlüssel, das Herz und jede Bombe sind wieder da (geprüft
  in der Spiel-Engine und in einem Browser).

## Exportieren

Datei > Als HTML5 exportieren öffnet ein gewöhnliches Speicherfenster, in dem der
Projektname schon eingetragen ist, und bietet dann an, das Spiel im Browser zu öffnen. Das
Ergebnis ist **eine Datei** (`.html`). Dieses Spiel hat keinen Python-Code und braucht daher
zum Spielen kein Internet. Die Leiste über dem Spiel zeigt **Score** und **Lives**, die
dieses Spiel wirklich verwendet.

## Auf dem Handy spielen

Was bekannt ist:

- Die exportierte Seite erkennt einen Touchscreen und zeigt dann vier Pfeilknöpfe unter dem
  Spiel. Hält man einen Knopf gedrückt, bewegt sich der Held. Das wurde in einem
  handygroßen Browserfenster auf einem Computer geprüft, **nicht auf einem echten Handy**.
- Die Spielseite ist für schmale Bildschirme gebaut und verkleinert sich passend.
- Jede Mechanik dieses Spiels (Edelsteine, Schlüssel und Türen, Herz, Bomben, Ziel,
  Spielende) wurde in einem Browser ohne Fenster geprüft, indem der Held auf jeden
  Gegenstand bewegt wurde.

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

- **Braucht Unterstützung:** Vom fertigen Raum ausgehen und nur die Wände ändern, oder ein
  gedrucktes Labyrinth zum Nachbauen geben. Nur die Prioritäten 1 und 2 machen.
- **Weiterführend:** ein zweiter Schlüssel und eine zweite Reihe Türen, ein Edelstein
  hinter einer Tür oder mehr Punkte für manche Edelsteine. Alles nutzt Blöcke aus der
  Junior-Werkzeugleiste.

## Bewertung

Lassen Sie sich von jedem Kind zeigen: den selbst gezeichneten Helden, ein lösbares
Labyrinth, mindestens drei funktionierende Mechaniken (zum Beispiel Edelsteine, eine Tür mit
Schlüssel und eine Bombe) und die exportierte `.html`-Datei, wie sie im Browser läuft. Die
drei Fragen „Denk darüber nach“ eignen sich als Abschlusskarte.

## Fehlerbehebung

| Symptom | Ursache und Lösung |
|---|---|
| Held läuft durch Wände oder Türen | Beim Helden fehlt eine Kollisionszeile (**Wenn Kollision mit** obj_wall oder obj_door, **Bewegung stoppen**) |
| Held steckt in einem Weg fest | Der Weg ist ein Feld breit. Verbreitern |
| Schlüssel macht nichts | **Zerstöre alle Instanzen von** obj_door fehlt oder zeigt auf das falsche Objekt |
| Die Tür lässt sich nie öffnen | Der Schlüssel liegt hinter der Tür. Verschieben |
| Ziel sagt immer „Sammle zuerst alle Edelsteine!“ | Ein Edelstein liegt an einer unerreichbaren Stelle, oder die Zahl im Block **Wenn** ist nicht 0 |
| Ziel gewinnt sofort | Der Block **Wenn** fehlt, oder sein Objekt ist nicht obj_gem (es ist am Anfang leer) |
| Bombe macht nichts | Das Ereignis gehört zum Helden: **Wenn Kollision mit** obj_bomb |
| Held kann einer Bombe nicht ausweichen | Die Bombe versperrt den ganzen Weg. An den Rand legen |
| Im Browser bleiben die Türen nach dem Schlüssel | Eine alte Version des Exports. PyGameMaker aktualisieren und neu exportieren |
| Graues Spielfenster | Langsamer Computer oder wenig Speicher. Warten, dann erneut versuchen |
| Etwas gelöscht | Werkzeuge > Gelöschte Assets wiederherstellen |
