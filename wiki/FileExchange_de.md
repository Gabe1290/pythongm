# Multiplayer per Dateiaustausch

*[Startseite](Home_de) | [Netzwerk](Network_de) | [Erweiterungen](Extensions_de)*

---

PyGameMaker kann ein Projekt auch in ein **rundenbasiertes Multiplayer-Spiel
verwandeln, das seinen Zustand über Dateien auf einem gemeinsamen Laufwerk
austauscht**, statt über eine Live-Netzwerkverbindung. Das passt gut zu einer
Schule, in der die direkte Verbindung von Rechner zu Rechner des
[LAN-Multiplayers](Network_de) von einer Firewall blockiert wird (häufig bei
einem verwalteten Netzwerkprofil „Öffentlich“), das gemeinsame Laufwerk der
Klasse aber schon für alle Rechner offen ist. Das stellt die Erweiterung
**Multiplayer per Dateiaustausch** bereit (siehe [Erweiterungen](Extensions_de)).

Das mitgelieferte Beispiel **`fichier_1`, „Dateiaustausch — Tic-Tac-Toe“**
ist ein vollständiges, spielbares Beispiel: Zwei Spieler sind abwechselnd am
Zug, jeder Zug wird in eine Datei auf dem gemeinsamen Laufwerk geschrieben und
vom anderen Rechner gelesen. Drücken Sie auf beiden Rechnern **Spiel testen**,
dann **H** zum Hosten auf dem einen und **J** zum Beitreten auf dem anderen.

Heute unterstützt: der **Desktop**-Export (pygame), als Host oder Client, und
der **Kivy/Android**-Export, ebenfalls als Host oder Client (die Sitzung ist
nur Lesen und Schreiben von Dateien, ein Telefon kann also beides). Zwei Dinge
bleiben auf einem Telefon dem Desktop vorbehalten: der Warteraum-Bildschirm
(`show_lobby` wird ignoriert) und `folder="auto"` (geben Sie den Ordner in der
Aktion an). Siehe „Warum nicht jeder Export“ unten zu HTML5 und dazu, was ein
Telefon begrenzt.

---

## Was anders ist als beim LAN-Multiplayer

Der [LAN-Multiplayer](Network_de) fragt eine Live-Socket-Verbindung etwa 60-mal
pro Sekunde ab — ideal für einen gemeinsamen Avatar, der sich flüssig durch
einen Raum bewegt, aber er braucht eine direkte Verbindung zwischen den
Rechnern, die manche Schulnetze ganz sperren.

Der Multiplayer per Dateiaustausch liest und schreibt stattdessen kleine Dateien
auf einem gemeinsamen Netzlaufwerk — demselben Laufwerk, das beide Rechner
schon für ihre eigenen Dateien nutzen und das fast immer offen bleibt, auch wenn
direkte Peer-to-Peer-Verbindungen es nicht sind. Er prüft etwa einmal pro
Sekunde auf einen neuen Zug, nicht einmal pro Bild, weil ein echtes Lesen oder
Schreiben auf einem Netzlaufwerk je nach Schulserver ein paar Millisekunden oder
viel länger dauern kann — eine flüssige, durchgehende Bewegung ist so nicht
möglich, nur ein **rundenbasiertes** Spiel: ein Quiz, Tic-Tac-Toe, Schiffe
versenken, ein Verhandlungsspiel — alles, bei dem ein Spieler handelt und dann
auf die anderen wartet.

**Nehmen Sie den LAN-Multiplayer, wenn** sich Avatare live bewegen sollen.
**Nehmen Sie den Multiplayer per Dateiaustausch, wenn** Runden genügen und Sie
eine Schul-Firewall umgehen müssen.

---

## Woher die Idee kommt

Den Zustand eines Spiels über Dateien statt über eine Live-Verbindung
auszutauschen, ist keine neue Idee — so funktionierte eine ganze Gattung von
Multiplayer-Spielen, bevor ständige Internetverbindungen üblich waren:

- **Play-by-Mail-Spiele (und später Play-by-E-Mail)**, die Jahrzehnte
  zurückreichen, sind der eigentliche Ursprung: Ein menschlicher oder
  maschineller „Spielleiter“ sammelte die per Post geschickten Züge aller
  Spieler, wertete sie zusammen aus und schickte die Ergebnisse zurück.
  Niemand musste gleichzeitig online — oder auch nur wach — sein.
- **VGA Planets** (1992) und **Stars!** (1995), zwei klassische
  DOS-/Windows-Strategiespiele, automatisierten genau diesen Ablauf: Der Zug
  jedes Spielers erzeugte eine kleine Datei, ein „Host“-Programm fügte die
  Dateien aller zu einem Ergebnis für den nächsten Zug zusammen, und die
  Spieler tauschten die Dateien per Diskette, Modem oder später E-Mail — die
  Datei *war* das ganze Protokoll.
- Tür-Spiele (Door Games) von Mailboxen (BBS) wie *Trade Wars 2002* und
  *Legend of the Red Dragon* nutzten eine verwandte Idee — der Zug jedes
  Spielers wurde gespeichert und später von dem gelesen, der ihn brauchte,
  wann immer das war, statt dass alle gleichzeitig verbunden sein mussten.

Der Multiplayer per Dateiaustausch überträgt dieselbe Kernidee auf ein
gemeinsames Klassenlaufwerk, wobei die Spiele beider Spieler schon gleichzeitig
laufen: **Der Zug jedes Spielers ist seine eigene Datei, und nie schreiben zwei
Spieler dieselbe Datei** — es gibt also nie ein Wettrennen, um das man sich
sorgen müsste, derselbe Schutz, den die ursprünglichen Play-by-Mail-Spiele
umsonst hatten, weil immer nur ein Brief auf einmal gelesen wurde.

---

## So funktioniert es

- Ein Spieler ruft **Spiel hosten (Dateiaustausch)** auf und gibt einen
  gemeinsamen Ordner an, den beide Rechner erreichen. Dieser Rechner wird
  **Host** und Schiedsrichter des Spiels (`global.player_id` wird `0`).
- Die anderen Spieler rufen **Spiel beitreten (Dateiaustausch)** mit demselben
  Ordner auf. Ist der Host nicht erreichbar, **läuft das Spiel als
  Einzelspieler weiter**, dasselbe Versprechen wie beim
  [LAN-Multiplayer](Network_de). `global.player_id` vergibt der Host (`1`, `2`, ...).
- In jeder Runde schreibt jeder Spieler seinen Zug in seine eigene Datei und
  ruft **Zug beenden (Dateiaustausch)** auf — auch ein Spieler, der passt und
  nichts vorbereitet hat, muss es aufrufen, damit die Runde gleich abgeschlossen
  wird, statt die ganze Frist abzuwarten. Sobald der Host den Zug jedes
  erwarteten Spielers hat (oder die Frist abläuft), veröffentlicht er den neuen
  Spielzustand, den alle lesen.
- Identität und Rundenstand sind immer als globale Variablen lesbar:
  `global.is_host`, `global.player_id`, `global.player_count`,
  `global.round_number` (beginnt bei **1**, nicht 0), `global.turn_ready`,
  `global.waiting_for_players`.
- Eine mit **Gemeinsame Variable setzen (Dateiaustausch)** gesetzte gemeinsame
  Variable wird *überall* als `global.<name>` lesbar — aber erst, wenn der Host
  die nächste Runde veröffentlicht, nicht sofort wie beim
  [LAN-Multiplayer](Network_de). Auch Ihre eigene Änderung springt auf Ihrem
  Bildschirm nicht vor. **Eine nicht gesetzte gemeinsame Variable liest sich
  als `0`**, nicht als leerer Text — prüfen Sie `global.<name> != 0`, um zu
  fragen „wurde sie schon gesetzt?“.

---

## Die Aktionen

| Aktion | Was sie tut |
|--------|-------------|
| **Spiel hosten (Dateiaustausch)** | Host werden; den gemeinsamen Spielordner anlegen oder übernehmen. |
| **Spiel beitreten (Dateiaustausch)** | Sich mit dem gemeinsamen Ordner eines Hosts verbinden. |
| **Spiel verlassen (Dateiaustausch)** | Aufhören zu spielen; die Dateien der anderen Spieler bleiben unberührt. |
| **Gemeinsame Variable setzen (Dateiaustausch)** | Eine Variable vorbereiten, die mit Ihrem nächsten Zug veröffentlicht wird. |
| **Gemeinsame Variable lesen (Dateiaustausch)** | Eine gemeinsame Variable in eine globale Variable kopieren (für eine Rechnung). |
| **Zug beenden (Dateiaustausch)** | Alles, was in dieser Runde vorbereitet wurde, als Ihren Zug abgeben. |
| **Netzwerknachricht senden (Dateiaustausch)** | Ein kleines eigenes Ereignis an Ihren nächsten Zug anhängen. |

Jeden Parameter finden Sie in der [Vollständigen Aktionsreferenz](Full-Action-Reference_de).

## Die Ereignisse

| Ereignis | Wird ausgelöst, wenn |
|----------|----------------------|
| **Dateisitzung gestartet** *(File Session Started)* | Ein Client die Verbindung zum gemeinsamen Ordner des Hosts hergestellt hat. |
| **Spieler beigetreten (Dateien)** *(Player Joined (Files))* | Die Beitrittsanfrage eines neuen Spielers angenommen wurde. `global.network_sender` / `global.network_player_name` nennen ihn. |
| **Runde abgeschlossen** *(Round Resolved)* | Der Host den Zustand einer neuen Runde veröffentlicht und dieser Rechner ihn gelesen hat. |
| **Spieler hat die Runde ausgelassen** *(Player Skipped Round)* | Der Zug eines Spielers nicht vor Ablauf der Wartezeit der Runde abgegeben wurde. |
| **Netzwerknachricht (Dateiaustausch)** *(Network Message (File Exchange))* | Ein **Netzwerknachricht senden (Dateiaustausch)** ankommt — `global.network_event` / `global.network_data` / `global.network_sender`. |
| **Dateisitzung verloren** *(File Session Lost)* | Der gemeinsame Ordner unlesbar wurde (Laufwerk getrennt, Rechte geändert). |

Die Namen in Klammern zeigt die Ereignisliste im Objekteditor; die deutschen Namen zeigt der Ereignisblock in Blockly.

---

## Ein minimaler Tic-Tac-Toe-Zug (vom Host entschiedene Runden)

In einem Raum-Steuerobjekt:

- **Erstellen:** `Spiel hosten (Dateiaustausch)` mit dem gemeinsamen Ordner,
  wenn dies der Rechner der Lehrkraft ist, sonst `Spiel beitreten
  (Dateiaustausch)` mit demselben Ordner — dann einmal, genau dort, `my_mark`
  festhalten („X“ für den Host, „O“ für den, der beigetreten ist).
- Bei einem Klick auf ein Feld, nur wenn dieser Spieler am Zug ist:
  `Gemeinsame Variable setzen (Dateiaustausch)`, die das gewählte Feld als
  `my_mark` speichert, dann `Zug beenden (Dateiaustausch)`.
- In jeder Runde, in der Sie *nicht* am Zug sind, ebenfalls `Zug beenden
  (Dateiaustausch)` ohne Vorbereitetes aufrufen — ein „Passen“ —, damit die
  Runde sofort weitergeht, statt die ganze Frist abzuwarten.
- **Runde abgeschlossen:** das Spielfeld aus den veröffentlichten gemeinsamen
  Variablen neu zeichnen (die Leerprüfung `!= 0` von oben nicht vergessen) und
  auf einen Sieg prüfen.

Das mitgelieferte Beispiel **`examples/fichier_1`** („Dateiaustausch —
Tic-Tac-Toe“) zeigt das vollständig ausgearbeitet, mit der Siegprüfung.

---

## Warum nicht jeder Export

**HTML5** — eine Browserseite kann ohne zusätzliche Rechte, die ein
Schul-Computerraum kaum vergeben hat, überhaupt nicht auf einen beliebigen Pfad
eines gemeinsamen Laufwerks schreiben, deshalb versucht diese Erweiterung es
dort nicht.

**Kivy/Android** — der Code läuft dort, aber das Schreiben auf eine Netzwerkfreigabe
aus einer Telefon- oder Tablet-App stößt auf heutige Speicherbeschränkungen: Die App
darf nur Ordner benutzen, die ihr gehören oder freigegeben wurden, und ein
Dropbox- oder Schullaufwerk, das Ihr Desktop sieht, ist für sie meist nicht
sichtbar. Ein Mobilgerät ist außerdem oft gar nicht im selben lokalen Netz wie
das gemeinsame Laufwerk. Auf einem echten Gerät wurde es noch nicht ausprobiert.

Siehe den Hinweis „Heute unterstützt“ der Seite [Netzwerk](Network_de) für
dieselbe Geschichte beim LAN-Multiplayer.

---

## Hinweise und Grenzen

- **Ein gemeinsames Netzlaufwerk, auf das beide Rechner schon schreiben
  können** — kein Internet, kein Server, kein Port zu öffnen, aber dieses
  Laufwerk muss von beiden Rechnern wirklich erreichbar und beschreibbar sein.
- **Nur rundenbasiert.** Mit dieser Erweiterung lässt sich nichts flüssig
  bewegen — dafür gibt es den [LAN-Multiplayer](Network_de).
- **Der Host entscheidet.** Widersprechen sich die Züge zweier Spieler wirklich
  (dasselbe Feld gewählt, etwa), entscheidet die Spiellogik des Hosts —
  dieselbe Regel „der erste gültige Zug gewinnt“, die ein gewöhnliches Spiel am
  selben Rechner verwenden würde.
- Ist die Erweiterung Multiplayer per Dateiaustausch **deaktiviert**, tun diese
  Aktionen und Ereignisse einfach nichts — siehe [Erweiterungen](Extensions_de).

---

## Siehe auch

- [Netzwerk](Network_de) — das Gegenstück mit Live-Verbindung, für Spiele, die
  flüssige Echtzeitbewegung brauchen
- [Erweiterungen](Extensions_de) — wie der Multiplayer per Dateiaustausch
  ausgeliefert wird und wie man ihn ausschaltet
- [Vollständige Aktionsreferenz](Full-Action-Reference_de) — jede Aktion und
  jeder Parameter
- [Ereignis-Referenz](Event-Reference_de) — die Dateiaustausch-Ereignisse im Zusammenhang
