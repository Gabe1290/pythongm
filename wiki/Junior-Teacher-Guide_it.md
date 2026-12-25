# PyGameMaker Junior: guida per l'insegnante

*[Home](Home_it) | [Risorse per insegnanti](Teacher-Resources) (in inglese)*

---

## Che cos'è Junior

Junior è un'edizione semplificata di PyGameMaker per alunni di circa 8-9 anni. È lo stesso
programma, con gli stessi file di progetto delle altre edizioni. Nasconde soltanto alcune
cose, quindi un progetto creato in Junior si apre normalmente in Beginner, Advanced o
Development, e viceversa.

## Attivarla

1. Apri **Strumenti > Preferenze > Generale > Edizione IDE** e scegli **Junior**.
2. Clicca su OK e **riavvia l'IDE**. Aspetto, carattere e menu vengono applicati all'avvio.
3. Per tornare indietro, ripeti i passaggi e scegli un'altra edizione. Per questo le
   Preferenze restano nel menu Strumenti anche in Junior.

Note:
- **Computer condivisi:** l'edizione è un'impostazione per utente. Se prepari molte
  macchine, imposta `"edition": "junior"` in `.pygamemaker/config.json` nella cartella home
  dell'utente.
- **Tema e carattere:** se su una macchina qualcuno ha già cambiato il tema o il carattere
  nelle Preferenze, quella scelta prevale sul carattere più grande e sul tema ad alto
  contrasto di Junior. Reimpostali lì se la macchina sembra invariata.
- **Barra degli strumenti di Blockly:** la selezione di blocchi di Junior vale per i
  **nuovi** progetti. Un progetto esistente mantiene la selezione con cui è stato salvato.
  Cambiare edizione nelle Preferenze applica la selezione della nuova edizione anche al
  progetto aperto.

## Cosa vedono gli alunni

| Zona | In Junior |
|---|---|
| Aspetto | Carattere più grande, icone più grandi nella barra degli strumenti, tema ad alto contrasto |
| Menu File | Nuovo, Apri, Salva, Salva con nome, Chiudi, Recenti, **Esporta come HTML5**, Esci |
| Menu Risorse | Importa sprite, suono, sfondo; **Crea sprite**, oggetto, stanza |
| Menu Compila | **Testa gioco** |
| Menu Strumenti | Preferenze, Ripristina risorse eliminate, Lingua |
| Editor degli oggetti | **Solo Blockly.** Nessuna scheda Elenco eventi, nessuna scheda Editor di codice |
| Barra di Blockly | 46 blocchi, esattamente quelli usati dai tutorial Junior |
| Clic destro in Blockly | Duplica e Cancella sui blocchi; Annulla, Ripeti e Riordina sull'area di lavoro |
| Esportazione | Solo HTML5 |

Nascosti di proposito: le altre esportazioni (desktop, Android, Kivy, zip), l'importazione
GameMaker, le impostazioni di salvataggio automatico, le impostazioni del progetto, Trova e
sostituisci, script e font, i pacchetti di oggetti e stanze, debug e compilazione, la
configurazione dei blocchi azione e gli strumenti di manutenzione.

Sempre visibile: il piccolo riquadro degli eventi "Predefinito" a sinistra nell'editor degli
oggetti. Mostra gli eventi creati da Blockly. Gli alunni possono ignorarlo.

## Svolgimento proposto (circa 60 minuti)

| Tempo | Attività |
|---|---|
| 0-10 | Visita guidata: barra degli strumenti, risorse, pulsante per giocare. Apri un esempio dalla scheda Benvenuto e premi F5 |
| 10-25 | Scheda dell'alunno, parti 1-3: iniziare un progetto, poi disegnare uno sprite |
| 25-45 | Parti 4 e 5: far muovere un oggetto, costruire una stanza, giocare |
| 45-55 | Parte 6: esportare in HTML5 e aprire nel browser |
| 55-60 | Condivisione, e le domande "Pensaci" come biglietto di uscita |

Per una lezione di 45 minuti: parti 1-5, e l'esportazione la volta successiva.

**Parte 7 (bonus, facoltativa): raccogliere la frutta.** Per chi finisce presto: un oggetto
`obj_fruit` che l'eroe raccoglie per collisione, con il punteggio mostrato. Non è compresa
nei tempi qui sopra. Proponila come lavoro libero una volta finita la parte 6, oppure come
compito a casa se manca il tempo.

Lezioni successive: i tutorial Junior in **Aiuto > Tutorial**: Per Iniziare, Il tuo primo
gioco, Pong classico, Breakout, Fusione di frutta, Cesto di frutta. Ognuno ha la sua scheda
per l'alunno e la sua guida per l'insegnante.

## Problemi frequenti

| Sintomo | Causa e soluzione |
|---|---|
| L'oggetto non si muove | Nessun blocco sotto l'evento, oppure l'oggetto non è piazzato nella stanza |
| L'eroe scivola senza fermarsi | Serve **Tastiera: Nessun tasto** con **ferma movimento** |
| Lo sprite non si vede | Nessuno sprite scelto sull'oggetto |
| "Nome già in uso" | Esiste già uno sprite con quel nome. Sceglierne un altro |
| Un nome viene rifiutato | Usare lettere, cifre e trattini bassi, senza spazi né caratteri speciali |
| Cancellato per sbaglio | Strumenti > Ripristina risorse eliminate |
| Finestra di gioco grigia | Spesso un computer lento o con poca memoria. Aspettare, poi riprovare |
| Il punteggio non sale (parte 7) | L'evento di collisione deve essere su **obj_hero** (non su obj_fruit), con obj_fruit scelto nell'elenco |
| Il gioco esportato richiede internet | I giochi con codice Python caricano un ambiente di esecuzione online. Se viene chiesto, scegliere di includerlo per l'uso offline |
| Un esempio usa un blocco che gli alunni non trovano | Gli esempi possono usare blocchi fuori dalla selezione Junior. Funzionano lo stesso; semplicemente non si può aggiungere di nuovo quel blocco |

## Limiti da conoscere

- Gli alunni non possono aggiungere i blocchi che Beginner ha e Junior no, per esempio
  Imposta gravità, Se collisione e Pausa, anche se un esempio li usa.
- Uno sprite parte da 32 per 32 pixel. Si può ingrandire nell'editor degli sprite.
- HTML5 è l'unico modo per condividere. Per un altro formato, passa all'edizione Beginner e
  usa **Compila > Esporta gioco...**.

## Verificare il lavoro

Chiedi a ogni alunno di mostrarti: uno sprite disegnato da sé, un oggetto che si muove, una
stanza e il file `.html` esportato che funziona nel browser.
