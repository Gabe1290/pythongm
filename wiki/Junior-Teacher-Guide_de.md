# PyGameMaker Junior: Lehrerhandbuch

*[Startseite](Home_de) | [Lehrmaterial](Teacher-Resources) (englisch)*

---

## Was Junior ist

Junior ist eine vereinfachte Edition von PyGameMaker für Schülerinnen und Schüler von etwa
8 bis 9 Jahren. Es ist dasselbe Programm mit denselben Projektdateien wie die anderen
Editionen. Es blendet nur Dinge aus, sodass sich ein in Junior erstelltes Projekt ganz normal
in Beginner, Advanced oder Development öffnet, und umgekehrt.

## Einschalten

1. Öffnen Sie **Werkzeuge > Einstellungen > Allgemein > IDE-Edition** und wählen Sie **Junior**.
2. Klicken Sie auf OK und **starten Sie die IDE neu**. Aussehen, Schrift und Menüs werden
   beim Start übernommen.
3. Um zurückzuwechseln, wiederholen Sie die Schritte und wählen eine andere Edition. Die
   Einstellungen bleiben deshalb auch in Junior im Menü Werkzeuge.

Hinweise:
- **Gemeinsam genutzte Computer:** Die Edition ist eine Einstellung pro Benutzer. Wenn Sie
  viele Rechner einrichten, setzen Sie `"edition": "junior"` in `.pygamemaker/config.json`
  im Home-Ordner des Benutzers.
- **Design und Schrift:** Wenn auf einem Rechner jemand einmal Design oder Schrift in den
  Einstellungen geändert hat, hat diese Wahl Vorrang vor der größeren Schrift und dem
  kontrastreichen Design von Junior. Setzen Sie sie dort zurück, wenn der Rechner unverändert
  aussieht.
- **Blockly-Werkzeugleiste:** Die Blockauswahl von Junior gilt für **neue** Projekte. Ein
  bestehendes Projekt behält die Blockauswahl, mit der es gespeichert wurde. Ein Wechsel der
  Edition in den Einstellungen wendet die Blockauswahl der neuen Edition auch auf das offene
  Projekt an.

## Was die Schülerinnen und Schüler sehen

| Bereich | In Junior |
|---|---|
| Aussehen | Größere Schrift, größere Symbole in der Werkzeugleiste, kontrastreiches Design |
| Menü Datei | Neu, Öffnen, Speichern, Speichern unter, Schließen, Zuletzt geöffnet, **Als HTML5 exportieren**, Beenden |
| Menü Ressourcen | Sprite, Sound, Hintergrund importieren; **Sprite erstellen**, Objekt, Raum |
| Menü Erstellen | **Spiel testen** |
| Menü Werkzeuge | Einstellungen, Gelöschte Assets wiederherstellen, Sprache |
| Objekteditor | **Nur Blockly.** Kein Tab Ereignisliste, kein Tab Code-Editor |
| Blockly-Werkzeugleiste | 46 Blöcke, genau die, die die Junior-Tutorials verwenden |
| Rechtsklick in Blockly | Kopieren und Löschen auf Blöcken; Rückgängig, Wiederholen und Aufräumen auf der Arbeitsfläche |
| Export | Nur HTML5 |

Absichtlich ausgeblendet: andere Exporte (Desktop, Android, Kivy, Zip), GameMaker-Import,
Einstellungen zum automatischen Speichern, Projekteinstellungen, Suchen und Ersetzen, Skripte
und Schriftarten, Objekt- und Raumpakete, Debuggen und Erstellen, Aktionsblöcke konfigurieren
und die Wartungswerkzeuge.

Weiterhin sichtbar: das kleine Ereignisfeld „Standard“ links im Objekteditor. Es zeigt die
Ereignisse, die Blockly erzeugt. Die Schülerinnen und Schüler können es ignorieren.

## Vorgeschlagener Stundenablauf (etwa 60 Minuten)

| Zeit | Aktivität |
|---|---|
| 0-10 | Rundgang: Werkzeugleiste, Ressourcen, Spielknopf. Ein Beispiel im Willkommen-Tab öffnen und F5 drücken |
| 10-25 | Schülerblatt, Teile 1 bis 3: ein Projekt beginnen, dann ein Sprite zeichnen |
| 25-45 | Teile 4 und 5: ein Objekt bewegen, einen Raum bauen, spielen |
| 45-55 | Teil 6: als HTML5 exportieren und im Browser öffnen |
| 55-60 | Teilen, und die Fragen „Denk darüber nach“ als Abschlusskarte |

Für eine 45-Minuten-Stunde: Teile 1 bis 5, und den Export beim nächsten Mal.

**Teil 7 (Bonus, freiwillig): Früchte sammeln.** Für Schülerinnen und Schüler, die früh fertig
sind: ein Objekt `obj_fruit`, das der Held durch Kollision einsammelt, mit angezeigten Punkten.
Es ist in den Zeiten oben nicht enthalten. Bieten Sie es als freie Arbeit an, sobald Teil 6
fertig ist, oder als Hausaufgabe, wenn die Zeit nicht reicht.

Nächste Lektionen: die Junior-Tutorials unter **Hilfe > Tutorials**: Erste Schritte mit
PyGameMaker, Dein erstes Spiel, Klassisches Pong, Breakout, Fruchtfusion, Obstkorb. Jedes hat ein eigenes Schülerblatt
und ein eigenes Lehrerhandbuch.

## Häufige Probleme

| Symptom | Ursache und Lösung |
|---|---|
| Objekt bewegt sich nicht | Kein Block unter dem Ereignis, oder das Objekt ist nicht im Raum platziert |
| Held rutscht endlos weiter | Braucht **Tastatur: Keine Taste** mit **Bewegung stoppen** |
| Sprite nicht sichtbar | Beim Objekt ist kein Sprite gewählt |
| „Name bereits vergeben“ | Ein Sprite mit diesem Namen gibt es schon. Einen anderen Namen wählen |
| Ein Name wird abgelehnt | Buchstaben, Ziffern und Unterstriche verwenden, ohne Leerzeichen oder Sonderzeichen |
| Aus Versehen gelöscht | Werkzeuge > Gelöschte Assets wiederherstellen |
| Graues Spielfenster | Oft ein langsamer Computer oder einer mit wenig Speicher. Warten, dann erneut versuchen |
| Punkte steigen nicht (Teil 7) | Das Kollisionsereignis muss bei **obj_hero** sein (nicht bei obj_fruit), mit obj_fruit in der Auswahlliste |
| Exportiertes Spiel braucht Internet | Spiele mit Python-Code laden eine Laufzeitumgebung online. Wenn danach gefragt wird, wählen, sie für die Offline-Nutzung mitzupacken |
| Ein Beispiel nutzt einen Block, den die Schülerinnen und Schüler nicht finden | Beispiele können Blöcke außerhalb der Junior-Auswahl nutzen. Sie laufen trotzdem. Nur kann man diesen Block nicht erneut hinzufügen |

## Grenzen, die man kennen sollte

- Die Schülerinnen und Schüler können die Blöcke nicht hinzufügen, die Beginner hat und Junior
  nicht, zum Beispiel Schwerkraft setzen, Wenn Kollision und Warten, auch wenn ein Beispiel sie verwendet.
- Ein Sprite beginnt mit 32 mal 32 Pixeln. Im Sprite-Editor lässt es sich vergrößern.
- HTML5 ist der einzige Weg zum Teilen. Wer ein anderes Format braucht, kann die Edition auf
  Beginner umstellen und **Erstellen > Spiel exportieren...** verwenden.

## Arbeiten überprüfen

Lassen Sie sich von jeder Schülerin und jedem Schüler zeigen: ein selbst gezeichnetes Sprite,
ein Objekt, das sich bewegt, einen Raum und die exportierte `.html`-Datei, wie sie im Browser
läuft.
