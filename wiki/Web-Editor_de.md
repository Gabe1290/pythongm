# Web-Editor

*[Startseite](Home_de) | [Erste Schritte](Erste_Schritte_de) | [Spiele exportieren](Spiele_Exportieren_de)*

---

Der **PyGameMaker-Web-Editor** ist ein einfacheres PyGameMaker, das vollständig im Webbrowser läuft: Es muss
nichts installiert werden, und er funktioniert auf einem Schul-Chromebook. Er ist für die Stufen **Junior** und
**Anfänger** gedacht: Objekte mit Blöcken, Räume, Sprites und Hintergründe, die Sie zeichnen oder importieren,
Sounds und die ersten vier Lektionen. Projekte wechseln frei zwischen dem Web-Editor und dem Desktop-PyGameMaker.

## Öffnen

Der Web-Editor ist online unter **[gabe1290.github.io/pythongm](https://gabe1290.github.io/pythongm/)**. Wenn Ihre Lehrkraft Ihnen eine andere Adresse gibt (eine eigene Kopie der Schule), verwenden Sie diese. Lehrkräfte, die den Editor online stellen möchten, auf
einer Schulwebsite oder auf einem USB-Stick, finden die Einzelheiten in
[docs/WEB_HOSTING.md](https://github.com/Gabe1290/pythongm/blob/main/docs/WEB_HOSTING.md).

Der Editor lässt sich nicht durch einen Doppelklick auf seine Datei `index.html` öffnen; er muss von einer
Webadresse kommen.

## Der Aufbau

Der Editor ist wie das Desktop-PyGameMaker aufgebaut:

- **die Werkzeugleiste** oben: kleine Bilder, die ihren Namen zeigen, wenn die Maus darauf ruht, und ganz
  rechts ein ☰ **Menü** für Sprache und Design;
- **die Liste Ihres Projekts** links: Sprites, Sounds, Hintergründe, Objekte, Räume, Skripte und Schriftarten, mit einem Filterfeld,
  einem **+** zum Anlegen eines Sprites, Hintergrunds, Objekts, Raums, Skripts oder einer Schriftart und einem Menü per Rechtsklick oder langem Drücken;
- **die Editoren** in der Mitte, ein **Tab** je geöffnetem Sprite, Hintergrund, Objekt oder Raum, nach einem Tab **Willkommen**;
- **Eigenschaften** rechts: Name, Art und Vorschau des gewählten Elements, *Umbenennen* und *Löschen* (und, solange
  ein Raum geöffnet ist, seine Größe, Hintergrundfarbe und sein Hintergrundbild);
- **Tutorials** ganz rechts, wenn sie geöffnet sind, und unten eine Statusleiste.

Die Bereiche lassen sich durch Ziehen der Linien zwischen ihnen in der Größe ändern. Auf einem schmalen Bildschirm
(einem Tablet, unter etwa 1100 Pixel Breite) werden die Liste und der Bereich Eigenschaften eingeklappt und öffnen
sich über dem Editor über zwei zusätzliche Schaltflächen in der Werkzeugleiste.

## Auf einem Handy oder Tablet

Auf einem Handy ordnet sich der Editor so um, dass jeder Bildschirm passt:

- die Werkzeugleiste behält die Projektliste, *Projekt speichern*, *Spiel testen*, Eigenschaften und ☰ **Menü**; *Neues Projekt*, *Projekt öffnen*, *Als HTML5 exportieren…*, *Bilder oder Sounds importieren* und *Tutorials* wandern ins Menü;
- in einem Objekt klappen Sprite, Übergeordnet und die Kontrollkästchen hinter eine Schaltfläche **Eigenschaften ▸**, damit die Blöcke den Bildschirm bekommen;
- eine Lektion deckt den Editor ab: **Zurück zum Editor** legt sie weg, und **📖 Lektion zeigen** unten holt sie auf derselben Seite zurück;
- in den Zeichen-Editoren stehen Werkzeuge und Farben als Streifen über der Zeichnung (als Spalte daneben, wenn das Handy quer gehalten wird); die übrigen Einstellungen und die Einzelbilder liegen hinter **Mehr ▸**;
- in einem Raum setzt ein Finger Objekte; schalte **✋ Verschieben** ein, um dich mit einem Finger im Raum zu bewegen, oder nimm zwei Finger.

Ein Tablet behält das Layout des Computers, mit größeren Schaltflächen. Ein ganzes Spiel baut man am bequemsten auf einem Tablet oder Computer; ein Handy reicht für kleine Änderungen, die Lektionen und zum Spielen.

## Was Sie tun können

| | |
|---|---|
| **Neues Projekt** | Ein leeres Projekt beginnen (es enthält bereits einen Raum). |
| **Projekt öffnen** | Ein als `.zip` gespeichertes Projekt öffnen, vom Web-Editor oder vom Desktop-PyGameMaker. Sie können das `.zip` auch auf die Seite ziehen. |
| **Bilder oder Sounds importieren** | PNG-, JPG-, GIF-, BMP- oder WEBP-Bilder und WAV-, OGG-, MP3- oder M4A-Sounds hinzufügen (oder auf die Seite ziehen). Ein Bild wird zu einem Sprite (für einen Hintergrund *Bild importieren* im **+** neben Hintergründe verwenden); ein Sound wird zu einem Sound. |
| **Objekte** | Ein Klick auf seinen Namen (oder *Bearbeiten* in seinem Menü) öffnet ein Objekt mit zwei Tabs: **Blöcke** (dieselben Blockly-Blöcke wie am Desktop) und **Liste** (Ereignisse und Aktionen als Liste, mit ihren Einstellungen). Darüber wählen Sie das Sprite des Objekts und sein *Übergeordnet* (ein Objekt, von dem es Ereignisse und Kollisionen erbt) und kreuzen *Sichtbar*, *Fest* oder *Persistent* an. |
| **Räume** | Ein Klick öffnet den Raum: Objekt wählen und klicken, um es zu platzieren, ziehen zum Verschieben, Radierer oder rechte Maustaste zum Entfernen. Raster und Einrasten stehen über dem Raum; Größe, Hintergrundfarbe und Hintergrundbild (wiederholt oder gestreckt) in Eigenschaften. *Rückgängig* und *Wiederholen* funktionieren hier. |
| **Sprites** | *Neues Sprite zeichnen* (das **+** neben Sprites) oder auf eines klicken, um es zu öffnen. Zeichnen mit Stift, Radierer, Farbwähler, Füllen, Linie, Rechteck, Ellipse und Auswahl, in jeder Farbe, auch halbtransparent; Animationsbilder hinzufügen, kopieren, verschieben und abspielen; Geschwindigkeit, Ursprung und genaue Kollision einstellen; Größe ändern; rückgängig machen und wiederholen. |
| **Hintergründe** | *Neuen Hintergrund zeichnen* (640 x 480) oder einen importieren, mit denselben Werkzeugen. *Waagerecht kacheln* und *Senkrecht kacheln* einstellen, die Ränder mit *3 x 3 wiederholt* prüfen und ein Kachelraster festlegen. |
| **Skripte** | Das **+** neben Skripte erstellt ein Skript; ein Klick öffnet seinen Python-Code, wie im Skript-Editor der Desktop-Version (Tab rückt ein; Esc und dann Tab verlässt das Feld). *Skript ausführen* führt es aus, mit `argument0` bis `argument4`; wer ein Skript umbenennt, benennt es auch in *Skript ausführen* um. |
| **Schriftarten** | Das **+** neben Schriftarten erstellt eine Schriftart; ein Klick öffnet eine: *Schriftfamilie*, *Größe* (4 bis 200), *Fett* und *Kursiv*, mit einer Beispielzeile. Eine Schriftart nennt eine auf dem Computer installierte Schrift, wie im Schriftart-Editor der Desktop-Version; beim Umbenennen wird sie auch in *Zeichenschrift festlegen* umbenannt. |
| **▶ Spiel testen** | Startet das Spiel in der Mitte der Seite, mit Ihren neuesten Änderungen, auch ungespeicherten (F5 in einem Editor tut dasselbe). *Stopp* beendet es. |
| **Als HTML5 exportieren…** | Lädt das Spiel als eine einzige `.html`-Datei herunter: Jeder kann sie im Browser öffnen und spielen, ohne PyGameMaker. Es ist dieselbe Datei, die der HTML5-Export am Desktop erzeugt. |
| **Tutorials** | Die ersten vier Tutorials neben dem Editor, mit einer Schaltfläche *Bilder dieser Lektion hinzufügen*. Auf Englisch, Französisch, Deutsch, Spanisch, Italienisch, Polnisch, Portugiesisch, Russisch und Slowenisch sind sie für den Web-Editor selbst geschrieben: Jeder Schritt nennt seine Schaltflächen und Blockschubladen. In den anderen Sprachen sind es die Desktop-Lektionen, mit einem Hinweis, wie ihre Schritte hier gemacht werden. |
| **Sprache** | Im ☰ Menü: English, Français, Deutsch, Español, Italiano, Polski, Português, Русский, Slovenščina, Українська. |
| **Design** | Im ☰ Menü: *Standard*, *Hell* oder *Dunkel*, die drei des Desktops. Bis eines gewählt ist, folgt der Editor der hellen oder dunklen Einstellung des Computers; die Wahl wird in diesem Browser gespeichert. |

## Ihre Arbeit speichern

- **Der Editor bewahrt während der Arbeit einen Entwurf in diesem Browser auf** (*Automatisches Speichern: an*). Wird die
  Seite versehentlich geschlossen, bietet er beim nächsten Mal an, den Entwurf **wiederherzustellen**.
- **Der Entwurf bleibt in diesem Browser auf diesem Computer, unter dieser Adresse.** Um Ihre Arbeit zu behalten, sie
  mit nach Hause zu nehmen oder im Desktop-PyGameMaker zu öffnen, verwenden Sie **Projekt speichern** und behalten die Datei.
- Wenn der Editor *Automatisches Speichern ist hier nicht möglich* meldet (privates Surfen, manche Schuleinstellungen),
  speichern Sie oft ein `.zip`.
- Wer ein anderes Projekt öffnet, während das offene ungespeicherte Änderungen hat, wird zuerst gefragt.

## Ohne Internet verwenden

Nachdem Sie den Editor einmal mit Verbindung geöffnet haben, öffnet er sich unter derselben Adresse auch **ohne
Internet** und funktioniert: die Lektionen, jede Sprache, **▶ Spiel testen** und **Als HTML5 exportieren…**.

- Solange das Netz fehlt, erscheint in der Werkzeugleiste das Zeichen **Offline**. Das ☰ **Menü** zeigt *Offline
  verfügbar*, sobald der Editor bereit ist; bis dahin zeigt es *Noch nicht offline bereit*.
- **Auf diesem Gerät behalten** im ☰ Menü bittet den Browser, den Editor und Ihren Entwurf nicht zu entfernen, wenn
  der Speicher voll ist. Ein `.zip` zu speichern bleibt der sichere Weg, Ihre Arbeit aufzubewahren.
- **Spiele, die Python verwenden** (die Match-3-Beispiele und solche mit einem Skript, etwa *treasure*), brauchen einen Schritt mehr: Wählen Sie im ☰ Menü mit
  Verbindung *Python-Spiele offline nutzbar machen* (etwa 14 MB). Das Menü zeigt dann
  *Python-Spiele laufen auf diesem Gerät offline.*, und die Spiele, die Sie exportieren, tragen Python in sich.
- Wenn eine neue Version des Editors veröffentlicht wird, meldet ein Hinweis *Eine neue Version des Editors ist bereit.*
  Drücken Sie **Neu laden**, wann es Ihnen passt: Ihr Projekt und sein offener Tab kommen so zurück, wie sie waren.
- Innerhalb einer Seite einer anderen Website (der Editor zum Beispiel in Google Sites eingebettet) funktioniert er nur online.

## Installieren

Auf einem Chromebook oder in Chrome oder Edge auf einem Computer lässt sich der Editor als App installieren: über das
Installationssymbol rechts in der Adressleiste oder *Installieren* im ⋮-Menü des Browsers. Er öffnet sich dann in
einem eigenen Fenster über ein Symbol in der Ablage, teilt Ihren Entwurf mit der Seite und funktioniert wie sie ohne
Internet. Auf einem iPad: Teilen → *Zum Home-Bildschirm*.

## Zwischen Web-Editor und Desktop wechseln

Ein vom Web-Editor gespeichertes `.zip` öffnet sich unverändert im Desktop-PyGameMaker, und ein als `.zip`
gespeichertes Desktop-Projekt öffnet sich im Web-Editor. Der Web-Editor lehnt ein Projekt ab, das von einem neueren
PyGameMaker erstellt wurde, als er kennt, statt es zu beschädigen.

Manche Projekte verwenden Dinge, die der Web-Editor noch nicht hat. Sie öffnen sich trotzdem, laufen und werden zurückgespeichert, aber:
- **Erweiterungen** (3D-Ansicht, micro:bit, Thymio, Netzwerkspiele…) sind nicht verfügbar;
- ein Objekt, dessen Blöcke der Web-Editor nicht vollständig zeigen kann, öffnet sich im Tab *Blöcke* **gesperrt**,
  mit einer Meldung, was verloren ginge. Sein Tab *Liste* funktioniert weiterhin.

## Der Web-Stil auf dem Desktop

Der Desktop-PyGameMaker kann wie der Web-Editor aussehen und funktionieren, sodass eine Klasse beide mit denselben Lektionen nutzen kann.
Stelle unter *Werkzeuge → Einstellungen… → Aussehen* **Layout:** auf **Web-Stil** und starte PyGameMaker neu. Dann:
- hat die Werkzeugleiste die Schaltflächen des Web-Editors in derselben Reihenfolge, und die Menüs liegen im Menü **☰** ganz rechts;
- hat jede Kategorie des Ressourcenbaums ein **+** und zeigt, wie viele Ressourcen sie enthält, und ein Klick öffnet eine Ressource;
- hat der Eigenschaftenbereich **Umbenennen** und **Löschen**;
- öffnet sich ein Objekt auf seinem Tab **Blöcke**, mit **Liste** daneben und seinen Einstellungen in einer Zeile darüber.

**Klassisch**, die Voreinstellung, lässt den Desktop so, wie er immer war.

![Der Desktop-PyGameMaker im Layout Web-Stil, mit einem Objekt auf seinem Tab Blöcke](images/desktop-web-style.png)

**Vorschau auf Tablet oder Smartphone.** Im Web-Stil zeigt **☰ → Vorschau als** das Fenster in der Größe eines Tablets oder Smartphones. So kann eine Lehrkraft am Beamer zeigen, was die Schülerinnen und Schüler im Web-Editor auf ihren eigenen Geräten sehen. **Tablet** und **Smartphone** ordnen das Fenster wie der Web-Editor an: Der Asset-Baum und der Bereich Eigenschaften gleiten von der Seite herein, ein Smartphone behält eine einzige Reihe von Schaltflächen (die anderen wandern nach oben ins Menü **☰**), die Einstellungen eines Objekts klappen hinter **Eigenschaften ▸** zusammen, und eine Lektion deckt den Editor ab (**Zurück zum Editor**, **📖 Lektion zeigen**). **Smartphone quer** dreht es. Auf einem Smartphone spielt **Spiel testen** das Spiel des Web-Editors, mit seinen Pfeiltasten auf dem Bildschirm. Die Editoren für Räume, Sprites, Hintergründe, Sounds, Schriften und Skripte behalten das Desktop-Layout und lassen sich scrollen. **Computer** bringt das gewohnte Fenster zurück. Es ist eine Vorschau, kein Smartphone: Wie es sich anfühlt, prüft man auf einem echten Gerät.

## Was er (noch) nicht kann

- Sounds bearbeiten: Importieren Sie anderswo erstellte Sounds.
- Kacheln in einen Raum setzen oder mehr als einen Hintergrund darin (vorhandene werden angezeigt).
- Die Beispielspiele stehen nicht im Editor; öffnen Sie stattdessen das `.zip` eines Beispiels.
- Lektion 5 und folgende sowie die Funktionen der höheren Stufen.

## Gut zu wissen

- **Spiel testen** im Web-Editor verwendet dieselbe Spiel-Engine wie der HTML5-Export, nicht die des Desktops. Ein
  Spiel kann sich etwas anders verhalten als bei *Spiel testen* im Desktop-PyGameMaker.
- Spiele, die Python-Code ausführen (die Aktion *Code ausführen*, von den Match-3-Beispielen verwendet, oder *Skript ausführen*, von *treasure* verwendet), brauchen beim
  Start Internetzugang, es sei denn, dieses Gerät hat *Python-Spiele offline nutzbar machen* ausgeführt (siehe oben).
- Nichts, was Sie erstellen, wird irgendwohin gesendet: Ihre Projekte bleiben in Ihrem Browser und in den Dateien, die Sie speichern.
