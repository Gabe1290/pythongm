# Editor Oggetti

> [English](Object-Editor) | [Français](Editeur_Objets_fr) | [Deutsch](Objekt_Editor_de) | [Italiano](Editor_Oggetti_it) | [Español](Editor_Objetos_es) | [Português](Editor_Objetos_pt) | [Slovenščina](Urejevalnik_Objektov_sl) | [Українська](Redaktor_Obiektiv_uk) | [Русский](Redaktor_Obektov_ru)

---

[Torna alla Home](Home_it)

Gli oggetti sono i mattoni fondamentali del tuo gioco. Rappresentano
tutto, dai giocatori ai nemici, dagli oggetti collezionabili agli
elementi dell'interfaccia.

---

## Aprire l'editor oggetti

1. Fai doppio clic su un oggetto esistente nell'albero delle risorse, oppure
2. Clic destro su **Oggetti** > **➕ Crea nuovo...** (la prima voce del menu)

![L'editor oggetti: a sinistra un elenco di eventi (Creazione, Step, diversi
eventi di collisione, Tastiera, Vite esaurite, Inizio del gioco), a destra le
proprietà dell'oggetto (Sprite, Genitore, Visibile/Persistente/Solido) e le
schede Lista eventi / Blockly / Editor di codice, che scelgono come scrivi le
azioni di ogni evento](images/object-editor.png)

---

## Proprietà dell'oggetto

### Proprietà di base

| Proprietà | Descrizione |
|-----------|-------------|
| **Sprite** | L'immagine che l'oggetto mostra |
| **Genitore** | Un oggetto da cui questo eredita (eventi, collisioni comprese) |
| **Profondità** | Ordine di disegno: una profondità più bassa è disegnata davanti |
| **Visibile** | Se l'oggetto viene disegnato (predefinito: sì) |
| **Persistente** | L'oggetto sopravvive ai cambi di stanza |
| **Resta distrutto** | Una volta distrutto, non ritorna quando la stanza riparte |
| **Solido** | Gli oggetti solidi bloccano il movimento |

Il **nome** dell'oggetto (es. `obj_player`) è il suo nome nell'albero delle risorse;
rinominalo lì.

### Convenzione dei nomi

Usa il prefisso `obj_` per gli oggetti:
- `obj_player`
- `obj_enemy`
- `obj_coin`
- `obj_wall`

---

## Eventi

Gli eventi sono inneschi che fanno eseguire le azioni. Fai clic su **+ Aggiungi evento** per aggiungerne uno.

### Eventi comuni

| Evento | Quando si attiva |
|--------|------------------|
| **Creazione** | Una volta, quando un'istanza viene creata |
| **Distruzione** | Quando l'istanza viene distrutta |
| **Step** | A ogni step del gioco (60 volte al secondo per impostazione predefinita) |
| **Inizio dello step** / **Fine dello step** | All'inizio / alla fine di ogni step |
| **Disegno** | Durante la fase di disegno |
| **Disegno dell'interfaccia** | Sopra a tutto, senza muoversi con la vista (per un punteggio o un HUD) |
| **Allarme [0-11]** | Quando un allarme arriva a zero |

### Eventi della tastiera

| Evento | Quando si attiva |
|--------|------------------|
| **Tasto premuto** | Una volta, quando si preme un tasto |
| **Tasto rilasciato** | Una volta, quando si rilascia un tasto |
| **Tastiera (tenuto premuto)** | A ogni step finché un tasto è tenuto premuto |
| **Tastiera <nessun tasto>** | A ogni step finché nessun tasto è premuto |

### Eventi del mouse

L'elenco degli eventi del mouse è in inglese:

| Evento | Quando si attiva |
|--------|------------------|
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

### Eventi di collisione

| Evento | Quando si attiva |
|--------|------------------|
| **Collisione con…** [oggetto] | Quando l'istanza comincia a toccare un'istanza di quell'oggetto |

### Altri eventi

| Evento | Quando si attiva |
|--------|------------------|
| **Fuori dalla stanza** | Quando l'istanza è completamente fuori dalla stanza |
| **Tocca il bordo della stanza** | Quando l'istanza si sovrappone al bordo della stanza |
| **Inizio del gioco** | Una volta, quando il gioco comincia |
| **Fine del gioco** | Una volta, quando il gioco si chiude |
| **Inizio della stanza** | Entrando in una stanza |
| **Fine della stanza** | Uscendo da una stanza |
| **Fine dell'animazione** | Quando l'animazione dello sprite raggiunge l'ultimo fotogramma |
| **Vite esaurite** / **Salute esaurita** | Quando le vite / la salute scendono a 0 |

---

## Azioni

Le azioni sono operazioni eseguite quando gli eventi si attivano. Ogni evento può avere più azioni, eseguite in ordine.

### Azioni di movimento

- **Imposta velocità** - Impostare la velocità di movimento
- **Imposta direzione** - Impostare la direzione di movimento (0-360 gradi)
- **Imposta velocità orizzontale** - Impostare la velocità sinistra/destra
- **Imposta velocità verticale** - Impostare la velocità su/giù
- **Muovi verso un punto** - Muoversi verso delle coordinate
- **Salta alla posizione** - Spostarsi subito a delle coordinate
- **Salta alla posizione iniziale** - Tornare alla posizione iniziale
- **Salta a posizione casuale** - Spostarsi in un punto a caso

### Azioni di istanza

- **Crea istanza** - Generare un nuovo oggetto
- **Distruggi istanza** - Rimuovere l'istanza corrente
- **Cambia istanza** - Trasformarsi in un altro tipo di oggetto

### Azioni di tempo

- **Imposta allarme** - Avviare un conto alla rovescia
- **Pausa** - Fermare brevemente l'esecuzione

### Azioni di disegno

- **Disegna sprite** - Disegnare un'immagine sprite
- **Disegna testo** - Mostrare del testo sullo schermo
- **Disegna rettangolo** - Disegnare un rettangolo pieno o solo bordato
- **Disegna punteggio** - Mostrare il punteggio attuale
- **Disegna vite** - Mostrare le vite rimaste
- **Disegna barra della salute** - Mostrare una barra della salute

### Punteggio, vite e salute

- **Imposta punteggio** - Cambiare il punteggio
- **Imposta vite** - Cambiare il numero di vite
- **Imposta salute** - Cambiare il valore della salute
- **Verifica punteggio** - Verificare una condizione sul punteggio
- **Verifica vite** - Verificare una condizione sulle vite
- **Verifica salute** - Verificare una condizione sulla salute

### Azioni di stanza

- **Stanza successiva** - Andare alla stanza successiva
- **Stanza precedente** - Andare alla stanza precedente
- **Riavvia stanza** - Riavviare la stanza corrente
- **Vai alla stanza** - Andare a una stanza precisa

### Azioni audio

- **Riproduci suono** - Riprodurre un effetto sonoro
- **Ferma suono** - Fermare un suono in riproduzione
- **Riproduci musica** - Riprodurre la musica di sottofondo
- **Ferma musica** - Fermare la musica di sottofondo

### Azioni sulle variabili

- **Imposta variabile** - Assegnare un valore a una variabile
- **Verifica variabile** - Verificare una condizione su una variabile

---

## Programmazione visuale con Blockly

Invece dell'elenco delle azioni puoi passare alla scheda **Blockly** per programmare visivamente:

1. Apri un oggetto
2. Fai clic sulla scheda **Blockly**
3. Trascina i blocchi dalla casella degli strumenti per creare la logica
4. I blocchi si incastrano tra loro e formano programmi completi

Vedi [[Programmazione_Visuale_it]] per maggiori dettagli.

---

## Suggerimenti e buone pratiche

### Organizzazione
- Dai agli oggetti nomi descrittivi
- Raggruppa gli oggetti correlati con prefissi simili
- Usa l'evento Creazione solo per l'inizializzazione

### Prestazioni
- Evita calcoli pesanti nell'evento Step
- Usa gli allarmi invece di contare gli step a mano
- Distruggi le istanze che escono dalla stanza

### Debug
- Usa l'azione **Mostra messaggio** per vedere i valori
- Controlla l'output della console per gli errori
- Prova spesso mentre costruisci

---

## Esempio: IA nemica semplice

```
Evento Creazione:
  - Imposta allarme[0] = 60 (1 secondo a 60 FPS)
  - Imposta direzione = random(360)
  - Imposta velocità = 2

Evento Allarme[0]:
  - Imposta direzione = random(360)
  - Imposta allarme[0] = 60

Collisione con obj_player:
  - Imposta vite relativo = -1
  - Distruggi istanza
```

---

## Prossimi passi

- [[Editor_Stanze_it]] - Posiziona gli oggetti nei tuoi livelli di gioco
- [[Eventi_e_Azioni_it]] - Riferimento completo di tutti gli eventi e azioni
- [[Programmazione_Visuale_it]] - Impara la programmazione a blocchi con Blockly
