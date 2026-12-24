# Riferimento Eventi

*[Home](Home_it) | [Guida ai Preset](Preset-Guide_it) | [Riferimento completo delle azioni](Full-Action-Reference_it)*

Questa pagina documenta tutti gli eventi disponibili in PyGameMaker. Gli eventi sono trigger che eseguono azioni quando si verificano condizioni specifiche nel tuo gioco.

## Categorie di Eventi

- [Eventi Oggetto](Event-Reference-Object_it) - Create, Step, Destroy
- [Eventi di Input](Event-Reference-Input_it) - Tastiera, Mouse
- [Eventi di Collisione](Event-Reference-Collision_it) - Collisioni tra oggetti
- [Eventi di Temporizzazione](Event-Reference-Timing_it) - Allarmi, Varianti di Step
- [Eventi di Disegno](Event-Reference-Drawing_it) - Rendering personalizzato
- [Eventi di Stanza](Event-Reference-Room_it) - Transizioni di stanza
- [Eventi di Gioco](Event-Reference-Game_it) - Inizio/Fine gioco
- [Altri Eventi](Event-Reference-Other_it) - Confini, Vite, Salute

---

## Eventi di rete

Forniti dall'[estensione](Extensions_it) integrata **Multigiocatore in LAN** — non fanno parte di alcun preset (il multigiocatore è una funzione per progetti avanzati) e hanno senso solo dopo che un gioco ha chiamato **Ospita una partita** o **Unisciti a una partita**. Vedi [Rete](Network_it) per il quadro completo.

| Evento | Scatta quando |
|---|---|
| **Network Ready** | Un client termina la connessione all'host |
| **Player Joined** | Si connette un nuovo giocatore |
| **Player Left** | Un giocatore si disconnette |
| **Network Message** | Arriva un messaggio inviato con **Invia messaggio di rete** |
| **Network Game Started** | L'host chiama **Avvia la partita in rete** |
| **Connection Lost** | La connessione di un client all'host cade |

---

## Ordine di Esecuzione degli Eventi

Capire quando gli eventi si attivano aiuta a creare un comportamento di
gioco prevedibile (verificato contro il ciclo principale in
`runtime/game_runner.py`):

1. **Inizio dello step** — Inizio del frame
2. **Allarme** — Tutti gli allarmi attivati contano alla rovescia e si attivano
3. **Step** (e **Keyboard (tenuto premuto)**) — Logica principale di gioco,
   poi i controlli continui dei tasti tenuti premuti per la stessa istanza
4. **Tasto premuto/Release, Mouse** — Gli eventi di input accumulati per
   questo frame vengono elaborati (questo avviene *dopo* Step, non prima —
   il codice in Step reagisce ai tasti già premuti all'*inizio* del frame,
   non a quelli premuti durante il frame stesso)
5. **Movimento, poi Collisione** — La fisica (gravità/attrito/hspeed/
   vspeed) viene applicata, poi le collisioni vengono rilevate e i loro
   eventi si attivano
6. **Fine dello step** (e **Distruzione**) — Dopo le collisioni
7. **Disegno** — Fase di rendering

---

## Eventi per Preset

Verificato contro `events.event_types.get_available_events()` alimentato
con ciascun preset reale da `config/blockly_config.py` — vedi la
[Guida ai Preset](Preset-Guide_it) per quello che un "preset" restringe
davvero (sia il selettore Blockly sia il pannello strutturato Events/
Actions) e come si imposta il preset di un progetto.

| Preset | Eventi Inclusi |
|--------|----------------|
| **Principiante** (19 eventi) | Create, Step, Keyboard (tenuto premuto), Keyboard \<Nessun Tasto\>, Collision, Inizio dello step, Fine dello step, Alarm, Draw, Disegno dell'interfaccia, Inizio della stanza, Fine della stanza, Inizio del gioco, Fine del gioco, Fuori dalla stanza, Tocca il bordo della stanza, Vite esaurite, Salute esaurita, Fine dell'animazione |
| **Intermedio** (21 eventi) | + Destroy, Tasto premuto |
| **Completo** (solo Edizione Sviluppo, 23 eventi) | + Tasto rilasciato, Mouse |

---

## Vedi Anche

- [Riferimento Completo delle Azioni](Full-Action-Reference_it) - Lista completa delle azioni
- [Preset Principiante](Beginner-Preset_it) - Eventi essenziali per principianti
- [Preset Intermedio](Intermediate-Preset_it) - Eventi aggiuntivi
- [Eventi e Azioni](Eventi_e_Azioni_it) - Panoramica dei concetti base
