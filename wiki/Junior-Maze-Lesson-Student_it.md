# Il mio primo labirinto: un gioco da giocare sul telefono

*[Home](Home_it) | [Risorse per insegnanti](Teacher-Resources) (in inglese)*

---

## Come usare questa scheda

Hai circa 90 minuti. Fai ogni parte sullo schermo, poi spunta la casella.
Sei bloccato? Chiedi prima al tuo vicino, poi all'insegnante. Alla fine avrai un gioco
che si gioca in un browser, e perfino su un telefono!

## Parte 1: apri il tuo labirinto (5 min)

- [ ] Clicca su **File > Apri progetto...** e apri la cartella **My Maze**.
- [ ] Guarda l'elenco a sinistra. Hai uno **spr_wall** (immagine), un **obj_wall** (il
      muro) e una stanza chiamata **room0**.
- [ ] Premi il triangolo verde (oppure **F5**) per provare. Vedi una scatola vuota.
      Chiudi la finestra del gioco.

> TIP: Premi spesso **Salva**. Il pulsante con il dischetto salva il tuo gioco.

## Parte 2: disegna il tuo eroe e il tuo traguardo (15 min)

- [ ] Clicca su **Risorse > Crea sprite...**. Chiamalo `spr_hero`, poi OK.
- [ ] Disegna il tuo eroe! Riempi il quadrato. Clicca su **Salva**.
- [ ] Rifallo per il traguardo. Chiamalo `spr_goal`. Fallo diverso dall'eroe e dai muri.

> TIP: I nomi usano solo lettere, cifre e `_`. Niente spazi!

## Parte 3: fai muovere l'eroe (20 min)

- [ ] Clicca su **Risorse > Crea oggetto...**. Chiamalo `obj_hero`.
- [ ] In **Sprite**, scegli `spr_hero`.
- [ ] Nella zona **Blockly**, costruisci questi blocchi. Trascinali da sinistra.

| Quando succede questo | Fai questo |
|---|---|
| **Tastiera:** Freccia sinistra (tenuta) | **imposta velocità orizzontale a** -4 |
| **Tastiera:** Freccia destra (tenuta) | **imposta velocità orizzontale a** 4 |
| **Tastiera:** Freccia su (tenuta) | **imposta velocità verticale a** -4 |
| **Tastiera:** Freccia giù (tenuta) | **imposta velocità verticale a** 4 |
| **Tastiera: Nessun tasto** | **ferma movimento** |
| **Quando collisione con** obj_wall | **ferma movimento** |

- [ ] Clicca su **Salva**.

> TIP: Clicca con il tasto destro su un blocco e scegli **Duplica**. È più veloce che
> trascinarne uno nuovo ogni volta.

> INFO: Un segno meno fa andare l'eroe a sinistra o in su. Un numero positivo lo fa
> andare a destra o in giù.

## Parte 4: crea il traguardo (10 min)

- [ ] Crea un oggetto chiamato `obj_goal`. Dagli `spr_goal`.
- [ ] Costruisci questi blocchi:

| Quando succede questo | Fai questo |
|---|---|
| **Quando collisione con** obj_hero | **Mostra messaggio** "Hai vinto!" |
| (lo stesso evento) | **Riavvia stanza** |

Metti i due blocchi uno sotto l'altro, sotto lo stesso evento.

## Parte 5: costruisci il tuo labirinto (20 min)

- [ ] Apri **room0** (doppio clic nell'elenco).
- [ ] Clicca su **obj_wall**. Tieni premuto il pulsante del mouse e **trascina** per
      dipingere un muro.
- [ ] Clicca su **obj_hero** e clicca una volta in alto a sinistra nella stanza.
- [ ] Clicca su **obj_goal** e clicca una volta lontano dal tuo eroe.
- [ ] Premi **F5** e gioca! Riesci a raggiungere il traguardo?

> INFO: Fai **ogni corridoio largo due quadretti**. Il tuo eroe è largo un quadretto e
> non si ferma sempre al centro di un corridoio. In un corridoio di un solo quadretto
> l'eroe può restare incastrato.

> DONE: Vedi il tuo eroe, il tuo traguardo e i tuoi muri. L'eroe si ferma contro un
> muro. Quando tocchi il traguardo, compare "Hai vinto!".

## Parte 6: condividi il tuo gioco (10 min)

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
| L'eroe non si ferma mai | Aggiungi **Tastiera: Nessun tasto** con **ferma movimento** |
| L'eroe attraversa i muri | Aggiungi **Quando collisione con** obj_wall con **ferma movimento** |
| L'eroe è incastrato in un corridoio | Fai il corridoio largo due quadretti |
| Al traguardo non succede niente | Il traguardo ha bisogno di **Quando collisione con** obj_hero |
| Ho cancellato qualcosa per sbaglio | **Strumenti > Ripristina risorse eliminate...** |

## Parole da sapere

- **Sprite**: un'immagine
- **Oggetto**: qualcosa nel tuo gioco che può fare delle cose
- **Stanza**: un livello
- **Evento**: "quando succede qualcosa"
- **Collisione**: quando due cose si toccano
- **Esportare**: fare una copia del tuo gioco che funziona da sola

## Sfide

- **Prova questo (5 min):** cambia il messaggio con qualcosa di divertente.
- **Vai oltre:** crea un secondo traguardo, o disegna uno sprite più bello per il muro.
- **Inventa:** scambia il computer con un amico o un'amica e prova a finire il suo labirinto.

## Pensaci

1. Perché l'eroe deve fermarsi quando tocca un muro?
2. Che cosa fa il traguardo quando l'eroe lo tocca?
3. Perché facciamo i corridoi larghi due quadretti?
