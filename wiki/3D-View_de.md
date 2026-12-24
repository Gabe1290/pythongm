# 3D-Ansicht (First-Person-Raycast-Rendering)

*[Startseite](Home_de) | [Vollständige Aktionsreferenz](Full-Action-Reference_de) | [Erweiterungen](Extensions_de)*

---

PyGameMaker kann einen Raum als **First-Person-3D-Ansicht im Doom/Wolfenstein-Stil**
darstellen statt als gewohnte Draufsicht — Wände als vertikale Streifen, ein
texturierter oder farbiger Boden und eine Decke, ein optionaler schwenkender
Himmel und Billboard-Sprites für Sammelobjekte und Monster. Die *Logik* des Spiels
(Bewegung, Kollisionen, Ereignisse) bleibt unverändert; es ändert sich nur, **wie**
der Raum **gezeichnet** wird.

Dies stellt die integrierte **2.5D-Raycast**-[Erweiterung](Extensions_de) bereit,
die standardmäßig aktiviert ist. Sie wird in alle drei Ziele exportiert —
Desktop, HTML5 und Kivy/Android — sodass ein First-Person-Spiel überall gleich
läuft.

Die mitgelieferten Beispiele **`raycast_1`–`raycast_4`** sind vollständige,
spielbare Beispiele (ein einfaches Labyrinth, ein zweistufiges Spiel mit
Sammelobjekten und einem Monster, eine Variante mit Gesundheit und Verbandskästen
sowie eine Vorführung einer Statusleiste im DOOM-Stil).

---

## Wie es funktioniert

- Ein Raum wird zur First-Person-Ansicht, wenn ein Objekt die Aktion
  **Raycast-Ansicht aktivieren** ausführt (meist in seinem Ereignis **Erstellen**).
  Dieses Objekt ist standardmäßig die **Kamera** — seine Position ist der
  Blickpunkt und sein `facing_angle` die Blickrichtung.
- **Wände sind Ihre soliden Instanzen.** Der Renderer leitet dünne Wand-*Kanten*
  aus jedem soliden Objekt im Raum ab, auf einem Gitter, dessen Größe der
  Aktionsparameter `cell_size` ist (Standard 32 — die Größe, die alle
  `maze_*`/`raycast_*`-Beispiele verwenden). Ein solides Objekt mit Wand-Sprite
  texturiert die Wand; andernfalls wird eine einfarbige `wall_color` verwendet.
- **Die Kamera dreht sich**, indem `facing_angle` geändert wird (siehe
  **Blickwinkel setzen**), und bewegt sich mit den üblichen Bewegungsaktionen
  (z. B. `set_direction_speed` mit `direction = "facing_angle"`, um geradeaus zu
  gehen).
- **Nicht-solide Instanzen mit Sprite** (Ziele, Sammelobjekte, Monster) werden
  als der Kamera zugewandte **Billboards** gezeichnet, korrekt durch Wände
  verdeckt.

---

## Die Aktionen (Kategorie **3D-Ansicht**)

| Aktion | Was sie tut |
|--------|-------------|
| **Raycast-Ansicht aktivieren** (`enable_raycast_view`) | Schaltet den aktuellen Raum in die First-Person-Ansicht (oder zurück) und konfiguriert die Kamera: `camera_object`, `fov`, `render_distance`, `cell_size`, Farben und Texturen von Wand/Boden/Decke, eine optionale `sky_texture`, `viewport_height` (ein DOOM-Leistenrahmen), `wall_height` (Höhe von Wänden und Decke in Zellen, Standard 1,5) und `max_step` (die höchste besteigbare Stufe in Pixeln, Standard 12). |
| **Blickwinkel setzen** (`set_facing_angle`) | Dreht die Kamera. Winkel in GameMaker-Grad (0 = rechts, 90 = oben); `relative` addiert zum aktuellen Blickwinkel. |
| **Minikarte zeichnen** (`draw_minimap`) | Zeichnet eine nach Norden ausgerichtete Minikarte der Wände des Raums mit einer „Sie sind hier“-Markierung. Eine HUD-Aktion — in ein Ereignis **Zeichnen** setzen. |
| **Bodenhöhe festlegen** (`set_floor_height`) | Macht diese Instanz zu einer **Stufe**: Die Gitterzellen unter ihrem Sprite werden zu erhöhtem Boden dieser Höhe (Pixel). In das Ereignis **Erstellen** eines nicht-soliden Objekts setzen. Optionale Texturen für Oberseite und Seiten. Siehe *Treppen und Plattformen* unten. |
| **Deckenhöhe festlegen** (`set_ceiling_height`) | Senkt die **Decke** über den Gitterzellen unter dem Sprite dieser Instanz (eine Höhe in Pixeln über dem Boden). In das Ereignis **Erstellen** eines nicht-soliden Objekts setzen. Optionale Textur. Siehe *Niedrige Decken und nahtlose Sprünge* unten. |
| **Bodentextur festlegen** (`set_floor_texture`) | Gibt dem **Boden** unter dem Sprite dieser Instanz eine eigene Textur, auf Bodenhöhe (ein Teppich, eine Pfütze, eine geflieste Halle). In das Ereignis **Erstellen** eines nicht-soliden Objekts setzen. Siehe *Bodentexturen nach Bereich* unten. |
| **Nahtlos in einen Raum wechseln** (`go_to_room_seamlessly`) | Wechselt den Raum ohne Überblendung und ohne sichtbaren Sprung: Die Kamera landet im selben Abstand zu einem Markierungsobjekt, das in beiden Räumen steht, und behält Blickrichtung, Geschwindigkeit, gehaltene Tasten und Blickhöhe. Siehe *Niedrige Decken und nahtlose Sprünge* unten. |
| **Sprite-Rotation festlegen** (`set_billboard_rotation`) | Gibt einem Billboard mehrere Einzelbilder je Blickwinkel, sodass es seine Seiten zeigt, wenn man um es herumgeht. |
| **DOOM-HUD zeichnen** (`draw_doom_hud`) | Zeichnet eine untere Statusleiste im DOOM-Stil: Gesundheitsbalken + Zahl, ein auf die Gesundheit reagierendes Gesicht, Punktzahl, Leben und einen Zielzähler. Passt zu `viewport_height` von `enable_raycast_view`. |

Siehe die [Vollständige Aktionsreferenz](Full-Action-Reference-3D-View-Actions_de) für
alle Parameter.

---

## Eine minimale First-Person-Steuerung

Im Spielerobjekt:

- **Erstellen:** `Raycast-Ansicht aktivieren` (lassen Sie `camera_object` leer,
  damit der Spieler die Kamera *ist*).
- **Tastatur Links / Rechts:** `Blickwinkel setzen` mit aktiviertem `relative`
  (z. B. ±3°).
- **Tastatur Oben:** `Richtung und Geschwindigkeit setzen` mit
  `direction = facing_angle` und einer kleinen Geschwindigkeit, um vorwärtszugehen.

Bauen Sie den Raum aus soliden Wandobjekten auf einem 32-Pixel-Gitter, genau wie
die `maze_*`-Beispiele — der Raycaster verwandelt diese Wände in die 3D-Korridore.

---

## Treppen und Plattformen

Eine **Stufe** ist ein gewöhnliches Objekt, das *nicht solide* ist, mit
**Bodenhöhe festlegen** in seinem Ereignis **Erstellen** (`height` in Pixeln). Jede
Gitterzelle unter seinem Sprite wird zu erhöhtem Boden; setzen Sie Stufen wie Wände
auf das Gitter — ein Objekt pro Höhe ist der einfache Weg (`obj_step_8`,
`obj_step_16`, …).

- **Steigen:** Alles, was sich bewegt (der Spieler, Monster), kann eine Stufe von
  höchstens **Max. Stufe** Pixeln hinaufgehen (bei Raycast-Ansicht aktivieren,
  Standard 12); eine höhere Stufe hält es wie eine Wand auf, und es gleitet daran
  entlang. **Hinunter**gehen ist immer erlaubt. Die Ansicht hebt und senkt sich
  weich.
- **Kopffreiheit:** Erhöhen Sie **Wandhöhe** (z. B. `3`) — beim Standardwert 1,5
  ist unter der Decke nur Platz für 20 px Boden (höhere Böden werden begrenzt).
- **Zwei Variablen an jeder bewegten Instanz:** `raycast_step_blocked` (1 in einem
  Frame, in dem eine Stufe zu hoch war — eine verweigerte Stufe löst kein Ereignis
  aus, also kann ein Monster sie in **Schrittende** mit *Variable testen* prüfen, um
  umzukehren) und `raycast_floor_z` (die Bodenhöhe darunter).
- Sammelobjekte und Monster stehen auf dem Boden ihrer Zelle, und Stufen verdecken,
  was hinter ihnen liegt. Die Minikarte schattiert erhöhte Zellen nach Höhe.

Das Beispiel **raycast_5** (*2.5 D — Level 5*) ist ein kleines Level rund um
Treppen. Treppen funktionieren in Desktop-, HTML5- und Kivy-Exporten (Android/iOS).

---

## Bodentexturen nach Bereich

**Bodentextur** bei Raycast-Ansicht aktivieren bedeckt den ganzen Boden. Um einem
Teil davon **auf Bodenhöhe** ein anderes Aussehen zu geben, erstellen Sie ein
Objekt, das *nicht solide* ist, mit **Bodentextur festlegen** in seinem Ereignis
**Erstellen** (`texture`: ein Sprite). Jede Gitterzelle unter seinem Sprite verwendet
stattdessen dieses Sprite — setzen Sie diese Objekte wie Wände auf das Gitter. Wo
sich zwei überlappen, gewinnt das später platzierte. Sie sind flach: Man geht über
sie, sie verdecken nichts und werden nie als Sprites gezeichnet.

Eine erhöhte Zelle (eine Stufe) behält ihre eigene **Textur oben** (leer = die
Bodentextur des Raums), nicht die Fläche darunter. Funktioniert in Desktop-, HTML5-
und Kivy-Exporten (Android/iOS).

---

## Niedrige Decken und nahtlose Sprünge

Die 2.5D-Ansicht kann keinen Boden über einen anderen Boden legen, daher verbergen
zwei Tricks aus Spielen der Doom-Zeit diese Grenze.

**Eine niedrige Decke.** **Deckenhöhe festlegen** (`height` in Pixeln über dem Boden,
eine optionale Textur) im Ereignis **Erstellen** eines nicht-soliden Objekts senkt die
Decke über jeder Gitterzelle unter seinem Sprite: ein Tunnel, eine Nische, ein
Durchgang. Wo eine niedrigere Decke beginnt, sieht man einen **Sturz** (die
Wandtextur hängt herab), und Billboards dahinter verlieren ihre oberen Zeilen. Eine
Decke ist nie niedriger als der Boden der Zelle plus Augenhöhe plus 4 px, sodass man
in jeder Zelle stehen kann; die Ansicht senkt sich passend, wenn man in einen
niedrigen Tunnel geht. Jede bewegte Instanz liest `raycast_ceiling_z` (die Decke
über ihr) neben `raycast_floor_z`.

**Ein nahtloser Sprung.** **Nahtlos in einen Raum wechseln** nimmt einen `room` und
ein `marker`-Objekt. Setzen Sie eine Instanz des Markierungsobjekts in **jeden** Raum,
an dieselbe Stelle der Geometrie, die beide Räume teilen. Die Kamera kommt im anderen
Raum im selben Abstand zur Markierung an, mit derselben Blickrichtung, derselben
Geschwindigkeit, denselben gehaltenen Tasten und derselben Blickhöhe; kein Frame
wird am eigenen Start des neuen Raums gezeichnet, und es gibt weder Überblendung
noch Pause. Zwei Räume, die um eine Verbindungsstelle passend gebaut sind, wirken
dann wie ein Ort — „unter der Plattform“ kann ein zweiter Raum sein. Lösen Sie die
Aktion durch eine Kollision mit einem unsichtbaren Tor-Objekt aus, und halten Sie ein
Tor von der Stelle fern, an der der *andere* Raum Sie ankommen lässt. Fehlen der Raum
oder eine Markierung, wird daraus ein gewöhnlicher Raumwechsel.

Das Beispiel **raycast_6** (*2.5 D — Level 6*) verwendet beides. Niedrige Decken und
der nahtlose Sprung funktionieren in Desktop-, HTML5- und Kivy-Exporten
(Android/iOS).

---

## Hinweise und Grenzen

- Die HUD-Aktionen (`draw_minimap`, `draw_doom_hud` sowie die üblichen
  `draw_score` / `draw_lives` / `draw_text`) werden **über** das
  First-Person-Bild gelegt, in Bildschirmkoordinaten.
- Wände und Stufen werden in jedem Frame neu aufgebaut, sodass eine Wand oder Stufe,
  die während des Spiels erstellt oder zerstört wird (eine Tür, eine Brücke), sofort
  erscheint.
- Es gibt eine Deckenhöhe pro Raum (Wandhöhe), kein Hoch- oder Runterschauen, kein
  Springen und keine Schrägen — bauen Sie Rampen aus kleinen Stufen.
- Ist die 2.5D-Raycast-Erweiterung **deaktiviert**, wird ein Raum, der die
  Ansicht aktiviert, einfach als Draufsicht dargestellt, und die IDE warnt Sie
  beim Laden — siehe [Erweiterungen](Extensions_de).

---

## Siehe auch

- [Erweiterungen](Extensions_de) — wie die 3D-Ansicht ausgeliefert wird und wie man sie abschaltet
- [Vollständige Aktionsreferenz](Full-Action-Reference-3D-View-Actions_de) — alle Aktionen der 3D-Ansicht im Detail
- [Raum-Editor](Raum_Editor_de) — das Platzieren der Wandobjekte, aus denen die Ansicht aufgebaut wird

## Tutorials

Das Tutorial-Fenster der IDE enthält eine 2.5D-Reihe mit vier Lektionen: Erste Schritte, Texturen/Himmel/Boden, Ziele/Edelsteine/Monster und HUD/Minikarte (Lektionen 11–14). In der Anfänger-Edition sind sie ausgeblendet.
