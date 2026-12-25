# PyGameMaker Junior: Mach dein eigenes Spiel

*[Startseite](Home_de) | [Lehrmaterial](Teacher-Resources) (englisch)*

---

Leg dieses Blatt neben deinen Computer. Mach jeden Teil und setz dann ein Häkchen.
Kommst du nicht weiter? Frag zuerst deinen Nachbarn, dann deine Lehrerin oder deinen Lehrer.

## Teil 1: Ein Projekt beginnen

Wenn das Programm startet, siehst du das:

![Das PyGameMaker-Fenster beim Start, mit der Schaltfläche Neues Projekt](images/junior/en/ide_welcome.png)

- [ ] Klick auf **Neues Projekt**.
- [ ] Gib deinem Projekt einen Namen, zum Beispiel `MeinSpiel`.
- [ ] Klick auf **OK**.

## Teil 2: Deine Werkzeuge

Schau oben ins Fenster:

![Die Werkzeugleiste](images/junior/en/toolbar.png)

- **Neu**: ein Spiel beginnen
- **Öffnen**: ein gespeichertes Spiel öffnen
- **Speichern**: dein Spiel speichern. Mach das oft!
- **Grünes Dreieck**: dein Spiel spielen (oder **F5** drücken)
- **Grüner Haken**: dein Spiel teilen

Links hast du deine **Ressourcen**: Sprites, Objekte und Räume.

- Ein **Sprite** ist ein Bild.
- Ein **Objekt** macht etwas in deinem Spiel.
- Ein **Raum** ist ein Level (ein Bildschirm deines Spiels).

## Teil 3: Ein Sprite zeichnen

- [ ] Klick auf **Ressourcen > Sprite erstellen...**.
- [ ] Gib ihm einen Namen, zum Beispiel `spr_hero`.
- [ ] Wähl eine Farbe und zeichne mit dem Stift.
- [ ] Klick auf **Speichern**.

![Der Sprite-Editor mit einer runden orangen Zeichnung](images/junior/en/sprite_editor.png)

> TIP: Lass die Namen deiner Sprites mit `spr_` beginnen.

## Teil 4: Ein Objekt in 4 Richtungen bewegen

- [ ] Klick auf **Ressourcen > Objekt erstellen...** und nenne es `obj_hero`.
- [ ] Wähl bei **Sprite** dein Sprite aus.
- [ ] Füge 4 **Tastatur**-Blöcke hinzu (Pfeil links, Pfeil rechts, Pfeil oben, Pfeil
      unten). Leg in jeden **setze horizontale Geschwindigkeit auf** oder **setze vertikale
      Geschwindigkeit auf**: links -4, rechts 4, oben -4, unten 4.
- [ ] Füge **Tastatur: Keine Taste** hinzu, dann **Bewegung stoppen**, damit dein Held
      anhält, wenn du nichts drückst.

![Die Blöcke im Objekt: einer für jede Pfeiltaste](images/junior/en/objet_blockly.png)

> TIP: Klick mit der rechten Maustaste auf einen Block, um ihn zu kopieren oder zu löschen.
> Kopiere den Block **Pfeil links** dreimal und ändere dann in jeder Kopie nur die Taste
> und die Zahl!

## Teil 5: Einen Raum bauen und spielen

- [ ] Klick auf **Ressourcen > Raum erstellen...** und nenne ihn **room0**.
- [ ] Doppelklick auf **room0** in der Liste **Räume** links.
- [ ] Klick in der Liste auf dein Objekt und dann in den Raum, um es zu platzieren.

![Der Raum mit dem platzierten Helden](images/junior/en/salle_editeur.png)

- [ ] Drück auf das **grüne Dreieck** (oder **F5**), um zu spielen.

> TIP: Du kannst **room0** umbenennen, wenn du willst (Rechtsklick > Umbenennen).

> DONE: Du siehst dein Sprite im Spiel und kannst es bewegen.

## Teil 6: Dein Spiel teilen

- [ ] Klick auf **Datei > Als HTML5 exportieren...**.
- [ ] Wähl einen Ordner.
- [ ] Klick auf **Ja**, um es in deinem Browser zu öffnen.

Du bekommst eine Datei, die auf `.html` endet. Schick sie einem Freund oder einer
Freundin: Sie können sie spielen!

## Teil 7: BONUS: Sammle Früchte!

Dein Spiel funktioniert schon. Wenn du noch Zeit hast, füge Punkte hinzu!

- [ ] Erstelle ein Sprite `spr_fruit` (ein kleiner roter oder gelber Kreis).
- [ ] Erstelle ein Objekt `obj_fruit` mit diesem Sprite.
- [ ] Öffne **obj_hero** und füge das Ereignis **Wenn Kollision mit obj_fruit** hinzu.
- [ ] Leg 2 Blöcke hinein: **Zu Punkten hinzufügen 10** und **Zerstöre andere Instanz**.
- [ ] Füge das Ereignis **Beim Zeichnen** hinzu, mit dem Block **zeige Punkte bei x: 10
      y: 10**.

![Die Bonus-Blöcke: Kollision mit der Frucht (Punkte und zerstören) und die Punkte zeichnen](images/junior/en/objet_blockly_bonus.png)

- [ ] Geh zurück zu **room0** und platziere 2 oder 3 `obj_fruit` im Raum.

![Der Raum mit dem Helden und drei platzierten Früchten](images/junior/en/salle_fruits.png)

- [ ] Drück **F5**: Sammle die Früchte, um Punkte zu bekommen!

> DONE: Deine Punkte steigen, und die Frucht verschwindet, wenn du sie berührst.

## Kommst du nicht weiter?

| Was passiert | Probier das |
|---|---|
| Mein Objekt bewegt sich nicht | Liegt ein Block unter **Tastatur**? Ist das Objekt im Raum? |
| Mein Held hält nie an | Füge **Tastatur: Keine Taste** + **Bewegung stoppen** hinzu |
| Ich sehe mein Sprite nicht | Hast du das Sprite im Feld **Sprite** gewählt? |
| Ich habe aus Versehen etwas gelöscht | **Werkzeuge > Gelöschte Assets wiederherstellen...** |
| Das Spiel zeigt ein graues Fenster | Warte ein bisschen und versuch es dann noch einmal |
| Meine Punkte steigen nicht | Ist das Kollisionsereignis bei **obj_hero**, mit dem richtigen Objekt gewählt? |

## Wörter, die du kennen solltest

- **Sprite**: ein Bild
- **Objekt**: ein Ding, das Aktionen ausführt
- **Raum**: ein Level (ein Bildschirm deines Spiels)
- **Block**: ein Stück deines Programms
- **Kollision**: wenn sich zwei Objekte berühren
- **Punkte**: was du gesammelt hast

## Herausforderungen

- **Probier das:** Ändere die Farbe deiner Frucht oder wie viele Punkte sie wert ist.
- **Geh weiter:** Füge eine zweite Fruchtsorte hinzu, die mehr Punkte wert ist.

## Denk darüber nach

1. Wofür ist der Block **Tastatur** da?
2. Was ist der Unterschied zwischen einem Sprite und einem Objekt?
