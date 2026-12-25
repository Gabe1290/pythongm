# PyGameMaker Junior: crea il tuo gioco

*[Home](Home_it) | [Risorse per insegnanti](Teacher-Resources) (in inglese)*

---

Tieni questo foglio accanto al computer. Fai ogni parte, poi spunta la casella.
Sei bloccato? Chiedi prima al tuo vicino, poi all'insegnante.

## Parte 1: inizia un progetto

Quando il programma si avvia, vedi questo:

![La finestra di PyGameMaker all'avvio, con il pulsante Nuovo progetto](images/junior/en/ide_welcome.png)

- [ ] Clicca su **Nuovo progetto**.
- [ ] Dai un nome al tuo progetto, per esempio `IlMioGioco`.
- [ ] Clicca su **OK**.

## Parte 2: i tuoi strumenti

Guarda in alto nella finestra:

![La barra degli strumenti](images/junior/en/toolbar.png)

- **Nuovo**: inizia un gioco
- **Apri**: apri un gioco che hai salvato
- **Salva**: salva il tuo gioco. Fallo spesso!
- **Triangolo verde**: gioca al tuo gioco (oppure premi **F5**)
- **Spunta verde**: condividi il tuo gioco

A sinistra ci sono le tue **risorse**: sprite, oggetti e stanze.

- Uno **sprite** è un'immagine.
- Un **oggetto** fa delle cose nel tuo gioco.
- Una **stanza** è un livello (una schermata del tuo gioco).

## Parte 3: disegna uno sprite

- [ ] Clicca su **Risorse > Crea sprite...**.
- [ ] Dagli un nome, per esempio `spr_hero`.
- [ ] Scegli un colore e disegna con la matita.
- [ ] Clicca su **Salva**.

![L'editor degli sprite, con un disegno rotondo arancione](images/junior/en/sprite_editor.png)

> TIP: Fai iniziare i nomi dei tuoi sprite con `spr_`.

## Parte 4: fai muovere un oggetto in 4 direzioni

- [ ] Clicca su **Risorse > Crea oggetto...** e chiamalo `obj_hero`.
- [ ] In **Sprite**, scegli il tuo sprite.
- [ ] Aggiungi 4 blocchi **Tastiera** (Freccia sinistra, Freccia destra, Freccia su,
      Freccia giù). In ognuno metti **imposta velocità orizzontale a** o **imposta
      velocità verticale a**: sinistra -4, destra 4, su -4, giù 4.
- [ ] Aggiungi **Tastiera: Nessun tasto**, poi **ferma movimento**, così il tuo eroe si
      ferma quando non tocchi niente.

![I blocchi dell'oggetto: uno per ogni tasto freccia](images/junior/en/objet_blockly.png)

> TIP: Clicca con il tasto destro su un blocco per duplicarlo o cancellarlo. Duplica il
> blocco **Freccia sinistra** tre volte, poi in ogni copia cambia solo il tasto e il
> numero!

## Parte 5: costruisci una stanza e gioca

- [ ] Clicca su **Risorse > Crea stanza...** e chiamala **room0**.
- [ ] Fai doppio clic su **room0** nell'elenco **Stanze** a sinistra.
- [ ] Clicca sul tuo oggetto nell'elenco, poi clicca nella stanza per piazzarlo.

![La stanza con l'eroe piazzato](images/junior/en/salle_editeur.png)

- [ ] Premi il **triangolo verde** (oppure **F5**) per giocare.

> TIP: Se vuoi, puoi rinominare **room0** (clic destro > Rinomina).

> DONE: Vedi il tuo sprite nel gioco e riesci a muoverlo.

## Parte 6: condividi il tuo gioco

- [ ] Clicca su **File > Esporta come HTML5...**.
- [ ] Scegli una cartella.
- [ ] Clicca su **Sì** per aprirlo nel browser.

Ottieni un file che finisce con `.html`. Mandalo a un amico o a un'amica: potrà giocarci!

## Parte 7: BONUS: raccogli la frutta!

Il tuo gioco funziona già. Se hai ancora tempo, aggiungi dei punti!

- [ ] Crea uno sprite `spr_fruit` (un piccolo cerchio rosso o giallo).
- [ ] Crea un oggetto `obj_fruit` con questo sprite.
- [ ] Apri **obj_hero** e aggiungi l'evento **Quando collisione con obj_fruit**.
- [ ] Mettici 2 blocchi: **Aggiungi al punteggio 10** e **Distruggi altra istanza**.
- [ ] Aggiungi l'evento **Quando disegnare**, con il blocco **mostra punteggio a x: 10
      y: 10**.

![I blocchi bonus: collisione con il frutto (punteggio e distruggi) e il punteggio disegnato](images/junior/en/objet_blockly_bonus.png)

- [ ] Torna in **room0** e piazza 2 o 3 `obj_fruit` nella stanza.

![La stanza con l'eroe e tre frutti piazzati](images/junior/en/salle_fruits.png)

- [ ] Premi **F5**: raccogli la frutta per vincere punti!

> DONE: Il tuo punteggio sale e il frutto sparisce quando lo tocchi.

## Sei bloccato?

| Cosa succede | Prova così |
|---|---|
| Il mio oggetto non si muove | C'è un blocco sotto **Tastiera**? L'oggetto è nella stanza? |
| Il mio eroe non si ferma mai | Aggiungi **Tastiera: Nessun tasto** + **ferma movimento** |
| Non vedo il mio sprite | Hai scelto lo sprite nella casella **Sprite**? |
| Ho cancellato qualcosa per sbaglio | **Strumenti > Ripristina risorse eliminate...** |
| Il gioco mostra una finestra grigia | Aspetta un po', poi riprova |
| Il mio punteggio non sale | L'evento di collisione è su **obj_hero**, con l'oggetto giusto scelto? |

## Parole da sapere

- **Sprite**: un'immagine
- **Oggetto**: una cosa che fa delle azioni
- **Stanza**: un livello (una schermata del tuo gioco)
- **Blocco**: un pezzo del tuo programma
- **Collisione**: quando due oggetti si toccano
- **Punteggio**: i tuoi punti

## Sfide

- **Prova questo:** cambia il colore del tuo frutto, o quanti punti vale.
- **Vai oltre:** aggiungi un secondo tipo di frutto che vale più punti.

## Pensaci

1. A cosa serve il blocco **Tastiera**?
2. Qual è la differenza tra uno sprite e un oggetto?
