# PyGameMaker IDE

> **Select your language / Choisissez votre langue / Wählen Sie Ihre Sprache:**
>
> [English](Home) | [Français](Home_fr) | [Deutsch](Home_de) | [Italiano](Home_it) | [Español](Home_es) | [Português](Home_pt) | [Slovenščina](Home_sl) | [Українська](Home_uk) | [Русский](Home_ru)

---

**Un ambiente di sviluppo giochi visuale ispirato a GameMaker 7.0**

PyGameMaker è un IDE open-source che rende accessibile la creazione di giochi 2D attraverso la programmazione visuale a blocchi (Google Blockly) e un sistema eventi-azioni. Crea giochi senza conoscenze approfondite di programmazione, poi esportali su Windows, Linux, HTML5 o piattaforme mobili.

![L'IDE PyGameMaker con un progetto platform aperto — albero delle risorse popolato a sinistra, pannello proprietà a destra](images/ide-main-window.png)

---

## Scegli il Tuo Livello

PyGameMaker usa **preset** per controllare quali eventi e azioni sono disponibili. Questo aiuta i principianti a concentrarsi sulle funzionalità essenziali permettendo agli utenti esperti di accedere al set completo di strumenti.

| Preset | Ideale Per | Funzionalità |
|--------|------------|--------------|
| [**Principiante**](Beginner-Preset_it) | Nuovi allo sviluppo giochi | L'essenziale — movimento, collisioni, punteggio, stanze |
| [**Intermedio**](Intermediate-Preset_it) | Qualche esperienza | Aggiunge vite, salute, suono, allarmi, disegno |
| **Avanzato (Completo)** | Utenti esperti | Tutto — tutti i 37 eventi e 109 azioni |

**Nuovi utenti:** Inizia con il [Preset Principiante](Beginner-Preset_it) per imparare i fondamentali senza essere sopraffatto.

Vedi la [Guida ai Preset](Preset-Guide_it) per una panoramica completa del sistema di preset.

---

## Funzionalità in Breve

| Funzionalità | Descrizione |
|--------------|-------------|
| **Programmazione Visuale** | Codifica drag-and-drop con Google Blockly 12.x |
| **Sistema Eventi-Azioni** | Logica event-driven compatibile con GameMaker 7.0 |
| **Preset per Livello** | Set di funzionalità Principiante, Intermedio e Avanzato |
| **Vista 2.5D / Prima persona** | Rendering raycast opzionale in stile Doom/Wolfenstein — vedi [Vista 3D](3D-View_it) |
| **Simulatore micro:bit** | Una BBC micro:bit simulata nel tuo gioco — display LED, pulsanti, sensori, suono e radio — vedi [micro:bit](Microbit_it) |
| **Multigiocatore LAN** | Ospita o unisciti a una partita sulla rete locale, variabili condivise e avatar in rete — vedi [Rete](Network_it) |
| **Multigiocatore tramite scambio di file** | Multigiocatore a turni tramite un'unità condivisa — funziona anche quando un firewall scolastico blocca le connessioni dirette, vedi [Multigiocatore tramite scambio di file](FileExchange_it) |
| **Esportazione Multi-Piattaforma** | Windows EXE, app macOS, HTML5, Linux, Kivy (mobile/desktop) |
| **Gestione Asset** | Sprite, suoni, sfondi, font e stanze |
| **UI Multilingue** | Inglese, Francese, Tedesco, Italiano, Spagnolo, Portoghese, Sloveno, Ucraino, Russo |
| **Estensibile** | Sistema di [estensioni](Extensions_it) e plugin per azioni e renderer personalizzati |

---

## Per Iniziare

### Requisiti di Sistema

- **Python** 3.10 o superiore
- **Sistema Operativo:** Windows, Linux o macOS

### Installazione

1. Clona il repository:
   ```bash
   git clone https://github.com/Gabe1290/pythongm.git
   cd pythongm
   ```

2. Crea un ambiente virtuale (raccomandato):
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/macOS
   # oppure
   venv\Scripts\activate     # Windows
   ```

3. Installa le dipendenze:
   ```bash
   pip install -r requirements.txt
   ```

4. Avvia PyGameMaker:
   ```bash
   python main.py
   ```

---

## Concetti Fondamentali

### Oggetti
Entità di gioco con sprite, proprietà e comportamenti. Ogni oggetto può avere più eventi con azioni associate.

### Eventi
Trigger che eseguono azioni quando si verificano condizioni specifiche:
- **Creazione** - Quando un'istanza viene creata
- **Step** - Ogni frame (tipicamente 60 FPS)
- **Disegno** - Fase di rendering personalizzato
- **Distruzione** - Quando un'istanza viene distrutta
- **Keyboard** - Tasto premuto, rilasciato o tenuto
- **Mouse** - Click, movimento, entrata/uscita
- **Collision** - Quando le istanze si toccano
- **Allarme** - Timer countdown (12 disponibili)

Vedi il [Riferimento Eventi](Event-Reference_it) per la documentazione completa.

### Azioni
Operazioni eseguite quando gli eventi si attivano. **109** azioni integrate per:
- Movimento e fisica
- Disegno e sprite
- Punteggio, vite e salute
- Suono e musica
- Gestione istanze e stanze
- Vista 3D (rendering in prima persona con raycast)
- Rete (multigiocatore in LAN)
- micro:bit (scheda simulata: display, pulsanti, sensori, suono, radio)

Vedi il [Riferimento Completo Azioni](Full-Action-Reference_it) per la documentazione completa.

### Stanze
Livelli di gioco dove posizioni le istanze degli oggetti, imposti gli sfondi e definisci l'area di gioco.

---

## Programmazione Visuale con Blockly

PyGameMaker integra Google Blockly per la programmazione visuale. I blocchi sono organizzati in categorie:

- **Eventi** - Create, Step, Draw, Keyboard, Mouse
- **Movimento** - Velocità, direzione, posizione, gravità
- **Temporizzazione** - Allarmi e ritardi
- **Disegno** - Forme, testo, sprite
- **Punteggio/Vite/Salute** - Tracciamento stato gioco
- **Istanza** - Creare e distruggere oggetti
- **Stanza** - Navigazione e gestione
- **Valori** - Variabili ed espressioni
- **Suono** - Riproduzione audio
- **Output** - Debug e visualizzazione

---

## Opzioni di Esportazione

### Windows EXE
Eseguibili Windows standalone usando PyInstaller. Nessun Python richiesto sulla macchina target.

### App macOS
Bundle `.app` nativi per macOS tramite PyInstaller.

### HTML5
Giochi web a file singolo che funzionano in qualsiasi browser moderno. Compressi con gzip per caricamento veloce.

### Linux
Eseguibili Linux nativi per ambienti Python 3.10+.

### Kivy
App cross-platform per mobile (iOS/Android) e desktop via Buildozer.

---

## Struttura del Progetto

```
nome_progetto/
├── project.json      # Configurazione progetto
├── backgrounds/      # Immagini sfondo e metadati
├── data/             # File dati personalizzati
├── fonts/            # Definizioni font
├── objects/          # Definizioni oggetti (JSON)
├── rooms/            # Layout stanze (JSON)
├── scripts/          # Script personalizzati
├── sounds/           # File audio e metadati
├── sprites/          # Immagini sprite e metadati
└── thumbnails/       # Miniature asset generate
```

---

## Contenuto Wiki

### Preset e Riferimento
- [Guida ai Preset](Preset-Guide_it) - Panoramica del sistema di preset
- [Preset Principiante](Beginner-Preset_it) - Funzionalità essenziali per nuovi utenti
- [Preset Intermedio](Intermediate-Preset_it) - Funzionalità aggiuntive
- [Riferimento Eventi](Event-Reference_it) - Documentazione completa eventi
- [Riferimento Azioni](Full-Action-Reference_it) - Documentazione completa azioni

### Funzionalità Avanzate
- [Vista 3D](3D-View_it) - Rendering in prima persona in stile Doom (raycast)
- [Rete](Network_it) - Multigiocatore LAN: ospitare/unirsi, variabili condivise, avatar in rete
- [micro:bit](Microbit_it) - Una BBC micro:bit simulata: display LED, pulsanti, sensori, suono, radio
- [Multigiocatore tramite scambio di file](FileExchange_it) - Multigiocatore a turni tramite un'unità condivisa, compatibile con i firewall
- [Estensioni](Extensions_it) - Azioni e renderer aggiuntivi (come vengono distribuiti Vista 3D, Rete, File Exchange Multiplayer e micro:bit)

### Guide
- [Editor web](Web-Editor_it) - PyGameMaker in un browser web, niente da installare (livelli Junior e Principiante): **[gabe1290.github.io/pythongm](https://gabe1290.github.io/pythongm/)**
- [Labirinto 3, livello per livello](Course-maze-3_it) e [Labirinto 3 con Blockly](Course-maze-3-blockly_it) - Un corso in sette lezioni sull'esempio «Labirinto — Livello 3» (le lezioni esistono in inglese e in francese)
- [Edizione Junior: scheda dell'alunno](Junior-Student-Handout_it) e [guida per l'insegnante](Junior-Teacher-Guide_it) - Usare l'edizione Junior semplificata con alunni di 8-9 anni
- [Lezione Junior: Il mio primo labirinto](Junior-Maze-Lesson-Student_it) e [guida per l'insegnante](Junior-Maze-Lesson-Teacher_it) - Una lezione di 90 minuti che si conclude con un gioco esportato in un unico file HTML
- [Lezione Junior: Labirinto del tesoro](Junior-Treasure-Lesson-Student_it) e [guida per l'insegnante](Junior-Treasure-Lesson-Teacher_it) - Una seconda lezione sul labirinto di 90 minuti: porte, chiavi, gemme e bombe, esportata in un unico file HTML
- [Editor Oggetti](Editor_Oggetti_it) - Lavorare con oggetti di gioco
- [Editor Stanze](Editor_Stanze_it) - Progettare livelli
- [Editor Sprite](Sprite-Editor_it) - Disegnare e animare sprite
- [Editor Codice](Code-Editor_it) - Scrivere (e generare) vero Python per un oggetto
- [Eventi e Azioni](Eventi_e_Azioni_it) - Riferimento logica di gioco
- [Programmazione Visuale](Programmazione_Visuale_it) - Usare i blocchi Blockly
- [Gestione Risorse](Asset-Manager_it) - Tracciamento utilizzo, Cestino, e ricerca file inutilizzati/orfani
- [Esportare Giochi](Esportare_Giochi_it) - Compilare per diverse piattaforme
- [Scorciatoie da Tastiera](Keyboard-Shortcuts_it) - Riferimento delle scorciatoie dell'editor
- [Risoluzione dei Problemi](Troubleshooting_it) - Problemi comuni e dove guardare
- [FAQ](FAQ_it) - Domande frequenti

### Tutorial
- [**Tutorial**](Tutorials_it) - Tutti i tutorial in un unico posto
- [Per Iniziare](Iniziare_it) - Primi passi con PyGameMaker
- [Crea il Tuo Primo Gioco](Primo_Gioco_it) - Tutorial passo-passo
- [Tutorial Pong](Tutorial-Pong_it) - Crea un classico gioco Pong a due giocatori
- [Tutorial Breakout](Tutorial-Breakout_it) - Crea un classico gioco Breakout
- [Tutorial Sokoban](Tutorial-Sokoban_it) - Crea un gioco puzzle di spinta scatole
- [Tutorial Labirinto](Tutorial-Maze_it) - Naviga attraverso i corridoi fino all'uscita
- [Tutorial Platformer](Tutorial-Platformer_it) - Corri, salta e raccogli monete
- [Tutorial Atterraggio Lunare](Tutorial-LunarLander_it) - Atterra un'astronave sulla luna
- [Introduzione alla Creazione di Giochi](Getting-Started-Breakout_it) - Tutorial completo per principianti

### Dove trovo...?

La documentazione di PyGameMaker è divisa in tre luoghi, ciascuno adatto a un diverso tipo di domanda:

| Se vuoi... | Guarda qui |
|---|---|
| Approfondire un concetto o una funzionalità (editor, eventi, azioni, esportazione) | **Questo wiki** |
| Seguire una lezione guidata, clic dopo clic, direttamente nell'app | Il pannello **Tutorial** dell'IDE (`Aiuto > Tutorial`) — un percorso di 9 lezioni dal primo progetto a un gioco completo con vittoria/sconfitta |
| Capire un esempio specifico (`examples/`) incluso in PyGameMaker | La **guida** propria di quell'esempio — clicca su **📖 Guide agli esempi** nella scheda Home; ogni esempio include un `README.md` (tradotto per lingua) scritto appositamente per esso |

---

## Contribuire

Segnalazioni bug, richieste di funzionalità e pull request sono
benvenute sull'[issue tracker](https://github.com/Gabe1290/pythongm/issues).

---

## Licenza

Il codice sorgente di PyGameMaker è rilasciato sotto **Licenza MIT**.  Questa documentazione è rilasciata sotto **CC BY 4.0**.

Gabriel Thullen, 2025-2026

---

## Link

- [Repository GitHub](https://github.com/Gabe1290/pythongm)
- [Issue Tracker](https://github.com/Gabe1290/pythongm/issues)
- [Release](https://github.com/Gabe1290/pythongm/releases)
