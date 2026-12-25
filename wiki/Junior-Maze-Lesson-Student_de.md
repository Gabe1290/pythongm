# Mein erstes Labyrinth: Ein Spiel, das man auf dem Handy spielen kann

*[Startseite](Home_de) | [Lehrmaterial](Teacher-Resources) (englisch)*

---

## So benutzt du dieses Blatt

Du hast ungefähr 90 Minuten. Mach jeden Teil am Bildschirm und setz dann ein Häkchen.
Kommst du nicht weiter? Frag zuerst deinen Nachbarn, dann deine Lehrerin oder deinen Lehrer.
Am Ende hast du ein Spiel, das man im Webbrowser spielen kann, sogar auf dem Handy!

## Teil 1: Öffne dein Labyrinth (5 Min.)

- [ ] Klick auf **Datei > Projekt öffnen...** und öffne den Ordner **My Maze**.
- [ ] Schau dir die Liste links an. Du hast ein **spr_wall** (Bild), ein
      **obj_wall** (die Wand) und einen Raum namens **room0**.
- [ ] Drück auf das grüne Dreieck (oder **F5**), um zu testen. Du siehst einen leeren
      Kasten. Schließ das Spielfenster.

> TIP: Drück oft auf **Speichern**. Der Knopf mit der Diskette speichert dein Spiel.

## Teil 2: Zeichne deinen Helden und dein Ziel (15 Min.)

- [ ] Klick auf **Ressourcen > Sprite erstellen...**. Nenne es `spr_hero` und klick auf OK.
- [ ] Zeichne deinen Helden! Füll das Quadrat aus. Klick auf **Speichern**.
- [ ] Mach das Gleiche noch einmal für das Ziel. Nenne es `spr_goal`. Es soll anders
      aussehen als der Held und die Wände.

> TIP: Namen bestehen nur aus Buchstaben, Ziffern und `_`. Keine Leerzeichen!

## Teil 3: Lass den Helden laufen (20 Min.)

- [ ] Klick auf **Ressourcen > Objekt erstellen...**. Nenne es `obj_hero`.
- [ ] Wähl bei **Sprite** `spr_hero` aus.
- [ ] Bau im Bereich **Blockly** diese Blöcke. Zieh sie von links herein.

| Wenn das passiert | Mach das |
|---|---|
| **Tastatur:** Pfeil links (gehalten) | **setze horizontale Geschwindigkeit auf** -4 |
| **Tastatur:** Pfeil rechts (gehalten) | **setze horizontale Geschwindigkeit auf** 4 |
| **Tastatur:** Pfeil oben (gehalten) | **setze vertikale Geschwindigkeit auf** -4 |
| **Tastatur:** Pfeil unten (gehalten) | **setze vertikale Geschwindigkeit auf** 4 |
| **Tastatur: Keine Taste** | **Bewegung stoppen** |
| **Wenn Kollision mit** obj_wall | **Bewegung stoppen** |

- [ ] Klick auf **Speichern**.

> TIP: Klick mit der rechten Maustaste auf einen Block und wähl **Kopieren**. Das geht
> schneller, als jedes Mal einen neuen Block herüberzuziehen.

> INFO: Ein Minuszeichen lässt den Helden nach links oder oben gehen. Eine Zahl ohne Minus
> lässt ihn nach rechts oder unten gehen.

## Teil 4: Bau das Ziel (10 Min.)

- [ ] Erstelle ein Objekt namens `obj_goal`. Gib ihm `spr_goal`.
- [ ] Bau diese Blöcke:

| Wenn das passiert | Mach das |
|---|---|
| **Wenn Kollision mit** obj_hero | **Zeige Nachricht** "Gewonnen!" |
| (dasselbe Ereignis) | **Raum neu starten** |

Leg die beiden Blöcke untereinander, unter dasselbe Ereignis.

## Teil 5: Bau dein Labyrinth (20 Min.)

- [ ] Öffne **room0** (Doppelklick in der Liste).
- [ ] Klick auf **obj_wall**. Halte die Maustaste gedrückt und **zieh**, um eine Wand zu
      malen.
- [ ] Klick auf **obj_hero** und klick einmal oben links in den Raum.
- [ ] Klick auf **obj_goal** und klick einmal weit weg von deinem Helden.
- [ ] Drück **F5** und spiel! Erreichst du das Ziel?

> INFO: Mach **jeden Weg zwei Felder breit**. Dein Held ist ein Feld breit und hält nicht
> immer genau in der Mitte eines Wegs an. In einem Weg, der nur ein Feld breit ist, kann
> er stecken bleiben.

> DONE: Du siehst deinen Helden, dein Ziel und deine Wände. Der Held hält an einer Wand
> an. Wenn du das Ziel berührst, erscheint „Gewonnen!“.

## Teil 6: Teile dein Spiel (10 Min.)

- [ ] Klick auf **Datei > Als HTML5 exportieren...**.
- [ ] Wähl einen Ordner. Klick auf **Ja**, um das Spiel in deinem Browser zu öffnen.
- [ ] Schau in den Ordner: Du hast **eine Datei**, die auf `.html` endet. Das ist dein Spiel!
- [ ] Spiel es. Zeig es dann einem Freund oder einer Freundin.

> TIP: Auf einem Handy oder Tablet erscheinen Pfeilknöpfe auf dem Bildschirm. Halte einen
> Knopf gedrückt, um dich zu bewegen.

## Kommst du nicht weiter?

| Was passiert | Probier das |
|---|---|
| Der Held bewegt sich nicht | Ist der Held im Raum? Liegt ein Block unter **Tastatur**? |
| Der Held hält nie an | Füge **Tastatur: Keine Taste** mit **Bewegung stoppen** hinzu |
| Der Held läuft durch Wände | Füge **Wenn Kollision mit** obj_wall mit **Bewegung stoppen** hinzu |
| Der Held steckt in einem Weg fest | Mach den Weg zwei Felder breit |
| Am Ziel passiert nichts | Das Ziel braucht **Wenn Kollision mit** obj_hero |
| Ich habe aus Versehen etwas gelöscht | **Werkzeuge > Gelöschte Assets wiederherstellen...** |

## Wörter, die du kennen solltest

- **Sprite**: ein Bild
- **Objekt**: etwas in deinem Spiel, das Dinge tun kann
- **Raum**: ein Level
- **Ereignis**: „wenn etwas passiert“
- **Kollision**: wenn sich zwei Dinge berühren
- **Exportieren**: eine Kopie deines Spiels machen, die allein funktioniert

## Herausforderungen

- **Probier das (5 Min.):** Ändere die Nachricht in etwas Lustiges.
- **Geh weiter:** Bau ein zweites Ziel, oder zeichne ein schöneres Wand-Sprite.
- **Erfinde:** Tausch mit einem Freund oder einer Freundin den Computer und versuch,
  deren Labyrinth zu schaffen.

## Denk darüber nach

1. Warum muss der Held anhalten, wenn er eine Wand berührt?
2. Was macht das Ziel, wenn der Held es berührt?
3. Warum machen wir die Wege zwei Felder breit?
