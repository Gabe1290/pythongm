# Schatzlabyrinth: Edelsteine, Schlüssel, Türen und Bomben

*[Startseite](Home_de) | [Lehrmaterial](Teacher-Resources) (englisch)*

---

## So benutzt du dieses Blatt

Du hast ungefähr 90 Minuten. Mach jeden Teil am Bildschirm und setz dann ein Häkchen.
Kommst du nicht weiter? Frag zuerst deinen Nachbarn, dann deine Lehrerin oder deinen Lehrer.
Am Ende hast du ein echtes Schatzspiel, und du machst daraus **eine Datei**, die im
Webbrowser funktioniert, sogar auf dem Handy!

## Teil 1: Öffne dein Spiel (5 Min.)

- [ ] Klick auf **Datei > Projekt öffnen...** und öffne den Ordner **Treasure Maze**.
- [ ] Schau dir die Liste links an. Du hast schon sieben Bilder (Sprites):
      **spr_wall**, **spr_door**, **spr_gem**, **spr_key**, **spr_heart**,
      **spr_bomb** und **spr_goal**. Es gibt auch ein **obj_wall** und einen Raum
      namens **room0** mit Wänden rundherum.
- [ ] Drück auf das grüne Dreieck (oder **F5**), um zu testen. Du siehst einen leeren
      Raum. Schließ das Spielfenster.

> TIP: Drück oft auf **Speichern**. Der Knopf mit der Diskette speichert dein Spiel.

## Teil 2: Zeichne deinen Helden (10 Min.)

Alle anderen Bilder sind fertig. Der Held gehört dir!

- [ ] Klick auf **Ressourcen > Sprite erstellen...**. Nenne es `spr_hero` und klick auf OK.
- [ ] Zeichne deinen Helden. Füll das Quadrat aus. Klick auf **Speichern**.

> TIP: Namen bestehen nur aus Buchstaben, Ziffern und `_`. Keine Leerzeichen!

## Teil 3: Erstelle die Objekte (12 Min.)

Ein Bild allein macht nichts. Ein **Objekt** ist etwas in deinem Spiel, das Dinge tun
kann. Mach für jedes Bild ein Objekt.

- [ ] Öffne **obj_wall** (Doppelklick). Setz ein Häkchen bei **Fest**.
- [ ] Klick für jede Zeile dieser Tabelle auf **Ressourcen > Objekt erstellen...**. Wähl
      das Sprite. Setz das Häkchen bei **Fest** nur dort, wo die Tabelle Ja sagt.

| Name des Objekts | Sprite | Fest? |
|---|---|---|
| obj_wall (schon da) | spr_wall | **Ja** |
| obj_door | spr_door | **Ja** |
| obj_gem | spr_gem | Nein |
| obj_key | spr_key | Nein |
| obj_heart | spr_heart | Nein |
| obj_bomb | spr_bomb | Nein |
| obj_goal | spr_goal | Nein |
| obj_hero | spr_hero | Nein |

> INFO: Ein **festes** Objekt ist so etwas wie eine Wand. Wände und Türen sind fest.
> Dinge, die man aufsammeln kann, sind es nicht.

> DONE: Du siehst acht Objekte in der Liste.

## Teil 4: Bau dein Labyrinth (15 Min.)

- [ ] Öffne **room0** (Doppelklick in der Liste).
- [ ] Klick auf **obj_wall**, halte die Maustaste gedrückt und **zieh**, um innerhalb
      des Randes Wände zu malen.
- [ ] Platziere die anderen Objekte mit je einem Klick:

| Platzieren | Wie viele |
|---|---|
| **obj_hero** | 1, am Start |
| **obj_goal** | 1, weit weg vom Helden |
| **obj_gem** | mindestens 3 |
| **obj_key** | 1, **vor** der Tür |
| **obj_door** | quer über einen Weg, so breit wie der Weg |
| **obj_heart** | 1, ein bisschen versteckt |
| **obj_bomb** | 2 oder 3, am Rand eines Wegs |

> INFO: Mach **jeden Weg zwei Felder breit** oder mehr. Dein Held hält nicht immer genau
> in der Mitte eines Wegs an. In einem Weg, der nur ein Feld breit ist, kann er stecken
> bleiben.

> TIP: Leg eine Bombe an den Rand eines breiten Wegs, nie quer über den ganzen Weg. Der
> Held muss um sie herumgehen können.

> TIP: Der Schlüssel muss an einer Stelle liegen, die der Held erreicht, **ohne** durch
> eine Tür zu gehen!

- [ ] Drück **F5**. Du siehst dein Labyrinth. Noch bewegt sich nichts. Das kommt jetzt!

## Teil 5: Bring es zum Laufen (33 Min.)

Öffne jedes Objekt und bau seine Blöcke im Bereich **Blockly**. Zieh die Blöcke von links
herein. Klick nach jedem Objekt auf **Speichern**.

### 5a. Der Held läuft (8 Min.)

Öffne **obj_hero**.

| Wenn das passiert | Mach das |
|---|---|
| **Tastatur:** Pfeil links (gehalten) | **setze horizontale Geschwindigkeit auf** -4 |
| **Tastatur:** Pfeil rechts (gehalten) | **setze horizontale Geschwindigkeit auf** 4 |
| **Tastatur:** Pfeil oben (gehalten) | **setze vertikale Geschwindigkeit auf** -4 |
| **Tastatur:** Pfeil unten (gehalten) | **setze vertikale Geschwindigkeit auf** 4 |
| **Tastatur: Keine Taste** | **Bewegung stoppen** |
| **Wenn Kollision mit** obj_wall | **Bewegung stoppen** |
| **Wenn Kollision mit** obj_door | **Bewegung stoppen** |

> TIP: Klick mit der rechten Maustaste auf einen Block und wähl **Kopieren**. Das geht
> schneller, als jedes Mal einen neuen Block herüberzuziehen.

> DONE: Drück **F5**. Der Held läuft und hält an Wänden und Türen an.

### 5b. Edelsteine (4 Min.)

Öffne **obj_gem**. Leg beide Blöcke unter dasselbe Ereignis.

| Wenn das passiert | Mach das |
|---|---|
| **Wenn Kollision mit** obj_hero | **Zu Punkten hinzufügen** 10 |
| (dasselbe Ereignis) | **Zerstöre diese Instanz** |

### 5c. Der Schlüssel öffnet die Türen (4 Min.)

Öffne **obj_key**.

| Wenn das passiert | Mach das |
|---|---|
| **Wenn Kollision mit** obj_hero | **Zerstöre alle Instanzen von** obj_door |
| (dasselbe Ereignis) | **Zerstöre diese Instanz** |

### 5d. Das Herz (3 Min.)

Öffne **obj_heart**.

| Wenn das passiert | Mach das |
|---|---|
| **Wenn Kollision mit** obj_hero | **Zu Leben hinzufügen** 1 |
| (dasselbe Ereignis) | **Zerstöre diese Instanz** |

### 5e. Bomben (6 Min.)

Der Held entscheidet, was passiert. Öffne noch einmal **obj_hero** und füge dieses
Ereignis hinzu:

| Wenn das passiert | Mach das |
|---|---|
| **Wenn Kollision mit** obj_bomb | **Zu Leben hinzufügen** -1 |
| (dasselbe Ereignis) | **Zerstöre andere Instanz** |
| (dasselbe Ereignis) | **Bewegung stoppen** |
| (dasselbe Ereignis) | **Zur Startposition springen** |

> INFO: „Andere Instanz“ bedeutet das andere Ding, das berührt wurde: die Bombe. Die
> Bombe explodiert und verschwindet. Der Held geht zurück zum Start.

### 5f. Das Ziel (6 Min.)

Öffne **obj_goal**. Dieses stellt eine Frage: Sind noch Edelsteine übrig? Nimm den Block
**Wenn**. Er hat zwei Fächer: **dann** (wenn die Antwort Ja ist) und **sonst** (wenn die
Antwort Nein ist).

| Wo | Blöcke |
|---|---|
| Das Ereignis | **Wenn Kollision mit** obj_hero |
| Unter dem Ereignis | **Wenn** Anzahl der Objekte: wähl `obj_gem` in der Liste, lass `==` stehen und mach die Zahl **0** |
| In **dann** | **Zeige Nachricht** "Gewonnen!", darunter **Spiel neu starten** |
| In **sonst** | **Zeige Nachricht** "Sammle zuerst alle Edelsteine!" |

> INFO: Das Objektfeld des Blocks **Wenn** ist am Anfang leer — klick hinein und wähl
> `obj_gem` in der Liste. Wenn keine Edelsteine mehr übrig sind (0), passieren die Blöcke
> in **dann**; sonst passieren die Blöcke in **sonst**.

### 5g. Spiel vorbei (2 Min.)

Öffne noch einmal **obj_hero**.

| Wenn das passiert | Mach das |
|---|---|
| **Anderes Ereignis:** Keine Leben mehr | **Zeige Nachricht** "Spiel vorbei!" |
| (dasselbe Ereignis) | **Spiel neu starten** |

> DONE: Drück **F5** und spiel! Sammle alle Edelsteine, nimm den Schlüssel, öffne die Tür,
> weich den Bomben aus und erreiche das Ziel.

## Teil 6: Teile dein Spiel (7 Min.)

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
| Der Held läuft durch Wände oder Türen | Füge **Wenn Kollision mit** obj_wall (oder obj_door) mit **Bewegung stoppen** hinzu |
| Der Held steckt in einem Weg fest | Mach den Weg zwei Felder breit |
| Der Schlüssel macht nichts | Hast du in obj_key **Zerstöre alle Instanzen von** obj_door gebaut? |
| Ich kann die Tür nicht öffnen | Liegt der Schlüssel dort, wo der Held ihn erreicht, ohne an einer Tür vorbeizumüssen? |
| Das Ziel sagt „Sammle zuerst alle Edelsteine!“ | Irgendwo ist noch ein Edelstein. Such ihn! |
| Ich habe alle Leben verloren | Das Spiel fängt von vorne an. Pass bei den Bomben auf! |
| Ich habe aus Versehen etwas gelöscht | **Werkzeuge > Gelöschte Assets wiederherstellen...** |

## Wörter, die du kennen solltest

- **Sprite**: ein Bild
- **Objekt**: etwas in deinem Spiel, das Dinge tun kann
- **Fest**: ein Objekt, das wie ein Mauerstein ist
- **Ereignis**: „wenn etwas passiert“
- **Kollision**: wenn sich zwei Dinge berühren
- **Leben**: wie viele Versuche du noch hast

## Herausforderungen

- **Probier das (5 Min.):** Ändere, wie viele Punkte ein Edelstein gibt, oder die
  Nachrichten.
- **Geh weiter:** Füge einen zweiten Schlüssel und mehr Türen hinzu, oder versteck einen
  Edelstein hinter einer Tür.
- **Erfinde:** Tausch mit einem Freund oder einer Freundin den Computer und versuch,
  deren Labyrinth zu gewinnen.

## Denk darüber nach

1. Was macht der Schlüssel, wenn der Held ihn berührt?
2. Warum kann das Ziel „Sammle zuerst alle Edelsteine!“ sagen?
3. Was passiert, wenn du alle Leben verlierst?
