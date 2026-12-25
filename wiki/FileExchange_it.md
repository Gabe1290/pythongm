# Multigiocatore tramite scambio di file

*[Home](Home_it) | [Rete](Network_it) | [Estensioni](Extensions_it)*

---

PyGameMaker può anche trasformare un progetto in un **gioco multigiocatore a
turni che scambia il suo stato tramite file su un’unità condivisa**, invece che
con una connessione di rete in diretta. È una buona soluzione per una scuola in
cui la connessione diretta da macchina a macchina del [multigiocatore
LAN](Network_it) è bloccata da un firewall (frequente con un profilo di rete
gestito «Pubblico»), ma l’unità condivisa della classe è già aperta a tutte le
macchine. Questo lo fornisce l’estensione **Multigiocatore tramite scambio di
file** (vedi [Estensioni](Extensions_it)).

L’esempio incluso **`fichier_1`, «Scambio di file — Tris»** è un esempio
completo e giocabile: due giocatori fanno un turno a testa, ogni mossa viene
scritta in un file sull’unità condivisa e letta dall’altra macchina. Premi
**Testa gioco** su entrambe le macchine, poi **H** per ospitare su una e **J**
per unirti sull’altra.

Supportati oggi: l’esportazione **desktop** (pygame), come host o come client, e
l’esportazione **Kivy/Android**, anch’essa come host o come client (la sessione
è solo lettura e scrittura di file, quindi un telefono può fare entrambe le
cose). Due cose restano solo per il desktop su un telefono: la schermata della
sala d’attesa (`show_lobby` viene ignorato) e `folder="auto"` (indica la cartella
nell’azione). Vedi «Perché non tutte le esportazioni» più sotto per HTML5 e per
ciò che limita un telefono.

---

## In che cosa è diverso dal multigiocatore LAN

Il [multigiocatore LAN](Network_it) interroga una connessione socket in diretta
circa 60 volte al secondo — perfetto per un avatar condiviso che si muove fluido
in una stanza, ma richiede una connessione diretta tra le macchine che alcune
reti scolastiche bloccano del tutto.

Il multigiocatore tramite scambio di file invece legge e scrive piccoli file su
un’unità di rete condivisa — la stessa unità che entrambe le macchine usano già
per i propri file, che resta quasi sempre aperta anche quando le connessioni
dirette peer-to-peer non lo sono. Controlla se c’è un nuovo turno circa una volta
al secondo, non una volta per fotogramma, perché una vera lettura o scrittura su
un’unità di rete può richiedere da pochi millisecondi a molto di più, a seconda
del server della scuola — un movimento fluido e continuo così non è possibile,
solo un gioco **a turni**: un quiz, il tris, la battaglia navale, un gioco di
trattativa — qualsiasi cosa in cui un giocatore agisce e poi aspetta gli altri.

**Usa il multigiocatore LAN quando** vuoi avatar che si muovono in diretta.
**Usa il multigiocatore tramite scambio di file quando** i turni vanno bene e
devi aggirare un firewall scolastico.

---

## Da dove viene l’idea

Scambiare lo stato di un gioco tramite file, invece che con una connessione in
diretta, non è un’idea nuova — è così che funzionava un intero genere di giochi
multigiocatore prima che le connessioni a Internet sempre attive fossero
comuni:

- **I giochi per corrispondenza (e poi per e-mail)**, che risalgono a decenni
  fa, sono la vera origine: un «arbitro» umano o informatico raccoglieva le
  mosse inviate per posta da ogni giocatore, le elaborava insieme e rispediva i
  risultati. Nessuno doveva essere online — o anche solo sveglio — nello stesso
  momento.
- **VGA Planets** (1992) e **Stars!** (1995), due classici giochi di strategia
  per DOS/Windows, automatizzavano proprio quel processo: il turno di ogni
  giocatore produceva un piccolo file, un programma «host» combinava i file di
  tutti in un risultato per il turno successivo, e i giocatori si scambiavano i
  file su dischetto, via modem o più tardi per e-mail — il file *era* l’intero
  protocollo.
- I giochi «door» delle BBS via modem, come *Trade Wars 2002* e *Legend of the
  Red Dragon*, usavano un’idea simile — il turno di ogni giocatore veniva
  registrato e riletto più tardi da chi ne aveva bisogno, in qualsiasi momento,
  invece di dover essere tutti connessi insieme.

Il multigiocatore tramite scambio di file porta la stessa idea di fondo su
un’unità condivisa della classe, con i giochi di entrambi i giocatori già in
esecuzione nello stesso momento: **la mossa di ogni giocatore è il suo file, e
due giocatori non scrivono mai lo stesso file** — quindi non c’è mai una gara di
cui preoccuparsi, la stessa protezione che i giochi per corrispondenza avevano
gratis perché si leggeva sempre una lettera alla volta.

---

## Come funziona

- Un giocatore chiama **Ospita una partita (scambio di file)**, indicando una
  cartella condivisa che entrambe le macchine raggiungono. Questa macchina
  diventa l’**host** e l’arbitro della partita (`global.player_id` diventa `0`).
- Gli altri giocatori chiamano **Unisciti a una partita (scambio di file)** con
  la stessa cartella. Se l’host non è raggiungibile, **il gioco continua in
  giocatore singolo**, la stessa promessa del [multigiocatore LAN](Network_it).
  `global.player_id` lo assegna l’host (`1`, `2`, ...).
- A ogni turno, ogni giocatore scrive la sua mossa nel proprio file e chiama
  **Termina il turno (scambio di file)** — anche un giocatore che passa senza
  niente di pronto deve chiamarla, così il turno si conclude subito invece di
  aspettare tutta la scadenza. Quando l’host ha la mossa di ogni giocatore atteso
  (o la scadenza passa), pubblica il nuovo stato del gioco che tutti leggono.
- L’identità del giocatore e lo stato del turno si leggono sempre come
  variabili globali: `global.is_host`, `global.player_id`, `global.player_count`,
  `global.round_number` (comincia da **1**, non da 0), `global.turn_ready`,
  `global.waiting_for_players`.
- Una variabile condivisa impostata con **Imposta variabile condivisa (scambio
  di file)** diventa leggibile *ovunque* come `global.<name>` — ma solo quando
  l’host pubblica il turno successivo, non subito come nel [multigiocatore
  LAN](Network_it). Nemmeno la tua modifica si vede prima sul tuo schermo.
  **Una variabile condivisa non impostata vale `0`**, non un testo vuoto —
  controlla `global.<name> != 0` per chiedere «è già stata impostata?».

---

## Le azioni

| Azione | Che cosa fa |
|--------|-------------|
| **Ospita una partita (scambio di file)** | Diventare l’host; creare o prendere la cartella condivisa della partita. |
| **Unisciti a una partita (scambio di file)** | Collegarsi alla cartella condivisa di un host. |
| **Lascia la partita (scambio di file)** | Smettere di giocare; i file degli altri giocatori restano intatti. |
| **Imposta variabile condivisa (scambio di file)** | Preparare una variabile da pubblicare con il tuo prossimo turno. |
| **Leggi variabile condivisa (scambio di file)** | Copiare una variabile condivisa in una variabile globale (per un calcolo). |
| **Termina il turno (scambio di file)** | Consegnare come tua mossa tutto ciò che è stato preparato in questo turno. |
| **Invia messaggio di rete (scambio di file)** | Allegare un piccolo evento personalizzato al tuo prossimo turno. |

Ogni parametro è nel [Riferimento completo delle azioni](Full-Action-Reference_it).

## Gli eventi

| Evento | Si attiva quando |
|--------|------------------|
| **Sessione a file avviata** *(File Session Started)* | Un client finisce di collegarsi alla cartella condivisa dell’host. |
| **Giocatore entrato (file)** *(Player Joined (Files))* | La richiesta di un nuovo giocatore viene accettata. `global.network_sender` / `global.network_player_name` lo indicano. |
| **Turno concluso** *(Round Resolved)* | L’host ha pubblicato lo stato di un nuovo turno e questa macchina l’ha letto. |
| **Giocatore ha saltato il turno** *(Player Skipped Round)* | Il turno di un giocatore non è stato consegnato prima della fine dell’attesa. |
| **Messaggio di rete (scambio di file)** *(Network Message (File Exchange))* | Arriva un **Invia messaggio di rete (scambio di file)** — `global.network_event` / `global.network_data` / `global.network_sender`. |
| **Sessione a file persa** *(File Session Lost)* | La cartella condivisa è diventata illeggibile (unità scollegata, permessi cambiati). |

I nomi tra parentesi sono quelli dell’elenco degli eventi nell’editor degli oggetti; i nomi italiani sono quelli del blocco evento di Blockly.

---

## Un turno minimo di tris (turni decisi dall’host)

In un oggetto che controlla la stanza:

- **Creazione:** `Ospita una partita (scambio di file)` con la cartella
  condivisa, se questa è la macchina dell’insegnante, altrimenti `Unisciti a una
  partita (scambio di file)` con la stessa cartella — poi registra `my_mark`
  («X» per l’host, «O» per chi si è unito) una volta, proprio lì.
- Al clic su una casella, solo se è il turno di questo giocatore: `Imposta
  variabile condivisa (scambio di file)` che registra la casella scelta come
  `my_mark`, poi `Termina il turno (scambio di file)`.
- A ogni turno in cui *non* tocca a te, chiama anche `Termina il turno (scambio
  di file)` senza niente di pronto — un «passo» — così il turno avanza subito
  invece di aspettare tutta la scadenza.
- **Turno concluso:** ridisegna la griglia dalle variabili condivise pubblicate
  (ricordando il controllo `!= 0` per le caselle vuote) e controlla se qualcuno
  ha vinto.

L’esempio incluso **`examples/fichier_1`** («Scambio di file — Tris») mostra
tutto questo per intero, compreso il controllo della vittoria.

---

## Perché non tutte le esportazioni

**HTML5** — una pagina del browser non può scrivere su un percorso qualsiasi di
un’unità condivisa senza permessi in più che un’aula informatica difficilmente
ha concesso, quindi questa estensione lì non ci prova.

**Kivy/Android** — il codice lì funziona, ma scrivere su una condivisione di rete
da un’app per telefono o tablet si scontra con le restrizioni di archiviazione di
oggi: l’app può usare solo cartelle sue o che le sono state concesse, e una
cartella Dropbox o della scuola che il tuo desktop vede di solito non è visibile
per lei. Un dispositivo mobile spesso non è nemmeno sulla stessa rete locale
dell’unità condivisa. Non è stato provato su un dispositivo vero.

Vedi la nota «Supportati oggi» della pagina [Rete](Network_it) per la stessa
storia con il multigiocatore LAN.

---

## Note e limiti

- **Un’unità di rete condivisa su cui entrambe le macchine possono già
  scrivere** — niente Internet, niente server, nessuna porta da aprire, ma
  quell’unità deve essere davvero raggiungibile e scrivibile da entrambe le macchine.
- **Solo a turni.** Con questa estensione non si può muovere nulla in modo
  fluido — per quello c’è il [multigiocatore LAN](Network_it).
- **Decide l’host.** Se le mosse di due giocatori sono davvero in conflitto
  (la stessa casella, per esempio), decide la logica di gioco dell’host — la
  stessa regola «vince la prima mossa valida» che userebbe un normale gioco a
  turni sullo stesso computer.
- Se l’estensione Multigiocatore tramite scambio di file è **disattivata**,
  queste azioni ed eventi semplicemente non fanno nulla — vedi
  [Estensioni](Extensions_it).

---

## Vedi anche

- [Rete](Network_it) — il fratello con connessione in diretta, per i giochi che
  hanno bisogno di un movimento fluido in tempo reale
- [Estensioni](Extensions_it) — come viene fornito il multigiocatore tramite
  scambio di file e come disattivarlo
- [Riferimento completo delle azioni](Full-Action-Reference_it) — ogni azione e
  ogni parametro
- [Riferimento eventi](Event-Reference_it) — gli eventi dello scambio di file nel loro contesto
