# Eventi di Input

*[Home](Home_it) | [Riferimento Eventi](Event-Reference_it) | [Riferimento completo delle azioni](Full-Action-Reference_it)*

### Tastiera (Continuo)
| Proprietà | Valore |
|-----------|--------|
| **Nome** | `keyboard` |
| **Icona** | ⌨️ |
| **Categoria** | Input |
| **Preset** | Principiante |

**Descrizione:** Si attiva continuamente mentre un tasto è tenuto premuto.

**Ideale per:** Movimento fluido e continuo

**Tasti Supportati:**
- Tasti freccia (su, giu, sinistra, destra)
- Lettere (A-Z)
- Numeri (0-9)
- Spazio, Invio, Escape
- Tasti funzione (F1-F12)
- Tasti modificatori (Shift, Ctrl, Alt)

---

### Pressione Tastiera
| Proprietà | Valore |
|-----------|--------|
| **Nome** | `keyboard_press` |
| **Icona** | 🔘 |
| **Categoria** | Input |
| **Preset** | Intermedio |

**Descrizione:** Si attiva una volta quando un tasto viene premuto per la prima volta.

**Ideale per:** Azioni singole (saltare, sparare, selezionare nel menu)

**Differenza da Tastiera:** Si attiva solo una volta per pressione, non mentre è tenuto premuto.

---

### Rilascio Tastiera
| Proprietà | Valore |
|-----------|--------|
| **Nome** | `keyboard_release` |
| **Icona** | ⬆️ |
| **Categoria** | Input |
| **Preset** | Completo (Edizione Sviluppo) |

**Descrizione:** Si attiva una volta quando un tasto viene rilasciato.

**Usi comuni:**
- Fermare il movimento quando il tasto viene rilasciato
- Terminare attacchi caricati
- Alternare stati

---

### Tastiera (Nessun tasto)
| Proprietà | Valore |
|-----------|--------|
| **Nome** | `keyboard_no_key` |
| **Icona** | ⌨️ |
| **Categoria** | Input |
| **Preset** | Principiante |

**Descrizione:** Si attiva a ogni fotogramma mentre **nessun** tasto è premuto.

**Quando si attiva:** A ogni fotogramma in cui la tastiera è inattiva, *prima* dell'evento Step.

**Usi comuni:**
- Fermare il movimento quando il giocatore rilascia tutti i tasti (giochi a griglia/labirinti)
- Animazioni di riposo

---

### Mouse
| Proprietà | Valore |
|-----------|--------|
| **Nome** | `mouse` |
| **Icona** | 🖱️ |
| **Categoria** | Input |
| **Preset** | Completo (Edizione Sviluppo) |

**Descrizione:** Eventi di pulsanti del mouse e movimento.

**Tipi di Eventi:**

| Tipo | Descrizione |
|------|-------------|
| **Mouse <Left Button>** (Right, Middle) | Quando si preme quel pulsante con il puntatore sopra l'istanza |
| **Mouse <Left Released>** (Right, Middle) | Quando si rilascia quel pulsante sopra l'istanza |
| **Mouse <Left Down>** (Right) | A ogni step finché quel pulsante è tenuto premuto sopra l'istanza |
| **Mouse <Left Double Click>** (Right) | Due clic sull'istanza entro mezzo secondo |
| **Mouse <Enter>** / **Mouse <Leave>** | Una volta, quando il puntatore arriva sull'istanza / la lascia |
| **Mouse <Hover>** | A ogni step finché il puntatore è sopra l'istanza |
| **Mouse <Move>** | Quando il mouse si muove, ovunque |
| **Mouse <Wheel Up>** / **Mouse <Wheel Down>** | Quando la rotellina gira, ovunque |
| **Mouse <Drag Start>** / **<Drag>** / **<Drag End>** | Un trascinamento con il pulsante sinistro iniziato sull'istanza: al primo movimento, a ogni movimento, al rilascio |
| **Global Mouse <Left Button>** (Right; anche **<Left Released>**, **<Right Released>**) | Lo stesso, ma ovunque nella finestra |

«Sopra l'istanza» vuol dire sopra il suo sprite (il suo rettangolo di collisione; per uno
sprite preciso, i suoi pixel visibili). Un oggetto senza sprite non è mai sotto il puntatore: un
oggetto che deve reagire a un clic ovunque -- un tabellone di gioco, un menu -- usa gli eventi
Global. Su uno schermo tattile, un tocco vale come pulsante sinistro. Nell'editor Blockly, le
scelte del blocco del mouse segnate «(ovunque)» sono gli eventi Global.

---

## Altre Categorie di Eventi

- [Eventi Oggetto](Event-Reference-Object_it) - Create, Step, Destroy
- [Eventi di Collisione](Event-Reference-Collision_it) - Collisioni tra oggetti
- [Eventi di Temporizzazione](Event-Reference-Timing_it) - Allarmi, Varianti di Step
- [Eventi di Disegno](Event-Reference-Drawing_it) - Rendering personalizzato
- [Eventi di Stanza](Event-Reference-Room_it) - Transizioni di stanza
- [Eventi di Gioco](Event-Reference-Game_it) - Inizio/Fine gioco
- [Altri Eventi](Event-Reference-Other_it) - Confini, Vite, Salute

[← Torna al Riferimento Eventi](Event-Reference_it)
