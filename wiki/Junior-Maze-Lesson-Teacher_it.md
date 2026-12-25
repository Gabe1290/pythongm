# Il mio primo labirinto (edizione Junior): guida per l'insegnante

*[Home](Home_it) | [Risorse per insegnanti](Teacher-Resources) (in inglese)*

**Scarica:** [Progetto di partenza](downloads/Junior-Maze-Starter.zip) · [Progetto finito](downloads/Junior-Maze-Finished.zip)

---

## In breve

| | |
|---|---|
| Età | Da 8 a 9 anni, con l'edizione **Junior** di PyGameMaker |
| Durata | 90 minuti |
| Gli alunni realizzano | Un labirinto su una sola schermata: disegnare un eroe e un traguardo, muovere l'eroe con le frecce, fermarsi contro i muri, vincere al traguardo, esportare in un unico file `.html` |
| Serve | PyGameMaker in modalità Junior, il progetto di partenza, un browser. Per giocare a questo gioco **non** serve internet |
| Scheda dell'alunno | Labirinto Junior: scheda dell'alunno (una per alunno) |

Tutta la lezione usa solo blocchi presenti nella barra degli strumenti Junior. Il gioco
finito è stato eseguito nel vero motore di gioco, esportato e giocato in un browser per
verificarlo.

## Prima della lezione (15 minuti, una volta)

1. **Attiva la modalità Junior** su ogni computer: Strumenti > Preferenze > Generale >
   Edizione IDE > Junior, poi riavvia l'IDE.
2. **Copia il progetto di partenza** (`Junior-Maze-Starter.zip`, dalla pagina del wiki o
   da `wiki/downloads/`) e decomprimilo, così ogni alunno ha una cartella chiamata
   **My Maze**.
3. **Prova la lezione tu stesso una volta.** La versione finita da confrontare è in
   `Junior-Maze-Finished.zip`.
4. **Decidi come il gioco arriverà su un telefono** (vedi "Giocare su un telefono" più
   sotto). Fallo prima della lezione, non dopo.
5. Stampa la scheda dell'alunno, oppure mostrala su un secondo schermo.

> INFO: Se su un computer è stato scelto una volta un altro tema o un altro carattere
> nelle Preferenze, il carattere più grande di Junior non si applica. Reimpostali lì.

## Cosa contiene il progetto di partenza

Un'immagine di muro marrone (`spr_wall`), un oggetto muro **Solido** (`obj_wall`) e una
stanza vuota di 640 per 416 pixel (`room0`) con il bordo già costruito. Gli alunni disegnano
il proprio eroe e il proprio traguardo e fanno il resto. La stanza ha una griglia di 32
pixel e l'aggancio alla griglia è attivo.

**Dimensione della finestra.** La finestra del gioco ha esattamente la dimensione della
stanza, qui piccola di proposito (640 per 416 pixel, 20 per 13 quadretti), così l'intero
labirinto si costruisce e si verifica in una lezione. Se un alunno vuole un'area di gioco più
grande, non allargare la stanza (i muri del bordo resterebbero aperti sul nuovo lato);
indirizzalo alla lezione successiva, "Labirinto del tesoro", la cui stanza di partenza è di
960 per 640 pixel.

## Piano della lezione (90 minuti)

| Tempo | Parte | Cosa succede | Se sei in ritardo |
|---|---|---|---|
| 0-10 | Riscaldamento | Mostra il gioco finito (giocalo, se possibile su un telefono). Chiedi: di cosa ha bisogno? Un eroe, dei muri, un traguardo | Salta la discussione |
| 10-15 | 1. Aprire | Aprire il progetto di partenza, premere F5 | |
| 15-30 | 2. Sprite | Crea sprite due volte (eroe, traguardo) | Dai loro i disegni del progetto finito |
| 30-50 | 3. Eroe | Crea oggetto, sei righe di Blockly | Mostra la prima riga alla lavagna, poi la copiano |
| 50-60 | 4. Traguardo | Un oggetto, due blocchi | |
| 60-80 | 5. Labirinto | Dipingere i muri, piazzare eroe e traguardo, provare | Dai un labirinto pronto: apri la stanza del progetto finito |
| 80-88 | 6. Esportare | Esportare in HTML5, aprire nel browser | Fai l'esportazione come dimostrazione per la classe |
| 88-90 | Chiusura | Scambiarsi i giochi e giocare; le domande "Pensaci" | |

Le parti da 2 a 4 sono uguali per tutti. Nella parte 5 gli alunni mettono la loro
creatività, quindi proteggi quel tempo.

## Svolgimento e problemi frequenti

**Parte 2, disegnare.** Crea sprite apre un'immagine vuota di 32 per 32 pixel nell'editor
degli sprite. Ricorda agli alunni di cliccare su Salva nell'editor. Un nome di sprite già
esistente dà il messaggio "Nome già in uso" invece di sovrascrivere.

**Parte 3, l'eroe.** Sei eventi: quattro frecce tenute premute, Nessun tasto e una
collisione con `obj_wall`. Le righe si possono copiare: gli alunni usano clic destro >
Duplica e cambiano il tasto e il numero.

- Senza **Nessun tasto** l'eroe non si ferma mai.
- Senza la riga di **collisione** l'eroe attraversa i muri: il fatto che il muro sia Solido
  non lo ferma da solo (verificato: è uscito dalla stanza). È la riga di collisione con
  **ferma movimento** a fare del muro un muro.
- Una velocità di 4 sposta l'eroe di 4 pixel a ogni passo, 60 passi al secondo.

**Parte 4, il traguardo.** L'oggetto traguardo contiene la logica della vittoria: *quando
collisione con obj_hero: Mostra messaggio, poi Riavvia stanza*. Il messaggio può dire
qualsiasi cosa, e la punteggiatura non è un problema.

**Parte 5, il labirinto.**

- **Largo due quadretti.** È la regola più importante. L'eroe si ferma dove si rilascia il
  tasto, non sulla griglia. In un corridoio di un quadretto può finire qualche pixel fuori
  posto e incastrarsi. Ogni corridoio del labirinto di riferimento è largo due quadretti, e
  un test lo gioca con l'eroe spostato fino a 24 pixel dalla griglia e raggiunge sempre il
  traguardo.
- Tenere premuto il mouse e trascinare dipinge una fila di muri. Un clic ne piazza uno.
- Controlla che il labirinto si possa finire prima dello scambio.
- Piazza l'eroe e il traguardo dentro il bordo, su quadretti liberi.

## Esportare

File > Esporta come HTML5 apre una normale finestra di salvataggio, con il nome del progetto
già scritto, e poi propone di aprire il gioco nel browser. Il risultato è **un solo file**
(`.html`). Questo gioco non ha codice Python, quindi per giocarci non serve internet. Sopra
il gioco la finestra mostra **Score** e **Lives**; questo labirinto non li usa, ma gli alunni
potrebbero chiederlo. Si possono ignorare.

## Giocare su un telefono

Cosa si sa:

- La pagina esportata riconosce uno schermo touch e allora mostra quattro pulsanti a freccia
  sotto il gioco. Tenendo premuto un pulsante l'eroe si muove. Questo è stato verificato in
  un browser delle dimensioni di un telefono su un computer, **non su un vero telefono**.
- La pagina del gioco è fatta per schermi stretti e si rimpicciolisce per starci.

Cosa prevedere:

- **Portare il file sul telefono.** Spesso i telefoni non riescono ad aprire un file `.html`
  dalla loro memoria (soprattutto gli iPhone). Il modo affidabile è mettere il file a un
  **indirizzo web** (lo spazio web della scuola o un servizio di hosting gratuito) e aprire
  quell'indirizzo sul telefono. Questo non è stato provato qui.
- **Velocità su uno schermo veloce.** Il gioco esportato fa 60 passi al secondo qualunque sia
  la frequenza dello schermo, quindi l'eroe si muove alla stessa velocità su un telefono a
  60, 90 o 120 Hz. (Le esportazioni più vecchie facevano un passo per ogni aggiornamento
  dello schermo e su uno schermo veloce andavano fino al doppio della velocità: esporta di
  nuovo un file vecchio.) Verificato con uno schermo simulato da 30 a 144 Hz, non su un vero
  telefono.

## Differenziazione

- **Chi ha bisogno di aiuto:** parte dalla stanza del progetto finito e cambia solo i muri,
  oppure copia un labirinto stampato.
- **Per andare oltre:** aggiungere monete che danno punti (il tutorial 2, "Il tuo primo
  gioco", insegna i blocchi del punteggio), o un secondo traguardo. Entrambi usano blocchi
  presenti nella barra Junior.

## Valutazione

Chiedi a ogni alunno di mostrarti: uno sprite disegnato da sé, un eroe che si muove e si
ferma contro i muri, un labirinto che si può finire e il file `.html` esportato che funziona
nel browser. Le tre domande "Pensaci" vanno bene come biglietto di uscita.

## Risoluzione dei problemi

| Sintomo | Causa e soluzione |
|---|---|
| L'eroe non si muove | L'eroe non è piazzato nella stanza, oppure mancano le righe delle frecce |
| L'eroe attraversa i muri | Manca la riga di collisione (**Quando collisione con** obj_wall, **ferma movimento**) sull'eroe |
| L'eroe è incastrato in un corridoio | Il corridoio è largo un quadretto. Allargarlo |
| Al traguardo non succede niente | Il traguardo ha bisogno dell'evento di collisione con `obj_hero` |
| "Hai vinto!" si ripete | Dovrebbe comparire una volta, poi la stanza riparte. Controllare che **Riavvia stanza** sia sotto lo stesso evento |
| Finestra di gioco grigia | Computer lento o con poca memoria. Aspettare, poi riprovare |
| Cancellato qualcosa | Strumenti > Ripristina risorse eliminate |
