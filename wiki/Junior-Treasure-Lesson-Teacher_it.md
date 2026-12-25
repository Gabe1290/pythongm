# Labirinto del tesoro (edizione Junior): guida per l'insegnante

*[Home](Home_it) | [Risorse per insegnanti](Teacher-Resources) (in inglese)*

**Scarica:** [Progetto di partenza](downloads/Junior-Treasure-Starter.zip) · [Progetto finito](downloads/Junior-Treasure-Finished.zip)

---

## In breve

| | |
|---|---|
| Età | Da 8 a 9 anni, con l'edizione **Junior** di PyGameMaker |
| Durata | 90 minuti. È la seconda lezione sul labirinto: se puoi, fai prima "Il mio primo labirinto" |
| Gli alunni realizzano | Un labirinto del tesoro: disegnare l'eroe, creare gli oggetti, costruire un labirinto con porte, gemme, una chiave, un cuore e bombe, programmarlo, esportarlo in un unico file `.html` |
| Serve | PyGameMaker in modalità Junior, il progetto di partenza, un browser. Per giocare a questo gioco **non** serve internet |
| Scheda dell'alunno | Labirinto del tesoro Junior: scheda dell'alunno (una per alunno) |

Tutta la lezione usa solo blocchi presenti nella barra degli strumenti Junior. Il gioco
finito è stato eseguito nel vero motore di gioco, esportato e giocato in un browser per
verificare ogni meccanica.

> INFO: Questa lezione è ambiziosa per alunni di 8-9 anni in 90 minuti. Se la classe è
> lenta, fermati dopo la 5b (gemme) e finisci il resto la volta successiva. Le priorità
> sono indicate nel piano della lezione.

## Prima della lezione (15 minuti, una volta)

1. **Attiva la modalità Junior** su ogni computer: Strumenti > Preferenze > Generale >
   Edizione IDE > Junior, poi riavvia l'IDE.
2. **Copia il progetto di partenza** (`Junior-Treasure-Starter.zip`, dalla pagina del wiki
   o da `wiki/downloads/`) e decomprimilo, così ogni alunno ha una cartella chiamata
   **Treasure Maze**.
3. **Prova la lezione tu stesso una volta.** La versione finita da confrontare è in
   `Junior-Treasure-Finished.zip`.
4. **Usa un PyGameMaker aggiornato per l'esportazione.** Le versioni più vecchie
   dell'esportazione HTML5 non supportavano "Distruggi tutte le istanze di", quindi nel
   browser la chiave spariva senza aprire le porte. È stato corretto insieme a questa
   lezione.
5. **Decidi come il gioco arriverà su un telefono** (vedi "Giocare su un telefono").
6. Stampa la scheda dell'alunno, oppure mostrala su un secondo schermo.

## Cosa contiene il progetto di partenza

- **Sette immagini pronte**: `spr_wall`, `spr_door`, `spr_gem`, `spr_key`, `spr_heart`,
  `spr_bomb`, `spr_goal`.
- **`obj_wall`**, con `spr_wall`, **non ancora Solido**. Deve esistere perché il bordo
  della stanza è costruito con lui. Gli alunni spuntano Solido nella parte 3.
- **`room0`**: 960 per 640 pixel (30 per 20 quadretti), su una griglia di 32 pixel, con il
  bordo costruito e niente dentro.

Gli alunni disegnano solo l'eroe. Tutto il resto lo creano, lo costruiscono e lo
programmano loro.

## Dimensione della finestra (se un alunno vuole un'area di gioco più grande)

La finestra del gioco ha esattamente la dimensione della stanza. "Il mio primo labirinto"
usa una stanza piccola (640 per 416 pixel, 20 per 13 quadretti); questa lezione ne usa una
più grande (960 per 640 pixel, 30 per 20 quadretti), che lascia spazio a un labirinto più
lungo, a corridoi più larghi e a più oggetti. Gli alunni non impostano mai da soli la
dimensione della finestra, e la scheda dell'alunno non ne parla.

Se un alunno chiede una finestra più grande:

- **La risposta più semplice:** la stanza più grande è già quella di questo progetto di
  partenza. Un alunno che ha finito "Il mio primo labirinto" e lo trovava stretto può
  semplicemente fare questa lezione dopo.
- **Non allargare semplicemente una stanza esistente.** I muri del bordo sono piazzati
  quadretto per quadretto, quindi una stanza più grande avrebbe un lato aperto da
  ricostruire prima, e l'eroe uscirebbe dal labirinto da lì.
- **Ogni corridoio deve restare largo due quadretti**, qualunque sia la dimensione della
  stanza.
- **Su un telefono** la pagina esportata si rimpicciolisce alla larghezza dello schermo,
  quindi una stanza più grande significa un'immagine più piccola. La pagina è stata
  verificata in un browser delle dimensioni di un telefono su un computer, non su un vero
  telefono, quindi provala prima di promettere una stanza più larga; molto più larga rende
  l'eroe e gli oggetti piccoli da vedere e da guidare.

## Piano della lezione (90 minuti)

| Tempo | Parte | Cosa succede | Se sei in ritardo |
|---|---|---|---|
| 0-5 | Riscaldamento | Gioca al gioco finito. Chiedi: di quali pezzi ha bisogno? | Salta la discussione |
| 5-10 | 1. Aprire | Aprire il progetto di partenza, guardare le risorse, F5 | |
| 10-20 | 2. Eroe | Crea sprite, disegnare l'eroe | Dai un eroe pronto dal progetto finito |
| 20-32 | 3. Oggetti | Spuntare Solido sul muro, creare 7 oggetti | Lavoro a coppie: uno legge la tabella, uno clicca |
| 32-47 | 4. Labirinto | Dipingere i muri, piazzare porta, chiave, gemme, bombe, cuore, traguardo, eroe | Dai la stanza finita |
| 47-55 | 5a. Eroe | Sette righe di blocchi | **Priorità 1** |
| 55-59 | 5b. Gemme | Punti, poi sparire | **Priorità 1** |
| 59-63 | 5c. Chiave | Distruggere tutte le porte | Priorità 2 |
| 63-66 | 5d. Cuore | Una vita in più | Priorità 3: da saltare per prima |
| 66-72 | 5e. Bombe | Perdere una vita, tornare alla partenza | Priorità 2 |
| 72-78 | 5f. Traguardo | La domanda "nessuna gemma rimasta" | **Priorità 1** |
| 78-80 | 5g. Fine del gioco | Altro evento: Niente più vite | Priorità 3: da saltare per prima |
| 80-87 | 6. Esportare | Esportare in HTML5, aprire nel browser | Fallo come dimostrazione per la classe |
| 87-90 | Chiusura | Scambiarsi i giochi e giocare; le domande "Pensaci" | |

Se il tempo è poco, passa dalla 5b direttamente alla 5f: l'eroe, le gemme e il traguardo
fanno già un gioco completo. Poi aggiungi la chiave, le bombe, il cuore e la fine del gioco
in quest'ordine.

## Svolgimento e problemi frequenti

**Parte 2, l'eroe.** Crea sprite apre un'immagine vuota di 32 per 32 pixel. La zona di
collisione segue i pixel disegnati (non trasparenti), quindi un eroe che riempie il
quadrato è il più grande, e un eroe con i bordi vuoti scivola più facilmente nei corridoi.
Funzionano entrambi nei corridoi di due quadretti.

**Parte 3, gli oggetti.** Otto oggetti in tutto. Solo il muro e la porta sono Solidi.

> INFO: In questo gioco sono le **righe di collisione** a fermare l'eroe, non
> l'impostazione Solido: un muro Solido da solo non lo ferma (verificato: l'eroe lo
> attraversa). Chiediamo comunque Solido perché è l'impostazione corretta per muri e porte,
> e alcuni altri blocchi, come Rimbalza, ne dipendono.

**Parte 4, il labirinto.**

- **Largo due quadretti.** L'eroe si ferma dove si rilascia il tasto, non sulla griglia.
  In un corridoio di un quadretto può finire qualche pixel fuori posto e incastrarsi. Il
  labirinto di riferimento ha corridoi larghi due o tre quadretti; un test lo gioca con
  l'eroe spostato fino a 16 pixel dalla griglia.
- **Una porta** è una colonna di oggetti porta di traverso in un corridoio, larga come il
  corridoio. Gli alunni spesso ne piazzano uno solo e lasciano un varco: l'eroe ci gira
  intorno.
- **La chiave deve venire prima.** Deve essere raggiungibile senza passare da una porta.
  Controlla ogni labirinto prima dello scambio.
- **Le bombe** vanno lungo il bordo di un corridoio, mai di traverso. Il labirinto di
  riferimento mette ogni bomba sulla fila di bordo di un corridoio di tre quadretti.

**Parte 5, la programmazione.**

- 5a, l'eroe: come in "Il mio primo labirinto". Senza le due righe di **collisione** l'eroe
  attraversa muri e porte.
- 5b, le gemme: è la gemma a fare il lavoro: *quando collisione con obj_hero: Aggiungi al
  punteggio 10, Distruggi questa istanza*.
- 5c, la chiave: **Distruggi tutte le istanze di** obj_door toglie ogni porta della stanza.
  Poi **Distruggi questa istanza** toglie la chiave.
- 5e, le bombe: l'evento ce l'ha l'**eroe**, quindi **Distruggi altra istanza** vuol dire la
  bomba. I quattro blocchi vengono eseguiti in ordine: perdere una vita, la bomba sparisce,
  fermarsi, tornare a casa. Senza **ferma movimento** l'eroe continua a muoversi se un tasto
  è tenuto premuto.
- 5f, il traguardo: il blocco **Se** chiede quante gemme esistono (*numero di oggetti
  obj_gem == 0*). I blocchi messi nel suo spazio **allora** vengono eseguiti quando la
  risposta è sì, quelli nel suo spazio **altrimenti** quando è no. È l'unica idea nuova
  della lezione: prenditi il tuo tempo. La casella dell'oggetto del blocco all'inizio è
  vuota; gli alunni scelgono `obj_gem` nel suo elenco.
- 5g, fine del gioco: il blocco **Altro evento** ha un menu a tendina; scegli **Niente più
  vite**. **Riavvia gioco** ricomincia tutto: punteggio 0, 3 vite, e tornano ogni gemma,
  porta, chiave, cuore e bomba (verificato nel motore di gioco e in un browser).

## Esportare

File > Esporta come HTML5 apre una normale finestra di salvataggio, con il nome del progetto
già scritto, e poi propone di aprire il gioco nel browser. Il risultato è **un solo file**
(`.html`). Questo gioco non ha codice Python, quindi per giocarci non serve internet. La
barra sopra il gioco mostra **Score** e **Lives**, che questo gioco usa davvero.

## Giocare su un telefono

Cosa si sa:

- La pagina esportata riconosce uno schermo touch e allora mostra quattro pulsanti a freccia
  sotto il gioco. Tenendo premuto un pulsante l'eroe si muove. Questo è stato verificato in
  un browser delle dimensioni di un telefono su un computer, **non su un vero telefono**.
- La pagina del gioco è fatta per schermi stretti e si rimpicciolisce per starci.
- Ogni meccanica di questo gioco (gemme, chiave e porte, cuore, bombe, traguardo, fine del
  gioco) è stata verificata in un browser senza finestra, portando l'eroe su ogni oggetto.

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

- **Chi ha bisogno di aiuto:** parte dalla stanza finita e cambia solo i muri, oppure copia
  un labirinto stampato. Fai solo le priorità 1 e 2.
- **Per andare oltre:** una seconda chiave e una seconda serie di porte, una gemma nascosta
  dietro una porta, o più punti per alcune gemme. Tutto usa blocchi della barra Junior.

## Valutazione

Chiedi a ogni alunno di mostrarti: l'eroe che ha disegnato, un labirinto che si può finire,
almeno tre meccaniche funzionanti (per esempio le gemme, una porta con la chiave e una bomba)
e il file `.html` esportato che funziona nel browser. Le tre domande "Pensaci" vanno bene come
biglietto di uscita.

## Risoluzione dei problemi

| Sintomo | Causa e soluzione |
|---|---|
| L'eroe attraversa muri o porte | Manca una riga di collisione sull'eroe (**Quando collisione con** obj_wall o obj_door, **ferma movimento**) |
| L'eroe è incastrato in un corridoio | Il corridoio è largo un quadretto. Allargarlo |
| La chiave non fa niente | **Distruggi tutte le istanze di** obj_door manca o punta all'oggetto sbagliato |
| La porta non si apre mai | La chiave è dietro la porta. Spostarla |
| Il traguardo dice sempre "Prima raccogli tutte le gemme!" | Una gemma è in un posto irraggiungibile, oppure il numero nel blocco **Se** non è 0 |
| Il traguardo fa vincere subito | Manca il blocco **Se**, oppure il suo oggetto non è obj_gem (all'inizio è vuoto) |
| La bomba non fa niente | L'evento va sull'eroe: **Quando collisione con** obj_bomb |
| L'eroe non riesce a schivare una bomba | La bomba blocca tutto il corridoio. Spostarla sul bordo |
| Nel browser le porte restano dopo la chiave | Una vecchia versione dell'esportazione. Aggiornare PyGameMaker ed esportare di nuovo |
| Finestra di gioco grigia | Computer lento o con poca memoria. Aspettare, poi riprovare |
| Cancellato qualcosa | Strumenti > Ripristina risorse eliminate |
