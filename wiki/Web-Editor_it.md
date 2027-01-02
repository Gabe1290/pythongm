# Editor web

*[Home](Home_it) | [Iniziare](Iniziare_it) | [Esportare giochi](Esportare_Giochi_it)*

---

L’**editor web di PyGameMaker** è un PyGameMaker più semplice che funziona interamente in un browser web: non c’è
nulla da installare e funziona su un Chromebook della scuola. È pensato per i livelli **Junior** e **Principiante**:
oggetti con blocchi, stanze, sprite e sfondi che disegni o importi, suoni e le prime quattro lezioni.
I progetti passano liberamente dall’editor web al PyGameMaker per desktop e viceversa.

## Aprirlo

L’editor web è online all’indirizzo **[gabe1290.github.io/pythongm](https://gabe1290.github.io/pythongm/)**. Se l’insegnante ti dà un altro indirizzo (una copia della scuola), usa quello. Gli insegnanti che vogliono mettere l’editor online, su un sito della scuola o
su una chiavetta USB, trovano i dettagli in
[docs/WEB_HOSTING.md](https://github.com/Gabe1290/pythongm/blob/main/docs/WEB_HOSTING.md).

L’editor non si apre con un doppio clic sul suo file `index.html`; deve arrivare da un indirizzo web.

## La disposizione

L’editor è organizzato come il PyGameMaker per desktop:

- **la barra degli strumenti** in alto: piccole immagini, ognuna con il suo nome quando ci posi sopra il mouse, e un ☰
  **Menu** all’estrema destra per la lingua e il tema;
- **l’elenco del tuo progetto** a sinistra: Sprite, Suoni, Sfondi, Oggetti, Stanze, Script e Font, con una casella di filtro,
  un **+** per creare uno sprite, uno sfondo, un oggetto, una stanza, uno script o un font, e un menu con il clic destro o una pressione lunga;
- **gli editor** al centro, una **scheda** per ogni sprite, sfondo, oggetto o stanza aperto, dopo una scheda **Benvenuto**;
- **Proprietà** a destra: nome, tipo e anteprima della risorsa selezionata, *Rinomina* ed *Elimina* (e, mentre una
  stanza è aperta, la sua dimensione, il colore di sfondo e l’immagine di sfondo);
- **Tutorial** all’estrema destra quando sono aperti, e una barra di stato in basso.

I riquadri si ridimensionano trascinando le linee tra di loro. Su uno schermo stretto (un tablet, sotto i 1100 pixel
di larghezza circa) l’elenco e il riquadro Proprietà vengono ripiegati e si aprono sopra l’editor con due pulsanti in
più nella barra degli strumenti.

## Su un telefono o un tablet

Su un telefono l’editor si riorganizza perché ogni schermata ci stia:

- la barra degli strumenti tiene l’elenco del progetto, *Salva progetto*, *Testa gioco*, Proprietà e ☰ **Menu**; *Nuovo progetto*, *Apri progetto*, *Esporta come HTML5…*, *Importa immagini o suoni* e *Tutorial* passano nel menu;
- in un oggetto, Sprite, Genitore e le caselle si ripiegano dietro un pulsante **Proprietà ▸**, così i blocchi hanno lo schermo;
- una lezione copre l’editor: **Torna all’editor** la mette via, e **📖 Mostra la lezione** in basso la riporta alla stessa pagina;
- negli editor di disegno gli strumenti e i colori sono strisce sopra il disegno (una colonna accanto quando il telefono è in orizzontale); le altre impostazioni e i fotogrammi sono dietro **Altro ▸**;
- in una stanza un dito piazza gli oggetti; attiva **✋ Scorri** per muoverti nella stanza con un dito, oppure usa due dita.

Un tablet mantiene la disposizione del computer, con pulsanti più grandi. Costruire un gioco intero è più comodo su un tablet o un computer; un telefono va bene per piccole modifiche, le lezioni e per giocare.

## Che cosa puoi fare

| | |
|---|---|
| **Nuovo progetto** | Inizia un progetto vuoto (contiene già una stanza). |
| **Apri progetto** | Apre un progetto salvato come `.zip`, dall’editor web o dal PyGameMaker per desktop. Puoi anche trascinare lo `.zip` sulla pagina. |
| **Importa immagini o suoni** | Aggiungi immagini PNG, JPG, GIF, BMP o WEBP e suoni WAV, OGG, MP3 o M4A (oppure trascinali sulla pagina). Un’immagine diventa uno sprite (per uno sfondo, usa *Importa un’immagine* dal **+** accanto a Sfondi); un suono diventa un suono. |
| **Oggetti** | Un clic sul suo nome (o *Modifica* nel suo menu) apre un oggetto con due schede: **Blocchi** (gli stessi blocchi Blockly del desktop) ed **Elenco** (eventi e azioni come elenco, con le loro impostazioni). Sopra, scegli lo sprite dell’oggetto e il suo *Genitore* (un oggetto da cui eredita eventi e collisioni), e spunta *Visibile*, *Solido* o *Persistente*. |
| **Stanze** | Un clic apre la stanza: scegli un oggetto e clicca per piazzarlo, trascina per spostarlo, usa la gomma o il tasto destro del mouse per toglierlo. Griglia e aggancio sono sopra la stanza; dimensione, colore di sfondo e immagine di sfondo (ripetuta o allungata) in Proprietà. *Annulla* e *Ripeti* funzionano qui. |
| **Sprite** | *Disegna un nuovo sprite* (il **+** accanto a Sprite), oppure clicca su uno per aprirlo. Disegna con matita, gomma, contagocce, riempimento, linea, rettangolo, ellisse e selezione, in qualsiasi colore, anche semitrasparente; aggiungi, copia, sposta e riproduci i fotogrammi dell’animazione; imposta la velocità, l’origine e la collisione precisa; ridimensiona; annulla e ripeti. |
| **Sfondi** | *Disegna un nuovo sfondo* (640 x 480) o importane uno, con gli stessi strumenti. Imposta *Ripeti orizzontalmente* e *Ripeti verticalmente*, controlla i bordi con *Ripetuto 3 x 3* e imposta una griglia di tileset. |
| **Script** | Il **+** accanto a Script crea uno script; un clic ne apre il codice Python, come nell’editor di script della versione desktop (Tab rientra; Esc e poi Tab esce dal riquadro). *Esegui script* lo esegue, con `argument0`–`argument4`; rinominare uno script lo rinomina anche in *Esegui script*. |
| **Font** | Il **+** accanto a Font crea un font; un clic ne apre uno: *Famiglia di caratteri*, *Dimensione* (da 4 a 200), *Grassetto* e *Corsivo*, con una riga di esempio. Un font indica un carattere installato sul computer, come nell’editor di font del desktop; rinominarlo lo rinomina anche in *Imposta font di disegno*. |
| **▶ Testa gioco** | Avvia il gioco al centro della pagina, con le tue ultime modifiche, anche quelle non salvate (F5 dentro un editor fa lo stesso). *Ferma* lo termina. |
| **Esporta come HTML5…** | Scarica il gioco come un unico file `.html`: chiunque può aprirlo in un browser per giocare, senza PyGameMaker. È lo stesso file che crea l’esportazione HTML5 del desktop. |
| **Tutorial** | I primi quattro tutorial, accanto all’editor, con un pulsante *Aggiungi le immagini di questa lezione*. In inglese, francese, tedesco, spagnolo, italiano, polacco, portoghese, russo e sloveno sono scritti per l’editor web stesso: ogni passo nomina i suoi pulsanti e i cassetti di blocchi. Nelle altre lingue le lezioni sono quelle del desktop, con una nota che spiega come si fanno qui i loro passi. |
| **Lingua** | Nel menu ☰: English, Français, Deutsch, Español, Italiano, Polski, Português, Русский, Slovenščina, Українська. |
| **Tema** | Nel menu ☰: *Predefinito*, *Chiaro* o *Scuro*, i tre del desktop. Finché non ne scegli uno, l’editor segue l’impostazione chiara o scura del computer; la scelta resta in questo browser. |

## Salvare il tuo lavoro

- **L’editor tiene una bozza in questo browser** mentre lavori (*Salvataggio automatico: attivo*). Se la pagina viene
  chiusa per sbaglio, la volta successiva propone di **ripristinare** la bozza.
- **La bozza resta in questo browser su questo computer, a questo indirizzo.** Per conservare il tuo lavoro, portarlo
  a casa o aprirlo nel PyGameMaker per desktop, usa **Salva progetto** e conserva il file.
- Se l’editor dice *Il salvataggio automatico qui non è disponibile* (navigazione privata, alcune impostazioni
  scolastiche), salva spesso uno `.zip`.
- Aprire un altro progetto mentre quello aperto ha modifiche non salvate chiede prima conferma.

## Usarlo senza Internet

Dopo averlo aperto una volta con una connessione, l’editor si apre e funziona anche **senza Internet** allo stesso
indirizzo: le lezioni, tutte le lingue, **▶ Testa gioco** ed **Esporta come HTML5…**.

- Mentre la rete manca, nella barra degli strumenti compare il segno **Senza rete**. Il ☰ **Menu** dice *Disponibile
  senza rete* quando l’editor è pronto; fino ad allora dice *Non ancora pronto senza rete*.
- **Conservalo su questo dispositivo**, nel menu ☰, chiede al browser di non togliere l’editor e la tua bozza quando
  il disco è pieno. Salvare uno `.zip` resta il modo sicuro per conservare il tuo lavoro.
- **I giochi che usano Python** (gli esempi match-3, e quelli con uno script, come *treasure*) richiedono un passo in più: nel menu ☰ scegli, mentre sei connesso,
  *Fai funzionare i giochi Python senza rete* (circa 14 MB). Il menu dice poi
  *I giochi Python funzionano senza rete su questo dispositivo.*, e i giochi che esporti portano Python con sé.
- Quando viene pubblicata una nuova versione dell’editor, un avviso dice *È pronta una nuova versione dell’editor.*
  Premi **Ricarica** quando ti va bene: il tuo progetto e la sua scheda aperta tornano com’erano.
- Dentro la pagina di un altro sito (l’editor incorporato in Google Sites, per esempio), funziona solo online.

## Installarlo

Su un Chromebook, o in Chrome o Edge su un computer, l’editor si può installare come app: usa l’icona di installazione
a destra della barra degli indirizzi, o *Installa* nel menu ⋮ del browser. Si apre poi nella sua finestra da
un’icona nella barra delle applicazioni, condivide la tua bozza con la pagina e funziona come lei senza Internet.
Su un iPad: Condividi → *Aggiungi alla schermata Home*.

## Passare dall’editor web al desktop

Uno `.zip` salvato dall’editor web si apre invariato nel PyGameMaker per desktop, e un progetto del desktop salvato
come `.zip` si apre nell’editor web. L’editor web rifiuta un progetto creato da un PyGameMaker più recente di quelli
che conosce, invece di rischiare di danneggiarlo.

Alcuni progetti usano cose che l’editor web non ha ancora. Si aprono, si giocano e si salvano lo stesso, ma:
- le **estensioni** (vista 3D, micro:bit, Thymio, giochi in rete…) non sono disponibili;
- un oggetto i cui blocchi l’editor web non riesce a mostrare del tutto si apre **bloccato** nella scheda *Blocchi*,
  con un messaggio che dice che cosa andrebbe perso. La sua scheda *Elenco* funziona ancora.

## Lo stile web sul desktop

PyGameMaker per desktop può avere l’aspetto e il funzionamento dell’editor web, così una classe può usare entrambi con le stesse lezioni.
In *Strumenti → Preferenze… → Aspetto*, imposta **Disposizione:** su **Stile web** e riavvia PyGameMaker. A quel punto:
- la barra degli strumenti ha i pulsanti dell’editor web nello stesso ordine, e i menu si trovano nel menu **☰** all’estremità destra;
- ogni categoria dell’albero delle risorse ha un **+** e mostra quante risorse contiene, e un solo clic apre una risorsa;
- il pannello delle proprietà ha **Rinomina** ed **Elimina**;
- un oggetto si apre sulla scheda **Blocchi**, con **Elenco** accanto e le sue impostazioni in una riga sopra.

**Classico**, l’impostazione predefinita, lascia il desktop com’è sempre stato.

![PyGameMaker per desktop nella disposizione Stile web, con un oggetto aperto sulla scheda Blocchi](images/desktop-web-style.png)

**Anteprima su tablet o telefono.** Nello stile web, **☰ → Anteprima su** mostra la finestra con le dimensioni di un tablet o di un telefono, così l’insegnante può mostrare al proiettore ciò che gli studenti vedranno nell’editor web sui propri dispositivi. **Tablet** e **Telefono** dispongono la finestra come l’editor web: l’albero delle risorse e il pannello Proprietà scorrono dai lati, un telefono tiene una sola fila di pulsanti (gli altri passano in cima al menu **☰**), le impostazioni di un oggetto si ripiegano dietro **Proprietà ▸** e una lezione copre l’editor (**Torna all’editor**, **📖 Mostra la lezione**). **Telefono in orizzontale** lo ruota. Su un telefono, **Testa gioco** avvia il gioco dell’editor web, con le sue frecce sullo schermo. Gli editor di stanze, sprite, sfondi, suoni, font e script mantengono la disposizione del desktop e scorrono. **Computer** ripristina la finestra abituale. È un’anteprima, non un telefono: verificate la sensazione su un telefono vero.

## Che cosa non fa (ancora)

- Modificare i suoni: importa suoni creati altrove.
- Piazzare tile in una stanza, o più di uno sfondo (quelli esistenti vengono mostrati).
- I giochi di esempio non sono elencati nell’editor; apri invece lo `.zip` di un esempio.
- Le lezioni dalla 5 in poi e le funzioni dei livelli superiori.

## Buono a sapersi

- **Testa gioco** nell’editor web usa lo stesso motore di gioco dell’esportazione HTML5, non quello del desktop. Un
  gioco può comportarsi in modo leggermente diverso da *Testa gioco* nel PyGameMaker per desktop.
- I giochi che eseguono codice Python (l’azione *Esegui codice*, usata dagli esempi match-3, o *Esegui script*, usata da *treasure*) hanno bisogno di Internet
  all’avvio, a meno che questo dispositivo non abbia fatto *Fai funzionare i giochi Python senza rete* (vedi sopra).
- Niente di ciò che crei viene inviato da qualche parte: i tuoi progetti restano nel tuo browser e nei file che salvi.
