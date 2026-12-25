# Eingabe-Ereignisse

*[Startseite](Home_de) | [Ereignis-Referenz](Event-Reference_de) | [Vollständige Aktionsreferenz](Full-Action-Reference_de)*

### Tastatur (Kontinuierlich)
| Eigenschaft | Wert |
|-------------|------|
| **Name** | `keyboard` |
| **Symbol** | ⌨️ |
| **Kategorie** | Eingabe |
| **Preset** | Anfänger |

**Beschreibung:** Löst kontinuierlich aus, während eine Taste gedrückt gehalten wird.

**Am besten für:** Flüssige, kontinuierliche Bewegung

**Unterstützte Tasten:**
- Pfeiltasten (hoch, runter, links, rechts)
- Buchstaben (A-Z)
- Zahlen (0-9)
- Leertaste, Enter, Escape
- Funktionstasten (F1-F12)
- Modifikatortasten (Shift, Strg, Alt)

---

### Tastendruck
| Eigenschaft | Wert |
|-------------|------|
| **Name** | `keyboard_press` |
| **Symbol** | 🔘 |
| **Kategorie** | Eingabe |
| **Preset** | Fortgeschritten |

**Beschreibung:** Löst einmal aus, wenn eine Taste zum ersten Mal gedrückt wird.

**Am besten für:** Einzelaktionen (Springen, Schießen, Menüauswahl)

**Unterschied zu Tastatur:** Löst nur einmal pro Druck aus, nicht während des Haltens.

---

### Taste Loslassen
| Eigenschaft | Wert |
|-------------|------|
| **Name** | `keyboard_release` |
| **Symbol** | ⬆️ |
| **Kategorie** | Eingabe |
| **Preset** | Voll (Entwicklungsedition) |

**Beschreibung:** Löst einmal aus, wenn eine Taste losgelassen wird.

**Häufige Verwendungen:**
- Bewegung stoppen, wenn Taste losgelassen
- Ladeattacken beenden
- Zustände umschalten

---

### Tastatur (Keine Taste)
| Eigenschaft | Wert |
|-------------|------|
| **Name** | `keyboard_no_key` |
| **Symbol** | ⌨️ |
| **Kategorie** | Eingabe |
| **Preset** | Anfänger |

**Beschreibung:** Löst jeden Frame aus, solange **keine** Taste gehalten wird.

**Wann es auslöst:** Jeden Frame, in dem die Tastatur inaktiv ist, *vor* dem Step-Ereignis.

**Häufige Verwendungen:**
- Bewegung stoppen, wenn der Spieler alle Tasten loslässt (Gitter-/Labyrinthspiele)
- Leerlaufanimationen

---

### Maus
| Eigenschaft | Wert |
|-------------|------|
| **Name** | `mouse` |
| **Symbol** | 🖱️ |
| **Kategorie** | Eingabe |
| **Preset** | Voll (Entwicklungsedition) |

**Beschreibung:** Maustasten- und Bewegungsereignisse.

**Ereignistypen:**

| Typ | Beschreibung |
|-----|--------------|
| **Mouse <Left Button>** (Right, Middle) | Wenn diese Taste gedrückt wird, während der Zeiger über der Instanz ist |
| **Mouse <Left Released>** (Right, Middle) | Wenn diese Taste über der Instanz losgelassen wird |
| **Mouse <Left Down>** (Right) | In jedem Schritt, solange diese Taste über der Instanz gehalten wird |
| **Mouse <Left Double Click>** (Right) | Zwei Klicks auf die Instanz innerhalb einer halben Sekunde |
| **Mouse <Enter>** / **Mouse <Leave>** | Einmal, wenn der Zeiger auf die Instanz kommt / sie verlässt |
| **Mouse <Hover>** | In jedem Schritt, solange der Zeiger über der Instanz ist |
| **Mouse <Move>** | Wenn sich die Maus bewegt, irgendwo |
| **Mouse <Wheel Up>** / **Mouse <Wheel Down>** | Wenn sich das Mausrad dreht, irgendwo |
| **Mouse <Drag Start>** / **<Drag>** / **<Drag End>** | Ein Ziehen mit der linken Taste, das auf der Instanz beginnt: bei der ersten Bewegung, bei jeder Bewegung, beim Loslassen |
| **Global Mouse <Left Button>** (Right; auch **<Left Released>**, **<Right Released>**) | Dasselbe, aber irgendwo im Fenster |

„Über der Instanz" heißt über ihrem Sprite (ihrem Kollisionsrechteck; bei einem präzisen
Sprite über seinen sichtbaren Pixeln). Ein Objekt ohne Sprite ist nie unter dem Zeiger: Ein
Objekt, das auf einen Klick irgendwo reagieren soll -- ein Spielbrett, ein Menü --, verwendet
die Global-Ereignisse. Auf einem Touchscreen zählt eine Berührung als linke Taste. Im
Blockly-Editor sind die mit „(überall)" markierten Auswahlen des Mausblocks die
Global-Ereignisse.

---

## Weitere Ereigniskategorien

- [Objekt-Ereignisse](Event-Reference-Object_de) - Create, Step, Destroy
- [Kollisions-Ereignisse](Event-Reference-Collision_de) - Objektkollisionen
- [Zeit-Ereignisse](Event-Reference-Timing_de) - Alarme, Step-Varianten
- [Zeichen-Ereignisse](Event-Reference-Drawing_de) - Benutzerdefiniertes Rendern
- [Raum-Ereignisse](Event-Reference-Room_de) - Raumübergänge
- [Spiel-Ereignisse](Event-Reference-Game_de) - Spielstart/-ende
- [Andere Ereignisse](Event-Reference-Other_de) - Grenzen, Leben, Gesundheit

[← Zurück zur Ereignis-Referenz](Event-Reference_de)
