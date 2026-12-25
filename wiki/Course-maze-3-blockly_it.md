# Labirinto 3 con Blockly

*[Home](Home_it) | [Risorse per insegnanti](Teacher-Resources) (in inglese)*

---

Un corso basato sull'esempio incluso **Labirinto — Livello 3** (scheda Benvenuto, **Prova un gioco di esempio**), letto e modificato nella scheda **🧩 Blockly** dell'editor degli oggetti: un gatto raccoglie dolci e raggiunge la bandiera attraverso cinque livelli sempre più difficili. Gli eventi e le azioni appaiono come blocchi colorati, e ogni scheda mostra i blocchi di cui parla. Copre le stesse sette lezioni di [Labirinto 3, livello per livello](Course-maze-3_it), che usa invece l'elenco degli eventi; gli insegnanti scelgono uno dei due.

Gli studenti non ricostruiscono il gioco. Aprono il progetto finito, studiano i blocchi che ogni livello introduce, rispondono a domande su di essi, poi cambiano qualcosa nei blocchi e provano il risultato.

## Come funziona il corso

1. Apri l'esempio e gioca prima il livello della lezione.
2. Con la scheda studente, trova ogni nuovo oggetto, apri la sua scheda **🧩 Blockly** e leggi i suoi blocchi: un blocco evento (**Quando creato**, **Quando collisione con**…) con i blocchi che esegue al suo interno.
3. Rispondi al foglio di esercizi; le risposte sono nella guida per l'insegnante e nelle soluzioni.
4. Svolgi il compito di modifica della lezione nei blocchi (fai clic su un valore e digita, cambia un menu a discesa, trascina un blocco dentro o fuori) e provalo con **F5**.

## Lezioni

| Lezione | Livello | Idee nuove |
|---|---|---|
| 1 | Stanza iniziale | la scheda Blockly e la sua casella degli strumenti, **Quando creato**, variabili di gioco (punteggio, vite), musica in loop, sfondi come schermata del titolo |
| 2 | Livello 1, parte 1 | eventi della tastiera, movimento su una griglia, muri, oggetti genitori (ereditarietà) |
| 3 | Livello 1, parte 2 | **Quando distrutto** e punteggio, un blocco «Se… allora… altrimenti» con due bocche, l'oggetto controllore, disegnare punteggio e vite |
| 4 | Livello 2 | porte: **Ogni passo**, contare le istanze, **Inizio blocco** e **Fine blocco**, un oggetto che si distrugge da solo |
| 5 | Livello 3 | mostri: direzioni casuali, invertire, provare diverse direzioni una dopo l'altra, un solo blocco di collisione per tre mostri tramite un genitore |
| 6 | Livello 4 | interruttori e bombe: cambiare altri oggetti, esplosioni, **Fine animazione** |
| 7 | Livello 5 | spingere blocchi nei buchi: `other`, posizioni relative, due oggetti che si distruggono a vicenda |



## Per gli insegnanti

Sette lezioni da 45 a 50 minuti, in ordine: ogni lezione usa idee delle precedenti (i genitori dalla lezione 2, «un blocco domanda controlla il blocco sotto di sé» dalla lezione 4, blocchi di testo che contengono un'espressione dalla lezione 5). Ogni lezione ha una scheda studente, un foglio di esercizi, le soluzioni e una guida per l'insegnante con una proposta di tempi, gli errori frequenti e una griglia di valutazione a quattro livelli. Ogni pagina si può scaricare come file ODT modificabile.

I nomi dei blocchi nelle schede sono quelli che mostra la scheda Blockly, in inglese e in francese; un test li legge dalla pagina vera. L'esempio porta con sé il proprio insieme di blocchi, quindi ogni blocco usato dal corso è nella casella degli strumenti qualunque sia il livello dell'IDE (verificato nel livello predefinito Principiante). Gli studenti modificano l'esempio in ogni lezione, quindi ogni scheda chiede loro di salvarne prima una copia (**File > Salva progetto come...**). Ogni comportamento descritto nelle schede è stato verificato eseguendo il gioco, e ogni modifica ai blocchi richiesta dai compiti è stata fatta nella vera pagina Blockly e poi eseguita.

**Progetti di riferimento:** [maze_3_course_reference_projects.zip](downloads/solutions/maze_3_course_reference_projects.zip) contiene ogni compito di modifica già svolto, per gli studenti che si perdono. È lo stesso zip di *Labirinto 3, livello per livello*: un progetto modificato nei blocchi e lo stesso progetto modificato nell'elenco degli eventi sono lo stesso gioco. Ogni cartella contiene solo i file che differiscono dall'esempio; il README nello zip spiega come usarli.

| Lezione | Che cosa mostra uno studente al livello più alto della griglia |
|---|---|
| 1 | Trova la scheda Blockly e la casella degli strumenti, spiega che cosa prepara **Quando creato** e come i due livelli di sfondo formano il titolo |
| 2 | Spiega il movimento a griglia con **Verifica allineamento alla griglia** e perché i muri fermano il gatto tramite il loro genitore |
| 3 | Spiega perché un dolce dà punti in **Quando distrutto**, i due rami della domanda della bandiera e che cosa disegna il controllore |
| 4 | Spiega **Ogni passo** della porta e perché contano **Inizio blocco** e **Fine blocco** |
| 5 | Spiega la catena di decisioni dei mostri e sostituisce tre blocchi di collisione con uno solo tramite un genitore |
| 6 | Spiega Si applica a, **Esegui eventi** e perché l'esplosione si sposta di lato |
| 7 | Spiega `other` in due eventi e l'evento del gatto che sostituisce quello del genitore |



Da sapere prima di iniziare:

- Blockly trascina un blocco insieme a tutti i blocchi sotto di esso. Diverse lezioni mostrano come togliere un solo blocco (clic destro, **Cancella blocco**) e come cambiare un valore senza trascinare (fai clic e digita).
- Un'azione può agire su altri oggetti: il suo blocco termina con **Si applica a:** (lezione 6: **Cambia istanza** della piastra agisce su ogni bomba, **Oggetto** `obj_bomb`). Un blocco appena preso dalla casella degli strumenti si applica a **Sé stesso**.
- Il livello 5 ha una seconda bandiera a due caselle dalla partenza, che termina subito il gioco. La lezione 7 avverte gli studenti e fa della sua eliminazione il primo compito di modifica.
- Gli oggetti hanno una profondità (lezione 6: l'esplosione è disegnata davanti ai muri). L'editor degli oggetti la mostra nel campo **Profondità**, accanto a Genitore; una profondità minore è disegnata davanti.

## Lezioni pubblicate

Le lezioni esistono in inglese e in francese; i link portano alle pagine in inglese.

| Lezione | Scheda studente | Foglio di esercizi | Soluzioni | Guida per l'insegnante |
|---|---|---|---|---|
| Maze 3 with Blockly — Lesson 1: The Start Room | [Scheda studente](Student-Handout-maze-3-blockly-01-start-room) | [Foglio di esercizi](Worksheet-maze-3-blockly-01-start-room) | [Soluzioni](Answer-Key-maze-3-blockly-01-start-room) | [Guida per l'insegnante](Teacher-Guide-maze-3-blockly-01-start-room) |
| Maze 3 with Blockly — Lesson 2: Moving on a Grid, Walls and Parents | [Scheda studente](Student-Handout-maze-3-blockly-02-level1-grid-walls) | [Foglio di esercizi](Worksheet-maze-3-blockly-02-level1-grid-walls) | [Soluzioni](Answer-Key-maze-3-blockly-02-level1-grid-walls) | [Guida per l'insegnante](Teacher-Guide-maze-3-blockly-02-level1-grid-walls) |
| Maze 3 with Blockly — Lesson 3: Score, Goal and the Game Controller | [Scheda studente](Student-Handout-maze-3-blockly-03-level1-score-goal) | [Foglio di esercizi](Worksheet-maze-3-blockly-03-level1-score-goal) | [Soluzioni](Answer-Key-maze-3-blockly-03-level1-score-goal) | [Guida per l'insegnante](Teacher-Guide-maze-3-blockly-03-level1-score-goal) |
| Maze 3 with Blockly — Lesson 4: Doors That Open by Themselves | [Scheda studente](Student-Handout-maze-3-blockly-04-level2-doors) | [Foglio di esercizi](Worksheet-maze-3-blockly-04-level2-doors) | [Soluzioni](Answer-Key-maze-3-blockly-04-level2-doors) | [Guida per l'insegnante](Teacher-Guide-maze-3-blockly-04-level2-doors) |
| Maze 3 with Blockly — Lesson 5: Monsters | [Scheda studente](Student-Handout-maze-3-blockly-05-level3-monsters) | [Foglio di esercizi](Worksheet-maze-3-blockly-05-level3-monsters) | [Soluzioni](Answer-Key-maze-3-blockly-05-level3-monsters) | [Guida per l'insegnante](Teacher-Guide-maze-3-blockly-05-level3-monsters) |
| Maze 3 with Blockly — Lesson 6: Triggers and Bombs | [Scheda studente](Student-Handout-maze-3-blockly-06-level4-bombs) | [Foglio di esercizi](Worksheet-maze-3-blockly-06-level4-bombs) | [Soluzioni](Answer-Key-maze-3-blockly-06-level4-bombs) | [Guida per l'insegnante](Teacher-Guide-maze-3-blockly-06-level4-bombs) |
| Maze 3 with Blockly — Lesson 7: Pushing Blocks into Holes | [Scheda studente](Student-Handout-maze-3-blockly-07-level5-blocks) | [Foglio di esercizi](Worksheet-maze-3-blockly-07-level5-blocks) | [Soluzioni](Answer-Key-maze-3-blockly-07-level5-blocks) | [Guida per l'insegnante](Teacher-Guide-maze-3-blockly-07-level5-blocks) |
