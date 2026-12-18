# Anleitung: Ein klassisches Pong-Spiel erstellen

> **Wählen Sie Ihre Sprache / Select your language / Choisissez votre langue:**
>
> [English](Tutorial-Pong) | [Français](Tutorial-Pong_fr) | [Deutsch](Tutorial-Pong_de) | [Italiano](Tutorial-Pong_it) | [Español](Tutorial-Pong_es) | [Português](Tutorial-Pong_pt) | [Slovenščina](Tutorial-Pong_sl) | [Українська](Tutorial-Pong_uk) | [Русский](Tutorial-Pong_ru)

---

## Einführung

In dieser Anleitung werden Sie ein klassisches **Pong**-Spiel erstellen - eines der ersten Videospiele, die je gemacht wurden! Pong ist ein Zwei-Spieler-Spiel, bei dem jeder Spieler einen Schläger kontrolliert und versucht, den Ball über den Schläger des Gegners zu treffen, um Punkte zu erzielen.

**Das werden Sie lernen:**
- Sprites für Schläger, Ball und Wände erstellen
- Tastatureingaben für zwei Spieler verarbeiten
- Objekte zum Abprallen bringen
- Punkte für beide Spieler verfolgen und anzeigen
- Globale Variablen verwenden

**Schwierigkeitsgrad:** Anfänger
**Vorgabe:** Anfänger-Vorgabe

---

## Schritt 1: Planen Sie Ihr Spiel

Bevor wir beginnen, schauen wir uns an, was wir brauchen:

| Element | Zweck |
|---------|-------|
| **Ball** | Springt zwischen den Spielern hin und her |
| **Linker Schläger** | Spieler 1 steuert ihn mit W/S-Tasten |
| **Rechter Schläger** | Spieler 2 steuert ihn mit Pfeil oben/unten |
| **Wände** | Obere und untere Grenzen |
| **Tore** | Unsichtbare Bereiche hinter jedem Schläger zur Punkteerkennung |
| **Punkteanzeige** | Zeigt die Punkte beider Spieler an |

---

## Schritt 2: Erstellen Sie die Sprites

### 2.1 Ball-Sprite

1. Klicken Sie im **Ressourcenbaum** mit der rechten Maustaste auf **Sprites** und wählen Sie **Sprite erstellen**
2. Geben Sie ihm den Namen `spr_ball`
3. Klicken Sie auf **Sprite bearbeiten**, um den Sprite-Editor zu öffnen
4. Zeichnen Sie einen kleinen weißen Kreis (ungefähr 16x16 Pixel)
5. Klicken Sie auf **OK**, um zu speichern

### 2.2 Schläger-Sprites

Wir erstellen zwei Schläger - einen für jeden Spieler:

**Linker Schläger (Spieler 1):**
1. Erstellen Sie ein neues Sprite mit dem Namen `spr_paddle_left`
2. Zeichnen Sie ein hohes, dünnes Rechteck, das wie eine Klammer ")" gekrümmt ist - blaue Farbe empfohlen
3. Größe: ungefähr 16x64 Pixel

**Rechter Schläger (Spieler 2):**
1. Erstellen Sie ein neues Sprite mit dem Namen `spr_paddle_right`
2. Zeichnen Sie ein hohes, dünnes Rechteck, das wie eine Klammer "(" gekrümmt ist - rote Farbe empfohlen
3. Größe: ungefähr 16x64 Pixel

### 2.3 Wand-Sprite

1. Erstellen Sie ein neues Sprite mit dem Namen `spr_wall`
2. Zeichnen Sie ein durchgehendes Rechteck (grau oder weiß)
3. Größe: 32x32 Pixel (wir dehnen es im Raum)

### 2.4 Tor-Sprite (Unsichtbar)

1. Erstellen Sie ein neues Sprite mit dem Namen `spr_goal`
2. Machen Sie es 32x32 Pixel groß
3. Lassen Sie es transparent oder machen Sie es einfarbig (es wird im Spiel unsichtbar sein)

![The Sprite Editor with spr_ball open, origin centered; spr_ball, spr_paddle_left, spr_paddle_right, spr_wall and spr_goal in the resource tree](images/tutorial-pong-02-sprites.png)

---

## Schritt 3: Erstellen Sie das Wand-Objekt

Das Wand-Objekt erzeugt Grenzen am oberen und unteren Rand des Spielbereichs.

1. Klicken Sie mit der rechten Maustaste auf **Objekte** und wählen Sie **Objekt erstellen**
2. Geben Sie ihm den Namen `obj_wall`
3. Stellen Sie das Sprite auf `spr_wall` ein
4. **Aktivieren Sie das Kontrollkästchen "Solid"** - das ist wichtig zum Abprallen!
5. Keine Ereignisse erforderlich - die Wand sitzt einfach dort

![obj_wall's Object Events panel: empty -- Solid checked is all it needs](images/tutorial-pong-03-wall-object.png)

---

## Schritt 4: Erstellen Sie die Schläger-Objekte

### 4.1 Linker Schläger (Spieler 1)

1. Erstellen Sie ein neues Objekt mit dem Namen `obj_paddle_left`
2. Stellen Sie das Sprite auf `spr_paddle_left` ein
3. **Aktivieren Sie das Kontrollkästchen "Solid"**

**Tastaturereignisse für die Bewegung hinzufügen:**

**Ereignis: Taste W drücken**
1. Ereignis hinzufügen → Tastatur → W drücken
2. Aktion hinzufügen: **Bewegen** → **Vertikale Geschwindigkeit setzen**
3. Setzen Sie die vertikale Geschwindigkeit auf `-8` (bewegt sich nach oben)

**Ereignis: Taste W loslassen**
1. Ereignis hinzufügen → Tastatur → W loslassen
2. Aktion hinzufügen: **Bewegen** → **Vertikale Geschwindigkeit setzen**
3. Setzen Sie die vertikale Geschwindigkeit auf `0` (stoppt die Bewegung)

**Ereignis: Taste S drücken**
1. Ereignis hinzufügen → Tastatur → S drücken
2. Aktion hinzufügen: **Bewegen** → **Vertikale Geschwindigkeit setzen**
3. Setzen Sie die vertikale Geschwindigkeit auf `8` (bewegt sich nach unten)

**Ereignis: Taste S loslassen**
1. Ereignis hinzufügen → Tastatur → S loslassen
2. Aktion hinzufügen: **Bewegen** → **Vertikale Geschwindigkeit setzen**
3. Setzen Sie die vertikale Geschwindigkeit auf `0` (stoppt die Bewegung)

**Ereignis: Kollision mit obj_wall**
1. Ereignis hinzufügen → Kollision → obj_wall
2. Aktion hinzufügen: **Bewegen** → **Abprallen** (keine Konfiguration nötig
   — es prallt immer von soliden Objekten ab)

### 4.2 Rechter Schläger (Spieler 2)

1. Erstellen Sie ein neues Objekt mit dem Namen `obj_paddle_right`
2. Stellen Sie das Sprite auf `spr_paddle_right` ein
3. **Aktivieren Sie das Kontrollkästchen "Solid"**

**Tastaturereignisse für die Bewegung hinzufügen:**

**Ereignis: Taste Pfeil oben drücken**
1. Ereignis hinzufügen → Tastatur → Pfeil oben drücken
2. Aktion hinzufügen: **Bewegen** → **Vertikale Geschwindigkeit setzen**
3. Setzen Sie die vertikale Geschwindigkeit auf `-8`

**Ereignis: Taste Pfeil oben loslassen**
1. Ereignis hinzufügen → Tastatur → Pfeil oben loslassen
2. Aktion hinzufügen: **Bewegen** → **Vertikale Geschwindigkeit setzen**
3. Setzen Sie die vertikale Geschwindigkeit auf `0`

**Ereignis: Taste Pfeil unten drücken**
1. Ereignis hinzufügen → Tastatur → Pfeil unten drücken
2. Aktion hinzufügen: **Bewegen** → **Vertikale Geschwindigkeit setzen**
3. Setzen Sie die vertikale Geschwindigkeit auf `8`

**Ereignis: Taste Pfeil unten loslassen**
1. Ereignis hinzufügen → Tastatur → Pfeil unten loslassen
2. Aktion hinzufügen: **Bewegen** → **Vertikale Geschwindigkeit setzen**
3. Setzen Sie die vertikale Geschwindigkeit auf `0`

**Ereignis: Kollision mit obj_wall**
1. Ereignis hinzufügen → Kollision → obj_wall
2. Aktion hinzufügen: **Bewegen** → **Abprallen** (keine Konfiguration nötig
   — es prallt immer von soliden Objekten ab)

![obj_paddle_left's Object Events panel: Keyboard (held) and Keyboard Release with W/S, plus Collision with obj_wall (Bounce). obj_paddle_right is the same with the Up/Down arrows](images/tutorial-pong-04-paddle-objects.png)

---

## Schritt 5: Erstellen Sie das Ball-Objekt

1. Erstellen Sie ein neues Objekt mit dem Namen `obj_ball`
2. Stellen Sie das Sprite auf `spr_ball` ein

**Ereignis: Erstellen**
1. Ereignis hinzufügen → Erstellen
2. Aktion hinzufügen: **Bewegen** → **Losbewegen (Richtung)**
3. Wählen Sie im 3×3-Richtungsraster ein diagonales Feld (nicht gerade oben
   oder unten)
4. Setzen Sie die Geschwindigkeit auf `6`

**Ereignis: Kollision mit obj_paddle_left**
1. Ereignis hinzufügen → Kollision → obj_paddle_left
2. Aktion hinzufügen: **Bewegen** → **Abprallen** (keine Konfiguration nötig
   — es prallt immer von soliden Objekten ab)

**Ereignis: Kollision mit obj_paddle_right**
1. Ereignis hinzufügen → Kollision → obj_paddle_right
2. Aktion hinzufügen: **Bewegen** → **Abprallen** (keine Konfiguration nötig
   — es prallt immer von soliden Objekten ab)

**Ereignis: Kollision mit obj_wall**
1. Ereignis hinzufügen → Kollision → obj_wall
2. Aktion hinzufügen: **Bewegen** → **Abprallen** (keine Konfiguration nötig
   — es prallt immer von soliden Objekten ab)

![obj_ball's Object Events panel: Create (Start Moving), and Collision with obj_paddle_left, obj_paddle_right and obj_wall (each a Bounce)](images/tutorial-pong-05-ball-object.png)

---

## Schritt 6: Erstellen Sie die Tor-Objekte

Tore sind unsichtbare Bereiche hinter jedem Schläger. Wenn der Ball ein Tor erreicht, erzielt der gegnerische Spieler einen Punkt.

### 6.1 Linkes Tor

1. Erstellen Sie ein neues Objekt mit dem Namen `obj_goal_left`
2. Stellen Sie das Sprite auf `spr_goal` ein
3. **Deaktivieren Sie "Sichtbar"** - das Tor sollte unsichtbar sein
4. **Aktivieren Sie "Solid"**

### 6.2 Rechtes Tor

1. Erstellen Sie ein neues Objekt mit dem Namen `obj_goal_right`
2. Stellen Sie das Sprite auf `spr_goal` ein
3. **Deaktivieren Sie "Sichtbar"**
4. **Aktivieren Sie "Solid"**

### 6.3 Tor-Kollisionsereignisse zum Ball hinzufügen

`global.p1score`/`global.p2score` sind benutzerdefinierte, benannte
Variablen, eine pro Spieler — die eingebaute Aktion **Punkte setzen** passt
hier nicht, da sie immer den einen eingebauten Punktestand schreibt und
keine Möglichkeit bietet, einen Variablennamen anzugeben. **Variable
setzen** ist die richtige Aktion für eine benutzerdefinierte benannte
Variable und unterstützt einen `global`-Gültigkeitsbereich:

Gehen Sie zurück zu `obj_ball` und fügen Sie diese Ereignisse hinzu:

**Ereignis: Kollision mit obj_goal_left**
1. Ereignis hinzufügen → Kollision → obj_goal_left
2. Aktion hinzufügen: **Bewegen** → **Zu Startposition springen** (setzt den Ball zurück)
3. Aktion hinzufügen: **Punkte/Leben/Gesundheit** → **Variable setzen**
   - Variable: `p2score`
   - Wert: `1`
   - Gültigkeitsbereich: `global`
   - Aktivieren Sie "Relativ" (addiert 1 zur aktuellen Punktzahl)

**Ereignis: Kollision mit obj_goal_right**
1. Ereignis hinzufügen → Kollision → obj_goal_right
2. Aktion hinzufügen: **Bewegen** → **Zu Startposition springen**
3. Aktion hinzufügen: **Punkte/Leben/Gesundheit** → **Variable setzen**
   - Variable: `p1score`
   - Wert: `1`
   - Gültigkeitsbereich: `global`
   - Aktivieren Sie "Relativ"

![obj_ball after Step 6: the two paddle/wall bounces from Step 5 plus Collision with obj_goal_left and obj_goal_right (Jump to Start + Set Variable). obj_goal_left/obj_goal_right themselves have no events -- they're invisible, solid, shown here in green only so the placement reads](images/tutorial-pong-06-goal-objects.png)

---

## Schritt 7: Erstellen Sie das Punkteanzeige-Objekt

1. Erstellen Sie ein neues Objekt mit dem Namen `obj_score`
2. Kein Sprite erforderlich

**Ereignis: Erstellen**
1. Ereignis hinzufügen → Erstellen
2. Aktion hinzufügen: **Punkte/Leben/Gesundheit** → **Variable setzen**
   - Variable: `p1score`, Wert: `0`, Gültigkeitsbereich: `global`
3. Aktion hinzufügen: **Punkte/Leben/Gesundheit** → **Variable setzen**
   - Variable: `p2score`, Wert: `0`, Gültigkeitsbereich: `global`

**Ereignis: Zeichnen**
1. Ereignis hinzufügen → Zeichnen
2. Aktion hinzufügen: **Spiel** → **Text zeichnen**
   - Text: `Spieler 1:`
   - X: `10`
   - Y: `10`
3. Aktion hinzufügen: **Zeichnen** → **Variable zeichnen**
   - Variable: `global.p1score`
   - X: `100`
   - Y: `10`
4. Aktion hinzufügen: **Spiel** → **Text zeichnen**
   - Text: `Spieler 2:`
   - X: `10`
   - Y: `30`
5. Aktion hinzufügen: **Zeichnen** → **Variable zeichnen**
   - Variable: `global.p2score`
   - X: `100`
   - Y: `30`

![obj_score's Object Events panel: Create (two Set Variable actions) and Draw (two Draw Text + two Draw Variable actions), with no sprite set](images/tutorial-pong-07-score-object.png)

---

## Schritt 8: Entwerfen Sie den Raum

1. Klicken Sie mit der rechten Maustaste auf **Räume** und wählen Sie **Raum erstellen**
2. Geben Sie ihm den Namen `room_pong`
3. Stellen Sie die Raumgröße ein (z. B. 640x480)

**Platzieren Sie die Objekte:**

1. **Wände**: Platzieren Sie `obj_wall`-Instanzen entlang der oberen und unteren Kanten des Raumes
2. **Linker Schläger**: Platzieren Sie `obj_paddle_left` in der Nähe der linken Kante, vertikal zentriert
3. **Rechter Schläger**: Platzieren Sie `obj_paddle_right` in der Nähe der rechten Kante, vertikal zentriert
4. **Ball**: Platzieren Sie `obj_ball` in der Mitte des Raumes
5. **Tore**:
   - Platzieren Sie `obj_goal_left`-Instanzen entlang der linken Kante (hinter wo der Schläger ist)
   - Platzieren Sie `obj_goal_right`-Instanzen entlang der rechten Kante
6. **Punkteanzeige**: Platzieren Sie `obj_score` überall (es hat keine Grafik, es zeichnet nur Text)

**Raumlayout-Beispiel:**
```
[WALL WALL WALL WALL WALL WALL WALL WALL WALL WALL]
[GOAL]  [PADDLE_L]            [BALL]            [PADDLE_R]  [GOAL]
[GOAL]  [PADDLE_L]                              [PADDLE_R]  [GOAL]
[GOAL]                                                      [GOAL]
[WALL WALL WALL WALL WALL WALL WALL WALL WALL WALL]
```

![The Room Editor for room_pong: tan wall rows across the top and bottom, green goal columns down the left and right edges, the blue and red paddles near each side, the ball in the centre, and obj_score just inside the top wall](images/tutorial-pong-08-room.png)

---

## Schritt 9: Testen Sie Ihr Spiel!

1. Klicken Sie auf **Ausführen** oder drücken Sie **F5**, um Ihr Spiel zu testen
2. Spieler 1 verwendet **W** (nach oben) und **S** (nach unten)
3. Spieler 2 verwendet **Pfeil oben** und **Pfeil unten**
4. Versuchen Sie, den Ball über den Schläger des Gegners zu treffen!

---

## Verbesserungen (Optional)

### Geschwindigkeitserhöhung
Machen Sie den Ball bei jedem Schlägertreffer schneller. `speed` lässt sich
hierfür nicht direkt verwenden — in dieser Engine ist das die
*Animationsrate* des Sprites, nicht die Bewegungsgeschwindigkeit — verfolgen
Sie die Ballgeschwindigkeit stattdessen in einer benutzerdefinierten
Variable:

1. Fügen Sie im **Erstellen**-Ereignis von `obj_ball` direkt nach der
   Aktion Losbewegen (Richtung) **Punkte/Leben/Gesundheit** → **Variable setzen** hinzu
   (Variable: `ball_speed`, Wert: `6`).
2. Fügen Sie in jedem Schläger-Kollisionsereignis nach der Abprallen-Aktion
   **Punkte/Leben/Gesundheit** → **Variable setzen** hinzu (Variable: `ball_speed`, Wert:
   `0.5`, "Relativ" aktiviert), dann **Bewegen** → **Geschwindigkeit
   setzen** mit Wert `self.ball_speed`, um die neue Geschwindigkeit bei
   gleichbleibender Richtung anzuwenden (Abprallen hat sie bereits
   umgekehrt).

### Soundeffekte
Fügen Sie Sounds hinzu, wenn:
- Der Ball einen Schläger trifft
- Der Ball eine Wand trifft
- Ein Spieler einen Punkt erzielt

### Gewinnbedingung
Fügen Sie eine Überprüfung im Zeichnen-Ereignis hinzu:
- Wenn `global.p1score >= 10`, zeigen Sie "Spieler 1 gewinnt!" an
- Wenn `global.p2score >= 10`, zeigen Sie "Spieler 2 gewinnt!" an

---

## Fehlerbehebung

| Problem | Lösung |
|---------|--------|
| Der Ball geht durch den Schläger | Stellen Sie sicher, dass Schläger "Solid" aktiviert haben |
| Der Schläger stoppt nicht an den Wänden | Fügen Sie ein Kollisionsereignis mit obj_wall hinzu |
| Die Punkte werden nicht aktualisiert | Überprüfen Sie, dass die Variablennamen genau übereinstimmen (global.p1score, global.p2score) |
| Der Ball bewegt sich nicht | Überprüfen Sie, dass das Erstellen-Ereignis die Bewegungsaktion hat |

---

## Das haben Sie gelernt

Glückwunsch! Sie haben ein komplettes Zwei-Spieler-Pong-Spiel erstellt! Sie haben gelernt:

- Wie man Tastatureingaben für zwei verschiedene Spieler verarbeitet
- Wie man Tastenlos-Ereignisse verwendet, um die Bewegung zu stoppen
- Wie man Objekte zum Abprallen bringt
- Wie man globale Variablen zur Verfolgung von Punkten verwendet
- Wie man Text und Variablen auf dem Bildschirm anzeigt

---

## Siehe auch

- [Anfänger-Vorgabe](Beginner-Preset_de) - Übersicht über Anfänger-Funktionen
- [Anleitung: Breakout](Tutorial-Breakout_de) - Ein Brick-Breaker-Spiel erstellen
- [Ereignis-Referenz](Event-Reference_de) - Komplette Ereignisdokumentation
- [Vollständige Aktions-Referenz](Full-Action-Reference_de) - Alle verfügbaren Aktionen
