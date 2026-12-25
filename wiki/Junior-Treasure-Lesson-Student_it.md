# Labirinto del tesoro: gemme, chiavi, porte e bombe

*[Home](Home_it) | [Risorse per insegnanti](Teacher-Resources) (in inglese)*

---

## Come usare questa scheda

Hai circa 90 minuti. Fai ogni parte sullo schermo, poi spunta la casella.
Sei bloccato? Chiedi prima al tuo vicino, poi all'insegnante. Alla fine avrai un vero
gioco del tesoro, e lo trasformerai in **un solo file** che funziona in un browser, e
perfino su un telefono!

## Parte 1: apri il tuo gioco (5 min)

- [ ] Clicca su **File > Apri progetto...** e apri la cartella **Treasure Maze**.
- [ ] Guarda l'elenco a sinistra. Hai già sette immagini (sprite): **spr_wall**,
      **spr_door**, **spr_gem**, **spr_key**, **spr_heart**, **spr_bomb** e
      **spr_goal**. C'è anche un **obj_wall** e una stanza chiamata **room0** con i muri
      tutto intorno.
- [ ] Premi il triangolo verde (oppure **F5**) per provare. Vedi una stanza vuota.
      Chiudi la finestra del gioco.

> TIP: Premi spesso **Salva**. Il pulsante con il dischetto salva il tuo gioco.

## Parte 2: disegna il tuo eroe (10 min)

Tutte le altre immagini sono pronte. L'eroe è tuo!

- [ ] Clicca su **Risorse > Crea sprite...**. Chiamalo `spr_hero`, poi OK.
- [ ] Disegna il tuo eroe. Riempi il quadrato. Clicca su **Salva**.

> TIP: I nomi usano solo lettere, cifre e `_`. Niente spazi!

## Parte 3: crea gli oggetti (12 min)

Un'immagine da sola non fa niente. Un **oggetto** è qualcosa nel tuo gioco che può fare
delle cose. Crea un oggetto per ogni immagine.

- [ ] Apri **obj_wall** (doppio clic). Spunta **Solido**.
- [ ] Clicca su **Risorse > Crea oggetto...** per ogni riga di questa tabella. Scegli lo
      sprite. Spunta **Solido** solo dove la tabella dice Sì.

| Nome dell'oggetto | Sprite | Solido? |
|---|---|---|
| obj_wall (c'è già) | spr_wall | **Sì** |
| obj_door | spr_door | **Sì** |
| obj_gem | spr_gem | No |
| obj_key | spr_key | No |
| obj_heart | spr_heart | No |
| obj_bomb | spr_bomb | No |
| obj_goal | spr_goal | No |
| obj_hero | spr_hero | No |

> INFO: Un oggetto **solido** è un oggetto come un muro. I muri e le porte sono solidi.
> Le cose che puoi raccogliere no.

> DONE: Vedi otto oggetti nell'elenco.

## Parte 4: costruisci il tuo labirinto (15 min)

- [ ] Apri **room0** (doppio clic nell'elenco).
- [ ] Clicca su **obj_wall**, tieni premuto il pulsante del mouse e **trascina** per
      dipingere muri dentro il bordo.
- [ ] Piazza gli altri oggetti con un clic ciascuno:

| Piazza | Quanti |
|---|---|
| **obj_hero** | 1, alla partenza |
| **obj_goal** | 1, lontano dall'eroe |
| **obj_gem** | almeno 3 |
| **obj_key** | 1, **prima** della porta |
| **obj_door** | di traverso in un corridoio, larga come il corridoio |
| **obj_heart** | 1, un po' nascosto |
| **obj_bomb** | 2 o 3, lungo il bordo di un corridoio |

> INFO: Fai **ogni corridoio largo due quadretti** o più. Il tuo eroe non si ferma
> sempre al centro di un corridoio. In un corridoio di un solo quadretto può restare
> incastrato.

> TIP: Metti una bomba sul lato di un corridoio largo, mai di traverso su tutto il
> corridoio. L'eroe deve poterci girare intorno.

> TIP: La chiave deve essere in un posto che l'eroe raggiunge **senza** passare da una
> porta!

- [ ] Premi **F5**. Vedi il tuo labirinto. Ancora non si muove niente. È il prossimo passo!

## Parte 5: fallo funzionare (33 min)

Apri ogni oggetto e costruisci i suoi blocchi nella zona **Blockly**. Trascina i blocchi
da sinistra. Clicca su **Salva** dopo ogni oggetto.

### 5a. L'eroe si muove (8 min)

Apri **obj_hero**.

| Quando succede questo | Fai questo |
|---|---|
| **Tastiera:** Freccia sinistra (tenuta) | **imposta velocità orizzontale a** -4 |
| **Tastiera:** Freccia destra (tenuta) | **imposta velocità orizzontale a** 4 |
| **Tastiera:** Freccia su (tenuta) | **imposta velocità verticale a** -4 |
| **Tastiera:** Freccia giù (tenuta) | **imposta velocità verticale a** 4 |
| **Tastiera: Nessun tasto** | **ferma movimento** |
| **Quando collisione con** obj_wall | **ferma movimento** |
| **Quando collisione con** obj_door | **ferma movimento** |

> TIP: Clicca con il tasto destro su un blocco e scegli **Duplica**. È più veloce che
> trascinarne uno nuovo ogni volta.

> DONE: Premi **F5**. L'eroe cammina e si ferma contro muri e porte.

### 5b. Le gemme (4 min)

Apri **obj_gem**. Metti i due blocchi sotto lo stesso evento.

| Quando succede questo | Fai questo |
|---|---|
| **Quando collisione con** obj_hero | **Aggiungi al punteggio** 10 |
| (lo stesso evento) | **Distruggi questa istanza** |

### 5c. La chiave apre le porte (4 min)

Apri **obj_key**.

| Quando succede questo | Fai questo |
|---|---|
| **Quando collisione con** obj_hero | **Distruggi tutte le istanze di** obj_door |
| (lo stesso evento) | **Distruggi questa istanza** |

### 5d. Il cuore (3 min)

Apri **obj_heart**.

| Quando succede questo | Fai questo |
|---|---|
| **Quando collisione con** obj_hero | **Aggiungi alle vite** 1 |
| (lo stesso evento) | **Distruggi questa istanza** |

### 5e. Le bombe (6 min)

È l'eroe a decidere cosa succede. Apri di nuovo **obj_hero** e aggiungi questo evento:

| Quando succede questo | Fai questo |
|---|---|
| **Quando collisione con** obj_bomb | **Aggiungi alle vite** -1 |
| (lo stesso evento) | **Distruggi altra istanza** |
| (lo stesso evento) | **ferma movimento** |
| (lo stesso evento) | **Salta alla posizione iniziale** |

> INFO: "Altra istanza" vuol dire l'altra cosa che è stata toccata: la bomba. La bomba
> esplode e sparisce. L'eroe torna alla partenza.

### 5f. Il traguardo (6 min)

Apri **obj_goal**. Questo fa una domanda: sono rimaste delle gemme? Usa il blocco **Se**.
Ha due spazi: **allora** (quando la risposta è sì) e **altrimenti** (quando la risposta
è no).

| Dove | Blocchi |
|---|---|
| L'evento | **Quando collisione con** obj_hero |
| Sotto l'evento | **Se** numero di oggetti: scegli `obj_gem` nell'elenco, lascia `==` e metti il numero **0** |
| Dentro **allora** | **Mostra messaggio** "Hai vinto!", poi **Riavvia gioco** sotto |
| Dentro **altrimenti** | **Mostra messaggio** "Prima raccogli tutte le gemme!" |

> INFO: la casella dell'oggetto del blocco **Se** all'inizio è vuota — cliccaci e
> scegli `obj_gem` nell'elenco. Se non è rimasta nessuna gemma (0), succedono i blocchi
> dentro **allora**; altrimenti succedono i blocchi dentro **altrimenti**.

### 5g. Fine del gioco (2 min)

Apri di nuovo **obj_hero**.

| Quando succede questo | Fai questo |
|---|---|
| **Altro evento:** Niente più vite | **Mostra messaggio** "Fine del gioco!" |
| (lo stesso evento) | **Riavvia gioco** |

> DONE: Premi **F5** e gioca! Raccogli tutte le gemme, prendi la chiave, apri la porta,
> evita le bombe e raggiungi il traguardo.

## Parte 6: condividi il tuo gioco (7 min)

- [ ] Clicca su **File > Esporta come HTML5...**.
- [ ] Scegli una cartella. Clicca su **Sì** per aprire il gioco nel browser.
- [ ] Guarda nella cartella: hai **un solo file** che finisce con `.html`. È il tuo gioco!
- [ ] Giocaci. Poi mostralo a un amico o a un'amica.

> TIP: Su un telefono o un tablet compaiono sullo schermo dei pulsanti a freccia. Tieni
> premuto un pulsante per muoverti.

## Sei bloccato?

| Cosa succede | Prova così |
|---|---|
| L'eroe non si muove | L'eroe è nella stanza? C'è un blocco sotto **Tastiera**? |
| L'eroe attraversa muri o porte | Aggiungi **Quando collisione con** obj_wall (o obj_door) con **ferma movimento** |
| L'eroe è incastrato in un corridoio | Fai il corridoio largo due quadretti |
| La chiave non fa niente | Hai costruito **Distruggi tutte le istanze di** obj_door in obj_key? |
| Non riesco ad aprire la porta | La chiave è in un posto che l'eroe raggiunge senza passare da una porta? |
| Il traguardo dice "Prima raccogli tutte le gemme!" | C'è ancora una gemma da qualche parte. Trovala! |
| Ho perso tutte le vite | Il gioco ricomincia. Attento alle bombe! |
| Ho cancellato qualcosa per sbaglio | **Strumenti > Ripristina risorse eliminate...** |

## Parole da sapere

- **Sprite**: un'immagine
- **Oggetto**: qualcosa nel tuo gioco che può fare delle cose
- **Solido**: un oggetto che è come un mattone di un muro
- **Evento**: "quando succede qualcosa"
- **Collisione**: quando due cose si toccano
- **Vite**: quanti tentativi ti restano

## Sfide

- **Prova questo (5 min):** cambia i punti che dà una gemma, o i messaggi.
- **Vai oltre:** aggiungi una seconda chiave e altre porte, o nascondi una gemma dietro
  una porta.
- **Inventa:** scambia il computer con un amico o un'amica e prova a vincere il suo
  labirinto.

## Pensaci

1. Che cosa fa la chiave quando l'eroe la tocca?
2. Perché il traguardo può dire "Prima raccogli tutte le gemme!"?
3. Che cosa succede quando perdi tutte le vite?
